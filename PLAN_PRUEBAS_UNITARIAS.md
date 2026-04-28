# PLAN DE PRUEBAS UNITARIAS - SISTEMA DE CALIDAD HOSPITALARIA
## Hospital Quality Management System - Testing Strategy
**Fecha**: 14 de Abril de 2026
**Estado**: PROPUESTA - NO APLICADO AÚN

---

## 📋 RESUMEN EJECUTIVO

Este plan de pruebas unitarias está diseñado para detectar:
- ✅ Errores de generación de IDs (Oracle sequences)
- ✅ Violaciones de restricciones únicas (duplicados)
- ✅ Integridad referencial (cascadas incorrectas)
- ✅ Cálculos automáticos (valores_calculados, cumplimiento)
- ✅ Filtrados (obligatorio, solo_obligatorios)
- ✅ Lógica de negocio (periodos, umbrales, complejidades)
- ✅ **NUEVO**: Stress tests - sobrecarga del sistema (archivos, concurrencia, memoria)

---

## 🎯 ÁREAS CRÍTICAS A TESTEAR

### 1. GENERACIÓN DE IDS (ORA-01400 PREVENTION)
**Problemas previos**: ObservacionProtocolo, Indicador, EvaluacionIndicador tenían IDs NULL

#### 1.1 Test: ObservacionProtocolo ID Generation
```
Name: test_observacion_protocolo_id_auto_generated
Precondición: Protocolo existe, Usuario existe
Acción: Crear ObservacionProtocolo sin especificar ID
Espera: ID ≠ NULL, ID obtenido de secuencia observacionprotocolo_id_seq
Verificación: 
  - self.id debe ser un número > 0
  - select from DUALSQL devuelve NEXTVAL correctamente
  - Múltiples inserciones generan IDs únicos e incrementales
```

#### 1.2 Test: Indicador ID Generation (IndicadorDimension)
```
Name: test_indicador_id_auto_generated
Precondición: Hospital existe
Acción: Crear Indicador sin ID
Espera: ID auto-generado desde hospitales_indicador_id_seq
Verificación:
  - ID ≠ NULL
  - ID > 999 (comienza en 1000)
  - Múltiples creaciones incrementan ID
```

#### 1.3 Test: EvaluacionIndicador ID Generation
```
Name: test_evaluacion_indicador_id_auto_generated
Precondición: Indicador e Hospital existen
Acción: Registrar EvaluacionIndicador vía formulario/API
Espera: ID generado automáticamente
Verificación:
  - self.id asignado antes de save()
  - No hay ORA-01400 al insertar
  - select count(*) from HOSPITALES_EVALUACIONINDICADOR > 0
```

#### 1.4 Test: Secuencia Recovery (si no existe)
```
Name: test_evaluacion_indicador_sequence_auto_create
Precondición: Secuencia hospitales_evaluacionindicador_id_seq NO existe
Acción: Crear EvaluacionIndicador
Espera: Sistema crea secuencia automáticamente
Verificación:
  - No errors durante save()
  - Secuencia creada en Oracle
  - ID generado correctamente
```

---

### 2. RESTRICCIONES ÚNICAS - DUPLICADOS (ORA-00001 PREVENTION)
**Problema previo**: IntegrityError al intentar registrar evaluación duplicada (Indicador, Hospital, Fecha)

#### 2.1 Test: EvaluacionIndicador Duplicate Prevention
```
Name: test_evaluacion_indicador_duplicate_update_or_create
Precondición: 
  - Indicador 21 existe
  - Hospital 6 existe
  - Ya existe EvaluacionIndicador(indicador=21, hospital=6, fecha=2026-04-14)
Acción: Intentar crear nueva EvaluacionIndicador con mismos datos
Espera: En lugar de IntegrityError, actualizar la existente
Verificación:
  - count(EvaluacionIndicador.objects.filter(...)) == 1
  - La evaluación tiene nuevos valores (numerador, denominador actualizado)
  - created=False en update_or_create()
  - Usuario ve mensaje "Evaluación actualizada"
```

