# 🏥 SIGI - Sistema de Gestión de Incapacidades

Sistema web completo para digitalizar y optimizar el proceso de registro, seguimiento y gestión de incapacidades médicas y licencias de colaboradores.

## 📋 Requisitos Previos

- Python 3.8 o superior
- pip (gestor de paquetes de Python)

## 🚀 Instalación Paso a Paso

### 1. Crear la estructura de carpetas

```bash
mkdir sigi
cd sigi
mkdir static static/css static/js static/uploads templates
```

### 2. Crear archivo requirements.txt

Crea un archivo llamado `requirements.txt` con el siguiente contenido:

```
Flask==2.3.0
Flask-SQLAlchemy==3.0.5
Flask-Login==0.6.2
Flask-WTF==1.2.1
WTForms==3.0.1
Werkzeug==2.3.0
python-dateutil==2.8.2
openpyxl==3.1.2
reportlab==4.0.4
```

### 3. Crear entorno virtual e instalar dependencias

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### 4. Copiar los archivos del proyecto

Copia cada archivo en su ubicación correspondiente:

- `config.py` → raíz del proyecto
- `models.py` → raíz del proyecto
- `forms.py` → raíz del proyecto
- `app.py` → raíz del proyecto
- `style.css` → `static/css/style.css`
- `main.js` → `static/js/main.js`
- Todos los archivos HTML → carpeta `templates/`

### 5. Inicializar la base de datos

```bash
python app.py
```

Esto creará la base de datos SQLite (`sigi.db`) con usuarios de prueba.

### 6. Acceder al sistema

Abre tu navegador y ve a: `http://localhost:5000`

## 👥 Usuarios de Prueba

El sistema incluye 3 usuarios por defecto:

| Rol                | Documento  | Contraseña | Descripción                  |
| ------------------ | ---------- | ---------- | ---------------------------- |
| **Administrador**  | admin      | admin123   | Gestión completa del sistema |
| **Gestión Humana** | 1234567890 | temp123    | Gestión de incapacidades     |
| **Colaborador**    | 9876543210 | temp123    | Registro de incapacidades    |

## 📁 Estructura del Proyecto

```
sigi/
├── app.py                          # Aplicación principal Flask
├── models.py                       # Modelos de base de datos
├── forms.py                        # Formularios WTForms
├── config.py                       # Configuración del sistema
├── requirements.txt                # Dependencias Python
├── sigi.db                         # Base de datos SQLite (se crea automáticamente)
├── static/
│   ├── css/
│   │   └── style.css              # Estilos CSS
│   ├── js/
│   │   └── main.js                # JavaScript
│   └── uploads/                   # Archivos subidos (se crea automáticamente)
└── templates/
    ├── base.html                  # Template base
    ├── login.html                 # Página de login
    ├── dashboard_colaborador.html # Dashboard colaborador
    ├── dashboard_gestion.html     # Dashboard gestión humana
    ├── dashboard_admin.html       # Dashboard administrador
    ├── registrar_incapacidad.html # Formulario nueva incapacidad
    ├── mis_incapacidades.html     # Lista personal de incapacidades
    ├── gestionar_incapacidades.html # Gestión de todas las incapacidades
    ├── detalle_incapacidad.html   # Vista detallada de incapacidad
    ├── usuarios.html              # Lista de usuarios
    ├── usuario_form.html          # Formulario de usuario
    ├── reportes.html              # Página de reportes
    └── reporte_mensual.html       # Reporte mensual detallado
```

## 🎯 Funcionalidades Principales

### Para Colaboradores

- ✅ Registrar nuevas incapacidades
- ✅ Adjuntar documentos de soporte (PDF, JPG, PNG)
- ✅ Consultar historial de incapacidades propias
- ✅ Ver detalles y estado de cada incapacidad
- ✅ Descargar documentos adjuntos

### Para Gestión Humana

