# Sistema de Detección de Bullying con IA

Sistema de monitoreo en tiempo real para detectar situaciones de bullying y violencia usando cámaras de vigilancia, modelos YOLO y alertas automáticas.

## 🏗️ Arquitectura del Sistema

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                    SISTEMA DE DETECCIÓN DE BULLYING                          ║
║                     Arquitectura Híbrida de Modelos                          ║
╚══════════════════════════════════════════════════════════════════════════════╝

┌─────────────────────────────────────────────────────────────────────────────┐
│                          1. CAPTURA DE VIDEO                                 │
│                        (camera_capture.py)                                   │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    │   Cámara Tapo C211 (RTSP)    │
                    │   • Stream continuo           │
                    │   • Buffer de frames          │
                    │   • Resolución: 1920x1080     │
                    └───────────────┬───────────────┘
                                    │
                                    ▼
                            Frame RGB (H×W×3)
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    2. PROCESAMIENTO DUAL DE MODELOS                          │
│                        (temporal_detector.py)                                │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    │                               │
                    ▼                               ▼
        ┌───────────────────────┐       ┌──────────────────────┐
        │   MODELO YOLO v8n     │       │   BUFFER TEMPORAL    │
        │  (ultralytics)        │       │   (deque 16 frames)  │
        └───────────────────────┘       └──────────────────────┘
                    │                               │
                    │                               │
        ┌───────────┴────────────┐                 │
        │  Detección de Personas │                 │
        │  • Clase 0 = Persona   │                 │
        │  • Confidence > 0.5    │                 │
        │  • Bounding boxes      │                 │
        └───────────┬────────────┘                 │
                    │                               │
                    ▼                               ▼
            people_boxes[]              ┌──────────────────────┐
            people_count                │  Secuencia completa  │
                                        │  (16 frames × 224×224)│
                                        └──────────┬───────────┘
                                                   │
                                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    3. MODELO HÍBRIDO ResNet18 + LSTM                         │
│                        (train_lstm_model.py)                                 │
└─────────────────────────────────────────────────────────────────────────────┘
                                                   │
                    ┌──────────────────────────────┴──────────────────────────┐
                    │         ARQUITECTURA BullyingLSTM                       │
                    └──────────────────────────────┬──────────────────────────┘
                                                   │
                    ┌──────────────────────────────┴──────────────────────────┐
                    │                                                          │
                    ▼                                                          │
        ┌───────────────────────────────────────────────────┐                 │
        │  FASE 1: EXTRACCIÓN DE CARACTERÍSTICAS ESPACIALES │                 │
        │              (ResNet18 Preentrenado)              │                 │
        └───────────────────────────────────────────────────┘                 │
                    │                                                          │
        ┌───────────┴────────────────────────────────────────┐                │
        │  Para cada frame (t = 1 a 16):                     │                │
        │  • Input: Frame 224×224×3                          │                │
        │  • ResNet18 (18 capas + skip connections)          │                │
        │  • Output: Vector de características 512-D         │                │
        │  • Parámetros: CONGELADOS (transfer learning)      │                │
        └───────────┬────────────────────────────────────────┘                │
                    │                                                          │
                    ▼                                                          │
        ┌───────────────────────────────────────────────────┐                 │
        │  Secuencia de características:                    │                 │
        │  [f₁, f₂, f₃, ..., f₁₆]                          │                 │
        │  Dimensión: 16 × 512                              │                 │
        └───────────┬───────────────────────────────────────┘                 │
                    │                                                          │
                    ▼                                                          │
        ┌───────────────────────────────────────────────────┐                 │
        │  FASE 2: ANÁLISIS TEMPORAL SECUENCIAL             │                 │
        │         (LSTM Bidireccional)                      │                 │
        └───────────────────────────────────────────────────┘                 │
                    │                                                          │
        ┌───────────┴────────────────────────────────────────┐                │
        │  LSTM Configuration:                               │                │
        │  • Input size: 512                                 │                │
        │  • Hidden size: 256                                │                │
        │  • Num layers: 2                                   │                │
        │  • Bidirectional: No (batch_first=True)            │                │
        │  • Dropout: 0.5                                    │                │
        │                                                    │                │
        │  Procesa secuencia completa:                       │                │
        │  • Captura dependencias temporales                 │                │
        │  • Identifica patrones de comportamiento           │                │
        │  • Memoria selectiva (gates)                       │                │
        └───────────┬────────────────────────────────────────┘                │
                    │                                                          │
                    ▼                                                          │
        ┌───────────────────────────────────────────────────┐                 │
        │  Estado oculto final: h₁₆                         │                 │
        │  Dimensión: 256                                   │                 │
        └───────────┬───────────────────────────────────────┘                 │
                    │                                                          │
                    ▼                                                          │
        ┌───────────────────────────────────────────────────┐                 │
        │  FASE 3: CLASIFICACIÓN                            │                 │
        │         (Capas Densas)                            │                 │
        └───────────────────────────────────────────────────┘                 │
                    │                                                          │
        ┌───────────┴────────────────────────────────────────┐                │
        │  FC1: Linear(256 → 128) + ReLU + Dropout(0.5)     │                │
        │  FC2: Linear(128 → 2)                             │                │
        │  Softmax: [P(bullying), P(normal)]                │                │
        └───────────┬────────────────────────────────────────┘                │
                    │                                                          │
                    └──────────────────────────────────────────────────────────┘
                                                   │
                                                   ▼
                    ┌──────────────────────────────────────────┐
                    │  Probabilidades de salida:               │
                    │  • Clase 0: P(bullying)                  │
                    │  • Clase 1: P(normal)                    │
                    └──────────────┬───────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    4. POST-PROCESAMIENTO Y SUAVIZADO                         │
