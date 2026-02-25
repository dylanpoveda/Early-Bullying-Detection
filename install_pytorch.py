import subprocess
import sys

print("Instalando PyTorch y dependencias...")

# Instalar PyTorch (CPU version)
subprocess.check_call([
    sys.executable, "-m", "pip", "install", 
    "torch", "torchvision", "--index-url", 
    "https://download.pytorch.org/whl/cpu"
])

print("PyTorch instalado correctamente")