- ✅ Visualizar todas las incapacidades del sistema
- ✅ Actualizar estado de incapacidades (Pendiente, En Revisión, Aceptada, Rechazada, Pagada)
- ✅ Filtrar y buscar incapacidades por múltiples criterios
- ✅ Generar reportes mensuales con estadísticas
- ✅ Exportar reportes a Excel
- ✅ Ver historial de cambios de cada incapacidad

### Para Administradores

- ✅ Gestionar usuarios del sistema (crear, editar, activar/desactivar)
- ✅ Asignar roles (Colaborador, Gestión Humana, Administrador)
- ✅ Ver estadísticas generales del sistema
- ✅ Acceso completo a todas las funcionalidades

## 📊 Casos de Uso Implementados

El sistema implementa los 22 casos de uso documentados:

### Módulo Autenticación (CU-01 a CU-02)

- CU-01: Iniciar Sesión
- CU-02: Cerrar Sesión

### Módulo Usuarios (CU-03 a CU-06)

- CU-03: Registrar Usuario
- CU-04: Listar Usuarios
- CU-05: Editar Usuario
- CU-06: Desactivar/Activar Usuario

### Módulo Incapacidades (CU-07 a CU-11)

- CU-07: Registrar Incapacidad
- CU-08: Consultar Mis Incapacidades
- CU-09: Listar Todas las Incapacidades
- CU-10: Actualizar Estado de Incapacidad
- CU-11: Ver Detalles de Incapacidad

### Módulo Documentos (CU-12 a CU-13)

- CU-12: Adjuntar Documentos
- CU-13: Descargar Documentos

### Módulo Reportes (CU-14 a CU-18)

- CU-14: Generar Reporte Mensual
- CU-18: Exportar Reportes a Excel

### Módulo Búsquedas (CU-19 a CU-20)

- CU-19: Buscar por Colaborador
- CU-20: Filtrar por Rango de Fechas

### Módulo Dashboard (CU-22)

- CU-22: Ver Dashboard Principal

## 🔒 Seguridad

- ✅ Contraseñas encriptadas con Werkzeug
- ✅ Protección CSRF en formularios
- ✅ Control de acceso basado en roles
- ✅ Validación de permisos en cada operación
- ✅ Validación de archivos (tipo y tamaño)
- ✅ Sesiones seguras con Flask-Login

## 🛠️ Tecnologías Utilizadas

- **Backend**: Flask 2.3.0 (Python)
- **Base de Datos**: SQLite 3
- **ORM**: SQLAlchemy
- **Autenticación**: Flask-Login
- **Formularios**: WTForms
- **Frontend**: HTML5, CSS3, JavaScript (Vanilla)
- **Exportación**: OpenPyXL (Excel), ReportLab (PDF)

## 📝 Validaciones Implementadas

### Formulario de Incapacidad

- Campos obligatorios no vacíos
- Fecha fin >= Fecha inicio
- Sin superposición de fechas con otras incapacidades del mismo colaborador
- Archivos: solo PDF, JPG, PNG
- Tamaño máximo por archivo: 5MB

### Formulario de Usuario

- Email con formato válido
- Documento único (sin duplicados)
- Email único (sin duplicados)
- Campos obligatorios completos

### Cambio de Estado

- Observaciones obligatorias al rechazar
- Confirmación antes de cambiar estado
- Registro en historial de cambios

## 🐛 Solución de Problemas Comunes

### Error: "No module named 'flask'"

```bash
# Asegúrate de tener el entorno virtual activado
venv\Scripts\activate  # Windows
source venv/bin/activate  # Linux/Mac

# Reinstala las dependencias
pip install -r requirements.txt
```

### Error: "Permission denied" en uploads

```bash
# Windows
icacls static\uploads /grant Everyone:F

# Linux/Mac
chmod 777 static/uploads
```

### La base de datos no se crea

```bash
# Elimina sigi.db si existe y vuelve a ejecutar
rm sigi.db  # Linux/Mac
del sigi.db  # Windows

python app.py
```



## 📄 Licencia

Proyecto académico - Universidad

---

**Versión**: 1.0.0  
**Fecha**: 2025  
**Estado**: Prototipo Funcional