│                        (temporal_detector.py)                                │
└─────────────────────────────────────────────────────────────────────────────┘
                                   │
        ┌──────────────────────────┴──────────────────────────┐
        │                                                      │
        ▼                                                      ▼
┌──────────────────────┐                        ┌──────────────────────┐
│  Buffer de           │                        │  Buffer de           │
│  Predicciones        │                        │  Detecciones         │
│  (últimas 5)         │                        │  (últimas 30)        │
│                      │                        │                      │
│  Suavizado temporal: │                        │  Confirmación:       │
│  avg_prob = Σ/5      │                        │  count ≥ 30          │
└──────────┬───────────┘                        └──────────┬───────────┘
           │                                               │
           └───────────────────┬───────────────────────────┘
                               │
                               ▼
                    ┌──────────────────────┐
                    │  Decisión Final:     │
                    │  violence_detected   │
                    │  confidence          │
                    │  detection_ratio     │
                    └──────────┬───────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    5. SISTEMA DE ALERTAS                                     │
│                        (alert_system.py)                                     │
└─────────────────────────────────────────────────────────────────────────────┘
                               │
        ┌──────────────────────┴──────────────────────┐
        │                                             │
        ▼                                             ▼
┌──────────────────┐                      ┌──────────────────────┐
│  Telegram Bot    │                      │  Logging System      │
│  • Mensaje       │                      │  • incidents.log     │
│  • Foto          │                      │  • Timestamp         │
│  • Confianza     │                      │  • Métricas          │
│  • Cooldown 30s  │                      └──────────────────────┘
└──────────────────┘

╔══════════════════════════════════════════════════════════════════════════════╗
║                         FLUJO DE DATOS COMPLETO                              ║
╚══════════════════════════════════════════════════════════════════════════════╝

Frame → YOLO (personas) → Buffer 16 frames → ResNet18 (16×512) → LSTM (256)
  → FC (128→2) → Softmax → Suavizado → Confirmación → Alerta

╔══════════════════════════════════════════════════════════════════════════════╗
║                         PARÁMETROS CLAVE                                     ║
╚══════════════════════════════════════════════════════════════════════════════╝

