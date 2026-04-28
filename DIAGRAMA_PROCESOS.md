# 📊 DIAGRAMA DE PROCESOS
## Sistema de Gestión de Indicadores de Calidad y Seguridad Hospitalaria
**Red de O'Higgins - Acreditación en Salud**

---

## 📋 TABLA DE CONTENIDOS

1. [Introducción](#introducción)
2. [Diagrama General del Sistema](#diagrama-general-del-sistema)
3. [Proceso 1: Autenticación y Acceso](#proceso-1-autenticación-y-acceso)
4. [Proceso 2: Gestión de Indicadores](#proceso-2-gestión-de-indicadores)
5. [Proceso 3: Evaluación de Estándares](#proceso-3-evaluación-de-estándares)
6. [Proceso 4: Generación de Reportes](#proceso-4-generación-de-reportes)
7. [Proceso 5: Flujo de Permisos por Rol](#proceso-5-flujo-de-permisos-por-rol)
8. [Descripción de Procesos](#descripción-de-procesos)

---

## 📌 INTRODUCCIÓN

Este documento presenta visualmente los procesos principales del sistema, mostrando flujos, decisiones, actores y resultados.

**Símbolos utilizados:**
- **Óvalos** → Inicio/Fin
- **Rectángulos** → Acciones/Actividades
- **Rombos** → Decisiones
- **Cilindros** → Base de Datos
- **Flechas** → Flujo

---

## 🎯 DIAGRAMA GENERAL DEL SISTEMA

```
┌─────────────────────────────────────────────────────────────────┐
│              SISTEMA DE GESTIÓN DE CALIDAD                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  Usuarios               Aplicación Web              BD           │
│  ┌─────────┐            ┌────────────┐         ┌──────────┐    │
│  │ Admin   │            │  Dashboard │◄────────┤ Hospital │    │
│  ├─────────┤            ├────────────┤         ├──────────┤    │
│  │Evaluador│────HTTP───▶│ Indicador  │◄────────┤ Ambito   │    │
│  ├─────────┤            ├────────────┤         ├──────────┤    │
│  │Encargado│            │ Evaluacion │◄────────┤ Estandar │    │
│  └─────────┘            ├────────────┤         ├──────────┤    │
│                         │ Protocolo  │◄────────┤Evaluacion│    │
│                         ├────────────┤         ├──────────┤    │
│                         │  Reportes  │◄────────┤ Protocolo│    │
│                         └────────────┘         └──────────┘    │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🔐 PROCESO 1: AUTENTICACIÓN Y ACCESO

```mermaid
graph TD
    A["👤 Usuario Abre Navegador"] --> B["📱 Ve Página de Login"]
    B --> C{¿Primer Acceso?}
    
    C -->|SÍ| D["🆕 Haz clic en Registrarse"]
    C -->|NO| E["🔑 Ingresa RUT y Contraseña"]
    
    D --> F["📝 Completa Formulario Registro"]
    F --> G["✅ Sistema Valida Datos"]
    G --> H{¿Datos Válidos?}
    
    H -->|NO| I["❌ Muestra Error"]
    I --> F
    
    H -->|SÍ| J["💾 Guarda Usuario en BD"]
    J --> K["📧 Envía Email de Bienvenida"]
    K --> E
    
    E --> L["🔍 Sistema Verifica Credenciales"]
    L --> M{¿Credenciales Correctas?}
    
    M -->|NO| N["❌ Muestra 'Datos Incorrectos'"]
    N --> E
    
    M -->|SÍ| O["📋 Obtiene Rol del Usuario"]
    O --> P["🏥 Carga Hospital Asignado"]
    P --> Q["🎨 Muestra Dashboard"]
    Q --> R["✅ Sesión Activa"]
    
    style A fill:#e1f5ff
    style R fill:#c8e6c9
    style N fill:#ffccbc
    style I fill:#ffccbc
```

---

## 📊 PROCESO 2: GESTIÓN DE INDICADORES

```mermaid
graph TD
    A["🏠 Usuario en Dashboard"] --> B{"¿Qué Desea Hacer?"}
    
    B -->|Ver Indicadores| C["📋 Haz Clic en 'Ver Todos'"]
    B -->|Crear Nuevo| D["➕ Haz Clic en 'Crear Indicador'"]
    B -->|Editar| E["✏️ Haz Clic en 'Editar'"]
    
    C --> F["📊 Se Carga Lista de Indicadores"]
    F --> G["🔍 Pueden Usar Filtros"]
    G --> H{¿Selecciona Filtro?}
    H -->|SÍ| I["🎯 Filtra por Ámbito/Estándar"]
    H -->|NO| J["📋 Ve Todos los Indicadores"]
    I --> J
    J --> K["🖱️ Haz Clic en Indicador para Ver Detalles"]
    K --> L["📄 Se Abre Detalle del Indicador"]
    
    D --> M["📝 Abre Formulario de Creación"]
    M --> N["✍️ Completa Campos Obligatorios"]
    N --> O["🎯 Selecciona Estándar Relacionado"]
    O --> P["📐 Ingresa Numerador/Denominador"]
    P --> Q["📊 Sistema Genera Código Automático"]
    Q --> R["💾 Haz Clic en 'Guardar'"]
    R --> S{"¿Todos los Campos?"}
    S -->|NO| T["❌ Muestra Error: Campo Faltante"]
    T --> N
    S -->|SÍ| U["✅ Indicador Creado Exitosamente"]
    U --> V["📄 Se Abre Detalle del Indicador"]
    
    E --> W["📝 Abre Formulario de Edición"]
    W --> X["✍️ Modifica Campos Deseados"]
    X --> Y["💾 Haz Clic en 'Guardar Cambios'"]
    Y --> Z["✅ Cambios Guardados"]
    Z --> AA["📋 Vuelve a Lista"]
    
    style A fill:#e1f5ff
    style U fill:#c8e6c9
    style Z fill:#c8e6c9
    style T fill:#ffccbc
```

---

## ✅ PROCESO 3: EVALUACIÓN DE ESTÁNDARES

**Este es el proceso más importante del sistema**

```mermaid
graph TD
    A["👤 Evaluador Inicia Sesión"] --> B["🎯 Va a Indicador a Evaluar"]
    B --> C["📋 Haz Clic en 'Registrar Evaluación'"]
    C --> D["📅 Abre Formulario de Evaluación"]
    
    D --> E["📆 Selecciona Fecha de Evaluación"]
    E --> F["🔢 Ingresa NUMERADOR"]
    F --> G{¿Numerador<br/>Válido?}
    G -->|NO| H["❌ Error: Solo números"]
    H --> F
    G -->|SÍ| I["🔢 Ingresa DENOMINADOR"]
    
    I --> J{¿Denominador<br/>Válido?}
    J -->|NO| K["❌ Error: Solo números"]
    K --> I
    J -->|SÍ| L["🧮 Sistema Calcula % Automáticamente"]
    
    L --> M["📊 % = (Numerador / Denominador) × 100"]
    M --> N["📋 Se Muestra el % en Pantalla"]
    N --> O["💬 Ingresa Observaciones"]
    O --> P["📎 Adjunta Evidencia si es Necesario"]
    P --> Q["🔍 Selecciona Estado"]
    
    Q --> R{"¿% Cumple<br/>Umbral?"}
    R -->|SÍ| S["✅ Estado: CUMPLE"]
    R -->|NO| T["⚠️ Estado: NO CUMPLE"]
    
    S --> U["💾 Haz Clic en 'Guardar Evaluación'"]
    T --> U
    
    U --> V{"¿Todos los<br/>Campos OK?"}
    V -->|NO| W["❌ Muestra Campo Faltante"]
    W --> O
    V -->|SÍ| X["✅ Evaluación Guardada en BD"]
    
    X --> Y["📊 Se Actualiza Dashboard"]
    Y --> Z["📈 Se Recalculan Gráficos"]
    Z --> AA["✅ Proceso Completado"]
    
    style A fill:#e1f5ff
    style X fill:#c8e6c9
    style AA fill:#c8e6c9
    style W fill:#ffccbc
    style H fill:#ffccbc
    style K fill:#ffccbc
```

---

## 📈 PROCESO 4: GENERACIÓN DE REPORTES

```mermaid
graph TD
    A["👤 Usuario en Dashboard"] --> B["📊 Haz Clic en 'Reportes'"]
    B --> C["📋 Se Abre Página de Reportes"]
    
    C --> D{"¿Qué Tipo<br/>de Reporte?"}
    
    D -->|Indicadores Activos| E["🎯 Reporte de Indicadores"]
    D -->|Evaluaciones| F["✅ Reporte de Evaluaciones"]
    D -->|Cumplimiento| G["📊 Reporte de Cumplimiento"]
    D -->|Histórico| H["📈 Reporte Histórico 12 meses"]
    
    E --> I["🔍 Selecciona Hospital"]
    I --> J["🔍 Selecciona Ámbito Opcional"]
    J --> K["📋 Sistema Genera Reporte"]
    
    F --> L["📅 Selecciona Rango de Fechas"]
    L --> M["🔍 Selecciona Hospital"]
    M --> N["📋 Sistema Genera Reporte"]
    
    G --> O["📆 Selecciona Período"]
    O --> P["📊 Calcula % Promedio"]
    P --> Q["🎨 Genera Gráficos"]
    Q --> R["📋 Muestra Tabla Detallada"]
    
    H --> S["📈 Obtiene Datos de 12 Meses"]
    S --> T["📊 Genera Gráficos de Tendencia"]
    T --> U["📋 Muestra Evolución"]
    
    K --> V{"¿Usuario Desea<br/>Exportar?"}
    N --> V
    R --> V
    U --> V
    
    V -->|SÍ| W["📥 Haz Clic en 'Descargar Excel'"]
    V -->|NO| X["✅ Reporte en Pantalla"]
    
    W --> Y["📊 Genera Archivo .xlsx"]
    Y --> Z["📥 Se Descarga en Computador"]
    Z --> AA["✅ Archivo Listo para Power BI"]
    
    style A fill:#e1f5ff
    style Z fill:#c8e6c9
    style X fill:#c8e6c9
```

---

## 👥 PROCESO 5: FLUJO DE PERMISOS POR ROL

```mermaid
graph TD
    A["👤 Usuario Inicia Sesión"]
    
    A --> B{"¿Cuál es<br/>el Rol?"}
    
    B -->|ADMIN| C["🛡️ ADMINISTRADOR"]
    B -->|EVALUADOR| D["📊 EVALUADOR"]
    B -->|ENCARGADO| E["📋 ENCARGADO"]
    
    C --> C1["✅ Ver TODOS los hospitales"]
    C1 --> C2["✅ Crear indicadores en cualquier hospital"]
    C2 --> C3["✅ Crear/editar usuarios"]
    C3 --> C4["✅ Eliminar indicadores"]
    C4 --> C5["✅ Ver TODOS los reportes"]
    C5 --> C6["✅ Panel de administración completo"]
    
    D --> D1["✅ Ver indicadores de su hospital"]
    D1 --> D2["✅ Crear indicadores de su hospital"]
    D2 --> D3["✅ REGISTRAR EVALUACIONES"]
    D3 --> D4["✅ Ver reportes de su hospital"]
    D4 --> D5["❌ NO puede ver otros hospitales"]
    D5 --> D6["❌ NO puede eliminar indicadores"]
    D6 --> D7["❌ NO puede crear usuarios"]
    
    E --> E1["✅ Ver indicadores de su hospital"]
    E1 --> E2["✅ Crear indicadores de su hospital"]
    E2 --> E3["✅ CARGAR PROTOCOLOS"]
    E3 --> E4["✅ Registrar evaluaciones"]
    E4 --> E5["✅ Ver reportes de su hospital"]
    E5 --> E6["❌ NO puede ver otros hospitales"]
    E6 --> E7["❌ NO puede eliminar indicadores"]
    E7 --> E8["❌ NO puede crear usuarios"]
    
    style C fill:#ffccbc
    style D fill:#fff9c4
    style E fill:#c8e6c9
    style C6 fill:#ffccbc
    style D3 fill:#fff9c4
    style D7 fill:#ffccbc
    style E3 fill:#c8e6c9
    style E8 fill:#ffccbc
```

---

## 📝 DESCRIPCIÓN DE PROCESOS

### Proceso 1: Autenticación y Acceso

**Objetivo:** Permitir que usuarios se registren e ingresen al sistema de forma segura.

**Actores:**
- Usuario final
- Sistema de autenticación
- Base de datos

**Pasos Principales:**
1. Usuario abre navegador
2. Ingresa a página de login
3. **Si es nuevo:** Registra datos (nombre, RUT, email, contraseña)
4. **Si es existente:** Ingresa RUT y contraseña
5. Sistema valida credenciales contra BD
6. Si es correcto → Carga dashboard
7. Si es incorrecto → Muestra error y repite

**Validaciones:**
- Contraseña ≥ 10 caracteres
- RUT debe tener formato correcto
- Email válido
- Hospital debe existir

---

### Proceso 2: Gestión de Indicadores

**Objetivo:** Crear, editar y visualizar indicadores de calidad.

**Actores:**
- Admin (crear en cualquier hospital)
- Evaluador (crear en su hospital)
- Encargado (crear en su hospital)

**Pasos Principales:**

#### Crear Indicador:
1. Usuario hace clic en "Crear Indicador"
2. Completa formulario con:
   - Nombre descriptivo
   - Selecciona estándar relacionado
   - Ingresa numerador (¿qué se cuenta como cumplido?)
   - Ingresa denominador (¿total de qué?)
   - Define % requerido (umbral)
   - Selecciona periodicidad (mensual, trimestral, etc.)
3. Sistema genera código automáticamente (ej: H1-DP-001)
4. Guarda en BD
5. Muestra confirmación

#### Ver Indicadores:
1. Haz clic en "Ver Todos"
2. Puedes usar filtros (ámbito, estándar, periodicidad)
3. Se muestra tabla con todos los indicadores
4. Haz clic en uno para ver detalles

---

### Proceso 3: Evaluación de Estándares

**Objetivo:** Registrar mediciones de cumplimiento de indicadores (CRÍTICO).

**Actores:**
- Evaluador (registra evaluaciones)
- Encargado (puede registrar también)
- Admin (puede registrar en cualquier hospital)

**Pasos Principales:**
1. Evaluador selecciona indicador a evaluar
2. Hace clic en "Registrar Evaluación"
3. Se abre formulario donde ingresa:
   - **Fecha de evaluación** (cuándo se midió)
   - **Numerador** (cuántos cumplen)
   - **Denominador** (total evaluado)
4. **Sistema calcula automáticamente:**
   ```
   % = (Numerador / Denominador) × 100
   ```
5. Evaluador ingresa observaciones
6. Adjunta evidencia (archivo PDF, foto, etc.)
7. Sistema asigna estado automáticamente según %:
   - 100% → CUMPLE
   - 80-99% → CUMPLE PARCIAL
   - <80% → NO CUMPLE
8. Hace clic en "Guardar"
9. Se guarda en BD y se actualiza dashboard

**Ejemplo Real:**

```
Indicador: "Identificación de Pacientes"
Umbral: 95%

Evaluación Marzo 2024:
- Numerador: 87 (pacientes identificados correctamente)
- Denominador: 100 (total evaluado)
- % = (87/100) × 100 = 87%
- Estado: NO CUMPLE (87% < 95%)

Observación: "El 13% de errores se debe a registros manuales.
Necesitamos implementar lectura de QR en próximas semanas."

Evidencia: Registro_revision_marzo.pdf
```

---

### Proceso 4: Generación de Reportes

**Objetivo:** Visualizar datos históricos y tendencias para toma de decisiones.

**Tipos de Reportes:**

1. **Indicadores Activos**
   - Lista de todos los indicadores
   - Puede filtrar por hospital/ámbito
   - Muestra última evaluación

2. **Evaluaciones**
   - Selecciona rango de fechas
   - Muestra todas las evaluaciones registradas
   - Tabla con resultados y observaciones

3. **Cumplimiento**
   - Gráfico de % promedio por hospital
   - Comparación entre períodos
   - Identifica áreas críticas

4. **Histórico**
   - Datos de últimos 12 meses
   - Gráficos de tendencia
   - Identifica mejoras o deterioros

5. **Exportación a Excel**
   - Para análisis en Power BI
   - Formato estandarizado
   - Compatible con herramientas de BI

---

### Proceso 5: Flujo de Permisos por Rol

**Objetivo:** Controlar qué puede hacer cada usuario según su rol.

#### ADMINISTRADOR
- **Acceso:** TODOS los hospitales
- **Crear:** Indicadores en cualquier hospital
- **Gestión:** Usuarios, hospitales, datos globales
- **Ver:** Reportes de toda la red
- **Responsabilidad:** Supervisar y configurar sistema

#### EVALUADOR
- **Acceso:** Su hospital asignado SOLAMENTE
- **Crear:** Indicadores de su hospital
- **Registrar:** Evaluaciones (tarea principal)
- **Ver:** Reportes de su hospital
- **Responsabilidad:** Medir cumplimiento mensualmente

#### ENCARGADO
- **Acceso:** Su hospital asignado SOLAMENTE
- **Crear:** Indicadores de su hospital
- **Cargar:** Protocolos (tarea principal)
- **Registrar:** Evaluaciones
- **Ver:** Reportes de su hospital
- **Responsabilidad:** Mantener documentación actualizada

---

## 🔄 CICLO TÍPICO MENSUAL

```
┌────────────────────────────────────────────────────────────┐
│              CICLO MENSUAL DE EVALUACIÓN                   │
├────────────────────────────────────────────────────────────┤
│                                                            │
│  SEMANA 1: RECOPILACIÓN DE DATOS                         │
│  ├─ Evaluar hospitales (visitas, revisiones)            │
│  ├─ Registrar observaciones                             │
│  └─ Recopilar evidencias                                │
│                                                            │
│  SEMANA 2: REGISTRO EN SISTEMA                           │
│  ├─ Evaluador ingresa datos al sistema                  │
│  ├─ Completa formulario de evaluación                   │
│  ├─ Adjunta evidencias                                  │
│  └─ Recibe confirmación de sistema                      │
│                                                            │
│  SEMANA 3: REVISIÓN Y ANÁLISIS                           │
│  ├─ Admin revisa evaluaciones registradas               │
│  ├─ Verifica consistencia de datos                      │
│  ├─ Genera reportes mensuales                           │
│  └─ Identifica áreas críticas                           │
│                                                            │
│  SEMANA 4: REPORTEO Y MEJORA                            │
│  ├─ Director revisa reportes                            │
│  ├─ Toma decisiones de mejora                           │
│  ├─ Comunica hallazgos a equipos                        │
│  └─ Planifica acciones correctivas                      │
│                                                            │
└────────────────────────────────────────────────────────────┘
```

---

## 📊 FLUJO DE DATOS PRINCIPAL

```
┌──────────────┐
│   Usuario    │ Ingresa datos
│   Evaluador  │
└───────┬──────┘
        │ (RUT, Contraseña)
        ▼
┌──────────────────┐
│  Django          │ Valida y procesa
│  (Back-end)      │
└───────┬──────────┘
        │ (CREATE, UPDATE, SELECT)
        ▼
┌──────────────────┐
│   Base de Datos  │ Almacena permanentemente
│   (Oracle/SQLite)│
└───────┬──────────┘
        │ (Datos procesados)
        ▼
┌──────────────────┐
│  Django ORM      │ Genera reportes
│  (Queries)       │
└───────┬──────────┘
        │ (Reportes)
        ▼
┌──────────────────┐
│   Navegador      │ Muestra gráficos
│   (Front-end)    │
└──────────────────┘
        │
        ▼ (Opcional)
┌──────────────────┐
│   Excel/Power BI │ Análisis avanzado
│   (BI Tools)     │
└──────────────────┘
```

---

## 📋 MATRIZ DE DECISIONES

### ¿Puedo crear un indicador?

```
¿Eres Admin?
├─ SÍ → Puedes crear en CUALQUIER hospital
└─ NO ¿Eres Evaluador o Encargado?
    ├─ SÍ → Puedes crear en TU hospital solamente
    └─ NO → NO tienes permisos
```

### ¿Puedo registrar una evaluación?

```
¿El indicador es de tu hospital?
├─ SÍ ¿Tienes rol Evaluador o Encargado?
│  ├─ SÍ → Puedes registrar
│  └─ NO → NO tienes permisos
└─ NO → NO puedes registrar (no es tu hospital)
```

### ¿Puedo ver reportes?

```
¿Eres Admin?
├─ SÍ → Ves reportes de TODOS los hospitales
└─ NO → Ves reportes de TU hospital solamente
```

---

## ✨ CASOS DE USO PRINCIPALES

### Caso 1: Evaluador Registra Evaluación Mensual

**Actor:** Evaluador del Hospital Central  
**Objetivo:** Registrar evaluación de "Identificación de Pacientes"

**Pasos:**
1. Ingresa al sistema con su RUT/contraseña
2. Ve dashboard de Hospital Central
3. Hace clic en indicador "Identificación de Pacientes"
4. Haz clic en "Registrar Evaluación"
5. Ingresa:
   - Fecha: 2024-04-15
   - Numerador: 87
   - Denominador: 100
   - % calculado: 87% (automático)
   - Observación: "Mejoramos pero tenemos casos de etiquetas extraviadas"
   - Evidencia: scan_abril.pdf
6. Sistema asigna estado: NO CUMPLE (87% < 95%)
7. Hace clic en "Guardar"
8. Sistema muestra: ✅ "Evaluación registrada exitosamente"

---

### Caso 2: Admin Genera Reporte Mensual

**Actor:** Administrador del Sistema  
**Objetivo:** Generar reporte de cumplimiento de toda la red

**Pasos:**
1. Ingresa al sistema como Admin
2. Hace clic en "Reportes"
3. Selecciona "Cumplimiento"
4. Selecciona período: Abril 2024
5. Sistema calcula:
   - Hospital Central: 87%
   - Hospital Regional: 92%
   - Hospital Sur: 78%
   - **Red Total: 85.7%**
6. Sistema genera gráficos (barras, tortas)
7. Admin hace clic en "Descargar Excel"
8. Se descarga: Reporte_Abril_2024.xlsx
9. Admin abre en Power BI para análisis avanzado

---

## 🎯 RESUMEN DE PROCESOS

| Proceso | Usuarios | Frecuencia | Resultado |
|---------|----------|-----------|-----------|
| Autenticación | Todos | Diaria | Acceso al sistema |
| Gestión de Indicadores | Admin, Eval, Enc | Semanal | Indicadores creados/actualizados |
| Evaluación | Eval, Enc | **Mensual** | Evaluaciones registradas |
| Reportes | Admin, Eval, Enc | Mensual | Reportes generados |
| Auditoría | Admin | Diaria | Log de cambios |

---

**Versión:** 1.0  
**Fecha:** 28 de Abril, 2026  
**Estado:** ✅ Completado

*Para más detalles, consultar [INSTRUCTIVO_USO_CONSOLIDADO.md](INSTRUCTIVO_USO_CONSOLIDADO.md)*
