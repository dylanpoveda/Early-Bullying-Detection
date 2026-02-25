import torch
import cv2
import os
import numpy as np
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, confusion_matrix, classification_report
from temporal_detector import TemporalBullyingDetector
from config import Config
import json
from datetime import datetime

class ModelEvaluator:
    def __init__(self):
        self.config = Config()
        self.detector = TemporalBullyingDetector(self.config)
        
        # Resultados de evaluación
        self.y_true = []  # Etiquetas reales
        self.y_pred = []  # Predicciones del modelo
        self.video_results = []
        
    def evaluate_video(self, video_path, true_label):
        """Evalúa un video individual"""
        
        print(f"Evaluando: {os.path.basename(video_path)}")
        
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            print(f"Error abriendo video: {video_path}")
            return None
        
        predictions = []
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_count += 1
            
            # Detectar con el modelo
            results = self.detector.detect_violence(frame)
            
            # Solo considerar cuando el buffer esté lleno
            if len(self.detector.frame_buffer) == self.detector.sequence_length:
                # Usar la confianza cruda del modelo (antes del filtro repetitivo)
                confidence = results['confidence']
                predicted_label = 1 if confidence > self.config.violence_threshold else 0
                predictions.append(predicted_label)
        
        cap.release()
        
        if not predictions:
            print(f"No se pudieron obtener predicciones para: {video_path}")
            return None
        
        # Predicción final: mayoría de votos
        bullying_predictions = sum(predictions)
        total_predictions = len(predictions)
        
        # Si más del 50% de las predicciones son bullying, clasificar como bullying
        final_prediction = 1 if bullying_predictions > total_predictions * 0.5 else 0
        
        # Convertir etiqueta string a numérica
        true_label_numeric = 1 if true_label == 'bullying' else 0
        
        video_result = {
            'video': os.path.basename(video_path),
            'true_label': true_label,
            'true_label_numeric': true_label_numeric,
            'predicted_label_numeric': final_prediction,
            'predicted_label': 'bullying' if final_prediction == 1 else 'normal',
            'total_predictions': total_predictions,
            'bullying_predictions': bullying_predictions,
            'bullying_percentage': (bullying_predictions / total_predictions) * 100,
            'correct': true_label_numeric == final_prediction
        }
        
        # Agregar a las listas para métricas globales
        self.y_true.append(true_label_numeric)
        self.y_pred.append(final_prediction)
        self.video_results.append(video_result)
        
        return video_result
    
    def evaluate_test_dataset(self):
        """Evalúa todos los videos de test"""
        
        print("="*70)
        print("EVALUACIÓN DEL MODELO CON VIDEOS DE TEST")
        print("="*70)
        
        # Evaluar videos de bullying
        print("\n📹 VIDEOS DE BULLYING:")
        bullying_dir = "DatasetPropio/Bullying"
        
        if os.path.exists(bullying_dir):
            for video_file in sorted(os.listdir(bullying_dir)):
                if video_file.endswith('.mp4'):
                    video_path = os.path.join(bullying_dir, video_file)
                    result = self.evaluate_video(video_path, 'bullying')
                    
                    if result:
                        status = "✅" if result['correct'] else "❌"
                        print(f"  {status} {result['video']}: {result['bullying_percentage']:.1f}% bullying")
        
        # Evaluar videos normales
        print("\n📹 VIDEOS NORMALES:")
        normal_dir = "DatasetPropio/Normal"
        
        if os.path.exists(normal_dir):
            for video_file in sorted(os.listdir(normal_dir)):
                if video_file.endswith('.mp4'):
                    video_path = os.path.join(normal_dir, video_file)
                    result = self.evaluate_video(video_path, 'normal')
                    
                    if result:
                        status = "✅" if result['correct'] else "❌"
                        print(f"  {status} {result['video']}: {result['bullying_percentage']:.1f}% bullying")
    
    def calculate_metrics(self):
        """Calcula métricas de evaluación"""
        
        if len(self.y_true) == 0:
            print("❌ No hay datos para evaluar")
            return None
        
        # Calcular métricas
        accuracy = accuracy_score(self.y_true, self.y_pred)
        precision = precision_score(self.y_true, self.y_pred, zero_division=0)
        recall = recall_score(self.y_true, self.y_pred, zero_division=0)
        f1 = f1_score(self.y_true, self.y_pred, zero_division=0)
        
        # Matriz de confusión
        cm = confusion_matrix(self.y_true, self.y_pred)
        tn, fp, fn, tp = cm.ravel() if cm.size == 4 else (0, 0, 0, 0)
        
        # Especificidad
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
        
        metrics = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1,
            'specificity': specificity,
            'confusion_matrix': {
                'true_negatives': int(tn),
                'false_positives': int(fp),
                'false_negatives': int(fn),
                'true_positives': int(tp)
            },
            'total_videos': len(self.y_true),
            'correct_predictions': sum(1 for i in range(len(self.y_true)) if self.y_true[i] == self.y_pred[i])
        }
        
        return metrics
    
    def print_results(self):
        """Imprime resultados detallados"""
        
        metrics = self.calculate_metrics()
        if not metrics:
            return
        
        print("\n" + "="*70)
        print("📊 MÉTRICAS DEL MODELO")
        print("="*70)
        
        print(f"\n🎯 MÉTRICAS PRINCIPALES:")
        print(f"   Accuracy:    {metrics['accuracy']:.4f} ({metrics['accuracy']*100:.2f}%)")
        print(f"   Precision:   {metrics['precision']:.4f} ({metrics['precision']*100:.2f}%)")
        print(f"   Recall:      {metrics['recall']:.4f} ({metrics['recall']*100:.2f}%)")
        print(f"   F1-Score:    {metrics['f1_score']:.4f} ({metrics['f1_score']*100:.2f}%)")
        print(f"   Specificity: {metrics['specificity']:.4f} ({metrics['specificity']*100:.2f}%)")
        
        print(f"\n📈 RESUMEN:")
        print(f"   Total videos: {metrics['total_videos']}")
        print(f"   Correctos: {metrics['correct_predictions']}")
        print(f"   Incorrectos: {metrics['total_videos'] - metrics['correct_predictions']}")
        
        # Matriz de confusión
        cm = metrics['confusion_matrix']
        print(f"\n🔢 MATRIZ DE CONFUSIÓN:")
        print(f"                    Predicho")
        print(f"                Normal  Bullying")
        print(f"   Real Normal    {cm['true_negatives']:3d}      {cm['false_positives']:3d}")
        print(f"   Real Bullying  {cm['false_negatives']:3d}      {cm['true_positives']:3d}")
        
        # Interpretación
        print(f"\n📝 INTERPRETACIÓN:")
        print(f"   True Positives (TP):  {cm['true_positives']} - Bullying detectado correctamente")
        print(f"   True Negatives (TN):  {cm['true_negatives']} - Normal detectado correctamente")
        print(f"   False Positives (FP): {cm['false_positives']} - Normal clasificado como bullying")
        print(f"   False Negatives (FN): {cm['false_negatives']} - Bullying no detectado")
        
        # Detalles por video
        print(f"\n📋 DETALLE POR VIDEO:")
        
        bullying_videos = [v for v in self.video_results if v['true_label'] == 'bullying']
        normal_videos = [v for v in self.video_results if v['true_label'] == 'normal']
        
        if bullying_videos:
            print(f"\n   🥊 VIDEOS DE BULLYING:")
            for video in bullying_videos:
                status = "✅" if video['correct'] else "❌"
                print(f"   {status} {video['video']:25s} - {video['bullying_percentage']:5.1f}% - {video['predicted_label']}")
        
        if normal_videos:
            print(f"\n   😊 VIDEOS NORMALES:")
            for video in normal_videos:
                status = "✅" if video['correct'] else "❌"
                print(f"   {status} {video['video']:25s} - {video['bullying_percentage']:5.1f}% - {video['predicted_label']}")
        
        return metrics
    
    def save_results(self, filename=None):
        """Guarda resultados en archivo JSON"""
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"model_evaluation_{timestamp}.json"
        
        metrics = self.calculate_metrics()
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'model': 'BullyingLSTM',
            'config': {
                'violence_threshold': self.config.violence_threshold,
                'min_consecutive_detections': self.config.min_consecutive_detections,
                'detection_window': self.config.detection_window
            },
            'metrics': metrics,
            'video_results': self.video_results,
            'sklearn_report': classification_report(self.y_true, self.y_pred, 
                                                  target_names=['Normal', 'Bullying'], 
                                                  output_dict=True)
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Resultados guardados en: {filename}")
        return filename

def main():
    """Función principal"""
    
    evaluator = ModelEvaluator()
    
    # Evaluar dataset de test
    evaluator.evaluate_test_dataset()
    
    # Mostrar resultados
    metrics = evaluator.print_results()
    
    # Guardar resultados
    evaluator.save_results()
    
    # Mostrar reporte de sklearn
    if len(evaluator.y_true) > 0:
        print(f"\n📊 REPORTE DETALLADO (sklearn):")
        print(classification_report(evaluator.y_true, evaluator.y_pred, 
                                  target_names=['Normal', 'Bullying']))

if __name__ == "__main__":
    main()