• Secuencia temporal: 16 frames
• Características espaciales: 512 dimensiones (ResNet18)
• Estado oculto LSTM: 256 dimensiones
• Umbral de violencia: 0.9
• Detecciones mínimas: 30/30 frames
• Suavizado: últimas 5 predicciones
• Frame skip: cada 2 frames
```

## 🚀 Instalación Rápida

1. **Clonar y configurar:**

```bash
cd c:\TFM\Model-Bullying
python setup.py
```

2. **Configurar cámara y Telegram:**
   - Edita `config.yaml` con tus datos
   - Configura tu bot de Telegram
   - Anota la IP de tu cámara Tapo

3. **Ejecutar:**

```bash
python main.py
```

## 📋 Componentes del Sistema

### 1. **Captura de Video** (`camera_capture.py`)

- Conexión RTSP/HTTP a cámara Tapo C211
- Buffer de frames para procesamiento continuo
- Manejo de reconexión automática

### 2. **Detección IA** (`bullying_detector.py`)

- **YOLO**: Detección de personas y objetos
- **MediaPipe**: Análisis de poses corporales
- **Algoritmos personalizados**:
  - Detección de posturas agresivas
  - Análisis de proximidad
  - Detección de armas

### 3. **Sistema de Alertas** (`alert_system.py`)

- Integración con Telegram Bot
- Envío de evidencia fotográfica
- Control de spam de alertas
- Registro de incidentes

### 4. **Configuración** (`config.py`)

- Gestión centralizada de parámetros
- Configuración de umbrales de detección
- Credenciales de cámara y Telegram

## ⚙️ Configuración

### Cámara Tapo C211

```yaml
camera:
  ip: "192.168.1.100" # IP de tu cámara
  username: "admin" # Usuario (por defecto)
  password: "tu_password" # Contraseña de la cámara
```

### Modelos de IA

```yaml
models:
  yolo_path: "models/yolov8n.pt" # Modelo YOLO general
  weapon_path: "models/weapon_detection.pt" # Modelo específico de armas
```

### Alertas Telegram

```yaml
alerts:
  telegram_token: "TU_BOT_TOKEN" # Token del bot de Telegram
  telegram_chat_id: "TU_CHAT_ID" # ID del chat donde enviar alertas
```

### Parámetros de Detección

```yaml
detection:
  confidence: 0.5 # Umbral de confianza para detecciones
  violence_score: 0.7 # Umbral para considerar violencia
  frame_skip: 2 # Procesar cada N frames (optimización)
```

## 🎯 Algoritmos de Detección

### 1. **Detección de Posturas Agresivas**

- Brazos levantados por encima de hombros
- Postura inclinada hacia adelante (confrontación)
- Análisis de landmarks corporales con MediaPipe

### 2. **Análisis de Proximidad**

- Distancia entre personas detectadas
- Agrupaciones sospechosas
- Movimientos bruscos

### 3. **Detección de Armas**

- Modelo YOLO especializado (requiere entrenamiento)
- Detección de objetos punzocortantes
- Clasificación de amenazas

### 4. **Score de Violencia**

```python
violence_score = (aggressive_poses * 0.4 +
                 proximity_analysis * 0.3 +
                 weapon_detection * 0.3)
