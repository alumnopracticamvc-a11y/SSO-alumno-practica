# 🚀 PLAN DE IMPLEMENTACIÓN: INDICADORES CUANTITATIVOS

## Resumen Ejecutivo

Tu problema: Tienes **PuntoVerificacion** (cualitativo: sí/no) pero necesitas **Indicadores** (cuantitativos: fórmula con resultado %).

**Solución:** 3 modelos nuevos:
1. `Indicador` - Define el indicador (fórmula, umbral general, periodicidad)
2. `IndicadorDimension` - Variantes (medicina, pediátrico, neonato)
3. `EvaluacionIndicador` - Resultados reales (numerador, denominador, % calculado)

---

## 📋 PASO A PASO

### ✅ PASO 1: Agregar Modelos (5 minutos)

**Archivo:** `hospitales/models.py`

1. Ir al final del archivo
2. Copiar TODO el contenido de: `docs/MODELOS_INDICADORES_CODIGO.py`
3. Pegar al final de `models.py`

**Importes necesarios (verificar que estén en el top):**
```python
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import date
```

---

### ✅ PASO 2: Crear Migración (2 minutos)

```bash
cd c:\Users\Practicante\servicio_salud_ohiggins
python manage.py makemigrations hospitales
```

Verás algo como:
```
Migrations for 'hospitales':
  hospitales/migrations/XXXX_indicadores.py
    - Create model Indicador
    - Create model IndicadorDimension
    - Create model EvaluacionIndicador
```

Luego ejecutar:
```bash
python manage.py migrate
```

---

### ✅ PASO 3: Registrar en Admin (5 minutos)

**Archivo:** `hospitales/admin.py`

1. Ir al final del archivo (después del último `admin.site.register()`)
2. Copiar TODO el contenido de: `docs/ADMIN_INDICADORES.py`
3. Pegar al final

**Importes necesarios (verificar que existan):**
```python
from django.contrib.admin import admin
from django.utils.html import format_html
from .models import Indicador, IndicadorDimension, EvaluacionIndicador
```

---

### ✅ PASO 4: Crear Datos de Ejemplo (2 minutos)

Ejecutar en shell:
```bash
python manage.py shell < docs/SCRIPT_CREAR_INDICADORES.py
```

O manualmente en Django shell:
```bash
python manage.py shell
```

Luego copiar-pegar el contenido de `docs/SCRIPT_CREAR_INDICADORES.py`

---

### ✅ PASO 5: Verificar en Admin (1 minuto)

1. Ir a: http://localhost:8000/admin/
2. Ver las nuevas secciones:
   - **Indicadores**
   - **Dimensiones de Indicadores**
   - **Evaluaciones de Indicadores**

Deberías ver el ejemplo de "Identificación del Paciente" con sus 3 dimensiones.

---

## ✨ Resultado Final

### Estructura

```
Indicador: IND-001 "Identificación del Paciente"
    ├─ Dimensión 1: Medicina (umbral 90%)
    │   └─ Evaluaciones Q1, Q2, Q3, Q4, ...
    │
    ├─ Dimensión 2: Pediátrico (umbral 80%)
    │   └─ Evaluaciones Q1, Q2, Q3, Q4, ...
    │
    └─ Dimensión 3: Recién Nacido (umbral 80%)
        └─ Evaluaciones Q1, Q2, Q3, Q4, ...
```

### Interfaz Admin

```
🏥 Hospital: Hospital Regional

📊 INDICADOR: Identificación del Paciente

┌─ Dimensión: Medicina
│  Período: 2026-01-01 a 2026-03-31
│  Numerador: 87
│  Denominador: 100
│  Resultado: 87.00%
│  Umbral: 90.00%
│  Estado: ❌ NO CUMPLE (-3.00%)
│  Evaluador: Juan García
│  Observaciones: Se encontraron 3 pacientes con brazalete ilegible
│
├─ Dimensión: Pediátrico
│  Período: 2026-01-01 a 2026-03-31
│  Numerador: 45
│  Denominador: 50
│  Resultado: 90.00%
│  Umbral: 80.00%
│  Estado: ✅ CUMPLE (+10.00%)
│  Evaluador: María López
│
└─ Dimensión: Recién Nacido
   Período: 2026-01-01 a 2026-03-31
   Numerador: 32
   Denominador: 40
   Resultado: 80.00%
   Umbral: 80.00%
   Estado: ✅ CUMPLE (+0.00%)
   Evaluador: Carlos Moreno
```

