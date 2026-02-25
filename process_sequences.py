import cv2
import os
import numpy as np
from pathlib import Path
import pickle

class SequenceDatasetProcessor:
    def __init__(self, source_dir="DatasetPropio", output_dir="dataset_sequences"):
        self.source_dir = source_dir
        self.output_dir = output_dir
        self.sequence_length = 16  # Número de frames por secuencia
        self.frame_interval = 5    # Extraer cada 5 frames
        
    def process_all_videos(self):
        """Procesa videos en secuencias temporales"""
        
        os.makedirs(f"{self.output_dir}/train", exist_ok=True)
        os.makedirs(f"{self.output_dir}/val", exist_ok=True)
        
        # Procesar Bullying (clase 0)
        bullying_videos = list(Path(f"{self.source_dir}/Bullying").glob("*.mp4"))
        bullying_sequences = self._process_category(bullying_videos, 0)
        
        # Procesar Normal (clase 1)
        normal_videos = list(Path(f"{self.source_dir}/Normal").glob("*.mp4"))
        normal_sequences = self._process_category(normal_videos, 1)
        
        # Combinar y dividir train/val
        all_sequences = bullying_sequences + normal_sequences
        np.random.shuffle(all_sequences)
        
        split_idx = int(len(all_sequences) * 0.8)
        train_data = all_sequences[:split_idx]
        val_data = all_sequences[split_idx:]
        
        # Guardar datasets
        self._save_dataset(train_data, "train")
        self._save_dataset(val_data, "val")
        
        print(f"\nDataset de secuencias creado:")
        print(f"Train: {len(train_data)} secuencias")
        print(f"Val: {len(val_data)} secuencias")
        
    def _process_category(self, videos, class_id):
        """Extrae secuencias de videos"""
        
        sequences = []
        class_name = "bullying" if class_id == 0 else "normal"
        
        print(f"\nProcesando {class_name}...")
        
        for video_path in videos:
            video_name = video_path.stem
            print(f"  {video_name}")
            
            # Extraer frames del video
            frames = self._extract_frames(str(video_path))
            
            # Crear secuencias
            video_sequences = self._create_sequences(frames, class_id, video_name)
            sequences.extend(video_sequences)
        
        return sequences
    
    def _extract_frames(self, video_path):
        """Extrae frames de un video"""
        cap = cv2.VideoCapture(video_path)
        frames = []
        frame_count = 0
        
        while True:
            ret, frame = cap.read():
            if not ret:
                break
            
            if frame_count % self.frame_interval == 0:
                # Redimensionar frame
                frame = cv2.resize(frame, (224, 224))
                frames.append(frame)
            
            frame_count += 1
        
        cap.release()
        
        # Aplicar data augmentation a los frames
        augmented_frames = self._apply_augmentation(frames)
        
        return frames + augmented_frames
    
    def _apply_augmentation(self, frames):
        """Aplica data augmentation a secuencia de frames"""
        augmented = []
        
        # Rotación +5° a toda la secuencia
        rotated_5 = []
        for frame in frames:
            h, w = frame.shape[:2]
            M = cv2.getRotationMatrix2D((w/2, h/2), 5, 1.0)
            rotated = cv2.warpAffine(frame, M, (w, h))
            rotated_5.append(rotated)
        augmented.extend(rotated_5)
        
        # Brillo aumentado a toda la secuencia
        bright = []
        for frame in frames:
            bright_frame = cv2.convertScaleAbs(frame, alpha=1.2, beta=30)
            bright.append(bright_frame)
        augmented.extend(bright)
        
        return augmented
    
    def _create_sequences(self, frames, class_id, video_name):
        """Crea secuencias de frames con ventana deslizante"""
        
        sequences = []
        
        # Ventana deslizante
        for i in range(0, len(frames) - self.sequence_length + 1, self.sequence_length // 2):
            sequence = frames[i:i + self.sequence_length]
            
            if len(sequence) == self.sequence_length:
                sequences.append({
                    'frames': np.array(sequence),
                    'label': class_id,
                    'video': video_name
                })
        
        return sequences
    
    def _save_dataset(self, data, split):
        """Guarda dataset en formato pickle"""
        
        output_file = f"{self.output_dir}/{split}/sequences.pkl"
        
        with open(output_file, 'wb') as f:
            pickle.dump(data, f)
        
        print(f"Guardado: {output_file}")

if __name__ == "__main__":
    processor = SequenceDatasetProcessor()
    processor.process_all_videos()