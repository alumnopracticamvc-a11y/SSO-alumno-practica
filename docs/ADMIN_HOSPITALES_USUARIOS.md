# 🏥 Asignación de Hospitales desde el Admin

## Cambios Realizados

Se ha mejorado la interfaz del admin de Django para permitir la gestión fácil de hospitales y asignación de usuarios a hospitales.

---

## Acceso al Admin

1. **URL**: `http://tu-servidor/admin/`
2. **Usuario**: Admin creado en la instalación
3. **Contraseña**: Tu contraseña de admin

---

## 📋 Gestor de Hospitales

### Ubicación: **Admin → Hospitales → Hospitales**

**Cambios:**
- ✅ Todos los hospitales son visibles
- ✅ Sin restricciones de visualización
- ✅ Acciones rápidas para activar/desactivar hospitales

### Pantalla Principal - Listado de Hospitales

| Columna | Descripción |
|---------|------------|
| **Hospital** | Nombre con icono 🏥 |
| **Comuna** | Ubicación del hospital |
| **Complejidad** | Baja, Media o Alta |
| **Código DEIS** | Identificador único |
| **Acreditaciones** | Número de acreditaciones |
| **Estado** | ✅ Activo / ❌ Inactivo |
| **Usuarios Asignados** | Cantidad de usuarios en el hospital |

### Acciones Rápidas (Batch Actions)

Selecciona uno o más hospitales y ejecuta:

- **✅ Activar Hospitales Seleccionados** - Marca como activo
- **❌ Desactivar Hospitales Seleccionados** - Marca como inactivo

**Cómo usar:**
1. Marca los checkboxes de los hospitales
2. Selecciona la acción desde el dropdown
3. Haz click en "Ir"

### Editar Hospital

1. Click en el nombre del hospital
2. Completa los campos:
   - **Nombre** *(requerido)*
   - **Comuna** *(requerido)*
   - **Código DEIS** *(opcional)*
   - **Nivel de Complejidad**: Baja / Media / Alta
   - **Número de Acreditaciones**: (0-*)
   - **Dirección** *(opcional)*
   - **Estado**: Activo/Inactivo

3. Click en "Guardar"

---

## 👤 Gestor de Perfiles de Usuarios

### Ubicación: **Admin → Usuarios → Perfiles de Usuarios**

**Cambios:**
- ✅ Campo **Institución (Hospital)** claramente visible
- ✅ Todos los hospitales disponibles en el dropdown
- ✅ Filtros por Hospital y Rol
- ✅ Búsqueda por nombre de usuario y hospital
- ✅ Acciones rápidas para asignar hospitales

### Pantalla Principal - Listado de Usuarios

| Columna | Descripción |
|---------|------------|
| **Usuario** | Nombre de usuario del sistema |
| **Rol** | Admin / Evaluador / Encargado |
| **Hospital (Institución)** | Hospital asignado *(este es el nuevo)* |
| **Teléfono** | Contacto del usuario |
| **Acceder al Usuario** | Link directo al usuario en Django |

### Filtros Disponibles

Filtra por:
- **Rol**: Admin, Evaluador, Encargado
- **Hospital (Institución)**: Selecciona hospital específico
- **Tipo de Usuario**: Usuario de staff / Usuario activo

### Buscar Usuarios

Busca por:
- Nombre de usuario
- Email del usuario
- Nombre del usuario
- Apellido del usuario
- Teléfono
- **Nombre del Hospital**

### Asignar Hospital a un Usuario Individual

**Opción 1: Desde la lista de usuarios**

1. Selecciona el usuario en la lista
2. En "Institución (Hospital)", selecciona el hospital
3. También puedes cambiar el Rol aquí
4. Click en "Guardar"

**Opción 2: Ir a "Usuarios > Usuarios"**

1. Selecciona el usuario desde **Admin → Usuarios → Usuarios**
2. En la sección **"Perfil del Usuario"**, asigna el hospital
3. Click en "Guardar"

### Acciones Rápidas (Batch Actions)

Selecciona uno o más usuarios y ejecuta:

- **🏥 Asignar Hospital: Pichilemu** - Asigna Hospital de Pichilemu a todos seleccionados
- **🏥 Asignar Hospital: Regional** - Asigna Hospital Regional a todos seleccionados
- **👤 Cambiar Rol: Evaluador** - Cambia rol a Evaluador
- **👤 Cambiar Rol: Encargado** - Cambia rol a Encargado

**Ejemplo: Asignar 5 usuarios al Hospital de Pichilemu**

