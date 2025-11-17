from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, PasswordField, SelectField, DateField, TextAreaField, MultipleFileField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError
from models import Usuario

class LoginForm(FlaskForm):
    """Formulario de inicio de sesión"""
    documento = StringField('Documento', validators=[DataRequired(), Length(min=5, max=20)])
    password = PasswordField('Contraseña', validators=[DataRequired()])


class UsuarioForm(FlaskForm):
    """Formulario para crear/editar usuarios"""
    nombre = StringField('Nombre', validators=[DataRequired(), Length(max=100)])
    apellido = StringField('Apellido', validators=[DataRequired(), Length(max=100)])
    documento = StringField('Documento', validators=[DataRequired(), Length(min=5, max=20)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    rol = SelectField('Rol', choices=[
        ('Colaborador', 'Colaborador'),
        ('Gestión Humana', 'Gestión Humana'),
        ('Administrador', 'Administrador')
    ], validators=[DataRequired()])


class IncapacidadForm(FlaskForm):
    """Formulario para registrar incapacidades"""
    tipo = SelectField('Tipo de Incapacidad', choices=[
        ('Enfermedad General', 'Enfermedad General'),
        ('Accidente Laboral', 'Accidente Laboral'),
        ('Accidente de Tránsito', 'Accidente de Tránsito'),
        ('Licencia Maternidad', 'Licencia Maternidad'),
        ('Licencia Paternidad', 'Licencia Paternidad')
    ], validators=[DataRequired()])
    fecha_inicio = DateField('Fecha de Inicio', validators=[DataRequired()])
    fecha_fin = DateField('Fecha de Fin', validators=[DataRequired()])
    documentos = MultipleFileField('Documentos de Soporte', validators=[
        FileAllowed(['pdf', 'jpg', 'jpeg', 'png'], 'Solo se permiten archivos PDF, JPG o PNG')
    ])


class CambiarEstadoForm(FlaskForm):
    """Formulario para cambiar estado de incapacidad"""
    estado = SelectField('Estado', choices=[
        ('Pendiente', 'Pendiente'),
        ('En Revisión', 'En Revisión'),
        ('Aceptada', 'Aceptada'),
        ('Rechazada', 'Rechazada'),
        ('Pagada', 'Pagada')
    ], validators=[DataRequired()])
    observaciones = TextAreaField('Observaciones')