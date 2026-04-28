# 📘 INSTRUCTIVO DE USO - SISTEMA DE GESTIÓN DE INDICADORES DE DESEMPEÑO

**Versión:** 1.0  
**Fecha:** Abril 2026  
**Aplicación:** Sistema de Gestión de Indicadores de Desempeño Hospitalarios

---

## 📋 TABLA DE CONTENIDOS

1. [Introducción](#introducción)
2. [Requisitos de Acceso](#requisitos-de-acceso)
3. [Roles y Permisos](#roles-y-permisos)
4. [Acceso al Sistema](#acceso-al-sistema)
5. [Navegación Principal](#navegación-principal)
6. [Funcionalidades Principales](#funcionalidades-principales)
7. [Procedimientos Paso a Paso](#procedimientos-paso-a-paso)
8. [Glosario de Términos](#glosario-de-términos)
9. [Preguntas Frecuentes](#preguntas-frecuentes)

---

## 📌 INTRODUCCIÓN

El **Sistema de Gestión de Indicadores de Desempeño** es una plataforma web diseñada para que los hospitales puedan:

- 📊 Crear y monitorear indicadores de calidad
- 📋 Cargar y gestionar protocolos asociados
- ✅ Registrar evaluaciones de cumplimiento
- 📈 Visualizar dashboards y estadísticas
- 🔍 Filtrar indicadores por ámbito (DP, AOC, GCL, etc.)

Este sistema mejora la transparencia en la gestión hospitalaria y facilita el seguimiento de estándares de calidad.

---

## 🔐 REQUISITOS DE ACCESO

### Datos Necesarios:
- **RUT**: Número de identificación (ej: 12345678-9)
- **Contraseña**: Creada durante el registro
- **Hospital Asignado**: El administrador debe asignarte a un hospital específico

### Requisitos de Contraseña:
- **Mínimo 10 caracteres**
- **Al menos 1 mayúscula**
- **Al menos 1 minúscula**
- **Al menos 1 número**
- No puede ser solo letras ni solo números

---

## 👥 ROLES Y PERMISOS

### 1. **Administrador (Admin)**
Acceso completo al sistema:
- ✅ Crear indicadores en cualquier hospital
- ✅ Ver dashboard de cualquier hospital
- ✅ Gestionar usuarios
- ✅ Cargar protocolos
- ✅ Crear evaluaciones

### 2. **Evaluador**
Realiza evaluaciones de indicadores:
- ✅ Ver dashboard del hospital asignado
- ✅ Crear indicadores del hospital
- ✅ Registrar evaluaciones
- ✅ Ver protocolos
- ❌ No puede crear usuarios

### 3. **Encargado**
Gestiona protocolos:
- ✅ Ver indicadores del hospital
- ✅ Cargar/editar protocolos
- ✅ Ver evaluaciones
- ❌ No puede crear indicadores ni evaluaciones

---

## 🌐 ACCESO AL SISTEMA

### Paso 1: Ingresar a la Plataforma
1. Abre tu navegador web (Chrome, Firefox, Edge)
2. Ingresa la URL de la plataforma (proporcionada por el administrador)
3. Se mostrará la página de inicio

### Paso 2: Crear una Cuenta (Primera Vez)
1. Haz clic en **"Registrarse"** o **"Crear Cuenta"**
2. Completa el formulario:
   - **RUT**: Ingresa sin puntos (ej: 123456789)
   - **Nombre**: Tu nombre completo
   - **Apellido**: Tu apellido
   - **Email**: Tu correo electrónico
   - **Contraseña**: Crea una segura (mínimo 10 caracteres)
   - **Confirmar Contraseña**: Repite la contraseña
3. Haz clic en **"Registrarse"**
4. El administrador debe asignarte a un hospital en el panel de administración

### Paso 3: Iniciar Sesión
1. Haz clic en **"Iniciar Sesión"**
2. Ingresa tu RUT (sin puntos)
3. Ingresa tu contraseña
4. Haz clic en **"Entrar"**

---

## 🏠 NAVEGACIÓN PRINCIPAL

Una vez dentro del sistema, verás:

### Barra Superior (Header)
- **Logo del Sistema**: Haz clic para ir a inicio
- **Nombre de Usuario**: Muestra tu nombre y rol
- **Menú Desplegable**: Tu perfil y opciones de salida

### Menú Lateral (Sidebar)
- 📊 **Indicadores**: Accede al dashboard
- 🏥 **Hospitales**: Lista de hospitales disponibles
- 👥 **Usuarios**: Gestión de usuarios (solo Admin)
- ⚙️ **Configuración**: Opciones de la cuenta

---

## 🎯 FUNCIONALIDADES PRINCIPALES

### 1. 📊 DASHBOARD DE INDICADORES

El dashboard muestra:

**Tarjetas de Estadísticas:**
- Indicadores Activos
- Dimensiones del Sistema
- Evaluaciones Registradas

**Últimas Evaluaciones:**
- Tabla con evaluaciones recientes
- Hospital, indicador, fecha, resultado

**Lista de Indicadores:**
- Tarjetas visuales de cada indicador
- Información de estándar y periodicidad

### Filtro por Ámbito
- Los filtros se pueden seleccionar para ver indicadores de un ámbito específico (DP, AOC, GCL, etc.)
- Puedes seleccionar múltiples ámbitos simultáneamente
- Botón "Ver Todos" para resetear filtros

---

### 2. ➕ CREAR INDICADOR

**Acceso:** Dashboard → Botón "Crear Indicador"

**Campos a Completar:**

| Campo | Descripción | Ejemplo |
|-------|-------------|---------|
| Nombre | Nombre del indicador | Identificación del Paciente |
| Descripción | Breve descripción | Verifica que el paciente sea identificado correctamente |
| Estándar | Selecciona de la lista | DP-1.1 Políticas y Procedimientos |
| Código | Se genera automáticamente | DP-IND-001 |
| Numerador | ¿Qué se cuenta en el numerador? | Pacientes identificados correctamente |
| Denominador | ¿Qué se cuenta en el denominador? | Total de pacientes |
| % Requerido | Porcentaje mínimo de cumplimiento | 95% |
| Periodicidad | Cada cuánto se evalúa | Mensual |

**Pasos:**
1. Completa todos los campos obligatorios
2. Haz clic en **"Guardar"**
3. Serás redirigido a la página de detalle del indicador

---

### 3. 📋 CARGAR PROTOCOLO

Un protocolo es el documento que define cómo se evalúa un indicador.

**Acceso:** Dashboard → Indicador → "Cargar Protocolo" o desde el menú lateral

**Paso 1: Seleccionar Ámbito**
- Elige el ámbito del protocolo (DP, AOC, GCL, etc.)

**Paso 2: Seleccionar Estándar**
- Se actualiza según el ámbito seleccionado

**Paso 3: Seleccionar Elemento Medible**
- Especifica qué se va a medir

**Paso 4: Seleccionar Procedimiento**
- Elige el procedimiento asociado (1-6)

**Paso 5: Cargar Archivo**
- Haz clic en **"Seleccionar Archivo"**
- Tipos permitidos: PDF, Word, Excel, PowerPoint, texto
- Tamaño máximo: Según configuración del servidor

**Paso 6: Guardar**
- Haz clic en **"Guardar Protocolo"**

---

### 4. ✅ REGISTRAR EVALUACIÓN

Una evaluación registra el resultado de medir un indicador.

**Acceso:** Dashboard → Indicador → "Nueva Evaluación"

**Campos:**

| Campo | Descripción |
|-------|-------------|
| Fecha de Evaluación | Cuándo se realizó |
| Numerador | Cantidad medida (ej: 95 pacientes identificados) |
| Denominador | Total evaluado (ej: 100 pacientes) |
| Observaciones | Notas adicionales (opcional) |

**Cálculo Automático:**
- El sistema calcula automáticamente: (Numerador / Denominador) × 100
- Compara con el % requerido del indicador
- Muestra si "Cumple" o "No Cumple"

**Pasos:**
1. Ingresa la fecha de evaluación
2. Ingresa el numerador y denominador
3. Agrega observaciones si lo deseas
4. Haz clic en **"Guardar Evaluación"**
5. Verás el resultado inmediatamente

---

### 5. 🔍 FILTROS Y BÚSQUEDA

**En Dashboard:**
- **Filtro por Ámbito**: Selecciona uno o varios ámbitos
- **Filtro por Estandar**: En la lista de indicadores
- **Filtro por Periodicidad**: En la lista de indicadores

**En Lista de Indicadores:**
- Campo de búsqueda por nombre
- Filtros por hospital (si eres Admin)

---

## 📖 PROCEDIMIENTOS PASO A PASO

### PROCEDIMIENTO 1: Ver mi Dashboard Personal

1. Inicia sesión
2. Haz clic en **📊 Indicadores** en el menú lateral
3. Verás tu dashboard personalizado del hospital
4. **Nota:** Si eres Admin, puedes ver el dashboard de otros hospitales seleccionando en el filtro superior derecho

---

### PROCEDIMIENTO 2: Crear un Nuevo Indicador

1. Desde el dashboard, haz clic en **"+ Crear Indicador"**
2. Completa el formulario:
   - Nombre del indicador
   - Descripción
   - Selecciona estándar asociado
   - Define numerador y denominador
   - Establece % requerido
   - Elige periodicidad
3. Haz clic en **"Guardar"**
4. Se creará el indicador y verás su página de detalle

---

### PROCEDIMIENTO 3: Cargar un Protocolo para un Indicador

1. Ve al indicador en el dashboard
2. Haz clic en **"Ver Detalle"**
3. En la sección de protocolos, haz clic en **"Cargar Protocolo"**
4. Completa los campos:
   - Ámbito del protocolo
   - Estándar
   - Elemento medible
   - Procedimiento (1-6)
5. Haz clic en **"Seleccionar Archivo"** y carga el documento
6. Haz clic en **"Guardar Protocolo"**

---

### PROCEDIMIENTO 4: Registrar una Evaluación

1. Desde el dashboard, selecciona un indicador
2. Haz clic en **"Nueva Evaluación"**
3. Ingresa:
   - Fecha de evaluación
   - Numerador (ej: 95)
   - Denominador (ej: 100)
   - Observaciones (opcional)
4. Haz clic en **"Guardar"**
5. El resultado aparecerá en el dashboard

---

### PROCEDIMIENTO 5: Filtrar Indicadores por Ámbito

1. En el dashboard, busca la sección **"Filtrar por Ámbito"**
2. Verás checkboxes de todos los ámbitos disponibles en tu hospital
3. Selecciona uno o varios ámbitos
4. La lista se actualizará automáticamente
5. Haz clic en **"Ver Todos"** para limpiar filtros

---

## 📚 GLOSARIO DE TÉRMINOS

| Término | Definición |
|---------|-----------|
| **Indicador** | Medida cuantitativa que evalúa el desempeño de un proceso |
| **Ámbito** | Categoría de indicadores (DP, AOC, GCL, etc.) |
| **Estándar** | Requisito de calidad que debe cumplirse |
| **Protocolo** | Documento que describe cómo evaluar un indicador |
| **Evaluación** | Registro de un resultado de medición en un momento específico |
| **Numerador** | Cantidad de casos que cumplen el criterio |
| **Denominador** | Total de casos evaluados |
| **Cumplimiento** | Porcentaje que resulta de dividir numerador/denominador × 100 |
| **Umbral** | Porcentaje mínimo requerido para considerar cumplido |
| **Elemento Medible** | Componente específico que se mide en un protocolo |
| **Procedimiento** | Paso numerado dentro de un elemento medible |

---

## ❓ PREGUNTAS FRECUENTES

### P: ¿Olvidé mi contraseña, qué hago?
**R:** Haz clic en "¿Olvidaste tu contraseña?" en la página de login. Recibirás un email con instrucciones para recuperarla.

### P: ¿Puedo crear un indicador en otro hospital?
**R:** Solo si eres Admin. Los Evaluadores solo pueden crear indicadores en su hospital asignado.

### P: ¿Qué formatos de archivo puedo cargar para protocolos?
**R:** PDF, Word (.doc, .docx), Excel (.xls, .xlsx), PowerPoint (.ppt, .pptx), Texto (.txt), RTF

### P: ¿Cómo editar una evaluación que ya registré?
**R:** Haz clic en el indicador → Ve a la evaluación → Haz clic en "Editar" → Modifica y guarda.

### P: ¿Puedo eliminar un indicador?
**R:** Sí, pero solo los Admin pueden eliminar indicadores. Esta acción es irreversible.

### P: ¿Qué significa "No Cumple" en una evaluación?
**R:** Significa que el porcentaje calculado es menor al umbral requerido. Ej: Si requieres 95% y evaluaste 90%, no cumple.

### P: ¿Puedo ver indicadores de otros hospitales?
**R:** Solo si eres Admin. Los otros roles solo ven indicadores de su hospital.

### P: ¿Con qué frecuencia debo registrar evaluaciones?
**R:** Depende de la periodicidad del indicador: Semanal, Mensual, Trimestral, Semestral o Anual.

### P: ¿Cómo cambiar mi hospital asignado?
**R:** El administrador del sistema debe hacer este cambio. Contacta al equipo de TI.

### P: ¿Puedo descargar un reporte de mis indicadores?
**R:** Esta funcionalidad está disponible desde la página de detalle de cada indicador o desde reportes.

---

## 📞 CONTACTO Y SOPORTE

Para problemas técnicos o dudas sobre el uso del sistema:

- **Email Soporte:** [soporte@hospital.cl]
- **Teléfono:** [+56 2 XXXX XXXX]
- **Horario:** Lunes a Viernes, 8:00 - 17:00

---

**© 2026 Sistema de Gestión de Indicadores de Desempeño Hospitalarios**

