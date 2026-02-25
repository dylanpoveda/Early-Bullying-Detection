"""
Script para configurar y probar la conexión con DynamoDB
"""
import os
import sys
from dynamodb_handler import DynamoDBHandler
from dotenv import load_dotenv

def setup_dynamodb():
    """Configura DynamoDB y crea la tabla si no existe"""
    
    print("="*70)
    print("CONFIGURACIÓN DE DYNAMODB")
    print("="*70)
    
    # Cargar variables de entorno
    load_dotenv()
    
    # Verificar credenciales
    access_key = os.getenv('AWS_ACCESS_KEY_ID')
    secret_key = os.getenv('AWS_SECRET_ACCESS_KEY')
    region = os.getenv('AWS_REGION', 'us-east-1')
    table_name = os.getenv('DYNAMODB_TABLE_NAME', 'BullyingDetections')
    
    if not access_key or not secret_key:
        print("\n❌ ERROR: Credenciales AWS no configuradas")
        print("\nPasos para configurar:")
        print("1. Copia .env.example a .env")
        print("2. Edita .env con tus credenciales de AWS")
        print("3. Ejecuta este script nuevamente")
        return False
    
    print(f"\n✓ Credenciales AWS encontradas")
    print(f"  Región: {region}")
    print(f"  Tabla: {table_name}")
    
    # Inicializar handler
    print("\n📡 Conectando a DynamoDB...")
    handler = DynamoDBHandler(table_name=table_name, region_name=region)
    
    # Probar conexión
    print("\n🔍 Probando conexión...")
    if handler.test_connection():
        print("\n✅ Conexión exitosa - La tabla ya existe")
        return True
    
    # Si la tabla no existe, crearla
    print("\n⚠️ La tabla no existe")
    response = input("¿Deseas crear la tabla? (si/no): ")
    
    if response.lower() in ['si', 'sí', 's', 'yes', 'y']:
        print("\n🔨 Creando tabla...")
        if handler.create_table():
            print("\n✅ Tabla creada exitosamente")
            print("\n📊 Estructura de la tabla:")
            print("  - Partition Key: detection_id (String)")
            print("  - GSI: date-index (date + timestamp)")
            print("  - TTL: 90 días automático")
            return True
        else:
            print("\n❌ Error creando tabla")
            return False
    else:
        print("\n⚠️ Configuración cancelada")
        return False


def test_dynamodb():
    """Prueba las operaciones básicas de DynamoDB"""
    
    print("\n" + "="*70)
    print("PRUEBA DE OPERACIONES DYNAMODB")
    print("="*70)
    
    # Cargar variables de entorno
    load_dotenv()
    
    table_name = os.getenv('DYNAMODB_TABLE_NAME', 'BullyingDetections')
    region = os.getenv('AWS_REGION', 'us-east-1')
    
    handler = DynamoDBHandler(table_name=table_name, region_name=region)
    
    # Datos de prueba
    test_detection = {
        'detection_id': 9999,
        'confidence': 0.95,
        'detection_ratio': '28/30',
        'people_count': 3,
        'weapons_count': 0,
        'bullying_type': 'test',
        'image_path': 'test/path.jpg',
        'location': 'test_location',
        'camera_id': 'test_cam'
    }
    
    print("\n1️⃣ Guardando detección de prueba...")
    if handler.save_detection(test_detection):
        print("   ✓ Detección guardada")
    else:
        print("   ✗ Error guardando detección")
        return False
    
    print("\n2️⃣ Recuperando detección...")
    detection = handler.get_detection('9999')
    if detection:
        print("   ✓ Detección recuperada:")
        print(f"     - ID: {detection['detection_id']}")
        print(f"     - Confianza: {detection['confidence']}")
        print(f"     - Personas: {detection['people_count']}")
    else:
        print("   ✗ Error recuperando detección")
        return False
    
    print("\n3️⃣ Actualizando estado...")
    if handler.update_detection_status('9999', 'confirmed', 'Prueba exitosa'):
        print("   ✓ Estado actualizado")
    else:
        print("   ✗ Error actualizando estado")
    
    print("\n4️⃣ Obteniendo estadísticas...")
    stats = handler.get_statistics()
    if stats:
        print("   ✓ Estadísticas obtenidas:")
        print(f"     - Total detecciones: {stats.get('total_detections', 0)}")
        print(f"     - Confianza promedio: {stats.get('avg_confidence', 0):.2f}")
    else:
        print("   ⚠️ No hay estadísticas disponibles")
    
    print("\n5️⃣ Limpiando datos de prueba...")
    # Nota: DynamoDB no tiene delete en el handler básico, se puede añadir si es necesario
    print("   ℹ️ La detección de prueba se eliminará automáticamente por TTL en 90 días")
    
    print("\n✅ Todas las pruebas completadas exitosamente")
    return True


def show_menu():
    """Muestra menú interactivo"""
    
    while True:
        print("\n" + "="*70)
        print("CONFIGURACIÓN DYNAMODB - SISTEMA DE DETECCIÓN DE BULLYING")
        print("="*70)
        print("1. Configurar y crear tabla DynamoDB")
        print("2. Probar conexión")
        print("3. Ejecutar pruebas completas")
        print("4. Ver estadísticas")
        print("5. Salir")
        print("="*70)
        
        choice = input("\nSelecciona una opción: ").strip()
        
        if choice == '1':
            setup_dynamodb()
        elif choice == '2':
            load_dotenv()
            table_name = os.getenv('DYNAMODB_TABLE_NAME', 'BullyingDetections')
            region = os.getenv('AWS_REGION', 'us-east-1')
            handler = DynamoDBHandler(table_name=table_name, region_name=region)
            handler.test_connection()
        elif choice == '3':
            test_dynamodb()
        elif choice == '4':
            load_dotenv()
            table_name = os.getenv('DYNAMODB_TABLE_NAME', 'BullyingDetections')
            region = os.getenv('AWS_REGION', 'us-east-1')
            handler = DynamoDBHandler(table_name=table_name, region_name=region)
            stats = handler.get_statistics()
            if stats:
                print("\n📊 ESTADÍSTICAS:")
                print(f"  Total detecciones: {stats.get('total_detections', 0)}")
                print(f"  Confianza promedio: {stats.get('avg_confidence', 0):.2f}")
                print(f"  Confianza máxima: {stats.get('max_confidence', 0):.2f}")
                print(f"  Confianza mínima: {stats.get('min_confidence', 0):.2f}")
                print(f"  Total personas: {stats.get('total_people', 0)}")
                print(f"  Detecciones con armas: {stats.get('detections_with_weapons', 0)}")
                print(f"\n  Por estado:")
                by_status = stats.get('by_status', {})
                print(f"    - Pendientes: {by_status.get('pending_review', 0)}")
                print(f"    - Confirmadas: {by_status.get('confirmed', 0)}")
                print(f"    - Falsos positivos: {by_status.get('false_positive', 0)}")
            else:
                print("\n⚠️ No hay estadísticas disponibles")
        elif choice == '5':
            print("\nSaliendo...")
            break
        else:
            print("\n❌ Opción inválida")


if __name__ == '__main__':
    # Verificar si python-dotenv está instalado
    try:
        from dotenv import load_dotenv
    except ImportError:
        print("❌ ERROR: python-dotenv no está instalado")
        print("\nInstala con: pip install python-dotenv")
        sys.exit(1)
    
    # Verificar si boto3 está instalado
    try:
        import boto3
    except ImportError:
        print("❌ ERROR: boto3 no está instalado")
        print("\nInstala con: pip install boto3")
        sys.exit(1)
    
    show_menu()