```

## 📱 Integración con Telegram

### Configuración del Bot

1. Habla con @BotFather en Telegram
2. Crea un nuevo bot: `/newbot`
3. Copia el token proporcionado
4. Obtén tu Chat ID con @userinfobot

### Tipos de Alertas

- **Alerta de violencia**: Mensaje con nivel de confianza
- **Evidencia fotográfica**: Imagen del momento del incidente
- **Estadísticas**: Número de personas y armas detectadas
- **Cooldown**: 30 segundos entre alertas para evitar spam

## 🔧 Optimizaciones de Rendimiento

### Procesamiento de Video

- **Frame skipping**: Procesa cada N frames
- **Buffer circular**: Evita acumulación de frames
- **Threading**: Captura y procesamiento en paralelo

### Modelos IA

- **YOLOv8 Nano**: Modelo ligero para tiempo real
- **Inferencia optimizada**: Batch processing cuando sea posible
- **GPU acceleration**: Automática si está disponible

## 📊 Monitoreo y Logs

### Sistema de Registro de Detecciones Positivas

El sistema guarda automáticamente todas las detecciones positivas con evidencia completa:

**Almacenamiento Dual:**
- 💾 **Local**: Archivos JSON e imágenes en `detections_evidence/`
- ☁️ **Nube**: Tabla DynamoDB en AWS (opcional)

**Estructura de carpetas:**
```
detections_evidence/
├── images/                    # Imágenes de evidencia
│   ├── detection_0001_20260218_143025.jpg
│   └── detection_0002_20260218_145130.jpg
├── logs/                      # Registros JSON detallados
│   ├── detections_20260218.json
│   └── detections_20260219.json
└── detection_counter.json     # Contador global
```

**Cada detección incluye:**
- ID único incremental
- Timestamp exacto
- Nivel de confianza
- Ratio de detección (frames positivos/total)
- Número de personas detectadas
- Imagen de evidencia
- Registro JSON con metadatos completos
- **Guardado automático en DynamoDB** (si está configurado)

**Ver detecciones guardadas:**
```bash
python view_detections.py
```

**Configurar DynamoDB (opcional):**
```bash
python setup_dynamodb.py
```

**Opciones disponibles:**
- Ver resumen de todas las detecciones
- Ver estadísticas agregadas
- Visualizar imágenes de evidencia
- Exportar reportes completos
- Consultar datos desde AWS

**Limpieza de detecciones antiguas:**
```bash
# Simular limpieza (no elimina nada)
python cleanup_old_detections.py --days 30

# Eliminar detecciones realmente
python cleanup_old_detections.py --days 30 --confirm

# Ver información de almacenamiento
python cleanup_old_detections.py --info
```

📖 **Documentación completa**: 
- [DETECCIONES_GUARDADAS.md](DETECCIONES_GUARDADAS.md) - Almacenamiento local
- [DYNAMODB_INTEGRATION.md](DYNAMODB_INTEGRATION.md) - Integración con AWS

### Archivo de Incidentes (`incidents.log`)

```
2024-01-15 14:30:25 - Violencia: 0.85 - Personas: 3 - Armas: 1
2024-01-15 14:35:12 - Violencia: 0.72 - Personas: 2 - Armas: 0
```

### Estadísticas en Tiempo Real

- Estado del sistema (NORMAL/VIOLENCIA)
- Nivel de confianza actual
- Número de personas detectadas
- Armas identificadas

## 🛠️ Extensiones Futuras

### Modelos Adicionales

- **Detección de emociones**: Análisis facial para detectar miedo/agresión
- **Reconocimiento de audio**: Gritos, amenazas verbales
- **Tracking de personas**: Seguimiento de individuos específicos

### Integraciones

- **WhatsApp Business API**: Alertas adicionales
- **Sistemas de seguridad**: Integración con alarmas
- **Base de datos**: Almacenamiento de incidentes históricos

### Análisis Avanzado

- **Patrones temporales**: Detección de horarios de riesgo
- **Zonas de calor**: Mapeo de áreas problemáticas
- **Predicción**: ML para anticipar situaciones de riesgo

## 🚨 Consideraciones Éticas y Legales

- **Privacidad**: Cumplir con regulaciones locales de videovigilancia
- **Consentimiento**: Informar sobre el monitoreo en las áreas vigiladas
- **Almacenamiento**: Políticas de retención de evidencia
- **Falsos positivos**: Validación humana de alertas críticas

## 📞 Soporte

Para problemas técnicos o mejoras:

1. Revisa los logs del sistema
2. Verifica la configuración de red
3. Confirma que los modelos estén descargados
4. Prueba la conexión con Telegram

## 🔄 Actualizaciones

El sistema está diseñado para ser modular y extensible. Cada componente puede actualizarse independientemente sin afectar el funcionamiento general.
