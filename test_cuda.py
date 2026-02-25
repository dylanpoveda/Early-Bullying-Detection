import torch

print("PyTorch version:", torch.__version__)
print("CUDA disponible:", torch.cuda.is_available())
print("CUDA version:", torch.version.cuda)
print("Número de GPUs:", torch.cuda.device_count())

if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
    print("Memoria GPU:", torch.cuda.get_device_properties(0).total_memory / 1024**3, "GB")
else:
    print("\n⚠️ CUDA no disponible. Usando CPU.")
