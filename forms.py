from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, PasswordField, SelectField, DateField, TextAreaField, MultipleFileField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Regexp
from models import Usuario
from datetime import datetime

class LoginForm(FlaskForm):
    """Formulario de inicio de sesión - CU-01"""
    documento = StringField('Documento', validators=[
        DataRequired(message='El documento es obligatorio'),
        Length(min=5, max=20, message='El documento debe tener entre 5 y 20 caracteres')
    ])
    password = PasswordField('Contraseña', validators=[
        DataRequired(message='La contraseña es obligatoria')
    ])


class UsuarioForm(FlaskForm):
    """Formulario para crear/editar usuarios - CU-03, CU-05"""
    nombre = StringField('Nombre', validators=[
        DataRequired(message='El nombre es obligatorio'),
        Length(min=2, max=100, message='El nombre debe tener entre 2 y 100 caracteres'),
        Regexp(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$', message='El nombre solo puede contener letras')
    ])
    apellido = StringField('Apellido', validators=[
        DataRequired(message='El apellido es obligatorio'),
        Length(min=2, max=100, message='El apellido debe tener entre 2 y 100 caracteres'),
        Regexp(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s]+$', message='El apellido solo puede contener letras')
    ])
    documento = StringField('Documento', validators=[
        DataRequired(message='El documento es obligatorio'),
        Length(min=5, max=20, message='El documento debe tener entre 5 y 20 caracteres'),
        Regexp(r'^[0-9]+$', message='El documento solo puede contener números')
    ])
    email = StringField('Email', validators=[
        DataRequired(message='El email es obligatorio'),
        Email(message='Ingrese un email válido'),
        Length(max=120, message='El email es demasiado largo')
    ])
    rol = SelectField('Rol', choices=[
        ('Colaborador', 'Colaborador'),
        ('Gestión Humana', 'Gestión Humana'),
        ('Administrador', 'Administrador')
    ], validators=[DataRequired(message='Debe seleccionar un rol')])
    
    # Campos de contraseña (solo para crear usuario nuevo)
    password = PasswordField('Contraseña', validators=[
        Length(min=6, message='La contraseña debe tener al menos 6 caracteres')
    ])
    confirm_password = PasswordField('Confirmar Contraseña', validators=[
        EqualTo('password', message='Las contraseñas deben coincidir')
    ])


class IncapacidadForm(FlaskForm):
    """Formulario para registrar incapacidades - CU-07"""
    tipo = SelectField('Tipo de Incapacidad', choices=[
        ('', 'Seleccione un tipo...'),
        ('Enfermedad General', 'Enfermedad General'),
        ('Accidente Laboral', 'Accidente Laboral'),
        ('Accidente de Tránsito', 'Accidente de Tránsito'),
        ('Licencia Maternidad', 'Licencia Maternidad'),
        ('Licencia Paternidad', 'Licencia Paternidad')
    ], validators=[DataRequired(message='Debe seleccionar un tipo de incapacidad')])
    
    fecha_inicio = DateField('Fecha de Inicio', 
        format='%Y-%m-%d',
        validators=[DataRequired(message='La fecha de inicio es obligatoria')])
    
    fecha_fin = DateField('Fecha de Fin', 
        format='%Y-%m-%d',
        validators=[DataRequired(message='La fecha de fin es obligatoria')])
    
    documentos = MultipleFileField('Documentos de Soporte', validators=[
        FileAllowed(['pdf', 'jpg', 'jpeg', 'png'], 'Solo se permiten archivos PDF, JPG, JPEG o PNG')
    ])
    
    def validate_fecha_fin(self, field):
        """Validar que fecha_fin >= fecha_inicio"""
        if self.fecha_inicio.data and field.data:
            if field.data < self.fecha_inicio.data:
                raise ValidationError('La fecha de fin no puede ser anterior a la fecha de inicio')
    
    def validate_documentos(self, field):
        """Validar que se adjunte al menos un documento"""
        if not field.data or len(field.data) == 0:
            raise ValidationError('Debe adjuntar al menos un documento de soporte')


class CambiarEstadoForm(FlaskForm):
    """Formulario para cambiar estado de incapacidad - CU-10"""
    estado = SelectField('Estado', choices=[
        ('Pendiente', 'Pendiente'),
        ('En Revisión', 'En Revisión'),
        ('Aceptada', 'Aceptada'),
        ('Rechazada', 'Rechazada'),
        ('Pagada', 'Pagada')
    ], validators=[DataRequired(message='Debe seleccionar un estado')])
    
    observaciones = TextAreaField('Observaciones', validators=[
        Length(max=500, message='Las observaciones no pueden exceder 500 caracteres')
    ])
    
    def validate_observaciones(self, field):
        """Validar que las observaciones sean obligatorias si el estado es Rechazada"""
        if self.estado.data == 'Rechazada' and not field.data:
            raise ValidationError('Las observaciones son obligatorias al rechazar una incapacidad')


class CambiarPasswordForm(FlaskForm):
    """Formulario para cambiar contraseña de usuario"""
    nueva_password = PasswordField('Nueva Contraseña', validators=[
        DataRequired(message='La contraseña es obligatoria'),
        Length(min=6, message='La contraseña debe tener al menos 6 caracteres')
    ])
    confirmar_password = PasswordField('Confirmar Contraseña', validators=[
        DataRequired(message='Debe confirmar la contraseña'),
        EqualTo('nueva_password', message='Las contraseñas deben coincidir')
    ])