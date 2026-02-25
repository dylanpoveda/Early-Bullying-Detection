import cv2
import torch
from temporal_detector import TemporalBullyingDetector
from config import Config
import os

def test_model_with_video(video_path):
    """Prueba el modelo con un video específico"""
    
    if not os.path.exists(video_path):
        print(f"Error: Video no encontrado: {video_path}")
        return
    
    print(f"Probando modelo con: {video_path}")
    
    # Cargar configuración y detector
    config = Config()
    detector = TemporalBullyingDetector(config)
    
    # Abrir video
    cap = cv2.VideoCapture(video_path)
    
    if not cap.isOpened():
        print("Error abriendo video")
        return
    
    print("Presiona 'q' para salir")
    
    frame_count = 0
    detections = []
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # Detectar
        results = detector.detect_violence(frame)
        
        # Guardar resultado si hay detección completa
        if len(detector.frame_buffer) == detector.sequence_length:
            detections.append({
                'frame': frame_count,
                'bullying': results['violence_detected'],
                'confidence': results['confidence']
            })
        
        # Dibujar
        annotated = detector.draw_detections(frame, results)
        
        # Mostrar
        cv2.imshow('Test Modelo Temporal', annotated)
        
        if cv2.waitKey(30) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    
    # Resumen
    print("\n" + "="*50)
    print("RESUMEN DE DETECCIONES")
    print("="*50)
    print(f"Total frames procesados: {frame_count}")
    print(f"Secuencias analizadas: {len(detections)}")
    
    bullying_count = sum(1 for d in detections if d['bullying'])
    print(f"Bullying detectado: {bullying_count}/{len(detections)}")
    
    if detections:
        avg_confidence = sum(d['confidence'] for d in detections) / len(detections)
        print(f"Confianza promedio: {avg_confidence:.2f}")

def test_all_videos():
    """Prueba el modelo con todos los videos del dataset"""
    
    print("PRUEBA DE MODELO CON DATASET COMPLETO")
    print("="*50)
    
    # Probar videos de bullying
    print("\n1. VIDEOS DE BULLYING:")
    bullying_dir = "DatasetPropio/Bullying"
    
    if os.path.exists(bullying_dir):
        for video_file in os.listdir(bullying_dir):
            if video_file.endswith('.mp4'):
                print(f"\n  Probando: {video_file}")
                video_path = os.path.join(bullying_dir, video_file)
                test_model_with_video(video_path)
                input("Presiona Enter para continuar...")
    
    # Probar videos normales
    print("\n2. VIDEOS NORMALES:")
    normal_dir = "DatasetPropio/Normal"
    
    if os.path.exists(normal_dir):
        for video_file in os.listdir(normal_dir):
            if video_file.endswith('.mp4'):
                print(f"\n  Probando: {video_file}")
                video_path = os.path.join(normal_dir, video_file)
                test_model_with_video(video_path)
                input("Presiona Enter para continuar...")

def test_with_camera():
    """Prueba el modelo con la cámara Tapo en tiempo real"""
    
    from camera_capture import TapoCameraCapture
    
    config = Config()
    detector = TemporalBullyingDetector(config)
    camera = TapoCameraCapture(config)
    
    if not camera.start_capture():
        print("Error conectando con la cámara")
        return
    
    print("Probando con cámara Tapo en tiempo real...")
    print("Presiona 'q' para salir")
    
    while True:
        frame = camera.get_frame()
        
        if frame is not None:
            results = detector.detect_violence(frame)
            annotated = detector.draw_detections(frame, results)
            
            cv2.imshow('Test Modelo - Cámara Tapo', annotated)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    camera.stop_capture()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    print("OPCIONES DE PRUEBA:")
    print("1. Probar con un video específico")
    print("2. Probar con todos los videos del dataset")
    print("3. Probar con cámara Tapo en tiempo real")
    
    choice = input("\nElige opción (1-3): ")
    
    if choice == '1':
        print("\nEjemplos de rutas:")
        print("  Relativa: DatasetPropio/Bullying/gancho.mp4")
        print("  Absoluta: C:\\TFM\\Model-Bullying\\DatasetPropio\\Bullying\\gancho.mp4")
        video_path = input("\nRuta del video: ")
        test_model_with_video(video_path)
    elif choice == '2':
        test_all_videos()
    elif choice == '3':
        test_with_camera()
    else:
        print("Opción inválida")