#### 2.2 Test: EvaluacionIndicador First Creation
```
Name: test_evaluacion_indicador_first_creation
Precondición: No existe evaluación anterior
Acción: Crear primera evaluación
Espera: Se crea nuevo registro (no intenta actualizar)
Verificación:
  - count() == 1
  - created=True en update_or_create()
  - Usuario ve mensaje "Evaluación registrada"
```

#### 2.3 Test: Evaluacion Unique Constraint per Date
```
Name: test_evaluacion_unique_per_estandar_hospital_fecha
Precondición: Evaluacion(estandar=1, hospital=1, fecha=2026-04-14) existe
Acción: Intentar crear Evaluacion(estandar=1, hospital=1, fecha=2026-04-14) vía ORM
Espera: IntegrityError o create() bloquea duplicado
Verificación:
  - Único restrictor respetado
  - Meta.unique_together funciona
```

#### 2.4 Test: MandatoryStandard No Duplicates
```
Name: test_mandatory_standard_no_duplicates
Precondición: MandatoryStandard(complejidad='alta', estandar=1) existe
Acción: Intentar crear MandatoryStandard(complejidad='alta', estandar=1)
Espera: IntegrityError
Verificación:
  - unique_together(['complejidad', 'estandar']) funciona
  - No hay IDs duplicados en tabla
```

---

### 3. CASCADAS Y ELIMINACIÓN (Referential Integrity)

#### 3.1 Test: Protocolo Deletion Cascade
```
Name: test_protocolo_deletion_cascades_observaciones
Precondición: Protocolo existe con ObservacionProtocolo asociadas
Acción: Eliminar Protocolo
Espera: ObservacionProtocolo asociadas se eliminan (cascade)
Verificación:
  - Protocolo.objects.filter(id=...) == 0
  - ObservacionProtocolo.objects.filter(protocolo=...) == 0
  - Evaluacion del protocolo preservadas (si es posible)
```

#### 3.2 Test: Hospital Deletion Prevents (Soft Delete)
```
Name: test_hospital_deletion_soft_delete_or_protect
Precondición: Hospital activo=True con datos asociados
Acción: Intentar eliminar Hospital.objects.get(...).delete()
Espera: Se actualiza activo=False (soft delete) O se protege con error
Verificación:
  - Hospital.objects.filter(id=..., activo=True) == 0
  - Datos históricos preservados
  - Evaluaciones asociadas no se pierden
```

#### 3.3 Test: User Deletion Preserves Data
```
Name: test_user_deletion_preserves_evaluaciones
Precondición: User es evaluador de múltiples Evaluaciones
Acción: Eliminar User
Espera: Evaluaciones preservadas con evaluador=NULL (SET_NULL)
Verificación:
  - Evaluacion.objects.filter(evaluador=None) > 0
  - Datos históricos intactos
```

---

### 4. CÁLCULOS AUTOMÁTICOS (Business Logic)

#### 4.1 Test: EvaluacionIndicador Auto-Calculation
```
Name: test_evaluacion_indicador_auto_calculates
Precondición: Form recibe numerador=85, denominador=100
Acción: form.save() → model.save()
Espera: Auto-calcula valor_calculado, cumple, diferencia
Verificación:
  - valor_calculado = (85/100)*100 = 85.00
  - cumple = True (si 85 >= umbral)
  - diferencia = 85.00 - umbral
  - proxima_revision = fecha + periodo
```

#### 4.2 Test: Indicador Periodicidad Calculation
```
Name: test_indicador_proxima_revision_by_periodicidad
Precondición: 
  - EvaluacionIndicador(fecha=2026-04-14)
  - Indicador.periodicidad = 'mensual'
Acción: evaluacion.save()
Espera: proxima_revision = 2026-05-14
Verificación:
  - semanal → +7 días ✓
  - mensual → +1 mes ✓
  - trimestral → +3 meses ✓
  - semestral → +6 meses ✓
  - anual → +1 año ✓
```

