from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import HttpResponse, JsonResponse, HttpResponseForbidden, FileResponse
from django.db import models
from django.views.decorators.http import require_http_methods
from django.utils import timezone
import pandas as pd
from decimal import Decimal, InvalidOperation
import re
from django.urls import reverse
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4, landscape  # type: ignore
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle  # type: ignore
from reportlab.lib.units import inch  # type: ignore
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image  # type: ignore
from reportlab.lib import colors  # type: ignore
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT  # type: ignore
from datetime import datetime
import csv
import json
import os

from .models import Hospital, Ambito, Estandar, Evaluacion, PuntoVerificacion, Protocolo, ElementoMedible, get_mandatory_ids_for_complejidad, get_mandatory_ambitos_for_complejidad, AuditLog, ProtocoloVersion
from django.contrib.contenttypes.models import ContentType
from .forms import ProtocoloForm
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.core.files.storage import default_storage
from .decorators import require_hospital_access, require_hospital_access_optional, admin_only
from .utils_views import (
    normalize_code, SPECIAL_BOXES, get_ambitos_globales,
    get_evaluaciones_con_fecha, contar_evaluaciones_por_estado,
    contar_evaluaciones_completadas, obtener_estado_figura,
    validar_fecha_parametro, aplicar_filtros_ambito, aplicar_filtros_solo_obligatorias,
    ESTADO_CUMPLE, ESTADO_CUMPLE_PARCIAL, ESTADO_NO_CUMPLE, ESTADOS_COMPLETADOS,
    convert_decimals
)
from .query_helpers import obtener_proximo_estandar
from .evaluation_service import EvaluacionService
from .report_service import HospitalReportGeneratorPDF


@login_required
def lista_hospitales(request):
    # Obtener complejidades seleccionadas
    complejidades_seleccionadas = request.GET.getlist('complejidad')
    
    # Filtrar hospitales por institución del usuario si tiene asignada
    if request.user.perfil.institucion:
        hospitales = Hospital.objects.filter(id=request.user.perfil.institucion.id)
    else:
        # Filtrar hospitales si se seleccionaron complejidades
        if complejidades_seleccionadas:
            hospitales = Hospital.objects.filter(nivel_complejidad__in=complejidades_seleccionadas).order_by('nombre')
        else:
            hospitales = Hospital.objects.all().order_by('nombre')
    
    # Opciones de complejidad para el filtro
    opciones_complejidad = [
        ('baja', 'Baja'),
        ('media', 'Media'),
        ('alta', 'Alta'),
    ]
    
    # ==== NOTIFICACIÓN: Protocolos en Borrador para Encargados ====
    protocolos_borrador = None
    es_encargado = False
    
    # Verificar si el usuario es encargado
    if hasattr(request.user, 'perfil') and request.user.perfil.rol == 'encargado':
        es_encargado = True
        # Obtener protocolos en borrador del hospital del usuario
        if request.user.perfil.institucion:
            protocolos_borrador = Protocolo.objects.filter(
                hospital=request.user.perfil.institucion,
                estado='borrador',
                activo=True
            ).select_related('hospital').prefetch_related('observaciones')
    
    return render(request, 'hospitales/lista_hospitales.html', {
        'hospitales': hospitales,
        'opciones_complejidad': opciones_complejidad,
        'complejidades_seleccionadas': complejidades_seleccionadas,
        'es_encargado': es_encargado,
        'protocolos_borrador': protocolos_borrador,
    })

@require_hospital_access
def detalle_hospital(request, hospital_id):
    hospital = get_object_or_404(Hospital, id=hospital_id)
    ambitos = get_ambitos_globales()
    
    from django.utils import timezone
    
    # Obtener fecha seleccionada, o usar HOY como parámetro predeterminado
    fecha_param = request.GET.get('fecha')
    
    if fecha_param:
        try:
            fecha_evaluacion = timezone.datetime.fromisoformat(fecha_param).date()
            fecha_seleccionada = fecha_param
        except ValueError:
            fecha_evaluacion = timezone.now().date()
            fecha_seleccionada = fecha_evaluacion.isoformat()
    else:
        # Por defecto: usar hoy
        fecha_evaluacion = timezone.now().date()
        fecha_seleccionada = fecha_evaluacion.isoformat()
    
    # Filtrar evaluaciones SOLO para la fecha seleccionada
    evaluaciones = Evaluacion.objects.filter(hospital=hospital, fecha_evaluacion=fecha_evaluacion)
    
    # Map existing evaluations for this hospital by estandar id
    eval_map = {ev.estandar_id: ev for ev in evaluaciones}
    
    # Obtener fechas disponibles para el selector
    fechas_disponibles = Evaluacion.objects.filter(hospital=hospital).dates('fecha_evaluacion', 'day', order='DESC')
    
    # Obtener IDs de ámbitos que contienen estándares obligatorios (según complejidad del hospital)
    estandar_ids_obligatorios = get_mandatory_ids_for_complejidad(hospital.nivel_complejidad)
    
    # Convertir a IDs de ámbitos
    mandatory_ambito_ids = set(
        Estandar.objects.filter(id__in=estandar_ids_obligatorios)
        .values_list('ambito_id', flat=True)
        .distinct()
    ) if estandar_ids_obligatorios else set()

    # Filtrar solo ámbitos obligatorios si se solicita
    solo_obligatorias = request.GET.get('solo_obligatorias') == '1'
    if solo_obligatorias:
        ambitos = ambitos.filter(id__in=mandatory_ambito_ids)

    # URLs para el modal
    url_powerbi = reverse('exportar_hospital_powerbi', args=[hospital.id])
    url_excel = reverse('exportar_hospital', args=[hospital.id])
    url_todos_powerbi = reverse('exportar_todos_powerbi')

    return render(request, 'hospitales/detalle_hospital.html', {
        'hospital': hospital,
        'ambitos': ambitos,
        'eval_map': eval_map,
        'mandatory_ids': mandatory_ambito_ids,
        'mandatory_ids_json': json.dumps(list(mandatory_ambito_ids)),
        'url_powerbi': url_powerbi,
        'url_excel': url_excel,
        'url_todos_powerbi': url_todos_powerbi,
        'fechas_disponibles': fechas_disponibles,
        'fecha_seleccionada': fecha_seleccionada,
        'solo_obligatorias': solo_obligatorias,
    })

@require_hospital_access
def evaluar_estandar(request, hospital_id, estandar_id):
    """
    Vista simplificada para evaluar un estándar.
    
    La lógica compleja ha sido extraída a EvaluacionService para mejorar
    mantenibilidad y testabilidad.
    """
    # Verificar permisos: usuarios con rol 'encargado' no pueden evaluar
    if request.user.perfil.rol == 'encargado':
        messages.error(request, "No tienes permisos para realizar evaluaciones.")
        return redirect('detalle_hospital', hospital_id=hospital_id)
    
    # Obtener objetos
    hospital = get_object_or_404(Hospital, id=hospital_id)
    estandar = get_object_or_404(Estandar, id=estandar_id)
    
    # Obtener fecha de evaluación
    from django.utils import timezone
    fecha_param = request.GET.get('fecha')
    
    try:
        fecha_evaluacion = timezone.datetime.fromisoformat(fecha_param).date() if fecha_param else timezone.now().date()
    except (ValueError, AttributeError):
        fecha_evaluacion = timezone.now().date()
    
    # Obtener o crear evaluación
    evaluacion, _ = Evaluacion.objects.get_or_create(
        hospital=hospital, 
        estandar=estandar,
        fecha_evaluacion=fecha_evaluacion
    )
    
    # Obtener evaluaciones anteriores
    evaluaciones_anteriores = Evaluacion.objects.filter(
        hospital=hospital,
        estandar=estandar
    ).order_by('-fecha_evaluacion').exclude(id=evaluacion.id)
    
    # Obtener filtros
    solo_obligatorias = request.GET.get('solo_obligatorias') == '1'
    mandatory_ids = get_mandatory_ids_for_complejidad(hospital.nivel_complejidad)
    
    # Inicializar servicio de evaluación
    service = EvaluacionService(estandar, evaluacion)
    data = service.inicializar_completo()
    
    # Procesar POST
    if request.method == 'POST':
        exito, mensaje = service.procesar_post(request)
        if exito:
            messages.success(request, f"✅ Evaluación guardada para {estandar.codigo} en {fecha_evaluacion.strftime('%d de %B de %Y')}")
            return redirect('detalle_hospital', hospital_id=hospital.id)
        else:
            messages.error(request, mensaje)
    
    # Obtener siguiente estándar
    next_estandar = obtener_proximo_estandar(
        estandar_actual=estandar,
        hospital=hospital,
        solo_obligatorias=solo_obligatorias,
        mandatory_ids=mandatory_ids
    )
    
    return render(request, 'hospitales/evaluar.html', {
        'hospital': hospital,
        'estandar': estandar,
        'evaluacion': evaluacion,
        'puntos_struct': data['puntos_struct'],
        'puntos': data['puntos'],
        'elementos_medibles': data['elementos_medibles'],
        'next_estandar': next_estandar,
        'solo_obligatorias': solo_obligatorias,
        'fecha_evaluacion': fecha_evaluacion,
        'evaluaciones_anteriores': evaluaciones_anteriores,
    })
# @staff_member_required
# def export_auditlog_csv(request):
#     # simple export of all audit logs as CSV
#     response = HttpResponse(content_type='text/csv')
#     response['Content-Disposition'] = 'attachment; filename="auditlog_all.csv"'
#     writer = csv.writer(response)
#     writer.writerow(['timestamp', 'user', 'content_type', 'object_id', 'action', 'field', 'old_value', 'new_value'])
#     from .models import AuditLog
#     for a in AuditLog.objects.all().order_by('-timestamp'):
#         writer.writerow([
#             a.timestamp,
#             a.user.username if a.user else '',
#             a.content_type.model if a.content_type else '',
#             a.object_id,
#             a.action,
#             a.field,
#             a.old_value,
#             a.new_value,
#         ])
#     return response


def estandar_elements_api(request, estandar_id):
    # Return JSON with boxes count and default items for given estandar
    from django.http import JsonResponse
    est = None
    try:
        est = Estandar.objects.get(pk=estandar_id)
    except Estandar.DoesNotExist:
        return JsonResponse({'error': 'not found'}, status=404)

    # find boxes_for_estandar using the mapping in constantes
    boxes = SPECIAL_BOXES.get(normalize_code(est.codigo), 1)

    # try to get default items from estandar.elementos_medibles
    items = []
    if est.elementos_medibles:
        parts = re.split(r'[\r\n|]+', est.elementos_medibles)
        items = [p.strip() for p in parts if p.strip()]

    # normalize length
    if len(items) < boxes:
        items.extend([''] * (boxes - len(items)))
    elif len(items) > boxes:
        items = items[:boxes]

    return JsonResponse({'boxes': boxes, 'items': items})

