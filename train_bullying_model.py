from ultralytics import YOLO
import os

def train_bullying_model():
    """Entrena modelo personalizado de detección de bullying"""
    
    print("="*60)
    print("ENTRENAMIENTO DE MODELO PERSONALIZADO DE BULLYING")
    print("="*60)
    
    # Verificar que existe el dataset
    if not os.path.exists("dataset_processed/dataset.yaml"):
        print("Error: Dataset no encontrado")
        print("Ejecuta primero: python process_dataset.py")
        return
    
    # Cargar modelo base YOLOv8s
    print("\nCargando modelo base YOLOv8s...")
    model = YOLO('models/yolov8s.pt')
    
    # Entrenar modelo
    print("\nIniciando entrenamiento...")
    print("Esto puede tomar varios minutos...\n")
    
    results = model.train(
        data='dataset_processed/dataset.yaml',
        epochs=50,              # Número de épocas
        imgsz=640,              # Tamaño de imagen
        batch=16,               # Tamaño de batch
        name='bullying_model',  # Nombre del modelo
        patience=10,            # Early stopping
        save=True,              # Guardar checkpoints
        plots=True,             # Generar gráficas
        device='cpu'            # Usar CPU (cambiar a 0 para GPU)
    )
    
    print("\n" + "="*60)
    print("ENTRENAMIENTO COMPLETADO")
    print("="*60)
    print(f"Modelo guardado en: runs/detect/bullying_model/weights/best.pt")
    print(f"Gráficas en: runs/detect/bullying_model/")
    
    return results

def validate_model():
    """Valida el modelo entrenado"""
    
    model_path = "runs/detect/bullying_model/weights/best.pt"
    
    if not os.path.exists(model_path):
        print("Error: Modelo no encontrado. Entrena primero el modelo.")
        return
    
    print("\nValidando modelo...")
    model = YOLO(model_path)
    
    metrics = model.val(data='dataset_processed/dataset.yaml')
    
    print("\nMétricas del modelo:")
    print(f"mAP50: {metrics.box.map50:.3f}")
    print(f"mAP50-95: {metrics.box.map:.3f}")
    
    return metrics

if __name__ == "__main__":
    # Entrenar modelo
    train_bullying_model()
    
    # Validar modelo
    validate_model()