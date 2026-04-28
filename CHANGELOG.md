# Registro de Cambios - Sesión Marzo 4, 2026

## Resumen Ejecutivo
Sesión de mejora enfocada en: (1) implementar puntos de verificación por elemento medible con tickets independientes, (2) agregar auditoría completa del sistema, (3) mejorar UX del admin con controles dinámicos, y (4) facilitar exportación de logs.

---

## 1. Modelo de Datos - Nuevos Campos/Modelos

### `hospitales/models.py`

#### 1.1 Campo `PuntoVerificacion.elemento_index`
- **Tipo**: PositiveSmallIntegerField (default=0)
- **Propósito**: Permite guardar estado de un punto de verificación por cada elemento medible (ej. DP1.1 con 2 elementos = 2 registros por punto)
- **Cambio en unique_together**: de `['evaluacion', 'indice']` a `['evaluacion', 'indice', 'elemento_index']`
- **Impacto**: Cada punto ahora puede tener múltiples estados (uno por elemento)

#### 1.2 Campo `Evaluacion.elementos_medibles`
- **Tipo**: TextField (blank=True)
- **Propósito**: Almacenar los textos descriptivos de los elementos medibles por evaluación (JSON o newline-separated)
- **Uso**: Admin editable, público read-only en página de evaluar
- **Formato**: JSON list (ej. `["Acceso", "Espera público 1"]`) o texto separado por saltos/pipes

#### 1.3 Nuevo Modelo `AuditLog`
- **Campos**:
  - `user` (FK User, nullable) — quién hizo el cambio
  - `content_type` + `object_id` (GenericForeignKey) — qué objeto fue modificado
  - `action` (choices: create/update/delete)
  - `field` — nombre del campo modificado
  - `old_value`, `new_value` — valores antes y después
  - `timestamp` (auto_now_add=True)
- **Propósito**: Trazabilidad completa de cambios en `Evaluacion` y `PuntoVerificacion`
- **Índices**: ordering por `-timestamp`
- **Migrations**: Requiere `makemigrations hospitales` + `migrate`

---

## 2. Lógica de Vistas

### `hospitales/views.py`

#### 2.1 `evaluar_estandar` — Actualizado
- **Cambio principal**: Soporta per-elemento tickets
- **Flujo de guardado**:
  - Loop sobre elementos (0 a `boxes_for_estandar`)
  - Loop sobre puntos para cada elemento
  - Salva `PuntoVerificacion(indice=pt_idx, elemento_index=elem_idx, estado=...)`
- **Scoring**: Calcula `% Avanzado` agregando todos los (elemento, punto) válidos
- **Seguridad**: Bloquea POST si migraciones pendientes (`OperationalError` handling)
- **Variables pasadas a template**:
  - `pv_map`: dict `{elem_idx: {pt_idx: estado}}`
  - `est_boxes`: número de elementos
  - `est_elements`: lista de textos de elementos

#### 2.2 Nuevas Vistas
- **`export_auditlog_csv(request)`**: Descarga todo el log en CSV (staff-only)
- **`estandar_elements_api(request, estandar_id)`**: API JSON para admin dinámico
  - Retorna: `{boxes: N, items: [text1, text2, ...]}`
  - Usado por JS del admin para pre-rellenar campos

---

## 3. Interfaz de Usuario

### Plantillas

#### 3.1 `templates/hospitales/evaluar.html` — Refactorizada
- **Cambios**:
  - Elementos medibles ahora son botones interactivos (no textarea)
  - Al pulsar botón → se despliega panel con los puntos de ese elemento
  - Cada panel tiene radios propios: `pv_{elem}_{pt_idx}` (elemento × punto)
  - Script JS para toggle de paneles y cálculo auto de `% Avanzado`
- **Carga templatetag**: `{% load hospital_filters %}` para `get_item` filter
- **Per-elemento rendering**: Itera sobre `est_elements` y genera paneles colapsibles

#### 3.2 `templates/hospitales/lista_hospitales.html`
- **Botón Admin**: Añadido botón "🔐 Admin" junto a "Comparación Regional"
- **Styling**: Flexbox para alinear botones

#### 3.3 `templates/admin/base_site.html`
- **Botón Ir al Inicio**: Existía (no cambios)
- **Botón Exportar AuditLog**: Nuevo, con confirmación `onclick`
- **Estilos**: Botones con padding y border-radius