# ==================== EXPORTACIÓN MEJORADA PARA POWER BI ====================
@require_hospital_access_optional
def exportar_excel_powerbi(request, hospital_id=None):
    """
    Exportación mejorada para Power BI con datos detallados y normalizados
    """
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from openpyxl.utils import get_column_letter
    from io import BytesIO

    # Crear workbook con múltiples hojas
    wb = Workbook()

    # Hoja 1: Resumen de Evaluaciones
    ws_resumen = wb.active
    ws_resumen.title = "Evaluaciones_Resumen"

    # Hoja 2: Detalle de Puntos de Verificación
    ws_puntos = wb.create_sheet("Puntos_Verificación")

    # Hoja 3: Metadatos y Dimensiones
    ws_meta = wb.create_sheet("Metadatos")

    # Obtener datos
    if hospital_id:
        hospital = get_object_or_404(Hospital, id=hospital_id)
        evaluaciones = Evaluacion.objects.filter(hospital=hospital, fecha_evaluacion__isnull=False).select_related(
            'hospital', 'estandar__ambito', 'estandar'
        ).prefetch_related('puntos')
        titulo_base = f"Acreditación_{hospital.nombre.replace(' ', '_')}"
    else:
        evaluaciones = Evaluacion.objects.filter(fecha_evaluacion__isnull=False).select_related(
            'hospital', 'estandar__ambito', 'estandar'
        ).prefetch_related('puntos')
        titulo_base = "Acreditación_Todos_Hospitales"

    # === HOJA 1: RESUMEN DE EVALUACIONES ===
    headers_resumen = [
        'ID_Evaluación', 'Fecha_Evaluación', 'Hospital_ID', 'Hospital_Nombre',
        'Hospital_Comuna', 'Hospital_Nivel_Complejidad', 'Ámbito_ID', 'Ámbito_Nombre',
        'Ámbito_Sigla', 'Estándar_ID', 'Estándar_Código', 'Estándar_Característica',
        'Estándar_Umbral_Exigido', 'Porcentaje_Avanzado', 'Estado_Evaluación',
        'Observaciones', 'Evaluador', 'Fecha_Modificación', 'Total_Puntos_Evaluados',
        'Puntos_Cumplen', 'Puntos_No_Cumplen', 'Puntos_NA'
    ]

    # Escribir headers
    for col_num, header in enumerate(headers_resumen, 1):
        cell = ws_resumen.cell(row=1, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        cell.alignment = Alignment(horizontal="center")

    # Datos de resumen
    row_num = 2
    for ev in evaluaciones:
        # Contar puntos por estado
        puntos_total = ev.puntos.count()
        puntos_si = ev.puntos.filter(estado='si').count()
        puntos_no = ev.puntos.filter(estado='no').count()
        puntos_na = ev.puntos.filter(estado='na').count()

        row_data = [
            ev.id,
            ev.fecha_evaluacion.strftime('%Y-%m-%d %H:%M:%S') if ev.fecha_evaluacion else '',
            ev.hospital.id,
            ev.hospital.nombre,
            ev.hospital.comuna,
            ev.hospital.nivel_complejidad,
            ev.estandar.ambito.id,
            ev.estandar.ambito.nombre,
            ev.estandar.ambito.sigla,
            ev.estandar.id,
            ev.estandar.codigo,
            ev.estandar.descripcion,
            ev.estandar.umbral_cumplimiento,
            float(ev.porcentaje_avanzado),
            ev.estado,
            ev.observaciones or '',
            getattr(ev, 'evaluador', 'Sistema'),  # Si tienes campo evaluador
            (ev.fecha_modificacion.strftime('%Y-%m-%d %H:%M:%S') if ev.fecha_modificacion else '') if hasattr(ev, 'fecha_modificacion') else (ev.fecha_evaluacion.strftime('%Y-%m-%d %H:%M:%S') if ev.fecha_evaluacion else ''),
            puntos_total,
            puntos_si,
            puntos_no,
            puntos_na
        ]

        for col_num, value in enumerate(row_data, 1):
            ws_resumen.cell(row=row_num, column=col_num, value=value)

        row_num += 1

    # === HOJA 2: DETALLE DE PUNTOS DE VERIFICACIÓN ===
    headers_puntos = [
        'ID_Evaluación', 'Hospital_Nombre', 'Estándar_Código', 'Elemento_Medible_Índice',
        'Elemento_Medible_Texto', 'Punto_Verificación_Índice', 'Punto_Verificación_Texto',
        'Estado_Punto', 'Es_NA_Regla', 'Fecha_Evaluación'
    ]

    # Escribir headers
    for col_num, header in enumerate(headers_puntos, 1):
        cell = ws_puntos.cell(row=1, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        cell.alignment = Alignment(horizontal="center")

    row_num = 2
    for ev in evaluaciones:
        # Parse elementos medibles
        elementos_medibles = []
        if ev.estandar.elementos_medibles_legacy:
            elementos_medibles = [p.strip() for p in ev.estandar.elementos_medibles_legacy.split('\n') if p.strip()]

        # Obtener puntos de verificación del estándar
        puntos_estandar = []
        if ev.estandar.puntos_verificacion:
            puntos_estandar = [p.strip() for p in ev.estandar.puntos_verificacion.split('\n') if p.strip()]

        for punto in ev.puntos.all():
            # Determinar si es NA por regla
            es_na_regla = False
            if hasattr(ev, 'estandar') and elementos_medibles:
                try:
                    elem_idx = punto.elemento_index
                    punto.texto = puntos_estandar[punto.indice] if punto.indice < len(puntos_estandar) else ""
                    # Aquí puedes agregar la lógica de reglas NA si es necesario
                    es_na_regla = punto.estado == 'na'
                except (IndexError, AttributeError, TypeError):
                    # Si hay error accediendo a puntos, continuar con valores por defecto
                    pass

            row_data = [
                ev.id,
                ev.hospital.nombre,
                ev.estandar.codigo,
                punto.elemento_index,
                elementos_medibles[punto.elemento_index] if punto.elemento_index < len(elementos_medibles) else "",
                punto.indice,
                punto.texto,
                punto.estado,
                1 if es_na_regla else 0,
                ev.fecha_evaluacion.strftime('%Y-%m-%d %H:%M:%S') if ev.fecha_evaluacion else ''
            ]

            for col_num, value in enumerate(row_data, 1):
                ws_puntos.cell(row=row_num, column=col_num, value=value)

            row_num += 1

    # === HOJA 3: METADATOS Y DIMENSIONES ===
    headers_meta = ['Tipo', 'Código', 'Nombre', 'Descripción', 'Categoría']

    # Escribir headers
    for col_num, header in enumerate(headers_meta, 1):
        cell = ws_meta.cell(row=1, column=col_num, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        cell.alignment = Alignment(horizontal="center")

    row_num = 2

    # Agregar hospitales
    for hospital in Hospital.objects.all():
        ws_meta.cell(row=row_num, column=1, value='Hospital')
        ws_meta.cell(row=row_num, column=2, value=hospital.id)
        ws_meta.cell(row=row_num, column=3, value=hospital.nombre)
        ws_meta.cell(row=row_num, column=4, value=f"{hospital.comuna} - Nivel {hospital.nivel_complejidad}")
        ws_meta.cell(row=row_num, column=5, value='Institución')
        row_num += 1

    # Agregar ámbitos
    for ambito in get_ambitos_globales():
        ws_meta.cell(row=row_num, column=1, value='Ámbito')
        ws_meta.cell(row=row_num, column=2, value=ambito.id)
        ws_meta.cell(row=row_num, column=3, value=ambito.nombre)
        ws_meta.cell(row=row_num, column=4, value=ambito.sigla)
        ws_meta.cell(row=row_num, column=5, value='Categoría')
        row_num += 1

    # Agregar estándares
    for estandar in Estandar.objects.all():
        ws_meta.cell(row=row_num, column=1, value='Estándar')
        ws_meta.cell(row=row_num, column=2, value=estandar.id)
        ws_meta.cell(row=row_num, column=3, value=estandar.codigo)
        ws_meta.cell(row=row_num, column=4, value=estandar.descripcion[:100] + '...')
        ws_meta.cell(row=row_num, column=5, value='Norma')
        row_num += 1

    # Autoajustar columnas
    for ws in [ws_resumen, ws_puntos, ws_meta]:
        for column in ws.columns:
            max_length = 0
            column_letter = get_column_letter(column[0].column)
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except (TypeError, AttributeError):
                    # Si cell.value no es convertible a string, ignorar
                    pass
            adjusted_width = min(max_length + 2, 50)  # Máximo 50 caracteres
            ws.column_dimensions[column_letter].width = adjusted_width

    # Crear respuesta
    buffer = BytesIO()
    wb.save(buffer)
    buffer.seek(0)

    response = HttpResponse(
        buffer.getvalue(),
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{titulo_base}_PowerBI.xlsx"'

    return response

# Función de compatibilidad hacia atrás
@require_hospital_access_optional
def exportar_excel(request, hospital_id=None):
    """
    Función original mantenida por compatibilidad
    """
    return exportar_excel_powerbi(request, hospital_id)

# ==================== NUEVO: COMPARACIÓN REGIONAL ====================

@admin_only
@login_required
def comparacion_regional(request):
    # Verificar acceso solo admin/evaluador
    if not request.user.is_authenticated:
        return redirect('login')
    
    allowed_roles = ['admin', 'evaluador']
    if hasattr(request.user, 'perfil') and request.user.perfil.rol not in allowed_roles:
        return HttpResponseForbidden(
            '<h1>Acceso Denegado</h1>'
            '<p>La comparación regional solo es accesible para administradores y evaluadores.</p>'
            '<a href="/">Volver al inicio</a>'
        )
    
    # Obtener todos los hospitales y ámbitos disponibles para el filtro
    all_hospitales = Hospital.objects.all().order_by('nombre')
    all_ambitos = get_ambitos_globales()
    
    # Parámetros de filtro
    selected_hospital_ids = request.GET.getlist('hospitales')
    selected_ambito_ids = request.GET.getlist('ambitos')
    selected_complejidad = request.GET.get('complejidad', '')
    solo_obligatorios = request.GET.get('solo_obligatorios') == '1'
    
    # Filtrar por nivel de complejidad si se selecciona
    if selected_complejidad:
        all_hospitales = all_hospitales.filter(nivel_complejidad=selected_complejidad)
    
    # Si hay selecciones, filtrar; si no, mostrar todos por defecto
    if selected_hospital_ids:
        hospitales = all_hospitales.filter(id__in=selected_hospital_ids)
    else:
        hospitales = all_hospitales
    
    if selected_ambito_ids:
        ambitos = all_ambitos.filter(id__in=selected_ambito_ids)
    else:
        ambitos = all_ambitos
    
    # Build stats per hospital -> ambito -> estandar
    stats = {}
    for h in hospitales:
        ambito_map = {}
        total_sum = 0
        total_count = 0
        for amb in ambitos:
            est_list = []
            amb_sum = 0.0
            estandares = list(amb.estandares.all().order_by('orden'))
            
            # Filtrar solo obligatorios si corresponde según complejidad del hospital
            if solo_obligatorios:
                mandatory_ids = get_mandatory_ids_for_complejidad(h.nivel_complejidad)
                estandares = [e for e in estandares if e.id in mandatory_ids]
            
            total_standards = len(estandares)
            for est in estandares:
                # IMPORTANTE: Filtrar solo evaluaciones con fecha válida (como en dashboard individual)
                ev = Evaluacion.objects.filter(hospital=h, estandar=est, fecha_evaluacion__isnull=False).first()
                if ev:
                    try:
                        pct = float(ev.porcentaje_avanzado)
                    except Exception:
                        pct = 0.0
                    estado = ev.estado
                else:
                    # treat non-evaluated standards as 0 for the ambito average
                    pct = 0.0
                    estado = None
                amb_sum += pct
                est_list.append({
                    'id': est.id,
                    'codigo': est.codigo,
                    'porcentaje': pct if ev else None,
                    'estado': estado,
                })
            amb_por = None
            if total_standards > 0:
                amb_por = round(amb_sum / total_standards, 2)
                total_sum += amb_por
                total_count += 1

            ambito_map[amb.id] = {
                'porcentaje': amb_por,
                'estandares': est_list,
            }

        total_por = None
        if total_count > 0:
            total_por = round(total_sum / total_count, 2)

        stats[h.id] = {
            'nombre': h.nombre,
            'complejidad': h.nivel_complejidad,
            'ambitos': ambito_map,
            'total': total_por,
        }

    total_evaluados = Evaluacion.objects.filter(fecha_evaluacion__isnull=False).count()
    
    # Generar datos para Heatmap (se usa stats directamente en template)
    
    # Generar Rankings por Ámbito
    rankings_por_ambito = {}
    for amb in ambitos:
        ranking = []
        for h in hospitales:
            h_stats = stats.get(h.id, {}).get('ambitos', {})
            amb_data = h_stats.get(amb.id, {})
            pct = amb_data.get('porcentaje', 0) or 0
            ranking.append({
                'hospital': h.nombre,
                'porcentaje': pct,
                'complejidad': h.nivel_complejidad,
            })
        # Ordenar por porcentaje descendente
        ranking.sort(key=lambda x: x['porcentaje'], reverse=True)
        rankings_por_ambito[amb.id] = {
            'sigla': amb.sigla,
            'nombre': amb.nombre,
            'ranking': ranking[:5]  # Top 5
        }
    
    # Preparar datos para gráficos si hay hospitales seleccionados
    chart_data = None
    if selected_hospital_ids and len(hospitales) > 0:
        # Datos para gráfico de comparación por hospital
        hospitales_labels = [h.nombre for h in hospitales]
        hospitales_data = [stats.get(h.id, {}).get('total', 0) for h in hospitales]
        
        # Datos para gráfico por ámbito (comparativa de ámbitos entre hospitales seleccionados)
        ambitos_labels = [a.sigla for a in ambitos]
        ambitos_datasets = []
        colors = ['#003DA5', '#00A577', '#1a2a5e', '#4CAF50', '#2196F3', '#1976D2', '#D32F2F']
        
        for idx, hospital in enumerate(hospitales):
            ambitos_values = []
            h_stats = stats.get(hospital.id, {}).get('ambitos', {})
            for ambito in ambitos:
                amb_data = h_stats.get(ambito.id, {})
                ambitos_values.append(amb_data.get('porcentaje', 0) or 0)
            
            ambitos_datasets.append({
                'label': hospital.nombre,
                'data': ambitos_values,
                'backgroundColor': colors[idx % len(colors)],
                'borderColor': colors[idx % len(colors)],
                'borderWidth': 2,
            })
        
        chart_data = {
            'hospitales': {
                'labels': hospitales_labels,
                'data': hospitales_data,
            },
            'ambitos': {
                'labels': ambitos_labels,
                'datasets': ambitos_datasets,
            }
        }

    return render(request, 'hospitales/comparacion.html', {
        'hospitales': hospitales,
        'ambitos': ambitos,
        'all_hospitales': Hospital.objects.all().order_by('nombre'),  # Sin filtrar por complejidad para el select
        'all_ambitos': all_ambitos,
        'selected_hospital_ids': [int(x) for x in selected_hospital_ids] if selected_hospital_ids else [],
        'selected_ambito_ids': [int(x) for x in selected_ambito_ids] if selected_ambito_ids else [],
        'selected_complejidad': selected_complejidad,
        'solo_obligatorios': solo_obligatorios,
        'stats': stats,
        'rankings_por_ambito': rankings_por_ambito,
        'total_evaluados': total_evaluados,
        'chart_data': json.dumps(convert_decimals(chart_data)) if chart_data else 'null',
        'has_selection': bool(selected_hospital_ids),
    })

@require_hospital_access
def detalle_ambito(request, hospital_id, ambito_id):
    hospital = get_object_or_404(Hospital, id=hospital_id)
    ambito = get_object_or_404(Ambito, id=ambito_id)
    
    # Obtener fecha seleccionada del parámetro GET
    fecha_seleccionada = request.GET.get('fecha')
    
    # Filtrar evaluaciones por fecha si se seleccionó
    if fecha_seleccionada:
        from django.utils import timezone
        try:
            fecha = timezone.datetime.fromisoformat(fecha_seleccionada).date()
            evaluaciones = Evaluacion.objects.filter(hospital=hospital, fecha_evaluacion=fecha)
        except ValueError:
            evaluaciones = Evaluacion.objects.filter(hospital=hospital)
    else:
        evaluaciones = Evaluacion.objects.filter(hospital=hospital)
    
    eval_map = {ev.estandar_id: ev for ev in evaluaciones}

    # Obtener estándares con ordenamiento natural (numérico)
    # Ejemplo: GCL-1.1, 1.2, 1.3... 1.10, 1.11 (no 1.10, 1.11, 1.2...)
    from .utils_views import ordenar_estandares_naturales
    estandares_qs = ambito.estandares.all()
    estandares = ordenar_estandares_naturales(estandares_qs)

    # Obtener estándares obligatorios según complejidad (desde tabla MandatoryStandard)
    mandatory_ids = get_mandatory_ids_for_complejidad(hospital.nivel_complejidad)

    # Filtro para mostrar solo obligatorias
    solo_obligatorias = request.GET.get('solo_obligatorias') == '1'
    if solo_obligatorias:
        estandares = [e for e in estandares if e.id in mandatory_ids]

    # Siguiente ámbito - respeta el filtro solo_obligatorias
    next_ambito = None
    remaining_ambitos = Ambito.objects.filter(orden__gt=ambito.orden).order_by('orden')
    for amb in remaining_ambitos:
        if solo_obligatorias:
            # Verificar si este ámbito tiene estándares obligatorios
            if amb.estandares.filter(id__in=mandatory_ids).exists():
                next_ambito = amb
                break
        else:
            next_ambito = amb
            break

    # ==================== FASE 2: Obtener Protocolos del Ámbito ====================
    # Filtrar protocolos activos asociados a este ámbito
    # Usar prefetch_related en lugar de select_related para FK nullable (Oracle no maneja bien LEFT OUTER JOIN con alias)
    protocolos = Protocolo.objects.filter(
        hospital=hospital,
        ambito=ambito,
        activo=True
    ).prefetch_related('elemento_medible', 'procedimiento').order_by('-fecha_carga')

    # FASE 3: Crear mapeo jerárquico de protocolos por Estándar
    # Estructura: { estandar_id: { 'protocolo_padre': {...}, 'subelementos': [...]}}
    protocolos_por_estandar = {}
    
    for proto in protocolos:
        if proto.estandar_id:
            estandar_id = proto.estandar_id
            
            # Inicializar entrada si no existe
            if estandar_id not in protocolos_por_estandar:
                est = proto.estandar
                codigo_numerico = est.codigo.split('-', 1)[-1] if '-' in est.codigo else est.codigo
                protocolos_por_estandar[estandar_id] = {
                    'codigo': codigo_numerico,
                    'titulo_estandar': est.descripcion[:80],
                    'sigla': ambito.sigla,
                    'protocolo_padre': [],  # Protocolos del nivel del estándar
                    'subelementos': {}  # Protocolos de elementos medibles {elemento_id: []}
                }
            
            # Si tiene elemento_medible, agregar a subelementos
            if proto.elemento_medible_id:
                elem_id = proto.elemento_medible_id
                if elem_id not in protocolos_por_estandar[estandar_id]['subelementos']:
                    protocolos_por_estandar[estandar_id]['subelementos'][elem_id] = {
                        'codigo': proto.elemento_medible.get_codigo_elemento(),
                        'orden': proto.elemento_medible.orden,
                        'protocolos': []
                    }
                protocolos_por_estandar[estandar_id]['subelementos'][elem_id]['protocolos'].append({
                    'id': proto.id,
                    'titulo': proto.titulo,
                    'codigo': proto.get_ambito_estandar_display() or 'Sin código',
                    'version_activa': proto.version_activa,
                    'estado': proto.estado,
                    'tiene_indicadores': bool(proto.archivo_indicadores),
                })
            else:
                # Si no tiene elemento_medible, agregar como protocolo del estándar padre
                protocolos_por_estandar[estandar_id]['protocolo_padre'].append({
                    'id': proto.id,
                    'titulo': proto.titulo,
                    'codigo': proto.get_ambito_estandar_display() or 'Sin código',
                    'version_activa': proto.version_activa,
                    'estado': proto.estado,
                    'tiene_indicadores': bool(proto.archivo_indicadores),
                })
    
    # Ordenar subelementos por orden
    for est_id in protocolos_por_estandar:
        subelementos_dict = protocolos_por_estandar[est_id]['subelementos']
        protocolos_por_estandar[est_id]['subelementos'] = sorted(
            subelementos_dict.values(), 
            key=lambda x: x['orden']
        )

    # FASE 3: Flag para controlar visibilidad de versiones (solo Evaluador/Admin)
    is_evaluador_or_admin = (
        request.user.is_staff or 
        request.user.is_superuser or
        (hasattr(request.user, 'perfil') and request.user.perfil.rol == 'evaluador')
    )

    # FASE 3: Serializar protocolos a JSON para JavaScript
    import json
    from django.utils.safestring import mark_safe
    protocolos_json = {}
    for est_id, proto_data in protocolos_por_estandar.items():
        # Formatear subelementos como lista con la estructura correcta
        subelementos_list = []
        if isinstance(proto_data.get('subelementos'), list):
            subelementos_list = proto_data.get('subelementos', [])
        
        protocolos_json[str(est_id)] = {
            'codigo': proto_data.get('codigo', ''),
            'protocolo_padre': proto_data.get('protocolo_padre', []),
            'subelementos': subelementos_list
        }
    
    # Convertir a JSON con indentación para debugging
    protocolos_json_str = mark_safe(json.dumps(protocolos_json, ensure_ascii=False, indent=2))
    
    # Log para debugging
    print(f"[DEBUG] Protocolos JSON keys: {list(protocolos_json.keys())}")
    print(f"[DEBUG] Sample estándar: {list(protocolos_json.values())[0] if protocolos_json else 'Sin datos'}")

    return render(request, 'hospitales/detalle_ambito.html', {
        'hospital': hospital,
        'ambito': ambito,
        'estandares': estandares,
        'eval_map': eval_map,
        'mandatory_ids': mandatory_ids,
        'next_ambito': next_ambito,
        'solo_obligatorias': solo_obligatorias,
        'fecha_seleccionada': fecha_seleccionada,
        'protocolos': protocolos,  # FASE 2: Protocolos del ámbito
        'protocolos_por_estandar': protocolos_por_estandar,  # FASE 3: Mapeo por estándar
        'protocolos_json': protocolos_json_str,  # FASE 3: JSON serializado para JavaScript
        'is_evaluador_or_admin': is_evaluador_or_admin,  # FASE 3: Control de versiones
    })

@require_hospital_access
def detalle_estandar(request, hospital_id, estandar_id):
    hospital = get_object_or_404(Hospital, id=hospital_id)
    estandar = get_object_or_404(Estandar, id=estandar_id)
    
    # Obtener fecha seleccionada del parámetro GET
    from django.utils import timezone
    fecha_seleccionada = request.GET.get('fecha')
    
    # Buscar evaluación con la fecha específica si se seleccionó
    if fecha_seleccionada:
        try:
            fecha = timezone.datetime.fromisoformat(fecha_seleccionada).date()
            evaluacion = Evaluacion.objects.filter(
                hospital=hospital, 
                estandar=estandar,
                fecha_evaluacion=fecha
            ).first()
            if not evaluacion:
                evaluacion = None
        except ValueError:
            fecha = timezone.now().date()
            evaluacion, _ = Evaluacion.objects.get_or_create(
                hospital=hospital, 
                estandar=estandar,
                fecha_evaluacion=fecha
            )
    else:
        fecha = timezone.now().date()
        evaluacion, _ = Evaluacion.objects.get_or_create(
            hospital=hospital, 
            estandar=estandar,
            fecha_evaluacion=fecha
        )

    # Parse puntos de verificación
    raw = estandar.puntos_verificacion or ''
    puntos = [p.strip() for part in raw.split('\n') for p in part.split('|') if p.strip()]

    # Elementos medibles - usar legacy
    elementos_medibles = []
    if estandar.elementos_medibles_legacy:
        legacy_text = str(estandar.elementos_medibles_legacy).strip()
        elementos_medibles = [p.strip() for p in legacy_text.split('\n') if p.strip()]

    # Obtener estándares obligatorios según complejidad (desde tabla MandatoryStandard)
    mandatory_ids = get_mandatory_ids_for_complejidad(hospital.nivel_complejidad)

    # Obtener el filtro de solo_obligatorias
    solo_obligatorias = request.GET.get('solo_obligatorias') == '1'

    # Siguiente estándar - extraído a query_helpers.obtener_proximo_estandar()
    next_estandar = obtener_proximo_estandar(
        estandar_actual=estandar,
        hospital=hospital,
        solo_obligatorias=solo_obligatorias,
        mandatory_ids=mandatory_ids
    )

    return render(request, 'hospitales/detalle_estandar.html', {
        'hospital': hospital,
        'estandar': estandar,
        'evaluacion': evaluacion,
        'puntos': puntos,
        'elementos_medibles': elementos_medibles,
        'next_estandar': next_estandar,
        'solo_obligatorias': solo_obligatorias,
        'fecha_seleccionada': fecha_seleccionada,
    })

# ==================== DASHBOARD EJECUTIVO ====================

@admin_only
@login_required
def dashboard(request):
    """
    Dashboard ejecutivo con KPIs y gráficos de cumplimiento
    Solo accesible para admin y evaluador
    """
    # Verificar acceso solo admin/evaluador
    allowed_roles = ['admin', 'evaluador']
    if hasattr(request.user, 'perfil') and request.user.perfil.rol not in allowed_roles:
        return HttpResponseForbidden(
            '<h1>Acceso Denegado</h1>'
            '<p>El dashboard ejecutivo solo es accesible para administradores y evaluadores.</p>'
            '<a href="/">Volver al inicio</a>'
        )
    if not request.user.is_staff and not request.user.is_superuser and not hasattr(request.user, 'perfil'):
        return redirect('login')
    
    # Obtener datos generales
    total_hospitales = Hospital.objects.count()
    total_estandares = Estandar.objects.count()
    total_evaluaciones = Evaluacion.objects.filter(fecha_evaluacion__isnull=False).count()
    evaluaciones_completadas = Evaluacion.objects.filter(estado__in=['cumple', 'cumple_parcial'], fecha_evaluacion__isnull=False).count()
    
    # Promedio de cumplimiento general
    promedio_general = Evaluacion.objects.filter(
        porcentaje_avanzado__gt=0, fecha_evaluacion__isnull=False
    ).aggregate(promedio=models.Avg('porcentaje_avanzado'))['promedio'] or 0
    promedio_general = round(promedio_general, 2)
    
    # Cumplimiento por hospital
    cumplimiento_hospitales = []
    for hospital in Hospital.objects.all():
        evaluaciones = Evaluacion.objects.filter(hospital=hospital, fecha_evaluacion__isnull=False)
        if evaluaciones.exists():
            promedio = evaluaciones.aggregate(promedio=models.Avg('porcentaje_avanzado'))['promedio'] or 0
            cumplimiento_hospitales.append({
                'nombre': hospital.nombre,
                'promedio': round(promedio, 2),
                'total_eval': evaluaciones.count(),
                'completadas': evaluaciones.filter(estado__in=['cumple', 'cumple_parcial']).count()
            })
    
    cumplimiento_hospitales.sort(key=lambda x: x['promedio'], reverse=True)
    
    # Cumplimiento por ámbito
    # OPTIMIZADO: Usar Prefetch para traer estandares de cada ambito
    from django.db.models import Prefetch
    
    cumplimiento_ambitos = []
    
    # Traer todos los ámbitos con sus estándares preacargados
    ambitos_opt = get_ambitos_globales().prefetch_related(
        Prefetch('estandares', queryset=Estandar.objects.all())
    )
    
    # Pre-cargar TODAS las evaluaciones con fecha (una sola query)
    todas_evaluaciones = Evaluacion.objects.filter(
        fecha_evaluacion__isnull=False
    ).select_related('estandar')
    
    for ambito in ambitos_opt:
        estandares = ambito.estandares.all()
        estandares_ids = set(e.id for e in estandares)
        
        # Filtrar evaluaciones en memoria en lugar de hacer query por ambito
        evaluaciones = [e for e in todas_evaluaciones if e.estandar_id in estandares_ids]
        
        if evaluaciones:
            promedio = sum(e.porcentaje_avanzado for e in evaluaciones) / len(evaluaciones) if evaluaciones else 0
            cumplimiento_ambitos.append({
                'sigla': ambito.sigla,
                'nombre': ambito.nombre,
                'promedio': round(float(promedio), 2),
                'total_eval': len(evaluaciones),
            })
    
    cumplimiento_ambitos.sort(key=lambda x: x['promedio'], reverse=True)
    
    # Estado de evaluaciones
    estado_evaluaciones = Evaluacion.objects.values('estado').annotate(
        cantidad=models.Count('id')
    ).order_by('-cantidad')
    
    # Datos para gráficos
    datos_hospitales = {
        'labels': [h['nombre'] for h in cumplimiento_hospitales[:10]],
        'data': [convert_decimals(h['promedio']) for h in cumplimiento_hospitales[:10]]
    }
    
    datos_ambitos = {
        'labels': [a['sigla'] for a in cumplimiento_ambitos],
        'data': [convert_decimals(a['promedio']) for a in cumplimiento_ambitos]
    }
    
    datos_estado = {
        'labels': [dict(Evaluacion._meta.get_field('estado').choices)[e['estado']] for e in estado_evaluaciones],
        'data': [e['cantidad'] for e in estado_evaluaciones]
    }
    
    # Top 5 hospitales con menor cumplimiento
    hospitales_bajo_desempenio = cumplimiento_hospitales[-5:] if len(cumplimiento_hospitales) >= 5 else cumplimiento_hospitales
    
    # Estándares con bajo cumplimiento (menos del 50%)
    # OPTIMIZADO: Usar Prefetch para evitar N+1 queries
    from django.db.models import Prefetch, Avg
    
    estandares_bajo_cumplimiento = []
    
    # Traer todos los estándares con sus evaluaciones preacargadas
    estandares_opt = Estandar.objects.prefetch_related(
        Prefetch('evaluacion_set', queryset=Evaluacion.objects.all())
    )
    
    for estandar in estandares_opt:
        evaluaciones = estandar.evaluacion_set.all()
        if evaluaciones.exists():
            promedio = evaluaciones.aggregate(promedio=Avg('porcentaje_avanzado'))['promedio'] or 0
            if promedio < 50:
                estandares_bajo_cumplimiento.append({
                    'codigo': estandar.codigo,
                    'descripcion': estandar.descripcion[:50],
                    'promedio': round(promedio, 2),
                    'ambito': estandar.ambito.sigla
                })
    
    estandares_bajo_cumplimiento.sort(key=lambda x: x['promedio'])
    
    return render(request, 'hospitales/dashboard.html', {
        'total_hospitales': total_hospitales,
        'total_estandares': total_estandares,
        'total_evaluaciones': total_evaluaciones,
        'evaluaciones_completadas': evaluaciones_completadas,
        'promedio_general': convert_decimals(promedio_general),
        'cumplimiento_hospitales': cumplimiento_hospitales,
        'cumplimiento_ambitos': cumplimiento_ambitos,
        'datos_hospitales': json.dumps(convert_decimals(datos_hospitales)),
        'datos_ambitos': json.dumps(convert_decimals(datos_ambitos)),
        'datos_estado': json.dumps(convert_decimals(datos_estado)),
        'hospitales_bajo_desempenio': hospitales_bajo_desempenio,
        'estandares_bajo_cumplimiento': estandares_bajo_cumplimiento[:10],
    })

# ==================== REPORTES PDF ====================

@require_hospital_access
def generar_reporte_pdf_hospital(request, hospital_id):
    """
    Vista simplificada para generar reporte PDF de evaluación por hospital.
    
    La lógica compleja ha sido extraída a HospitalReportGeneratorPDF para mejorar
    mantenibilidad y testabilidad.
    """
    hospital = get_object_or_404(Hospital, id=hospital_id)
    
    # Inicializar y generar reporte
    generator = HospitalReportGeneratorPDF(hospital)
    return generator.generate()


@admin_only
@login_required
def generar_reporte_pdf_comparativo(request):
    """
    Genera un reporte comparativo PDF de todos los hospitales en formato horizontal
    """
    # Crear PDF en memoria con orientación horizontal (landscape)
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        rightMargin=0.5*inch,
        leftMargin=0.5*inch,
        topMargin=0.5*inch,
        bottomMargin=0.5*inch
    )
    
    # Estilos
    styles = getSampleStyleSheet()
    titulo_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=20,
        textColor=colors.HexColor('#667eea'),
        spaceAfter=6,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Contenido del PDF
    elements = []
    
    # Encabezado
    elements.append(Paragraph("REPORTE COMPARATIVO REGIONAL", titulo_style))
    elements.append(Paragraph("Acreditación de Hospitales - Servicio de Salud O'Higgins", ParagraphStyle(
        'SubTitle', parent=styles['Normal'], fontSize=12, alignment=TA_CENTER, textColor=colors.HexColor('#666')
    )))
    elements.append(Spacer(1, 0.3*inch))
    
    # Tabla comparativa
    hospitales = Hospital.objects.all().order_by('nombre')
    ambitos = get_ambitos_globales()
    
    tabla_data = [['Hospital'] + [a.sigla for a in ambitos] + ['% Total']]
    
    for hospital in hospitales:
        row = [hospital.nombre]
        total_sum = 0
        total_count = 0
        
        for ambito in ambitos:
            estandares = ambito.estandares.all()
            evaluaciones = Evaluacion.objects.filter(hospital=hospital, estandar__in=estandares, fecha_evaluacion__isnull=False)
            
            if evaluaciones.exists():
                promedio = evaluaciones.aggregate(promedio=models.Avg('porcentaje_avanzado'))['promedio'] or 0
                promedio = round(promedio, 1)
                row.append(f"{promedio}%")
                total_sum += promedio
                total_count += 1
            else:
                row.append("—")
        
        if total_count > 0:
            total_promedio = round(total_sum / total_count, 1)
            row.append(f"<b>{total_promedio}%</b>")
        else:
            row.append("—")
        
        tabla_data.append(row)
    
    tabla = Table(tabla_data, colWidths=[1.8*inch] + [0.6*inch]*len(ambitos) + [0.8*inch])
    tabla.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#667eea')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f9f9f9')]),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
    ]))
    
    elements.append(tabla)
    elements.append(Spacer(1, 0.3*inch))
    elements.append(Paragraph(
        f"Reporte generado el {datetime.now().strftime('%d/%m/%Y')} - Sistema de Acreditación O'Higgins",
        ParagraphStyle('footer', parent=styles['Normal'], fontSize=8, textColor=colors.grey, alignment=TA_CENTER)
    ))
    
    # Construir PDF
    doc.build(elements)
    
    # Retornar respuesta
    buffer.seek(0)
    response = HttpResponse(buffer.getvalue(), content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Reporte_Comparativo_{datetime.now().strftime("%Y%m%d")}.pdf"'
    
    return response


# ==================== HOSPITAL SELECTOR & MENU ====================

@require_hospital_access
def hospital_selector(request, hospital_id):
    """
    Vista intermedia que muestra tres opciones:
    1. Ámbitos - navegar a detalle_hospital (evaluación estándar)
    2. Análisis - dashboard específico del hospital
    3. Protocolos - gestionar protocolos internos del hospital
    """
    hospital = get_object_or_404(Hospital, id=hospital_id)
    
    # Obtener estadísticas rápidas del hospital
    total_evaluaciones = Evaluacion.objects.filter(hospital=hospital, fecha_evaluacion__isnull=False).count()
    evaluaciones_completadas = Evaluacion.objects.filter(
        hospital=hospital,
        estado__in=['cumple', 'cumple_parcial'],
        fecha_evaluacion__isnull=False
    ).count()
    
    # Promedio general del hospital
    promedio_general = 0
    if total_evaluaciones > 0:
        evaluaciones = Evaluacion.objects.filter(hospital=hospital, fecha_evaluacion__isnull=False)
        promedio_general = evaluaciones.aggregate(
            promedio=models.Avg('porcentaje_avanzado')
        )['promedio'] or 0
        promedio_general = round(promedio_general, 1)
    
    # Contar protocolos activos (no eliminados)
    total_protocolos = Protocolo.objects.filter(hospital=hospital, activo=True).count()
    
    # Obtener protocolos próximos a vencer (30 días)
    from django.utils import timezone
    from datetime import timedelta
    fecha_limite = timezone.now().date() + timedelta(days=30)
    protocolos_por_vencer = Protocolo.objects.filter(
        hospital=hospital,
        activo=True,
        fecha_vigencia__isnull=False,
        fecha_vigencia__lte=fecha_limite,
        fecha_vigencia__gte=timezone.now().date()
    ).order_by('fecha_vigencia')
    
    protocolos_vencidos = Protocolo.objects.filter(
        hospital=hospital,
        activo=True,
        fecha_vigencia__isnull=False,
        fecha_vigencia__lt=timezone.now().date()
    ).order_by('-fecha_vigencia')
    
    protocolos_expirados = protocolos_vencidos.count()
    
    return render(request, 'hospitales/hospital_selector.html', {
        'hospital': hospital,
        'total_evaluaciones': total_evaluaciones,
        'evaluaciones_completadas': evaluaciones_completadas,
        'promedio_general': promedio_general,
        'total_protocolos': total_protocolos,
        'protocolos_por_vencer': protocolos_por_vencer,
        'protocolos_vencidos': protocolos_vencidos,
        'protocolos_expirados': protocolos_expirados,
    })


@require_hospital_access
def hospital_analysis_dashboard(request, hospital_id):
    """
    Dashboard específico del hospital con análisis detallado de cumplimiento
    Solo muestra datos de este hospital en particular
    """
    # Restricción: Encargado no puede acceder al Análisis
    if request.user.perfil.rol == 'encargado':
        messages.error(request, "No tienes permisos para acceder al análisis.")
        return redirect('hospital_selector', hospital_id=hospital_id)
    
    hospital = get_object_or_404(Hospital, id=hospital_id)
    
    # Obtener todas las evaluaciones de este hospital (solo las con fecha válida)
    evaluaciones = Evaluacion.objects.filter(hospital=hospital, fecha_evaluacion__isnull=False).select_related('estandar__ambito')
    
    # KPIs generales del hospital usando helper
    conteos_eval = contar_evaluaciones_por_estado(evaluaciones)
    total_evaluaciones = conteos_eval['total']
    evaluaciones_cumple = conteos_eval['cumple']
    evaluaciones_parcial = conteos_eval['cumple_parcial']
    evaluaciones_no_cumple = conteos_eval['no_cumple']
    
    # Promedio general
    promedio_general = 0
    if total_evaluaciones > 0:
        promedio_general = evaluaciones.aggregate(
            promedio=models.Avg('porcentaje_avanzado')
        )['promedio'] or 0
        promedio_general = round(promedio_general, 2)
    
    # Cumplimiento por ámbito
    cumplimiento_ambitos = []
    ambitos = get_ambitos_globales()
    
    for ambito in ambitos:
        estandares = ambito.estandares.all()
        evals_ambito = evaluaciones.filter(estandar__in=estandares)
        
        if evals_ambito.exists():
            promedio_ambito = evals_ambito.aggregate(
                promedio=models.Avg('porcentaje_avanzado')
            )['promedio'] or 0
            conteos_ambito = contar_evaluaciones_por_estado(evals_ambito)
            cumple_ambito = conteos_ambito['cumple']
            parcial_ambito = conteos_ambito['cumple_parcial']
            no_cumple_ambito = conteos_ambito['no_cumple']
            total_ambito = conteos_ambito['total']
            
            # Determinar estado visual
            if promedio_ambito >= 80:
                estado = 'bueno'
                color = '#43e97b'
            elif promedio_ambito >= 50:
                estado = 'regular'
                color = '#f093fb'
            else:
                estado = 'malo'
                color = '#fa709a'
            
            cumplimiento_ambitos.append({
                'sigla': ambito.sigla,
                'nombre': ambito.nombre,
                'promedio': round(promedio_ambito, 1),
                'cumple': cumple_ambito,
                'parcial': parcial_ambito,
                'no_cumple': no_cumple_ambito,
                'total': total_ambito,
                'estado': estado,
                'color': color,
                'porcentaje_barras': {
                    'cumple': round((cumple_ambito / total_ambito * 100), 1) if total_ambito > 0 else 0,
                    'parcial': round((parcial_ambito / total_ambito * 100), 1) if total_ambito > 0 else 0,
                    'no_cumple': round((no_cumple_ambito / total_ambito * 100), 1) if total_ambito > 0 else 0,
                }
            })
    
    # Estándares con menor cumplimiento (para atención)
    estandares_criticos = []
    # Obtener solo los estandares que tienen evaluaciones para este hospital
    estandares_del_hospital = Estandar.objects.filter(
        id__in=evaluaciones.values_list('estandar_id', flat=True).distinct()
    )
    
    for estandar in estandares_del_hospital:
        # Obtener la evaluación más reciente para este estándar en este hospital
        evaluacion = evaluaciones.filter(estandar=estandar).order_by('-fecha_evaluacion').first()
        if evaluacion and float(evaluacion.porcentaje_avanzado) < 50:
            estandares_criticos.append({
                'codigo': estandar.codigo,
                'descripcion': estandar.descripcion,
                'porcentaje': int(round(float(evaluacion.porcentaje_avanzado))),
                'ambito': estandar.ambito.sigla,
                'estado': evaluacion.estado,
            })
    
    estandares_criticos.sort(key=lambda x: x['porcentaje'])
    estandares_criticos = estandares_criticos[:10]  # Top 10 críticos
    
    # Datos para gráficos
    chart_ambitos = {
        'labels': [a['sigla'] for a in cumplimiento_ambitos],
        'data': [a['promedio'] for a in cumplimiento_ambitos],
    }
    
    chart_estado = {
        'labels': ['Cumple', 'Cumple Parcial', 'No Cumple'],
        'data': [evaluaciones_cumple, evaluaciones_parcial, evaluaciones_no_cumple],
    }
    
    # Última evaluación
    ultima_evaluacion = evaluaciones.order_by('-fecha_evaluacion').first()
    fecha_ultima_eval = 'Sin evaluaciones'
    if ultima_evaluacion and ultima_evaluacion.fecha_evaluacion:
        fecha_ultima_eval = ultima_evaluacion.fecha_evaluacion.strftime('%d de %B de %Y')
    
    return render(request, 'hospitales/hospital_analysis_dashboard.html', {
        'hospital': hospital,
        'total_evaluaciones': total_evaluaciones,
        'evaluaciones_cumple': evaluaciones_cumple,
        'evaluaciones_parcial': evaluaciones_parcial,
        'evaluaciones_no_cumple': evaluaciones_no_cumple,
        'promedio_general': convert_decimals(promedio_general),
        'cumplimiento_ambitos': cumplimiento_ambitos,
        'estandares_criticos': estandares_criticos,
        'chart_ambitos': json.dumps(convert_decimals(chart_ambitos)),
        'chart_estado': json.dumps(chart_estado),
        'fecha_ultima_eval': fecha_ultima_eval,
    })


@require_hospital_access
def lista_protocolos(request, hospital_id):
    """
    Lista todos los protocolos cargados para un hospital específico
    Permite descargar, eliminar y cargar nuevos protocolos
    Ordenados por fecha de vencimiento: expirados/próximos primero
    """
    from django.utils import timezone
    from datetime import timedelta
    
    hospital = get_object_or_404(Hospital, id=hospital_id)
    
    fecha_limite = timezone.now().date() + timedelta(days=30)
    hoy = timezone.now().date()
    
    # Obtener todos los protocolos activos
    protocolos_list = list(Protocolo.objects.filter(
        hospital=hospital, 
        activo=True
    ))
    
    # Ordenar en Python por prioridad de vencimiento
    def prioridad_vencimiento(protocolo):
        if protocolo.fecha_vigencia is None:
            # Sin fecha: prioridad 4
            return (4, None)
        elif protocolo.fecha_vigencia < hoy:
            # Expirado: prioridad 1 (ordenar por fecha descendente para ver primero los mas cercanos)
            return (1, protocolo.fecha_vigencia)
        elif protocolo.fecha_vigencia <= fecha_limite:
            # Por vencer: prioridad 2
            return (2, protocolo.fecha_vigencia)
        else:
            # Lejano: prioridad 3
            return (3, protocolo.fecha_vigencia)
    
    protocolos_list.sort(key=prioridad_vencimiento)
    
    # Contar protocolos vigentes (no expirados)
    protocolos_vigentes = sum(1 for p in protocolos_list if p.fecha_vigencia is None or p.fecha_vigencia >= hoy)
    
    # Obtener ámbitos únicos de los protocolos para el filtro
    ambitos = sorted(
        set(p.get_ambito_estandar_display() for p in protocolos_list if p.get_ambito_estandar_display()),
        key=str.lower
    )
    
    # Verificar permisos para eliminar (solo admin/cargado_por/staff)
    puede_eliminar = request.user.is_staff or request.user.is_superuser
    puede_agregar = request.user.is_staff or request.user.is_superuser or hasattr(request.user, 'perfil')
    
    return render(request, 'hospitales/protocolos_lista.html', {
        'hospital': hospital,
        'protocolos': protocolos_list,
        'puede_agregar': puede_agregar,
        'puede_eliminar': puede_eliminar,
        'total_protocolos': len(protocolos_list),
        'protocolos_vigentes': protocolos_vigentes,
        'ambitos': ambitos,
    })


@require_hospital_access
def cargar_protocolo(request, hospital_id):
    """
    Vista para cargar/crear un nuevo protocolo en el hospital
    FASE 2 UPDATE: Encargado PUEDE cargar protocolos
    Admin, Evaluador, Encargado: ✅ Permitido
    """
    hospital = get_object_or_404(Hospital, id=hospital_id)
    
    # Verificar permisos: Staff/Superuser/Encargado SÍ pueden cargar
    if not (request.user.is_staff or request.user.is_superuser):
        # Si no es staff, solo encargado puede cargar
        if not (hasattr(request.user, 'perfil') and request.user.perfil.rol == 'encargado'):
            messages.error(request, 'No tienes permisos para cargar protocolos.')
            return redirect('lista_protocolos', hospital_id=hospital_id)
    
    if request.method == 'POST':
        form = ProtocoloForm(request.POST, request.FILES, hospital=hospital)
        if form.is_valid():
            protocolo = form.save(commit=False)
            protocolo.hospital = hospital
            protocolo.cargado_por = request.user
            
            # Detectar formato automáticamente basado en la extensión del archivo
            if protocolo.archivo:
                nombre_archivo = protocolo.archivo.name.lower()
                if nombre_archivo.endswith('.pdf'):
                    protocolo.formato = 'pdf'
                elif nombre_archivo.endswith(('.doc', '.docx')):
                    protocolo.formato = 'doc'
                elif nombre_archivo.endswith(('.xlsx', '.xls')):
                    protocolo.formato = 'xlsx'
                else:
                    protocolo.formato = 'otros'
            
            # Manejar archivo de indicadores si se envió
            if 'archivo_indicadores' in request.FILES:
                protocolo.archivo_indicadores = request.FILES['archivo_indicadores']
            
            protocolo.estado = 'en_revision'  # FASE 3: Establecer estado inicial como "en_revision" (evaluación)
            protocolo.save()
            
            # Auto-crear ProtocoloVersion (versión 1.0 inicial)
            ProtocoloVersion.objects.create(
                protocolo=protocolo,
                numero_version=protocolo.version_activa,
                archivo=protocolo.archivo,
                cambios="Versión inicial del protocolo",
                creado_por=request.user,
                activo=True
            )
            
            messages.success(request, f'✅ Protocolo "{protocolo.titulo}" cargado exitosamente.')
            return redirect('lista_protocolos', hospital_id=hospital_id)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = ProtocoloForm(hospital=hospital)
    
    # Obtener ámbitos obligatorios según complejidad del hospital
    mandatory_ambito_ids = get_mandatory_ambitos_for_complejidad(hospital.nivel_complejidad)
    
    return render(request, 'hospitales/cargar_protocolo.html', {
        'hospital': hospital,
        'form': form,
        'mandatory_ambito_ids': list(mandatory_ambito_ids),  # Convertir a lista para JSON en template
    })


@login_required
def descargar_protocolo(request, protocolo_id):
    """
    Descarga un archivo de protocolo
    """
    protocolo = get_object_or_404(Protocolo, id=protocolo_id)
    
    # Verificar acceso (usuario autenticado)
    if not (request.user.is_staff or request.user.is_superuser or 
            request.user.perfil.institucion == protocolo.hospital or 
            request.user == protocolo.cargado_por):
        messages.error(request, 'No tienes permisos para descargar este protocolo.')
        return redirect('lista_protocolos', hospital_id=protocolo.hospital_id)
    
    if not protocolo.archivo:
        messages.error(request, 'El archivo del protocolo no existe.')
        return redirect('lista_protocolos', hospital_id=protocolo.hospital_id)
    
    # Servir archivo
    file_path = protocolo.archivo.path
    if os.path.exists(file_path):
        response = FileResponse(open(file_path, 'rb'))
        response['Content-Disposition'] = f'attachment; filename="{protocolo.titulo}.{protocolo.formato}"'
        return response
    else:
        messages.error(request, 'El archivo no se encuentra en el servidor.')
        return redirect('lista_protocolos', hospital_id=protocolo.hospital_id)


@login_required
def ver_protocolo(request, protocolo_id):
    """
    Ver un archivo de protocolo en el navegador (sin descargar)
    """
    protocolo = get_object_or_404(Protocolo, id=protocolo_id)
    
    # Verificar acceso (usuario autenticado)
    if not (request.user.is_staff or request.user.is_superuser or 
            request.user.perfil.institucion == protocolo.hospital or 
            request.user == protocolo.cargado_por):
        messages.error(request, 'No tienes permisos para ver este protocolo.')
        return redirect('lista_protocolos', hospital_id=protocolo.hospital_id)
    
    if not protocolo.archivo:
        messages.error(request, 'El archivo del protocolo no existe.')
        return redirect('lista_protocolos', hospital_id=protocolo.hospital_id)
    
    # Servir archivo inline (para verlo en el navegador)
    file_path = protocolo.archivo.path
    if os.path.exists(file_path):
        response = FileResponse(open(file_path, 'rb'))
        response['Content-Disposition'] = f'inline; filename="{protocolo.titulo}.{protocolo.formato}"'
        
        # Determinar Content-Type según formato
        content_types = {
            'pdf': 'application/pdf',
            'doc': 'application/msword',
            'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'xls': 'application/vnd.ms-excel',
            'txt': 'text/plain',
        }
        ext = protocolo.formato.lower()
        response['Content-Type'] = content_types.get(ext, 'application/octet-stream')
        
        return response
    else:
        messages.error(request, 'El archivo no se encuentra en el servidor.')
        return redirect('lista_protocolos', hospital_id=protocolo.hospital_id)


@login_required
def ver_indicadores(request, protocolo_id):
    """
    Ver un archivo de indicadores en el navegador (sin descargar)
    """
    protocolo = get_object_or_404(Protocolo, id=protocolo_id)
    
    # Verificar acceso (usuario autenticado)
    if not (request.user.is_staff or request.user.is_superuser or 
            request.user.perfil.institucion == protocolo.hospital or 
            request.user == protocolo.cargado_por):
        messages.error(request, 'No tienes permisos para ver estos indicadores.')
        return redirect('lista_protocolos', hospital_id=protocolo.hospital_id)
    
    if not protocolo.archivo_indicadores:
        messages.error(request, 'Este protocolo no tiene archivo de indicadores.')
        return redirect('lista_protocolos', hospital_id=protocolo.hospital_id)
    
    # Servir archivo inline (para verlo en el navegador)
    file_path = protocolo.archivo_indicadores.path
    if os.path.exists(file_path):
        response = FileResponse(open(file_path, 'rb'))
        # Obtener extensión del archivo
        ext = os.path.splitext(protocolo.archivo_indicadores.name)[1].lower().lstrip('.')
        response['Content-Disposition'] = f'inline; filename="{protocolo.titulo}_indicadores.{ext}"'
        
        # Determinar Content-Type según formato
        content_types = {
            'pdf': 'application/pdf',
            'doc': 'application/msword',
            'docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            'xls': 'application/vnd.ms-excel',
            'txt': 'text/plain',
        }
        response['Content-Type'] = content_types.get(ext, 'application/octet-stream')
        
        return response
    else:
        messages.error(request, 'El archivo de indicadores no se encuentra en el servidor.')
        return redirect('lista_protocolos', hospital_id=protocolo.hospital_id)


@login_required
def editar_protocolo(request, protocolo_id):
    """
    Vista para editar un protocolo existente
    FASE 2 UPDATE: 
    - Admin: puede editar siempre
    - Encargado: puede editar SOLO si estado='borrador'
    - Evaluador: si tiene is_staff, puede editar siempre
    """
    protocolo = get_object_or_404(Protocolo, id=protocolo_id)
    hospital = protocolo.hospital
    
    # Validar permisos de edición
    es_staff = request.user.is_staff or request.user.is_superuser
    es_encargado = hasattr(request.user, 'perfil') and request.user.perfil.rol == 'encargado'
    
    # Si no es staff y es encargado, validar que esté en borrador
    if not es_staff and es_encargado:
        if protocolo.estado != 'borrador':
            messages.error(
                request,
                f'❌ Solo puedes editar protocolos en estado "Borrador". '
                f'Este protocolo está en "{protocolo.get_estado_display()}".'
            )
            return redirect('lista_protocolos', hospital_id=hospital.id)
    elif not es_staff:
        # No es staff ni encargado
        messages.error(request, 'No tienes permisos para editar protocolos.')
        return redirect('lista_protocolos', hospital_id=hospital.id)
    
    if request.method == 'POST':
        form = ProtocoloForm(request.POST, request.FILES, instance=protocolo, hospital=hospital)
        if form.is_valid():
            protocolo = form.save(commit=False)
            
            # Detectar formato automáticamente si se cargó un nuevo archivo
            archivo_actualizado = False
            if 'archivo' in request.FILES:
                archivo_actualizado = True
                nombre_archivo = protocolo.archivo.name.lower()
                if nombre_archivo.endswith('.pdf'):
                    protocolo.formato = 'pdf'
                elif nombre_archivo.endswith(('.doc', '.docx')):
                    protocolo.formato = 'doc'
                elif nombre_archivo.endswith(('.xlsx', '.xls')):
                    protocolo.formato = 'xlsx'
                else:
                    protocolo.formato = 'otros'
            
            protocolo.save()  # Esto guardará con la fecha preservada
            
            # Guardar archivo de indicadores si se envió
            if 'archivo_indicadores' in request.FILES:
                protocolo.archivo_indicadores = request.FILES['archivo_indicadores']
                protocolo.save()
            
            # Si se actualizó el archivo, crear nueva ProtocoloVersion
            if archivo_actualizado:
                # Incrementar versión (ej: 1.0 → 1.1 o 1.1 → 2.0)
                partes = protocolo.version_activa.split('.')
                partes[1] = str(int(partes[1]) + 1)
                nueva_version = '.'.join(partes)
                protocolo.version_activa = nueva_version
                protocolo.save()
                
                # Crear ProtocoloVersion
                ProtocoloVersion.objects.create(
                    protocolo=protocolo,
                    numero_version=nueva_version,
                    archivo=protocolo.archivo,
                    cambios=form.cleaned_data.get('descripcion', 'Versión actualizada'),
                    creado_por=request.user,
                    activo=True
                )
                
                # Reiniciar estado a 'en_revision' si se actualizó
                protocolo.estado = 'en_revision'
                protocolo.save()
            
            messages.success(request, f'✅ Protocolo "{protocolo.titulo}" actualizado exitosamente.')
            return redirect('lista_protocolos', hospital_id=hospital.id)
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = ProtocoloForm(instance=protocolo, hospital=hospital)
    
    return render(request, 'hospitales/editar_protocolo.html', {
        'hospital': hospital,
        'protocolo': protocolo,
        'form': form,
    })


@login_required
def eliminar_protocolo(request, protocolo_id):
    """
    Elimina un protocolo (solo admin, staff o quien lo cargó)
    """
    protocolo = get_object_or_404(Protocolo, id=protocolo_id)
    hospital_id = protocolo.hospital_id
    
    # FASE 3: Verificar permisos - Solo Admin/Evaluador pueden eliminar (NO Encargado)
    is_admin = request.user.is_staff or request.user.is_superuser
    is_evaluador = hasattr(request.user, 'perfil') and request.user.perfil.rol == 'evaluador'
    
    # Encargado NO puede eliminar protocolos
    is_encargado = hasattr(request.user, 'perfil') and request.user.perfil.rol == 'encargado'
    if is_encargado:
        messages.error(request, '❌ Los "Encargados" no tienen permiso para eliminar protocolos.')
        return redirect('lista_protocolos', hospital_id=hospital_id)
    
    # Solo Admin o Evaluador
    if not (is_admin or is_evaluador):
        messages.error(request, 'No tienes permisos para eliminar este protocolo.')
        return redirect('lista_protocolos', hospital_id=hospital_id)
    
    if request.method == 'POST':
        titulo = protocolo.titulo
        
        # Eliminar archivo si existe
        if protocolo.archivo and os.path.exists(protocolo.archivo.path):
            try:
                os.remove(protocolo.archivo.path)
            except Exception as e:
                print(f"Error al eliminar archivo: {e}")
        
        # Marcar como inactivo en lugar de eliminar (soft delete)
        protocolo.activo = False
        protocolo.save()
        
        messages.success(request, f'✅ Protocolo "{titulo}" eliminado exitosamente.')
        return redirect('lista_protocolos', hospital_id=hospital_id)
    
    return render(request, 'hospitales/eliminar_protocolo.html', {
        'protocolo': protocolo,
        'hospital_id': hospital_id,
    })


@login_required
def cambiar_estado_protocolo(request, protocolo_id):
    """
    FASE 2: Cambiar estado del protocolo (solo Evaluador/Admin)
    Flujo: Borrador → En Revisión → Aprobado
    
    Permisos:
    - Encargado: NO puede cambiar estado
    - Evaluador/Admin: Pueden cambiar a 'en_revision' o 'aprobado'
    """
    protocolo = get_object_or_404(Protocolo, id=protocolo_id)
    hospital_id = protocolo.hospital_id
    
    # Verificar permisos: Solo Evaluador/Admin (NO Encargado)
    if hasattr(request.user, 'perfil'):
        if request.user.perfil.rol == 'encargado':
            messages.error(request, '❌ Los "Encargados" no pueden cambiar el estado de protocolos.')
            return redirect('lista_protocolos', hospital_id=hospital_id)
    
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, '❌ No tienes permisos para cambiar el estado de protocolos.')
        return redirect('lista_protocolos', hospital_id=hospital_id)
    
    if request.method == 'POST':
        nuevo_estado = request.POST.get('nuevo_estado')
        observacion = request.POST.get('observacion', '').strip()
        
        # Validar transiciones permitidas
        transiciones_permitidas = {
            'borrador': ['en_revision'],
            'en_revision': ['borrador', 'aprobado'],
            'aprobado': ['en_revision'],  # Permitir regresar a revisión si hay cambios
        }
        
        if nuevo_estado not in transiciones_permitidas.get(protocolo.estado, []):
            messages.error(
                request,
                f'❌ Transición no permitida: {protocolo.estado.upper()} → {nuevo_estado.upper()}'
            )
            return redirect('lista_protocolos', hospital_id=hospital_id)
        
        # Validar observación requerida cuando se cambia a Borrador
        if nuevo_estado == 'borrador' and not observacion:
            messages.error(
                request,
                '❌ Debes proporcionar una observación cuando cambias el protocolo a Borrador.'
            )
            return render(request, 'hospitales/cambiar_estado_protocolo.html', {
                'protocolo': protocolo,
                'hospital_id': hospital_id,
                'nuevo_estado': nuevo_estado,
                'observacion': observacion,
                'requiere_observacion': nuevo_estado == 'borrador'
            })
        
        # Cambiar estado
        estado_anterior = protocolo.estado
        protocolo.estado = nuevo_estado
        protocolo.save()
        
        # Registrar observación si la hay
        if observacion:
            from hospitales.models import ObservacionProtocolo
            ObservacionProtocolo.objects.create(
                protocolo=protocolo,
                estado_anterior=estado_anterior,
                estado_nuevo=nuevo_estado,
                observacion=observacion,
                registrado_por=request.user
            )
        
        # Log de auditoría
        estado_labels = {
            'borrador': 'Borrador',
            'en_revision': 'En Revisión',
            'aprobado': 'Aprobado'
        }
        
        messages.success(
            request,
            f'✅ Protocolo "{protocolo.titulo}" cambió de {estado_labels[estado_anterior]} a {estado_labels[nuevo_estado]}'
        )
        return redirect('lista_protocolos', hospital_id=hospital_id)
    
    # GET: Mostrar formulario simple
    return render(request, 'hospitales/cambiar_estado_protocolo.html', {
        'protocolo': protocolo,
        'hospital_id': hospital_id,
        'requiere_observacion': False,
    })


