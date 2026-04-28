# Script para crear los indicadores del ejemplo del usuario

# Ejecutar en: python manage.py shell

from datetime import date
from hospitales.models import Hospital, Ambito, Estandar, Indicador, IndicadorDimension, EvaluacionIndicador
from django.contrib.auth.models import User

# ========== CREAR INDICADOR BASE ==========

indicador = Indicador.objects.create(
    nombre="Identificación del Paciente",
    codigo="IND-001",
    descripcion="Verificar que los pacientes estén correctamente identificados mediante brazalete",
    
    # Relación
    estandar=Estandar.objects.filter(codigo__startswith="DP").first(),  # Ajusta según tu estructura
    
    # Fórmula
    formula_descripcion="Nº de pacientes correctamente identificados en el servicio de Hospitalización indiferenciada / Nº Total de Pacientes evaluados en el Servicio de Hospitalización indiferenciada × 100",
    formula_numerador="pacientes_identificados_correctamente",
    formula_denominador="total_pacientes_evaluados",
    multiplicador=100,
    
    # Umbrales
    umbral_cumplimiento=90.00,
    umbral_minimo=70.00,
    
    # Periodicidad
    periodicidad='trimestral',
    
    # Metadatos
    fuente_datos_primaria="Observación directa del brazalete",
    fuente_datos_secundaria="Pautas de evaluación de identificación de pacientes",
    metodologia="Cálculo muestral con días cama del año anterior + randomización de días hábiles",
    responsable="Enfermera Unidad de Hospitalización Indiferenciada"
)

print(f"✅ Indicador creado: {indicador}")

# ========== CREAR DIMENSIONES ==========

# DIMENSIÓN 1: Medicina
dim_medicina = IndicadorDimension.objects.create(
    indicador=indicador,
    nombre="Identificación del Paciente de Medicina",
    codigo="IND-001.1",
    poblacion_descripcion="Pacientes adultos (>15 años), incluyendo gineco-obstétricas, en Hospitalización Indiferenciada",
    umbral_cumplimiento=90.00,
    metodologia="Cálculo muestral con días cama del año anterior + randomización de días hábiles",
    orden=1
)
print(f"✅ Dimensión creada: {dim_medicina}")

# DIMENSIÓN 2: Pediátrico
dim_pediatrico = IndicadorDimension.objects.create(
    indicador=indicador,
    nombre="Identificación del Paciente Pediátrico",
    codigo="IND-001.2",
    poblacion_descripcion="Pacientes Pediátricos (<15 años) en Hospitalización Indiferenciada",
    umbral_cumplimiento=80.00,
    metodologia="Evaluaciones por oportunidad (cada día de estadía del paciente pediátrico)",
    orden=2
)
print(f"✅ Dimensión creada: {dim_pediatrico}")

# DIMENSIÓN 3: Recién Nacido
dim_neonato = IndicadorDimension.objects.create(
    indicador=indicador,
    nombre="Identificación del Paciente Recién Nacido",
    codigo="IND-001.3",
    poblacion_descripcion="Pacientes Recién Nacidos en Hospitalización Indiferenciada",
    umbral_cumplimiento=80.00,
    metodologia="Evaluaciones por oportunidad (cada día de estadía del recién nacido)",
    orden=3
)
print(f"✅ Dimensión creada: {dim_neonato}")

# ========== CREAR EVALUACIONES DE EJEMPLO ==========

# Obtener un hospital de ejemplo
hospital = Hospital.objects.first()  # O especificar: Hospital.objects.get(nombre="...")
evaluador = User.objects.first()  # O especificar el usuario

# TRIMESTRE 1 (Enero - Marzo 2026)

# Evaluación Medicina - Trimestre 1
eval_medicina_q1 = EvaluacionIndicador.objects.create(
    hospital=hospital,
    dimension=dim_medicina,
    fecha_evaluacion=date(2026, 3, 31),
    periodo_inicio=date(2026, 1, 1),
    periodo_fin=date(2026, 3, 31),
    numerador=87,  # 87 pacientes correctamente identificados
    denominador=100,  # de 100 evaluados
    evaluador=evaluador,
    observaciones="Se encontraron 3 pacientes con brazalete ilegible. Se recomendó cambio de brazalete."
)
# Valor calculado: 87.00% (NO CUMPLE, umbral es 90%)
print(f"✅ Evaluación Q1 Medicina: {eval_medicina_q1.valor_calculado}% - Cumple: {eval_medicina_q1.cumple}")

