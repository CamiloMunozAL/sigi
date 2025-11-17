# ESPECIFICACIONES DEL SISTEMA SIGI
## Sistema de Gestión de Incapacidades

---

## 🎯 OBJETIVO DEL SISTEMA

Digitalizar y optimizar el proceso de registro, seguimiento y gestión de incapacidades médicas y licencias de colaboradores, garantizando trazabilidad, control y generación de reportes.

---

## 👥 ROLES Y PERMISOS

### 1. Colaborador
- ✅ Registrar incapacidades propias
- ✅ Adjuntar documentos de soporte
- ✅ Consultar historial personal
- ✅ Ver detalles de incapacidades propias
- ✅ Descargar documentos propios
- ❌ NO puede ver incapacidades de otros
- ❌ NO puede cambiar estados

### 2. Gestión Humana
- ✅ Ver TODAS las incapacidades del sistema
- ✅ Cambiar estados de incapacidades
- ✅ Filtrar y buscar incapacidades
- ✅ Generar reportes mensuales
- ✅ Exportar reportes a Excel
- ✅ Ver historial de cambios
- ✅ Descargar documentos de cualquier incapacidad
- ❌ NO puede gestionar usuarios

### 3. Administrador
- ✅ Crear, editar y desactivar usuarios
- ✅ Asignar roles
- ✅ Ver todas las incapacidades
- ✅ Acceso completo al sistema
- ❌ NO puede desactivarse a sí mismo

---

## 📋 CASOS DE USO OBLIGATORIOS

### MÓDULO 1: AUTENTICACIÓN (2 CU)

#### CU-01: Iniciar Sesión
**Flujo:**
1. Usuario ingresa documento y contraseña
2. Sistema valida credenciales
3. Sistema verifica estado activo
4. Sistema crea sesión
5. Sistema redirige a dashboard según rol

**Validaciones:**
- ✅ Campos no vacíos
- ✅ Usuario existe en BD
- ✅ Contraseña correcta
- ✅ Estado = "Activo"

#### CU-02: Cerrar Sesión
**Flujo:**
1. Usuario hace clic en "Cerrar Sesión"
2. Sistema invalida sesión
3. Sistema elimina datos de sesión
4. Sistema redirige a login

---

### MÓDULO 2: GESTIÓN DE USUARIOS (4 CU)

#### CU-03: Registrar Usuario
**Datos obligatorios:**
- Nombre, Apellido, Documento, Email, Rol

**Validaciones:**
- ✅ Email formato válido
- ✅ Documento único
- ✅ Email único
- ✅ Contraseña inicial: "temp123"

#### CU-04: Listar Usuarios
**Funcionalidades:**
- Tabla con todos los usuarios
- Búsqueda por nombre/documento
- Mostrar: Nombre, Documento, Email, Rol, Estado

#### CU-05: Editar Usuario
**Campos editables:**
- Nombre, Apellido, Email, Rol
- ❌ Documento NO editable

**Validaciones:**
- ✅ Email no duplicado

#### CU-06: Desactivar/Activar Usuario
**Reglas:**
- ✅ Cambiar estado: Activo ↔ Inactivo
- ✅ Usuario inactivo NO puede iniciar sesión
- ❌ Administrador NO puede desactivarse a sí mismo

---

### MÓDULO 3: GESTIÓN DE INCAPACIDADES (5 CU)

#### CU-07: Registrar Incapacidad
**Datos obligatorios:**
- Tipo (dropdown: Enfermedad General, Accidente Laboral, Accidente de Tránsito, Licencia Maternidad, Licencia Paternidad)
- Fecha Inicio
- Fecha Fin
- Documentos (al menos 1)

**Validaciones:**
- ✅ Fecha Fin >= Fecha Inicio
- ✅ Sin superposición de fechas
- ✅ Archivos: PDF, JPG, PNG (máx 5MB c/u)
- ✅ Generar número único: INC-YYYYMMDD-XXX
- ✅ Estado inicial: "Pendiente"

**Cálculo automático:**
- Días totales = (Fecha Fin - Fecha Inicio) + 1

#### CU-08: Consultar Mis Incapacidades
**Funcionalidades:**
- Tabla con incapacidades del usuario
- Filtros: Tipo, Estado
- Ordenar por fecha (más reciente primero)
- Mostrar: N° Seguimiento, Tipo, Fechas, Días, Estado

#### CU-09: Listar Todas las Incapacidades
**Funcionalidades:**
- Tabla con TODAS las incapacidades
- Filtros: Colaborador, Tipo, Estado, Rango de fechas
- Búsqueda por nombre/documento
- Paginación: 20 por página
- Mostrar: N° Seguimiento, Colaborador, Documento, Tipo, Fechas, Días, Estado