#### 4.3 Test: Evaluacion Percentage Calculation
```
Name: test_evaluacion_porcentaje_avanzado_calculation
Precondición: Form recibe porcentaje_avanzado=75.50
Acción: Crear Evaluacion
Espera: valor se valida entre 0-100
Verificación:
  - 0 ≤ porcentaje_avanzado ≤ 100
  - Rechaza valores < 0 o > 100
  - Decimal places = 2 se soporta
```

---

### 5. FILTRADOS (Filter Logic & Queryset Correctness)

#### 5.1 Test: Filtro "Solo Obligatorios" en Hospital Dashboard
```
Name: test_hospital_detail_solo_obligatorios_filter
Precondición:
  - Hospital (complejidad='alta') con 15 ambitos obligatorios
  - Total de 21 ambitos en el sistema
  - GET parameter: ?solo_obligatorios=1
Acción: GET /hospital/<id>/?solo_obligatorios=1
Espera: Template renderiza solo 15 ambitos (obligatorios)
Verificación:
  - context['ambitos'].count() == 15
  - Todos los ambitos tienen estandares obligatorios para complejidad='alta'
  - No-obligatorios quedan excluidos del HTML
```

#### 5.2 Test: Filtro "Solo Obligatorios" en Ambito Detail
```
Name: test_ambito_detail_solo_obligatorios_filter
Precondición:
  - Ambito con 10 estandares (5 obligatorios, 5 no-obligatorios)
  - GET parameter: ?solo_obligatorias=1
  - Hospital complejidad='alta'
Acción: GET /hospital/<id>/ambito/<id>/?solo_obligatorias=1
Espera: Template muestra solo 5 estandares obligatorios
Verificación:
  - context['estandares'].count() == 5
  - Solo MandatoryStandard matches incluidos
```

#### 5.3 Test: Filtro Propagation Through URLs
```
Name: test_filtro_parameter_propagation
Precondición: 
  - Usuario en hospital detail con ?solo_obligatorios=1
  - Hace clic en ambito card
Acción: URL debe incluir parámetro: ?solo_obligatorios=1&fecha=2026-04-14
Espera: Parámetros se preservan al navegar
Verificación:
  - Link href contiene ?solo_obligatorios=1
  - Ambos parámetros presentes en URL
  - Vista receptora respeta ambos
```

#### 5.4 Test: Mandatory Ambitos por Complejidad
```
Name: test_get_mandatory_ambitos_for_complejidad
Precondición: Get function exists
Acción: get_mandatory_ambitos_for_complejidad('baja')
Espera: Retorna set de 7 ambito IDs
Verificación para cada complejidad:
  - 'baja' → 7 ambitos (DP, CAL, GCL, AOC, RH, REG, INS)
  - 'media' → 15 ambitos (arriba + APL, APF, APE, APD, EQ, APQ, API, APDs)
  - 'alta' → 15 ambitos (mismo que media)
  - Datos son correctos en MandatoryStandard table
```

---

### 6. VISTAS (View Logic & Authorization)

#### 6.1 Test: crear_evaluacion View - Permission Check
```
Name: test_crear_evaluacion_permission
Precondición: Usuario NO es admin ni evaluador
Acción: GET/POST /indicadores/21/evaluacion/registrar/
Espera: Redirige a login o error message
Verificación:
  - request.user.perfil.rol required
  - es_admin_o_evaluador() check pasa o rechaza
  - Message: "No tienes permiso para registrar evaluaciones"
```

#### 6.2 Test: crear_evaluacion View - Hospital Validation
```
Name: test_crear_evaluacion_hospital_mismatch
Precondición: 
  - Usuario asignado a Hospital 1
  - Indicador asignado a Hospital 2
Acción: Intentar crear evaluación
Espera: Rechaza con mensaje
Verificación:
  - error message: "No tienes permiso para evaluar indicadores de otro hospital"
  - Redirect a 'indicador_lista'
```