@login_required
def detalle_protocolo(request, protocolo_id):
    """
    Muestra el detalle completo de un protocolo con sus observaciones
    Visible para usuarios encargados para ver por qué el protocolo fue devuelto a borrador
    """
    protocolo = get_object_or_404(Protocolo, id=protocolo_id)
    hospital_id = protocolo.hospital_id
    
    # Verificar acceso
    if not (request.user.is_staff or request.user.is_superuser or 
            hasattr(request.user, 'perfil')):
        messages.error(request, 'No tienes permisos para ver este protocolo.')
        return redirect('lista_protocolos', hospital_id=hospital_id)
    
    # Obtener observaciones ordenadas por fecha descendente
    observaciones = protocolo.observaciones.all().order_by('-fecha_registro')
    
    # Determinar permisos de edición
    es_staff = request.user.is_staff or request.user.is_superuser
    es_encargado = hasattr(request.user, 'perfil') and request.user.perfil.rol == 'encargado'
    puede_editar = False
    
    if es_staff:
        # Staff (admin/evaluador) puede editar siempre
        puede_editar = True
    elif es_encargado and protocolo.estado == 'borrador':
        # Encargado puede editar solo si está en borrador
        puede_editar = True
    
    return render(request, 'hospitales/detalle_protocolo.html', {
        'protocolo': protocolo,
        'hospital_id': hospital_id,
        'observaciones': observaciones,
        'puede_cambiar_estado': es_staff,
        'puede_editar': puede_editar,
    })