#### CU-10: Actualizar Estado
**Estados permitidos:**
- Pendiente
- En Revisión
- Aceptada
- Rechazada
- Pagada

**Reglas:**
- ✅ Solo Gestión Humana puede cambiar
- ✅ Observaciones OBLIGATORIAS si estado = "Rechazada"
- ✅ Registrar cambio en historial

#### CU-11: Ver Detalles de Incapacidad
**Información mostrada:**
- Información General (N° Seguimiento, Estado, Fecha Registro)
- Datos del Colaborador (Nombre, Documento, Email)
- Datos de la Incapacidad (Tipo, Fechas, Días)
- Documentos Adjuntos (tabla con botón descargar)
- Historial de Cambios (tabla con todos los cambios)
- Formulario cambiar estado (solo para Gestión Humana)

---

### MÓDULO 4: GESTIÓN DE DOCUMENTOS (2 CU)

#### CU-12: Adjuntar Documentos
**Características:**
- Múltiples archivos simultáneos
- Formatos: PDF, JPG, JPEG, PNG
- Tamaño máximo: 5MB por archivo
- Validación en tiempo real
- Vista previa de archivos seleccionados

#### CU-13: Descargar Documentos
**Reglas:**
- ✅ Colaborador: solo documentos propios
- ✅ Gestión Humana: todos los documentos
- ✅ Validar que archivo existe en servidor
- ✅ Mantener nombre original

---

### MÓDULO 5: REPORTES (2 CU)

#### CU-14: Generar Reporte Mensual
**Parámetros:**
- Mes (1-12)
- Año (2020-2025)

**Estadísticas calculadas:**
- Total de incapacidades
- Días totales acumulados
- Colaboradores únicos afectados
- Distribución por tipo (cantidad y %)
- Distribución por estado (cantidad y %)
- Promedio días/incapacidad

**Visualización:**
- Tarjetas con indicadores principales
- Tablas con distribuciones
- Tabla detallada de incapacidades del mes

#### CU-18: Exportar Reportes
**Formatos:**
- ✅ Excel (.xlsx) con OpenPyXL
- Incluye: Todas las incapacidades con datos completos
- Nombre archivo: `reporte_incapacidades_YYYYMMDD.xlsx`

---

### MÓDULO 6: BÚSQUEDAS (2 CU)

#### CU-19: Buscar por Colaborador
**Funcionalidades:**
- Búsqueda por nombre o documento
- Filtrado en tiempo real
- Resaltar texto coincidente
- Contador de resultados

#### CU-20: Filtrar por Rango de Fechas
**Opciones rápidas:**
- Hoy
- Esta semana
- Este mes
- Últimos 3 meses
- Este año
- Personalizado

**Validaciones:**
- ✅ Fecha Fin >= Fecha Inicio

---

### MÓDULO 7: DASHBOARD (1 CU)

#### CU-22: Ver Dashboard Principal

**Dashboard Colaborador:**
- Total incapacidades registradas
- Incapacidades pendientes
- Tabla: Últimas 5 incapacidades
- Botones: Nueva Incapacidad, Ver Todas

**Dashboard Gestión Humana:**
- Incapacidades pendientes (destacado)
- Total del mes
- Días totales del mes
- Colaboradores con incapacidades activas
- Tabla: Últimas 10 incapacidades
- Botones: Gestionar, Reportes

**Dashboard Administrador:**
- Total usuarios
- Usuarios activos
- Total incapacidades sistema
- Tabla: Últimos 10 usuarios creados
- Botones: Gestionar Usuarios, Nuevo Usuario

---

## 🔐 VALIDACIONES CRÍTICAS

### Seguridad
- ✅ Contraseñas encriptadas (Werkzeug)
- ✅ Protección CSRF en formularios
- ✅ Control de acceso por rol en cada ruta
- ✅ Validación de permisos antes de mostrar datos

### Formularios
- ✅ Campos obligatorios no vacíos
- ✅ Formato email válido
- ✅ Fechas coherentes
- ✅ Sin duplicados (documento, email)
- ✅ Sin superposición de fechas

### Archivos
- ✅ Solo extensiones permitidas (PDF, JPG, JPEG, PNG)
- ✅ Tamaño máximo 5MB por archivo
- ✅ Validación en backend y frontend
- ✅ Nombres seguros con secure_filename()

### Base de Datos
- ✅ Integridad referencial (Foreign Keys)
- ✅ Cascada en eliminaciones
- ✅ Campos obligatorios (NOT NULL)
- ✅ Unicidad (documento, email, número_seguimiento)

---

## 📊 ENTIDADES Y RELACIONES

