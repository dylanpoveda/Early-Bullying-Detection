import os
import subprocess
import sys

def install_requirements():
    """Instala las dependencias del proyecto"""
    print("📦 Instalando dependencias...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✅ Dependencias instaladas correctamente")
    except subprocess.CalledProcessError as e:
        print(f"❌ Error instalando dependencias: {e}")
        return False
    return True

def download_yolo_models():
    """Descarga los modelos YOLO necesarios"""
    print("🤖 Descargando modelos YOLO...")
    
    if not os.path.exists("models"):
        os.makedirs("models")
    
    try:
        from ultralytics import YOLO
        
        # Descargar YOLOv8 nano (más rápido para tiempo real)
        model = YOLO('yolov8n.pt')
        model.save('models/yolov8n.pt')
        
        print("✅ Modelo YOLO descargado")
        print("⚠️ Para detección de armas, necesitas entrenar o descargar un modelo específico")
        print("   Puedes usar modelos pre-entrenados de Roboflow o entrenar uno propio")
        
    except Exception as e:
        print(f"❌ Error descargando modelos: {e}")
        return False
    
    return True

def setup_telegram():
    """Guía para configurar Telegram"""
    print("\n🤖 CONFIGURACIÓN DE TELEGRAM:")
    print("1. Crea un bot en Telegram:")
    print("   - Habla con @BotFather en Telegram")
    print("   - Usa /newbot y sigue las instrucciones")
    print("   - Copia el token que te da")
    
    print("\n2. Obtén tu Chat ID:")
    print("   - Habla con @userinfobot en Telegram")
    print("   - Te dará tu Chat ID")
    
    print("\n3. Edita config.yaml con tus datos:")
    print("   - telegram_token: 'TU_TOKEN_AQUI'")
    print("   - telegram_chat_id: 'TU_CHAT_ID_AQUI'")

def setup_camera():
    """Guía para configurar la cámara Tapo"""
    print("\n📹 CONFIGURACIÓN DE CÁMARA TAPO C211:")
    print("1. Conecta la cámara a tu red WiFi usando la app Tapo")
    print("2. Anota la IP de la cámara (puedes verla en la app)")
    print("3. Habilita RTSP en la configuración avanzada de la cámara")
    print("4. Edita config.yaml con los datos de tu cámara:")
    print("   - ip: 'IP_DE_TU_CAMARA'")
    print("   - username: 'admin' (por defecto)")
    print("   - password: 'tu_password'")

def main():
    print("🚀 CONFIGURACIÓN DEL SISTEMA DE DETECCIÓN DE BULLYING")
    print("=" * 50)
    
    # Instalar dependencias
    if not install_requirements():
        return
    
    # Descargar modelos
    if not download_yolo_models():
        return
    
    # Guías de configuración
    setup_telegram()
    setup_camera()
    
    print("\n✅ CONFIGURACIÓN COMPLETADA")
    print("\nPasos siguientes:")
    print("1. Configura config.yaml con tus datos")
    print("2. Ejecuta: python main.py")
    print("3. El sistema comenzará a monitorear en tiempo real")

if __name__ == "__main__":
    main()