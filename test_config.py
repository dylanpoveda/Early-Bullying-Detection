from config import Config

try:
    print("Cargando configuración...")
    config = Config()
    
    print("\n✅ Configuración cargada correctamente:")
    print(f"   violence_threshold: {config.violence_threshold}")
    print(f"   min_consecutive_detections: {config.min_consecutive_detections}")
    print(f"   detection_window: {config.detection_window}")
    print(f"   yolo_model: {config.yolo_model}")
    
except Exception as e:
    print(f"\n❌ Error cargando configuración: {e}")
    import traceback
    traceback.print_exc()
