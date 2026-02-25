import cv2
import time
from config import Config

def test_camera_connection():
    """Prueba la conexión con la cámara Tapo C211"""
    config = Config()
    
    print("🔍 Probando conexión con cámara Tapo C211...")
    print(f"📍 IP: {config.camera_ip}")
    print(f"👤 Usuario: {config.camera_user}")
    
    # URLs a probar
    urls = [
        f"rtsp://{config.camera_user}:{config.camera_pass}@{config.camera_ip}:554/stream1",
        f"rtsp://{config.camera_user}:{config.camera_pass}@{config.camera_ip}:554/stream2",
        f"http://{config.camera_ip}/stream",
        f"http://{config.camera_user}:{config.camera_pass}@{config.camera_ip}/stream"
    ]
    
    for i, url in enumerate(urls, 1):
        print(f"\n🔗 Probando URL {i}: {url.replace(config.camera_pass, '***')}")
        
        cap = cv2.VideoCapture(url)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print("✅ ¡Conexión exitosa!")
                print(f"📐 Resolución: {frame.shape[1]}x{frame.shape[0]}")
                
                # Mostrar video por 5 segundos
                print("📺 Mostrando video por 5 segundos...")
                start_time = time.time()
                
                while time.time() - start_time < 5:
                    ret, frame = cap.read()
                    if ret:
                        cv2.imshow('Test Cámara Tapo', frame)
                        if cv2.waitKey(1) & 0xFF == ord('q'):
                            break
                
                cap.release()
                cv2.destroyAllWindows()
                return True
            else:
                print("❌ Conectado pero no hay video")
        else:
            print("❌ No se pudo conectar")
        
        cap.release()
    
    print("\n❌ No se pudo establecer conexión con ninguna URL")
    print("\n💡 Verifica:")
    print("   - IP correcta en config.yaml")
    print("   - Usuario y contraseña correctos")
    print("   - Cámara encendida y en la red")
    print("   - RTSP habilitado en la cámara")
    
    return False

if __name__ == "__main__":
    test_camera_connection()