---

## 4. Administración

### `hospitales/admin.py` — Ampliamente Ampliado

#### 4.1 `EvaluacionForm` (Nueva)
- **Features**:
  - Lee número de elementos del `estandar.codigo` (mapeo `SPECIAL_BOXES`)
  - Crea dinámicamente campos `est_elem_0..N` (Textarea)
  - Pre-llena desde `Evaluacion.elementos_medibles` o `Estandar.elementos_medibles`
  - En `save()`: serializa los campos dinámicos a JSON en `elementos_medibles`
  - Fallback a raw POST data si campos no en `cleaned_data`

#### 4.2 `EvaluacionAdmin`
- **Form**: Usa `EvaluacionForm`
- **Media**: Incluye `js/evaluacion_admin.js`
- **Validación**: Captura errores de modelo dinamicamente

#### 4.3 `AuditLogAdmin` (Nueva)
- **Columnas**: `action`, `content_type`, `object_id`, `user`, `timestamp`
- **Filtros**: por action, content_type, user
- **Búsqueda**: en object_id, old_value, new_value
- **Readonly**: todos los campos
- **Acción**: "Exportar seleccionados a CSV" con `csv.writer`

---

## 5. Señales (Auditoría)

### `hospitales/signals.py` (Nuevo)

#### 5.1 Handlers para `Evaluacion`
- `eval_pre_save`: Compara campos y registra cambios en `AuditLog`
- `eval_post_save`: Registra creación de nueva `Evaluacion`
- `eval_post_delete`: Registra eliminación

#### 5.2 Handlers para `PuntoVerificacion`
- Mismo patrón: pre_save (cambios), post_save (creación), post_delete (borrado)

#### 5.3 Tracking de Campos
- `Evaluacion`: `porcentaje_avanzado`, `estado`, `observaciones`, `elementos_medibles`
- `PuntoVerificacion`: `estado`, `texto`, `elemento_index`

#### 5.4 User Capture (Thread-Local)
- Usa `middleware.get_current_user()` para llenar `AuditLog.user`
- Fallback a `None` si usuario no disponible

---

## 6. Middleware (Nuevo)

### `hospitales/middleware.py`

#### 6.1 `CurrentUserMiddleware`
- Captura `request.user` en thread-local `_thread_locals`
- Proporciona `get_current_user()` para acceso en signals
- **Registro en settings**: Debe añadirse a `MIDDLEWARE` (ej. al inicio)

---

## 7. Frontend Dinámico

### `static/js/evaluacion_admin.js` (Nuevo)

#### 7.1 Admin Form Enhancement
- Al cambiar `#id_estandar`:
  - Llama a `/admin/api/estandar_elements/{id}/`
  - Recibe `{boxes, items}`
  - Genera y inserta textareas `est_elem_0..N` dinámicamente
  - Pre-llena con valores por defecto
- **Ubicación**: Se inserta después del row de `estandar` en el formulario

---

## 8. Rutas/URLs

### `core/urls.py` — Adiciones

```
path('admin/export_auditlog/', export_auditlog_csv, name='export_auditlog')
path('admin/api/estandar_elements/<int:estandar_id>/', estandar_elements_api)
```

---

## 9. Mapeo de Elementos Medibles por Estándar

### Definición en `hospitales/views.py` + `hospitales/admin.py`

```python
SPECIAL_BOXES = {
    'DP11': 2,  'DP12': 3,  'DP13': 3,  'DP21': 2,  'DP31': 3,
    'DP41': 1,  'DP42': 4,  'DP51': 5,
    'CAL11': 4, 'CAL12': 2,
    'GCL11': 4,  'GCL12': 3,  'GCL13': 4,  'GCL14': 1,  'GCL15': 1,
    'GCL16': 3,  'GCL17': 3,  'GCL18': 2,  'GCL19': 4,  'GCL110': 1,
    'GCL111': 2, 'GCL112': 4, 'GCL113': 3,
    'GCL21': 3,  'GCL22': 3,  'GCL23': 3,
    'GCL31': 3,  'GCL32': 3,  'GCL33': 3,
}
```

---

## 10. Configuración Requerida

### `core/settings.py` — MIDDLEWARE

