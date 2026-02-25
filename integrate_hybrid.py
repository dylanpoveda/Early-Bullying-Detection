import shutil
import os

def integrate_hybrid_model():
    """Integra el modelo híbrido al sistema principal"""
    
    print("INTEGRACION DE MODELO HIBRIDO")
    print("="*50)
    
    # Verificar que existe el modelo entrenado
    model_path = "runs/detect/bullying_model/weights/best.pt"
    
    if not os.path.exists(model_path):
        print("Error: Modelo personalizado no encontrado")
        print("Ejecuta primero: python train_bullying_model.py")
        return False
    
    print(f"Modelo encontrado: {model_path}")
    
    # Actualizar main.py para usar detector híbrido
    print("\nActualizando sistema principal...")
    
    with open('main.py', 'r') as f:
        content = f.read()
    
    # Cambiar importación
    content = content.replace(
        'from bullying_detector_mediapipe import BullyingDetector',
        'from hybrid_detector import HybridBullyingDetector as BullyingDetector'
    )
    
    with open('main.py', 'w') as f:
        f.write(content)
    
    print("Sistema actualizado exitosamente!")
    print("\n" + "="*50)
    print("MODELO HIBRIDO INTEGRADO")
    print("="*50)
    print("\nCaracterísticas:")
    print("- Modelo personalizado de bullying (50%)")
    print("- Análisis de poses con MediaPipe (30%)")
    print("- Análisis de proximidad (20%)")
    print("\nPara usar el sistema:")
    print("python main.py")
    
    return True

if __name__ == "__main__":
    integrate_hybrid_model()