"""
Servicio de Generación de Reportes PDF (ReportService)

Encapsula la lógica compleja de generación de reportes PDF para hacerla
más testeable, mantenible y reutilizable.

Responsabilidades:
1. Configurar estilos y colores
2. Obtener datos de evaluaciones y cálculos
3. Construir secciones del PDF
4. Generar gráficos (pie charts, bar charts)
5. Manejar errores de generación
"""

from io import BytesIO
from datetime import datetime
from decimal import Decimal

from django.http import HttpResponse
from django.db import models

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph, 
    Spacer, PageBreak, Image
)

import matplotlib
matplotlib.use('Agg')  # No GUI backend
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg as FigureCanvas
from matplotlib.figure import Figure

from .models import Hospital, Evaluacion
from .utils_views import get_ambitos_globales, contar_evaluaciones_por_estado


class HospitalReportGeneratorPDF:
    """
    Generador de reportes PDF para hospitales.
    
    Divide la responsabilidad de generar_reporte_pdf_hospital() en métodos
    reutilizables y testables.
    """
    
    def __init__(self, hospital):
        """
        Inicializa el generador.
        
        Args:
            hospital: Instancia de Hospital
        """
        self.hospital = hospital
        self.buffer = BytesIO()
        self.doc = None
        self.elements = []
        
        # Colores institucionales
        self.COLOR_BLUE = colors.HexColor('#003DA5')
        self.COLOR_GREEN = colors.HexColor('#00A577')
        self.COLOR_DARK = colors.HexColor('#2C3E50')
        self.COLOR_LIGHT = colors.HexColor('#f5f6fa')
        self.COLOR_RED = colors.HexColor('#dc3545')
        self.COLOR_YELLOW = colors.HexColor('#ffc107')
        
        # Datos cacheados
        self.evaluaciones = None
        self.conteos = None
        self.ambitos = None
        self.ambito_promedios = None
        self.eval_map = None
        self.styles = None
        self.titulo_style = None
        self.subtitulo_style = None
        self.seccion_style = None
    
    def _initialize_document(self):
        """Inicializa el documento PDF."""
        self.buffer = BytesIO()
        self.doc = SimpleDocTemplate(
            self.buffer,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
    
    def _setup_styles(self):
        """Configura los estilos de párrafo y tabla."""
        base_styles = getSampleStyleSheet()
        
        self.titulo_style = ParagraphStyle(
            'CustomTitle',
            parent=base_styles['Heading1'],
            fontSize=26,
            textColor=self.COLOR_BLUE,
            spaceAfter=6,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        self.subtitulo_style = ParagraphStyle(
            'CustomSubtitle',
            parent=base_styles['Heading2'],
            fontSize=16,
            textColor=self.COLOR_GREEN,
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        
        self.seccion_style = ParagraphStyle(
            'Section',
            parent=base_styles['Heading2'],
            fontSize=13,
            textColor=self.COLOR_BLUE,
            spaceAfter=10,
            spaceBefore=12,
            fontName='Helvetica-Bold',
            borderColor=self.COLOR_BLUE,
            borderWidth=2,
            borderPadding=6
        )
        
        self.styles = base_styles
    
    def _load_data(self):
        """Carga datos de evaluaciones del hospital."""
        self.evaluaciones = Evaluacion.objects.filter(
            hospital=self.hospital,
            fecha_evaluacion__isnull=False
        ).select_related('estandar__ambito')
        
        self.conteos = contar_evaluaciones_por_estado(self.evaluaciones)
        self.ambitos = get_ambitos_globales()
        self.eval_map = {e.estandar_id: e for e in self.evaluaciones}
    
    def _build_header(self):
        """Construye el encabezado con información del hospital."""
        self.elements.append(
            Paragraph("═ REPORTE DE EVALUACIÓN ═", self.titulo_style)
        )
        self.elements.append(
            Paragraph(
                f"Sistema de Acreditación - {self.hospital.nombre}",
                self.subtitulo_style
            )
        )
        self.elements.append(Spacer(1, 0.25*inch))
        
        # Tabla de información
        info_data = [
            ['Atributo', 'Valor'],
            ['Hospital', self.hospital.nombre],
            ['Comuna', self.hospital.comuna or 'N/A'],
            ['Nivel de Complejidad', 
             self.hospital.nivel_complejidad.upper() if self.hospital.nivel_complejidad else 'N/A'],
            ['Código DEIS', self.hospital.codigo_deis or 'N/A'],
            ['Acreditaciones', str(self.hospital.numero_acreditaciones)],
            ['Fecha del Reporte', datetime.now().strftime('%d/%m/%Y %H:%M')],
        ]
        
        info_table = Table(info_data, colWidths=[2.5*inch, 4*inch])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (1, 0), self.COLOR_BLUE),
            ('TEXTCOLOR', (0, 0), (1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), self.COLOR_LIGHT),
            ('GRID', (0, 0), (-1, -1), 1, self.COLOR_BLUE),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.COLOR_LIGHT]),
        ]))
        
        self.elements.append(info_table)
        self.elements.append(Spacer(1, 0.35*inch))
    
    def _build_summary_section(self):
        """Construye sección de resumen de evaluaciones."""
        self.elements.append(
            Paragraph("RESUMEN DE EVALUACIONES", self.seccion_style)
        )
        
        total = self.conteos['total']
        cumple = self.conteos['cumple']
        parcial = self.conteos['cumple_parcial']
        no_cumple = self.conteos['no_cumple']
        
        # Tabla resumen
        resumen_data = [
            ['Estado', 'Cantidad', '% del Total'],
            ['✓ Cumple', str(cumple), 
             f"{round((cumple/total*100), 1) if total > 0 else 0}%"],
            ['◐ Cumple Parcial', str(parcial),
             f"{round((parcial/total*100), 1) if total > 0 else 0}%"],
            ['✗ No Cumple', str(no_cumple),
             f"{round((no_cumple/total*100), 1) if total > 0 else 0}%"],
            ['TOTAL', str(total), '100%'],
        ]
        
        resumen_table = Table(resumen_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
        resumen_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), self.COLOR_GREEN),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, self.COLOR_BLUE),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.COLOR_LIGHT]),
            ('FONTNAME', (0, 4), (0, 4), 'Helvetica-Bold'),
            ('BACKGROUND', (0, 4), (-1, 4), colors.HexColor('#e8eef5')),
        ]))
        
        self.elements.append(resumen_table)
        self.elements.append(Spacer(1, 0.2*inch))
    
    def _build_summary_chart(self):
        """Construye gráfico de pastel del resumen."""
        total = self.conteos['total']
        if total == 0:
            return
        
        cumple = self.conteos['cumple']
        parcial = self.conteos['cumple_parcial']
        no_cumple = self.conteos['no_cumple']
        
        fig = Figure(figsize=(4, 3), dpi=100)
        ax = fig.add_subplot(111)
        
        data = [cumple, parcial, no_cumple]
        labels = ['Cumple', 'Parcial', 'No Cumple']
        colors_pie = ['#28a745', '#ffc107', '#dc3545']
        
        ax.pie(data, labels=labels, autopct='%1.1f%%', colors=colors_pie,
               startangle=90, textprops={'fontsize': 9})
        ax.set_title('Distribución de Evaluaciones', fontsize=11,
                    fontweight='bold', color='#003DA5')
        
        # Convertir a imagen
        chart_buffer = BytesIO()
        FigureCanvas(fig).print_png(chart_buffer)
        chart_buffer.seek(0)
        
        img = Image(chart_buffer, width=3*inch, height=2.25*inch)
        self.elements.append(img)
        plt.close(fig)
    
    def _calculate_ambito_stats(self):
        """Calcula estadísticas por ámbito."""
        self.ambito_promedios = []
        
        for ambito in self.ambitos:
            estandares_ambito = ambito.estandares.all()
            evals_ambito = Evaluacion.objects.filter(
                hospital=self.hospital,
                estandar__in=estandares_ambito
            )
            
            if evals_ambito.exists():
                promedio = evals_ambito.aggregate(
                    promedio=models.Avg('porcentaje_avanzado')
                )['promedio'] or 0
                promedio = round(promedio, 1)
                
                self.ambito_promedios.append({
                    'ambito': ambito,
                    'sigla': ambito.sigla,
                    'promedio': promedio,
                    'count': evals_ambito.count()
                })
    
    def _build_ambitos_section(self):
        """Construye sección de cumplimiento por ámbito."""
        self.elements.append(
            Paragraph("CUMPLIMIENTO POR ÁMBITO", self.seccion_style)
        )
        
        self._calculate_ambito_stats()
        
        ambito_data = [
            ['Ámbito', 'Código', '% Cumplimiento', 'Evaluadas', 'Estado']
        ]
        
        for item in self.ambito_promedios:
            promedio = item['promedio']
            
            # Determinar estado
            if promedio >= 80:
                estado = '✓ Excelente'
            elif promedio >= 60:
                estado = '◐ Bueno'
            else:
                estado = '✗ Crítico'
            
            ambito_data.append([
                item['ambito'].nombre,
                item['sigla'],
                f"{promedio}%",
                str(item['count']),
                estado
            ])
        
        ambito_table = Table(
            ambito_data,
            colWidths=[1.8*inch, 0.8*inch, 1.3*inch, 1*inch, 1.3*inch]
        )
        ambito_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), self.COLOR_BLUE),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 1, self.COLOR_BLUE),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.COLOR_LIGHT]),
        ]))
        
        self.elements.append(ambito_table)
        self.elements.append(Spacer(1, 0.25*inch))
    
    def _build_ambitos_chart(self):
        """Construye gráfico de barras por ámbito."""
        if not self.ambito_promedios:
            return
        
        fig = Figure(figsize=(5.5, 2.5), dpi=100)
        ax = fig.add_subplot(111)
        
        siglas = [a['sigla'] for a in self.ambito_promedios]
        promedios = [a['promedio'] for a in self.ambito_promedios]
        
        bars = ax.bar(siglas, promedios, color='#003DA5', alpha=0.8,
                     edgecolor='#00A577', linewidth=1.5)
        ax.set_ylabel('% Cumplimiento', fontweight='bold', fontsize=10)
        ax.set_xlabel('Ámbito', fontweight='bold', fontsize=10)
        ax.set_ylim(0, 105)
        ax.axhline(y=80, color='green', linestyle='--', alpha=0.5,
                  label='Excelente (80%)')
        ax.axhline(y=60, color='orange', linestyle='--', alpha=0.5,
                  label='Bueno (60%)')
        ax.legend(loc='lower right', fontsize=8)
        ax.grid(axis='y', alpha=0.3)
        
        # Agregar valores en barras
        for bar, valor in zip(bars, promedios):
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height,
                   f'{valor:.1f}%', ha='center', va='bottom',
                   fontsize=8, fontweight='bold')
        
        ax.set_title('Cumplimiento por Ámbito', fontsize=11,
                    fontweight='bold', color='#003DA5')
        fig.tight_layout()
        
        chart_buffer = BytesIO()
        FigureCanvas(fig).print_png(chart_buffer)
        chart_buffer.seek(0)
        
        img = Image(chart_buffer, width=5*inch, height=2.25*inch)
        self.elements.append(img)
        plt.close(fig)
    
    def _build_critical_standards_section(self):
        """Construye sección de estándares críticos."""
        estandares_criticos = self.evaluaciones.filter(
            estado='no_cumple'
        ).select_related('estandar').order_by('estandar__codigo')[:10]
        
        if not estandares_criticos.exists():
            return
        
        self.elements.append(PageBreak())
        self.elements.append(
            Paragraph("ESTÁNDARES QUE REQUIEREN ATENCIÓN", self.seccion_style)
        )
        
        criticos_data = [['Código', 'Descripción', 'Ámbito', '% Avanzado']]
        
        for eval_obj in estandares_criticos:
            estandar = eval_obj.estandar
            desc = (estandar.descripcion[:45] + '...'
                   if len(estandar.descripcion) > 45
                   else estandar.descripcion)
            
            criticos_data.append([
                estandar.codigo,
                desc,
                estandar.ambito.sigla if estandar.ambito else 'N/A',
                f"{eval_obj.porcentaje_avanzado}%"
            ])
        
        criticos_table = Table(criticos_data, colWidths=[1*inch, 3.2*inch, 0.9*inch, 1*inch])
        criticos_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dc3545')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#dc3545')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#ffe6e6')]),
        ]))
        
        self.elements.append(criticos_table)
        self.elements.append(Spacer(1, 0.3*inch))
    
    def _build_detailed_standards_section(self):
        """Construye sección detallada de todos los estándares."""
        self.elements.append(
            Paragraph("DETALLE COMPLETO DE ESTÁNDARES", self.seccion_style)
        )
        
        for ambito in self.ambitos:
            estandares_ambito = ambito.estandares.all().order_by('orden')
            estandares_con_eval = [
                e for e in estandares_ambito if e.id in self.eval_map
            ]
            
            if not estandares_con_eval:
                continue
            
            self.elements.append(
                Paragraph(f"<b>{ambito.sigla} - {ambito.nombre}</b>",
                         self.styles['Heading3'])
            )
            
            est_data = [['Código', 'Descripción', '% Avance', 'Estado']]
            
            for estandar in estandares_con_eval:
                eval_obj = self.eval_map[estandar.id]
                estado_display = dict(
                    Evaluacion._meta.get_field('estado').choices
                ).get(eval_obj.estado, '—')
                
                desc = (estandar.descripcion[:50] + '...'
                       if len(estandar.descripcion) > 50
                       else estandar.descripcion)
                
                est_data.append([
                    estandar.codigo,
                    desc,
                    f"{eval_obj.porcentaje_avanzado}%",
                    estado_display
                ])
            
            est_table = Table(est_data, colWidths=[0.9*inch, 3.3*inch, 0.8*inch, 1.2*inch])
            est_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), self.COLOR_GREEN),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (0, -1), 'CENTER'),
                ('ALIGN', (2, 0), (-1, -1), 'CENTER'),
                ('FONTSIZE', (0, 1), (-1, -1), 7.5),
                ('GRID', (0, 0), (-1, -1), 0.5, self.COLOR_LIGHT),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, self.COLOR_LIGHT]),
            ]))
            
            self.elements.append(est_table)
            self.elements.append(Spacer(1, 0.12*inch))
    
    def _build_recommendations_section(self):
        """Construye sección de recomendaciones."""
        self.elements.append(PageBreak())
        self.elements.append(
            Paragraph("RECOMENDACIONES Y ANÁLISIS", self.seccion_style)
        )
        
        total = self.conteos['total']
        promedio_general = (
            round((self.conteos['cumple'] / total * 100), 1)
            if total > 0 else 0
        )
        
        if promedio_general >= 80:
            recom = ("✓ <b>Desempeño Excelente:</b> El hospital mantiene un "
                    "cumplimiento sobresaliente. Se recomienda mantener los "
                    "estándares actuales y documentar las mejores prácticas.")
        elif promedio_general >= 60:
            recom = ("◐ <b>Desempeño Bueno:</b> Se ha logrado un cumplimiento "
                    "significativo. Se recomienda enfocarse en los estándares "
                    "con menor desempeño.")
        else:
            recom = ("✗ <b>Desempeño Requiere Mejora:</b> Se necesita atención "
                    "inmediata en estándares críticos.")
        
        self.elements.append(Paragraph(recom, self.styles['Normal']))
        self.elements.append(Spacer(1, 0.15*inch))
        
        self.elements.append(
            Paragraph("<b>Próximas Acciones Recomendadas:</b>",
                     self.styles['Heading4'])
        )
        
        acciones = [
            f"1. Revisar y actualizar los {self.conteos['no_cumple']} estándares que no cumplen",
            "2. Programar sesiones de capacitación para áreas de bajo desempeño",
            "3. Establecer cronograma para re-evaluación de estándares críticos",
            "4. Documentar procesos de mejora implementados",
            "5. Monitorear progreso mensualmente"
        ]
        
        for accion in acciones:
            self.elements.append(Paragraph(accion, self.styles['Normal']))
        
        self.elements.append(Spacer(1, 0.3*inch))
    
    def _build_footer(self):
        """Construye pie de página."""
        total = self.conteos['total']
        promedio_general = (
            round((self.conteos['cumple'] / total * 100), 1)
            if total > 0 else 0
        )
        
        footer_text = (
            f"<b>Reporte generado el {datetime.now().strftime('%d de %B de %Y a las %H:%M')}</b><br/>"
            f"<i>Sistema de Acreditación O'Higgins</i><br/>"
            f"<font size=7>Promedio General de Cumplimiento: <b>{promedio_general}%</b></font>"
        )
        
        footer_style = ParagraphStyle(
            'footer',
            parent=self.styles['Normal'],
            fontSize=8,
            textColor=self.COLOR_BLUE,
            alignment=TA_CENTER
        )
        
        self.elements.append(Paragraph(footer_text, footer_style))
    
    def generate(self):
        """
        Genera el PDF completamente.
        
        Returns:
            HttpResponse con el PDF
        """
        try:
            # Inicializar
            self._initialize_document()
            self._setup_styles()
            self._load_data()
            
            # Construir secciones
            self._build_header()
            self._build_summary_section()
            self._build_summary_chart()
            self.elements.append(Spacer(1, 0.3*inch))
            
            self._build_ambitos_section()
            self._build_ambitos_chart()
            self.elements.append(Spacer(1, 0.35*inch))
            
            self._build_critical_standards_section()
            self._build_detailed_standards_section()
            self._build_recommendations_section()
            self._build_footer()
            
            # Construir PDF
            self.doc.build(self.elements)
            
            # Retornar respuesta HTTP
            self.buffer.seek(0)
            response = HttpResponse(
                self.buffer.getvalue(),
                content_type='application/pdf'
            )
            filename = (
                f'Reporte_{self.hospital.nombre.replace(" ", "_")}'
                f'_{datetime.now().strftime("%Y%m%d")}.pdf'
            )
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            
            return response
        
        except Exception as e:
            # Log error y retornar respuesta de error
            import logging
            logger = logging.getLogger(__name__)
            logger.error(f"Error generando reporte PDF: {str(e)}")
            raise
