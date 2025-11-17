"""
Sistema de Gestión de Incapacidades (SIGI)
Archivo de Configuración
"""

import os

class Config:
    """Configuración general del sistema SIGI"""
    
    # Clave secreta para sesiones (cambiar en producción)
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'clave-secreta-desarrollo-sigi-2025'
    
    # Configuración de base de datos SQLite
    BASEDIR = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(BASEDIR, 'sigi.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configuración de archivos subidos
    UPLOAD_FOLDER = os.path.join(BASEDIR, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB máximo por archivo
    ALLOWED_EXTENSIONS = {'pdf', 'jpg', 'jpeg', 'png'}
    
    # Configuración de paginación
    ITEMS_PER_PAGE = 20
    
    @staticmethod
    def init_app(app):
        """Inicializar configuraciones adicionales"""
        # Crear carpeta de uploads si no existe
        os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)