#### 6.3 Test: crear_evaluacion View - Update Or Create
```
Name: test_crear_evaluacion_update_or_create_logic
Precondición: Primera evaluación
Acción: POST form con datos
Espera: Crea nueva, message = "registrada"
Verificación:
  - EvaluacionIndicador.objects.filter(...).count() == 1
  - mensaje success = "Evaluación registrada"
```

#### 6.4 Test: detalle_hospital View - Filter Integration
```
Name: test_detalle_hospital_with_filter
Precondición: GET /hospital/6/?solo_obligatorios=1
Acción: Vista procesa parámetro
Espera: context['ambitos'] solo contiene obligatorios
Verificación:
  - context['solo_obligatorios'] = True
  - Filtra por [a for a in ambitos if a.id in mandatory_ambito_ids]
  - context['ambitos'] passed to template
```

---

### 7. API & SERIALIZERS

#### 7.1 Test: EvaluacionIndicadorSerializer Validation
```
Name: test_evaluacion_indicador_serializer_validation
Precondición: API POST /api/evaluaciones-indicadores/
Acción: Enviar JSON inválido (numerador < 0, denominador = 0, etc)
Espera: Respuesta con errores de validación
Verificación:
  - numerador >= 0
  - denominador > 0
  - Mensajes de error adecuados
  - HTTP 400 Bad Request
```

#### 7.2 Test: API Queryset Filtering by Hospital
```
Name: test_evaluacion_indicador_api_queryset_filter
Precondición: 
  - Usuario autenticado en Hospital 6
  - EvaluacionIndicadores existen para Hospital 6 y 7
Acción: GET /api/evaluaciones-indicadores/
Espera: Retorna solo evaluaciones del Hospital 6
Verificación:
  - response.data contains only hospital_id=6
  - No data leaks from other hospitals
```

---

### 8. INTEGRIDAD DE DATOS (Data Quality)

#### 8.1 Test: No Estandar Duplicates with Same Code
```
Name: test_estandar_no_duplicate_codes
Precondición: Estandar(codigo='DP-1.1') existe
Acción: Intentar crear Estandar(codigo='DP-1.1', ambito diferente)
Espera: Debería prevenir o marcar como error
Verificación:
  - Buscar [Estandar.objects.filter(codigo='DP-1.1')]
  - Si count > 1 → test FAIL - hay duplicados
  - Si count == 1 → test PASS
```

#### 8.2 Test: Ambito Sigla Uniqueness
```
Name: test_ambito_sigla_should_be_unique
Precondición: Ambito(sigla='DP') existe
Acción: Intentar crear Ambito(sigla='DP')
Espera: Rechaza o validador falla
Verificación:
  - Meta.unique_fields or validator for sigla
```

#### 8.3 Test: Hospital Nombre Uniqueness
```
Name: test_hospital_nombre_unique
Precondición: Hospital(nombre='Hospital Regional') existe
Acción: Intentar crear Hospital(nombre='Hospital Regional')
Espera: IntegrityError
Verificación:
  - models.CharField(unique=True) ✓
```

#### 8.4 Test: Orphaned Records Detection
```
Name: test_detect_orphaned_records
Precondición: Ejecutar query
Acción: 
  SELECT * FROM evaluaciones e 
  LEFT JOIN estandares s ON e.estandar_id = s.id 
  WHERE s.id IS NULL
Espera: count == 0 (sin registros huérfanos)
Verificación:
  - No referencias rotas
  - Integridad referencial OK
```

---

### 9. PERFORMANCE & SCALE

#### 9.1 Test: Bulk Insert Performance
```
Name: test_bulk_insert_evaluaciones
Precondición: 1000 evaluaciones a insertar
Acción: EvaluacionIndicador.objects.bulk_create([...])
Espera: Completa en < 10 segundos
Verificación:
  - timing < 10s
  - Todos los IDs generados correctamente
  - No ID conflicts
```

#### 9.2 Test: Query Optimization
```
Name: test_detalle_hospital_query_count
Precondición: Hospital con 21 ambitos
Acción: GET /hospital/1/
Espera: DB queries < 15 (prefetch_related optimized)
Verificación:
  - con django.test.override_settings(DEBUG=True)
  - django.test.utils.CaptureQueriesContext
  - len(connection.queries) <= 15
```

