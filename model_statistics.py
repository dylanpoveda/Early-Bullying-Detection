import cv2
import torch
import os
import json
from datetime import datetime
from temporal_detector import TemporalBullyingDetector
from config import Config

class ModelStatistics:
    def __init__(self):
        self.config = Config()
        self.detector = TemporalBullyingDetector(self.config)
        self.results = {
            'bullying': {'videos': [], 'total': 0, 'correct': 0, 'incorrect': 0},
            'normal': {'videos': [], 'total': 0, 'correct': 0, 'incorrect': 0},
            'overall': {}
        }
    
    def evaluate_video(self, video_path, true_label):
        """Evalúa un video y retorna métricas"""
        
        cap = cv2.VideoCapture(video_path)
        detections = []
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            results = self.detector.detect_violence(frame)
            
            if len(self.detector.frame_buffer) == self.detector.sequence_length:
                detections.append({
                    'bullying': results['violence_detected'],
                    'confidence': results['confidence']
                })
        
        cap.release()
        
        if not detections:
            return None
        
        # Calcular métricas del video
        bullying_count = sum(1 for d in detections if d['bullying'])
        avg_confidence = sum(d['confidence'] for d in detections) / len(detections)
        
        # Predicción final: mayoría de votos
        predicted_label = 'bullying' if bullying_count > len(detections) / 2 else 'normal'
        is_correct = (predicted_label == true_label)
        
        return {
            'video': os.path.basename(video_path),
            'true_label': true_label,
            'predicted_label': predicted_label,
            'correct': is_correct,
            'sequences': len(detections),
            'bullying_detected': bullying_count,
            'avg_confidence': avg_confidence,
            'accuracy': bullying_count / len(detections) if true_label == 'bullying' else 1 - (bullying_count / len(detections))
        }
    
    def evaluate_all_videos(self):
        """Evalúa todos los videos del dataset"""
        
        print("="*60)
        print("EVALUACION COMPLETA DEL MODELO")
        print("="*60)
        
        # Evaluar videos de bullying
        print("\nEvaluando videos de BULLYING...")
        bullying_dir = "DatasetPropio/Bullying"
        
        if os.path.exists(bullying_dir):
            for video_file in os.listdir(bullying_dir):
                if video_file.endswith('.mp4'):
                    print(f"  Procesando: {video_file}")
                    video_path = os.path.join(bullying_dir, video_file)
                    result = self.evaluate_video(video_path, 'bullying')
                    
                    if result:
                        self.results['bullying']['videos'].append(result)
                        self.results['bullying']['total'] += 1
                        if result['correct']:
                            self.results['bullying']['correct'] += 1
                        else:
                            self.results['bullying']['incorrect'] += 1
        
        # Evaluar videos normales
        print("\nEvaluando videos NORMALES...")
        normal_dir = "DatasetPropio/Normal"
        
        if os.path.exists(normal_dir):
            for video_file in os.listdir(normal_dir):
                if video_file.endswith('.mp4'):
                    print(f"  Procesando: {video_file}")
                    video_path = os.path.join(normal_dir, video_file)
                    result = self.evaluate_video(video_path, 'normal')
                    
                    if result:
                        self.results['normal']['videos'].append(result)
                        self.results['normal']['total'] += 1
                        if result['correct']:
                            self.results['normal']['correct'] += 1
                        else:
                            self.results['normal']['incorrect'] += 1
        
        # Calcular métricas generales
        self._calculate_overall_metrics()
    
    def _calculate_overall_metrics(self):
        """Calcula métricas generales del modelo"""
        
        total_videos = self.results['bullying']['total'] + self.results['normal']['total']
        total_correct = self.results['bullying']['correct'] + self.results['normal']['correct']
        
        # Matriz de confusión
        tp = self.results['bullying']['correct']  # True Positives
        fp = self.results['normal']['incorrect']  # False Positives
        fn = self.results['bullying']['incorrect']  # False Negatives
        tn = self.results['normal']['correct']  # True Negatives
        
        # Accuracy
        accuracy = ((tp + tn) / (tp + tn + fp + fn) * 100) if (tp + tn + fp + fn) > 0 else 0
        
        # Precision (Precisión)
        precision = (tp / (tp + fp) * 100) if (tp + fp) > 0 else 0
        
        # Recall / Sensitivity (Sensibilidad)
        recall = (tp / (tp + fn) * 100) if (tp + fn) > 0 else 0
        sensitivity = recall  # Son lo mismo
        
        # Specificity (Especificidad)
        specificity = (tn / (tn + fp) * 100) if (tn + fp) > 0 else 0
        
        # F1-Score
        f1_score = (2 * precision * recall / (precision + recall)) if (precision + recall) > 0 else 0
        
        self.results['overall'] = {
            'total_videos': total_videos,
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'sensitivity': sensitivity,
            'specificity': specificity,
            'f1_score': f1_score,
            'confusion_matrix': {
                'true_positives': tp,
                'false_positives': fp,
                'false_negatives': fn,
                'true_negatives': tn
            }
        }
    
    def print_statistics(self):
        """Imprime estadísticas en consola"""
        
        print("\n" + "="*60)
        print("ESTADISTICAS DEL MODELO")
        print("="*60)
        
        # Estadísticas por clase
        print("\n1. VIDEOS DE BULLYING:")
        print(f"   Total: {self.results['bullying']['total']}")
        print(f"   Correctos: {self.results['bullying']['correct']}")
        print(f"   Incorrectos: {self.results['bullying']['incorrect']}")
        if self.results['bullying']['total'] > 0:
            acc = self.results['bullying']['correct'] / self.results['bullying']['total'] * 100
            print(f"   Accuracy: {acc:.2f}%")
        
        print("\n2. VIDEOS NORMALES:")
        print(f"   Total: {self.results['normal']['total']}")
        print(f"   Correctos: {self.results['normal']['correct']}")
        print(f"   Incorrectos: {self.results['normal']['incorrect']}")
        if self.results['normal']['total'] > 0:
            acc = self.results['normal']['correct'] / self.results['normal']['total'] * 100
            print(f"   Accuracy: {acc:.2f}%")
        
        # Métricas generales
        print("\n3. METRICAS GENERALES:")
        print(f"   Total Videos: {self.results['overall']['total_videos']}")
        print(f"   Accuracy (Exactitud): {self.results['overall']['accuracy']:.2f}%")
        print(f"   Precision (Precisión): {self.results['overall']['precision']:.2f}%")
        print(f"   Recall/Sensitivity (Sensibilidad): {self.results['overall']['recall']:.2f}%")
        print(f"   Specificity (Especificidad): {self.results['overall']['specificity']:.2f}%")
        print(f"   F1-Score: {self.results['overall']['f1_score']:.2f}%")
        
        # Matriz de confusión
        cm = self.results['overall']['confusion_matrix']
        print("\n4. MATRIZ DE CONFUSION:")
        print(f"                 Predicho Bullying  Predicho Normal")
        print(f"   Real Bullying        {cm['true_positives']:3d} (TP)          {cm['false_negatives']:3d} (FN)")
        print(f"   Real Normal          {cm['false_positives']:3d} (FP)          {cm['true_negatives']:3d} (TN)")
        
        # Explicación de métricas
        print("\n5. EXPLICACION DE METRICAS:")
        print(f"   Accuracy = (TP + TN) / Total = {cm['true_positives'] + cm['true_negatives']}/{cm['true_positives'] + cm['true_negatives'] + cm['false_positives'] + cm['false_negatives']} = {self.results['overall']['accuracy']:.2f}%")
        print(f"   Precision = TP / (TP + FP) = {cm['true_positives']}/{cm['true_positives'] + cm['false_positives']} = {self.results['overall']['precision']:.2f}%")
        print(f"   Recall/Sensitivity = TP / (TP + FN) = {cm['true_positives']}/{cm['true_positives'] + cm['false_negatives']} = {self.results['overall']['recall']:.2f}%")
        print(f"   Specificity = TN / (TN + FP) = {cm['true_negatives']}/{cm['true_negatives'] + cm['false_positives']} = {self.results['overall']['specificity']:.2f}%")
        print(f"   F1-Score = 2 * (Precision * Recall) / (Precision + Recall) = {self.results['overall']['f1_score']:.2f}%")
        
        # Detalles por video
        print("\n6. DETALLE POR VIDEO:")
        print("\n   BULLYING:")
        for video in self.results['bullying']['videos']:
            status = "✓" if video['correct'] else "✗"
            print(f"   {status} {video['video']:30s} - Conf: {video['avg_confidence']:.2f} - Pred: {video['predicted_label']}")
        
        print("\n   NORMAL:")
        for video in self.results['normal']['videos']:
            status = "✓" if video['correct'] else "✗"
            print(f"   {status} {video['video']:30s} - Conf: {video['avg_confidence']:.2f} - Pred: {video['predicted_label']}")
        
        print("\n" + "="*60)
    
    def save_report(self, filename="model_statistics.json"):
        """Guarda reporte en archivo JSON"""
        
        report = {
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'model': 'Temporal LSTM Bullying Detector',
            'results': self.results
        }
        
        with open(filename, 'w') as f:
            json.dump(report, f, indent=4)
        
        print(f"\nReporte guardado en: {filename}")

if __name__ == "__main__":
    stats = ModelStatistics()
    stats.evaluate_all_videos()
    stats.print_statistics()
    stats.save_report()