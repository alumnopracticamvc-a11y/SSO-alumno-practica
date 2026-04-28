from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from hospitales.views import (lista_hospitales, detalle_hospital, evaluar_estandar, exportar_excel, 
                             comparacion_regional, detalle_ambito, detalle_estandar,
                             generar_reporte_pdf_hospital, generar_reporte_pdf_comparativo,
                             hospital_selector, hospital_analysis_dashboard, lista_protocolos,
                             cargar_protocolo, descargar_protocolo, ver_protocolo, ver_indicadores, eliminar_protocolo, cambiar_estado_protocolo,
                             protocolo_versiones, detalle_protocolo,
                             auditlog_object_history, auditlog_dashboard, obtener_estandares_por_ambito,
                             obtener_elementos_medibles_por_estandar, obtener_procedimientos_por_elemento, editar_protocolo,
                             marcar_evaluaciones_ambito, desmarcar_evaluaciones_ambito)
from hospitales.views_indicadores import (
    indicadores_dashboard, lista_indicadores, detalle_indicador,
    evaluaciones_indicador, crear_evaluacion, editar_evaluacion, comparar_indicadores,
    IndicadorCreateView, IndicadorUpdateView, IndicadorDeleteView, eliminar_evaluacion
)
# from hospitales.views import export_auditlog_csv
from hospitales.views import estandar_elements_api
from hospitales.views import exportar_excel_powerbi
from usuarios.views import login_view, register_view, logout_view, perfil_view, cambiar_password_view, editar_perfil_view, recuperar_password_view, restablecer_password_view

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    path('recuperar-password/', recuperar_password_view, name='recuperar_password'),
    path('restablecer-password/<uidb64>/<token>/', restablecer_password_view, name='restablecer_password'),
    path('perfil/', perfil_view, name='perfil'),
    path('perfil/cambiar-password/', cambiar_password_view, name='cambiar_password'),
    path('perfil/editar/', editar_perfil_view, name='editar_perfil'),
    path('', lista_hospitales, name='lista_hospitales'),
    # New hospital menu system
    path('hospital/<int:hospital_id>/selector/', hospital_selector, name='hospital_selector'),
    path('hospital/<int:hospital_id>/ambitos/', detalle_hospital, name='hospital_ambitos'),
    path('hospital/<int:hospital_id>/analisis/', hospital_analysis_dashboard, name='hospital_analysis_dashboard'),
    path('hospital/<int:hospital_id>/protocolos/', lista_protocolos, name='lista_protocolos'),
    path('hospital/<int:hospital_id>/protocolo/cargar/', cargar_protocolo, name='cargar_protocolo'),
    path('protocolo/<int:protocolo_id>/editar/', editar_protocolo, name='editar_protocolo'),
    path('protocolo/<int:protocolo_id>/descargar/', descargar_protocolo, name='descargar_protocolo'),
    path('protocolo/<int:protocolo_id>/ver/', ver_protocolo, name='ver_protocolo'),
    path('protocolo/<int:protocolo_id>/indicadores/', ver_indicadores, name='ver_indicadores'),
    path('protocolo/<int:protocolo_id>/eliminar/', eliminar_protocolo, name='eliminar_protocolo'),
    path('protocolo/<int:protocolo_id>/estado/', cambiar_estado_protocolo, name='cambiar_estado_protocolo'),
    path('protocolo/<int:protocolo_id>/detalle/', detalle_protocolo, name='detalle_protocolo'),
    path('protocolo/<int:protocolo_id>/versiones/', protocolo_versiones, name='protocolo_versiones'),
    path('api/estandares-por-ambito/', obtener_estandares_por_ambito, name='obtener_estandares_por_ambito'),
    path('api/elementos-medibles-por-estandar/', obtener_elementos_medibles_por_estandar, name='obtener_elementos_medibles_por_estandar'),
    path('api/procedimientos-por-elemento/', obtener_procedimientos_por_elemento, name='obtener_procedimientos_por_elemento'),
    # Keep original paths for backward compatibility
    path('hospital/<int:hospital_id>/', hospital_selector, name='detalle_hospital'),
    path('hospital/<int:hospital_id>/evaluar/<int:estandar_id>/', evaluar_estandar, name='evaluar_estandar'),
    path('exportar/<int:hospital_id>/', exportar_excel, name='exportar_hospital'),
    path('exportar/', exportar_excel, name='exportar_todos'),
    path('exportar_powerbi/<int:hospital_id>/', exportar_excel_powerbi, name='exportar_hospital_powerbi'),
    path('exportar_powerbi/', exportar_excel_powerbi, name='exportar_todos_powerbi'),
    path('comparacion/', comparacion_regional, name='comparacion_regional'),
    path('reporte/hospital/<int:hospital_id>/', generar_reporte_pdf_hospital, name='reporte_pdf_hospital'),
    path('reporte/comparativo/', generar_reporte_pdf_comparativo, name='reporte_pdf_comparativo'),
    # path('admin/export_auditlog/', export_auditlog_csv, name='export_auditlog'),
    path('admin/api/estandar_elements/<int:estandar_id>/', estandar_elements_api, name='estandar_elements_api'),
    path('hospital/<int:hospital_id>/ambito/<int:ambito_id>/', detalle_ambito, name='detalle_ambito'),
    path('hospital/<int:hospital_id>/estandar/<int:estandar_id>/', detalle_estandar, name='detalle_estandar'),
    # Audit Log URLs
    path('auditlog/', auditlog_dashboard, name='auditlog_dashboard'),
    path('auditlog/<int:content_type_id>/<str:object_id>/', auditlog_object_history, name='auditlog_object_history'),
    
    # ==================== FASE 3: EVALUACIONES ====================
    path('hospital/<int:hospital_id>/ambito/<int:ambito_id>/marcar-evaluaciones/', marcar_evaluaciones_ambito, name='marcar_evaluaciones_ambito'),
    path('hospital/<int:hospital_id>/ambito/<int:ambito_id>/desmarcar-evaluaciones/', desmarcar_evaluaciones_ambito, name='desmarcar_evaluaciones_ambito'),
    
    # ==================== FASE 4: INDICADORES CUANTITATIVOS ====================
    path('indicadores/', indicadores_dashboard, name='indicadores_dashboard'),
    path('indicadores/lista/', lista_indicadores, name='indicador_lista'),
    path('indicadores/crear/', IndicadorCreateView.as_view(), name='indicador_crear'),
    path('indicadores/<int:indicador_id>/', detalle_indicador, name='indicador_detalle'),
    path('indicadores/<int:indicador_id>/editar/', IndicadorUpdateView.as_view(), name='indicador_editar'),
    path('indicadores/<int:indicador_id>/eliminar/', IndicadorDeleteView.as_view(), name='indicador_eliminar'),
    path('indicadores/<int:indicador_id>/evaluaciones/', evaluaciones_indicador, name='evaluaciones_indicador'),
    path('hospital/<int:hospital_id>/protocolo/<int:protocolo_id>/indicador/<int:indicador_id>/evaluacion/registrar/', crear_evaluacion, name='registrar_evaluacion_protocolo'),
    path('hospital/<int:hospital_id>/indicadores/<int:indicador_id>/evaluacion/registrar/', crear_evaluacion, name='registrar_evaluacion_hospital'),
    path('indicadores/<int:indicador_id>/evaluacion/registrar/', crear_evaluacion, name='registrar_evaluacion'),
    path('evaluacion/<int:evaluacion_id>/editar/', editar_evaluacion, name='editar_evaluacion'),
    path('evaluacion/<int:evaluacion_id>/eliminar/', eliminar_evaluacion, name='eliminar_evaluacion'),
    path('hospital/<int:hospital_id>/indicadores/comparar/', comparar_indicadores, name='comparar_indicadores_hospital'),
    path('indicadores/comparar/', comparar_indicadores, name='comparar_indicadores'),
    
    # ==================== API REST (DESARROLLO) ====================
    # FUTURO PRODUCCION: Versionar API (v1, v2, etc.)
    path('api/v1/', include('hospitales.api_urls')),
    
    # FUTURO: Agregar autenticación por token
    # path('api/token/', obtain_auth_token, name='api_token_auth'),
    # path('api/token/refresh/', token_refresh, name='api_token_refresh'),
    
    # Django REST Framework, browsable API
    path('api-auth/', include('rest_framework.urls')),
]

# Servir archivos media en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)