---

## 🎯 Casos de Uso

### 1. Crear Un Nuevo Indicador

**En Admin:**
1. Ir a "Indicadores" → "Agregar"
2. Llenar datos:
   - Código: `IND-002`
   - Nombre: `Higiene de Manos`
   - Fórmula: `Nº de momentos con higiene correcta / Nº total de momentos × 100`
   - Umbral: `95%`
   - Periodicidad: `Trimestral`
3. Guardar
4. En la sección "Dimensiones", agregar variantes (ej: UCI, Quirófano, etc.)

### 2. Crear Una Evaluación

**En Admin:**
1. Ir a "Evaluaciones de Indicadores" → "Agregar"
2. Seleccionar:
   - Hospital: `Hospital Regional`
   - Dimensión: `IND-001.1 - Medicina`
   - Período: `2026-01-01` a `2026-03-31`
3. Ingresar datos:
   - Numerador: `87`
   - Denominador: `100`
4. Guardar
5. **Automáticamente se calcula:**
   - Valor: `87.00%`
   - Cumple: `False` (87 < 90)
   - Diferencia: `-3.00%`

### 3. Generar Reportes

```python
# En una vista o script

from hospitales.models import EvaluacionIndicador
from django.db.models import Avg, Count, Q

# Indicadores del Q1 2026 no cumplidos
no_cumplidas = EvaluacionIndicador.objects.filter(
    cumple=False,
    periodo_fin__year=2026,
    periodo_fin__month=3
)

print(f"Total no cumplidas: {no_cumplidas.count()}")

# Promedio de cumplimiento por hospital
from django.db.models import Case, When, Value, IntegerField

hospitales = EvaluacionIndicador.objects.filter(
    periodo_fin__year=2026
).values('hospital__nombre').annotate(
    promedio=Avg('valor_calculado'),
    cumplidas=Count(Case(When(cumple=True, then=1)))
)

for h in hospitales:
    print(f"{h['hospital__nombre']}: Promedio {h['promedio']:.0f}% - {h['cumplidas']} cumplidas")
```

---

## 📱 Frontend (Opcional - Próxima Fase)

Para mostrar indicadores en templates:

```django
{# templates/hospital_indicadores.html #}

{% for indicador in hospital.evaluaciones_indicadores.all %}
    <div class="card">
        <h5>{{ indicador.dimension.nombre }}</h5>
        <p>Período: {{ indicador.periodo_inicio }} a {{ indicador.periodo_fin }}</p>
        
        <div class="progress">
            <div 
                class="progress-bar {% if indicador.cumple %}bg-success{% else %}bg-danger{% endif %}"
                style="width: {{ indicador.valor_calculado }}%"
            >
                {{ indicador.valor_calculado }}%
            </div>
        </div>
        
        <p><small>Umbral: {{ indicador.dimension.umbral_cumplimiento }}%</small></p>
        <small>{{ indicador.observaciones }}</small>
    </div>
{% endfor %}
```

---

## 🔗 API REST (Próxima Fase)

Para integración FONENDO:

```python
# hospitales/serializers.py

class IndicadorDimensionSerializer(serializers.ModelSerializer):
    class Meta:
        model = IndicadorDimension
        fields = ['codigo', 'nombre', 'umbral_cumplimiento']

class EvaluacionIndicadorSerializer(serializers.ModelSerializer):
    dimension = IndicadorDimensionSerializer()
    
    class Meta:
        model = EvaluacionIndicador
        fields = [
            'hospital',
            'dimension',
            'periodo_inicio',
            'periodo_fin',
            'numerador',
            'denominador',
            'valor_calculado',
            'cumple'
        ]

# hospitales/viewsets.py

class EvaluacionIndicadorViewSet(viewsets.ModelViewSet):
    queryset = EvaluacionIndicador.objects.all()
    serializer_class = EvaluacionIndicadorSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['hospital', 'cumple', 'periodo_fin']
```