---

### 10. EDGE CASES & BOUNDARY CONDITIONS

#### 10.1 Test: Null/Blank Handling
```
Name: test_optional_fields_null_handling
Precondición: 
  - Indicador.descripcion = blank=True
  - Evaluacion.observaciones = blank=True
Acción: Crear sin completar campos opcionales
Espera: Acepta NULL/blank values
Verificación:
  - Acepta empty strings
  - Acepta None values
  - No validation errors
```

#### 10.2 Test: Max Length Validation
```
Name: test_field_max_length_validation
Precondición: 
  - Hospital.nombre = max_length=150
  - Indicador.codigo = max_length=50
Acción: Enviar string > max_length
Espera: Form/Serializer validation error
Verificación:
  - FormValidationError raised
  - Mensajes de error adecuados
```

#### 10.3 Test: Decimal Precision
```
Name: test_decimal_field_precision
Precondición: 
  - valor_calculado = Decimal(max_digits=5, decimal_places=2)
  - Ejemplo: 99.99 vs 99.999 vs 100.00
Acción: Insertar valores borderline
Espera: Redondea correctamente o rechaza
Verificación:
  - 99.99 ✓
  - 99.999 → error or rounds to 100.00 ✓
  - Stored correctly in Oracle
```

#### 10.4 Test: Date Edge Cases
```
Name: test_date_field_edge_cases
Precondición: 
  - fecha_evaluacion = fecha actual
  - proxima_revision = calculated future date
Acción: Test con 29/02 (leap year), fin de año, etc
Espera: Calcula correctamente
Verificación:
  - proxima_revision > fecha_evaluacion
  - No SQL errors (fecha > SYSDATE)
  - Periodicidad respected
```

---

### 11. STRESS TESTS & LOAD TESTING (SOBRECARGA DE SISTEMA)

#### 11.1 Test: File Upload Stress - Múltiples Evidencias
```
Name: test_bulk_file_upload_evidencias
Precondición: Formulario de EvaluacionIndicador con campo evidencias
Acción: Subir 100 archivos PDF/imágenes simultáneamente (5-50MB cada uno)
Espera: Sistema maneja carga sin crashes, almacena correctamente
Verificación:
  - Total archivos subidos == 100
  - Storage: media/indicadores/YYYY/MM/DD/ creados correctamente
  - Disk space verificado (¿hay > 5GB disponible?)
  - Tiempos respuesta < 30s por carga
  - File integrity checksum verificado (MD5/SHA256)
```

#### 11.2 Test: Concurrent Evaluaciones - Race Condition
```
Name: test_concurrent_evaluacion_creation
Precondición: 
  - 10 usuarios simultáneamente
  - Mismo indicador, hospital, fecha
Acción: POST /indicadores/21/evaluacion/registrar/ en paralelo
Espera: update_or_create() maneja concurrencia sin duplicados
Verificación:
  - count(evaluaciones) == 1 (una sobrevive, otras se mezclan)
  - Sin ORA-00001 errors
  - Sin race conditions (última escritura gana)
  - Lock/versionamiento funciona en Oracle
```

#### 11.3 Test: Large Dataset Query Performance
```
Name: test_query_performance_large_dataset
Precondición: 
  - 1,000,000 de Evaluencias en DB
  - 50,000 por Hospital
Acción: GET /hospital/1/
Espera: Respuesta en < 5 segundos
Verificación:
  - Query count <= 20 (con select_related/prefetch_related)
  - Pagination usada si aplica
  - Explain plan revisor: índices usados
  - Memory usage < 500MB
```

#### 11.4 Test: Bulk File Deletion Stress
```
Name: test_bulk_file_deletion
Precondición: 
  - 1,000 Evaluaciones con evidencias (archivos)
  - Total ~ 50GB en media/indicadores/
Acción: Eliminar hospital o administrativamente limpiar archivos antiguos
Espera: Deletion sin timeouts, disk freed correctamente
Verificación:
  - Archivos eliminados de storage
  - DB records eliminados
  - Tiempo ejecución < 60 segundos
  - Disk space recuperado (df -h)
  - No orphaned files en storage
```