@login_required
def protocolo_versiones(request, protocolo_id):
    """
    FASE 2: Mostrar historial de versiones de un protocolo
    """
    protocolo = get_object_or_404(Protocolo, id=protocolo_id)
    hospital_id = protocolo.hospital_id
    
    # Verificar acceso (usuario autenticado del hospital)
    if not (request.user.is_staff or request.user.is_superuser or 
            (hasattr(request.user, 'perfil') and request.user.perfil.institucion == protocolo.hospital)):
        messages.error(request, '❌ No tienes permiso para ver el historial de este protocolo.')
        return redirect('lista_protocolos', hospital_id=hospital_id)
    
    # Obtener todas las versiones del protocolo
    versiones = protocolo.versiones.all()  # related_name='versiones' en ProtocoloVersion
    
    return render(request, 'hospitales/protocolo_versiones.html', {
        'protocolo': protocolo,
        'protocolos_versiones': versiones,
        'hospital_id': hospital_id,
    })


@login_required
def auditlog_object_history(request, content_type_id, object_id):
    """
    Vista para mostrar el historial de cambios de un objeto específico.
    Muestra todos los cambios de auditoría para ese objeto.
    """
    content_type = get_object_or_404(ContentType, pk=content_type_id)
    
    # Obtener todos los cambios del objeto
    logs = AuditLog.objects.filter(
        content_type=content_type,
        object_id=object_id
    ).select_related('user', 'content_type').order_by('-timestamp')
    
    # Agrupar por fecha para visualización
    from itertools import groupby
    from datetime import datetime
    
    logs_by_date = {}
    for log in logs:
        date_key = log.timestamp.date()
        if date_key not in logs_by_date:
            logs_by_date[date_key] = []
        logs_by_date[date_key].append(log)
    
    # Convertir a lista ordenada
    logs_grouped = []
    for date_key in sorted(logs_by_date.keys(), reverse=True):
        logs_grouped.append({
            'date': date_key,
            'changes': logs_by_date[date_key]
        })
    
    context = {
        'content_type': content_type,
        'object_id': object_id,
        'logs': logs,
        'logs_grouped': logs_grouped,
        'total_changes': logs.count(),
    }
    
    return render(request, 'hospitales/auditlog_history.html', context)


