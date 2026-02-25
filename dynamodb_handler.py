"""
Módulo para guardar detecciones en DynamoDB de AWS
"""
import boto3
from datetime import datetime
from decimal import Decimal
import json
import os
from botocore.exceptions import ClientError

class DynamoDBHandler:
    def __init__(self, table_name='BullyingDetections', region_name='us-east-1'):
        """
        Inicializa el handler de DynamoDB
        
        Args:
            table_name: Nombre de la tabla en DynamoDB
            region_name: Región de AWS donde está la tabla
        """
        self.table_name = table_name
        self.region_name = region_name
        
        # Inicializar cliente de DynamoDB
        try:
            self.dynamodb = boto3.resource(
                'dynamodb',
                region_name=region_name,
                aws_access_key_id=os.getenv('AWS_ACCESS_KEY_ID'),
                aws_secret_access_key=os.getenv('AWS_SECRET_ACCESS_KEY')
            )
            self.table = self.dynamodb.Table(table_name)
            print(f"✓ Conectado a DynamoDB - Tabla: {table_name}")
        except Exception as e:
            print(f"⚠️ Error conectando a DynamoDB: {e}")
            self.table = None
    
    def save_detection(self, detection_data):
        """
        Guarda una detección en DynamoDB
        
        Args:
            detection_data: Diccionario con los datos de la detección
            
        Returns:
            bool: True si se guardó correctamente, False en caso contrario
        """
        if not self.table:
            print("⚠️ DynamoDB no está disponible")
            return False
        
        try:
            # Preparar item para DynamoDB
            timestamp = datetime.now()
            item = {
                'detection_id': str(detection_data['detection_id']),
                'timestamp': timestamp.isoformat(),
                'date': timestamp.strftime('%Y-%m-%d'),
                'time': timestamp.strftime('%H:%M:%S'),
                'confidence': Decimal(str(detection_data['confidence'])),
                'detection_ratio': detection_data.get('detection_ratio', 'N/A'),
                'people_count': detection_data['people_count'],
                'weapons_count': detection_data.get('weapons_count', 0),
                'bullying_type': detection_data.get('bullying_type', 'temporal_analysis'),
                'image_path': detection_data.get('image_path', ''),
                'location': detection_data.get('location', 'default'),
                'camera_id': detection_data.get('camera_id', 'cam_001'),
                'status': 'pending_review',  # pending_review, confirmed, false_positive
                'created_at': timestamp.isoformat(),
                'ttl': int(timestamp.timestamp()) + (90 * 24 * 60 * 60)  # 90 días TTL
            }
            
            # Guardar en DynamoDB
            response = self.table.put_item(Item=item)
            
            print(f"✓ Detección #{detection_data['detection_id']} guardada en DynamoDB")
            return True
            
        except ClientError as e:
            print(f"❌ Error guardando en DynamoDB: {e.response['Error']['Message']}")
            return False
        except Exception as e:
            print(f"❌ Error inesperado guardando en DynamoDB: {e}")
            return False
    
    def get_detection(self, detection_id):
        """
        Obtiene una detección por ID
        
        Args:
            detection_id: ID de la detección
            
        Returns:
            dict: Datos de la detección o None si no existe
        """
        if not self.table:
            return None
        
        try:
            response = self.table.get_item(
                Key={'detection_id': str(detection_id)}
            )
            return response.get('Item')
        except ClientError as e:
            print(f"❌ Error obteniendo detección: {e.response['Error']['Message']}")
            return None
    
    def get_detections_by_date(self, date):
        """
        Obtiene todas las detecciones de una fecha específica
        
        Args:
            date: Fecha en formato 'YYYY-MM-DD'
            
        Returns:
            list: Lista de detecciones
        """
        if not self.table:
            return []
        
        try:
            response = self.table.query(
                IndexName='date-index',  # Requiere GSI en la tabla
                KeyConditionExpression='#date = :date',
                ExpressionAttributeNames={'#date': 'date'},
                ExpressionAttributeValues={':date': date}
            )
            return response.get('Items', [])
        except ClientError as e:
            print(f"❌ Error consultando por fecha: {e.response['Error']['Message']}")
            return []
    
    def update_detection_status(self, detection_id, status, notes=''):
        """
        Actualiza el estado de una detección
        
        Args:
            detection_id: ID de la detección
            status: Nuevo estado (pending_review, confirmed, false_positive)
            notes: Notas adicionales
            
        Returns:
            bool: True si se actualizó correctamente
        """
        if not self.table:
            return False
        
        try:
            response = self.table.update_item(
                Key={'detection_id': str(detection_id)},
                UpdateExpression='SET #status = :status, notes = :notes, updated_at = :updated_at',
                ExpressionAttributeNames={'#status': 'status'},
                ExpressionAttributeValues={
                    ':status': status,
                    ':notes': notes,
                    ':updated_at': datetime.now().isoformat()
                },
                ReturnValues='UPDATED_NEW'
            )
            print(f"✓ Estado actualizado para detección #{detection_id}: {status}")
            return True
        except ClientError as e:
            print(f"❌ Error actualizando estado: {e.response['Error']['Message']}")
            return False
    
    def get_statistics(self, start_date=None, end_date=None):
        """
        Obtiene estadísticas de detecciones
        
        Args:
            start_date: Fecha inicial (opcional)
            end_date: Fecha final (opcional)
            
        Returns:
            dict: Estadísticas calculadas
        """
        if not self.table:
            return {}
        
        try:
            # Escanear tabla (para producción, usar queries con índices)
            response = self.table.scan()
            items = response.get('Items', [])
            
            # Filtrar por fechas si se proporcionan
            if start_date or end_date:
                filtered_items = []
                for item in items:
                    item_date = item.get('date', '')
                    if start_date and item_date < start_date:
                        continue
                    if end_date and item_date > end_date:
                        continue
                    filtered_items.append(item)
                items = filtered_items
            
            if not items:
                return {}
            
            # Calcular estadísticas
            stats = {
                'total_detections': len(items),
                'avg_confidence': float(sum(float(item['confidence']) for item in items) / len(items)),
                'max_confidence': float(max(float(item['confidence']) for item in items)),
                'min_confidence': float(min(float(item['confidence']) for item in items)),
                'total_people': sum(item['people_count'] for item in items),
                'avg_people': sum(item['people_count'] for item in items) / len(items),
                'detections_with_weapons': sum(1 for item in items if item.get('weapons_count', 0) > 0),
                'by_status': {
                    'pending_review': sum(1 for item in items if item.get('status') == 'pending_review'),
                    'confirmed': sum(1 for item in items if item.get('status') == 'confirmed'),
                    'false_positive': sum(1 for item in items if item.get('status') == 'false_positive')
                }
            }
            
            return stats
            
        except Exception as e:
            print(f"❌ Error calculando estadísticas: {e}")
            return {}
    
    def create_table(self):
        """
        Crea la tabla de DynamoDB si no existe
        
        Returns:
            bool: True si se creó correctamente
        """
        try:
            table = self.dynamodb.create_table(
                TableName=self.table_name,
                KeySchema=[
                    {
                        'AttributeName': 'detection_id',
                        'KeyType': 'HASH'  # Partition key
                    }
                ],
                AttributeDefinitions=[
                    {
                        'AttributeName': 'detection_id',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'date',
                        'AttributeType': 'S'
                    },
                    {
                        'AttributeName': 'timestamp',
                        'AttributeType': 'S'
                    }
                ],
                GlobalSecondaryIndexes=[
                    {
                        'IndexName': 'date-index',
                        'KeySchema': [
                            {
                                'AttributeName': 'date',
                                'KeyType': 'HASH'
                            },
                            {
                                'AttributeName': 'timestamp',
                                'KeyType': 'RANGE'
                            }
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        },
                        'ProvisionedThroughput': {
                            'ReadCapacityUnits': 5,
                            'WriteCapacityUnits': 5
                        }
                    }
                ],
                ProvisionedThroughput={
                    'ReadCapacityUnits': 5,
                    'WriteCapacityUnits': 5
                }
            )
            
            # Esperar a que la tabla esté activa
            table.meta.client.get_waiter('table_exists').wait(TableName=self.table_name)
            print(f"✓ Tabla {self.table_name} creada exitosamente")
            return True
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'ResourceInUseException':
                print(f"⚠️ La tabla {self.table_name} ya existe")
                return True
            else:
                print(f"❌ Error creando tabla: {e.response['Error']['Message']}")
                return False
        except Exception as e:
            print(f"❌ Error inesperado creando tabla: {e}")
            return False
    
    def test_connection(self):
        """
        Prueba la conexión con DynamoDB
        
        Returns:
            bool: True si la conexión es exitosa
        """
        if not self.table:
            return False
        
        try:
            # Intentar describir la tabla
            response = self.table.meta.client.describe_table(TableName=self.table_name)
            print(f"✓ Conexión exitosa a DynamoDB")
            print(f"  Tabla: {self.table_name}")
            print(f"  Estado: {response['Table']['TableStatus']}")
            print(f"  Items: {response['Table']['ItemCount']}")
            return True
        except ClientError as e:
            print(f"❌ Error probando conexión: {e.response['Error']['Message']}")
            return False
        except Exception as e:
            print(f"❌ Error inesperado: {e}")
            return False


# Función auxiliar para convertir float a Decimal (requerido por DynamoDB)
def float_to_decimal(obj):
    """Convierte floats a Decimal para DynamoDB"""
    if isinstance(obj, float):
        return Decimal(str(obj))
    elif isinstance(obj, dict):
        return {k: float_to_decimal(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [float_to_decimal(item) for item in obj]
    return obj
