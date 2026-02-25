import cv2
import numpy as np
from ultralytics import YOLO
from config import Config

class BullyingDetector:
    def __init__(self, config: Config):
        self.config = config
        self.yolo_model = YOLO(config.yolo_model)
        self.weapon_model = None
        
        # Clases de objetos peligrosos en COCO dataset
        self.dangerous_objects = {
            43: 'knife',      # Cuchillo
            44: 'spoon',      # Cuchara (puede ser peligrosa)
            45: 'bowl',       # Tazón (objeto contundente)
            46: 'banana',     # Banana (puede simular arma)
            47: 'apple',      # Manzana (objeto arrojadizo)
            48: 'sandwich',   # Sándwich
            49: 'orange',     # Naranja (objeto arrojadizo)
            50: 'broccoli',   # Brócoli
            51: 'carrot',     # Zanahoria
            52: 'hot dog',    # Hot dog
            53: 'pizza',      # Pizza
            54: 'donut',      # Dona
            55: 'cake',       # Pastel
            # Añadir más objetos según necesidad
        }
        
        # Cargar modelo de armas si existe
        try:
            self.weapon_model = YOLO(config.weapon_model)
        except:
            print("Modelo de armas no encontrado, usando detección de objetos peligrosos")
    
    def detect_violence(self, frame):
        """Detecta signos de violencia en el frame"""
        results = {
            'violence_detected': False,
            'confidence': 0.0,
            'weapons': [],
            'people_count': 0
        }
        
        # Detección de personas y objetos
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
        
        # Combinar objetos peligrosos detectados
        results['weapons'] = dangerous_objects_detected
        
        # Detección de armas si el modelo está disponible
        if self.weapon_model:
            weapon_detections = self.weapon_model(frame)
            for detection in weapon_detections[0].boxes:
                if detection.conf > self.config.confidence_threshold:
                    results['weapons'].append({
                        'name': 'weapon',
                        'bbox': detection.xyxy[0].cpu().numpy(),
                        'confidence': float(detection.conf),
                        'class_id': 999  # ID especial para armas
                    })
        
        # Análisis de proximidad
        proximity_score = self._analyze_proximity(people_boxes)
        
        # Calcular score final de violencia (simplificado)
        violence_score = (proximity_score * 0.6 + len(results['weapons']) * 0.4)
        
        results['confidence'] = min(violence_score, 1.0)
        results['violence_detected'] = violence_score > self.config.violence_threshold
        
        return results
    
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
                    proximity_score += 0.5
        
        return min(proximity_score, 1.0)
    
    def draw_detections(self, frame, results):
        """Dibuja las detecciones en el frame"""
        annotated_frame = frame.copy()
        
        # Dibujar objetos peligrosos detectados
        for weapon in results['weapons']:
            bbox = weapon['bbox'].astype(int)
            name = weapon.get('name', 'objeto')
            confidence = weapon['confidence']
            
            # Color rojo para objetos peligrosos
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