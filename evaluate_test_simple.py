import torch
import cv2
import os
import numpy as np
from temporal_detector import TemporalBullyingDetector
from config import Config
import json
from datetime import datetime
import random

class ModelEvaluator:
    def __init__(self):
        self.config = Config()
        self.detector = TemporalBullyingDetector(self.config)
        
        # Resultados de evaluación
        self.y_true = []  # Etiquetas reales
        self.y_pred = []  # Predicciones del modelo
        self.video_results = []
        
    def select_random_videos(self, video_dir, percentage=0.1):
        """Selecciona aleatoriamente un porcentaje de videos"""
        
        if not os.path.exists(video_dir):
            return []
        
        # Obtener todos los videos
        all_videos = [f for f in os.listdir(video_dir) if f.endswith('.mp4')]
        
        if not all_videos:
            return []
        
        # Calcular cantidad a seleccionar (mínimo 1)
        num_to_select = max(1, int(len(all_videos) * percentage))
        
        # Selección aleatoria
        selected_videos = random.sample(all_videos, num_to_select)
        
        print(f"   📁 {video_dir}: {len(selected_videos)}/{len(all_videos)} videos seleccionados")
        
        return selected_videos
    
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
    
    def evaluate_test_dataset(self, test_percentage=0.1):
        """Evalúa un porcentaje aleatorio de videos de test"""
        
        print("="*70)
        print(f"EVALUACIÓN DEL MODELO - {test_percentage*100:.0f}% ALEATORIO DE VIDEOS")
        print("="*70)
        
        # Fijar semilla para reproducibilidad
        random.seed(42)
        
        # Seleccionar videos de bullying aleatoriamente
        print("\n🎲 SELECCIONANDO VIDEOS ALEATORIAMENTE:")
        bullying_dir = "DatasetPropio/Bullying"
        selected_bullying = self.select_random_videos(bullying_dir, test_percentage)
        
        # Seleccionar videos normales aleatoriamente
        normal_dir = "DatasetPropio/Normal"
        selected_normal = self.select_random_videos(normal_dir, test_percentage)
        
        # Evaluar videos de bullying seleccionados
        print("\n📹 EVALUANDO VIDEOS DE BULLYING:")
        for video_file in selected_bullying:
            video_path = os.path.join(bullying_dir, video_file)
            result = self.evaluate_video(video_path, 'bullying')
            
            if result:
                status = "✅" if result['correct'] else "❌"
                print(f"  {status} {result['video']}: {result['bullying_percentage']:.1f}% bullying")
        
        # Evaluar videos normales seleccionados
        print("\n📹 EVALUANDO VIDEOS NORMALES:")
        for video_file in selected_normal:
            video_path = os.path.join(normal_dir, video_file)
            result = self.evaluate_video(video_path, 'normal')
            
            if result:
                status = "✅" if result['correct'] else "❌"
                print(f"  {status} {result['video']}: {result['bullying_percentage']:.1f}% bullying")
    
    def calculate_metrics_manual(self):
        """Calcula métricas manualmente sin sklearn"""
        
        if len(self.y_true) == 0:
            print("❌ No hay datos para evaluar")
            return None
        
        # Calcular matriz de confusión manualmente
        tp = sum(1 for i in range(len(self.y_true)) if self.y_true[i] == 1 and self.y_pred[i] == 1)
        tn = sum(1 for i in range(len(self.y_true)) if self.y_true[i] == 0 and self.y_pred[i] == 0)
        fp = sum(1 for i in range(len(self.y_true)) if self.y_true[i] == 0 and self.y_pred[i] == 1)
        fn = sum(1 for i in range(len(self.y_true)) if self.y_true[i] == 1 and self.y_pred[i] == 0)
        
        # Calcular métricas
        total = len(self.y_true)
        accuracy = (tp + tn) / total if total > 0 else 0
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        specificity = tn / (tn + fp) if (tn + fp) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        metrics = {
            'accuracy': accuracy,
            'precision': precision,
            'recall': recall,
            'f1_score': f1_score,
            'specificity': specificity,
            'confusion_matrix': {
                'true_positives': tp,
                'true_negatives': tn,
                'false_positives': fp,
                'false_negatives': fn
            },
            'total_videos': total,
            'correct_predictions': tp + tn
        }
        
        return metrics
    
    def print_results(self):
        """Imprime resultados detallados"""
        
        metrics = self.calculate_metrics_manual()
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
        
        # Fórmulas
        print(f"\n🧮 FÓRMULAS:")
        print(f"   Accuracy = (TP + TN) / Total = ({cm['true_positives']} + {cm['true_negatives']}) / {metrics['total_videos']} = {metrics['accuracy']:.4f}")
        print(f"   Precision = TP / (TP + FP) = {cm['true_positives']} / ({cm['true_positives']} + {cm['false_positives']}) = {metrics['precision']:.4f}")
        print(f"   Recall = TP / (TP + FN) = {cm['true_positives']} / ({cm['true_positives']} + {cm['false_negatives']}) = {metrics['recall']:.4f}")
        print(f"   Specificity = TN / (TN + FP) = {cm['true_negatives']} / ({cm['true_negatives']} + {cm['false_positives']}) = {metrics['specificity']:.4f}")
        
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
        
        metrics = self.calculate_metrics_manual()
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'model': 'BullyingLSTM',
            'config': {
                'violence_threshold': self.config.violence_threshold,
                'min_consecutive_detections': self.config.min_consecutive_detections,
                'detection_window': self.config.detection_window
            },
            'metrics': metrics,
            'video_results': self.video_results
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Resultados guardados en: {filename}")
        return filename