@staff_member_required
def auditlog_dashboard(request):
    """
    Dashboard de resumen para visualizar estadísticas de auditoría.
    Muestra: cambios recientes, top usuarios, modelos más modificados, etc.
    """
    from django.db.models import Count, Q
    from datetime import timedelta
    from django.utils import timezone
    
    # Últimas 7 días
    seven_days_ago = timezone.now() - timedelta(days=7)
    
    # Cambios totales
    total_logs = AuditLog.objects.count()
    logs_7days = AuditLog.objects.filter(timestamp__gte=seven_days_ago).count()
    logs_today = AuditLog.objects.filter(timestamp__date=timezone.now().date()).count()
    
    # Por acción
    by_action = AuditLog.objects.values('action').annotate(count=Count('id')).order_by('-count')
    
    # Top usuarios
    top_users = AuditLog.objects.filter(
        user__isnull=False
    ).values('user__username').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    # Modelos más modificados
    top_models = AuditLog.objects.values('content_type__model').annotate(
        count=Count('id')
    ).order_by('-count')[:10]
    
    # Cambios recientes
    recent_logs = AuditLog.objects.select_related(
        'user', 'content_type'
    ).order_by('-timestamp')[:20]
    
    # Cambios por día (últimos 30 días)
    logs_by_day = []
    for i in range(30):
        day = timezone.now().date() - timedelta(days=i)
        count = AuditLog.objects.filter(timestamp__date=day).count()
        logs_by_day.insert(0, {'date': day, 'count': count})
    
    context = {
        'total_logs': total_logs,
        'logs_7days': logs_7days,
        'logs_today': logs_today,
        'by_action': by_action,
        'top_users': top_users,
        'top_models': top_models,
        'recent_logs': recent_logs,
        'logs_by_day': logs_by_day,
    }
    
    return render(request, 'hospitales/auditlog_dashboard.html', context)


