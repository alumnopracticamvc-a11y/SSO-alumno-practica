# 📝 PROPUESTA ALTERNATIVA PARA TI
## Integración de SEEA sin Infraestructura Nueva (Opción Local)

**Fecha:** 9 Abril 2026  
**Para:** Departamento de Informática, Servicio de Salud O'Higgins  
**Asunto:** Propuesta de implementación de SEEA integrando infraestructura existente

---

## Problema Identificado

- SEEA está en Django (Python)
- FONENDO está en PHP/Apache
- TI expresa: "No podemos añadir nueva infraestructura sin costos de cloud"
- Solución actual: Reescribir todo en PHP (4-6 meses, $11k-23k costo)

---

## Propuesta: Integración Híbrida Local

### Arquitectura

```
┌────────────────────────────────────────────────────────┐
│  DATACENTER LOCAL - Infraestructura TI Existente      │
├────────────────────────────────────────────────────────┤
│                                                        │
│  ┌─────────────────────────┐  ┌──────────────┐        │
│  │   FONENDO (PHP/Apache)  │  │   SEEA       │        │
│  │  Sistema de Pacientes   │  │  (Docker     │        │
│  │  + Reportes             │  │   Container) │        │
│  │  + Integración          │  │   Django     │        │
│  └──────────┬──────────────┘  └──────┬───────┘        │
│             │                        │                │
│             └────────HTTP/REST───────┘                │
│                   (JSON API)                          │
│             ↓                                         │
│  ┌─────────────────────────────────────────┐         │
│  │   Oracle Database (Existente)           │         │
│  │   - Tablas FONENDO                      │         │
│  │   - Tablas SEEA (nuevo schema)          │         │
│  │   - Vistas compartidas (si es needed)   │         │
│  └─────────────────────────────────────────┘         │
│                                                       │
└────────────────────────────────────────────────────────┘
```

### Ventajas

✅ **Cero infraestructura nueva en cloud**
- Una VM local más (Docker Host) = infraestructura que TI ya maneja
- Una base de datos Oracle existente = sin DBaaS cost
- Sin créditos OCI, sin costo mensual variable

✅ **Integración limpia vía API**
- FONENDO HTTP → SEEA REST Endpoints
- JSON standardizado
- Desacoplamiento: cada sistema con su stack
- Fácil de versionar y monitorear

✅ **Sin reescritura de código**
- Mantiene Django intact
- API REST ya existe en código
- Solo configuración + deployment

✅ **Bajo costo operacional**
- Docker container = minimal recursos
- 1 vCPU + 2 GB RAM mínimo (VM económica)
- Storage local en datacenter existente = sin pago por datos

---

## Implementación

### Fase 1: Preparación (2 semanas)

1. **Análisis de infraestructura TI**
   - Identificar VM disponible o cargar en servidor existente
   - Verificar conectividad a BD Oracle existente
   - Planificar red: FONENDO → SEEA access

2. **Preparación de imagen Docker**
   - Docker image con Python 3.11 + Django
   - Configuración conexión a Oracle local
   - Healthcheck endpoint

3. **Documentación técnica**
   - API Rest endpoints para FONENDO
   - Diagrama de integración
   - Procedimientos de backup/restore

### Fase 2: Deployment (1 semana)

1. **Deployment del contenedor SEEA**
   - Docker run o docker-compose en VM local
   - Configuración variables de entorno
   - Test de conectividad A BD Oracle

2. **Configuración de acceso**
   - FONENDO obtiene credenciales API
   - Tests de endpoints REST

3. **Capacitación TI**
   - Cómo reiniciar el servicio
   - Cómo revisar logs
   - Monitoreo básico

### Fase 3: Integración (2-3 semanas)

1. **Implementación en FONENDO**
   - Módulo PHP que consume API SEEA
   - UI para gestión de evaluaciones
   - Reportes integrados

