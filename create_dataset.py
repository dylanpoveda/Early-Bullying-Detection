import cv2
import os
from ultralytics import YOLO

class DatasetCreator:
    def __init__(self):
        self.model = YOLO('models/yolov8n.pt')
        self.class_names = {
            0: 'person',
            1: 'fighting', 
            2: 'weapon',
            3: 'aggressive_pose'
        }
    
    def extract_frames_from_video(self, video_path, output_dir, frame_interval=30):
        """Extrae frames de un video para crear dataset"""
        os.makedirs(output_dir, exist_ok=True)
        
        cap = cv2.VideoCapture(video_path)
        frame_count = 0
        saved_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Guardar cada N frames
            if frame_count % frame_interval == 0:
                filename = f"frame_{saved_count:06d}.jpg"
                cv2.imwrite(os.path.join(output_dir, filename), frame)
                saved_count += 1
                print(f"Frame guardado: {filename}")
            
            frame_count += 1
        
        cap.release()
        print(f"Extraídos {saved_count} frames de {video_path}")
    
    def auto_label_images(self, images_dir, labels_dir):
        """Etiqueta automáticamente imágenes usando YOLO base"""
        os.makedirs(labels_dir, exist_ok=True)
        
        for image_file in os.listdir(images_dir):
            if image_file.endswith(('.jpg', '.jpeg', '.png')):
                image_path = os.path.join(images_dir, image_file)
                
                # Detectar objetos
                results = self.model(image_path)
                
                # Crear archivo de etiquetas
                label_file = image_file.replace('.jpg', '.txt').replace('.jpeg', '.txt').replace('.png', '.txt')
                label_path = os.path.join(labels_dir, label_file)
                
                with open(label_path, 'w') as f:
                    for detection in results[0].boxes:
                        class_id = int(detection.cls)
                        confidence = float(detection.conf)
                        
                        # Solo personas con alta confianza
                        if class_id == 0 and confidence > 0.7:
                            # Convertir coordenadas a formato YOLO
                            x1, y1, x2, y2 = detection.xyxy[0].cpu().numpy()
                            img_h, img_w = results[0].orig_shape
                            
                            x_center = (x1 + x2) / 2 / img_w
                            y_center = (y1 + y2) / 2 / img_h
                            width = (x2 - x1) / img_w
                            height = (y2 - y1) / img_h
                            
                            f.write(f"0 {x_center:.6f} {y_center:.6f} {width:.6f} {height:.6f}\n")
                
                print(f"Etiquetado: {image_file}")

def create_bullying_dataset():
    """Función principal para crear dataset"""
    creator = DatasetCreator()
    
    print("CREADOR DE DATASET DE BULLYING")
    print("=" * 40)
    
    choice = input("¿Tienes videos de bullying? (s/n): ")
    
    if choice.lower() == 's':
        video_path = input("Ruta del video: ")
        if os.path.exists(video_path):
            creator.extract_frames_from_video(
                video_path, 
                "dataset/train/images", 
                frame_interval=60  # 1 frame cada 2 segundos
            )
            
            # Auto-etiquetar
            creator.auto_label_images(
                "dataset/train/images",
                "dataset/train/labels"
            )
            
            print("Dataset creado automáticamente!")
        else:
            print("Video no encontrado")
    else:
        print("Agrega manualmente imágenes a dataset/train/images/")
        print("Y sus etiquetas a dataset/train/labels/")

if __name__ == "__main__":
    create_bullying_dataset()