# Integración con Amazon DynamoDB

## 📋 Descripción

El sistema ahora guarda automáticamente todas las detecciones de bullying en una tabla de **Amazon DynamoDB**, además del almacenamiento local. Esto permite:

- ✅ Almacenamiento en la nube escalable
- ✅ Acceso desde múltiples ubicaciones
- ✅ Consultas rápidas y eficientes
- ✅ Respaldo automático en AWS
- ✅ TTL automático (90 días)
- ✅ Integración con otros servicios AWS

## 🏗️ Arquitectura de la Tabla

### Tabla: `BullyingDetections`

**Partition Key:** `detection_id` (String)

**Atributos:**
```json
{
  "detection_id": "1",
  "timestamp": "2026-02-18T14:30:25",
  "date": "2026-02-18",
  "time": "14:30:25",
  "confidence": 0.95,
  "detection_ratio": "28/30",
  "people_count": 3,
  "weapons_count": 0,
  "bullying_type": "temporal_analysis",
  "image_path": "detections_evidence/images/detection_0001.jpg",
  "location": "edificio_principal",
  "camera_id": "cam_001",
  "status": "pending_review",
  "created_at": "2026-02-18T14:30:25",
  "ttl": 1739894425
}
```

**Global Secondary Index (GSI):**
- **Nombre:** `date-index`
- **Partition Key:** `date` (String)
- **Sort Key:** `timestamp` (String)
- **Uso:** Consultas por fecha

**TTL (Time To Live):**
- Campo: `ttl`
- Duración: 90 días automático
- Las detecciones se eliminan automáticamente después de 90 días

## 🚀 Instalación y Configuración

### 1. Instalar Dependencias

```bash
pip install boto3 python-dotenv
```

### 2. Configurar Credenciales AWS

#### Opción A: Variables de Entorno (Recomendado)

1. Copia el archivo de ejemplo:
```bash
copy .env.example .env
```

2. Edita `.env` con tus credenciales:
```env
AWS_ACCESS_KEY_ID=AKIAIOSFODNN7EXAMPLE
AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY
AWS_REGION=us-east-1
DYNAMODB_TABLE_NAME=BullyingDetections
```

#### Opción B: AWS CLI

```bash
aws configure
```

### 3. Crear Tabla en DynamoDB

#### Opción A: Script Automático (Recomendado)

```bash
python setup_dynamodb.py
```

Selecciona opción 1 para crear la tabla automáticamente.

#### Opción B: AWS Console

1. Ve a AWS Console → DynamoDB
2. Crea nueva tabla:
   - **Nombre:** `BullyingDetections`
   - **Partition key:** `detection_id` (String)
3. Crea GSI:
   - **Nombre:** `date-index`
   - **Partition key:** `date` (String)
   - **Sort key:** `timestamp` (String)
4. Habilita TTL:
   - **Campo:** `ttl`

#### Opción C: AWS CLI

```bash
aws dynamodb create-table \
    --table-name BullyingDetections \
    --attribute-definitions \
        AttributeName=detection_id,AttributeType=S \
        AttributeName=date,AttributeType=S \
        AttributeName=timestamp,AttributeType=S \
    --key-schema \
        AttributeName=detection_id,KeyType=HASH \
    --global-secondary-indexes \
        "[{\"IndexName\":\"date-index\",\"KeySchema\":[{\"AttributeName\":\"date\",\"KeyType\":\"HASH\"},{\"AttributeName\":\"timestamp\",\"KeyType\":\"RANGE\"}],\"Projection\":{\"ProjectionType\":\"ALL\"},\"ProvisionedThroughput\":{\"ReadCapacityUnits\":5,\"WriteCapacityUnits\":5}}]" \
    --provisioned-throughput \
        ReadCapacityUnits=5,WriteCapacityUnits=5 \
    --region us-east-1
```

### 4. Configurar Permisos IAM

Tu usuario/rol de AWS necesita los siguientes permisos:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:PutItem",
        "dynamodb:GetItem",
        "dynamodb:UpdateItem",
        "dynamodb:Query",
        "dynamodb:Scan",
        "dynamodb:DescribeTable"
      ],
      "Resource": [
        "arn:aws:dynamodb:us-east-1:*:table/BullyingDetections",
        "arn:aws:dynamodb:us-east-1:*:table/BullyingDetections/index/*"
      ]
    }
  ]
}
```

## 🔧 Uso

### Guardado Automático

El sistema guarda automáticamente en DynamoDB cuando:
1. Se detecta bullying
2. Las credenciales AWS están configuradas
3. La tabla existe

No requiere configuración adicional.

### Verificar Conexión

```bash
python setup_dynamodb.py
```

Selecciona opción 2: "Probar conexión"

### Ejecutar Pruebas

```bash
python setup_dynamodb.py
```

Selecciona opción 3: "Ejecutar pruebas completas"

### Ver Estadísticas

```bash
python setup_dynamodb.py
```

Selecciona opción 4: "Ver estadísticas"

## 📊 Consultas y Operaciones

### Uso Programático

```python
from dynamodb_handler import DynamoDBHandler

# Inicializar handler
handler = DynamoDBHandler(
    table_name='BullyingDetections',
    region_name='us-east-1'
)

# Guardar detección
detection_data = {
    'detection_id': 1,
    'confidence': 0.95,
    'people_count': 3,
    'weapons_count': 0,
    'bullying_type': 'temporal_analysis',
    'image_path': 'path/to/image.jpg',
    'location': 'edificio_principal',
    'camera_id': 'cam_001'
}
handler.save_detection(detection_data)

