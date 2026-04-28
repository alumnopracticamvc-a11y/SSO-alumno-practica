"""
Vistas para gestionar Indicadores de Desempeño Cuantitativos
"""

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib import messages
from django.views.generic import (
    CreateView, UpdateView, DeleteView
)
from django.urls import reverse_lazy
from django.db.models import Avg, Count, Q, Prefetch, Max
from django.http import JsonResponse, HttpResponseForbidden
from datetime import date, timedelta
import logging
from decimal import Decimal
from threading import Thread, Event
import time
from .models import (
    Indicador, EvaluacionIndicador, 
    Hospital, Estandar, Protocolo
)
from .forms import (
    IndicadorForm, EvaluacionIndicadorForm
)
from .pdf_extractor import extraer_datos_indicador_pdf, validar_extraccion

logger = logging.getLogger(__name__)


def ejecutar_con_timeout(func, timeout_segundos, *args, **kwargs):
    """Ejecuta una función con timeout (para procesos largos como PDF)"""
    resultado = [None]
    excepcion = [None]
    
    def target():
        try:
            resultado[0] = func(*args, **kwargs)
        except Exception as e:
            excepcion[0] = e
    
    thread = Thread(target=target, daemon=False)
    thread.start()
    thread.join(timeout=timeout_segundos)
    
    if thread.is_alive():
        # El thread aún está corriendo
        logger.warning(f"Timeout en {func.__name__} después de {timeout_segundos} segundos")
        raise TimeoutError(f"La operación excedió {timeout_segundos} segundos")
    
    if excepcion[0]:
        raise excepcion[0]
    
    return resultado[0]


def usuario_tiene_rol(usuario, roles):
    """Revisa el rol de perfil del usuario."""
    if not hasattr(usuario, 'perfil'):
        return False
    return usuario.perfil.rol in roles


def es_admin(usuario):
    return usuario.is_staff or usuario.is_superuser or usuario_tiene_rol(usuario, ['admin'])


def es_evaluador(usuario):
    return usuario_tiene_rol(usuario, ['evaluador'])


def es_encargado(usuario):
    return usuario_tiene_rol(usuario, ['encargado'])


def es_admin_o_evaluador(usuario):
    return es_admin(usuario) or es_evaluador(usuario)


def es_admin_evaluador_o_encargado(usuario):
    """Verificar si el usuario es admin, evaluador o encargado"""
    return es_admin_o_evaluador(usuario) or es_encargado(usuario)


@login_required
def indicadores_dashboard(request):
    """
    Dashboard principal de indicadores
    Muestra resumen EXCLUSIVO del hospital del usuario, O de un hospital específico si es ADMIN
    
    GET Parameters:
    - hospital_id: (opcional) Para admin, permite ver dashboard de otro hospital
    
    Restricción: El usuario solo puede ver indicadores de su hospital asignado (a menos que sea admin)
    """
    # Obtener hospital del usuario
    try:
        hospital_usuario = request.user.perfil.institucion
    except (AttributeError, TypeError):
        hospital_usuario = None
    
    # Verificar si es admin (puede ver cualquier hospital)
    es_admin_usuario = es_admin(request.user)
    
    # Parámetro hospital_id desde GET (solo para admin)
    hospital_id_param = request.GET.get('hospital_id')
    hospital = None
    
    # Si hay parámetro hospital_id y es admin, usarlo
    if hospital_id_param and es_admin_usuario:
        try:
            hospital = Hospital.objects.get(id=hospital_id_param, activo=True)
        except Hospital.DoesNotExist:
            messages.error(request, 'Hospital no encontrado')
            return redirect('indicadores_dashboard')
    else:
        # Usar el hospital del usuario si está asignado
        if hospital_usuario:
            hospital = hospital_usuario
        else:
            messages.error(request, '❌ Tu perfil no está asignado a ningún hospital. Contacta al administrador.')
            return redirect('lista_hospitales')
    
    # =========== ACCESO EXCLUSIVO POR HOSPITAL ===========
    # El usuario SOLO ve indicadores de su propio hospital (a menos que sea admin)
    if not es_admin_usuario and hospital != hospital_usuario:
        messages.error(request, '❌ No tienes permiso para ver indicadores de otro hospital')
        return redirect('indicadores_dashboard')
    
    # Indicadores del hospital ÚNICAMENTE
    indicadores = Indicador.objects.filter(
        activo=True,
        hospital=hospital  # FILTRO CRÍTICO: Solo del hospital seleccionado
    ).select_related('estandar', 'estandar__ambito')
    
    # Obtener ámbitos únicos del hospital (a través de sus indicadores)
    ambitos_hospital = set()
    for indicador in indicadores:
        if indicador.estandar and indicador.estandar.ambito:
            ambitos_hospital.add(indicador.estandar.ambito)
    
    # Ordenar ámbitos por orden y nombre
    ambitos_hospital = sorted(ambitos_hospital, key=lambda a: (a.orden, a.nombre))
    
    # Parámetro de filtro por ámbito (puede ser múltiple: ?ambito=1&ambito=2)
    ambitos_seleccionados = request.GET.getlist('ambito')
    if ambitos_seleccionados:
        try:
            ambitos_ids = [int(a) for a in ambitos_seleccionados]
            indicadores = indicadores.filter(estandar__ambito__id__in=ambitos_ids)
        except (ValueError, TypeError):
            pass
    
    # Evaluaciones del hospital ÚNICAMENTE
    evaluaciones_recientes = EvaluacionIndicador.objects.filter(
        hospital=hospital  # FILTRO CRÍTICO: Solo evaluaciones del hospital seleccionado
    ).select_related(
        'hospital', 'indicador', 'evaluador'
    ).order_by('-fecha_evaluacion')[:10]
    
    # Estadísticas locales (solo del hospital)
    stats = {
        'total_indicadores': indicadores.count(),
        'total_evaluaciones': EvaluacionIndicador.objects.filter(hospital=hospital).count(),
        'evaluaciones_completadas': EvaluacionIndicador.objects.filter(
            hospital=hospital
        ).exclude(valor_calculado=None).count(),
    }
    
    # En el dashboard, mostrar solo los últimos 3 indicadores creados
    indicadores_display = indicadores.order_by('-id')[:3]
    
    context = {
        'hospital': hospital,
        'indicadores': indicadores_display,
        'evaluaciones_recientes': evaluaciones_recientes,
        'stats': stats,
        'ambitos_hospital': ambitos_hospital,
        'ambitos_seleccionados': [int(a) for a in ambitos_seleccionados] if ambitos_seleccionados else [],
    }
    
    return render(request, 'hospitales/indicadores_dashboard.html', context)