# ==================== FASE 3: EVALUACIONES - SELECTOR DE ÁMBITOS ====================

@require_hospital_access
def marcar_evaluaciones_ambito(request, hospital_id, ambito_id):
    """
    FASE 3: Endpoint para que Evaluador seleccione qué estándares de un ámbito serán evaluados.
    
    Flujo:
    1. Evaluador accede a página de ámbito
    2. Ve checkboxes con todos los estándares
    3. Selecciona cuáles marcará para evaluar
    4. Al hacer click en "Marcar para Evaluar", se crean registros de Evaluacion con estado='en_progreso'
    
    Permisos:
    - Solo Evaluador/Admin (NO Encargado)
    
    Método: POST
    Parámetros:
    - hospital_id: ID del hospital
    - ambito_id: ID del ámbito
    - estandar_ids: Lista de IDs de estándares a marcar (comma-separated o JSON)
    """
    # 1. Validar permisos: Solo Evaluador/Admin (NO Encargado)
    if hasattr(request.user, 'perfil'):
        if request.user.perfil.rol == 'encargado':
            return JsonResponse({
                'success': False,
                'error': 'Los "Encargados" no pueden marcar evaluaciones.'
            }, status=403)
    
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({
            'success': False,
            'error': 'No tienes permisos para marcar evaluaciones.'
        }, status=403)
    
    # 2. Validar que el método sea POST
    if request.method != 'POST':
        return JsonResponse({
            'success': False,
            'error': 'Método no permitido. Usa POST.'
        }, status=405)
    
    # 3. Obtener hospital y ámbito
    hospital = get_object_or_404(Hospital, id=hospital_id)
    ambito = get_object_or_404(Ambito, id=ambito_id)
    
    # 4. Obtener lista de estandar_ids
    estandar_ids_param = request.POST.get('estandar_ids', '').strip()
    
    if not estandar_ids_param:
        return JsonResponse({
            'success': False,
            'error': 'No se envió lista de estándares.'
        }, status=400)
    
    # Parsear lista (puede ser comma-separated o JSON array)
    try:
        if estandar_ids_param.startswith('['):
            import json
            estandar_ids = json.loads(estandar_ids_param)
        else:
            estandar_ids = [int(x.strip()) for x in estandar_ids_param.split(',') if x.strip()]
    except (ValueError, json.JSONDecodeError):
        return JsonResponse({
            'success': False,
            'error': 'Formato de lista de estándares inválido.'
        }, status=400)
    
    # 5. Crear o actualizar Evaluacion para cada estándar con estado='en_progreso'
    fecha_hoy = timezone.now().date()
    created_count = 0
    updated_count = 0
    errors = []
    
    for estandar_id in estandar_ids:
        try:
            estandar = Estandar.objects.get(id=estandar_id, ambito=ambito)
            
            evaluacion, created = Evaluacion.objects.get_or_create(
                hospital=hospital,
                estandar=estandar,
                fecha_evaluacion=fecha_hoy,
                defaults={
                    'evaluador': request.user,
                    'estado': 'en_progreso',  # Nuevo estado: marcado para evaluar
                    'porcentaje_avanzado': 0.00,
                }
            )
            
            # Si ya existe y no está en progreso, actualizar
            if not created and evaluacion.estado != 'en_progreso':
                evaluacion.estado = 'en_progreso'
                evaluacion.evaluador = request.user  # Actualizar evaluador
                evaluacion.save()
                updated_count += 1
            elif created:
                created_count += 1
                
        except Estandar.DoesNotExist:
            errors.append(f"Estándar {estandar_id} no encontrado en ámbito {ambito.sigla}")
        except Exception as e:
            errors.append(f"Error al procesar estándar {estandar_id}: {str(e)}")
    
    # 6. Retornar respuesta
    total_procesados = created_count + updated_count
    
    if total_procesados == 0:
        return JsonResponse({
            'success': False,
            'error': f'No se marcaron evaluaciones. Errores: {errors}',
            'details': errors
        }, status=400)
    
    return JsonResponse({
        'success': True,
        'message': f'✅ {created_count} nuevas evaluaciones creadas y {updated_count} actualizadas.',
        'created': created_count,
        'updated': updated_count,
        'total': total_procesados,
        'errors': errors if errors else None
    })


