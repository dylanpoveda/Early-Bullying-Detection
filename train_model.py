from ultralytics import YOLO
import os

def train_bullying_model():
    """Entrena un modelo personalizado para detectar bullying"""
    
    # Crear estructura de directorios
    os.makedirs("dataset/train/images", exist_ok=True)
    os.makedirs("dataset/train/labels", exist_ok=True)
    os.makedirs("dataset/val/images", exist_ok=True)
    os.makedirs("dataset/val/labels", exist_ok=True)
    
    # Crear archivo de configuración del dataset
    dataset_config = """
# Dataset de Bullying
path: dataset  # ruta del dataset
train: train/images  # ruta de entrenamiento
val: val/images      # ruta de validación

# Clases
nc: 4  # número de clases
names: ['person', 'fighting', 'weapon', 'aggressive_pose']
"""
    
    with open("dataset.yaml", "w") as f:
        f.write(dataset_config)
    
    print("Estructura de dataset creada:")
    print("dataset/")
    print("├── train/")
    print("│   ├── images/  # Pon aquí tus imágenes de entrenamiento")
    print("│   └── labels/  # Pon aquí tus etiquetas .txt")
    print("├── val/")
    print("│   ├── images/  # Pon aquí tus imágenes de validación")
    print("│   └── labels/  # Pon aquí tus etiquetas .txt")
    print("└── dataset.yaml")
    
    # Cargar modelo base
    model = YOLO('yolov8n.pt')  # Modelo base
    
    print("\nPara entrenar:")
    print("1. Agrega imágenes y etiquetas a las carpetas")
    print("2. Ejecuta: python train_model.py")
    
    return model

def start_training():
    """Inicia el entrenamiento del modelo"""
    if not os.path.exists("dataset/train/images"):
        print("Error: No existe la carpeta de dataset")
        print("Ejecuta primero train_bullying_model()")
        return
    
    # Verificar que hay imágenes
    train_images = len(os.listdir("dataset/train/images"))
    if train_images == 0:
        print("Error: No hay imágenes en dataset/train/images")
        return
    
    print(f"Iniciando entrenamiento con {train_images} imágenes...")
    
    # Cargar modelo
    model = YOLO('yolov8n.pt')
    
    # Entrenar
    results = model.train(
        data='dataset.yaml',
        epochs=100,
        imgsz=640,
        batch=16,
        name='bullying_model'
    )
    
    print("Entrenamiento completado!")
    print("Modelo guardado en: runs/detect/bullying_model/weights/best.pt")

if __name__ == "__main__":
    # Crear estructura
    train_bullying_model()
    
    # Descomentar para entrenar (después de agregar datos)
    # start_training()