@login_required
def lista_indicadores(request):
    """
    Listado de indicadores del hospital actual del usuario
    Si es ADMIN: muestra todos los indicadores (o filtrados por hospital_id si se especifica)
    Si es usuario normal: solo muestra indicadores del hospital del usuario
    Con filtros por estándar y periodicidad
    """
    # Detectar si es admin
    es_admin_usuario = es_admin(request.user)
    
    # Obtener hospital del usuario
    try:
        hospital_usuario = request.user.perfil.institucion
    except (AttributeError, TypeError):
        hospital_usuario = None
    
    # Para admin: permitir filtro por hospital_id. Para usuarios normales: usar su hospital
    hospital_id_param = request.GET.get('hospital_id')
    if es_admin_usuario and hospital_id_param:
        try:
            hospital_usuario = Hospital.objects.get(id=hospital_id_param, activo=True)
        except Hospital.DoesNotExist:
            messages.error(request, 'Hospital no encontrado')
            return redirect('indicador_lista')
    
    # Si no es admin y no tiene hospital, mostrar error
    if not es_admin_usuario and not hospital_usuario:
        messages.error(request, '❌ Tu perfil no está asignado a ningún hospital. Contacta al administrador.')
        return redirect('lista_hospitales')
    
    # Filtros
    estandar_id = request.GET.get('estandar_id')
    periodicidad = request.GET.get('periodicidad')
    
    # Construir query con filtros
    if es_admin_usuario and not hospital_usuario:
        # Admin sin hospital específico: mostrar TODOS los indicadores
        indicadores = Indicador.objects.filter(activo=True)
    else:
        # Usuario normal o admin con hospital específico
        indicadores = Indicador.objects.filter(
            activo=True,
            hospital=hospital_usuario  # Del hospital específico
        )
    
    indicadores = indicadores.select_related('estandar').prefetch_related(
        Prefetch(
            'evaluaciones',
            queryset=EvaluacionIndicador.objects.order_by('-fecha_evaluacion'),
            to_attr='evaluaciones_ordenadas'
        )
    )
    
    if estandar_id:
        indicadores = indicadores.filter(estandar_id=estandar_id)
    
    if periodicidad:
        indicadores = indicadores.filter(periodicidad=periodicidad)
    
    # Ordenar por código
    indicadores = indicadores.order_by('codigo')
    
    # Agregar count de evaluaciones y resumen del último resultado
    indicadores_list = list(indicadores)
    indicadores_con_stats = []
    for indicador in indicadores_list:
        stats = {
            'indicador': indicador,
            'num_evaluaciones': len(indicador.evaluaciones_ordenadas),
            'ultima_evaluacion': indicador.evaluaciones_ordenadas[0] if indicador.evaluaciones_ordenadas else None,
            'evaluado': bool(indicador.evaluaciones_ordenadas),
            'num_dimensiones': getattr(indicador, 'num_dimensiones', 1),  # Default 1 si no existe
        }
        if stats['ultima_evaluacion']:
            stats['ultimo_resultado'] = stats['ultima_evaluacion'].valor_calculado
            stats['ultimo_estado'] = stats['ultima_evaluacion'].get_status_display()
            stats['ultima_fecha'] = stats['ultima_evaluacion'].fecha_evaluacion
        else:
            stats['ultimo_resultado'] = None
            stats['ultimo_estado'] = None
            stats['ultima_fecha'] = None
        indicadores_con_stats.append(stats)
    
    # Obtener estándares para filtro
    estándares = Estandar.objects.all().order_by('codigo')
    
    # Obtener hospitales para selector (solo si es admin)
    hospitales_disponibles = []
    if es_admin_usuario:
        hospitales_disponibles = Hospital.objects.filter(activo=True).order_by('nombre')
    
    context = {
        'indicadores': indicadores_con_stats,
        'estándares': estándares,
        'periodicidades': Indicador.PERIODICIDAD_CHOICES,
        'estandar_id_selected': estandar_id,
        'periodicidad_selected': periodicidad,
        'hospital': hospital_usuario,
        'hospitales_disponibles': hospitales_disponibles,
        'es_admin': es_admin_usuario,
    }
    
    return render(request, 'hospitales/indicadores_lista.html', context)


