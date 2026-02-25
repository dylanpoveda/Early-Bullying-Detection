# Diagrama de Arquitectura - Sistema de Detección de Bullying

## 1. Arquitectura General del Sistema

```mermaid
graph TB
    subgraph "Hardware"
        CAM[📹 Cámara Tapo C211<br/>IP<br/>RTSP Stream]
        PC[💻 PC/Servidor<br/>Procesamiento IA]
        MOB[📱 Dispositivo Móvil<br/>Alertas Telegram]
    end

    subgraph "Captura de Video"
        RTSP[🔗 Conexión RTSP<br/>rtsp://user:pass@ip:554]
        BUFF[📦 Buffer Circular<br/>Queue de Frames]
        THR[🔄 Threading<br/>Captura Paralela]
    end

    subgraph "Procesamiento IA"
        YOLO[🤖 YOLO v8<br/>Detección Objetos]
        MP[👤 MediaPipe<br/>Análisis Poses]
        ALG[⚡ Algoritmos<br/>Proximidad & Violencia]
    end

    subgraph "Sistema de Alertas"
        SCORE[📊 Violence Score<br/>Umbral: 0.7]
        TEL[📨 Telegram Bot<br/>Notificaciones]
        LOG[📝 Registro<br/>incidents.log]
        IMG[📸 Evidencia<br/>Capturas]
    end

    CAM -->|Stream RTSP| RTSP
    RTSP --> BUFF
    BUFF --> THR
    THR --> YOLO
    THR --> MP
    YOLO --> ALG
    MP --> ALG
    ALG --> SCORE
    SCORE -->|Violencia > 0.7| TEL
    SCORE --> LOG
    TEL --> IMG
    TEL --> MOB
```

## 2. Flujo de Procesamiento de Datos

```mermaid
flowchart TD
    START([🚀 Inicio del Sistema]) --> INIT[⚙️ Cargar Configuración]
    INIT --> CONN[🔗 Conectar Cámara RTSP]
    CONN --> |Éxito| CAPTURE[📹 Capturar Frame]
    CONN --> |Error| RETRY[🔄 Reintentar Conexión]
    RETRY --> CONN

    CAPTURE --> DETECT[🔍 Detección YOLO]
    DETECT --> POSE[👤 Análisis de Poses]
    POSE --> PROX[📏 Análisis Proximidad]
    PROX --> CALC[🧮 Calcular Violence Score]

    CALC --> DECISION{🎯 Score > 0.7?}
    DECISION -->|Sí| ALERT[🚨 Generar Alerta]
    DECISION -->|No| NEXT[➡️ Siguiente Frame]

    ALERT --> COOLDOWN{⏰ Cooldown OK?}
    COOLDOWN -->|Sí| SEND[📨 Enviar Telegram]
    COOLDOWN -->|No| SKIP[⏭️ Saltar Alerta]

    SEND --> EVIDENCE[📸 Capturar Evidencia]
    EVIDENCE --> LOGIT[📝 Registrar Incidente]
    LOGIT --> NEXT
    SKIP --> NEXT
    NEXT --> CAPTURE
```

## 3. Arquitectura de Módulos

```mermaid
classDiagram
    class Config {
        +camera_ip: str
        +camera_user: str
        +camera_pass: str
        +yolo_model: str
        +telegram_token: str
        +load_config()
        +save_config()
    }

    class TapoCameraCapture {
        +frame_queue: Queue
        +running: bool
        +connect()
        +start_capture()
        +get_frame()
        +stop_capture()
    }

    class BullyingDetector {
        +yolo_model: YOLO
        +weapon_model: YOLO
        +mp_pose: MediaPipe
        +detect_violence()
        +_analyze_poses()
        +_analyze_proximity()
        +draw_detections()
    }

    class AlertSystem {
        +bot: TelegramBot
        +last_alert_time: float
        +send_alert()
        +log_incident()
        +test_connection()
    }

    class BullyingMonitoringSystem {
        +config: Config
        +camera: TapoCameraCapture
        +detector: BullyingDetector
        +alert_system: AlertSystem
        +start_monitoring()
        +stop_monitoring()
    }

    BullyingMonitoringSystem --> Config
    BullyingMonitoringSystem --> TapoCameraCapture
    BullyingMonitoringSystem --> BullyingDetector
    BullyingMonitoringSystem --> AlertSystem
```