Añadir al inicio de `MIDDLEWARE`:
```python
MIDDLEWARE = [
    'hospitales.middleware.CurrentUserMiddleware',  # <-- nuevo
    'django.middleware.security.SecurityMiddleware',
    # ... resto
]
```

### `hospitales/apps.py` — ready()

```python
def ready(self):
    try:
        import hospitales.signals  # noqa
    except Exception:
        pass
```

---

## 11. Migraciones Pendientes

**URGENTE**: Ejecutar localmente

```bash
python manage.py makemigrations hospitales
python manage.py migrate
```

Crea tablas:
- `hospitales_puntoverificacion` (con columna `elemento_index` nueva)
- `hospitales_evaluacion` (con columna `elementos_medibles` nueva)
- `hospitales_auditlog` (tabla completa nueva)

---

## 12. Flujo Completo de Uso (Post-Migraciones)

### Admin
1. Login como staff
2. Ir a Hospitales → Evaluaciones → Crear/Editar
3. Seleccionar `Estándar` (ej. DP 1.1)
4. Ver campos `Elemento 1`, `Elemento 2` generados dinámicamente
5. Editar textos de elementos
6. Guardar → Registro en `AuditLog` con usuario + cambios

### Página Pública (Evaluar)
1. Abrir evaluación de hospital/estándar
2. Ver botones de elementos (ej. "Acceso", "Espera público 1")
3. Click en botón → despliega panel con puntos y sus radios
4. Marcar estado per-punto
5. Cambios en UI recalculan `% Avanzado` automáticamente
6. Guardar → Registros `PuntoVerificacion` persistidos (admin lee de BD)

### Auditoría
1. Admin → Hospitales → AuditLog → ver historial
2. Filtrar por usuario/acción/tipo de objeto
3. Seleccionar filas → Acción "Exportar a CSV"
4. O usar botón "Exportar AuditLog" en cabecera del admin

---

## 13. Resumen de Archivos Modificados/Creados

### Creados (7)
- `hospitales/signals.py` — señales de auditoría
- `hospitales/middleware.py` — captura de usuario
- `static/js/evaluacion_admin.js` — dinámico admin
- `CHANGELOG.md` — este archivo

### Modificados (7)
- `hospitales/models.py` — +3 cambios (elemento_index, elementos_medibles, AuditLog)
- `hospitales/views.py` — actualizado evaluar + 2 vistas nuevas
- `hospitales/admin.py` — EvaluacionForm, Media, AuditLogAdmin
- `hospitales/apps.py` — ready() para signals
- `templates/hospitales/evaluar.html` — refactorizada para per-elemento panels
- `templates/hospitales/lista_hospitales.html` — botón admin
- `templates/admin/base_site.html` — botón export
- `core/urls.py` — 2 rutas nuevas

---

## 14. Checklist de Próximos Pasos

- [ ] Ejecutar migraciones (`makemigrations` + `migrate`)
- [ ] Añadir middleware a `settings.py` MIDDLEWARE
- [ ] Probar admin dinámico (cambiar estandar → aparecen campos)
- [ ] Probar página de evaluar (cambiar elementos → UI actualiza %)
- [ ] Revisar AuditLog después de cambios
- [ ] Exportar CSV desde admin/botón
- [ ] (Opcional) Agregar tests unitarios para signals/auditoría
- [ ] (Opcional) Dashboard de KPI con gráficos
- [ ] (Opcional) Restricciones de permisos por rol

---

## 15. Detalles Técnicos Adicionales

### Cálculo de % Avanzado (Multi-Elemento)
- **Fórmula**: `sum(scores) / count(applicable_points) × 100`
- **Donde**:
  - completo = 1.0
  - parcial = 0.5
  - no = 0
  - no_aplica = excluido del denominador
- **Agregación**: Se calcula sobre todos los (elemento, punto) combos

### Estado Automático (Estricto)
- Solo 100% → `cumple`
- Resto → `no_cumple`
- Regla aplicada tanto en client-side JS como server-side en POST

### Validación
- Admin: Formatos JSON y newline/pipe aceptados para `elementos_medibles`
- UI: Campos readonly en público (editables solo en admin)
- Señales: Capturan cambios en campos específicos, ignoran campos no relevantes

---

**Fecha de sesión**: 4 de Marzo de 2026  
**Duración estimada**: ~2 horas de trabajo  
**Estado**: Listo para pruebas locales (post-migraciones)