@login_required
def detalle_indicador(request, indicador_id):
    """
    Vista detallada de un indicador
    Verifica que el usuario solo pueda ver indicadores de su hospital
    Muestra evaluaciones y estadísticas
    Puede recibir hospital_id como GET param para pre-selección
    """
    indicador = get_object_or_404(Indicador, id=indicador_id)
    
    # VERIFICACIÓN DE ACCESO: Solo si es su hospital o es admin
    try:
        hospital_usuario = request.user.perfil.institucion
    except (AttributeError, TypeError):
        hospital_usuario = None
    
    if not es_admin(request.user) and indicador.hospital != hospital_usuario:
        messages.error(request, '❌ No tienes permiso para ver indicadores de otro hospital')
        return redirect('indicador_lista')
    
    hospital_id = request.GET.get('hospital_id')
    hospital_actual = None
    
    if hospital_id:
        try:
            hospital_actual = Hospital.objects.get(id=hospital_id, activo=True)
        except Hospital.DoesNotExist:
            pass
    
    evaluaciones = indicador.evaluaciones.all().select_related('hospital', 'evaluador').order_by('-fecha_evaluacion')
    
    # Estadísticas del indicador
    if evaluaciones.exists():
        cumplidas = evaluaciones.filter(cumple=True).count()
        promedio = evaluaciones.aggregate(Avg('valor_calculado'))['valor_calculado__avg'] or 0
        stats = {
            'total_evaluaciones': evaluaciones.count(),
            'cumplidas': cumplidas,
            'porcentaje_cumplimiento': (cumplidas / evaluaciones.count() * 100) if evaluaciones.count() > 0 else 0,
            'promedio_valor': round(promedio, 2),
            'ultima_evaluacion': evaluaciones.first(),
        }
    else:
        stats = {
            'total_evaluaciones': 0,
            'cumplidas': 0,
            'porcentaje_cumplimiento': 0,
            'promedio_valor': 0,
            'ultima_evaluacion': None,
        }
    
    context = {
        'indicador': indicador,
        'hospital': hospital_actual,
        'hospital_id': hospital_id,
        'evaluaciones': evaluaciones[:20],  # Últimas 20 evaluaciones
        'stats': stats,
    }
    
    return render(request, 'hospitales/indicador_detalle.html', context)


@login_required
def evaluaciones_indicador(request, indicador_id):
    """
    Historial de evaluaciones de un indicador
    Solo muestra evaluaciones del hospital del indicador (o del hospital especificado si es admin)
    """
    indicador = get_object_or_404(Indicador, id=indicador_id)
    
    # VERIFICACIÓN DE ACCESO: Solo si es su hospital o es admin
    try:
        hospital_usuario = request.user.perfil.institucion
    except (AttributeError, TypeError):
        hospital_usuario = None
    
    if not es_admin(request.user) and indicador.hospital != hospital_usuario:
        messages.error(request, '❌ No tienes permiso para ver evaluaciones de otro hospital')
        return redirect('indicador_lista')
    
    # Determinar hospital para filtrar evaluaciones
    hospital_filtro = indicador.hospital  # Por defecto, hospital del indicador
    
    # Si es admin y especifica hospital_id, usar ese
    hospital_id = request.GET.get('hospital_id')
    if es_admin(request.user) and hospital_id:
        try:
            hospital_filtro = Hospital.objects.get(id=hospital_id, activo=True)
        except Hospital.DoesNotExist:
            hospital_filtro = indicador.hospital
    
    # Filtrar evaluaciones por indicador Y hospital
    evaluaciones = indicador.evaluaciones.filter(
        hospital=hospital_filtro
    ).select_related(
        'hospital', 'evaluador'
    ).order_by('-fecha_evaluacion')
    
    context = {
        'indicador': indicador,
        'hospital': hospital_filtro,
        'hospital_id': hospital_id,
        'evaluaciones': evaluaciones,
    }
    
    return render(request, 'hospitales/evaluaciones_indicador.html', context)