## 4. Algoritmo de Detección de Violencia

```mermaid
flowchart LR
    subgraph "Entrada"
        FRAME[📹 Frame de Video]
    end

    subgraph "Detección YOLO"
        PEOPLE[👥 Detectar Personas]
        WEAPONS[⚔️ Detectar Armas]
        OBJECTS[📦 Otros Objetos]
    end

    subgraph "Análisis MediaPipe"
        LANDMARKS[🎯 Landmarks Corporales]
        ARMS[💪 Brazos Levantados]
        POSTURE[🧍 Postura Agresiva]
    end

    subgraph "Análisis Espacial"
        DISTANCE[📏 Distancia entre Personas]
        PROXIMITY[🤝 Proximidad Sospechosa]
        MOVEMENT[🏃 Movimientos Bruscos]
    end

    subgraph "Cálculo Final"
        FORMULA[📊 Violence Score = <br/>Poses×0.4 + Proximidad×0.3 + Armas×0.3]
        THRESHOLD{🎯 Score > 0.7?}
    end

    FRAME --> PEOPLE
    FRAME --> WEAPONS
    FRAME --> OBJECTS
    FRAME --> LANDMARKS

    PEOPLE --> DISTANCE
    LANDMARKS --> ARMS
    LANDMARKS --> POSTURE
    DISTANCE --> PROXIMITY

    ARMS --> FORMULA
    POSTURE --> FORMULA
    PROXIMITY --> FORMULA
    WEAPONS --> FORMULA

    FORMULA --> THRESHOLD
    THRESHOLD -->|Sí| ALERT[🚨 ALERTA]
    THRESHOLD -->|No| NORMAL[✅ NORMAL]
```

## 5. Integración con Telegram

```mermaid
sequenceDiagram
    participant S as Sistema
    participant D as Detector
    participant A as AlertSystem
    participant T as Telegram
    participant U as Usuario

    S->>D: Procesar Frame
    D->>D: Detectar Violencia
    D-->>S: Violence Score: 0.85

    alt Score > 0.7
        S->>A: Generar Alerta
        A->>A: Verificar Cooldown

        alt Cooldown OK
            A->>A: Capturar Evidencia
            A->>T: Enviar Mensaje
            A->>T: Enviar Foto
            T->>U: 🚨 Notificación
            A->>A: Registrar en Log
        else Cooldown Activo
            A-->>S: Alerta Omitida
        end
    else Score <= 0.7
        S->>S: Continuar Monitoreo
    end
```

## 6. Estructura de Archivos del Proyecto

```
Model-Bullying/
├── 📄 main.py                 # Aplicación principal
├── 📄 config.py              # Gestión de configuración
├── 📄 camera_capture.py      # Captura de video Tapo
├── 📄 bullying_detector.py   # Detección con IA
├── 📄 alert_system.py        # Sistema de alertas
├── 📄 test_camera.py         # Test de conexión
├── 📄 test_credentials.py    # Test de credenciales
├── 📄 setup.py              # Instalación automática
├── 📄 requirements.txt       # Dependencias Python
├── 📄 config.yaml           # Configuración del sistema
├── 📄 README.md             # Documentación
├── 📁 models/               # Modelos YOLO
│   ├── yolov8n.pt          # Modelo general
│   └── weapon_detection.pt  # Modelo de armas
├── 📁 temp/                 # Archivos temporales
└── 📄 incidents.log         # Registro de incidentes
```
