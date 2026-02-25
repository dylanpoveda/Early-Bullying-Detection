import os
import subprocess
import sys

def download_yolo_models():
    """Descarga los modelos YOLO necesarios"""
    print("Descargando modelos YOLO...")
    
    if not os.path.exists("models"):
        os.makedirs("models")
    
    try:
        from ultralytics import YOLO
        
        # Descargar YOLOv8 nano
        print("Descargando YOLOv8 nano...")
        model = YOLO('yolov8n.pt')
        
        print("Modelo YOLO descargado correctamente")
        print("Para deteccion de armas, necesitas un modelo especializado")
        
    except Exception as e:
        print(f"Error descargando modelos: {e}")
        return False
    
    return True

def main():
    print("CONFIGURACION DEL SISTEMA DE DETECCION DE BULLYING")
    print("=" * 50)
    
    # Descargar modelos
    if not download_yolo_models():
        return
    
    print("\nCONFIGURACION COMPLETADA")
    print("\nPasos siguientes:")
    print("1. Configura config.yaml con tus datos")
    print("2. Ejecuta: python main.py")

if __name__ == "__main__":
    main()