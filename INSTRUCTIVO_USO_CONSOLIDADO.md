# 📘 INSTRUCTIVO DE USO - SISTEMA DE GESTIÓN DE CALIDAD
## Sistema de Gestión de Indicadores y Evaluación de Acreditación  
**Red de O'Higgins - Acreditación en Salud**

---

## 📋 TABLA DE CONTENIDOS

1. [Introducción](#introducción)
2. [Requisitos y Acceso](#requisitos-y-acceso)
3. [Tipos de Usuarios y Permisos](#tipos-de-usuarios-y-permisos)
4. [Primer Acceso (Registro)](#primer-acceso-registro)
5. [Iniciar Sesión](#iniciar-sesión)
6. [Dashboard Principal](#dashboard-principal)
7. [Funcionalidades Principales](#funcionalidades-principales)
8. [Guías por Rol](#guías-por-rol)
9. [Preguntas Frecuentes](#preguntas-frecuentes)
10. [Solución de Problemas](#solución-de-problemas)

---

## 📌 INTRODUCCIÓN

El **Sistema de Gestión de Calidad y Seguridad Hospitalaria** es una plataforma web que permite a los hospitales de la Red de O'Higgins:

✅ **Registrar y dar seguimiento** a indicadores de calidad  
✅ **Documentar protocolos** y procedimientos  
✅ **Registrar evaluaciones** de forma ordenada  
✅ **Visualizar resultados** en reportes claros  
✅ **Demostrar cumplimiento** de estándares de acreditación  

### ¿Por qué es importante?

Los indicadores de calidad permiten que los hospitales:
1. **Midan** la calidad de la atención
2. **Identifiquen** áreas de mejora
3. **Demuestren cumplimiento** ante organismos acreditadores
4. **Tomen decisiones** basadas en datos reales

---

## 🔐 REQUISITOS Y ACCESO

### Requisitos Previos

#### 1. Tu RUT (Rol Único Tributario)
- **Formato:** `12345678-9` (sin puntos, con guion)
- **Ejemplo:** `19565432-0`
- **Dónde encontrarlo:** Tu cédula de identidad

#### 2. Una Contraseña Segura

Tu contraseña debe cumplir:
```
✓ Mínimo 10 caracteres
✓ Al menos 1 MAYÚSCULA (A, B, C, etc.)
✓ Al menos 1 minúscula (a, b, c, etc.)
✓ Al menos 1 número (0-9)
✓ Opcionalmente: caracteres especiales (@, #, $, %, etc.)
```

**Ejemplos VÁLIDOS:**
- `Hospital2024`
- `Calidad@Segura1`
- `Medicion123ABC`

**Ejemplos INVÁLIDOS:**
- ❌ `hospital2024` (sin mayúscula)
- ❌ `Hospital2024!` (solo 9 caracteres)
- ❌ `HOSPITAL2024` (sin minúsculas)
- ❌ `HospitalDoce` (sin números)

#### 3. Asignación a un Hospital

- El **administrador del sistema** debe asignarte a tu hospital
- Sin esta asignación, **no podrás ingresar**
- Contacta al administrador si no estás asignado

---

## 👥 TIPOS DE USUARIOS Y PERMISOS

El sistema tiene tres roles con permisos diferentes:

### 🛡️ ADMINISTRADOR (Admin)

**¿Quién es?** Responsable general del sistema en la red hospitalaria.

**Permisos:**
- ✅ Ver **TODOS** los hospitales y datos
- ✅ Crear y editar indicadores en cualquier hospital
- ✅ Crear y gestionar usuarios
- ✅ Eliminar indicadores
- ✅ Registrar evaluaciones
- ✅ Ver reportes completos
- ✅ Gestionar protocolos
- ✅ Cambiar permisos de usuarios
- ✅ Acceso al panel de administración

**Responsabilidades:**
- Crear nuevos usuarios
- Asignar usuarios a hospitales
- Crear indicadores estándar
- Revisar reportes de toda la red

---

### 📊 EVALUADOR

**¿Quién es?** Profesional autorizado para registrar mediciones (médico, enfermera, profesional de calidad).

**Permisos:**
- ✅ Ver indicadores de su hospital
- ✅ Crear nuevos indicadores en su hospital
- ✅ **Registrar evaluaciones** (lo más importante)
- ✅ Editar indicadores de su hospital
- ✅ Ver protocolos
- ✅ Ver resultados y reportes de su hospital
- ❌ NO puede ver otros hospitales
- ❌ NO puede eliminar indicadores
- ❌ NO puede crear usuarios
- ❌ NO puede cambiar permisos

**Responsabilidades:**
- Medir y registrar evaluaciones mensualmente
- Documentar resultados reales
- Comunicar desviaciones

---

### 📋 ENCARGADO

**¿Quién es?** Responsable de protocolos y documentación del hospital.

**Permisos:**
- ✅ Ver indicadores de su hospital
- ✅ Crear nuevos indicadores en su hospital
- ✅ Cargar y gestionar **protocolos** (lo más importante)
- ✅ Editar indicadores de su hospital
- ✅ Registrar evaluaciones
- ✅ Ver resultados
- ❌ NO puede ver otros hospitales
- ❌ NO puede eliminar indicadores
- ❌ NO puede crear usuarios

**Responsabilidades:**
- Subir y mantener protocolos actualizados
- Asociar protocolos a indicadores
- Gestionar documentación

---

### Tabla Comparativa de Permisos

| Acción | Admin | Evaluador | Encargado |
|--------|-------|-----------|-----------|
| Ver todos los hospitales | ✅ | ❌ | ❌ |
| Ver su hospital | ✅ | ✅ | ✅ |
| Crear indicador | ✅ | ✅ | ✅ |
| Editar indicador | ✅ | ✅ | ✅ |
| **Eliminar indicador** | ✅ | ❌ | ❌ |
| **Registrar evaluación** | ✅ | ✅ | ✅ |
| **Crear usuarios** | ✅ | ❌ | ❌ |
| **Cargar protocolos** | ✅ | ✅ | ✅ |
| Ver reportes | ✅ | ✅ (su hospital) | ✅ (su hospital) |

---

## 🚀 PRIMER ACCESO (REGISTRO)

### Paso 1: Abre tu Navegador

1. Abre Chrome, Firefox, Edge o Safari
2. En la barra de direcciones, escribe:
   ```
   https://sistemacalidad.ohiggins.cl
   ```
   *(Reemplaza con la URL real proporcionada)*
3. Presiona **ENTER**

### Paso 2: Haz Clic en "Registrarse"

En la pantalla de inicio, busca el botón **"Registrarse"** o **"Crear Cuenta"** y haz clic.

### Paso 3: Completa el Formulario

**Campos a rellenar:**

| Campo | Qué Escribir | Ejemplo |
|-------|-------------|---------|
| **Nombre** | Tu nombre completo | Juan Carlos |
| **Apellido** | Tu apellido | Pérez García |
| **RUT** | RUT sin puntos | 19565432-0 |
| **Email** | Tu correo de trabajo | juan.perez@hospital.cl |
| **Teléfono** | Tu celular | +56 9 1234 5678 |
| **Hospital** | Selecciona de la lista | Hospital Central |
| **Contraseña** | Crea una segura | Calidad@2024 |
| **Confirmar Contraseña** | Repite igual | Calidad@2024 |

**Consejos:**
- 💾 Guarda tu contraseña en un lugar seguro
- 🔒 NO compartas tu contraseña con nadie
- 📱 Usa un email profesional y teléfono accesible

### Paso 4: Acepta Términos

- Lee los **Términos y Condiciones**
- Marca la casilla **"Acepto los términos"**

### Paso 5: Crear Cuenta

- Haz clic en **"Crear Cuenta"** o **"Registrarse"**
- Recibirás confirmación: ✅ _"Tu cuenta ha sido creada exitosamente"_

**¡Listo! Tu cuenta está creada.** Ya puedes iniciar sesión.

---

## 🔑 INICIAR SESIÓN

### Paso 1: Ve a la Página de Inicio

1. Abre tu navegador
2. Ve a: `https://sistemacalidad.ohiggins.cl`

### Paso 2: Ingresa tus Datos

**Completa:**

| Campo | Ingresa |
|-------|---------|
| **RUT** | `19565432-0` (sin puntos) |
| **Contraseña** | Tu contraseña (respeta mayúsculas) |

### Paso 3: Haz Clic en "Iniciar Sesión"

Si los datos son correctos, entrarás al **Dashboard**.

### ❌ Si Hay Error

**Mensaje:** _"RUT o contraseña incorrectos"_

**Verifica:**
- ✓ RUT sin puntos (ej: `19565432-0`)
- ✓ Mayúsculas y minúsculas correctas en contraseña
- ✓ Espacio al final de algún campo

---

## 🏠 DASHBOARD PRINCIPAL

### ¿Qué ves al Ingresar?

```
┌─────────────────────────────────────────────────────┐
│  DASHBOARD - Hospital Central                       │
│  Bienvenida: Juan Pérez (Evaluador)                │
├─────────────────────────────────────────────────────┤
│                                                     │
│  📊 Indicadores Activos: 15                        │
│  📈 Evaluaciones Registradas: 42                   │
│  ✅ Cumplimiento Promedio: 87%                     │
│                                                     │
│  ┌────────────────────────────────────────────────┐│
│  │ Últimas Evaluaciones                           ││
│  │ • DP-001: Identificación Paciente - 92%        ││
│  │ • GCL-002: Higiene de Manos - 85%             ││
│  │ • CA-001: Capacitación - 78%                   ││
│  └────────────────────────────────────────────────┘│
│                                                     │
│  [➕ Crear] [📋 Ver] [📊 Reportes] [⚙️ Config]    │
└─────────────────────────────────────────────────────┘
```

### Elementos Principales

**Barra Superior:**
- Tu nombre y rol
- Menú de configuración
- Botón para salir

**Tarjetas de Estadísticas:**
- Indicadores activos (cuántos indicadores tienes)
- Evaluaciones registradas (cuántas mediciones)
- Cumplimiento promedio (% promedio)

**Últimas Evaluaciones:**
- Muestra tus evaluaciones más recientes

**Botones de Acción:**
- ➕ **Crear:** Nuevo indicador
- 📋 **Ver:** Lista completa de indicadores
- 📊 **Reportes:** Gráficos y análisis
- ⚙️ **Config:** Configuración de cuenta

---

## 🎯 FUNCIONALIDADES PRINCIPALES

### 1. 📊 Ver Indicadores

**Cómo acceder:**
- Haz clic en **"📋 Ver"** (en el dashboard)
- O en el menú lateral: **"Indicadores"**

**Qué ves:**

| Columna | Significado |
|---------|------------|
| Código | Identificador único (ej: H1-DP-001) |
| Nombre | Nombre del indicador |
| Ámbito | Categoría (DP, GCL, CA, etc.) |
| Periodicidad | Cada cuánto se mide (mensual, trimestral) |
| Última Evaluación | Cuándo se midió por última vez |
| Acciones | Botones para editar, ver, eliminar |

**Usar Filtros:**
```
[Ámbito ▼] [Estándar ▼] [Periodicidad ▼] [Buscar...]
```

Selecciona filtros para encontrar indicadores específicos.

---

### 2. ➕ Crear un Indicador

**Acceso:** Dashboard → "➕ Crear" o Menú → "Nuevo Indicador"

**Formulario a Completar:**

```
┌─────────────────────────────────────────────┐
│ CREAR INDICADOR                             │
├─────────────────────────────────────────────┤
│                                             │
│ Nombre: [Identificación del Paciente]      │
│ Descripción: [Verificar que sea......]     │
│ Estándar: [DP-1.1 ▼]                      │
│ Código: [Auto: H1-DP-001]                 │
│ Numerador: [¿Qué se cuenta?]              │
│ Denominador: [¿Total de qué?]             │
│ % Requerido: [95%]                        │
│ Periodicidad: [Mensual ▼]                 │
│                                             │
│ [Guardar] [Cancelar]                      │
└─────────────────────────────────────────────┘
```

**Definiciones:**

| Campo | Explicación | Ejemplo |
|-------|------------|---------|
| **Numerador** | Lo que se cuenta como cumplido | Pacientes identificados correctamente |
| **Denominador** | El total evaluado | Total de pacientes atendidos |
| **% Requerido** | Mínimo para cumplir | 95% es bueno, 100% es excelente |
| **Periodicidad** | Cuándo se mide | Mensual, Trimestral, Anual |

**Ejemplo Real:**

```
Indicador: "Identificación de Pacientes"

Numerador: "Pacientes identificados correctamente"
Denominador: "Total de pacientes atendidos"
% Requerido: 95%
Resultado Mes 1: 87 / 100 = 87%
¿Cumple? NO (87% < 95%)
```

---

### 3. 📋 Registrar una Evaluación

**Lo más importante del sistema.**

**Acceso:** Indicador → "Registrar Evaluación"

**Pasos:**

1. **Selecciona el Indicador** (si no está seleccionado)
2. **Ingresa la Fecha** de evaluación
3. **Ingresa Numerador:** Cuántos cumplieron
4. **Ingresa Denominador:** Total evaluado
5. **Sistema calcula automáticamente** el %
6. **Ingresa Observaciones:** Qué pasó, qué cambió
7. **Adjunta evidencias** (archivo PDF, foto, etc.)
8. **Haz clic en "Guardar"**

**Formulario:**

```
┌──────────────────────────────────────────┐
│ REGISTRAR EVALUACIÓN                     │
├──────────────────────────────────────────┤
│                                          │
│ Indicador: Identificación de Pacientes  │
│ Fecha: [28/04/2024]                     │
│                                          │
│ Numerador: [87]                         │
│ Denominador: [100]                      │
│ Resultado: 87% ✅                       │
│                                          │
│ Observaciones:                           │
│ [Se mejoró proceso de identifi...]      │
│                                          │
│ Adjuntar Evidencia: [Seleccionar...]    │
│                                          │
│ [Guardar] [Cancelar]                    │
└──────────────────────────────────────────┘
```

**Ejemplo Real:**

```
Mes: Abril 2024
Indicador: Identificación de Pacientes
- Numerador: 87 (pacientes identificados bien)
- Denominador: 100 (pacientes evaluados)
- Resultado: 87%
- % Requerido: 95%
- ¿Cumple? NO (87% < 95%)

Observación: "El registro manual aún tiene errores.
Necesitamos implementar el sistema de lectura de QR"

Evidencia: Formulario_abril.pdf
```

---

### 4. 📚 Cargar Protocolo

**Acceso:** Indicador → "Protocolo" → "Cargar Archivo"

**Paso 1: Selecciona el Protocolo**
- Tipo de protocolo (ej: "Identificación de Pacientes")

**Paso 2: Carga el Archivo**
- Formatos permitidos: PDF, Word, Excel, PowerPoint
- Tamaño máximo: 20 MB (típico)

**Paso 3: Guardar**
- Haz clic en "Guardar Protocolo"

---

### 5. 📊 Ver Reportes

**Acceso:** Dashboard → "📊 Reportes"

**Qué puedes ver:**
- Gráficos de cumplimiento por indicador
- Evolución histórica
- Comparación entre períodos
- Exportar a Excel para Power BI

---

## 👤 GUÍAS POR ROL

### Guía del Administrador

**Tareas Principales:**

#### 1. Crear Usuarios

**Acceso:** Menú → "Usuarios" → "Crear Usuario"

```
┌────────────────────────────────────────┐
│ CREAR USUARIO                          │
├────────────────────────────────────────┤
│ Nombre: [_____________________]        │
│ Email: [_____________________]         │
│ RUT: [_____________________]           │
│ Hospital: [Seleccionar ▼]             │
│ Rol: [Admin / Evaluador / Encargado]  │
│ Contraseña Temporal: [Auto]           │
│ [Crear Usuario]                        │
└────────────────────────────────────────┘
```

El usuario recibirá un email con su contraseña temporal.

#### 2. Crear Indicadores Estándar

Como admin, puedes crear indicadores que apliquen a toda la red.

**Acceso:** Menú → "Indicadores" → "Crear"

Sigue los pasos normales, pero sin restricción a un hospital.

#### 3. Ver Reportes de Toda la Red

**Acceso:** Menú → "Reportes" → "Red Completa"

Verás gráficos consolidados de todos los hospitales.

---

### Guía del Evaluador

**Tareas Principales:**

#### 1. Crear Indicadores (de su hospital)

**Acceso:** Dashboard → "➕ Crear"

Solo podrás crear para tu hospital asignado.

#### 2. Registrar Evaluaciones

**Lo más importante como evaluador.**

**Proceso Mensual:**

1. **Primera semana:** Recopilar datos
2. **Segunda semana:** Registrar en el sistema
3. **Tercera semana:** Revisar resultados
4. **Cuarta semana:** Reportar al director

**Acceso:** Indicador → "Registrar Evaluación"

---

### Guía del Encargado

**Tareas Principales:**

#### 1. Cargar Protocolos

**Lo más importante como encargado.**

**Tipos de Protocolos:**
- Directrices y Procedimientos
- Gestión de Calidad
- Capacitación
- etc.

**Acceso:** Indicador → "Protocolo" → "Cargar"

#### 2. Mantener Documentación Actualizada

- Revisar protocolos vigentes
- Actualizar según cambios
- Asociar a indicadores relevantes

---

## ❓ PREGUNTAS FRECUENTES

### P: ¿Olvidé mi contraseña?
**R:** Haz clic en **"¿Olvidaste tu contraseña?"** en la página de login. Recibirás un email para restablecerla.

### P: ¿Cómo cambio mi contraseña?
**R:** Menú → "Configuración" → "Cambiar Contraseña"

### P: ¿Puedo cambiar mi hospital?
**R:** NO. Solo el administrador puede cambiar tu asignación de hospital.

### P: ¿Cuánto tarda una evaluación?
**R:** Típicamente 5-10 minutos por indicador.

### P: ¿Puedo ver evaluaciones de otros hospitales?
**R:** NO (excepto si eres Admin). Solo ves tu hospital.

### P: ¿Qué formatos de protocolo se aceptan?
**R:** PDF, Word (.doc, .docx), Excel, PowerPoint, texto

### P: ¿Cuál es el tamaño máximo de archivo?
**R:** Típicamente 20 MB. Contacta a IT si necesitas subir más.

### P: ¿Se borran automáticamente los datos antiguos?
**R:** NO. Todos los datos se guardan indefinidamente (auditoría).

### P: ¿Cómo exporto datos para Power BI?
**R:** Reportes → "Exportar a Excel"

---

## 🔧 SOLUCIÓN DE PROBLEMAS

### Problema: "Página no carga"

**Causas posibles:**
- Navegador desactualizado
- Conexión a internet lenta
- Servidor caído

**Solución:**
```
1. Actualiza tu navegador (Chrome, Firefox, Edge)
2. Limpia el caché: Ctrl+Shift+Del
3. Intenta en otro navegador
4. Intenta en otro computador
5. Contacta a IT: (56) XXXX-XXXX
```

---

### Problema: "Error 500" o "Error interno del servidor"

**Causa:** Problema en el servidor

**Solución:**
1. Espera 5 minutos e intenta de nuevo
2. Cierra sesión y vuelve a ingresar
3. Contacta a IT si persiste

---

### Problema: "No me deja crear un indicador"

**Causas posibles:**
- No tienes permisos
- Falta llenar campos obligatorios
- Hospital desactivado

**Solución:**
```
1. Verifica tu rol (¿eres Evaluador o Encargado?)
2. Verifica que hayas completado todos los campos
3. Revisa el mensaje de error
4. Contacta al administrador
```

---

### Problema: "No veo algunos indicadores"

**Causa:** Filtros activos

**Solución:**
1. Haz clic en "Limpiar Filtros"
2. O selecciona "Ver Todos"

---

## 📞 CONTACTO Y SOPORTE

### Equipo de Soporte

| Problema | Contacto | Teléfono |
|----------|----------|----------|
| Técnico | Equipo IT | (56) 9-XXXX-XXXX |
| Usuario | Administrador Sistema | admin@hospital.cl |
| General | Help Desk | help@ohiggins.cl |

### Horarios de Soporte
- Lunes a Viernes: 8:00 - 18:00
- Sábado: 8:00 - 13:00
- Domingo: Cerrado (emergencias: contactar IT)

---

## ✨ TIPS Y BUENAS PRÁCTICAS

✅ **DO (Haz esto):**
- ✓ Registra evaluaciones puntualmente
- ✓ Incluye observaciones detalladas
- ✓ Adjunta evidencias (evidencia es auditoría)
- ✓ Usa contraseña fuerte y única
- ✓ Cierra sesión al terminar (seguridad)
- ✓ Contacta a IT ante problemas

❌ **DON'T (No hagas esto):**
- ✗ Comparte tu contraseña
- ✗ Dejes sesión abierta en computador compartido
- ✗ Cargues archivos malintencionados
- ✗ Modifiques URL de otra persona
- ✗ Hagas screenshot de datos sensibles
- ✗ Ignores mensajes de error

---

**Versión:** 1.0  
**Fecha:** 28 de Abril, 2026  
**Última Actualización:** 28/04/2026  
**Estado:** ✅ Completado

*Para manual técnico de instalación, ver [MANUAL_INSTALACION.md](MANUAL_INSTALACION.md)*