# Evaluación Pediátrico - Trimestre 1
eval_pediatrico_q1 = EvaluacionIndicador.objects.create(
    hospital=hospital,
    dimension=dim_pediatrico,
    fecha_evaluacion=date(2026, 3, 31),
    periodo_inicio=date(2026, 1, 1),
    periodo_fin=date(2026, 3, 31),
    numerador=45,  # 45 pacientes pediátricos correctamente identificados
    denominador=50,  # de 50 evaluados
    evaluador=evaluador,
    observaciones="Cumple satisfactoriamente con protocolo de identificación pediátrica."
)
# Valor calculado: 90.00% (CUMPLE, umbral es 80%)
print(f"✅ Evaluación Q1 Pediatría: {eval_pediatrico_q1.valor_calculado}% - Cumple: {eval_pediatrico_q1.cumple}")

# Evaluación Recién Nacido - Trimestre 1
eval_neonato_q1 = EvaluacionIndicador.objects.create(
    hospital=hospital,
    dimension=dim_neonato,
    fecha_evaluacion=date(2026, 3, 31),
    periodo_inicio=date(2026, 1, 1),
    periodo_fin=date(2026, 3, 31),
    numerador=32,  # 32 recién nacidos correctamente identificados
    denominador=40,  # de 40 evaluados
    evaluador=evaluador,
    observaciones="Se identificó problema con pulseras recién nacidos. Coordinación con neonatología en progreso."
)
# Valor calculado: 80.00% (CUMPLE, umbral es 80%)
print(f"✅ Evaluación Q1 Recién Nacidos: {eval_neonato_q1.valor_calculado}% - Cumple: {eval_neonato_q1.cumple}")

print("\n" + "="*70)
print("✅ DATOS CREADOS EXITOSAMENTE")
print("="*70)

# ========== CONSULTAS ÚTILES ==========

print("\n📊 RESUMEN DE EVALUACIONES:")
print("-" * 70)

# Mostrar todas las evaluaciones creadas
evaluaciones = EvaluacionIndicador.objects.filter(
    hospital=hospital,
    periodo_fin=date(2026, 3, 31)
)

for eval in evaluaciones:
    status = "✅ CUMPLE" if eval.cumple else "❌ NO CUMPLE"
    print(f"\n{eval.dimension.nombre}")
    print(f"  Período: {eval.periodo_inicio} a {eval.periodo_fin}")
    print(f"  Numerador: {eval.numerador} / Denominador: {eval.denominador}")
    print(f"  Valor: {eval.valor_calculado}% (Umbral: {eval.dimension.umbral_cumplimiento}%)")
    print(f"  Diferencia: {eval.diferencia:+.2f}%")
    print(f"  Estado: {status}")
    if eval.observaciones:
        print(f"  Observaciones: {eval.observaciones}")

# ========== ESTADÍSTICAS ==========

print("\n" + "="*70)
print("📈 ESTADÍSTICAS DEL INDICADOR")
print("="*70)

total_evals = evaluaciones.count()
cumplidas = evaluaciones.filter(cumple=True).count()
no_cumplidas = evaluaciones.filter(cumple=False).count()

print(f"\nTotal evaluaciones: {total_evals}")
print(f"Cumplidas: {cumplidas} ({cumplidas*100//total_evals}%)")
print(f"No cumplidas: {no_cumplidas} ({no_cumplidas*100//total_evals}%)")

# Promedio de valor calculado
from django.db.models import Avg
promedio = evaluaciones.aggregate(Avg('valor_calculado'))['valor_calculado__avg']
print(f"\nPromedio de cumplimiento: {promedio:.2f}%")

# ========== QUERIES ADICIONALES ==========

print("\n" + "="*70)
print("🔍 QUERIES ÚTILES PARA USAR DESPUÉS")
print("="*70)

print("""
# Obtener indicadores no cumplidos del mes
from django.db.models import Q
from datetime import date

no_cumplidas = EvaluacionIndicador.objects.filter(
    cumple=False,
    periodo_fin__month=3,
    periodo_fin__year=2026
)

for eval in no_cumplidas:
    print(f"{eval.hospital} - {eval.dimension.nombre}: {eval.valor_calculado}%")

# Obtener evolución de un indicador en el tiempo
dim = IndicadorDimension.objects.get(codigo="IND-001.1")
historico = EvaluacionIndicador.objects.filter(dimension=dim).order_by('periodo_fin')

for eval in historico:
    status = "✅" if eval.cumple else "❌"
    print(f"{eval.periodo_fin}: {eval.valor_calculado}% {status}")

# Obtener hospitales con indicadores críticos (< 70%)
hospitales_criticos = EvaluacionIndicador.objects.filter(
    valor_calculado__lt=70
).values('hospital__nombre').distinct()

# Filtrar por dimensión específica
indicador = Indicador.objects.get(codigo="IND-001")
evals_medicina = EvaluacionIndicador.objects.filter(
    dimension__indicador=indicador,
    dimension__nombre__contains="Medicina"
)
""")

print("\n✅ Script completado exitosamente!")