@login_required
def crear_evaluacion(request, indicador_id, hospital_id=None, protocolo_id=None):
    """
    Crear nueva evaluación para un indicador
    Detecta automáticamente el hospital del indicador.
    Soporta múltiples contextos:
    1. URL: /hospital/<id>/protocolo/<id>/indicador/<id>/evaluacion/registrar/
    2. URL: /hospital/<id>/indicadores/<id>/evaluacion/registrar/
    3. URL: /indicadores/<id>/evaluacion/registrar/ (obtiene hospital del indicador)
    4. URL: /indicadores/<id>/evaluacion/registrar/?hospital_id=22&protocolo_id=5
    """
    indicador = get_object_or_404(Indicador, id=indicador_id)
    
    # VERIFICACIÓN DE PERMISO: Solo admin o evaluador pueden crear evaluaciones
    if not es_admin_o_evaluador(request.user):
        messages.error(request, '❌ No tienes permiso para registrar evaluaciones')
        return redirect('indicador_detalle', indicador_id=indicador_id)

    try:
        hospital_usuario = request.user.perfil.institucion
    except (AttributeError, TypeError):
        hospital_usuario = None
    
    # Verificar hospital del indicador
    indicador_hospital = indicador.hospital
    if not es_admin(request.user) and indicador_hospital and indicador_hospital != hospital_usuario:
        messages.error(request, '❌ No tienes permiso para evaluar indicadores de otro hospital')
        return redirect('indicador_lista')
    
    hospital_actual = None
    protocolo_actual = None
    ambito_actual = None
    
    # PASO 1: Obtener hospital de múltiples fuentes (en orden de prioridad)
    # 1. Del parámetro de URL
    if hospital_id is None:
        hospital_id = request.GET.get('hospital_id')
    
    # 2. Del indicador (cada indicador está asignado a un hospital)
    if hospital_id is None and indicador.hospital:
        hospital_id = indicador.hospital.id
    
    # PASO 2: Validar y obtener el objeto Hospital
    if hospital_id:
        try:
            hospital_actual = Hospital.objects.get(id=hospital_id, activo=True)
        except Hospital.DoesNotExist:
            messages.error(request, 'Hospital no válido')
            return redirect('registrar_evaluacion', indicador_id=indicador_id)
    else:
        # Si aún no hay hospital, mostrar error
        messages.error(request, '❌ Este indicador no tiene un hospital asignado. Contacta al administrador.')
        return redirect('indicador_lista')
    
    # PASO 3: Obtener protocolo (opcional)
    if protocolo_id is None:
        protocolo_id = request.GET.get('protocolo_id')
    
    if protocolo_id:
        try:
            protocolo_actual = Protocolo.objects.get(id=protocolo_id)
            # Verificar que el protocolo pertenece al hospital
            if protocolo_actual.hospital != hospital_actual:
                messages.warning(request, 'El protocolo no pertenece a este hospital, pero continuaremos.')
                protocolo_actual = None
            # Obtener ámbito del protocolo
            if hasattr(protocolo_actual, 'ambito') and protocolo_actual.ambito:
                ambito_actual = protocolo_actual.ambito
        except Protocolo.DoesNotExist:
            protocolo_actual = None
    
    if request.method == 'POST':
        # Cuando se evalúa un indicador específico, el hospital está fijo
        # Crear formulario sin el campo hospital para evitar que se modifique
        form = EvaluacionIndicadorForm(request.POST, request.FILES)
        # Remover el campo hospital del formulario para POST
        if 'hospital' in form.fields:
            del form.fields['hospital']
        
        if form.is_valid():
            # Obtener datos del formulario sin guardar aún
            numerador = form.cleaned_data['numerador']
            denominador = form.cleaned_data['denominador']
            observaciones = form.cleaned_data.get('observaciones', '')
            evidencias = form.cleaned_data.get('evidencias', None)
            
            # Usar update_or_create para permitir actualización de evaluaciones existentes
            # Si ya existe evaluación para este indicador/hospital/fecha, se actualiza
            evaluacion, created = EvaluacionIndicador.objects.update_or_create(
                indicador=indicador,
                hospital=hospital_actual,  # HOSPITAL FIJO: del indicador
                fecha_evaluacion=form.cleaned_data['fecha_evaluacion'],
                defaults={
                    'numerador': numerador,
                    'denominador': denominador,
                    'observaciones': observaciones,
                    'evidencias': evidencias,
                    'evaluador': request.user,
                }
            )
            
            # Mostrar mensaje diferente según si fue creación o actualización
            if created:
                logger.info(
                    f"Evaluación creada: indicador_id={indicador.id}, "
                    f"hospital_id={hospital_actual.id}, usuario_id={request.user.id}, "
                    f"numerador={numerador}, denominador={denominador}, "
                    f"resultado={evaluacion.valor_calculado}%, cumple={evaluacion.cumple}"
                )
                messages.success(request, f'✅ Evaluación registrada: {evaluacion.valor_calculado}% - {"CUMPLE ✅" if evaluacion.cumple else "NO CUMPLE ❌"}')
            else:
                logger.info(
                    f"Evaluación actualizada: evaluacion_id={evaluacion.id}, "
                    f"usuario_id={request.user.id}, "
                    f"resultado={evaluacion.valor_calculado}%, cumple={evaluacion.cumple}"
                )
                messages.info(request, f'📝 Evaluación actualizada: {evaluacion.valor_calculado}% - {"CUMPLE ✅" if evaluacion.cumple else "NO CUMPLE ❌"}')
            
            return redirect('evaluaciones_indicador', indicador_id=indicador_id)
        else:
            mensajes_error = []
            for field, errors in form.errors.items():
                mensajes_error.extend([f"{field}: {error}" for error in errors])
            for error in mensajes_error:
                messages.error(request, error)
    else:
        # Para GET: crear formulario y remover el campo hospital
        form = EvaluacionIndicadorForm()
        # Remover el campo hospital ya que está fijo al del indicador
        if 'hospital' in form.fields:
            del form.fields['hospital']
    
    context = {
        'form': form,
        'indicador': indicador,
        'hospital': hospital_actual,
        'protocolo': protocolo_actual,
        'ambito': ambito_actual,
        'hospitales': Hospital.objects.filter(activo=True),  # Para mostrar info, no para seleccionar
    }
    
    return render(request, 'hospitales/registrar_evaluacion.html', context)


