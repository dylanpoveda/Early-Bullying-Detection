import cv2
import mediapipe as mp
from config import Config
from camera_capture import TapoCameraCapture

def test_mediapipe_with_tapo():
    """Prueba MediaPipe con la cámara Tapo configurada"""
    
    # Cargar configuración
    config = Config()
    
    # Inicializar MediaPipe
    mp_pose = mp.solutions.pose
    mp_drawing = mp.solutions.drawing_utils
    pose = mp_pose.Pose(
        static_image_mode=False,
        model_complexity=1,
        enable_segmentation=False,
        min_detection_confidence=0.5
    )
    
    # Conectar a cámara Tapo
    camera = TapoCameraCapture(config)
    
    if not camera.start_capture():
        print("Error: No se puede conectar a la cámara Tapo")
        print(f"IP: {config.camera_ip}")
        print("Verifica la configuración en config.yaml")
        return
    
    print("Conectado a cámara Tapo exitosamente")
    print("Probando MediaPipe con detección de poses...")
    print("Presiona 'q' para salir")
    
    frame_count = 0
    
    while True:
        frame = camera.get_frame()
        
        if frame is not None:
            frame_count += 1
            
            # Procesar cada 2 frames para optimizar
            if frame_count % 2 == 0:
                # Convertir a RGB
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Procesar con MediaPipe
                results = pose.process(rgb_frame)
                
                # Dibujar landmarks
                if results.pose_landmarks:
                    mp_drawing.draw_landmarks(
                        frame, 
                        results.pose_landmarks, 
                        mp_pose.POSE_CONNECTIONS
                    )
                    
                    # Analizar poses agresivas
                    landmarks = results.pose_landmarks.landmark
                    
                    # Detectar brazos levantados
                    left_shoulder = landmarks[11]
                    right_shoulder = landmarks[12]
                    left_wrist = landmarks[15]
                    right_wrist = landmarks[16]
                    nose = landmarks[0]
                    left_hip = landmarks[23]
                    right_hip = landmarks[24]
                    
                    aggressive_score = 0
                    alerts = []
                    
                    # Brazo izquierdo levantado
                    if left_wrist.y < left_shoulder.y:
                        aggressive_score += 0.3
                        alerts.append("Brazo izquierdo levantado")
                    
                    # Brazo derecho levantado
                    if right_wrist.y < right_shoulder.y:
                        aggressive_score += 0.3
                        alerts.append("Brazo derecho levantado")
                    
                    # Postura inclinada hacia adelante
                    hip_center_y = (left_hip.y + right_hip.y) / 2
                    if nose.y < hip_center_y - 0.1:
                        aggressive_score += 0.4
                        alerts.append("Postura agresiva")
                    
                    # Mostrar alertas
                    y_pos = 50
                    for alert in alerts:
                        cv2.putText(frame, alert, (10, y_pos), 
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                        y_pos += 30
                    
                    # Score de agresividad
                    if aggressive_score > 0.5:
                        cv2.putText(frame, f"POSTURA AGRESIVA: {aggressive_score:.2f}", 
                                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
                    else:
                        cv2.putText(frame, f"Normal: {aggressive_score:.2f}", 
                                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
                
                # Mostrar frame
                cv2.imshow('MediaPipe + Cámara Tapo', frame)
            
            # Salir con 'q'
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    camera.stop_capture()
    cv2.destroyAllWindows()
    print("Test completado")

if __name__ == "__main__":
    test_mediapipe_with_tapo()