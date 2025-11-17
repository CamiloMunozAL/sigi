from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class Usuario(UserMixin, db.Model):
    """Modelo de Usuario del sistema"""
    __tablename__ = 'usuario'
    
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    apellido = db.Column(db.String(100), nullable=False)
    documento = db.Column(db.String(20), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    rol = db.Column(db.String(20), nullable=False)  # Colaborador, Gestión Humana, Administrador
    estado = db.Column(db.String(20), default='Activo')  # Activo, Inactivo
    fecha_creacion = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    incapacidades = db.relationship('Incapacidad', backref='colaborador', lazy='dynamic')
    
    def set_password(self, password):
        """Establece la contraseña encriptada"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verifica la contraseña"""
        return check_password_hash(self.password_hash, password)
    
    @property
    def nombre_completo(self):
        """Retorna el nombre completo"""
        return f"{self.nombre} {self.apellido}"
    
    def __repr__(self):
        return f'<Usuario {self.documento}>'


class Incapacidad(db.Model):
    """Modelo de Incapacidad médica"""
    __tablename__ = 'incapacidad'
    
    id = db.Column(db.Integer, primary_key=True)
    numero_seguimiento = db.Column(db.String(50), unique=True, nullable=False)
    id_colaborador = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    tipo = db.Column(db.String(50), nullable=False)  # Enfermedad General, Accidente Laboral, etc.
    fecha_inicio = db.Column(db.Date, nullable=False)
    fecha_fin = db.Column(db.Date, nullable=False)
    dias_totales = db.Column(db.Integer, nullable=False)
    estado = db.Column(db.String(20), default='Pendiente')  # Pendiente, En Revisión, Aceptada, Rechazada, Pagada
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relaciones
    documentos = db.relationship('Documento', backref='incapacidad', lazy='dynamic', cascade='all, delete-orphan')
    historial = db.relationship('HistorialCambio', backref='incapacidad', lazy='dynamic', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<Incapacidad {self.numero_seguimiento}>'


class Documento(db.Model):
    """Modelo de Documento adjunto"""
    __tablename__ = 'documento'
    
    id = db.Column(db.Integer, primary_key=True)
    id_incapacidad = db.Column(db.Integer, db.ForeignKey('incapacidad.id'), nullable=False)
    nombre_archivo = db.Column(db.String(200), nullable=False)
    tipo_archivo = db.Column(db.String(10), nullable=False)
    ruta = db.Column(db.String(300), nullable=False)
    tamano = db.Column(db.Integer, nullable=False)  # En bytes
    fecha_carga = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Documento {self.nombre_archivo}>'


class HistorialCambio(db.Model):
    """Modelo de Historial de cambios"""
    __tablename__ = 'historial_cambio'
    
    id = db.Column(db.Integer, primary_key=True)
    id_incapacidad = db.Column(db.Integer, db.ForeignKey('incapacidad.id'), nullable=False)
    id_usuario = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    campo_modificado = db.Column(db.String(50), nullable=False)
    valor_anterior = db.Column(db.String(100))
    valor_nuevo = db.Column(db.String(100), nullable=False)
    observaciones = db.Column(db.Text)
    fecha_cambio = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relación con usuario
    usuario = db.relationship('Usuario', backref='cambios_realizados')
    
    def __repr__(self):
        return f'<HistorialCambio {self.campo_modificado}>'