@login_required
def editar_evaluacion(request, evaluacion_id):
    """
    Editar evaluación: DESHABILITADO
    Las evaluaciones NO SE PUEDEN editar, solo se pueden eliminar.
    """
    evaluacion = get_object_or_404(EvaluacionIndicador, id=evaluacion_id)
    messages.error(request, '❌ No se pueden editar evaluaciones. Si cometiste un error, elimina la evaluación y crea una nueva.')
    return redirect('evaluaciones_indicador', indicador_id=evaluacion.indicador_id)


@login_required
def comparar_indicadores(request, hospital_id=None):
    """
    Comparar desempeño de indicadores entre hospitales
    Si se pasa hospital_id en la URL, se selecciona automáticamente
    Si el usuario no es admin, solo ve indicadores de su hospital
    """
    # Obtener hospital del usuario
    try:
        hospital_usuario = request.user.perfil.institucion
    except (AttributeError, TypeError):
        hospital_usuario = None
    
    if not hospital_usuario:
        messages.error(request, '❌ Tu perfil no está asignado a ningún hospital. Contacta al administrador.')
        return redirect('lista_hospitales')
    
    # Obtener hospital_id de la URL o del GET parameter
    if hospital_id is None:
        hospital_id = request.GET.get('hospital_id')
    
    # Inicializar hospital_actual = None para evitar UnboundLocalError
    hospital_actual = None
    
    # Si no es admin y intenta ver otro hospital, restricción
    if not es_admin(request.user) and hospital_id:
        if int(hospital_id) != hospital_usuario.id:
            messages.error(request, '❌ No tienes permiso para ver indicadores de otro hospital')
            return redirect('comparar_indicadores', hospital_id=hospital_usuario.id)
    
    # Si no es admin, mostrar solo su hospital
    if not es_admin(request.user) and hospital_id is None:
        hospital_id = hospital_usuario.id
    
    # Obtener hospital_actual si hospital_id está disponible
    if hospital_id:
        try:
            hospital_actual = Hospital.objects.get(id=hospital_id, activo=True)
        except Hospital.DoesNotExist:
            logger.warning(f"Hospital no encontrado: {hospital_id}")
            hospital_actual = None
    
    indicador_id = request.GET.get('indicador_id')
    fecha_inicio = request.GET.get('fecha_inicio')
    fecha_fin = request.GET.get('fecha_fin')
    
    # Si es admin, mostrar todos los hospitales; si no, solo el suyo
    if es_admin(request.user):
        hospitales = Hospital.objects.filter(activo=True)
    else:
        hospitales = Hospital.objects.filter(id=hospital_usuario.id, activo=True)
    
    # Indicadores del hospital (o todos si es admin)
    if es_admin(request.user):
        indicadores = Indicador.objects.filter(activo=True)
    else:
        indicadores = Indicador.objects.filter(activo=True, hospital=hospital_usuario)
    
    evaluaciones = EvaluacionIndicador.objects.all()
    
    if hospital_id:
        evaluaciones = evaluaciones.filter(hospital_id=hospital_id)
    
    if indicador_id:
        evaluaciones = evaluaciones.filter(indicador_id=indicador_id)
    
    if fecha_inicio:
        evaluaciones = evaluaciones.filter(fecha_evaluacion__gte=fecha_inicio)
    
    if fecha_fin:
        evaluaciones = evaluaciones.filter(fecha_evaluacion__lte=fecha_fin)
    
    evaluaciones = evaluaciones.select_related(
        'hospital', 'indicador'
    ).order_by('-fecha_evaluacion')
    
    # Obtener hospital object si existe hospital_id
    hospital_actual = None
    if hospital_id:
        try:
            hospital_actual = Hospital.objects.get(id=hospital_id)
        except Hospital.DoesNotExist:
            pass
    
    context = {
        'hospital': hospital_actual,  # Hospital actual (si existe)
        'hospitales': hospitales,
        'indicadores': indicadores,
        'evaluaciones': evaluaciones,
        'hospital_id_selected': hospital_id,
        'indicador_id_selected': indicador_id,
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin,
    }
    
    return render(request, 'hospitales/comparar_indicadores.html', context)


