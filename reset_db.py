"""
Script para resetear la base de datos del sistema SIGI
Elimina la base de datos existente y crea una nueva con usuarios de prueba
"""

import os
import sys

def reset_database():
    """Eliminar base de datos y reiniciar"""
    
    # Ruta de la base de datos
    db_path = 'sigi.db'
    
    # Confirmar acción
    print("=" * 60)
    print("RESET DE BASE DE DATOS - SISTEMA SIGI")
    print("=" * 60)
    print("\n⚠️  ADVERTENCIA: Esta acción eliminará TODOS los datos.\n")
    
    respuesta = input("¿Está seguro que desea continuar? (sí/no): ").lower()
    
    if respuesta not in ['sí', 'si', 's', 'yes', 'y']:
        print("\n❌ Operación cancelada.")
        return
    
    # Eliminar base de datos si existe
    if os.path.exists(db_path):
        try:
            os.remove(db_path)
            print(f"\n✅ Base de datos '{db_path}' eliminada correctamente.")
        except Exception as e:
            print(f"\n❌ Error al eliminar la base de datos: {e}")
            return
    else:
        print(f"\n⚠️  No se encontró la base de datos '{db_path}'.")
    
    # Eliminar archivos subidos
    uploads_path = os.path.join('static', 'uploads')
    if os.path.exists(uploads_path):
        archivos = os.listdir(uploads_path)
        for archivo in archivos:
            if archivo != '.gitkeep':  # Mantener archivo .gitkeep si existe
                try:
                    os.remove(os.path.join(uploads_path, archivo))
                except Exception as e:
                    print(f"⚠️  Error al eliminar {archivo}: {e}")
        print(f"✅ Archivos de uploads limpiados.")
    
    # Importar y crear nueva base de datos
    print("\n🔄 Creando nueva base de datos...")
    
    try:
        from app import app, init_db
        with app.app_context():
            init_db()
        print("\n✅ Base de datos creada exitosamente con usuarios de prueba:")
        print("\n" + "=" * 60)
        print("USUARIOS DE PRUEBA CREADOS:")
        print("=" * 60)
        print("\n1. ADMINISTRADOR")
        print("   Documento: admin")
        print("   Contraseña: admin123")
        print("   Permisos: Gestión completa del sistema")
        
        print("\n2. GESTIÓN HUMANA")
        print("   Documento: 1234567890")
        print("   Contraseña: temp123")
        print("   Permisos: Gestionar incapacidades y reportes")
        
        print("\n3. COLABORADOR")
        print("   Documento: 9876543210")
        print("   Contraseña: temp123")
        print("   Permisos: Registrar y consultar incapacidades propias")
        
        print("\n" + "=" * 60)
        print("✅ Sistema listo para usar!")
        print("=" * 60)
        print("\n💡 Para iniciar el servidor ejecute: python app.py")
        print("🌐 Luego acceda a: http://localhost:5000\n")
        
    except Exception as e:
        print(f"\n❌ Error al crear la base de datos: {e}")
        print("💡 Asegúrese de tener todas las dependencias instaladas:")
        print("   pip install -r requirements.txt")


if __name__ == '__main__':
    reset_database()
