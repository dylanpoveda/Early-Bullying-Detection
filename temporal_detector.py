import cv2
import numpy as np
import torch
from collections import deque
from torchvision import transforms
from train_lstm_model import BullyingLSTM
from ultralytics import YOLO
from config import Config

class TemporalBullyingDetector:
    def __init__(self, config: Config):
        self.config = config
        self.sequence_length = 16
        self.frame_buffer = deque(maxlen=self.sequence_length)
        
        # Suavizado temporal para reducir falsos positivos
        self.prediction_buffer = deque(maxlen=5)  # Últimas 5 predicciones
        
        # Detección repetitiva de bullying
        self.bullying_detection_buffer = deque(maxlen=config.detection_window)  # Últimas N detecciones
        self.min_consecutive_detections = config.min_consecutive_detections  # Mínimo para confirmar
        
        # Cargar YOLO para detección de personas
        self.yolo = YOLO(config.yolo_model)
        
        # Cargar modelo LSTM
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = BullyingLSTM().to(self.device)
        self.model.load_state_dict(torch.load('models\experiment_5_regularization_best.pth', map_location=self.device))
        self.model.eval()
        
        # Transformaciones
        self.transform = transforms.Compose([
            transforms.ToPILImage(),
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
        
        print("Detector temporal LSTM cargado")
    
    def detect_violence(self, frame):
        """Detecta violencia analizando secuencia temporal"""
        
        results = {
            'violence_detected': False,
            'confidence': 0.0,
            'bullying_type': 'temporal_analysis',
            'people_count': 0,
            'people_boxes': []
        }
        
        # Detectar personas con YOLO
        yolo_results = self.yolo(frame, verbose=False)
        people_boxes = []
        
        for result in yolo_results:
            boxes = result.boxes
            for box in boxes:
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                
                # Clase 0 = persona en COCO dataset
                if cls == 0 and conf > self.config.confidence_threshold:
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    people_boxes.append({
                        'box': [int(x1), int(y1), int(x2), int(y2)],
                        'confidence': conf
                    })
        
        results['people_count'] = len(people_boxes)
        results['people_boxes'] = people_boxes
        
        # Agregar frame al buffer
        frame_resized = cv2.resize(frame, (224, 224))
        self.frame_buffer.append(frame_resized)
        
        # Esperar a tener secuencia completa
        if len(self.frame_buffer) < self.sequence_length:
            return results
        
        # Preparar secuencia
        sequence = []
        for f in self.frame_buffer:
            frame_tensor = self.transform(f)
            sequence.append(frame_tensor)
        
        sequence_tensor = torch.stack(sequence).unsqueeze(0).to(self.device)
        
        # Predicción
        with torch.no_grad():
            outputs = self.model(sequence_tensor)
            probabilities = torch.softmax(outputs, dim=1)
            
            # Clase 0 = bullying, Clase 1 = normal
            bullying_prob = probabilities[0][0].item()
            normal_prob = probabilities[0][1].item()
        
        # Suavizado temporal: promediar últimas predicciones
        self.prediction_buffer.append(bullying_prob)
        avg_bullying_prob = sum(self.prediction_buffer) / len(self.prediction_buffer)
        
        # Detectar si supera umbral individual
        is_bullying = avg_bullying_prob > self.config.violence_threshold
        
        # Agregar a buffer de detecciones repetitivas
        self.bullying_detection_buffer.append(is_bullying)
        
        # Contar detecciones positivas en el buffer
        bullying_count = sum(self.bullying_detection_buffer)
        
        # Solo confirmar bullying si hay detecciones repetitivas
        confirmed_bullying = (len(self.bullying_detection_buffer) == self.config.detection_window and 
                             bullying_count >= self.min_consecutive_detections)
        #print("Confirmed_bulllying",confirmed_bullying)
        results['confidence'] = avg_bullying_prob
        results['violence_detected'] = confirmed_bullying
        results['bullying_count'] = bullying_count
        results['detection_ratio'] = f"{bullying_count}/{len(self.bullying_detection_buffer)}"
        
        return results
    
    def draw_detections(self, frame, results):
        """Dibuja detecciones en el frame"""
        annotated_frame = frame.copy()
        
        # Dibujar cuadros de personas detectadas
        for person in results.get('people_boxes', []):
            x1, y1, x2, y2 = person['box']
            conf = person['confidence']
            
            # Color según estado de bullying
            if results['violence_detected']:
                color = (0, 0, 255)  # Rojo si hay bullying
            else:
                color = (0, 255, 0)  # Verde si es normal
            
            # Dibujar rectángulo
            cv2.rectangle(annotated_frame, (x1, y1), (x2, y2), color, 2)
            
            # Etiqueta
            label = f"Persona {conf:.2f}"
            # cv2.putText(annotated_frame, label, (x1, y1 - 10),
            #            cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
        
        # Barra de progreso del buffer
        buffer_progress = len(self.frame_buffer) / self.sequence_length
        bar_width = int(300 * buffer_progress)
       # cv2.rectangle(annotated_frame, (10, 150), (10 + bar_width, 170), (0, 255, 0), -1)
        #cv2.rectangle(annotated_frame, (10, 150), (310, 170), (255, 255, 255), 2)
        #cv2.putText(annotated_frame, f"Buffer: {len(self.frame_buffer)}/{self.sequence_length}", 
       #            (10, 145), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Barra de detecciones repetitivas
        detection_ratio = results.get('detection_ratio', '0/0')
        bullying_count = results.get('bullying_count', 0)
        #cv2.putText(annotated_frame, f"Detecciones: {detection_ratio}", 
        #          (10, 195), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Barra visual de detecciones
        if len(self.bullying_detection_buffer) > 0:
            detection_bar_width = int(300 * bullying_count / len(self.bullying_detection_buffer))
            bar_color = (0, 0, 255) if bullying_count >= self.min_consecutive_detections else (255, 165, 0)
            #cv2.rectangle(annotated_frame, (10, 200), (10 + detection_bar_width, 220), bar_color, -1)
            #cv2.rectangle(annotated_frame, (10, 200), (310, 220), (255, 255, 255), 2)
        
        # Resultado
        if len(self.frame_buffer) == self.sequence_length:
            if results['violence_detected']:
                text = f"BULLYING CONFIRMADO: {results['confidence']:.2f}"
                color = (0, 0, 255)
            else:
                text = ""
                color = (0, 255, 0)
            
            cv2.putText(annotated_frame, text, (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, color, 2)
            
            # Advertencia si está acumulando detecciones
            if bullying_count >= 5 and not results['violence_detected']:
                cv2.putText(annotated_frame, "POSIBLE BULLYING - Monitoreando...", (10, 110), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 165, 255), 2)
        else:
            cv2.putText(annotated_frame, "Recopilando secuencia...", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        
        return annotated_frame