# ================== VISTAS PARA CREAR Y EDITAR INDICADORES ====================

class AdminOrEvaluatorRequiredMixin(UserPassesTestMixin):
    """Mixin para verificar si el usuario es admin o evaluador"""
    
    def test_func(self):
        return es_admin_o_evaluador(self.request.user)
    
    def handle_no_permission(self):
        messages.error(self.request, 'No tienes permiso para acceder a esta página')
        return redirect('indicador_lista')


class AdminEvaluadorOrEncargadoRequiredMixin(UserPassesTestMixin):
    """Mixin para verificar si el usuario es admin, evaluador o encargado
    
    Permitir que encargados también puedan crear y editar indicadores de su hospital.
    """
    
    def test_func(self):
        return es_admin_evaluador_o_encargado(self.request.user)
    
    def handle_no_permission(self):
        messages.error(self.request, 'No tienes permiso para acceder a esta página. Solo administradores, evaluadores y encargados pueden crear indicadores.')
        return redirect('indicador_lista')


class IndicadorCreateView(AdminEvaluadorOrEncargadoRequiredMixin, LoginRequiredMixin, CreateView):
    """Crear nuevo indicador
    
    Permitido para: Admin, Evaluador, Encargado
    Restricción: El indicador se asigna al hospital del usuario
    """
    model = Indicador
    form_class = IndicadorForm
    template_name = 'hospitales/indicador_form.html'
    # Cambiar success_url para que vaya al detalle del indicador creado
    success_url = None  # Lo manejaremos en form_valid
    
    def get_success_url(self):
        return reverse_lazy('indicador_detalle', kwargs={'indicador_id': self.object.id})
    
    def get_hospital(self):
        """Obtener el hospital según el parámetro GET o el perfil del usuario
        
        - Admin: puede usar hospital_id si está en GET params
        - Evaluador/Encargado: solo su hospital asignado
        """
        # Si hay parámetro hospital_id y es admin, usarlo
        hospital_id = self.request.GET.get('hospital_id')
        if hospital_id and es_admin(self.request.user):
            try:
                return Hospital.objects.get(id=hospital_id, activo=True)
            except Hospital.DoesNotExist:
                pass
        
        # Si no, usar el hospital del perfil del usuario
        return self.request.user.perfil.institucion
    
    def get_form(self, form_class=None):
        """Filtrar protocolos según el rol y hospital del usuario"""
        form = super().get_form(form_class)
        es_admin_usuario = es_admin(self.request.user)
        hospital_id_param = self.request.GET.get('hospital_id')
        
        if es_admin_usuario and not hospital_id_param:
            # Admin SOLO: ve TODOS los protocolos de TODOS los hospitales
            form.fields['protocolo'].queryset = Protocolo.objects.all()
        else:
            # Admin CON hospital_id específico o usuario regular: ver solo protocolos del hospital
            hospital = self.get_hospital()
            if hospital:
                form.fields['protocolo'].queryset = Protocolo.objects.filter(hospital=hospital)
            else:
                form.fields['protocolo'].queryset = Protocolo.objects.none()
        
        # Filtrar también estandares
        estandares = Estandar.objects.filter(ambito__isnull=False)
        form.fields['estandar'].queryset = estandares
        return form
    
    def form_valid(self, form):
        """Asignar el hospital automáticamente"""
        # Obtener el hospital
        hospital = self.get_hospital()
        
        # Si el usuario es admin/evaluador sin hospital asignado, usar el del protocolo seleccionado
        if not hospital and form.cleaned_data.get('protocolo'):
            protocolo = form.cleaned_data['protocolo']
            hospital = protocolo.hospital
        
        if not hospital:
            messages.error(self.request, 'No hay hospital seleccionado o asociado al protocolo. Contacta al administrador.')
            return self.form_invalid(form)
        
        # Asignar el hospital al indicador
        form.instance.hospital = hospital
        
        # Guardar
        response = super().form_valid(form)
        messages.success(self.request, f'Indicador "{form.instance.nombre}" (Código: {form.instance.codigo}) creado exitosamente en {hospital.nombre}')
        return response
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo'] = 'Crear Nuevo Indicador'
        context['boton'] = 'Crear Indicador'
        hospital = self.get_hospital()
        if hospital:
            context['hospital'] = hospital
        
        # Pasar JSON con protocolo-estandar para auto-completar en JavaScript
        import json
        protocolo_estandar_map = {}
        for protocolo in self.get_form().fields['protocolo'].queryset:
            if protocolo.estandar:
                protocolo_estandar_map[str(protocolo.id)] = protocolo.estandar.id
        context['protocolo_estandar_json'] = json.dumps(protocolo_estandar_map)
        
        return context


