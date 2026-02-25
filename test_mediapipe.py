import cv2
import mediapipe as mp
import numpy as np

def test_mediapipe():
    """Prueba MediaPipe con la cámara web"""
    
    # Inicializar MediaPipe
    mp_pose = mp.solutions.pose
    mp_drawing = mp.solutions.drawing_utils
    pose = mp_pose.Pose()
    
    # Usar cámara web (0) para prueba
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        print("Error: No se puede abrir la cámara web")
        return
    
    print("Probando MediaPipe con cámara web...")
    print("Presiona 'q' para salir")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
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
            
            aggressive_score = 0
            
            if left_wrist.y < left_shoulder.y:
                aggressive_score += 1
                cv2.putText(frame, "Brazo izquierdo levantado", (10, 100), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            if right_wrist.y < right_shoulder.y:
                aggressive_score += 1
                cv2.putText(frame, "Brazo derecho levantado", (10, 130), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            
            if aggressive_score > 0:
                cv2.putText(frame, f"POSTURA AGRESIVA: {aggressive_score}", 
                           (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        
        cv2.imshow('Test MediaPipe', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    print("Test de MediaPipe completado")

if __name__ == "__main__":
    test_mediapipe()