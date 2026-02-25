import cv2
import numpy as np
from ultralytics import YOLO
import mediapipe as mp
from config import Config

class HybridBullyingDetector:
    def __init__(self, config: Config):
        self.config = config
        
        # YOLO general para detección de personas y objetos
        self.yolo_general = YOLO(config.yolo_model)
        
        # Modelo personalizado de bullying
        self.bullying_model = None
        self._load_bullying_model()
        
        # MediaPipe para poses
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            min_detection_confidence=0.5
        )
    
    def _load_bullying_model(self):
        """Carga el modelo personalizado de bullying"""
        try:
            self.bullying_model = YOLO('runs/detect/bullying_model/weights/best.pt')
            print("Modelo personalizado de bullying cargado")
        except:
            print("Modelo personalizado no encontrado, usando solo YOLO general")
    
    def detect_violence(self, frame):
        """Detecta violencia usando modelo híbrido"""
        results = {
            'violence_detected': False,
            'confidence': 0.0,
            'bullying_type': None,
            'weapons': [],
            'people_count': 0
        }
        
        # 1. Detección con modelo personalizado de bullying
        bullying_score = 0.0
        if self.bullying_model:
            bullying_results = self.bullying_model(frame, verbose=False)
            
            for detection in bullying_results[0].boxes:
                class_id = int(detection.cls)
                confidence = float(detection.conf)
                
                # Clase 0 = bullying, Clase 1 = normal
                if class_id == 0 and confidence > self.config.confidence_threshold:
                    bullying_score = confidence
                    results['bullying_type'] = 'detected'
        
        # 2. Detección de personas con YOLO general
        general_results = self.yolo_general(frame, verbose=False)
        people_boxes = []
        
        for detection in general_results[0].boxes:
            class_id = int(detection.cls)
            if class_id == 0:  # Persona
                people_boxes.append(detection.xyxy[0].cpu().numpy())
                results['people_count'] += 1
        
        # 3. Análisis de poses con MediaPipe
        pose_score = self._analyze_poses(frame)
        
        # 4. Análisis de proximidad
        proximity_score = self._analyze_proximity(people_boxes)
        
        # 5. Calcular score final combinado
        violence_score = (
            bullying_score * 0.5 +      # Modelo personalizado (50%)
            pose_score * 0.3 +           # Poses agresivas (30%)
            proximity_score * 0.2        # Proximidad (20%)
        )
        
        results['confidence'] = min(violence_score, 1.0)
        results['violence_detected'] = violence_score > self.config.violence_threshold
        
        return results
    
    def _analyze_poses(self, frame):
        """Analiza poses corporales"""
        try:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pose_results = self.pose.process(rgb_frame)
            
            if not pose_results.pose_landmarks:
                return 0.0
            
            landmarks = pose_results.pose_landmarks.landmark
            aggressive_score = 0.0
            
            left_shoulder = landmarks[11]
            right_shoulder = landmarks[12]
            left_wrist = landmarks[15]
            right_wrist = landmarks[16]
            
            # Brazos levantados
            if left_wrist.y < left_shoulder.y:
                aggressive_score += 0.3
            if right_wrist.y < right_shoulder.y:
                aggressive_score += 0.3
            
            return min(aggressive_score, 1.0)
        except:
            return 0.0
    
    def _analyze_proximity(self, people_boxes):
        """Analiza proximidad entre personas"""
        if len(people_boxes) < 2:
            return 0.0
        
        proximity_score = 0.0
        
        for i in range(len(people_boxes)):
            for j in range(i + 1, len(people_boxes)):
                box1 = people_boxes[i]
                box2 = people_boxes[j]
                
                center1 = [(box1[0] + box1[2]) / 2, (box1[1] + box1[3]) / 2]
                center2 = [(box2[0] + box2[2]) / 2, (box2[1] + box2[3]) / 2]
                
                distance = np.sqrt((center1[0] - center2[0])**2 + (center1[1] - center2[1])**2)
                
                if distance < 100:
                    proximity_score += 0.5
        
        return min(proximity_score, 1.0)
    
    def draw_detections(self, frame, results):
        """Dibuja detecciones en el frame"""
        annotated_frame = frame.copy()
        
        # Indicador de violencia
        if results['violence_detected']:
            text = f"BULLYING DETECTADO: {results['confidence']:.2f}"
            cv2.putText(annotated_frame, text, (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            
            if results['bullying_type']:
                cv2.putText(annotated_frame, "Modelo Personalizado", (10, 70), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        
        # Contador de personas
        cv2.putText(annotated_frame, f"Personas: {results['people_count']}", 
                   (10, 110), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return annotated_frame