API Endpoints:
```
GET  /api/v1/indicadores/
GET  /api/v1/indicadores/{id}/
POST /api/v1/indicadores/

GET  /api/v1/evaluaciones-indicadores/?hospital_id=1&cumple=false
POST /api/v1/evaluaciones-indicadores/
```

---

## ❓ Preguntas Frecuentes

### P1: ¿Qué pasa si cambio el numerador/denominador?

**R:** Al guardar, se recalculan automáticamente:
- `valor_calculado`
- `cumple`
- `diferencia`

No requiere acción manual.

### P2: ¿Cómo manejo evaluaciones de períodos anteriores?

**R:** Son históricos. `EvaluacionIndicador` tiene `unique_together = ['hospital', 'dimension', 'periodo_fin']`, lo que significa una evaluación por período.

Si necesitas corregir: edita la existente o crea una nueva con fecha diferente.

### P3: ¿Puedo tener diferentes umbrales por hospital?

**R:** Actualmente no está modelado. Opciones:
1. **Simplemente no usar** - usar umbral general (más simple)
2. **Crear campo** en `EvaluacionIndicador` para umbral override
3. **Usar contexto** - guardar en observaciones si aplica excepción

### P4: ¿Cómo exporto a FONENDO?

**R:** Usar serializer y hacer POST a FONENDO API:

```python
from hospitales.serializers import EvaluacionIndicadorSerializer

evals = EvaluacionIndicador.objects.filter(
    hospital__codigo_fonendo='12345',
    periodo_fin=date(2026, 3, 31)
)

for eval in evals:
    data = EvaluacionIndicadorSerializer(eval).data
    # POST a FONENDO
    response = requests.post(
        'https://api.fonendo.cl/v2/indicadores/upload',
        json=data,
        headers={'Authorization': f'Bearer {FONENDO_TOKEN}'}
    )
```

### P5: ¿Puedo eliminar evaluaciones?

**R:** Mejor opción: marcar como "anulada" con un campo extra en el modelo:

```python
estado = CharField(choices=[
    ('vigente', 'Vigente'),
    ('anulada', 'Anulada'),
], default='vigente')
```

Esto mantiene auditoría sin pérdida de datos.

---

## 📊 Documentos de Referencia

Tienes 4 documentos en `/docs/`:

1. **ARQUITECTURA_INDICADORES.md** - Explicación conceptual
2. **MODELOS_INDICADORES_CODIGO.py** - Modelos para copiar-pegar
3. **ADMIN_INDICADORES.py** - Admin para copiar-pegar
4. **SCRIPT_CREAR_INDICADORES.py** - Script de ejemplo

---

## ✅ Checklist de Implementación

- [ ] Copiar modelos a `models.py`
- [ ] Ejecutar `makemigrations`
- [ ] Ejecutar `migrate`
- [ ] Copiar admin a `admin.py`
- [ ] Reiniciar servidor Django
- [ ] Ir a `/admin/` y verificar nuevas secciones
- [ ] Ejecutar script de ejemplo
- [ ] Crear 2-3 indicadores reales
- [ ] Probar UI en admin
- [ ] Documentar para el equipo

---

## 🚀 Próximas Fases

**Fase 1: API REST** (1-2 días)
- Serializers + ViewSets
- Endpoints GET/POST/PUT
- Test con Postman

**Fase 2: Frontend** (2-3 días)
- Dashboard de indicadores
- Gráficas de cumplimiento
- Exportar PDF

**Fase 3: Integraciones** (3-5 días)
- FONENDO export
- Notificaciones automáticas (correo)
- WebHooks para cambios

**Fase 4: Analytics** (3-5 días)
- Predictivo: pronóstico próximo cumplimiento
- Clustering: hospitales similares
- Alertas inteligentes

---

## 📞 Soporte

Si tienes dudas con:
- **Modelos**: Ver `ARQUITECTURA_INDICADORES.md` sección "Modelo Relacional"
- **Admin**: Ver `ADMIN_INDICADORES.py` comentarios
- **Datos**: Ejecutar `SCRIPT_CREAR_INDICADORES.py`
- **Queries**: Ver `ARQUITECTURA_INDICADORES.md` sección "Queries Útiles"

¡Adelante! 🎯