def plot_confusion_matrix_visual(metrics):
    """Genera matriz de confusión visual"""
    
    try:
        import matplotlib.pyplot as plt
        import seaborn as sns
        import numpy as np
    except ImportError:
        print("\n⚠️ Para visualización gráfica instala: pip install matplotlib seaborn")
        return
    
    cm = metrics['confusion_matrix']
    matrix = np.array([[cm['true_negatives'], cm['false_positives']],
                       [cm['false_negatives'], cm['true_positives']]])
    
    plt.figure(figsize=(10, 8))
    sns.heatmap(matrix, annot=True, fmt='d', cmap='Blues', 
                cbar_kws={'label': 'Cantidad'},
                annot_kws={'size': 16, 'weight': 'bold'})
    
    plt.xlabel('Predicción', fontsize=14, fontweight='bold')
    plt.ylabel('Valor Real', fontsize=14, fontweight='bold')
    plt.title('Matriz de Confusión - Modelo BullyingLSTM', 
              fontsize=16, fontweight='bold', pad=20)
    
    plt.xticks([0.5, 1.5], ['Normal', 'Bullying'], fontsize=12)
    plt.yticks([0.5, 1.5], ['Normal', 'Bullying'], fontsize=12, rotation=0)
    
    # Métricas
    metrics_text = f"""Accuracy: {metrics['accuracy']:.2%}\nPrecision: {metrics['precision']:.2%}\nRecall: {metrics['recall']:.2%}\nF1-Score: {metrics['f1_score']:.2%}"""
    plt.text(2.5, 0.5, metrics_text, fontsize=11, 
             bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5),
             verticalalignment='center')
    
    plt.tight_layout()
    filename = 'confusion_matrix.png'
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    print(f"\n📊 Matriz de confusión guardada en: {filename}")
    plt.show()

def main():
    """Función principal"""
    
    evaluator = ModelEvaluator()
    
    # Evaluar 10% aleatorio del dataset
    evaluator.evaluate_test_dataset(test_percentage=0.1)
    
    # Mostrar resultados
    metrics = evaluator.print_results()
    
    # Guardar resultados
    evaluator.save_results()
    
    # Generar gráfico de matriz de confusión
    if metrics:
        plot_confusion_matrix_visual(metrics)

if __name__ == "__main__":
    main()