import asyncio
import time
from datetime import datetime
import cv2
import os
import json
from telegram import Bot
from config import Config
from dynamodb_handler import DynamoDBHandler

class AlertSystem:
    def __init__(self, config: Config):
        self.config = config
        self.bot = None
        self.last_alert_time = 0
        self.last_weapon_alert_time = 0  # Para alertas de armas
        self.alert_cooldown = 30  # 30 segundos entre alertas de violencia
        
        # Crear carpetas para evidencias
        self.evidence_dir = 'detections_evidence'
        self.images_dir = os.path.join(self.evidence_dir, 'images')
        self.videos_dir = os.path.join(self.evidence_dir, 'videos')
        self.logs_dir = os.path.join(self.evidence_dir, 'logs')
        
        for directory in [self.evidence_dir, self.images_dir, self.videos_dir, self.logs_dir]:
            if not os.path.exists(directory):
                os.makedirs(directory)
                print(f"✓ Carpeta creada: {directory}")
        
        # Contador de detecciones
        self.detection_counter = self._load_detection_counter()
        
        # Inicializar DynamoDB handler
        self.dynamodb = None
        if os.getenv('AWS_ACCESS_KEY_ID') and os.getenv('AWS_SECRET_ACCESS_KEY'):
            try:
                table_name = os.getenv('DYNAMODB_TABLE_NAME', 'BullyingDetections')
                region = os.getenv('AWS_REGION', 'us-east-1')
                self.dynamodb = DynamoDBHandler(table_name=table_name, region_name=region)
                print("✓ DynamoDB habilitado")
            except Exception as e:
                print(f"⚠️ DynamoDB no disponible: {e}")
                self.dynamodb = None
        else:
            print("⚠️ Credenciales AWS no configuradas - DynamoDB deshabilitado")
        
        if config.telegram_token:
            self.bot = Bot(token=config.telegram_token)
    
    async def send_weapon_alert(self, detection_results, frame=None):
        """Envía alerta cuando se detecta un objeto peligroso"""
        current_time = time.time()
        
        # Evitar spam de alertas de armas
        if current_time - self.last_weapon_alert_time < self.config.weapon_cooldown:
            return
        
        self.last_weapon_alert_time = current_time
        
        if not self.bot:
            print("ALERTA: Objeto peligroso detectado pero Telegram no configurado")
            return
        
        try:
            # Crear mensaje de alerta
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            message = f"OBJETO PELIGROSO DETECTADO\n\n"
            message += f"Fecha: {timestamp}\n"
            message += f"Objetos detectados: {len(detection_results['weapons'])}\n"
            
            # Listar objetos detectados
            for weapon in detection_results['weapons']:
                name = weapon.get('name', 'objeto')
                confidence = weapon['confidence']
                message += f"- {name.upper()}: {confidence:.2f}\n"
            
            # Enviar mensaje
            await self.bot.send_message(
                chat_id=self.config.telegram_chat_id,
                text=message
            )
            
            # Enviar imagen si está disponible
            if frame is not None:
                image_path = self._save_evidence_image(frame)
                if image_path:
                    with open(image_path, 'rb') as photo:
                        await self.bot.send_photo(
                            chat_id=self.config.telegram_chat_id,
                            photo=photo,
                            caption="Objeto peligroso detectado en camara"
                        )
                    os.remove(image_path)  # Limpiar imagen temporal
            
            print(f"EXITO: Alerta de objeto peligroso enviada: {timestamp}")
            
        except Exception as e:
            print(f"ERROR: Error enviando alerta de objeto peligroso: {e}")
    async def send_alert(self, detection_results, frame=None):
        """Envía alerta de violencia detectada y guarda evidencia"""
        current_time = time.time()
        
        # Evitar spam de alertas
        if current_time - self.last_alert_time < self.alert_cooldown:
            time_remaining = int(self.alert_cooldown - (current_time - self.last_alert_time))
            print(f"   ⏳ Cooldown activo: {time_remaining}s restantes")
            return
        
        self.last_alert_time = current_time
        
        # Guardar evidencia permanentemente
        permanent_image_path = None
        if frame is not None:
            permanent_image_path = self._save_evidence_image(frame, permanent=True)
        
        # Guardar registro detallado en JSON
        self._save_detection_log(detection_results, permanent_image_path)
        
        if not self.bot:
            print("⚠️ ALERTA: Violencia detectada pero Telegram no configurado")
            print(f"   💾 Evidencia guardada localmente: {permanent_image_path}")
            return
        
        try:
            # Crear mensaje de alerta
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            detection_ratio = detection_results.get('detection_ratio', 'N/A')
            message = f"⚠️ BULLYING DETECTADO #{self.detection_counter}\n\n"
            message += f"Fecha: {timestamp}\n"
            message += f"Confianza: {detection_results['confidence']:.2f}\n"
            message += f"Detecciones: {detection_ratio}\n"
            message += f"Personas detectadas: {detection_results['people_count']}\n"
            
            if detection_results.get('weapons', []):
                message += f"Armas detectadas: {len(detection_results['weapons'])}\n"
            
            print(f"   📤 Enviando mensaje a Telegram...")
            
            # Enviar mensaje
            await self.bot.send_message(
                chat_id=self.config.telegram_chat_id,
                text=message
            )
            
            print(f"   ✅ Mensaje enviado")
            
            # Enviar imagen si está disponible
            if permanent_image_path and os.path.exists(permanent_image_path):
                print(f"   📷 Enviando imagen...")
                with open(permanent_image_path, 'rb') as photo:
                    await self.bot.send_photo(
                        chat_id=self.config.telegram_chat_id,
                        photo=photo,
                        caption=f"Evidencia del incidente #{self.detection_counter}"
                    )
                print(f"   ✅ Imagen enviada")
            
            print(f"✅ Alerta enviada a Telegram: {timestamp}")
            
        except Exception as e:
            print(f"❌ Error enviando alerta: {e}")
            import traceback
            traceback.print_exc()
    
    def _load_detection_counter(self):
        """Carga el contador de detecciones desde archivo"""
        counter_file = os.path.join(self.evidence_dir, 'detection_counter.json')
        try:
            if os.path.exists(counter_file):
                with open(counter_file, 'r') as f:
                    data = json.load(f)
                    return data.get('counter', 0)
        except Exception as e:
            print(f"Error cargando contador: {e}")
        return 0
    
    def _save_detection_counter(self):
        """Guarda el contador de detecciones en archivo"""
        counter_file = os.path.join(self.evidence_dir, 'detection_counter.json')
        try:
            with open(counter_file, 'w') as f:
                json.dump({'counter': self.detection_counter}, f)
        except Exception as e:
            print(f"Error guardando contador: {e}")
    
    def _save_evidence_image(self, frame, permanent=False):
        """Guarda imagen de evidencia"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if permanent:
                # Guardar permanentemente con ID único
                self.detection_counter += 1
                self._save_detection_counter()
                
                image_filename = f"detection_{self.detection_counter:04d}_{timestamp}.jpg"
                image_path = os.path.join(self.images_dir, image_filename)
                cv2.imwrite(image_path, frame)
                print(f"   💾 Evidencia guardada: {image_filename}")
                return image_path
            else:
                # Guardar temporalmente para Telegram
                if not os.path.exists('temp'):
                    os.makedirs('temp')
                image_path = f"temp/evidence_{timestamp}.jpg"
                cv2.imwrite(image_path, frame)
                return image_path
                
        except Exception as e:
            print(f"Error guardando evidencia: {e}")
            return None
    
    def _save_detection_log(self, detection_results, image_path):
        """Guarda registro detallado de la detección en JSON y DynamoDB"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            date_str = datetime.now().strftime("%Y%m%d")
            
            log_data = {
                'detection_id': self.detection_counter,
                'timestamp': timestamp,
                'confidence': detection_results['confidence'],
                'detection_ratio': detection_results.get('detection_ratio', 'N/A'),
                'people_count': detection_results['people_count'],
                'weapons_count': len(detection_results.get('weapons', [])),
                'image_path': image_path,
                'bullying_type': detection_results.get('bullying_type', 'temporal_analysis'),
                'location': self.config.camera_location if hasattr(self.config, 'camera_location') else 'default',
                'camera_id': self.config.camera_id if hasattr(self.config, 'camera_id') else 'cam_001'
            }
            
            # Guardar en archivo JSON diario (local)
            log_filename = f"detections_{date_str}.json"
            log_filepath = os.path.join(self.logs_dir, log_filename)
            
            # Cargar logs existentes o crear nuevo
            logs = []
            if os.path.exists(log_filepath):
                with open(log_filepath, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
            
            logs.append(log_data)
            
            # Guardar logs actualizados
            with open(log_filepath, 'w', encoding='utf-8') as f:
                json.dump(logs, f, indent=2, ensure_ascii=False)
            
            print(f"   📝 Log local guardado: {log_filename}")
            
            # Guardar en DynamoDB si está disponible
            if self.dynamodb:
                success = self.dynamodb.save_detection(log_data)
                if success:
                    print(f"   ☁️ Detección guardada en DynamoDB")
                else:
                    print(f"   ⚠️ No se pudo guardar en DynamoDB (guardado local OK)")
            
        except Exception as e:
            print(f"Error guardando log detallado: {e}")
    
    def log_incident(self, detection_results):
        """Registra incidente en archivo de log de texto (legacy)"""
        try:
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            log_entry = f"{timestamp} - Violencia: {detection_results['confidence']:.2f} - "
            log_entry += f"Personas: {detection_results['people_count']} - "
            log_entry += f"Armas: {len(detection_results.get('weapons', []))}\n"
            
            with open('incidents.log', 'a') as log_file:
                log_file.write(log_entry)
                
        except Exception as e:
            print(f"Error registrando incidente: {e}")
    
    async def test_connection(self):
        """Prueba la conexión con Telegram"""
        if not self.bot:
            return False
        
        try:
            await self.bot.send_message(
                chat_id=self.config.telegram_chat_id,
                text="🤖 Sistema de detección de bullying iniciado correctamente"
            )
            return True
        except Exception as e:
            print(f"Error probando conexión Telegram: {e}")
            return False