class IndicadorUpdateView(AdminEvaluadorOrEncargadoRequiredMixin, LoginRequiredMixin, UpdateView):
    """Editar indicador existente
    
    Permitido para: Admin, Evaluador, Encargado
    Restricción: Los encargados solo pueden editar indicadores de su hospital
    """
    model = Indicador
    form_class = IndicadorForm
    template_name = 'hospitales/indicador_form.html'
    pk_url_kwarg = 'indicador_id'
    
    def get_queryset(self):
        queryset = super().get_queryset()
        if es_admin(self.request.user):
            # Admin: puede ver todos
            return queryset
        try:
            hospital_usuario = self.request.user.perfil.institucion
        except Exception:
            hospital_usuario = None
        if hospital_usuario:
            # Evaluador/Encargado: solo indicadores de su hospital
            return queryset.filter(hospital=hospital_usuario)
        return queryset.none()

    def get_form(self, form_class=None):
        """Filtrar protocolos: admin/evaluadores ven todos, encargados solo su hospital"""
        form = super().get_form(form_class)
        tiene_acceso_admin = es_admin_o_evaluador(self.request.user)
        hospital = self.object.hospital
        
        if tiene_acceso_admin:
            # Admin/Evaluadores ven TODOS los protocolos
            form.fields['protocolo'].queryset = Protocolo.objects.all()
        elif hospital:
            # Encargados ven solo protocolos del hospital del indicador
            form.fields['protocolo'].queryset = Protocolo.objects.filter(hospital=hospital)
        
        # Filtrar también estandares
        estandares = Estandar.objects.filter(ambito__isnull=False)
        form.fields['estandar'].queryset = estandares
        return form
    
    def form_valid(self, form):
        """No permitir cambiar el hospital"""
        # Restaurar el hospital original
        form.instance.hospital = self.object.hospital
        
        messages.success(self.request, f'Indicador "{form.instance.nombre}" actualizado exitosamente')
        return super().form_valid(form)
    
    def get_success_url(self):
        return reverse_lazy('indicador_detalle', kwargs={'indicador_id': self.object.id})
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo'] = f'Editar Indicador: {self.object.nombre}'
        context['boton'] = 'Guardar Cambios'
        context['hospital'] = self.object.hospital
        return context


@login_required
def eliminar_evaluacion(request, evaluacion_id):
    """Eliminar evaluación - verificar permiso y hospital"""
    evaluacion = get_object_or_404(EvaluacionIndicador, id=evaluacion_id)
    indicador_id = evaluacion.indicador.id
    
    # VERIFICACIÓN DE ACCESO: Solo evaluador o admin
    if not es_admin_o_evaluador(request.user):
        messages.error(request, 'No tienes permiso para eliminar esta evaluación')
        return redirect('evaluaciones_indicador', indicador_id=indicador_id)

    if request.user != evaluacion.evaluador and not es_admin(request.user):
        messages.error(request, 'No tienes permiso para eliminar esta evaluación')
        return redirect('evaluaciones_indicador', indicador_id=indicador_id)
    
    # VERIFICACIÓN DE HOSPITAL: Verificar pertenencia al hospital
    try:
        hospital_usuario = request.user.perfil.institucion
    except (AttributeError, TypeError):
        hospital_usuario = None
    
    if not es_admin(request.user) and evaluacion.hospital != hospital_usuario:
        messages.error(request, '❌ No tienes permiso para eliminar evaluaciones de otro hospital')
        logger.warning(
            f"Intento de acceso no autorizado a evaluación: "
            f"usuario_id={request.user.id}, evaluacion_id={evaluacion_id}, "
            f"hospital_usuario={hospital_usuario}, evaluacion_hospital={evaluacion.hospital}"
        )
        return redirect('indicador_lista')
    
    logger.info(
        f"Evaluación eliminada: evaluacion_id={evaluacion_id}, "
        f"indicador_id={indicador_id}, usuario_id={request.user.id}, "
        f"hospital_id={evaluacion.hospital.id}"
    )
    evaluacion.delete()
    messages.success(request, 'Evaluación eliminada')
    return redirect('evaluaciones_indicador', indicador_id=indicador_id)