2. **Testing completo**
   - UAT: Usuarios finales prueban integración
   - Stress test: Múltiples usuarios simultáneos

3. **Go-live**
   - Migración de datos existentes
   - Cutover plan
   - Soporte post-go

---

## Costos Estimados

| Ítem | Costo | Notas |
||---|---|---|
| **Infraestructura** | $0 | VM local existente |
| **DBaaS** | $0 | Oracle local existente |
| **Desarrollo** | ~$3,000-4,000 | 2-3 semanas integración |
| **Testing** | ~$1,500-2,000 | 1 semana QA |
| **Deployment** | ~$1,000-1,500 | Configuración + docs |
| **Soporte post-go** | ~$1,000-1,500 | 1-2 semanas follow-up |
| **TOTAL** | **$6,500-9,000** | One-time |

**Vs.**
- Django rewrite en PHP: $11,000-23,000
- Django en OCI: $1,440/año + $3,000-4,000 inicial
- **Esta propuesta = 60% menor costo que reescritura**

---

## Riesgos y Mitigación

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|---|---|---|
| **TI no tiene VM disponible** | Media | Alto | Presupuestar VM pequeña (cost-effective) |
| **Conectividad Oracle falla** | Baja | Medio | Instalar cliente Oracle local + test |
| **Docker no permitido en TI** | Baja | Alto | Alternativa: Deploy directo en VM (sin Docker) |
| **Performance degradación** | Baja | Medio | Monitoreo APM + escalamiento fácil |
| **Conflictos de schema Oracle** | Media | Medio | Schema separado + vistas compartidas si needed |

---

## Comparativa: 3 Opciones

| | **Opción A: Django Local (Propuesta)** | **Opción B: Django OCI** | **Opción C: PHP Rewrite** |
|---|---|---|---|
| **Costo Infra** | $0 one-time | $60-120/mes | $0 |
| **Costo Desarrollo** | $6,500-9,000 | $3,000-4,000 | $11,000-23,000 |
| **Timeline** | 5-6 semanas | 4-5 semanas | 24 semanas |
| **Calidad** | ✅✅ Alta | ✅✅ Alta | ⚠️ Media |
| **TI Friction** | ✅ Bajo | ❌ Alto | ✅ Bajo |
| **Mantenibilidad** | ✅✅ Excelente | ✅✅ Excelente | ⚠️ Media |
| **Escalabilidad** | ✅ Fácil | ✅ Muy fácil | ⚠️ Difícil |
| **Recomendación** | ✅✅ **PRIMERA OPCIÓN** | ✅ Segunda opción | ❌ No recomendada |

---

## Roadmap Propuesto

```
Semana 1-2:     Análisis infra TI + Preparación Docker
                ↓
Semana 3:       Deployment local + Configuración
                ↓
Semana 4-6:     Integración FONENDO + Testing
                ↓
Semana 7:       UAT + Capacitación TI
                ↓
Semana 8:       Go-live + Soporte

TOTAL: 8 semanas (vs 24 para PHP rewrite)
```

---

## Requisitos de Aprobación

Para que TI apruebe esta propuesta:

1. ✅ Confirmar VM disponible (1 vCPU, 2 GB RAM mínimo)
2. ✅ Acceso a Oracle existente + schema separado
3. ✅ Permitir Docker o alternativa containerización
4. ✅ Acceso a red entre FONENDO ↔ SEEA
5. ✅ Responsabilidad de backups/monitoring (TI la toma)

---

## Conclusión

**Esta propuesta ofrece:**
- ✅ Mantiene código Django de calidad
- ✅ Integración limpia sin reescritura
- ✅ Costo 50% menor que reescritura en PHP
- ✅ Timeline 75% más corto
- ✅ Zero nueva infraestructura cloud
- ✅ Integración dentro de datacenter TI existente

**Es la opción más equilibrada entre:**
- Costos
- Timeline
- Calidad
- Satisfacción TI
