# 📘 INSTRUCTIVO COMPLETO: Sistema de Gestión de Calidad y Seguridad Hospitalaria

**Versión:** 1.0  
**Fecha:** Abril 2026  
**Destinatarios:** Administradores, Evaluadores, Encargados de Calidad  

---

## 🎯 ÍNDICE

1. [Introducción y Bienvenida](#introducción-y-bienvenida)
2. [Requisitos Previos](#requisitos-previos)
3. [Tipos de Usuarios y Permisos](#tipos-de-usuarios-y-permisos)
4. [CÓMO INGRESAR AL SISTEMA](#cómo-ingresar-al-sistema)
5. [Pantalla Principal (Dashboard)](#pantalla-principal-dashboard)
6. [Guía Completa de Funciones](#guía-completa-de-funciones)
7. [Ejemplos Prácticos Paso a Paso](#ejemplos-prácticos-paso-a-paso)
8. [Preguntas Frecuentes](#preguntas-frecuentes)
9. [Solución de Problemas](#solución-de-problemas)
10. [Contacto y Soporte](#contacto-y-soporte)

---

## 👋 INTRODUCCIÓN Y BIENVENIDA

Bienvenido/a al **Sistema de Gestión de Calidad y Seguridad Hospitalaria**.

Este sistema es una herramienta diseñada para que tu hospital pueda:
- ✅ Registrar y dar seguimiento a **indicadores de calidad**
- ✅ Documentar **protocolos y procedimientos**
- ✅ Registrar **evaluaciones** de forma ordenada
- ✅ Visualizar **resultados** en reportes claros
- ✅ Demostrar **cumplimiento** de estándares de calidad

### ¿Por qué es importante?

Los indicadores de calidad permiten que los hospitales:
1. **Midan** la calidad de la atención
2. **Identifiquen** áreas de mejora
3. **Demuestren** cumplimiento ante reguladores
4. **Tomen decisiones** basadas en datos reales

---

## 📋 REQUISITOS PREVIOS

### Lo que necesitas ANTES de usar el sistema:

#### 1️⃣ Tu RUT (Rol Único Tributario)
- **Formato correcto**: `12345678-9` (sin puntos, solo guion)
- **Ejemplo válido**: `19565432-0`
- **Dónde encontrarlo**: Tu cédula de identidad o carnet del hospital

#### 2️⃣ Una contraseña segura
Tu contraseña debe cumplir con estos requisitos:
```
✓ Mínimo 10 caracteres
✓ Al menos 1 MAYÚSCULA (A, B, C...)
✓ Al menos 1 minúscula (a, b, c...)
✓ Al menos 1 número (0, 1, 2...)
✓ Opcionalmente: caracteres especiales (@, #, $, %, etc.)
```

**Ejemplos de contraseñas VÁLIDAS:**
- `Hospital2024`
- `Calidad@Segura1`
- `Medicion123ABC`

**Ejemplos de contraseñas INVÁLIDAS:**
- ❌ `hospital2024` (sin mayúscula)
- ❌ `Hospital2024!` (muy corta, menos de 10 caracteres)
- ❌ `HOSPITAL2024` (sin minúsculas)
- ❌ `HospitalDoce` (sin números)

#### 3️⃣ Estar asignado a un Hospital
- El **administrador del sistema** es quien asigna tu usuario a un hospital
- Sin esta asignación, **no podrás ingresar** al sistema
- Si no estás asignado, contacta al administrador de tu hospital

### ¿Tienes todo? ✓

Si respondiste SÍ a las tres preguntas anteriores, **¡estás listo/a para usar el sistema!**

---

## 👥 TIPOS DE USUARIOS Y PERMISOS

El sistema tiene tres tipos de usuarios con permisos diferentes:

### 🛡️ ADMINISTRADOR
**¿Quién es?** La persona responsable del sistema en el hospital.

**Puede hacer:**
- ✅ Crear nuevos usuarios
- ✅ Asignar usuarios a hospitales
- ✅ Ver **TODOS** los hospitales y indicadores
- ✅ Crear indicadores para cualquier hospital
- ✅ Editar y eliminar indicadores
- ✅ Registrar evaluaciones
- ✅ Ver reportes completos
- ✅ Gestionar protocolos
- ✅ Cambiar permisos de otros usuarios

**Ejemplo de uso:**
> "Como administrador, veo que el Hospital A y Hospital B tienen indicadores. Puedo crearles nuevos indicadores y ver sus evaluaciones."

---

### 📊 EVALUADOR
**¿Quién es?** Persona autorizada para registrar evaluaciones y medir indicadores (médico, enfermera, profesional de calidad).

**Puede hacer:**
- ✅ Ver indicadores de su hospital
- ✅ **Crear nuevos indicadores** en su hospital
- ✅ Registrar evaluaciones (resultados de mediciones)
- ✅ Editar indicadores de su hospital
- ✅ Ver protocolos
- ❌ NO puede ver otros hospitales
- ❌ NO puede eliminar indicadores
- ❌ NO puede crear usuarios

**Ejemplo de uso:**
> "Como evaluador del Hospital Central, creo un indicador para medir la identificación correcta de pacientes. Luego, cada mes registro la evaluación con los datos reales."

---

### 📋 ENCARGADO
**¿Quién es?** Persona responsable de protocolos y documentación del hospital.

**Puede hacer:**
- ✅ Ver indicadores de su hospital
- ✅ **Crear nuevos indicadores** en su hospital
- ✅ Cargar y gestionar protocolos
- ✅ Editar indicadores de su hospital
- ✅ Registrar evaluaciones
- ✅ Ver resultados
- ❌ NO puede ver otros hospitales
- ❌ NO puede eliminar indicadores
- ❌ NO puede cambiar permisos

**Ejemplo de uso:**
> "Como encargado del Hospital Regional, subo el protocolo de higiene de manos. Luego creo un indicador relacionado y el evaluador registra los resultados."

---

### 📊 Tabla Comparativa de Permisos

| Función | Administrador | Evaluador | Encargado |
|---------|---------------|-----------|-----------|
| Ver todos los hospitales | ✅ | ❌ | ❌ |
| Ver su hospital | ✅ | ✅ | ✅ |
| Crear indicador | ✅ | ✅ | ✅ |
| Editar indicador | ✅ | ✅ | ✅ |
| **Eliminar indicador** | ✅ | ❌ | ❌ |
| Registrar evaluación | ✅ | ✅ | ✅ |
| Crear usuarios | ✅ | ❌ | ❌ |
| Ver reportes completos | ✅ | ✅ | ✅ |
| Cargar protocolos | ✅ | ✅ | ✅ |

---

## 🌐 CÓMO INGRESAR AL SISTEMA

### 🚀 PRIMER ACCESO (REGISTRARSE)

#### Paso 1: Abre el navegador
1. Abre cualquier navegador (Chrome, Firefox, Edge, Safari)
2. En la barra de direcciones, escribe la URL del sistema:
   ```
   [Tu URL del sistema aquí, ej: https://sistemacalidad.hospital.cl]
   ```
3. Presiona **ENTER**

#### Paso 2: Haz clic en "Registrarse"
1. En la pantalla de inicio, busca el botón **"Registrarse"** o **"Crear Cuenta"**
2. Haz clic en él
3. Se abrirá un formulario

#### Paso 3: Completa el formulario de registro

**Formulario a rellenar:**

| Campo | Qué escribir | Ejemplo |
|-------|------------|---------|
| **Nombre completo** | Tu nombre y apellidos | Juan Carlos Pérez |
| **RUT** | Tu RUT sin puntos | 19565432-0 |
| **Correo** | Tu email de trabajo | juan.perez@hospital.cl |
| **Teléfono** | Tu número de celular o teléfono | +56 9 1234 5678 |
| **Hospital** | Selecciona tu hospital de la lista | Hospital Central |
| **Contraseña** | Crea una contraseña segura (ver requisitos) | Calidad@2024 |
| **Confirmar Contraseña** | Repite la misma contraseña | Calidad@2024 |

**Consejos:**
- 💡 Copia tu contraseña en un lugar seguro (documento privado)
- 💡 No compartas tu contraseña con nadie
- 💡 Si no ves tu hospital en la lista, contacta al administrador

#### Paso 4: Acepta los términos
- Lee los **Términos y Condiciones** (si aparecen)
- Marca la casilla "Acepto los términos"
- Haz clic en **"Crear Cuenta"** o **"Registrarse"**

#### Paso 5: Confirmación
Recibirás un mensaje de confirmación:
```
✅ "Tu cuenta ha sido creada exitosamente"
"Ahora puedes iniciar sesión con tu RUT y contraseña"
```

**¡LISTO! Tu cuenta está creada. Ahora puedes ingresar.**

---

### 🔑 INGRESAR AL SISTEMA (DESPUÉS DEL PRIMER ACCESO)

#### Paso 1: Abre el navegador
1. Abre tu navegador
2. Ve a la URL del sistema
3. Se abrirá la pantalla de inicio de sesión

#### Paso 2: Ingresa tus datos

**Completa los campos:**

| Campo | Qué escribir |
|-------|------------|
| **RUT** | Tu RUT sin puntos (ej: 19565432-0) |
| **Contraseña** | Tu contraseña (tal como la creaste) |

**Ejemplo:**
```
RUT:         19565432-0
Contraseña:  Calidad@2024
```

#### Paso 3: Haz clic en "Iniciar Sesión" o "Entrar"

Si tus datos son correctos, entrarás al **Dashboard** (pantalla principal).

#### ⚠️ ¿Qué pasa si mis datos son incorrectos?

Verás un mensaje de error:
```
❌ "RUT o contraseña incorrectos. Por favor, intenta de nuevo."
```

**Solución:**
- ✓ Verifica que tu RUT esté correcto (sin puntos)
- ✓ Asegúrate de que la MAYÚSCULA y minúsculas de tu contraseña sean correctas
- ✓ Si olvidaste la contraseña, ve a la sección [Recuperar Contraseña](#recuperar-contraseña)

---

## 🏠 PANTALLA PRINCIPAL (DASHBOARD)

Cuando ingresas exitosamente, ves el **Dashboard** - tu panel de control.

### ¿Qué ves en el Dashboard?

```
╔════════════════════════════════════════════════════════════╗
║              DASHBOARD - Hospital Central                  ║
╠════════════════════════════════════════════════════════════╣
║                                                            ║
║  [👤 Tu Nombre] [⚙️ Configuración] [🚪 Salir]            ║
║                                                            ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ 📊 INDICADORES ACTIVOS                              │ ║
║  │ Total: 15                                           │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ 📈 EVALUACIONES REGISTRADAS                         │ ║
║  │ Total: 42                                           │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ ✅ CUMPLIMIENTO PROMEDIO                            │ ║
║  │ 87%                                                  │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  [➕ CREAR INDICADOR] [📋 VER TODOS] [📊 REPORTES]      ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

### Secciones del Dashboard:

#### 1. **Barra Superior (Navegación)**
- 👤 Tu nombre de usuario
- ⚙️ Configuración (cambiar contraseña, datos)
- 🚪 Salir (cerrar sesión)

#### 2. **Tarjetas de Estadísticas**
Muestran números importantes:

| Tarjeta | Significa | Ejemplo |
|---------|-----------|---------|
| **Indicadores Activos** | Cuántos indicadores tienes | 15 indicadores |
| **Evaluaciones Registradas** | Cuántas mediciones has hecho | 42 evaluaciones |
| **Cumplimiento Promedio** | El promedio de cumplimiento | 87% |

#### 3. **Botones de Acción**
```
➕ CREAR INDICADOR  →  Para crear un nuevo indicador
📋 VER TODOS        →  Para ver lista completa de indicadores
📊 REPORTES         →  Para ver gráficos y análisis
```

---

## 📚 GUÍA COMPLETA DE FUNCIONES

### 1. 📊 VER INDICADORES

#### ¿Qué es un indicador?
Un indicador es una **medida de calidad** que quieres monitorear. 

**Ejemplos de indicadores:**
- "% de pacientes correctamente identificados"
- "% de higiene de manos en procedimientos"
- "% de historias clínicas completas"

#### Cómo ver tus indicadores:

**Opción A: Desde el Dashboard**
1. Haz clic en el botón **"📋 VER TODOS"**

**Opción B: Desde el menú**
1. En el menú lateral, haz clic en **"Indicadores"**
2. Se abrirá la lista

#### ¿Qué ves en la lista?

```
╔══════════════════════════════════════════════════════════════════╗
║  LISTA DE INDICADORES - Hospital Central                        ║
╠══════════════════════════════════════════════════════════════════╣
║                                                                  ║
║  FILTROS: [Ámbito ▼] [Estándar ▼] [Periodicidad ▼]            ║
║                                                                  ║
║  ┌────────────────────────────────────────────────────────────┐ ║
║  │ ID  │ Código │ Nombre                    │ Ámbito │ Acción │ ║
║  ├────────────────────────────────────────────────────────────┤ ║
║  │ 1   │ H1-DP-001 │ Identificación Paciente │ DP   │ [Ver] │ ║
║  ├────────────────────────────────────────────────────────────┤ ║
║  │ 2   │ H1-GCL-001 │ Higiene de Manos      │ GCL  │ [Ver] │ ║
║  ├────────────────────────────────────────────────────────────┤ ║
║  │ 3   │ H1-CA-001 │ Capacitación Personal  │ CA   │ [Ver] │ ║
║  └────────────────────────────────────────────────────────────┘ ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
```

#### Elementos de la tabla:

| Columna | Qué significa |
|---------|--------------|
| **ID** | Número identificador del indicador |
| **Código** | Código único (ej: H1-DP-001) |
| **Nombre** | Nombre del indicador |
| **Ámbito** | Categoría (DP, GCL, CA, etc.) |
| **Acción** | Botón [Ver] para ver detalles |

#### Usar FILTROS:

**Para filtrar por Ámbito:**
1. Haz clic en el desplegable **"Ámbito ▼"**
2. Selecciona una opción:
   - DP (Dirección y Planificación)
   - GCL (Gestión de Calidad)
   - CA (Capacitación)
3. Se filtra automáticamente

**Para buscar por nombre:**
1. Si hay una barra de búsqueda, escribe el nombre del indicador
2. Presiona ENTER o espera a que se filtre automáticamente

#### Hacer clic en "Ver":
Al hacer clic en **[Ver]**, entras al **Detalle del Indicador** (ver siguiente sección).

---

### 2. ➕ CREAR UN INDICADOR (PASO A PASO)

#### ¿Cuándo crear un indicador?
Crea un indicador cuando quieras medir algo nuevo relacionado con la calidad del hospital.

#### Paso 1: Abre el formulario de creación

**Opción A: Desde el Dashboard**
1. Haz clic en **"➕ CREAR INDICADOR"**

**Opción B: Desde el menú**
1. Ve a **Indicadores** → **Crear Nuevo**

#### Paso 2: Completa el formulario

```
╔════════════════════════════════════════════════════════════╗
║            CREAR NUEVO INDICADOR                          ║
╠════════════════════════════════════════════════════════════╣
║                                                            ║
║  NOMBRE DEL INDICADOR *                                   ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ Ej: Identificación correcta del paciente             │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  DESCRIPCIÓN                                              ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ Detalla qué mide exactamente                         │ ║
║  │ Ej: Porcentaje de pacientes identificados con...     │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  ESTÁNDAR ASOCIADO *                                      ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ [Selecciona de la lista ▼]                           │ ║
║  │ - DP-1.1 (Dirección y Planificación)                 │ ║
║  │ - GCL-2.1 (Gestión de Calidad)                       │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  NUMERADOR (Lo que se mide bien) *                        ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ Ej: Pacientes correctamente identificados            │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  DENOMINADOR (Total evaluado) *                           ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ Ej: Total de pacientes atendidos                     │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  % REQUERIDO (Mínimo a cumplir) *                         ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ 95   (número entre 0 y 100)                          │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  PERIODICIDAD (Cada cuánto evalúas) *                     ║
║  ☑ Semanal   ☐ Mensual   ☐ Trimestral   ☐ Anual        ║
║                                                            ║
║  [GUARDAR] [CANCELAR]                                    ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

#### Explicación de cada campo:

**1. NOMBRE DEL INDICADOR** ⭐ (obligatorio)
- Qué es el indicador en pocas palabras
- **Ejemplo:** "Identificación correcta del paciente"
- **Consejo:** Usa nombre claro y específico

**2. DESCRIPCIÓN** (opcional pero recomendado)
- Detalles de qué mide exactamente
- **Ejemplo:** "Porcentaje de pacientes que son identificados correctamente usando pulsera de identidad con: nombre, RUT, fecha de nacimiento"

**3. ESTÁNDAR ASOCIADO** ⭐ (obligatorio)
- Selecciona de qué norma o estándar es este indicador
- **Opciones típicas:**
  - DP (Dirección y Planificación)
  - GCL (Gestión de Calidad)
  - CA (Capacitación)
- **Consejo:** Si no sabes cuál elegir, pregunta al administrador

**4. NUMERADOR** ⭐ (obligatorio)
- ¿QUÉ se cuenta? (lo que salió bien)
- **Ejemplo:** "Pacientes correctamente identificados con pulsera"
- **Consejo:** Sé específico

**5. DENOMINADOR** ⭐ (obligatorio)
- ¿TOTAL de qué? (universo de medición)
- **Ejemplo:** "Total de pacientes atendidos en turno"
- **Consejo:** Debe ser el "total" de algo

**6. % REQUERIDO** ⭐ (obligatorio)
- ¿Qué porcentaje es "aceptable"?
- **Ejemplo:** "95" = debes cumplir 95% o más
- **Rango:** 0 a 100

**7. PERIODICIDAD** ⭐ (obligatorio)
- ¿Cada cuánto evaluarás este indicador?
- **Opciones:**
  - Semanal = cada 7 días
  - Mensual = cada 30 días
  - Trimestral = cada 3 meses
  - Semestral = cada 6 meses
  - Anual = cada 12 meses

#### Paso 3: Guarda el indicador

1. Revisa que todos los campos ⭐ estén completos
2. Haz clic en **"GUARDAR"**

**Si todo está correcto:**
```
✅ "Indicador creado exitosamente"
"Se te redirigirá al detalle del indicador"
```

**Si falta algo:**
```
❌ "Error: Campo 'Nombre' es obligatorio"
```

---

### 3. 👀 VER DETALLE DE UN INDICADOR

Cuando haces clic en **[Ver]** en la lista de indicadores, entras al **Detalle**.

#### Qué ves:

```
╔═══════════════════════════════════════════════════════════════╗
║  📊 H1-DP-001 - Identificación Correcta del Paciente         ║
║                                                              ║
║  [📄 Ver Protocolo] [✏️ Editar] [🗑️ Eliminar] [← Volver]  ║
╠═══════════════════════════════════════════════════════════════╣
║                                                              ║
║  📋 INFORMACIÓN GENERAL                                      ║
║  ├─ Código: H1-DP-001                                       ║
║  ├─ Nombre: Identificación Correcta del Paciente            ║
║  ├─ Estándar: DP-1.1 (Dirección y Planificación)           ║
║  ├─ Hospital: Hospital Central                              ║
║  └─ Estado: ✅ Activo                                       ║
║                                                              ║
║  📐 FÓRMULA DE MEDICIÓN                                      ║
║  ├─ Numerador: Pacientes correctamente identificados        ║
║  ├─ Denominador: Total de pacientes                         ║
║  ├─ % Requerido: 95%                                        ║
║  └─ Periodicidad: Mensual                                   ║
║                                                              ║
║  📊 ÚLTIMAS EVALUACIONES                                     ║
║  ┌───────────────────────────────────────────────────────┐ ║
║  │ Fecha      │ Numerador │ Denominador │ % │ Cumple    │ ║
║  ├───────────────────────────────────────────────────────┤ ║
║  │ 15/04/2026│ 95        │ 100         │95%│ ✅ Sí     │ ║
║  ├───────────────────────────────────────────────────────┤ ║
║  │ 01/04/2026│ 91        │ 100         │91%│ ❌ No     │ ║
║  └───────────────────────────────────────────────────────┘ ║
║                                                              ║
║  [➕ NUEVA EVALUACIÓN]                                       ║
║                                                              ║
╚═══════════════════════════════════════════════════════════════╝
```

#### Secciones:

**1. ENCABEZADO**
- Código del indicador
- Nombre del indicador
- Botones de acción: Editar, Eliminar, Volver

**2. INFORMACIÓN GENERAL**
- Detalles básicos del indicador
- Estándar asociado
- Hospital
- Estado (Activo/Inactivo)

**3. FÓRMULA DE MEDICIÓN**
- Numerador: qué se cuenta
- Denominador: total
- % requerido
- Periodicidad

**4. ÚLTIMAS EVALUACIONES**
Tabla con las últimas mediciones:

| Columna | Significado |
|---------|------------|
| **Fecha** | Cuándo se hizo la medición |
| **Numerador** | Cantidad que salió bien |
| **Denominador** | Total evaluado |
| **%** | Porcentaje calculado automáticamente |
| **Cumple** | ✅ Sí / ❌ No (según % requerido) |

---

### 4. ✏️ EDITAR UN INDICADOR

#### Cuándo editar:
- Cambiar el nombre (si es muy genérico)
- Ajustar el % requerido
- Cambiar la periodicidad
- Actualizar la descripción

#### Cómo editar:

**Paso 1: Abre el indicador**
1. Ve a **Indicadores**
2. Busca el indicador que quieres editar
3. Haz clic en **[Ver]**

**Paso 2: Haz clic en "✏️ Editar"**

**Paso 3: Modifica los campos**
Se abrirá el mismo formulario de creación, pero con tus datos:
```
NOMBRE: [Identificación Correcta del Paciente]
DESCRIPCIÓN: [...]
ESTÁNDAR: [DP-1.1]
NUMERADOR: [Pacientes correctamente identificados]
DENOMINADOR: [Total de pacientes]
% REQUERIDO: [95]
PERIODICIDAD: ☑ Mensual
```

**Paso 4: Guarda los cambios**
1. Revisa que todo esté correcto
2. Haz clic en **"GUARDAR"**

#### ⚠️ Restricciones:
- **NO puedes cambiar:** Código ni Hospital
- **Evaluadores:** NO pueden eliminar indicadores (solo editar)
- **Encargados:** NO pueden eliminar indicadores (solo editar)

---

### 5. ✅ REGISTRAR UNA EVALUACIÓN

#### ¿Qué es una evaluación?
Es el **resultado real** de medir un indicador.

**Ejemplos:**
- "Medimos 95 de 100 pacientes bien identificados" → 95%
- "Encontramos 88 de 100 historias completas" → 88%

#### Cómo registrar:

**Paso 1: Abre el indicador**
1. Ve a **Indicadores**
2. Haz clic en **[Ver]** del indicador que quieres evaluar

**Paso 2: Haz clic en "➕ NUEVA EVALUACIÓN"**

**Paso 3: Completa el formulario**

```
╔════════════════════════════════════════════════════════════╗
║         REGISTRAR NUEVA EVALUACIÓN                        ║
╠════════════════════════════════════════════════════════════╣
║                                                            ║
║  INDICADOR                                                ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ H1-DP-001 - Identificación Correcta (Lectura)        │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  HOSPITAL                                                 ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ Hospital Central (Lectura)                           │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  FECHA DE EVALUACIÓN * (Hoy por defecto)                 ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ 15 / 04 / 2026  [📅 Selector]                       │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  NUMERADOR (Cantidad bien medida) *                       ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ 95                                                   │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  DENOMINADOR (Total evaluado) *                           ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ 100                                                  │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  OBSERVACIONES (Notas opcionales)                         ║
║  ┌──────────────────────────────────────────────────────┐ ║
║  │ Ej: Se encontró falta de pulsera en 5 pacientes     │ ║
║  │ del piso 3. Se capacitó al personal.                │ ║
║  └──────────────────────────────────────────────────────┘ ║
║                                                            ║
║  [CALCULAR Y GUARDAR] [CANCELAR]                         ║
║                                                            ║
╚════════════════════════════════════════════════════════════╝
```

#### Explicación de campos:

**INDICADOR** (Lectura)
- Muestra cuál indicador estás evaluando
- No se puede cambiar

**HOSPITAL** (Lectura)
- Tu hospital
- No se puede cambiar

**FECHA DE EVALUACIÓN** ⭐ (obligatorio)
- La fecha en que hiciste la medición
- Por defecto: hoy
- Puedes cambiar haciendo clic en el calendario

**NUMERADOR** ⭐ (obligatorio)
- ¿Cuántos salieron bien?
- **Ejemplo:** En una medición de 100 pacientes, 95 tenían pulsera → 95

**DENOMINADOR** ⭐ (obligatorio)
- ¿Cuántos evaluaste en total?
- **Ejemplo:** 100 pacientes

**OBSERVACIONES** (opcional)
- Notas sobre la evaluación
- **Ejemplo:** "Se notó falta de capacitación en turno de noche"
- **Consejo:** Siempre agrega notas si encontraste problemas

#### Paso 4: Guarda la evaluación

1. Revisa los números:
   - Numerador < Denominador ✓
   - Ambos números positivos ✓

2. Haz clic en **"CALCULAR Y GUARDAR"**

**El sistema calcula automáticamente:**
```
Porcentaje = (Numerador / Denominador) × 100
95 / 100 × 100 = 95%

¿95% ≥ 95% (requerido)?
✅ SÍ CUMPLE
```

---

### 6. 📋 SUBIR UN PROTOCOLO

#### ¿Qué es un protocolo?
Un protocolo es el **documento que explica cómo medir** un indicador de forma consistente.

**Protocolos = Instrucciones escritas para evaluar.**

**Ejemplos de protocolos:**
- Protocolo de "Identificación del Paciente" → Pasos para identificar correctamente
- Protocolo de "Higiene de Manos" → Técnica correcta de lavado
- Protocolo de "Manejo de Medicamentos" → Cómo preparar y administrar medicinas
- Protocolo de "Historias Clínicas" → Qué debe contener cada historia

**¿Por qué son importantes?**
- Todos miden de la misma forma
- Resultados son comparables
- Facilita capacitación del personal
- Demuestra cumplimiento de estándares

---

#### 📋 PREPARAR EL PROTOCOLO ANTES DE SUBIR

**Antes de cargar, asegúrate que tu archivo tiene:**

1. ✓ **Título claro** (en la primera página)
   - "Protocolo de Higiene de Manos" (no "Documento final v3")

2. ✓ **Versión especificada** (ej: 1.0, 1.1, 2.0)
   - Ayuda a saber cuál es la última versión

3. ✓ **Fecha de creación o actualización**
   - Ejemplo: "Actualizado: Abril 2026"

4. ✓ **Objetivo claro** (primeras líneas)
   - "Este protocolo describe paso a paso cómo..."

5. ✓ **Pasos numerados** (1, 2, 3...)
   - Facilita seguimiento y entendimiento

6. ✓ **Responsables** (quiénes deben seguirlo)
   - "Personal de enfermería", "Médicos", "Todos"

7. ✓ **Frecuencia de revisión** (cada cuánto actualizar)
   - "Revisar anualmente" o "Si cambia legislación"

---

#### ⚠️ FORMATOS ACEPTADOS Y LIMITACIONES

**Formatos que SÍ puedes subir:**

| Formato | Extensión | Ejemplo | Límite |
|---------|-----------|---------|--------|
| **PDF** | .pdf | protocolo.pdf | ✅ Recomendado |
| **Word** | .docx | protocolo.docx | ✅ Sin macros |
| **Excel** | .xlsx | datos.xlsx | ✅ Hasta 10 MB |
| **PowerPoint** | .pptx | presentacion.pptx | ✅ Sin videos |

**Formatos que NO puedes subir:**

| Formato | Razón |
|---------|-------|
| .doc (antiguo Word) | Formato obsoleto |
| .xls (antiguo Excel) | Formato obsoleto |
| .jpg, .png (imágenes) | No es documento |
| .mp4, .avi (videos) | Demasiado grande |
| .exe (ejecutables) | Riesgo de seguridad |
| .zip (comprimido) | Descomprime primero |

**Tamaño máximo: 10 MB**

Si tu archivo es mayor:
- 📄 Divide el protocolo en 2 partes (Parte 1 y Parte 2)
- 🗜️ O comprime con WinRAR/7-Zip (después descomprime para subir)

---

#### Cómo subir un protocolo:

**Paso 1: Navega al indicador**
1. Ve a la sección **"Indicadores"**
2. Busca el indicador relacionado
3. Haz clic en **[Ver]** para abrir su detalle

**Paso 2: Localiza el botón de carga**
En la página del indicador, busca:
- Botón **"📋 Cargar Protocolo"**
- O **"Protocolo"** → **"Subir Archivo"**
- O sección **"Documentación"** → **"Agregar Protocolo"**

**Paso 3: Se abre el formulario**

```
╔═══════════════════════════════════════════════════════════════╗
║         CARGAR PROTOCOLO AL SISTEMA                          ║
╠═══════════════════════════════════════════════════════════════╣
║                                                               ║
║  INDICADOR ASOCIADO (Lectura)                                ║
║  ┌──────────────────────────────────────────────────────────┐║
║  │ H1-GCL-001 - Higiene de Manos (No se puede cambiar)      │║
║  └──────────────────────────────────────────────────────────┘║
║                                                               ║
║  NOMBRE DEL PROTOCOLO * (¿Cómo se llama?)                    ║
║  ┌──────────────────────────────────────────────────────────┐║
║  │ Protocolo de Higiene de Manos en Procedimientos          │║
║  │                                                           ║
║  │ Consejos:                                                ║
║  │ - Sé específico (no escribas "Protocolo 1")              ║
║  │ - Máximo 100 caracteres                                  ║
║  └──────────────────────────────────────────────────────────┘║
║                                                               ║
║  VERSIÓN * (¿Qué versión es?)                                ║
║  ┌──────────────────────────────────────────────────────────┐║
║  │ 1.0                                                       ║
║  │                                                           ║
║  │ Ejemplos de versionado:                                  ║
║  │ - 1.0 = Primera versión                                  ║
║  │ - 1.1 = Pequeños cambios                                 ║
║  │ - 2.0 = Cambios importantes                              ║
║  │ - 2.1 = Correcciones de v2.0                             ║
║  └──────────────────────────────────────────────────────────┘║
║                                                               ║
║  DESCRIPCIÓN (Opcional - ¿Qué cambió?)                       ║
║  ┌──────────────────────────────────────────────────────────┐║
║  │ Primera versión del protocolo con pasos detallados       │║
║  │ para higiene de manos en procesos asistenciales.         │║
║  │ Incluye: técnica de lavado, tipos de jabón, tiempos.    │║
║  │                                                           ║
║  │ Ejemplos de qué poner aquí:                              ║
║  │ - "Se agregaron nuevos pasos para desinfección"          ║
║  │ - "Corregida la duración del lavado a 20 segundos"       ║
║  │ - "Se actualizó según normativa 2026"                    ║
║  │ - "Primera carga del protocolo"                          ║
║  └──────────────────────────────────────────────────────────┘║
║                                                               ║
║  SELECCIONAR ARCHIVO * (El documento a subir)                ║
║  ┌──────────────────────────────────────────────────────────┐║
║  │ [Haz clic aquí para elegir archivo]                      │║
║  │                                                           ║
║  │ Tipos aceptados:                                         ║
║  │ ✓ PDF (.pdf)                                             ║
║  │ ✓ Word (.docx) - NO .doc antiguo                         ║
║  │ ✓ Excel (.xlsx) - NO .xls antiguo                        ║
║  │ ✓ PowerPoint (.pptx)                                     ║
║  │                                                           ║
║  │ Tamaño máximo: 10 MB                                     ║
║  │ Archivo seleccionado: [ Ninguno ]                        ║
║  └──────────────────────────────────────────────────────────┘║
║                                                               ║
║  [CARGAR PROTOCOLO] [CANCELAR]                               ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
```

---

#### Paso 4: Completa cada campo

**NOMBRE DEL PROTOCOLO** ⭐ (obligatorio)

Qué escribir:
```
✅ BIEN:
"Protocolo de Higiene de Manos - Procedimientos Asistenciales"
"Identificación Correcta del Paciente - Sistema de Pulseras"
"Manejo Seguro de Medicamentos en Hospitalización"

❌ MAL:
"Protocolo 1"
"Documento"
"final_v3.pdf"
"Importante"
```

**VERSIÓN** ⭐ (obligatorio)

Ejemplos de versionado:

```
PRIMERA VEZ:
Escribe: 1.0

ACTUALIZASTE DATOS PEQUEÑOS:
Escribe: 1.1 o 1.2

CAMBIO SIGNIFICATIVO:
Escribe: 2.0

MÚLTIPLES ACTUALIZACIONES:
1.0 → 1.1 → 1.2 → 2.0 → 2.1 → 3.0
```

**DESCRIPCIÓN** (opcional pero recomendado)

Qué escribir aquí:

```
Si es la PRIMERA VERSIÓN:
"Protocolo inicial con pasos detallados para higiene de manos"

Si ACTUALIZA de 1.0 a 1.1:
"Se agregó tiempo mínimo de 20 segundos en paso 3"

Si ACTUALIZA de 1.x a 2.0:
"Completa reestructuración incluyendo nuevas 
técnicas de desinfección y secado con toallas desechables"

Si es de MANTENIMIENTO:
"Revisión anual según normativas actuales"
```

**ARCHIVO** ⭐ (obligatorio)

Cómo seleccionar:

1. Haz clic en **"[Haz clic aquí para elegir archivo]"**
   
2. **Se abre tu explorador de archivos** (ventana del navegador)

3. **Navega a tu carpeta:**
   ```
   Escritorio → Carpeta "Protocolos" 
   → Archivo "protocolo_higiene.pdf"
   ```

4. **Selecciona el archivo:** Haz clic sobre el nombre

5. **Confirma:** Haz clic en botón **"Abrir"** o **"Seleccionar"**

6. **Resultado:** El nombre aparece en el campo
   ```
   ✓ Archivo seleccionado: protocolo_higiene.pdf (2.3 MB)
   ```

---

#### Paso 5: Revisa antes de guardar

**Checklist final:**

```
✓ ¿El indicador es el correcto?
  (Debe mostrar: H1-GCL-001 - Higiene de Manos)

✓ ¿El nombre del protocolo es claro?
  (Ej: NO escribiste "documento final")

✓ ¿La versión es válida?
  (Ej: 1.0, 2.1 - No "final" o "último")

✓ ¿El archivo existe?
  (Dice: "protocolo_higiene.pdf (2.3 MB)")

✓ ¿El archivo es < 10 MB?
  (Si es > 10 MB, no puedes cargar)
```

---

#### Paso 6: Carga el protocolo

1. Revisa la checklist anterior ✓
2. Haz clic en **"[CARGAR PROTOCOLO]"**
3. Espera a que se cargue (puede tardar según tamaño)

**Mensaje de carga:**
```
⏳ Cargando... 30%
⏳ Cargando... 65%
⏳ Cargando... 100%
```

**Si se cargó correctamente:**
```
✅ "Protocolo cargado exitosamente"
✅ "Nombre: Protocolo de Higiene de Manos"
✅ "Versión: 1.0"
✅ "Archivo: protocolo_higiene.pdf"

Se redirige al detalle del indicador.
Otros usuarios ahora pueden verlo.
```

**Si hay error:**
```
❌ "Error: Archivo demasiado grande (15 MB > 10 MB)"
❌ "Error: Formato no permitido (.zip)"
❌ "Error: Nombre del protocolo vacío"
```

---

#### 📁 GESTIONAR PROTOCOLOS

**Ver protocolo cargado:**
1. Ve al indicador
2. En la sección "Protocolo", verás el archivo
3. Haz clic en **"📄 Ver"** o **"Descargar"** para abrir

**Actualizar a nueva versión:**
1. Ve al indicador
2. Haz clic en **"Cargar Protocolo"**
3. Sube el archivo NUEVO
4. Pon versión 1.1 (o 2.0 si cambios grandes)
5. En descripción: "Se actualizó paso 3"
6. Haz clic en **"CARGAR"**

**Historial de versiones:**
El sistema guarda TODAS las versiones:
```
Protocolo de Higiene de Manos - v1.0 (01/04/2026)
Protocolo de Higiene de Manos - v1.1 (15/04/2026)
Protocolo de Higiene de Manos - v2.0 (28/04/2026)
```

Puedes ver y descargar cualquier versión anterior.

---

### 7. 🔍 FILTRAR Y BUSCAR

#### Opciones de búsqueda:

**Búsqueda por Ámbito:**
```
1. Ve a Indicadores
2. Haz clic en "Ámbito ▼"
3. Selecciona:
   - DP (Dirección y Planificación)
   - GCL (Gestión de Calidad)
   - CA (Capacitación)
4. Automáticamente se filtra
```

**Búsqueda por Nombre:**
```
1. Si hay barra de búsqueda en la página
2. Escribe el nombre del indicador
3. Presiona ENTER o espera
4. Se filtran los resultados
```

**Búsqueda por Periodicidad:**
```
1. Haz clic en "Periodicidad ▼"
2. Selecciona:
   - Semanal
   - Mensual
   - Trimestral
   - Semestral
   - Anual
```

**Búsqueda por Estándar:**
```
1. Haz clic en "Estándar ▼"
2. Selecciona de la lista
3. Automáticamente se filtra
```

---

## 📈 EJEMPLOS PRÁCTICOS PASO A PASO

### CASO 1: Crear indicador de "Higiene de Manos"

**Contexto:** El Hospital Central quiere medir si el personal sigue el protocolo de higiene de manos en procedimientos asistenciales.

**¿Por qué es importante?** Las infecciones asociadas a la atención de salud (IAAS) son responsables del 5-10% de complicaciones. La higiene de manos previene 40-60% de estas.

#### Paso 1: Prepara la información

Antes de entrar al sistema, define QUÉ vas a medir:

```
¿QUÉ EXACTAMENTE MEDIRÁS?
Higiene de manos del personal de enfermería en procedimientos

¿CUÁNDO MEDIRÁS?
Cada semana los días lunes a viernes
Observarás procedimientos en cada turno (matutino, vespertino, nocturno)

¿A QUIÉN MEDIRÁS?
Enfermeras y auxiliares de enfermería
Procedimientos: curaciones, inyecciones, cateterizaciones

¿QUÉ ES "BIEN HECHO"?
Lavar manos ANTES del procedimiento:
  • Con agua y jabón
  • Frotar al menos 20 segundos
  • Secar completamente
  • O usar gel desinfectante si no hay acceso a agua

¿QUÉ NO CUENTA?
  ❌ Mojarse solo las manos sin frotar
  ❌ Frotar menos de 15 segundos
  ❌ No secar las manos

MÉTRICA:
- NUMERADOR: Procedimientos donde enfermera realizó higiene de manos correctamente
- DENOMINADOR: Total de procedimientos observados en la semana
- Ejemplo: 48 de 50 procedimientos = 96%

¿CUÁL ES EL MÍNIMO ACEPTABLE?
90% (Estándar de la OMS - Organización Mundial de la Salud)
Si logran menos de 90%, no cumple.
```

#### Paso 2: Accede al sistema

1. Ingresa con tu usuario y contraseña
2. Haz clic en **"Indicadores"** en el menú
3. Haz clic en **"➕ Crear Indicador"**
4. Se abre el formulario en blanco

#### Paso 3: Completa el formulario - Detallado

**CAMPO 1: NOMBRE DEL INDICADOR** ⭐

Escribe:
```
"Higiene de Manos - Personal de Enfermería"

No escribas:
❌ "Higiene" (muy vago)
❌ "Protocolo" (eso va en el documento)
❌ "h1" (no descriptivo)
```

**CAMPO 2: DESCRIPCIÓN** (opcional pero importante)

Escribe:
```
"Porcentaje de procedimientos asistenciales donde el 
personal de enfermería (enfermeras y auxiliares) realiza 
higiene de manos correctamente antes del procedimiento.

Incluye: lavado con agua y jabón durante 20 segundos 
mínimo, o uso de gel desinfectante.

Se mide semanalmente observando procedimientos en todos 
los turnos (matutino, vespertino, nocturno).

Responsable de observación: Jefe de Enfermería o 
Asesora de Calidad."
```

**CAMPO 3: ESTÁNDAR ASOCIADO** ⭐

Haz clic en el desplegable y selecciona:
```
GCL-2.1 (Gestión de Calidad y Limpieza)

Si no ves GCL-2.1:
  → Pregunta al administrador cuál es el correcto
  → O usa la categoría general de Calidad
```

**CAMPO 4: NUMERADOR** ⭐

Escribe:
```
"Procedimientos donde personal realizó higiene de manos 
correctamente (según protocolo: agua + jabón 20+ segundos 
o gel desinfectante)"

Ejemplo en la medición real:
  Observas 50 procedimientos
  En 48 se vio correcta higiene
  NUMERADOR = 48
```

**CAMPO 5: DENOMINADOR** ⭐

Escribe:
```
"Total de procedimientos asistenciales observados en 
la semana (curaciones, inyecciones, cateterizaciones, 
drenajes, etc.)"

Ejemplo en la medición real:
  Observas 50 procedimientos en total
  DENOMINADOR = 50
```

**CAMPO 6: % REQUERIDO** ⭐

Escribe:
```
90

Significa: Debes alcanzar 90% o más para CUMPLIR
Si logras 89.9% → ❌ NO CUMPLE
Si logras 90% → ✅ CUMPLE
```

**CAMPO 7: PERIODICIDAD** ⭐

Selecciona:
```
☑ SEMANAL

(También podrías elegir Mensual si observas cada mes,
pero semanal permite detectar problemas más rápido)
```

#### Paso 4: Valida los datos

Antes de guardar, verifica:

```
✓ Nombre: "Higiene de Manos - Personal de Enfermería"
✓ Descripción: Incluye cómo se mide
✓ Estándar: GCL-2.1 o similar
✓ Numerador: Claro y específico
✓ Denominador: Claro y específico
✓ % Requerido: 90
✓ Periodicidad: Semanal
```

#### Paso 5: Guarda el indicador

1. Haz clic en **"GUARDAR"** (no en "Cancelar")
2. Espera 2-3 segundos

**Resultado esperado:**
```
✅ "Indicador creado exitosamente"
✅ "Se redirige al detalle del indicador"

Verás:
- Código generado automáticamente: H1-GCL-001
- Tu indicador en la lista
- Botón para "Cargar Protocolo"
```

#### Paso 6: Carga el protocolo

1. En la página del indicador, busca **"Cargar Protocolo"**
2. Haz clic
3. Completa:
   ```
   NOMBRE: Protocolo Higiene de Manos - Enfermería
   VERSIÓN: 1.0
   DESCRIPCIÓN: Técnica correcta de higiene de manos 
                con 7 pasos detallados
   ARCHIVO: [Selecciona protocolo_higiene_manos.pdf]
   ```
4. Haz clic en **"CARGAR"**

**Resultado:**
```
✅ Protocolo cargado exitosamente
```

#### Paso 7: Registra la PRIMERA evaluación

1. En el indicador, haz clic en **"➕ Nueva Evaluación"**
2. Completa:
   ```
   FECHA: 22/04/2026 (lunes de la semana que evaluaste)
   NUMERADOR: 48 (de los 50 procedimientos observados)
   DENOMINADOR: 50
   OBSERVACIONES: 
   "Semana 1 de observación:
   - Lunes: 9/10 ✓
   - Martes: 10/10 ✓
   - Miércoles: 10/10 ✓
   - Jueves: 10/10 ✓
   - Viernes: 9/10 (falta en turno nocturno)
   Total: 48/50 = 96% ✅ CUMPLE
   Acción: Capacitar turno nocturno"
   ```
3. Haz clic en **"CALCULAR Y GUARDAR"**

**El sistema calcula:**
```
48 / 50 × 100 = 96%
¿96% ≥ 90%? 
✅ SÍ CUMPLE
```

**Conclusión de la Semana 1:**
```
✅ CUMPLE: Se alcanzó 96% (superior al 90%)
📊 Resultado: EXCELENTE
🎯 Próxima meta: Mantener o mejorar en siguiente semana
```

---

### CASO 2: Analizar resultados de un mes completo

**Contexto:** Ya pasó un mes. El evaluador quiere ver cómo ha evolucionado el indicador de Higiene de Manos.

#### Paso 1: Accede a la lista de indicadores

1. Ve a **Indicadores**
2. Busca "Higiene de Manos"
3. O filtra por Ámbito: GCL

#### Paso 2: Abre el detalle

1. Haz clic en **[Ver]**
2. Se muestra toda la información

#### Paso 3: Revisa el historial completo

En la sección "Últimas Evaluaciones", ves:

```
TABLA DE EVALUACIONES DEL MES:

Semana 1 (22/04/2026):  48/50  = 96%  ✅ Cumple
Semana 2 (29/04/2026):  45/50  = 90%  ✅ Cumple
Semana 3 (06/05/2026):  42/50  = 84%  ❌ No cumple
Semana 4 (13/05/2026):  46/50  = 92%  ✅ Cumple

RESUMEN DEL MES:
╔════════════════════════════════════════════════╗
║ Total evaluaciones:        4 semanas           ║
║ Cumplieron:                3 de 4 (75%)        ║
║ Promedio general:          90.5%               ║
║ Máximo:                    96% (Semana 1)      ║
║ Mínimo:                    84% (Semana 3)      ║
║ Tendencia:                 Descendente ⬇️      ║
╚════════════════════════════════════════════════╝
```

#### Paso 4: Interpreta los resultados

**¿Qué vemos?**

```
SEMANA 1: ✅ 96% - EXCELENTE
  • Muy buen inicio
  • Personal motivado
  • Ejecución perfecta del protocolo

SEMANA 2: ✅ 90% - CUMPLE
  • Cumple exactamente el mínimo
  • Primera señal de disminución (-6%)
  • ALERTA: Investigar por qué bajó

SEMANA 3: ❌ 84% - NO CUMPLE
  • Crisis: Bajó 6% más
  • Por debajo del mínimo
  • PROBLEMA CRÍTICO
  • Causa probable: Enfermera faltante, falta de recordatorio

SEMANA 4: ✅ 92% - CUMPLE
  • Recuperación (+8%)
  • Intervención tuvo efecto
  • Pero aún no vuelve a 96%
```

**Interpretación general:**

```
CONCLUSIONES:
✓ 75% de semanas cumplen (3 de 4)
✓ Promedio 90.5% (sobre mínimo requerido)
⚠️ Hay variabilidad (96% → 84% → 92%)
⚠️ Tendencia fluctuante, no estable

ACCIONES RECOMENDADAS:
1. Investigar por qué semana 3 fue tan baja
   - ¿Faltas de personal?
   - ¿Cambio de turno?
   - ¿Falta de supervisión?

2. Reforzar capacitación (fue exitosa en semana 4)
   - Mantener recordatorios
   - Supervisión constante
   
3. Establecer meta de 95% (no solo 90%)
   - Mejorar estándar
   - Garantizar calidad

4. Continuar midiendo (próximas 4 semanas)
   - Confirmar que el 92% se mantiene
   - Trabajar hacia 95-96%
```

---

### CASO 3: Actualizar un indicador por cambio de protocolo

**Contexto:** La OMS actualizó las recomendaciones de higiene de manos. El tiempo mínimo de lavado ahora es 25 segundos (era 20). Debes actualizar el indicador.

#### Paso 1: Abre el indicador actual

1. Ve a **Indicadores**
2. Busca "Higiene de Manos"
3. Haz clic en **[Ver]**

#### Paso 2: Haz clic en "✏️ Editar"

Se abre el formulario con los datos actuales:

```
NOMBRE: Higiene de Manos - Personal de Enfermería
DESCRIPCIÓN: ...
ESTÁNDAR: GCL-2.1
NUMERADOR: Procedimientos donde personal realizó...
DENOMINADOR: Total de procedimientos...
% REQUERIDO: 90
PERIODICIDAD: Semanal
```

#### Paso 3: Identifica qué cambiar

**¿Qué debe actualizar?**

```
❌ NO cambies:
  - Nombre (sigue igual)
  - Estándar (sigue igual)
  - % Requerido (sigue siendo 90)
  - Periodicidad (sigue siendo semanal)

✅ SÍ cambia:
  - DESCRIPCIÓN: Agregar "25 segundos" en lugar de "20 segundos"
  - NUMERADOR: Actualizar a "...25 segundos mínimo"
```

#### Paso 4: Actualiza los campos

En la DESCRIPCIÓN:

```
ANTES (20 segundos):
"Porcentaje de procedimientos asistenciales donde el 
personal de enfermería realiza higiene de manos correctamente 
antes del procedimiento.

Incluye: lavado con agua y jabón durante 20 segundos 
mínimo..."

DESPUÉS (25 segundos):
"Porcentaje de procedimientos asistenciales donde el 
personal de enfermería realiza higiene de manos correctamente 
antes del procedimiento.

Incluye: lavado con agua y jabón durante 25 segundos 
mínimo (actualizado según recomendaciones OMS 2026)..."
```

En el NUMERADOR:

```
ANTES:
"Procedimientos donde se realizó higiene (20 segundos)"

DESPUÉS:
"Procedimientos donde se realizó higiene (25 segundos mínimo)"
```

#### Paso 5: Guarda los cambios

1. Revisa que todo esté correcto
2. Haz clic en **"GUARDAR"**

**Resultado:**
```
✅ "Indicador actualizado exitosamente"
```

#### Paso 6: Carga protocolo actualizado

1. En el indicador, haz clic en **"Cargar Protocolo"**
2. Completa:
   ```
   NOMBRE: Protocolo Higiene de Manos - Enfermería (Actualizado)
   VERSIÓN: 1.1
   DESCRIPCIÓN: Se actualiza tiempo mínimo a 25 segundos 
                según nuevas guías OMS 2026
   ARCHIVO: [protocolo_higiene_manos_v1.1.pdf]
   ```
3. Haz clic en **"CARGAR"**

#### Paso 7: ¿Qué pasa con evaluaciones pasadas?

**IMPORTANTE:**

```
Las evaluaciones ANTERIORES NO cambian.

Ejemplo:
- Evaluación pasada: 48/50 = 96% ✅ Cumplía (con 20 seg)
- Pero ahora con 25 segundos: Algunos ya NO cumplen
- Decisión: Aceptar que datos viejos son con estándar anterior

NOTA en observaciones de futuras evaluaciones:
"A partir de esta fecha se mide con 25 segundos 
según actualización OMS. Datos anteriores fueron 
registrados con estándar de 20 segundos."
```

---

### CASO 4: Comparar dos indicadores diferentes

**Contexto:** El hospital tiene dos indicadores de calidad:
1. Higiene de Manos: 96% cumplimiento
2. Identificación de Pacientes: 89% cumplimiento

Quieres ver cuál es más problemático.

#### Paso 1: Abre ambos indicadores

Indicador 1: Ve a Higiene de Manos → Ver
Indicador 2: Ve a Identificación → Ver

#### Paso 2: Compara los resultados

```
INDICADOR 1: Higiene de Manos
├─ Última evaluación: 96%
├─ Mínimo requerido: 90%
├─ Estado: ✅ CUMPLE (+6% sobre mínimo)
├─ Tendencia: Estable
└─ Conclusión: EXCELENTE

INDICADOR 2: Identificación de Pacientes
├─ Última evaluación: 89%
├─ Mínimo requerido: 95%
├─ Estado: ❌ NO CUMPLE (-6% bajo mínimo)
├─ Tendencia: Descendente
└─ Conclusión: CRÍTICO - REQUIERE INTERVENCIÓN
```

#### Paso 3: Prioriza acciones

```
PRIORIDAD 1 (URGENTE):
Indicador "Identificación de Pacientes" (89%)
→ Por debajo del mínimo
→ Requiere intervención inmediata
→ Capacitación urgente del personal

PRIORIDAD 2 (MANTENER):
Indicador "Higiene de Manos" (96%)
→ Muy bueno, mantener nivel
→ Supervisión regular
→ Reconocer al equipo
```

---

### CASO 5: Crear indicador de "Documentación Completa"

**Contexto rápido:** Hospital quiere medir historias clínicas con todos los datos.

**Proceso completo:**

```
INFORMACIÓN PREVIA:
¿Qué se mide?
  Historias clínicas de egresos hospitalarios 
  con documentación completa

¿Cómo?
  Revisar 20 historias aleatorias semanales
  Verificar que contengan:
  - Diagnóstico
  - Tratamiento
  - Medicamentos
  - Evolución diaria
  - Nota de alta
  
¿Mínimo?
  Ejemplo: 18 de 20 = 90%
  % requerido: 85%

EN EL SISTEMA:
NOMBRE: "Completitud de Historias Clínicas de Egreso"
ESTÁNDAR: DP-3.2 (Dirección y Planificación)
NUMERADOR: "Historias clínicas completas según checklist"
DENOMINADOR: "Total de historias revisadas"
% REQUERIDO: 85
PERIODICIDAD: Semanal
```



---

## ❓ PREGUNTAS FRECUENTES

### SOBRE CONTRASEÑA Y ACCESO

**P1: ¿Cuál es el horario de funcionamiento del sistema?**

El sistema está disponible 24/7 (24 horas, 7 días a la semana). Sin embargo:
- **Horas de soporte técnico:** Lunes a viernes, 8:00 - 18:00
- **Mantenimiento programado:** Martes de 2:00 - 3:00 AM (posibles interrupciones cortas)
- **Mantenimiento de emergencia:** Si es urgente, se anuncia con anticipación

**P2: Olvidé mi contraseña, ¿qué hago?**

Sigue estos pasos:
1. Ve a la pantalla de login
2. Haz clic en **"¿Olvidaste tu contraseña?"**
3. Ingresa tu RUT (sin guiones)
4. Haz clic en **"ENVIAR"**
5. Revisa tu correo (puede tardar 5-10 minutos)
6. Haz clic en el enlace del correo
7. Crea una contraseña nueva
8. Intenta ingresar

**Si no recibiste el correo:**
- Verifica carpeta "Spam" o "No deseado"
- Espera 15 minutos más
- Intenta nuevamente
- Si persiste, contacta: admin@hospital.cl

**P3: ¿Cuál es una contraseña segura?**

Una contraseña segura debe incluir:
- ✅ Mínimo 8 caracteres
- ✅ Al menos una mayúscula (A-Z)
- ✅ Al menos una minúscula (a-z)
- ✅ Al menos un número (0-9)
- ✅ Al menos un símbolo especial (!@#$%^&*)

Ejemplos buenos:
- Higiene2026!Manos
- Hospital@Calidad2026
- Protocolo#Enfermeria2026

Ejemplos malos ❌:
- 12345678 (solo números)
- password (muy común, inseguro)
- Hospital2026 (sin símbolo especial)

**P4: Me dice "Usuario o contraseña incorrectos" pero estoy seguro que es correcto**

Intenta esto:
1. Verifica el RUT SIN guiones: ✅ 123456789 (no ❌ 12.345.678-9)
2. Recuerda que mayúsculas/minúsculas importan: Admin2026! ≠ admin2026!
3. Sincroniza la hora del computador (a veces es el problema)
4. Intenta en otro navegador (Chrome, Firefox, Edge)
5. Vacía el caché del navegador
6. Si persiste, pide recuperación de contraseña

**P5: ¿Puedo cambiar mi contraseña después de ingresar?**

Sí. Una vez dentro del sistema:
1. Haz clic en tu nombre (arriba a la derecha)
2. Selecciona **"Cambiar Contraseña"**
3. Ingresa tu contraseña actual
4. Ingresa la contraseña nueva (dos veces)
5. Haz clic en **"ACTUALIZAR"**

---

### SOBRE ROLES Y PERMISOS

**P6: ¿Cuál es la diferencia entre Admin, Evaluador y Encargado?**

```
ADMINISTRADOR (Admin)
✅ Crear indicadores de TODOS los hospitales
✅ Editar y eliminar cualquier indicador
✅ Ver evaluaciones de TODOS
✅ Crear usuarios nuevos
✅ Cambiar roles de usuarios
✅ Ver reportes globales
✅ Configurar sistema
👤 Acceso: GLOBAL (todo)

EVALUADOR
✅ Crear indicadores de SU hospital
✅ Editar indicadores de SU hospital
✅ Crear evaluaciones de SU hospital
✅ Ver reportes de SU hospital
❌ Eliminar indicadores
❌ Ver otros hospitales
❌ Administrar usuarios
👤 Acceso: SU HOSPITAL

ENCARGADO
✅ Crear indicadores de SU hospital
✅ Editar indicadores de SU hospital
✅ Crear evaluaciones de SU hospital
✅ Ver reportes de SU hospital
❌ Eliminar indicadores
❌ Ver otros hospitales
❌ Administrar usuarios
👤 Acceso: SU HOSPITAL
```

**P7: ¿Puedo cambiar mi rol?**

No. Solo el ADMINISTRADOR puede cambiar roles. Si necesitas cambiar de rol, contacta al administrador.

**P8: Un botón aparece gris (deshabilitado), ¿por qué?**

Un botón está deshabilitado cuando:
1. **No tienes permisos** → Contacta a tu administrador
2. **Falta información obligatoria** (campos marcados con *) → Completa los campos
3. **No seleccionaste hospital o protocolo** → Selecciona uno
4. **El indicador es de otro hospital** → Solo edita los tuyos
5. **Hay un error técnico** → Recarga la página (F5)

**P9: ¿Qué significa "No tienes permiso para acceder"?**

Significa que tu rol no permite esa acción en ese recurso. Por ejemplo:
- Eres Evaluador pero intentas ver otro hospital ❌
- Eres Evaluador pero intentas eliminar indicador ❌
- Eres Encargado pero intentas crear usuario ❌

Contacta a tu administrador si crees que deberías tener acceso.

**P10: ¿Qué son los "Ámbitos"?**

Los Ámbitos son categorías de calidad:

```
GCL = Gestión de Calidad y Limpieza
      • Higiene de manos
      • Desinfección de áreas
      • Gestión de residuos

DP = Dirección y Planificación
      • Documentación de historias
      • Coordinación de equipos
      • Planificación de recursos

SD = Seguridad del Paciente
      • Identificación de pacientes
      • Prevención de caídas
      • Manejo de medicamentos

Y otros según tu hospital...
```

---

### SOBRE INDICADORES

**P11: ¿Puedo ver indicadores de otros hospitales?**

Depende de tu rol:
- ✅ ADMIN: Sí, ve TODO
- ❌ EVALUADOR: No, solo su hospital
- ❌ ENCARGADO: No, solo su hospital

Si necesitas acceso a otro hospital, pide al admin.

**P12: ¿Cuál es la diferencia entre Numerador y Denominador?**

```
NUMERADOR = Lo que salió BIEN (parte superior)
DENOMINADOR = Total observado (parte inferior)

FÓRMULA:
(Numerador / Denominador) × 100 = %

EJEMPLO - Higiene de Manos:
├─ Observas 50 procedimientos → DENOMINADOR = 50
├─ 48 se lavaron bien → NUMERADOR = 48
└─ (48 / 50) × 100 = 96% ✅

OTRO EJEMPLO - Documentación:
├─ Revisas 20 historias → DENOMINADOR = 20
├─ 18 están completas → NUMERADOR = 18
└─ (18 / 20) × 100 = 90% ✅
```

**P13: ¿Qué es el "% Requerido"?**

Es la nota mínima para PASAR:

```
Si estableces % Requerido = 90%:
├─ 90% o más → ✅ CUMPLE
└─ Menos de 90% → ❌ NO CUMPLE

Como en la escuela:
├─ Nota mínima = 60%
├─ Si sacas 62% → Pasaste ✅
└─ Si sacas 58% → Reprobaste ❌
```

**P14: ¿Qué significa "No cumple"?**

Significa que tu evaluación NO alcanzó el mínimo requerido:

```
% Requerido: 95%
Tu evaluación: 92%

92% < 95% → ❌ NO CUMPLE
Acción: Investigar qué salió mal y tomar medidas correctivas
```

**P15: ¿Puedo eliminar un indicador?**

Depende de tu rol:
- ✅ ADMIN: Sí
- ❌ EVALUADOR: No
- ❌ ENCARGADO: No

⚠️ Si eliminas un indicador, se pierden TODAS sus evaluaciones. No se puede recuperar.

**P16: ¿Qué pasa si cambio el "% Requerido" de un indicador?**

- ✅ Futuras evaluaciones usan el nuevo %
- ❌ Evaluaciones PASADAS no cambian

Ejemplo:
- Evaluación 15/04: 85% (% Requerido era 80%) → ✅ Cumple
- Luego cambias % Requerido a 90%
- Esa evaluación SIGUE siendo ✅ Cumple
- Pero futuras evaluaciones necesitarán ≥ 90%

**P17: ¿Puedo crear dos indicadores iguales?**

Técnicamente sí, pero NO DEBERÍAS. Razones:
- ❌ Confunde a usuarios
- ❌ Duplica trabajo
- ❌ Resultados inconsistentes
- ❌ Dificulta análisis

Recomendación: Antes de crear, busca si ya existe. Si existe, edítalo.

---

### SOBRE PROTOCOLOS

**P18: ¿Qué formatos de archivo puedo cargar?**

```
✅ Se aceptan:
   • PDF (.pdf) - RECOMENDADO
   • Word (.docx, .doc)
   • Excel (.xlsx, .xls)
   • PowerPoint (.pptx, .ppt)

❌ NO se aceptan:
   • Imágenes solas (JPG, PNG)
   • Videos (MP4, AVI)
   • Ejecutables (EXE)
   • Comprimidos (ZIP, RAR)

TAMAÑO MÁXIMO: 25 MB

Si tu archivo es muy grande:
1. Comprímelo (WinRAR, 7-Zip)
2. O divídelo en varias partes
3. Carga las partes separadamente
```

**P19: ¿Qué significa "VERSIÓN" del protocolo?**

Permite rastrear cambios:

```
VERSIÓN 1.0 (Original)
  Protocolo de Higiene de Manos - Original
  Cargado: 01/01/2026

VERSIÓN 1.1 (Cambio menor)
  Se aclara paso 3 (tiempo de secado)
  Cargado: 15/02/2026

VERSIÓN 2.0 (Cambio importante)
  Incluye nuevo método de desinfección con gel
  Cargado: 01/04/2026

VERSIÓN 2.1 (Actualización)
  Actualización según recomendaciones OMS 2026
  Cargado: 20/04/2026

Recomendación:
• 1.0 = Primera versión
• 1.1, 1.2, 1.3... = Cambios menores
• 2.0, 3.0... = Cambios grandes
```

**P20: ¿Puedo cambiar un protocolo después de cargarlo?**

Sí. Puedes cargar una NUEVA VERSIÓN:

1. Ve al indicador
2. Haz clic en **"Cargar Protocolo"**
3. Completa como NEW:
   - VERSIÓN: 1.1 (incrementa el número)
   - ARCHIVO: [nuevo archivo]
4. Haz clic en **"CARGAR"**
5. El nuevo protocolo aparecerá en la lista

❌ NO puedes EDITAR versiones anteriores. Cada versión es nueva.

**P21: ¿Las evaluaciones viejas cambian si actualizo el protocolo?**

No. Las evaluaciones siguen siendo válidas aunque cambies el protocolo. Son datos históricos que no cambian.

---

### SOBRE EVALUACIONES

**P22: ¿Cada cuánto debo evaluar un indicador?**

Depende de la PERIODICIDAD que definiste:

```
SEMANAL → Cada 7 días
QUINCENAL → Cada 15 días
MENSUAL → Cada 30 días
TRIMESTRAL → Cada 3 meses (90 días)
ANUAL → Cada 12 meses (365 días)
```

Recomendación:
- Indicadores críticos (seguridad): SEMANAL
- Indicadores normales (calidad): MENSUAL
- Indicadores de control: TRIMESTRAL

**P23: ¿Puedo registrar una evaluación de una fecha pasada?**

Sí, pero con restricciones:

```
Si hoy es 20/04/2026, puedes registrar:
✅ 20/04/2026 (hoy)
✅ 19/04/2026 (ayer)
✅ 01/04/2026 (un mes atrás)

Pero NO:
❌ 25/04/2026 (futura - imposible)
```

Caso de uso: Registraste datos en papel, ahora los carga al sistema. Usa la fecha cuando realmente hiciste la observación.

**P24: ¿Puedo corregir una evaluación equivocada?**

Sí. Tienes dos opciones:

**Opción 1: Editar (si todavía está disponible)**
1. Ve a la evaluación
2. Haz clic en **"✏️ Editar"**
3. Cambia los valores
4. Haz clic en **"GUARDAR"**

**Opción 2: Crear nueva (si la anterior es muy antigua)**
1. Crea una nueva con datos correctos
2. Agrega nota: "Corrección de evaluación del XX/XX"
3. No elimines la anterior (mantén rastro)

**P25: ¿Quién puede registrar evaluaciones?**

Depende del indicador:

```
INDICADOR DE MI HOSPITAL:
├─ ADMIN → Puedo registrar en TODOS ✅
├─ EVALUADOR → Puedo registrar en el MÍO ✅
└─ ENCARGADO → Puedo registrar en el MÍO ✅

INDICADOR DE OTRO HOSPITAL:
├─ ADMIN → Puedo registrar en TODOS ✅
├─ EVALUADOR → NO puedo registrar ❌
└─ ENCARGADO → NO puedo registrar ❌
```

Algunos indicadores pueden compartirse. Pide a ADMIN si lo necesitas.

---

### SOBRE REPORTES Y DATOS

**P26: ¿Dónde puedo descargar un reporte?**

Sigue estos pasos:
1. Ve a **REPORTES** en el menú
2. Selecciona indicador o período
3. Haz clic en **"📥 DESCARGAR"**
4. Se descarga como PDF o Excel

Nota: Solo ves reportes de tu hospital (o todos si eres ADMIN).

**P27: ¿Qué información contiene un reporte?**

Un reporte típico incluye:

```
┌─────────────────────────────────┐
│ REPORTE DE INDICADOR            │
├─────────────────────────────────┤
│ Indicador: Higiene de Manos     │
│ Período: Abril 2026             │
│ Hospital: Hospital Central      │
│ Ámbito: GCL-2.1                 │
│                                 │
│ EVALUACIONES:                   │
│ Semana 1: 96% ✅ Cumple         │
│ Semana 2: 90% ✅ Cumple         │
│ Semana 3: 84% ❌ No Cumple      │
│ Semana 4: 92% ✅ Cumple         │
│                                 │
│ PROMEDIO: 90.5%                 │
│ ESTADO: ⚠️ Variable             │
│ RECOMENDACIÓN: Capacitar        │
└─────────────────────────────────┘
```

**P28: ¿Puedo exportar datos a Excel?**

Sí. En la mayoría de pantallas hay un botón **"📥 Descargar Excel"** que te permite exportar los datos.

---

### PREGUNTAS GENERALES

**P29: ¿A qué hospital pertenezco?**

Para verlo:
1. Haz clic en tu nombre (arriba a la derecha)
2. Selecciona **"MI PERFIL"**
3. Verás:
   ```
   Nombre: Juan García López
   RUT: 15456789-K
   Hospital: Hospital Regional Sur
   Rol: Encargado de Calidad
   ```

**P30: ¿Puedo cambiar mi hospital?**

No. Solo el ADMIN puede cambiar tu asignación de hospital o agregarte acceso a otro hospital. Contacta: admin@hospital.cl

---

## 🔧 SOLUCIÓN DE PROBLEMAS

### ❌ PROBLEMA 1: "RUT o contraseña incorrectos"

**¿Qué significa?** No pudes ingresar al sistema.

**Causas posibles:**

1. **El RUT tiene puntos o está mal escrito**
   ```
   ❌ INCORRECTO: 1.956.543-2 (con puntos y guiones)
   ✅ CORRECTO: 19565432 (sin puntos ni guiones)
   ```
   Los puntos y guiones CONFUNDEN al sistema.

2. **La contraseña tiene mayúscula/minúscula incorrecta**
   ```
   ❌ Escribiste: hospital2024
   ✅ Es: Hospital2024!
   ```
   La mayúscula en la primera letra importa.

3. **Escribiste mal la contraseña**
   - Una letra equivocada = contraseña incorrecta
   - Verifica letra por letra

4. **La contraseña se cambió o expiró**
   - Usa "¿Olvidaste tu contraseña?" para recuperarla

5. **Tu usuario no existe**
   - Contacta al administrador para que te cree la cuenta

**Soluciones (orden de intentar):**

1. Copia y pega tu RUT (sin espacios):
   - Abre Bloc de Notas
   - Escribe: 19565432
   - Copia (Ctrl+C)
   - Pega en el campo RUT (Ctrl+V)

2. Copia y pega tu contraseña:
   - Si la guardaste en un documento
   - Copia desde ahí
   - Pega en el campo contraseña
   - Evita escribir a mano

3. Intenta recuperar contraseña:
   - Haz clic en "¿Olvidaste tu contraseña?"
   - Sigue los pasos
   - Crea una nueva contraseña

4. Intenta en otro navegador:
   - Si usas Chrome, prueba Firefox
   - A veces Chrome tiene caché problemático

5. Contacta al administrador:
   - Si nada funciona, pide que verifique tu usuario

---

### ❌ PROBLEMA 2: "No tienes permiso para acceder"

**¿Qué significa?** Tu rol no te permite hacer esa acción.

**Causas:**

```
EJEMPLOS DE FALTA DE PERMISO:

❌ Intentas eliminar indicador (eres Evaluador)
   → Solo Admin puede eliminar

❌ Intentas ver otros hospitales (eres Evaluador)
   → Solo Admin ve todos

❌ Intentas crear usuario (eres Encargado)
   → Solo Admin crea usuarios

❌ Intentas editar indicador de otro hospital
   → Solo Admin edita de otros hospitales
```

**Soluciones:**

1. **Verifica tu rol:**
   - Haz clic en tu nombre
   - Selecciona "MI PERFIL"
   - ¿Qué rol dice?

2. **Si crees que DEBERÍAS tener permiso:**
   - Contacta al administrador
   - Pide que te cambie el rol

3. **Si NO deberías tener permiso:**
   - Pide a un administrador que haga la acción
   - O usa la acción permitida para tu rol

---

### ❌ PROBLEMA 3: "Hospital no está asignado"

**¿Qué significa?** Tu usuario no tiene hospital asignado.

**Soluciones:**

1. Verifica tu perfil:
   - Haz clic en tu nombre
   - Selecciona "MI PERFIL"
   - ¿Dice hospital o dice "No asignado"?

2. Si dice "No asignado":
   - Contacta al administrador
   - Proporciona tu nombre completo
   - Tu RUT
   - El hospital donde trabajas

3. El administrador debe:
   - Abrir tu perfil
   - Seleccionar tu hospital
   - Guardar

4. Intenta ingresar de nuevo:
   - Después de 5 minutos
   - Si sigue sin aparecer, recarga (F5)

---

### ❌ PROBLEMA 4: "Error al cargar protocolo - archivo muy grande"

**¿Qué significa?** Tu archivo pesa más de 25 MB (límite del sistema).

**Soluciones por tipo de archivo:**

**Para PDF:**
```
Si tu PDF pesa > 25 MB:

1. Opción A: Comprimir PDF
   • Abre Adobe Acrobat
   • File → Properties
   • Reduce calidad de imágenes
   • Guarda como "archivo_comprimido.pdf"

2. Opción B: Dividir en partes
   • Si el PDF tiene 100 páginas
   • Divide: Páginas 1-50, Páginas 51-100
   • Sube dos archivos separados
   • En VERSIÓN escribe: 1.0 Parte 1 y 1.0 Parte 2
```

**Para Word:**
```
Si tu .DOCX pesa > 25 MB:

1. Opción A: Comprimir imágenes
   • Abre el archivo
   • Selecciona todas las imágenes
   • Right-click → Compress Pictures
   • Guarda

2. Opción B: Usar WinRAR
   • Click derecho en el archivo
   • Send to → Compressed (zipped) folder
   • Intenta subir el .zip comprimido
```

**Para Excel:**
```
Si tu .XLSX pesa > 25 MB:

1. Elimina hojas innecesarias
2. Borra filas/columnas vacías
3. Reduce el número de gráficos
4. Guarda como .csv (más ligero)
5. Intenta subir nuevamente
```

**Para PowerPoint:**
```
Si tu .PPTX pesa > 25 MB:

1. Reduce calidad de imágenes
   • File → Reduce File Size
2. Elimina videos o audio si tiene
3. Elimina transiciones complejas
4. Guarda nuevamente
```

---

### ❌ PROBLEMA 5: "El indicador no aparece en la lista"

**¿Qué significa?** Creaste un indicador pero no lo ves.

**Causas posibles:**

1. **Los filtros están activos**
   - Busca botón "🔄 Limpiar Filtros" o "Reset"
   - Haz clic para ver todos los indicadores

2. **Filtro por Ámbito**
   - Si buscas "Higiene de Manos" pero tienes filtro "DP"
   - No aparecerá (está en "GCL")
   - Limpia el filtro

3. **El indicador es de otro hospital**
   ```
   Si eres EVALUADOR o ENCARGADO:
   - Solo ves indicadores de TU hospital
   - Si el indicador es de Hospital Central
   - Y tú trabaja en Hospital Regional
   - No lo ves
   ```

4. **El indicador está inactivo**
   - Algunos sistemas permiten "desactivar" indicadores
   - Busca opción "Mostrar indicadores inactivos"
   - O pregunta al administrador

5. **Problema de caché del navegador**
   - La información vieja sigue cacheada

**Soluciones (en orden):**

1. Limpia todos los filtros
2. Busca por nombre EXACTO del indicador
3. Verifica que sea de tu hospital
4. Recarga la página (F5)
5. Vacía caché (Ctrl+Shift+Supr)
6. Cierra y abre el navegador

---

### ❌ PROBLEMA 6: "No puedo guardar la evaluación"

**¿Qué significa?** El formulario no guarda y muestra error.

**Causas posibles:**

1. **Falta un campo obligatorio** (marcado con *)
   ```
   Campos obligatorios típicos:
   * FECHA → Debes seleccionar una
   * NUMERADOR → Debes ingresar número
   * DENOMINADOR → Debes ingresar número
   ```

2. **El numerador es MAYOR que el denominador**
   ```
   ❌ INCORRECTO:
      Numerador: 150
      Denominador: 100
      (¡Imposible! 150 > 100)
   
   ✅ CORRECTO:
      Numerador: 95
      Denominador: 100
      (Válido: 95 ≤ 100)
   ```

3. **Escribiste TEXTO en lugar de NÚMEROS**
   ```
   ❌ INCORRECTO: "noventa y cinco"
   ✅ CORRECTO: 95
   ```

4. **El denominador es 0**
   ```
   ❌ INCORRECTO: Denominador = 0
      (División por cero es imposible)
   ✅ CORRECTO: Denominador = 50 mínimo
   ```

5. **Hay un error técnico del servidor**
   - El servidor tiene un fallo temporal

**Soluciones:**

1. Verifica todos los campos con * rojo:
   - ¿Está la FECHA seleccionada?
   - ¿Está el NUMERADOR completo?
   - ¿Está el DENOMINADOR completo?
   - ¿Están todos en NÚMEROS (0-9)?

2. Verifica la lógica:
   - ¿Numerador < Denominador?
   - ¿Denominador > 0?

3. Limpia los campos y vuelve a escribir:
   - A veces quedan caracteres ocultos
   - Borra todo
   - Escribe de nuevo lentamente

4. Prueba en otro navegador

5. Si sigue sin funcionar:
   - Espera 10 minutos
   - Intenta de nuevo
   - Es probable error del servidor

---

### ❌ PROBLEMA 7: "Error 404 - Página no encontrada"

**¿Qué significa?** La página que buscas no existe.

**Causas:**

1. **Escribiste mal la URL**
2. **El enlace está roto**
3. **La página fue eliminada**
4. **Error temporal del servidor**

**Soluciones:**

1. Verifica la URL en la barra de direcciones
   - ¿Tiene caracteres extraños?
   - ¿Está completa?

2. Vuelve a la página anterior:
   - Haz clic en botón "Atrás"

3. Ve al inicio:
   - Haz clic en "INICIO" en el menú

4. Recarga la página:
   - Presiona F5

---

### ❌ PROBLEMA 8: "Error 500 - Error del servidor"

**¿Qué significa?** El servidor tuvo un fallo.

**NO es tu culpa.** Es un problema del sistema.

**Soluciones:**

1. **Espera 5 minutos**
   - A veces se autocorrige

2. **Recarga la página**
   - Presiona Ctrl+R (o F5)

3. **Cierra el navegador completamente**
   - No solo la pestaña
   - Cierra TODO
   - Abre nuevamente
   - Intenta

4. **Usa otro navegador**
   - Si usas Chrome, prueba Firefox
   - Si usas Firefox, prueba Edge

5. **Contacta al administrador**
   - Si persiste >30 minutos
   - Es un problema del servidor
   - El admin debe reiniciar

---

### ❌ PROBLEMA 9: "No recibo correo de recuperación de contraseña"

**¿Qué significa?** Olvidaste tu contraseña pero no llega el correo.

**Causas posibles:**

1. **El correo fue a SPAM**
   - Abre tu correo (Gmail, Outlook, etc)
   - Busca carpeta "Spam" o "No deseado"
   - ¿Está ahí el correo del sistema?

2. **Tardó en llegar**
   - A veces tarda 10-15 minutos
   - Espera, no pidas otra inmediatamente

3. **Tu correo en el sistema es incorrecto**
   - El sistema tiene tu correo MAL guardado
   - Ejemplo: juan@gmail.com vs juan.garcia@gmail.com
   - Contacta al administrador
   - Dale tu correo correcto

4. **El servidor de correo tiene problemas**
   - Fallo temporal del proveedor
   - Espera 30 minutos
   - Intenta nuevamente

5. **Escribiste mal el RUT**
   - Si escribiste RUT incorrecto
   - El correo va a OTRA persona
   - Verifica tu RUT sin guiones

**Soluciones:**

1. Revisa carpeta Spam/No deseado
2. Espera 15 minutos e intenta nuevamente
3. Verifica tu correo en el perfil:
   - ¿Es el correo que revisas?
4. Si nada funciona:
   - Contacta al administrador
   - Pide que te CREE una contraseña temporal
   - El admin puede hacerlo

---

### ❌ PROBLEMA 10: "Navegador muy lento, se congela"

**¿Qué significa?** El sistema anda lento o no responde.

**Causas:**

1. **Tienes muchas pestañas abiertas**
   - Cada pestaña usa memoria
   - Cierra las que no usas

2. **Tu conexión a internet es lenta**
   - Está muy lejos del router WiFi
   - Acércate al router
   - O conecta por cable de red

3. **Tu navegador está cacheado**
   - Tiene datos viejos que ralentiza

4. **Tu computadora tiene poco RAM disponible**
   - Tienes muchos programas abiertos
   - Cierra: Spotify, YouTube, etc

5. **El servidor está lento**
   - Muchas personas conectadas
   - Intenta más tarde

**Soluciones:**

1. **Cierra programas:**
   - Cierra Spotify, YouTube, Zoom
   - Cierra pestañas del navegador
   - Deja solo el sistema de indicadores

2. **Limpia caché:**
   - Presiona Ctrl+Shift+Supr
   - Selecciona "Toda la historia"
   - Haz clic "Eliminar"

3. **Muévete cerca del WiFi:**
   - O usa conexión por cable
   - Si es posible, usa WiFi de 5GHz (más rápido)

4. **Reinicia tu computadora:**
   - Cierra todo
   - Apaga 2 minutos
   - Enciende

5. **Intenta en otro dispositivo:**
   - Si tienes celular o tablet
   - Intenta desde ahí
   - Para verificar si es tu computadora

---

### ❌ PROBLEMA 11: "Mi usuario quedó bloqueado"

**¿Qué significa?** No puedes ingresar después de varios intentos fallidos.

**Causas:**

- El sistema bloqueó tu cuenta por seguridad
- Después de 5 intentos fallidos, se bloquea

**Soluciones:**

1. **Espera 30 minutos**
   - El bloqueo es temporal
   - Intenta ingresar de nuevo

2. **Si sigue bloqueado:**
   - Contacta al administrador
   - El admin puede desbloquearte manualmente

---

### ❌ PROBLEMA 12: "Ver indicador pero no puedo editarlo"

**¿Qué significa?** El botón editar aparece gris o no existe.

**Causas:**

1. **El indicador es de otro hospital**
   - Si eres Evaluador/Encargado
   - Solo editas los de tu hospital

2. **Eres Encargado y el indicador fue creado por Admin**
   - Los Encargados solo editan los que ELLOS crearon
   - O los de su hospital según políticas

3. **Falta un acceso específico**
   - Contacta al administrador

**Soluciones:**

- Si es de tu hospital, pide al admin que verifique
- Si es de otro hospital, pide a un admin que edite

---

### ❌ PROBLEMA 13: "Los números de mi evaluación no se calculan"

**¿Qué significa?** Ingresas 48/50 pero no aparece 96%.

**Causas:**

1. **No hiciste clic en "CALCULAR"**
   - Hay un botón "Calcular %"
   - Debes hacerlo

2. **Guardaste sin calcular**
   - Retrocede
   - Haz clic "Calcular"
   - Luego "Guardar"

3. **El sistema no procesó**
   - Recarga la página

**Soluciones:**

1. Busca botón "CALCULAR %" o similar
2. Haz clic
3. Verifica que aparezca el porcentaje
4. Luego haz clic "GUARDAR"

---

### ❌ PROBLEMA 14: "Cambié un dato pero sigue mostrando el anterior"

**¿Qué significa?** El navegador sigue mostrando información vieja.

**Causas:**

- Tu navegador tiene la información cacheada
- No actualizó

**Soluciones:**

1. **Recarga la página:**
   - Presiona Ctrl+Shift+R (fuerza recarga)
   - O F5

2. **Limpia el caché:**
   - Ctrl+Shift+Supr
   - Elimina datos cacheados

3. **Cierra el navegador:**
   - Completamente
   - Abre nuevamente
   - Ve al sitio

---

### ❌ PROBLEMA 15: "¿Cómo sé si mi evaluación se guardó?"

**¿Qué significa?** Hiciste clic guardar pero no estás seguro si funcionó.

**Indicadores de que SÍ se guardó:**

1. ✅ Aparece mensaje verde: "Guardado exitosamente"
2. ✅ Se redirige a la lista de evaluaciones
3. ✅ Ves tu evaluación en la lista
4. ✅ Cuando vuelves a entrar, la evaluación sigue ahí

**Si NO se guardó:**

1. ❌ Aparece mensaje rojo de error
2. ❌ Sigue en el mismo formulario
3. ❌ Cuando vuelves a entrar, la evaluación NO aparece

**Qué hacer:**

- Si no ves confirmación clara, contacta al admin
- Es mejor pedir verificación que perder datos

---

### ❌ PROBLEMA 16: "Se me cerró la sesión sin motivo"

**¿Qué significa?** De repente fuiste desconectado.

**Causas:**

1. **Pasó mucho tiempo sin hacer nada**
   - Sistema cierra por inactividad (30-60 min típicamente)

2. **Cerraste el navegador**
   - Tu sesión se perdió

3. **Otro usuario entró con tu cuenta**
   - La sesión anterior se desconecta

4. **Problema del servidor**
   - Reinicio del sistema

**Soluciones:**

1. Ingresa nuevamente
2. Si pasó mucho tiempo:
   - Es normal, por seguridad
3. Si fue repentino:
   - Contacta al administrador

---

### ❌ PROBLEMA 17: "¿Dónde está el botón de descargar?"

**¿Qué significa?** No encuentras cómo descargar reportes.

**Dónde buscar:**

1. En la página del indicador:
   - Busca botón "📥 DESCARGAR"
   - O "Exportar"
   - O ícono ⬇️

2. En la lista de evaluaciones:
   - Botón derecho en la evaluación
   - Opción "Descargar"

3. En la sección de Reportes:
   - Ve a **REPORTES** en el menú
   - Selecciona el período
   - Haz clic "Descargar"

**Si no encuentras:**

- Pregunta al administrador
- A veces está en "Más opciones" o "..."
- O requiere permisos especiales



---

## 📞 CONTACTO Y SOPORTE

### ¿Necesitas ayuda?

#### Correo Electrónico
📧 **alumnopracticamvc@gmail.com**

**Tiempo de respuesta:** Máximo 24 horas

---

#### Teléfono
📞 **+56 9 5493 2445**

**Horario:** Lunes a viernes, 8:00 - 18:00

---

#### En el Email o mensaje, incluye:

1. **Tu nombre y hospital**
2. **Tu RUT o usuario**
3. **Descripción del problema**
4. **Screenshots si es posible**
5. **Qué navegador usas** (Chrome, Firefox, etc.)

**Ejemplo de mensaje:**
```
Hola,

Tengo un problema con el sistema.

Mi nombre: Juan Pérez García
Hospital: Hospital Central
Usuario: 19565432-0

Problema: Cuando intento crear un indicador, me 
aparece el error "Campo obligatorio", pero ya 
completé todos los campos.

Navegador: Chrome versión 120

Gracias,
Juan
```

---

### Recursos Adicionales

- 📖 **Documentación técnica:** [Link si existe]
- 🎥 **Videos tutoriales:** [Link si existe]
- 💬 **Chat de soporte:** [Si está disponible]

---

## 📝 RESUMEN RÁPIDO

### Proceso general:

```
1. INGRESA al sistema (RUT + Contraseña)
   ↓
2. CREA un indicador (nombre, fórmula, %)
   ↓
3. CARGA protocolo (documento PDF/Word)
   ↓
4. REGISTRA evaluación (números reales medidos)
   ↓
5. VER RESULTADOS (% cumplimiento)
   ↓
6. TOMA DECISIONES (mejorar si no cumple)
```

### Roles básicos:

- 🛡️ **Admin:** Puede todo
- 📊 **Evaluador:** Crear y evaluar indicadores
- 📋 **Encargado:** Crear y evaluar indicadores + protocolos

### Puntos clave:

- ✓ Contraseña con mínimo 10 caracteres
- ✓ Indicador = lo que quieres medir
- ✓ Evaluación = resultado real
- ✓ El sistema calcula porcentajes automáticamente
- ✓ Cada hospital ve solo SUS datos

---

## 🎉 ¡LISTO!

Ya conoces todo lo necesario para usar el sistema.

**Próximos pasos:**

1. Ingresa al sistema
2. Crea tu primer indicador
3. Sube un protocolo
4. Registra una evaluación
5. Interpreta los resultados

**¿Preguntas?** Contacta al administrador o envía un email a **alumnopracticamvc@gmail.com**

¡Bienvenido al sistema! 🎯

---

**Última actualización:** Abril 2026  
**Versión:** 1.0  
**Soporte:** alumnopracticamvc@gmail.com | +56 9 5493 2445