@login_required
def api_extraer_indicador_pdf(request):
    """
    API endpoint para extraer datos de un PDF de indicador
    
    POST params:
    - protocolo_id: ID del protocolo
    
    Returns:
        JSON con datos extraídos (numerador, denominador, umbral, periodo)
        o error si no hay archivo
    """
    if request.method != 'POST':
        return JsonResponse({'error': 'Método no permitido'}, status=405)
    
    protocolo_id = request.POST.get('protocolo_id')
    
    if not protocolo_id:
        return JsonResponse({'error': 'Falta protocolo_id'}, status=400)
    
    try:
        protocolo = Protocolo.objects.get(id=protocolo_id)
    except Protocolo.DoesNotExist:
        return JsonResponse({'error': 'Protocolo no encontrado'}, status=404)
    
    # Verificar que el protocolo tenga un archivo de indicadores
    if not protocolo.archivo_indicadores:
        return JsonResponse({
            'error': '⚠️ Este protocolo no tiene un archivo de indicadores. Debes subir el archivo al protocolo primero.',
            'tienes_archivo': False
        }, status=400)
    
    # Extraer datos del PDF con timeout de 30 segundos
    try:
        file_path = protocolo.archivo_indicadores.path
        logger.info(f"Iniciando extracción de PDF: {file_path}")
        
        # Ejecutar extracción con timeout de 30 segundos
        datos = ejecutar_con_timeout(extraer_datos_indicador_pdf, 30, file_path)
        
        # Validar que se extrajo algo
        if not validar_extraccion(datos):
            return JsonResponse({
                'error': '⚠️ No se pudo extraer información del PDF. Completa los campos manualmente.',
                'datos': datos,
                'tienes_archivo': True
            }, status=200)
        
        logger.info(f"Extracción de PDF exitosa para protocolo {protocolo_id}")
        # Retornar datos extraídos
        return JsonResponse({
            'success': True,
            'datos': datos,
            'tienes_archivo': True
        }, status=200)
    
    except TimeoutError as te:
        logger.error(f"Timeout al procesar PDF del protocolo {protocolo_id}: {str(te)}")
        return JsonResponse({
            'error': '⏱️ El procesamiento del PDF tardó demasiado. Intenta con un archivo más pequeño o ingresa los datos manualmente.',
            'tienes_archivo': True
        }, status=408)  # 408 Request Timeout
    except Exception as e:
        logger.error(f"Error al procesar PDF del protocolo {protocolo_id}: {str(e)}")
        return JsonResponse({
            'error': f'Error al procesar el PDF: {str(e)}',
            'tienes_archivo': True
        }, status=500)



class IndicadorDeleteView(AdminOrEvaluatorRequiredMixin, LoginRequiredMixin, DeleteView):
    """Eliminar indicador existente"""
    model = Indicador
    template_name = 'hospitales/indicador_confirm_delete.html'
    pk_url_kwarg = 'indicador_id'
    success_url = reverse_lazy('indicador_lista')

    def get_queryset(self):
        queryset = super().get_queryset()
        if es_admin(self.request.user):
            return queryset
        try:
            hospital_usuario = self.request.user.perfil.institucion
        except Exception:
            hospital_usuario = None
        if hospital_usuario:
            return queryset.filter(hospital=hospital_usuario)
        return queryset.none()
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['titulo'] = f'Eliminar Indicador'
        context['mensaje'] = f'¿Estás seguro de que deseas eliminar el indicador "{self.object.nombre}"? Esta acción no se puede deshacer.'
        return context
    
    def delete(self, request, *args, **kwargs):
        """Mostrar mensaje y eliminar"""
        indicador_nombre = self.get_object().nombre
        response = super().delete(request, *args, **kwargs)
        messages.success(request, f'Indicador "{indicador_nombre}" eliminado exitosamente')
        return response