1. Marca los 5 checkboxes de los usuarios
2. Selecciona "Asignar Hospital: Pichilemu"
3. Click en "Ir"
4. ✅ Los 5 usuarios están asignados al hospital de Pichilemu

### Editar Perfil de Usuario

1. Click en el usuario
2. Edita los campos:
   - **Usuario** *(solo lectura)*
   - **Institución (Hospital)** - Dropdown con TODOS los hospitales
   - **Rol**: Admin / Evaluador / Encargado
   - **Teléfono**: Contacto

3. Click en "Guardar"

**Nota**: El campo "Institución (Hospital)" usa un selector especial (raw_id) para mejor rendimiento con muchos hospitales.

---

## 🔐 Roles y Permisos

| Rol | Descripción | Acceso |
|-----|-------------|---------|
| **Admin** | Control total | Todo (indicadores, protocolos, evaluaciones, admin control) |
| **Evaluador** | Crear y gestionar evaluaciones | Solo su hospital, crear/editar evaluaciones |
| **Encargado** | Solo visualización | Solo su hospital, solo lectura |

### Asignar Roles desde Admin

Opción 1: Individual
- Edita el usuario
- Cambia el Rol
- Guardar

Opción 2: Lote
- Selecciona múltiples usuarios
- Click acción "Cambiar Rol: [Rol]"
- Los usuarios cambiarán inmediatamente

---

## 📊 Indicadores y Evaluaciones

Una vez asignados los hospitales, los usuarios **solo verán**:

✅ Indicadores de su hospital
✅ Evaluaciones de su hospital
✅ Protocolos de su hospital

**Los datos de otros hospitales están completamente ocultos**

---

## ✅ Verificación

Para verificar que un usuario está asignado correctamente:

1. Accede a **Admin → Usuarios → Perfiles de Usuarios**
2. Busca el usuario
3. Verifica que tenga un hospital en la columna "Institución"
4. Si está vacío, asigna uno

### Vista del Usuario (Verificación desde la aplicación)

1. El usuario inicia sesión
2. Accede a `/indicadores/`
3. **Debería ver SOLO indicadores de su hospital**
4. Si no tiene hospital asignado, ve un error

---

## 🚀 Acciones Rápidas - Guía Rápida

### Crear nuevo usuario con hospital

1. **Admin → Usuarios → Usuarios**
2. Click "Agregar Usuario"
3. Crea el usuario (username, email, contraseña)
4. Guarda
5. **Admin → Usuarios → Perfiles de Usuarios**
6. Busca el nuevo usuario
7. Asigna hospital y rol
8. Guarda

### Mover usuario de hospital

1. **Admin → Usuarios → Perfiles de Usuarios**
2. Selecciona usuario(s)
3. Cambia el hospital
4. Guarda

### Cambiar múltiples usuarios de hospital

1. **Admin → Usuarios → Perfiles de Usuarios**
2. Marca los checkboxes de los usuarios
3. Selecciona acción "Asignar Hospital: [Hospital]"
4. Click "Ir"
5. ✅ Hecho en segundos

---

## ⚠️ Notas Importantes

1. **Sin Hospital = Sin Acceso**: Si un usuario no tiene hospital asignado, no puede ver indicadores ni evaluaciones
2. **Admin ve Todo**: Los usuarios Admin ven indicadores de TODOS los hospitales, sin restricción
3. **Evaluador = Escritura**: Solo pueden crear/editar evaluaciones, no indicadores
4. **Encargado = Lectura**: Solo pueden ver datos, no pueden crear evaluaciones

---

## 🆘 Solución de Problemas

### "No veo hospitales en el dropdown"

**Solución:**
1. Verifica que existan hospitales: **Admin → Hospitales → Hospitales**
2. Si no hay hospitales, crea uno primero
3. Recarga la página del navegador (F5)

### "¿Por qué no veo todos los hospitales?"

Si eres usuario normal (no admin), es normal. **Solo Admin puede ver todos**. Los usuarios normales solo ven su hospital.

### "El usuario no ve sus indicadores"

1. Verifica que tenga hospital asignado: **Admin → Usuarios → Perfiles de Usuarios**
2. Si está vacío, asigna uno
3. El usuario debe cerrar sesión y volver a iniciar

---

## 📞 Soporte

Cualquier pregunta sobre la asignación de hospitales, contacta al administrador del sistema.

---

**Última actualización:** 8 de Abril de 2026
**Versión:** 2.0