#### 11.5 Test: Maximum File Size Validation
```
Name: test_maximum_file_size_exceeded
Precondición: 
  - Formulario permite max 100MB
  - Usuario sube 150MB file
Acción: POST /indicadores/21/evaluacion/registrar/ con archivo > límite
Espera: Rechaza con error antes de guardar
Verificación:
  - ValidationError raised
  - Mensaje: "Archivo excede límite de 100MB"
  - No se escribe a storage
  - Respuesta rápida (< 5s)
```

#### 11.6 Test: Concurrent Reports Export
```
Name: test_concurrent_powerbi_export
Precondición: 
  - 5 usuarios simultáneamente
  - Exportar PowerBI desde diferentes hospitales
Acción: Descargar 5 archivos Excel simultáneamente
Espera: Todos completan sin errores, archivos válidos
Verificación:
  - 5 archivos generados
  - Formato Excel correcto (cada uno)
  - Content-Type: application/vnd.xlsx
  - Filas/columnas data correctas
  - Sin data leakage entre usuarios
```

#### 11.7 Test: Memory Leak Detection - Long Running Process
```
Name: test_memory_leak_evaluaciones_bulk_create
Precondición: 
  - Monitor memory con psutil
  - Crear 10,000 Evaluaciones en loop
Acción: 
  for i in range(10000):
    EvaluacionIndicador.objects.create(...)
Espera: Memory no crece indefinidamente
Verificación:
  - Memory start: X MB
  - Memory end: X + 50MB máximo (no X + 500MB)
  - GC colects liberan memoria
  - Sin memory fragmentation
```

#### 11.8 Test: Database Connection Pool Exhaustion
```
Name: test_connection_pool_stress
Precondición: 
  - DB connection pool = 10 connections
  - 50 concurrent requests
Acción: 
  1. Ejecutar 50 queries simultáneamente
  2. Mantener por 60 segundos
  3. Evaluar que requests esperan correctamente
Espera: Requests se quedan en pool queue, se ejecutan secuencialmente
Verificación:
  - Sin "Too many connections" errors
  - Requests esperan pero completan
  - Pool limpieza correcta (< 500ms entre requests)
  - Timeout configurable si request espera > 30s
```

#### 11.9 Test: Large Import/Export Operations
```
Name: test_large_csv_import_evaluaciones
Precondición: 
  - CSV file con 50,000 registros de Evaluaciones
  - ~ 10MB file
Acción: 
  POST /api/evaluaciones-indicadores/bulk-import/ con CSV
Espera: Importa todas, calcula automáticamente, sin errores
Verificación:
  - count(EvaluacionIndicador.objects.all()) += 50,000
  - Todos con ID generados
  - valor_calculado auto-calculado para cada uno
  - Errores validación reportados (line N)
  - Tiempos respuesta < 120 segundos
  - Transacción completa (all-or-nothing)
```

#### 11.10 Test: Storage Quota Alert
```
Name: test_storage_quota_exceeded_alert
Precondición: 
  - Media storage configured con límite 100GB
  - Uso actual = 95GB
Acción: Subir archivo de 10MB
Espera: 
  - Si cabe (95+10=105 > 100): Rechaza
  - Si cabe (95+5=100 ≤ 100): Acepta, genera alert
Verificación:
  - Alert mensaje enviado a admin
  - Próxima subida rechazada si quota lleno
  - Email/log registra fecha/hora
```

---

## 🔧 HERRAMIENTAS & CONFIGURACIÓN

### Framework de Testing
```python
- Django TestCase (hereda TransactionTestCase)
- pytest (opcional, para tests más legibles)
- factory_boy (para crear test fixtures)
- faker (para datos random)
```