### Usuario
```
- id (PK)
- nombre, apellido, documento (UNIQUE), email (UNIQUE)
- password_hash
- rol (Colaborador | Gestión Humana | Administrador)
- estado (Activo | Inactivo)
- fecha_creacion
```

### Incapacidad
```
- id (PK)
- numero_seguimiento (UNIQUE)
- id_colaborador (FK → Usuario)
- tipo
- fecha_inicio, fecha_fin, dias_totales
- estado (Pendiente | En Revisión | Aceptada | Rechazada | Pagada)
- fecha_registro
```

### Documento
```
- id (PK)
- id_incapacidad (FK → Incapacidad)
- nombre_archivo, tipo_archivo, ruta, tamano
- fecha_carga
```

### HistorialCambio
```
- id (PK)
- id_incapacidad (FK → Incapacidad)
- id_usuario (FK → Usuario)
- campo_modificado, valor_anterior, valor_nuevo
- observaciones
- fecha_cambio
```

**Relaciones:**
- Usuario 1:N Incapacidad
- Incapacidad 1:N Documento
- Incapacidad 1:N HistorialCambio
- Usuario 1:N HistorialCambio

---

## 🎨 INTERFAZ DE USUARIO

### Elementos Obligatorios

**Navegación:**
- Logo/Nombre sistema
- Menú según rol
- Usuario actual visible
- Botón "Cerrar Sesión"

**Tablas:**
- Encabezados clickeables para ordenar
- Paginación (20 elementos)
- Acciones por fila
- Estados con colores (badges)

**Formularios:**
- Labels claros
- Placeholders informativos
- Mensajes de error en rojo
- Botones: Guardar, Cancelar

**Alertas:**
- Success (verde)
- Error (rojo)
- Warning (amarillo)
- Info (azul)
- Auto-cerrar después de 5 segundos

**Colores de Estados:**
- Pendiente: Amarillo
- En Revisión: Azul
- Aceptada: Verde
- Rechazada: Rojo
- Pagada: Verde oscuro
- Activo: Verde
- Inactivo: Rojo

---

## ✅ CHECKLIST DE CUMPLIMIENTO

### Funcionalidades Básicas
- [ ] Login con validación
- [ ] Logout funcional
- [ ] Dashboards personalizados por rol
- [ ] CRUD completo de usuarios
- [ ] Registro de incapacidades con validaciones
- [ ] Listado de incapacidades con filtros
- [ ] Cambio de estado con historial
- [ ] Subida de múltiples documentos
- [ ] Descarga de documentos
- [ ] Reporte mensual con estadísticas
- [ ] Exportación a Excel
- [ ] Búsquedas y filtros funcionales

### Validaciones
- [ ] Contraseñas encriptadas
- [ ] Control de acceso por rol
- [ ] Validación de archivos
- [ ] Sin superposición de fechas
- [ ] Campos obligatorios
- [ ] Emails únicos
- [ ] Documentos únicos

### Base de Datos
- [ ] 4 tablas creadas correctamente
- [ ] Relaciones FK establecidas
- [ ] Cascada en eliminaciones
- [ ] Índices en campos únicos

### Interfaz
- [ ] Responsive (mobile, tablet, desktop)
- [ ] Mensajes de éxito/error
- [ ] Confirmaciones antes de acciones críticas
- [ ] Indicadores visuales claros
- [ ] Navegación intuitiva

### Reportes
- [ ] Estadísticas calculadas correctamente
- [ ] Exportación Excel funcional
- [ ] Formato profesional

---

## 🚀 CRITERIOS DE ÉXITO

✅ **Sistema funciona sin errores**  
✅ **Los 3 roles tienen accesos diferenciados**  
✅ **22 casos de uso implementados**  
✅ **Todas las validaciones funcionan**  
✅ **Base de datos con integridad**  
✅ **Interfaz limpia y profesional**  
✅ **Código documentado**  
✅ **Reportes generan correctamente**  

---

## 📝 NOTAS IMPORTANTES

1. **Contraseña inicial:** Todos los usuarios nuevos tienen contraseña "temp123"
2. **Número de seguimiento:** Se genera automáticamente en formato INC-YYYYMMDD-XXX
3. **Eliminaciones:** No se eliminan registros, solo se desactivan (soft delete)
4. **Trazabilidad:** Todos los cambios de estado quedan registrados
5. **Archivos:** Se almacenan en `static/uploads/` con nombre único
6. **Base de datos:** SQLite para desarrollo (fácil de usar)
7. **Sin autenticación externa:** No requiere APIs de EPS/ARL (es simulado)

---

**Versión:** 1.0  
**Última actualización:** 2025  
**Estado:** Especificaciones Finales