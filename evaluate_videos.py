import cv2
import os
from config import Config
from temporal_detector import TemporalBullyingDetector
import json
from datetime import datetime

class VideoEvaluator:
    def __init__(self):
        self.config = Config()
        self.detector = TemporalBullyingDetector(self.config)
        self.results = {
            'bullying_videos': [],
            'normal_videos': [],
            'summary': {}
        }
    
    def evaluate_video(self, video_path, expected_label):
        """Evalúa un video y retorna estadísticas"""
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return None
        
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        frame_count = 0
        detections = []
        bullying_detections = 0
        
        print(f"\n  Procesando: {os.path.basename(video_path)}")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Detectar
            results = self.detector.detect_violence(frame)
            
            # Guardar si hay detección completa
            if len(self.detector.frame_buffer) == self.detector.sequence_length:
                detections.append({
                    'frame': frame_count,
                    'bullying': results['violence_detected'],
                    'confidence': results['confidence'],
                    'ratio': results.get('detection_ratio', 'N/A')
                })
                
                if results['violence_detected']:
                    bullying_detections += 1
        
        cap.release()
        
        # Calcular estadísticas
        total_detections = len(detections)
        predicted_label = 1 if bullying_detections > 0 else 0  # 1=bullying, 0=normal
        
        video_stats = {
            'video': os.path.basename(video_path),
            'expected': expected_label,
            'predicted': predicted_label,
            'correct': predicted_label == expected_label,
            'total_frames': total_frames,
            'total_detections': total_detections,
            'bullying_detections': bullying_detections,
            'detection_rate': f"{bullying_detections}/{total_detections}" if total_detections > 0 else "0/0",
            'percentage': (bullying_detections / total_detections * 100) if total_detections > 0 else 0
        }
        
        return video_stats
    
    def evaluate_dataset(self, bullying_dir, normal_dir):
        """Evalúa todo el dataset"""
        
        print("="*70)
        print("EVALUACIÓN DEL MODELO CON VIDEOS DE TEST")
        print("="*70)
        
        # Evaluar videos de bullying
        print("\n1. VIDEOS DE BULLYING:")
        if os.path.exists(bullying_dir):
            for video_file in sorted(os.listdir(bullying_dir)):
                if video_file.endswith('.mp4'):
                    video_path = os.path.join(bullying_dir, video_file)
                    stats = self.evaluate_video(video_path, expected_label=1)
                    if stats:
                        self.results['bullying_videos'].append(stats)
                        status = "✅" if stats['correct'] else "❌"
                        print(f"    {status} {stats['video']}: {stats['detection_rate']} ({stats['percentage']:.1f}%)")
        
        # Evaluar videos normales
        print("\n2. VIDEOS NORMALES:")
        if os.path.exists(normal_dir):
            for video_file in sorted(os.listdir(normal_dir)):
                if video_file.endswith('.mp4'):
                    video_path = os.path.join(normal_dir, video_file)
                    stats = self.evaluate_video(video_path, expected_label=0)
                    if stats:
                        self.results['normal_videos'].append(stats)
                        status = "✅" if stats['correct'] else "❌"
                        print(f"    {status} {stats['video']}: {stats['detection_rate']} ({stats['percentage']:.1f}%)")
        
        # Calcular métricas globales
        self.calculate_metrics()
        self.print_summary()
        self.save_results()
    
    def calculate_metrics(self):
        """Calcula métricas de evaluación"""
        
        all_videos = self.results['bullying_videos'] + self.results['normal_videos']
        
        if not all_videos:
            return
        
        # Matriz de confusión
        tp = sum(1 for v in self.results['bullying_videos'] if v['predicted'] == 1)  # True Positives
        fn = sum(1 for v in self.results['bullying_videos'] if v['predicted'] == 0)  # False Negatives
        tn = sum(1 for v in self.results['normal_videos'] if v['predicted'] == 0)    # True Negatives
        fp = sum(1 for v in self.results['normal_videos'] if v['predicted'] == 1)    # False Positives
        
        total = len(all_videos)
        correct = sum(1 for v in all_videos if v['correct'])
        
        # Métricas
        accuracy = (correct / total * 100) if total > 0 else 0
        precision = (tp / (tp + fp) * 100) if (tp + fp) > 0 else 0
        recall = (tp / (tp + fn) * 100) if (tp + fn) > 0 else 0
        specificity = (tn / (tn + fp) * 100) if (tn + fp) > 0 else 0
        f1_score = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0
        
        self.results['summary'] = {
            'total_videos': total,
            'bullying_videos': len(self.results['bullying_videos']),
            'normal_videos': len(self.results['normal_videos']),
            'correct_predictions': correct,
            'incorrect_predictions': total - correct,
            'confusion_matrix': {
                'true_positives': tp,
                'false_negatives': fn,
                'true_negatives': tn,
                'false_positives': fp
            },
            'metrics': {
                'accuracy': round(accuracy, 2),
                'precision': round(precision, 2),
                'recall': round(recall, 2),
                'specificity': round(specificity, 2),
                'f1_score': round(f1_score, 2)
            }
        }
    
    def print_summary(self):
        """Imprime resumen de resultados"""
        
        summary = self.results['summary']
        
        print("\n" + "="*70)
        print("RESUMEN DE EVALUACIÓN")
        print("="*70)
        
        print(f"\nTotal de videos: {summary['total_videos']}")
        print(f"  - Videos de bullying: {summary['bullying_videos']}")
        print(f"  - Videos normales: {summary['normal_videos']}")
        
        print(f"\nPredicciones:")
        print(f"  - Correctas: {summary['correct_predictions']}")
        print(f"  - Incorrectas: {summary['incorrect_predictions']}")
        
        print(f"\nMatriz de Confusión:")
        cm = summary['confusion_matrix']
        print(f"  - True Positives (TP):  {cm['true_positives']}")
        print(f"  - False Negatives (FN): {cm['false_negatives']}")
        print(f"  - True Negatives (TN):  {cm['true_negatives']}")
        print(f"  - False Positives (FP): {cm['false_positives']}")
        
        print(f"\nMétricas:")
        metrics = summary['metrics']
        print(f"  - Accuracy:    {metrics['accuracy']:.2f}%")
        print(f"  - Precision:   {metrics['precision']:.2f}%")
        print(f"  - Recall:      {metrics['recall']:.2f}%")
        print(f"  - Specificity: {metrics['specificity']:.2f}%")
        print(f"  - F1-Score:    {metrics['f1_score']:.2f}%")
        
        print("\n" + "="*70)
    
    def save_results(self):
        """Guarda resultados en archivo JSON"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"evaluation_results_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        print(f"\n✅ Resultados guardados en: {filename}")

if __name__ == "__main__":
    evaluator = VideoEvaluator()
    
    bullying_dir = "DatasetPropio/Bullying"
    normal_dir = "DatasetPropio/Normal"
    
    evaluator.evaluate_dataset(bullying_dir, normal_dir)
