import cv2
import os
import numpy as np
from pathlib import Path

class VideoDatasetProcessor:
    def __init__(self, source_dir="DatasetPropio", output_dir="dataset_processed"):
        self.source_dir = source_dir
        self.output_dir = output_dir
        self.frame_interval = 5  # Extraer 1 frame cada 10 (3 por segundo)
        
    def process_all_videos(self):
        """Procesa todos los videos y crea dataset"""
        
        # Crear estructura de directorios
        train_img = f"{self.output_dir}/train/images"
        train_lbl = f"{self.output_dir}/train/labels"
        val_img = f"{self.output_dir}/val/images"
        val_lbl = f"{self.output_dir}/val/labels"
        
        for path in [train_img, train_lbl, val_img, val_lbl]:
            os.makedirs(path, exist_ok=True)
        
        # Procesar videos de Bullying (clase 0)
        bullying_videos = Path(f"{self.source_dir}/Bullying").glob("*.mp4")
        self._process_category(bullying_videos, "bullying", 0)
        
        # Procesar videos Normal (clase 1)
        normal_videos = Path(f"{self.source_dir}/Normal").glob("*.mp4")
        self._process_category(normal_videos, "normal", 1)
        
        # Crear archivo de configuración
        self._create_yaml()
        
        print("\nDataset creado exitosamente!")
        print(f"Ubicacion: {self.output_dir}/")
    
    def _process_category(self, videos, category, class_id):
        """Procesa videos de una categoría"""
        
        print(f"\nProcesando categoria: {category.upper()}")
        
        for video_path in videos:
            video_name = video_path.stem
            
            # Extraer categoría y posición del nombre
            parts = video_name.split('_')
            action = parts[0]
            position = parts[1] if len(parts) > 1 else "frontal"
            
            print(f"  Video: {video_name} ({action}, {position})")
            
            # Extraer frames
            frames = self._extract_frames(str(video_path))
            
            # Dividir en train (80%) y val (20%)
            split_idx = int(len(frames) * 0.8)
            train_frames = frames[:split_idx]
            val_frames = frames[split_idx:]
            
            # Guardar frames de entrenamiento
            for idx, frame in enumerate(train_frames):
                self._save_frame_with_augmentation(
                    frame, category, action, position, class_id, idx, "train"
                )
            
            # Guardar frames de validación
            for idx, frame in enumerate(val_frames):
                self._save_frame_simple(
                    frame, category, action, position, class_id, idx, "val"
                )
    
    def _extract_frames(self, video_path):
        """Extrae frames de un video"""
        cap = cv2.VideoCapture(video_path)
        frames = []
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            if frame_count % self.frame_interval == 0:
                frames.append(frame)
            
            frame_count += 1
        
        cap.release()
        return frames
    
    def _save_frame_with_augmentation(self, frame, category, action, position, class_id, idx, split):
        """Guarda frame con data augmentation reducido"""
        
        base_name = f"{category}_{action}_{position}_{idx}"
        
        # Original
        self._save_single_frame(frame, base_name, class_id, split)
        
        # Augmentation 1: Rotación +5°
        h, w = frame.shape[:2]
        M = cv2.getRotationMatrix2D((w/2, h/2), 5, 1.0)
        rotated = cv2.warpAffine(frame, M, (w, h))
        self._save_single_frame(rotated, f"{base_name}_rot5", class_id, split)
        
        # Augmentation 2: Rotación -5°
        M = cv2.getRotationMatrix2D((w/2, h/2), -5, 1.0)
        rotated2 = cv2.warpAffine(frame, M, (w, h))
        self._save_single_frame(rotated2, f"{base_name}_rot-5", class_id, split)
        
        # Augmentation 3: Brillo aumentado
        bright = cv2.convertScaleAbs(frame, alpha=1.2, beta=30)
        self._save_single_frame(bright, f"{base_name}_bright", class_id, split)
        
        # Augmentation 4: Oscurecido
        dark = cv2.convertScaleAbs(frame, alpha=0.8, beta=-30)
        self._save_single_frame(dark, f"{base_name}_dark", class_id, split)
    
    def _save_frame_simple(self, frame, category, action, position, class_id, idx, split):
        """Guarda frame sin augmentation (para validación)"""
        base_name = f"{category}_{action}_{position}_{idx}"
        self._save_single_frame(frame, base_name, class_id, split)
    
    def _save_single_frame(self, frame, name, class_id, split):
        """Guarda un frame individual con su etiqueta"""
        
        # Guardar imagen
        img_path = f"{self.output_dir}/{split}/images/{name}.jpg"
        cv2.imwrite(img_path, frame)
        
        # Crear etiqueta YOLO (clase completa de la imagen)
        h, w = frame.shape[:2]
        label_path = f"{self.output_dir}/{split}/labels/{name}.txt"
        
        # Formato YOLO: class x_center y_center width height (normalizado)
        # Para clasificación de imagen completa: centro en 0.5, 0.5 con tamaño 1.0, 1.0
        with open(label_path, 'w') as f:
            f.write(f"{class_id} 0.5 0.5 1.0 1.0\n")
    
    def _create_yaml(self):
        """Crea archivo de configuración del dataset"""
        
        yaml_content = f"""# Dataset de Bullying Personalizado
path: {self.output_dir}
train: train/images
val: val/images

# Clases
nc: 2
names: ['bullying', 'normal']

# Categorías de bullying detectadas:
# - CaminandoEmpujon
# - Cierre
# - EmpujonAgresivo
# - gancho

# Categorías normales:
# - Abrazo
# - Caminando
# - Hablando

# Posiciones: frontal, lateral, atras
"""
        
        with open(f"{self.output_dir}/dataset.yaml", 'w') as f:
            f.write(yaml_content)
        
        print(f"\nArchivo de configuración creado: {self.output_dir}/dataset.yaml")
    
    def get_statistics(self):
        """Muestra estadísticas del dataset"""
        
        train_images = len(list(Path(f"{self.output_dir}/train/images").glob("*.jpg")))
        val_images = len(list(Path(f"{self.output_dir}/val/images").glob("*.jpg")))
        
        print("\n" + "="*50)
        print("ESTADÍSTICAS DEL DATASET")
        print("="*50)
        print(f"Imágenes de entrenamiento: {train_images}")
        print(f"Imágenes de validación: {val_images}")
        print(f"Total: {train_images + val_images}")
        print(f"Augmentation aplicado: 5x en train (rotaciones + exposicion)")
        print("="*50)

if __name__ == "__main__":
    processor = VideoDatasetProcessor()
    processor.process_all_videos()
    processor.get_statistics()