### Fixtures de Test
```
Hospital: [Hospital Regional (alta), Hospital Chimbarongo (baja)]
Ambitos: [DP, CAL, GCL, AOC, RH, REG, INS, ...] (21 total)
Estandares: [DP-1.1, DP-1.2, ...] (106 después limpieza)
Users: [admin, evaluador, viewer]
Indicadores: [Indicador-1 a Indicador-50]
```

### Comandos de Ejecución
```bash
# Ejecutar todos los tests
python manage.py test hospitales --verbosity=2

# Test específico
python manage.py test hospitales.tests.EvaluacionIndicadorTestCase

# Con coverage
coverage run --source='hospitales' manage.py test
coverage report

# Benchmark
python manage.py test --keepdb (reutiliza db)
```

---

## 📊 MÉTRICAS DE COBERTURA OBJETIVO

```
Modelos: 90%+ (Hospital, Ambito, Estandar, Evaluacion, Indicador, etc)
Vistas: 80%+ (detalle_hospital, crear_evaluacion, etc)
Servicios: 95%+ (get_mandatory_ids, calculos, filtros)
Serializers: 85%+ (validación, transformación)
Overall: 85%+
```

---

## ⚠️ RIESGOS & MITIGACIÓN

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|-------------|--------|-----------|
| Oracle DB no disponible durante tests | Media | Alto | Usar base de datos test separada |
| Sequences generadas incorrectamente | Baja | Crítico | Mock sequence si es necesario |
| Tests lentos (queries no optimizadas) | Alta | Medio | Usar --keepdb, prefetch_related |
| Fixtures desactualizadas | Media | Medio | Datos fixture versionados con migraciones |
| Errores de encoding (caracteres especiales) | Baja | Bajo | UTF-8 encoding verificado |

---

## 📈 IMPLEMENTACIÓN PROGRESIVA

### Fase 1: CRÍTICA (Week 1)
- Tests de ID Generation (ObservacionProtocolo, Indicador, EvaluacionIndicador)
- Tests de Restricciones Únicas (duplicados)
- Tests de Integridad Referencial

### Fase 2: IMPORTANTE (Week 2)
- Tests de Cálculos Automáticos
- Tests de Filtrados
- Tests de Vistas

### Fase 3: COMPLEMENTARIA (Week 3)
- Tests de API
- Tests de Integridad de Datos
- Tests de Performance

### Fase 4: STRESS & CARGA (Week 4) - ⭐ NUEVO
- **Tests de subida de archivos múltiples** (100 archivos, 5-50MB)
- **Concurrencia** (race conditions, connection pooling)
- **Memory leak detection** (psutil monitoring)
- **Large dataset queries** (1M evaluaciones)
- **Storage quota & cleanup** (100GB limit)
- **Bulk import/export** (50K records CSV)

### Fase 5: MANTENIMIENTO (Ongoing)
- Tests de Edge Cases
- Tests de Regresión
- Coverage monitoring

---

## ✅ CHECKLIST PRE-IMPLEMENTACIÓN

- [ ] Revisar y validar este plan con el equipo
- [ ] Aprobar fixtures de test
- [ ] Configurar database de test en Oracle
- [ ] Instalar dependencies (factory_boy, faker, coverage, locust para stress)
- [ ] Configurar CI/CD para ejecutar tests
- [ ] Documentar naming conventions para tests
- [ ] Revisar Fase 1 y aprobar
- [ ] Configurar environment para Stress Tests (Fase 4):
  - [ ] Directorios temporales para pruebas de archivos
  - [ ] Monitor de recursos (psutil, memory profiling)
  - [ ] Herramientas load testing (locust, Apache JMeter)
  - [ ] Storage quota limits configurados
- [ ] ¿LISTO PARA IMPLEMENTAR FASE 1?

---

**Nota**: Este plan fue generado analizando los errores previos (ORA-01400, ORA-00001) 
y las áreas críticas del sistema. INCLUYE SECCIÓN NUEVA (Fase 4) de stress tests para:
- Subida de archivos masivos
- Pruebas de concurrencia
- Memory leak detection
- Large dataset performance
- Storage quota management

Está listo para revisión y aprobación antes de implementar.