# Obtener detección por ID
detection = handler.get_detection('1')
print(detection)

# Obtener detecciones por fecha
detections = handler.get_detections_by_date('2026-02-18')
for det in detections:
    print(f"ID: {det['detection_id']}, Confianza: {det['confidence']}")

# Actualizar estado
handler.update_detection_status('1', 'confirmed', 'Verificado por operador')

# Obtener estadísticas
stats = handler.get_statistics()
print(f"Total: {stats['total_detections']}")
print(f"Promedio confianza: {stats['avg_confidence']:.2f}")
```

### Consultas AWS CLI

```bash
# Obtener detección por ID
aws dynamodb get-item \
    --table-name BullyingDetections \
    --key '{"detection_id": {"S": "1"}}'

# Consultar por fecha
aws dynamodb query \
    --table-name BullyingDetections \
    --index-name date-index \
    --key-condition-expression "#date = :date" \
    --expression-attribute-names '{"#date": "date"}' \
    --expression-attribute-values '{":date": {"S": "2026-02-18"}}'

# Escanear tabla completa
aws dynamodb scan --table-name BullyingDetections
```

## 💰 Costos Estimados

### Modelo On-Demand (Recomendado para inicio)

- **Escrituras:** $1.25 por millón de escrituras
- **Lecturas:** $0.25 por millón de lecturas
- **Almacenamiento:** $0.25 por GB/mes

**Ejemplo:** 100 detecciones/día
- Escrituras/mes: ~3,000 = $0.004
- Lecturas/mes: ~10,000 = $0.003
- Almacenamiento: ~0.01 GB = $0.003
- **Total: ~$0.01/mes**

### Modelo Provisionado

- **Capacidad:** 5 RCU + 5 WCU = ~$2.50/mes
- **Almacenamiento:** $0.25 por GB/mes

**Recomendación:** Usar On-Demand para empezar, cambiar a Provisionado si el uso es constante.

## 🔒 Seguridad

### Mejores Prácticas

1. **Credenciales:**
   - ✅ Usar variables de entorno
   - ✅ Nunca subir `.env` a repositorios
   - ✅ Rotar credenciales regularmente
   - ❌ No hardcodear credenciales

2. **Permisos IAM:**
   - ✅ Principio de mínimo privilegio
   - ✅ Usar roles IAM cuando sea posible
   - ✅ Habilitar MFA para usuarios

3. **Datos:**
   - ✅ Habilitar encriptación en reposo
   - ✅ Usar VPC endpoints si es posible
   - ✅ Implementar TTL para limpieza automática

### Encriptación

DynamoDB encripta automáticamente todos los datos en reposo usando AWS KMS.

## 📈 Monitoreo

### CloudWatch Metrics

DynamoDB envía automáticamente métricas a CloudWatch:
- Número de lecturas/escrituras
- Latencia
- Errores
- Capacidad consumida

### Alarmas Recomendadas

```bash
# Alarma por errores de escritura
aws cloudwatch put-metric-alarm \
    --alarm-name BullyingDetections-WriteErrors \
    --alarm-description "Alerta si hay errores de escritura" \
    --metric-name UserErrors \
    --namespace AWS/DynamoDB \
    --statistic Sum \
    --period 300 \
    --threshold 5 \
    --comparison-operator GreaterThanThreshold
```

## 🔄 Respaldo y Recuperación

### Respaldo Automático

Habilitar Point-in-Time Recovery (PITR):

```bash
aws dynamodb update-continuous-backups \
    --table-name BullyingDetections \
    --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true
```

### Exportar Datos

```python
from dynamodb_handler import DynamoDBHandler
import json

handler = DynamoDBHandler()

# Obtener todas las detecciones
# (usar paginación para tablas grandes)
response = handler.table.scan()
items = response['Items']

# Guardar a JSON
with open('backup.json', 'w') as f:
    json.dump(items, f, default=str)
```

## 🐛 Troubleshooting

### Error: "Credentials not found"

**Solución:**
1. Verifica que `.env` existe y tiene las credenciales
2. Verifica que `python-dotenv` está instalado
3. Ejecuta `load_dotenv()` antes de usar el handler

### Error: "Table does not exist"

**Solución:**
```bash
python setup_dynamodb.py
# Selecciona opción 1 para crear la tabla
```

### Error: "Access Denied"

**Solución:**
1. Verifica permisos IAM del usuario
2. Asegúrate de tener permisos para DynamoDB
3. Verifica que la región es correcta

### Detecciones no se guardan en DynamoDB

**Verificar:**
1. Credenciales configuradas: `echo %AWS_ACCESS_KEY_ID%`
2. Conexión: `python setup_dynamodb.py` → opción 2
3. Logs del sistema para errores específicos

## 📚 Recursos Adicionales

- [Documentación DynamoDB](https://docs.aws.amazon.com/dynamodb/)
- [Boto3 DynamoDB](https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/dynamodb.html)
- [Mejores Prácticas DynamoDB](https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/best-practices.html)
- [Calculadora de Precios AWS](https://calculator.aws/)

## 🆘 Soporte

Para problemas con DynamoDB:
1. Ejecutar `python setup_dynamodb.py` → opción 2 (probar conexión)
2. Revisar logs del sistema
3. Verificar CloudWatch Logs
4. Consultar documentación de AWS
