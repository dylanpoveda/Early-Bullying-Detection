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
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose()
        
        # Cargar modelo de armas si existe
        try:
            self.weapon_model = YOLO(config.weapon_model)
        except:
            print("Modelo de armas no encontrado, usando detección general")
    
    def detect_violence(self, frame):
        """Detecta signos de violencia en el frame"""
        results = {
            'violence_detected': False,
            'confidence': 0.0,
            'weapons': [],
            'aggressive_poses': [],
            'people_count': 0
        }
        
        # Detección de personas y objetos
        detections = self.yolo_model(frame)
        
        people_boxes = []
        for detection in detections[0].boxes:
            if detection.cls == 0:  # Clase 'person' en COCO
                people_boxes.append(detection.xyxy[0].cpu().numpy())
                results['people_count'] += 1
        
        # Detección de armas si el modelo está disponible
        if self.weapon_model:
            weapon_detections = self.weapon_model(frame)
            for detection in weapon_detections[0].boxes:
                if detection.conf > self.config.confidence_threshold:
                    results['weapons'].append({
                        'bbox': detection.xyxy[0].cpu().numpy(),
                        'confidence': float(detection.conf)
                    })
        
        # Análisis de poses agresivas
        aggressive_score = self._analyze_poses(frame, people_boxes)
        
        # Análisis de proximidad y movimientos bruscos
        proximity_score = self._analyze_proximity(people_boxes)
        
        # Calcular score final de violencia
        violence_score = (aggressive_score * 0.4 + 
                         proximity_score * 0.3 + 
                         len(results['weapons']) * 0.3)
        
        results['confidence'] = min(violence_score, 1.0)
        results['violence_detected'] = violence_score > self.config.violence_threshold
        
        return results
    
    def _analyze_poses(self, frame, people_boxes):
        """Analiza poses corporales para detectar agresividad"""
        if len(people_boxes) == 0:
            return 0.0
        
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        pose_results = self.pose.process(rgb_frame)
        
        aggressive_score = 0.0
        
        if pose_results.pose_landmarks:
            landmarks = pose_results.pose_landmarks.landmark
            
            # Detectar brazos levantados (posible agresión)
            left_shoulder = landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER]
            left_wrist = landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST]
            right_shoulder = landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER]
            right_wrist = landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST]
            
            # Si las muñecas están por encima de los hombros
            if (left_wrist.y < left_shoulder.y or right_wrist.y < right_shoulder.y):
                aggressive_score += 0.3
            
            # Detectar postura de confrontación
            nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
            left_hip = landmarks[self.mp_pose.PoseLandmark.LEFT_HIP]
            right_hip = landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
            
            # Postura inclinada hacia adelante
            hip_center_y = (left_hip.y + right_hip.y) / 2
            if nose.y < hip_center_y - 0.1:
                aggressive_score += 0.2
        
        return min(aggressive_score, 1.0)
    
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
                if distance < 100:  # Píxeles
                    proximity_score += 0.4
        
        return min(proximity_score, 1.0)
    
    def draw_detections(self, frame, results):
        """Dibuja las detecciones en el frame"""
        annotated_frame = frame.copy()
        
        # Dibujar armas detectadas
        for weapon in results['weapons']:
            bbox = weapon['bbox'].astype(int)
            cv2.rectangle(annotated_frame, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (0, 0, 255), 2)
            cv2.putText(annotated_frame, f"Arma: {weapon['confidence']:.2f}", 
                       (bbox[0], bbox[1] - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
        # Indicador de violencia
        if results['violence_detected']:
            cv2.putText(annotated_frame, f"VIOLENCIA DETECTADA: {results['confidence']:.2f}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        return annotated_frame