@require_http_methods(["POST"])
@require_hospital_access
def desmarcar_evaluaciones_ambito(request, hospital_id, ambito_id):
    """
    FASE 3: Endpoint para desmarcar estándares que NO serán evaluados.
    Elimina registros de Evaluacion con estado='en_progreso' (solo si no hay datos).
    
    Permisos: Solo Evaluador/Admin (NO Encargado)
    """
    # 1. Validar permisos
    if hasattr(request.user, 'perfil'):
        if request.user.perfil.rol == 'encargado':
            return JsonResponse({
                'success': False,
                'error': 'Los "Encargados" no pueden desmarcar evaluaciones.'
            }, status=403)
    
    if not (request.user.is_staff or request.user.is_superuser):
        return JsonResponse({
            'success': False,
            'error': 'No tienes permisos para desmarcar evaluaciones.'
        }, status=403)
    
    # 2. Obtener hospital y ámbito
    hospital = get_object_or_404(Hospital, id=hospital_id)
    ambito = get_object_or_404(Ambito, id=ambito_id)
    
    # 3. Obtener lista de estandar_ids
    estandar_ids_param = request.POST.get('estandar_ids', '').strip()
    
    if not estandar_ids_param:
        return JsonResponse({
            'success': False,
            'error': 'No se envió lista de estándares.'
        }, status=400)
    
    # Parsear lista
    try:
        if estandar_ids_param.startswith('['):
            import json
            estandar_ids = json.loads(estandar_ids_param)
        else:
            estandar_ids = [int(x.strip()) for x in estandar_ids_param.split(',') if x.strip()]
    except (ValueError, json.JSONDecodeError):
        return JsonResponse({
            'success': False,
            'error': 'Formato de lista de estándares inválido.'
        }, status=400)
    
    # 4. Eliminar Evaluacion records que están en 'en_progreso' y sin datos
    fecha_hoy = timezone.now().date()
    deleted_count = 0
    skipped = []
    
    for estandar_id in estandar_ids:
        try:
            estandar = Estandar.objects.get(id=estandar_id, ambito=ambito)
            
            # Buscar evaluación de hoy
            evaluacion = Evaluacion.objects.filter(
                hospital=hospital,
                estandar=estandar,
                fecha_evaluacion=fecha_hoy,
                estado='en_progreso'
            ).first()
            
            if evaluacion:
                # Solo eliminar si no tiene datos (porcentaje_avanzado=0 y sin observaciones)
                if evaluacion.porcentaje_avanzado == 0 and not evaluacion.observaciones:
                    evaluacion.delete()
                    deleted_count += 1
                else:
                    skipped.append(f"{estandar.codigo} (tiene datos)")
                    
        except Estandar.DoesNotExist:
            pass
        except Exception as e:
            skipped.append(f"{estandar_id}: {str(e)}")
    
    # 5. Retornar respuesta
    return JsonResponse({
        'success': True,
        'message': f'✅ {deleted_count} evaluaciones eliminadas.',
        'deleted': deleted_count,
        'skipped_count': len(skipped),
        'skipped': skipped if skipped else None
    })



