import os
from datetime import datetime, timedelta
from functools import wraps
from flask import Flask, render_template, redirect, url_for, flash, request, send_file, abort
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from werkzeug.utils import secure_filename
from sqlalchemy import or_, and_, func
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io

from config import Config
from models import db, Usuario, Incapacidad, Documento, HistorialCambio
from forms import LoginForm, UsuarioForm, IncapacidadForm, CambiarEstadoForm, CambiarPasswordForm

# Crear aplicación Flask
app = Flask(__name__)
app.config.from_object(Config)
Config.init_app(app)

# Inicializar extensiones
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Por favor inicie sesión para acceder.'

@login_manager.user_loader
def load_user(user_id):
    """Cargar usuario por ID"""
    return Usuario.query.get(int(user_id))


# ==================== DECORADORES DE PERMISOS ====================

def rol_requerido(*roles):
    """Decorador para requerir roles específicos"""
    def decorador(f):
        @wraps(f)
        def funcion_decorada(*args, **kwargs):
            if not current_user.is_authenticated:
                flash('Debe iniciar sesión para acceder', 'error')
                return redirect(url_for('login'))
            
            if current_user.rol not in roles:
                flash('No tiene permisos para acceder a esta sección', 'error')
                return redirect(url_for('dashboard'))
            
            return f(*args, **kwargs)
        return funcion_decorada
    return decorador


