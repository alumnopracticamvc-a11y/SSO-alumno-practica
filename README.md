# Sistema de Gestión de Indicadores de Calidad y Seguridad Hospitalaria

**Red de O'Higgins - Acreditación en Salud**

Sistema web desarrollado en **Django** para la gestión, seguimiento y evaluación de indicadores de calidad y seguridad en los hospitales de la Red de O'Higgins.

---

## 🎯 Objetivo del Proyecto

Facilitar el registro, monitoreo y reporte de indicadores de calidad, permitiendo a los hospitales:

- Registrar y evaluar estándares de acreditación
- Gestionar protocolos y documentación
- Visualizar el cumplimiento mediante reportes y dashboards
- Demostrar cumplimiento ante organismos acreditadores

---

## 🛠️ Tecnologías Utilizadas

- **Backend**: Django 3.2+
- **Base de Datos**: SQLite (desarrollo) / Oracle 19c+ (producción)
- **Frontend**: HTML5, CSS3, Bootstrap, JavaScript
- **Autenticación**: Django Auth + permisos por rol
- **Otras librerías**: Django REST Framework, django-jazzmin, django-htmx, cx-Oracle

---

## 📁 Estructura Principal

- `core/` – Configuración principal del proyecto
- `hospitales/` – Modelos, vistas y lógica principal de indicadores y evaluaciones
- `usuarios/` – Gestión de usuarios, perfiles y permisos
- `reportes/` – Dashboards y generación de reportes
- `templates/` – Plantillas HTML
- `static/` – Archivos estáticos (CSS, JS)
- `docs/` – Documentación técnica y manuales

---

## 📘 Documentación Incluida

- [Manual de Instalación](MANUAL_INSTALACION.md)
- [Instructivo de Uso del Sistema](INSTRUCTIVO_USO_SISTEMA.md)
- [Modelo de Base de Datos](MODELO_BASE_DATOS.md)
- [Diccionario de Datos](DICCIONARIO_DATOS.md)
- [Instructivo Completo](INSTRUCTIVO_COMPLETO_SISTEMA.md)

---

## 🚀 Cómo Ejecutar el Proyecto (Desarrollo)

```bash
# 1. Clonar el repositorio
git clone https://github.com/alumnopracticamvc-a11y/SSO-alumno-practica.git
cd SSO-alumno-practica

# 2. Crear y activar entorno virtual
python -m venv venv
venv\Scripts\activate    # Windows

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Aplicar migraciones
python manage.py migrate

# 5. Crear superusuario
python manage.py createsuperuser

# 6. Ejecutar servidor
python manage.py runserver