# ==================== VISTAS AJAX PARA CASCADING SELECTS EN PROTOCOLO ====================

@require_http_methods(["GET"])
@login_required
@require_http_methods(["GET"])
@login_required
def obtener_estandares_por_ambito(request):
    """
    Endpoint AJAX para obtener estándares filtrados por ámbito.
    
    Parámetros GET:
    - ambito_id (required): ID del ámbito para filtrar
    
    Respuesta JSON:
    [
        {"id": 1, "codigo": "1.1", "descripcion": "Descripción del estándar"},
        ...
    ]
    """
    ambito_id = request.GET.get('ambito_id')
    
    if not ambito_id:
        return JsonResponse([], safe=False)
    
    try:
        estandares = Estandar.objects.filter(
            ambito_id=ambito_id
        ).values('id', 'codigo', 'descripcion').order_by('codigo')
        
        return JsonResponse(list(estandares), safe=False)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["GET"])
@login_required
def obtener_elementos_medibles_por_estandar(request):
    """
    Endpoint AJAX para obtener elementos medibles filtrados por estándar.
    
    Parámetros GET:
    - estandar_id (required): ID del estándar para filtrar
    
    Respuesta JSON:
    [
        {"id": 1, "codigo": "1.1.1", "texto": "Texto del elemento medible"},
        ...
    ]
    """
    estandar_id = request.GET.get('estandar_id')
    
    if not estandar_id:
        return JsonResponse([], safe=False)
    
    try:
        elementos = ElementoMedible.objects.filter(
            estandar_id=estandar_id
        ).order_by('orden')
        
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"Buscando elementos para estandar_id={estandar_id}, encontrados: {elementos.count()}")
        
        result = []
        for elemento in elementos:
            try:
                codigo = elemento.get_codigo_elemento()
            except Exception as e:
                codigo = f"ERROR: {str(e)}"
            
            result.append({
                'id': elemento.id,
                'codigo': codigo,
                'texto': elemento.texto[:100] if len(elemento.texto) > 100 else elemento.texto
            })
        
        logger.info(f"Retornando {len(result)} elementos")
        return JsonResponse(result, safe=False)
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error en obtener_elementos_medibles_por_estandar: {str(e)}", exc_info=True)
        return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["GET"])
@login_required
def obtener_procedimientos_por_elemento(request):
    """
    Endpoint AJAX para obtener procedimientos filtrados por elemento medible.
    
    Parámetros GET:
    - elemento_id (required): ID del elemento medible para filtrar
    
    Respuesta JSON:
    [
        {"id": 1, "numero": 1, "codigo": "1.1.1", "descripcion": "Descripción del procedimiento"},
        ...
    ]
    """
    elemento_id = request.GET.get('elemento_id')
    
    if not elemento_id:
        return JsonResponse([], safe=False)
    
    try:
        from .models import ElementoMedibleProcedimiento
        procedimientos = ElementoMedibleProcedimiento.objects.filter(
            elemento_medible_id=elemento_id,
            activo=True
        ).order_by('numero_procedimiento')
        
        import logging
        logger = logging.getLogger(__name__)
        logger.info(f"Buscando procedimientos para elemento_id={elemento_id}, encontrados: {procedimientos.count()}")
        
        result = []
        for proc in procedimientos:
            try:
                codigo = proc.get_codigo_completo()
            except Exception as e:
                codigo = f"ERROR: {str(e)}"
            
            result.append({
                'id': proc.id,
                'numero': proc.numero_procedimiento,
                'codigo': codigo,
                'descripcion': proc.descripcion if proc.descripcion else f'Procedimiento {proc.numero_procedimiento}'
            })
        
        logger.info(f"Retornando {len(result)} procedimientos")
        return JsonResponse(result, safe=False)
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"Error en obtener_procedimientos_por_elemento: {str(e)}", exc_info=True)
        return JsonResponse({'error': str(e)}, status=400)