def administrador_requerido(f):
    """Decorador específico para administrador"""
    @wraps(f)
    def funcion_decorada(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Debe iniciar sesión para acceder', 'error')
            return redirect(url_for('login'))
        
        if current_user.rol != 'Administrador':
            flash('Solo los administradores pueden acceder a esta sección', 'error')
            return redirect(url_for('dashboard'))
        
        return f(*args, **kwargs)
    return funcion_decorada


def gestion_humana_requerido(f):
    """Decorador específico para gestión humana"""
    @wraps(f)
    def funcion_decorada(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Debe iniciar sesión para acceder', 'error')
            return redirect(url_for('login'))
        
        if current_user.rol != 'Gestión Humana':
            flash('Solo Gestión Humana puede acceder a esta sección', 'error')
            return redirect(url_for('dashboard'))
        
        return f(*args, **kwargs)
    return funcion_decorada


def colaborador_requerido(f):
    """Decorador específico para colaborador"""
    @wraps(f)
    def funcion_decorada(*args, **kwargs):
        if not current_user.is_authenticated:
            flash('Debe iniciar sesión para acceder', 'error')
            return redirect(url_for('login'))
        
        if current_user.rol != 'Colaborador':
            flash('Solo los colaboradores pueden acceder a esta sección', 'error')
            return redirect(url_for('dashboard'))
        
        return f(*args, **kwargs)
    return funcion_decorada


# ==================== UTILIDADES ====================

def allowed_file(filename):
    """Verificar si el archivo tiene una extensión permitida"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']


def validar_tamano_archivo(archivo):
    """Validar que el archivo no exceda el tamaño máximo"""
    archivo.seek(0, os.SEEK_END)
    size = archivo.tell()
    archivo.seek(0)
    return size <= app.config['MAX_CONTENT_LENGTH']


def generar_numero_seguimiento():
    """Generar número único de seguimiento formato INC-YYYYMMDD-XXX"""
    fecha_hoy = datetime.now().strftime('%Y%m%d')
    
    # Contar incapacidades del día
    count = Incapacidad.query.filter(
        Incapacidad.numero_seguimiento.like(f'INC-{fecha_hoy}-%')
    ).count()
    
    return f'INC-{fecha_hoy}-{(count + 1):03d}'


def registrar_cambio(incapacidad_id, campo, valor_anterior, valor_nuevo, observaciones=None):
    """Registrar cambio en el historial"""
    cambio = HistorialCambio(
        id_incapacidad=incapacidad_id,
        id_usuario=current_user.id,
        campo_modificado=campo,
        valor_anterior=valor_anterior,
        valor_nuevo=valor_nuevo,
        observaciones=observaciones
    )
    db.session.add(cambio)


# ==================== RUTAS DE AUTENTICACIÓN ====================

@app.route('/')
def index():
    """Página de inicio - redirige al login o dashboard"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    """CU-01: Iniciar Sesión"""
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        # Buscar usuario por documento
        usuario = Usuario.query.filter_by(documento=form.documento.data).first()
        
        # Validar credenciales
        if usuario is None or not usuario.check_password(form.password.data):
            flash('Documento o contraseña incorrectos', 'error')
            return redirect(url_for('login'))
        
        # Verificar que esté activo
        if usuario.estado != 'Activo':
            flash('Su cuenta está inactiva. Contacte al administrador.', 'error')
            return redirect(url_for('login'))
        
        # Iniciar sesión
        login_user(usuario)
        flash(f'Bienvenido, {usuario.nombre_completo}!', 'success')
        return redirect(url_for('dashboard'))
    
    return render_template('login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    """CU-02: Cerrar Sesión"""
    logout_user()
    flash('Sesión cerrada exitosamente', 'success')
    return redirect(url_for('login'))


# ==================== DASHBOARD ====================

@app.route('/dashboard')
@login_required
def dashboard():
    """CU-22: Ver Dashboard Principal"""
    if current_user.rol == 'Colaborador':
        # Dashboard para colaborador
        incapacidades = Incapacidad.query.filter_by(
            id_colaborador=current_user.id
        ).order_by(Incapacidad.fecha_registro.desc()).limit(5).all()
        
        pendientes = Incapacidad.query.filter_by(
            id_colaborador=current_user.id,
            estado='Pendiente'
        ).count()
        
        return render_template('dashboard_colaborador.html',
                             incapacidades=incapacidades,
                             pendientes=pendientes)
    
    elif current_user.rol == 'Gestión Humana':
        # Dashboard para gestión humana
        pendientes = Incapacidad.query.filter_by(estado='Pendiente').count()
        mes_actual = Incapacidad.query.filter(
            func.strftime('%Y-%m', Incapacidad.fecha_registro) == datetime.now().strftime('%Y-%m')
        ).count()
        
        ultimas = Incapacidad.query.order_by(
            Incapacidad.fecha_registro.desc()
        ).limit(10).all()
        
        # Calcular días del mes
        dias_mes = db.session.query(
            func.sum(Incapacidad.dias_totales)
        ).filter(
            func.strftime('%Y-%m', Incapacidad.fecha_registro) == datetime.now().strftime('%Y-%m')
        ).scalar() or 0
        
        return render_template('dashboard_gestion.html',
                             pendientes=pendientes,
                             mes_actual=mes_actual,
                             dias_mes=dias_mes,
                             ultimas=ultimas)
    
    else:  # Administrador
        total_usuarios = Usuario.query.count()
        usuarios_activos = Usuario.query.filter_by(estado='Activo').count()
        total_incapacidades = Incapacidad.query.count()
        
        usuarios_recientes = Usuario.query.order_by(
            Usuario.fecha_creacion.desc()
        ).limit(10).all()
        
        return render_template('dashboard_admin.html',
                             total_usuarios=total_usuarios,
                             usuarios_activos=usuarios_activos,
                             total_incapacidades=total_incapacidades,
                             usuarios_recientes=usuarios_recientes)


# ==================== GESTIÓN DE USUARIOS ====================

@app.route('/usuarios')
@login_required
@administrador_requerido
def usuarios():
    """CU-04: Listar Usuarios"""
    
    # Filtros
    busqueda = request.args.get('busqueda', '')
    
    query = Usuario.query
    
    if busqueda:
        query = query.filter(
            or_(
                Usuario.nombre.ilike(f'%{busqueda}%'),
                Usuario.apellido.ilike(f'%{busqueda}%'),
                Usuario.documento.ilike(f'%{busqueda}%')
            )
        )
    
    usuarios = query.order_by(Usuario.fecha_creacion.desc()).all()
    
    return render_template('usuarios.html', usuarios=usuarios, busqueda=busqueda)


@app.route('/usuarios/nuevo', methods=['GET', 'POST'])
@login_required
@administrador_requerido
def usuario_nuevo():
    """CU-03: Registrar Usuario"""
    
    form = UsuarioForm()
    
    if form.validate_on_submit():
        # Verificar documento duplicado
        if Usuario.query.filter_by(documento=form.documento.data).first():
            flash('Ya existe un usuario con este documento', 'error')
            return render_template('usuario_form.html', form=form, titulo='Nuevo Usuario')
        
        # Verificar email duplicado
        if Usuario.query.filter_by(email=form.email.data).first():
            flash('Ya existe un usuario con este email', 'error')
            return render_template('usuario_form.html', form=form, titulo='Nuevo Usuario')
        
        # Validar contraseña
        if not form.password.data:
            flash('Debe ingresar una contraseña para el nuevo usuario', 'error')
            return render_template('usuario_form.html', form=form, titulo='Nuevo Usuario')
        
        # Crear usuario
        usuario = Usuario(
            nombre=form.nombre.data,
            apellido=form.apellido.data,
            documento=form.documento.data,
            email=form.email.data,
            rol=form.rol.data,
            estado='Activo'
        )
        usuario.set_password(form.password.data)  # Contraseña asignada por el admin
        
        db.session.add(usuario)
        db.session.commit()
        
        flash(f'Usuario creado exitosamente.', 'success')
        return redirect(url_for('usuarios'))
    
    return render_template('usuario_form.html', form=form, titulo='Nuevo Usuario')


@app.route('/usuarios/<int:id>/editar', methods=['GET', 'POST'])
@login_required
@administrador_requerido
def usuario_editar(id):
    """CU-05: Editar Usuario"""
    
    usuario = Usuario.query.get_or_404(id)
    form = UsuarioForm(obj=usuario)
    
    if form.validate_on_submit():
        # Verificar email duplicado (excepto el actual)
        email_existente = Usuario.query.filter(
            Usuario.email == form.email.data,
            Usuario.id != id
        ).first()
        
        if email_existente:
            flash('Este email ya está en uso', 'error')
            return render_template('usuario_form.html', form=form, titulo='Editar Usuario', usuario=usuario)
        
        # Actualizar datos
        usuario.nombre = form.nombre.data
        usuario.apellido = form.apellido.data
        usuario.email = form.email.data
        usuario.rol = form.rol.data
        
        db.session.commit()
        flash('Usuario actualizado exitosamente', 'success')
        return redirect(url_for('usuarios'))
    
    return render_template('usuario_form.html', form=form, titulo='Editar Usuario', usuario=usuario)


@app.route('/usuarios/<int:id>/toggle')
@login_required
@administrador_requerido
def usuario_toggle(id):
    """CU-06: Desactivar/Activar Usuario"""
    
    # No puede desactivarse a sí mismo
    if id == current_user.id:
        flash('No puede desactivar su propia cuenta', 'error')
        return redirect(url_for('usuarios'))
    
    usuario = Usuario.query.get_or_404(id)
    
    # Cambiar estado
    if usuario.estado == 'Activo':
        usuario.estado = 'Inactivo'
        flash(f'Usuario {usuario.nombre_completo} desactivado exitosamente', 'success')
    else:
        usuario.estado = 'Activo'
        flash(f'Usuario {usuario.nombre_completo} activado exitosamente', 'success')
    
    db.session.commit()
    return redirect(url_for('usuarios'))


@app.route('/usuarios/<int:id>/eliminar', methods=['POST'])
@login_required
@administrador_requerido
def usuario_eliminar(id):
    """Eliminar Usuario"""
    
    # No puede eliminarse a sí mismo
    if id == current_user.id:
        flash('No puede eliminar su propia cuenta', 'error')
        return redirect(url_for('usuarios'))
    
    usuario = Usuario.query.get_or_404(id)
    
    # Verificar si tiene incapacidades registradas
    if usuario.incapacidades.count() > 0:
        flash(f'No se puede eliminar el usuario {usuario.nombre_completo} porque tiene incapacidades registradas', 'error')
        return redirect(url_for('usuarios'))
    
    nombre_completo = usuario.nombre_completo
    db.session.delete(usuario)
    db.session.commit()
    
    flash(f'Usuario {nombre_completo} eliminado exitosamente', 'success')
    return redirect(url_for('usuarios'))


@app.route('/usuarios/<int:id>/cambiar-password', methods=['GET', 'POST'])
@login_required
@administrador_requerido
def usuario_cambiar_password(id):
    """Cambiar Contraseña de Usuario"""
    
    usuario = Usuario.query.get_or_404(id)
    form = CambiarPasswordForm()
    
    if form.validate_on_submit():
        usuario.set_password(form.nueva_password.data)
        db.session.commit()
        flash(f'Contraseña de {usuario.nombre_completo} actualizada exitosamente', 'success')
        return redirect(url_for('usuarios'))
    
    return render_template('cambiar_password.html', form=form, usuario=usuario)


# ==================== GESTIÓN DE INCAPACIDADES ====================

@app.route('/incapacidades/nueva', methods=['GET', 'POST'])
@login_required
@colaborador_requerido
def incapacidad_nueva():
    """CU-07: Registrar Incapacidad"""
    
    form = IncapacidadForm()
    
    if form.validate_on_submit():
        # Validar fechas
        if form.fecha_fin.data < form.fecha_inicio.data:
            flash('La fecha de fin no puede ser anterior a la fecha de inicio', 'error')
            return render_template('registrar_incapacidad.html', form=form)
        
        # Calcular días
        dias = (form.fecha_fin.data - form.fecha_inicio.data).days + 1
        
        # Verificar superposición
        superposicion = Incapacidad.query.filter(
            Incapacidad.id_colaborador == current_user.id,
            or_(
                and_(
                    Incapacidad.fecha_inicio <= form.fecha_inicio.data,
                    Incapacidad.fecha_fin >= form.fecha_inicio.data
                ),
                and_(
                    Incapacidad.fecha_inicio <= form.fecha_fin.data,
                    Incapacidad.fecha_fin >= form.fecha_fin.data
                )
            )
        ).first()
        
        if superposicion:
            flash(f'Ya tiene una incapacidad registrada del {superposicion.fecha_inicio} al {superposicion.fecha_fin}', 'error')
            return render_template('registrar_incapacidad.html', form=form)
        
        # Crear incapacidad
        incapacidad = Incapacidad(
            numero_seguimiento=generar_numero_seguimiento(),
            id_colaborador=current_user.id,
            tipo=form.tipo.data,
            fecha_inicio=form.fecha_inicio.data,
            fecha_fin=form.fecha_fin.data,
            dias_totales=dias,
            estado='Pendiente'
        )
        
        db.session.add(incapacidad)
        db.session.flush()  # Para obtener el ID
        
        # Guardar documentos con validación estricta
        archivos_guardados = 0
        if form.documentos.data:
            for archivo in form.documentos.data:
                if archivo and archivo.filename:
                    # Validar extensión
                    if not allowed_file(archivo.filename):
                        flash(f'El archivo {archivo.filename} no tiene una extensión permitida', 'warning')
                        continue
                    
                    # Validar tamaño
                    if not validar_tamano_archivo(archivo):
                        flash(f'El archivo {archivo.filename} excede el tamaño máximo de 5MB', 'warning')
                        continue
                    
                    try:
                        filename = secure_filename(archivo.filename)
                        # Agregar timestamp para evitar duplicados
                        nombre_unico = f"{incapacidad.id}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{filename}"
                        ruta = os.path.join(app.config['UPLOAD_FOLDER'], nombre_unico)
                        archivo.save(ruta)
                        
                        # Crear registro de documento
                        documento = Documento(
                            id_incapacidad=incapacidad.id,
                            nombre_archivo=filename,
                            tipo_archivo=filename.rsplit('.', 1)[1].lower(),
                            ruta=ruta,
                            tamano=os.path.getsize(ruta)
                        )
                        db.session.add(documento)
                        archivos_guardados += 1
                    except Exception as e:
                        flash(f'Error al guardar el archivo {archivo.filename}: {str(e)}', 'error')
                        continue
        
        # Verificar que se haya guardado al menos un documento
        if archivos_guardados == 0:
            db.session.rollback()
            flash('Debe adjuntar al menos un documento válido', 'error')
            return render_template('registrar_incapacidad.html', form=form)
        
        db.session.commit()
        
        flash(f'Incapacidad registrada exitosamente. Número de seguimiento: {incapacidad.numero_seguimiento}', 'success')
        return redirect(url_for('mis_incapacidades'))
    
    return render_template('registrar_incapacidad.html', form=form)


@app.route('/mis-incapacidades')
@login_required
@colaborador_requerido
def mis_incapacidades():
    """CU-08: Consultar Mis Incapacidades"""
    
    # Filtros
    tipo = request.args.get('tipo', '')
    estado = request.args.get('estado', '')
    
    query = Incapacidad.query.filter_by(id_colaborador=current_user.id)
    
    if tipo:
        query = query.filter_by(tipo=tipo)
    if estado:
        query = query.filter_by(estado=estado)
    
    incapacidades = query.order_by(Incapacidad.fecha_registro.desc()).all()
    
    return render_template('mis_incapacidades.html', 
                         incapacidades=incapacidades,
                         tipo_filtro=tipo,
                         estado_filtro=estado)


@app.route('/gestionar-incapacidades')
@login_required
@rol_requerido('Gestión Humana', 'Administrador')
def gestionar_incapacidades():
    """CU-09: Listar Todas las Incapacidades"""
    
    # Filtros
    busqueda = request.args.get('busqueda', '')
    tipo = request.args.get('tipo', '')
    estado = request.args.get('estado', '')
    
    query = Incapacidad.query.join(Usuario)
    
    if busqueda:
        query = query.filter(
            or_(
                Usuario.nombre.ilike(f'%{busqueda}%'),
                Usuario.apellido.ilike(f'%{busqueda}%'),
                Usuario.documento.ilike(f'%{busqueda}%')
            )
        )
    if tipo:
        query = query.filter(Incapacidad.tipo == tipo)
    if estado:
        query = query.filter(Incapacidad.estado == estado)
    
    incapacidades = query.order_by(Incapacidad.fecha_registro.desc()).all()
    
    return render_template('gestionar_incapacidades.html',
                         incapacidades=incapacidades,
                         busqueda=busqueda,
                         tipo_filtro=tipo,
                         estado_filtro=estado)


@app.route('/incapacidades/<int:id>')
@login_required
def incapacidad_detalle(id):
    """CU-11: Ver Detalles de Incapacidad"""
    incapacidad = Incapacidad.query.get_or_404(id)
    
    # Validar permisos
    if current_user.rol == 'Colaborador' and incapacidad.id_colaborador != current_user.id:
        flash('No tiene permisos para ver esta incapacidad', 'error')
        return redirect(url_for('dashboard'))
    
    # Obtener documentos e historial
    documentos = incapacidad.documentos.all()
    historial = incapacidad.historial.order_by(HistorialCambio.fecha_cambio.desc()).all()
    
    form = CambiarEstadoForm()
    
    return render_template('detalle_incapacidad.html',
                         incapacidad=incapacidad,
                         documentos=documentos,
                         historial=historial,
                         form=form)


@app.route('/incapacidades/<int:id>/cambiar-estado', methods=['POST'])
@login_required
@gestion_humana_requerido
def incapacidad_cambiar_estado(id):
    """CU-10: Actualizar Estado de Incapacidad"""
    
    incapacidad = Incapacidad.query.get_or_404(id)
    form = CambiarEstadoForm()
    
    if form.validate_on_submit():
        nuevo_estado = form.estado.data
        observaciones = form.observaciones.data
        
        # Validar observaciones si es rechazada
        if nuevo_estado == 'Rechazada' and not observaciones:
            flash('Las observaciones son obligatorias al rechazar una incapacidad', 'error')
            return redirect(url_for('incapacidad_detalle', id=id))
        
        # Registrar cambio
        registrar_cambio(
            incapacidad.id,
            'estado',
            incapacidad.estado,
            nuevo_estado,
            observaciones
        )
        
        # Actualizar estado
        incapacidad.estado = nuevo_estado
        db.session.commit()
        
        flash('Estado actualizado exitosamente', 'success')
    
    return redirect(url_for('incapacidad_detalle', id=id))


@app.route('/documentos/<int:id>/descargar')
@login_required
def documento_descargar(id):
    """CU-13: Descargar Documentos"""
    documento = Documento.query.get_or_404(id)
    incapacidad = documento.incapacidad
    
    # Validar permisos
    if current_user.rol == 'Colaborador' and incapacidad.id_colaborador != current_user.id:
        flash('No tiene permisos para descargar este documento', 'error')
        abort(403)
    
    # Verificar que el archivo exista
    if not os.path.exists(documento.ruta):
        flash('El archivo no está disponible. Contacte al administrador', 'error')
        return redirect(url_for('incapacidad_detalle', id=incapacidad.id))
    
    try:
        return send_file(documento.ruta, as_attachment=True, download_name=documento.nombre_archivo)
    except Exception as e:
        flash(f'Error al descargar el archivo: {str(e)}', 'error')
        return redirect(url_for('incapacidad_detalle', id=incapacidad.id))


# ==================== REPORTES ====================

@app.route('/reportes')
@login_required
@gestion_humana_requerido
def reportes():
    """Página principal de reportes"""
    return render_template('reportes.html')


@app.route('/reportes/mensual')
@login_required
@gestion_humana_requerido
def reporte_mensual():
    """CU-14: Generar Reporte Mensual"""
    
    mes = request.args.get('mes', datetime.now().month)
    anio = request.args.get('anio', datetime.now().year)
    
    # Consultar incapacidades del mes
    incapacidades = Incapacidad.query.filter(
        func.strftime('%Y', Incapacidad.fecha_inicio) == str(anio),
        func.strftime('%m', Incapacidad.fecha_inicio) == str(mes).zfill(2)
    ).all()
    
    # Calcular estadísticas
    total = len(incapacidades)
    dias_totales = sum(i.dias_totales for i in incapacidades)
    colaboradores_unicos = len(set(i.id_colaborador for i in incapacidades))
    
    # Por tipo
    por_tipo = {}
    for inc in incapacidades:
        por_tipo[inc.tipo] = por_tipo.get(inc.tipo, 0) + 1
    
    # Por estado
    por_estado = {}
    for inc in incapacidades:
        por_estado[inc.estado] = por_estado.get(inc.estado, 0) + 1
    
    promedio = dias_totales / total if total > 0 else 0
    
    return render_template('reporte_mensual.html',
                         mes=mes,
                         anio=anio,
                         total=total,
                         dias_totales=dias_totales,
                         colaboradores_unicos=colaboradores_unicos,
                         promedio=promedio,
                         por_tipo=por_tipo,
                         por_estado=por_estado,
                         incapacidades=incapacidades)


@app.route('/reportes/exportar-excel')
@login_required
@gestion_humana_requerido
def exportar_excel():
    """CU-18: Exportar Reportes a Excel con formato profesional"""
    # Crear libro Excel
    wb = Workbook()
    ws = wb.active
    ws.title = "Incapacidades"
    
    # Estilo para encabezados
    header_fill = PatternFill(start_color="2C3E50", end_color="2C3E50", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=12)
    center_alignment = Alignment(horizontal="center", vertical="center")
    
    # Encabezados
    headers = ['N° Seguimiento', 'Colaborador', 'Documento', 'Tipo', 
               'Fecha Inicio', 'Fecha Fin', 'Días', 'Estado', 'Fecha Registro']
    ws.append(headers)
    
    # Aplicar estilo a encabezados
    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = center_alignment
    
    # Datos
    incapacidades = Incapacidad.query.join(Usuario).order_by(Incapacidad.fecha_registro.desc()).all()
    for inc in incapacidades:
        ws.append([
            inc.numero_seguimiento,
            inc.colaborador.nombre_completo,
            inc.colaborador.documento,
            inc.tipo,
            inc.fecha_inicio.strftime('%d/%m/%Y'),
            inc.fecha_fin.strftime('%d/%m/%Y'),
            inc.dias_totales,
            inc.estado,
            inc.fecha_registro.strftime('%d/%m/%Y %H:%M')
        ])
    
    # Ajustar ancho de columnas
    column_widths = [18, 25, 15, 25, 15, 15, 10, 15, 20]
    for i, width in enumerate(column_widths, 1):
        ws.column_dimensions[chr(64 + i)].width = width
    
    # Guardar en memoria
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    
    return send_file(
        output,
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'reporte_incapacidades_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
    )


# ==================== MANEJO DE ERRORES ====================

@app.errorhandler(404)
def error_404(error):
    """Página no encontrada"""
    return render_template('errors/404.html'), 404


@app.errorhandler(403)
def error_403(error):
    """Acceso prohibido"""
    return render_template('errors/403.html'), 403


@app.errorhandler(500)
def error_500(error):
    """Error interno del servidor"""
    db.session.rollback()
    return render_template('errors/500.html'), 500


@app.errorhandler(413)
def error_413(error):
    """Archivo demasiado grande"""
    flash('El archivo excede el tamaño máximo permitido de 5MB', 'error')
    return redirect(request.referrer or url_for('dashboard'))


# ==================== INICIALIZACIÓN ====================

def init_db():
    """Inicializar base de datos con datos de prueba"""
    with app.app_context():
        db.create_all()
        
        # Crear usuario administrador por defecto si no existe
        if not Usuario.query.filter_by(documento='admin').first():
            admin = Usuario(
                nombre='Administrador',
                apellido='Sistema',
                documento='admin',
                email='admin@sigi.com',
                rol='Administrador',
                estado='Activo'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            
            # Crear usuario de Gestión Humana
            gestion = Usuario(
                nombre='María',
                apellido='González',
                documento='1234567890',
                email='gestion@sigi.com',
                rol='Gestión Humana',
                estado='Activo'
            )
            gestion.set_password('temp123')
            db.session.add(gestion)
            
            # Crear colaborador de prueba
            colaborador = Usuario(
                nombre='Juan',
                apellido='Pérez',
                documento='9876543210',
                email='colaborador@sigi.com',
                rol='Colaborador',
                estado='Activo'
            )
            colaborador.set_password('temp123')
            db.session.add(colaborador)
            
            db.session.commit()
            print('Base de datos inicializada con usuarios de prueba')


if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)