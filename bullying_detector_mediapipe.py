import cv2
import numpy as np
from ultralytics import YOLO
import mediapipe as mp
from config import Config

class BullyingDetector:
    def __init__(self, config: Config):
        self.config = config
        self.yolo_model = YOLO(config.yolo_model)
        self.weapon_model = None
        
        # Inicializar MediaPipe
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            enable_segmentation=False,
            min_detection_confidence=0.5
        )
        
        # Clases de objetos peligrosos en COCO dataset
        self.dangerous_objects = {
            43: 'knife',
            44: 'spoon',
            45: 'bowl',
            46: 'banana',
            47: 'apple'
        }
        
        # Cargar modelo de armas si existe
        try:
            self.weapon_model = YOLO(config.weapon_model)
        except:
            print("Modelo de armas no encontrado, usando detección con MediaPipe")
    
    def detect_violence(self, frame):
        """Detecta signos de violencia en el frame"""
        results = {
            'violence_detected': False,
            'confidence': 0.0,
            'weapons': [],
            'aggressive_poses': [],
            'people_count': 0
        }
        
        # Detección de personas y objetos con YOLO
        detections = self.yolo_model(frame)
        
        people_boxes = []
        dangerous_objects_detected = []
        
        for detection in detections[0].boxes:
            class_id = int(detection.cls)
            confidence = float(detection.conf)
            
            if class_id == 0:  # Clase 'person' en COCO
                people_boxes.append(detection.xyxy[0].cpu().numpy())
                results['people_count'] += 1
            
            # Detectar objetos peligrosos
            elif class_id in self.dangerous_objects and confidence > self.config.confidence_threshold:
                dangerous_objects_detected.append({
                    'name': self.dangerous_objects[class_id],
                    'bbox': detection.xyxy[0].cpu().numpy(),
                    'confidence': confidence,
                    'class_id': class_id
                })
        
        results['weapons'] = dangerous_objects_detected
        
        # Análisis de poses agresivas con MediaPipe
        aggressive_score = self._analyze_poses(frame)
        
        # Análisis de proximidad
        proximity_score = self._analyze_proximity(people_boxes)
        
        # Calcular score final de violencia
        violence_score = (
            aggressive_score * 0.4 + 
            proximity_score * 0.3 + 
            len(results['weapons']) * 0.3
        )
        
        results['confidence'] = min(violence_score, 1.0)
        results['violence_detected'] = violence_score > self.config.violence_threshold
        
        return results
    
    def _analyze_poses(self, frame):
        """Analiza poses corporales para detectar agresividad"""
        try:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pose_results = self.pose.process(rgb_frame)
            
            if not pose_results.pose_landmarks:
                return 0.0
            
            landmarks = pose_results.pose_landmarks.landmark
            aggressive_score = 0.0
            
            # Obtener puntos clave
            left_shoulder = landmarks[11]
            right_shoulder = landmarks[12]
            left_wrist = landmarks[15]
            right_wrist = landmarks[16]
            nose = landmarks[0]
            left_hip = landmarks[23]
            right_hip = landmarks[24]
            
            # Detectar brazos levantados (posible agresión)
            if left_wrist.y < left_shoulder.y:
                aggressive_score += 0.2
            if right_wrist.y < right_shoulder.y:
                aggressive_score += 0.2
            
            # Detectar postura inclinada hacia adelante
            hip_center_y = (left_hip.y + right_hip.y) / 2
            if nose.y < hip_center_y - 0.1:
                aggressive_score += 0.3
            
            # Detectar brazos extendidos (empujón)
            shoulder_width = abs(left_shoulder.x - right_shoulder.x)
            left_arm_extended = abs(left_wrist.x - left_shoulder.x) > shoulder_width * 1.5
            right_arm_extended = abs(right_wrist.x - right_shoulder.x) > shoulder_width * 1.5
            
            if left_arm_extended or right_arm_extended:
                aggressive_score += 0.2
            
            return min(aggressive_score, 1.0)
            
        except Exception as e:
            print(f"Error en análisis de poses: {e}")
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
                
                # Calcular distancia entre centros
                center1 = [(box1[0] + box1[2]) / 2, (box1[1] + box1[3]) / 2]
                center2 = [(box2[0] + box2[2]) / 2, (box2[1] + box2[3]) / 2]
                
                distance = np.sqrt((center1[0] - center2[0])**2 + (center1[1] - center2[1])**2)
                
                # Si están muy cerca, aumentar score
                if distance < 100:
                    proximity_score += 0.5
        
        return min(proximity_score, 1.0)
    
    def draw_detections(self, frame, results):
        """Dibuja las detecciones en el frame"""
        annotated_frame = frame.copy()
        
        # Dibujar poses con MediaPipe
        try:
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pose_results = self.pose.process(rgb_frame)
            
            if pose_results.pose_landmarks:
                mp_drawing = mp.solutions.drawing_utils
                mp_drawing.draw_landmarks(
                    annotated_frame, 
                    pose_results.pose_landmarks, 
                    self.mp_pose.POSE_CONNECTIONS
                )
        except:
            pass
        
        # Dibujar objetos peligrosos detectados
        for weapon in results['weapons']:
            bbox = weapon['bbox'].astype(int)
            name = weapon.get('name', 'objeto')
            confidence = weapon['confidence']
            
            cv2.rectangle(annotated_frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (0, 0, 255), 2)
            cv2.putText(annotated_frame, f"{name}: {confidence:.2f}", 
                       (bbox[0], bbox[1] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
        # Indicador de violencia
        if results['violence_detected']:
            cv2.putText(annotated_frame, f"VIOLENCIA DETECTADA: {results['confidence']:.2f}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        # Contador de personas
        cv2.putText(annotated_frame, f"Personas: {results['people_count']}", 
                   (10, 70), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return annotated_frame