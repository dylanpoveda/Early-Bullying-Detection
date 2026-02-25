import yaml
import os

class Config:
    def __init__(self, config_path="config.yaml"):
        self.config_path = config_path
        self.load_config()
    
    def load_config(self):
        if os.path.exists(self.config_path):
            with open(self.config_path, 'r', encoding='utf-8') as file:
                config = yaml.safe_load(file)
        else:
            config = self.default_config()
            self.save_config(config)
        
        # Cámara Tapo C211
        self.camera_ip = config.get('camera', {}).get('ip', 'ip')
        self.camera_user = config.get('camera', {}).get('username', 'user')
        self.camera_pass = config.get('camera', {}).get('password', 'pass')
        
        # Modelos YOLO
        self.yolo_model = config.get('models', {}).get('yolo_path', 'yolov8n.pt')
        self.weapon_model = config.get('models', {}).get('weapon_path', 'weapon_detection.pt')
        
        # Alertas
        self.telegram_token = config.get('alerts', {}).get('telegram_token', '')
        self.telegram_chat_id = config.get('alerts', {}).get('telegram_chat_id', '')
        
        # Detección
        detection_config = config.get('detection', {})
        self.confidence_threshold = detection_config.get('confidence', 0.5)
        self.violence_threshold = detection_config.get('violence_score', 0.7)
        self.frame_skip = detection_config.get('frame_skip', 2)
        self.person_alert = detection_config.get('person_alert', False)
        self.weapon_alert = detection_config.get('weapon_alert', True)
        self.weapon_cooldown = detection_config.get('weapon_cooldown', 15)
        self.min_consecutive_detections = detection_config.get('min_consecutive_detections', 7)
        self.detection_window = detection_config.get('detection_window', 10)
        
        # AWS DynamoDB (opcional)
        aws_config = config.get('aws', {})
        self.camera_location = aws_config.get('camera_location', 'default')
        self.camera_id = aws_config.get('camera_id', 'cam_001')
    
    def default_config(self):
        return {
            'camera': {
                'ip': 'ip',
                'username': 'user',
                'password': 'pass',
                'rtsp_port': 554
            },
            'models': {
                'yolo_path': 'models/yolov8n.pt',
                'weapon_path': 'models/weapon_detection.pt'
            },
            'alerts': {
                'telegram_token': 'token',
                'telegram_chat_id': 'id'
            },
            'detection': {
                'confidence': 0.5,
                'violence_score': 0.7,
                'frame_skip': 2,
                'person_alert': False,
                'weapon_alert': True,
                'weapon_cooldown': 15
            }
        }
    
    def save_config(self, config):
        with open(self.config_path, 'w', encoding='utf-8') as file:
            yaml.dump(config, file, default_flow_style=False, allow_unicode=True)