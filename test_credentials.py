import cv2
from config import Config

def test_credentials():
    """Prueba diferentes combinaciones de credenciales"""
    config = Config()
    
    # Combinaciones comunes para Tapo
    credentials = [
        ("admin", "admin"),
        ("admin", "password"), 
        ("admin", "123456"),
        ("admin", ""),  # Sin contraseña
        ("", ""),       # Sin credenciales
    ]
    
    print("🔐 Probando credenciales comunes...")
    print(f"📍 IP: {config.camera_ip}")
    
    for user, pwd in credentials:
        print(f"\n👤 Probando: {user} / {'***' if pwd else '(vacío)'}")
        
        url = f"rtsp://{user}:{pwd}@{config.camera_ip}:554/stream1"
        cap = cv2.VideoCapture(url)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print("✅ ¡Credenciales correctas!")
                print(f"   Usuario: {user}")
                print(f"   Contraseña: {pwd if pwd else '(vacía)'}")
                cap.release()
                return user, pwd
        
        cap.release()
    
    print("\n❌ Ninguna combinación funcionó")
    print("💡 Verifica las credenciales en la app Tapo")
    return None, None

if __name__ == "__main__":
    test_credentials()