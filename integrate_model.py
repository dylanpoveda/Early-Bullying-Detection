import shutil
import os
from config import Config

def integrate_custom_model():
    """Integra el modelo entrenado al sistema principal"""
    
    # Buscar modelo entrenado
    model_path = None
    if os.path.exists("runs/detect"):
        for folder in os.listdir("runs/detect"):
            if "bullying_model" in folder:
                best_model = f"runs/detect/{folder}/weights/best.pt"
                if os.path.exists(best_model):
                    model_path = best_model
                    break
    
    if not model_path:
        print("Error: No se encontró modelo entrenado")
        print("Ejecuta primero el entrenamiento")
        return False
    
    # Copiar modelo a carpeta models
    target_path = "models/bullying_custom.pt"
    shutil.copy2(model_path, target_path)
    
    print(f"Modelo copiado a: {target_path}")
    
    # Actualizar configuración
    update_config_for_custom_model()
    
    print("Modelo integrado exitosamente!")
    return True

def update_config_for_custom_model():
    """Actualiza config.yaml para usar el modelo personalizado"""
    
    config_content = """camera:
  ip: "192.168.0.10"
  username: "admin1234"
  password: "admin1234"
  rtsp_port: 554

models:
  yolo_path: "models/yolov8n.pt"
  weapon_path: "models/weapon_detection.pt"
  bullying_path: "models/bullying_custom.pt"  # Modelo personalizado

alerts:
  telegram_token: "8224897639:AAG5_yJbUtgheMWmqI7G3FejX4w5XentSP8"
  telegram_chat_id: "8330833513"

detection:
  confidence: 0.5
  violence_score: 0.7
  frame_skip: 2
  person_alert: false
  weapon_alert: true
  bullying_alert: true  # Usar modelo personalizado
  weapon_cooldown: 15
"""
    
    with open("config.yaml", "w") as f:
        f.write(config_content)
    
    print("Configuración actualizada")

def test_custom_model():
    """Prueba el modelo personalizado"""
    from ultralytics import YOLO
    
    if not os.path.exists("models/bullying_custom.pt"):
        print("Error: Modelo personalizado no encontrado")
        return
    
    model = YOLO("models/bullying_custom.pt")
    
    # Probar con imagen de ejemplo
    test_image = input("Ruta de imagen para probar (Enter para omitir): ")
    
    if test_image and os.path.exists(test_image):
        results = model(test_image)
        
        print("Detecciones:")
        for detection in results[0].boxes:
            class_id = int(detection.cls)
            confidence = float(detection.conf)
            print(f"Clase {class_id}: {confidence:.2f}")
    
    print("Modelo personalizado listo para usar")

if __name__ == "__main__":
    print("INTEGRACIÓN DE MODELO PERSONALIZADO")
    print("=" * 40)
    
    if integrate_custom_model():
        test_custom_model()
        print("\nPara usar el modelo personalizado:")
        print("1. El sistema ahora usará bullying_custom.pt")
        print("2. Ejecuta: python main.py")
    else:
        print("Primero entrena el modelo con train_model.py")