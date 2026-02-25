import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import pickle
import json
from datetime import datetime
from torchvision import models, transforms
from hyperparameters import EXPERIMENTS
from train_lstm_model import SequenceDataset, BullyingLSTM

class ExperimentRunner:
    def __init__(self):
        self.results = []
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        
        # Mostrar información de dispositivo
        print("="*70)
        print("INFORMACIÓN DEL DISPOSITIVO")
        print("="*70)
        print(f"Dispositivo seleccionado: {self.device}")
        
        if torch.cuda.is_available():
            print(f"✅ CUDA disponible")
            print(f"GPU: {torch.cuda.get_device_name(0)}")
            print(f"Memoria GPU: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.2f} GB")
            print(f"CUDA Version: {torch.version.cuda}")
            print(f"⚡ Entrenamiento acelerado por GPU")
        else:
            print(f"⚠️ CUDA no disponible")
            print(f"🐌 Entrenamiento en CPU (será más lento)")
            print(f"💡 Para usar GPU, instala: pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118")
        print("="*70)
        
    def train_experiment(self, exp_name, config):
        """Entrena un experimento con configuración específica"""
        
        print("\n" + "="*70)
        print(f"EXPERIMENTO: {exp_name}")
        print(f"Descripción: {config['name']}")
        print("="*70)
        print(f"Hiperparámetros:")
        for key, value in config.items():
            if key != 'name':
                print(f"  {key}: {value}")
        
        # Cargar datasets
        train_dataset = SequenceDataset('dataset_sequences/train/sequences.pkl')
        val_dataset = SequenceDataset('dataset_sequences/val/sequences.pkl')
        
        train_loader = DataLoader(train_dataset, batch_size=config['batch_size'], shuffle=True)
        val_loader = DataLoader(val_dataset, batch_size=config['batch_size'], shuffle=False)
        
        # Crear modelo con hiperparámetros del experimento
        model = BullyingLSTM(
            num_classes=2,
            hidden_size=config['hidden_size'],
            num_layers=config['num_layers']
        ).to(self.device)
        
        # Modificar dropout en LSTM
        model.lstm.dropout = config['dropout']
        
        # Loss con pesos de clase
        class_weights = torch.tensor(config['class_weights']).to(self.device)
        criterion = nn.CrossEntropyLoss(weight=class_weights)
        
        # Optimizador
        if config['optimizer'] == 'adam':
            optimizer = optim.Adam(model.parameters(), lr=config['learning_rate'])
        else:
            optimizer = optim.SGD(model.parameters(), lr=config['learning_rate'])
        
        # Entrenamiento
        best_val_acc = 0.0
        best_epoch = 0
        history = {
            'train_loss': [],
            'train_acc': [],
            'val_acc': []
        }
        
        for epoch in range(config['num_epochs']):
            # Train
            model.train()
            train_loss = 0.0
            train_correct = 0
            train_total = 0
            
            for sequences, labels in train_loader:
                sequences = sequences.to(self.device)
                labels = labels.to(self.device)
                
                optimizer.zero_grad()
                outputs = model(sequences)
                loss = criterion(outputs, labels)
                loss.backward()
                optimizer.step()
                
                train_loss += loss.item()
                _, predicted = torch.max(outputs.data, 1)
                train_total += labels.size(0)
                train_correct += (predicted == labels).sum().item()
            
            train_acc = 100 * train_correct / train_total
            avg_train_loss = train_loss / len(train_loader)
            
            # Validation
            model.eval()
            val_correct = 0
            val_total = 0
            
            with torch.no_grad():
                for sequences, labels in val_loader:
                    sequences = sequences.to(self.device)
                    labels = labels.to(self.device)
                    
                    outputs = model(sequences)
                    _, predicted = torch.max(outputs.data, 1)
                    val_total += labels.size(0)
                    val_correct += (predicted == labels).sum().item()
            
            val_acc = 100 * val_correct / val_total
            
            # Guardar historial
            history['train_loss'].append(avg_train_loss)
            history['train_acc'].append(train_acc)
            history['val_acc'].append(val_acc)
            
            # Mostrar progreso cada 5 épocas
            if (epoch + 1) % 5 == 0 or epoch == 0:
                print(f"Epoch {epoch+1}/{config['num_epochs']} - "
                      f"Loss: {avg_train_loss:.4f}, "
                      f"Train Acc: {train_acc:.2f}%, "
                      f"Val Acc: {val_acc:.2f}%")
            
            # Guardar mejor modelo
            if val_acc > best_val_acc:
                best_val_acc = val_acc
                best_epoch = epoch + 1
                model_path = f"models/{exp_name}_best.pth"
                torch.save(model.state_dict(), model_path)
        
        print(f"\n✅ Mejor resultado: Val Acc = {best_val_acc:.2f}% (Época {best_epoch})")
        
        # Guardar resultados del experimento
        result = {
            'experiment_name': exp_name,
            'description': config['name'],
            'config': config,
            'best_val_acc': best_val_acc,
            'best_epoch': best_epoch,
            'final_train_acc': history['train_acc'][-1],
            'history': history,
            'model_path': f"models/{exp_name}_best.pth"
        }
        
        self.results.append(result)
        return result
    
    def run_all_experiments(self):
        """Ejecuta todos los experimentos definidos"""
        
        print("\n" + "="*70)
        print("INICIO DE EXPERIMENTACIÓN CON MÚLTIPLES CONFIGURACIONES")
        print("="*70)
        print(f"Total de experimentos: {len(EXPERIMENTS)}")
        print(f"Dispositivo de entrenamiento: {self.device}")
        
        if self.device.type == 'cpu':
            print(f"⏱️ Tiempo estimado: ~{len(EXPERIMENTS) * 2.5:.1f} horas (CPU)")
        else:
            print(f"⏱️ Tiempo estimado: ~{len(EXPERIMENTS) * 0.3:.1f} horas (GPU)")
        
        input("\n▶️ Presiona ENTER para iniciar los experimentos...")
        
        for exp_name, config in EXPERIMENTS.items():
            try:
                self.train_experiment(exp_name, config)
            except Exception as e:
                print(f"❌ Error en {exp_name}: {e}")
                import traceback
                traceback.print_exc()
        
        # Comparar resultados
        self.compare_results()
        
        # Guardar resultados
        self.save_results()
    
    def compare_results(self):
        """Compara resultados de todos los experimentos"""
        
        print("\n" + "="*70)
        print("📊 COMPARACIÓN DE EXPERIMENTOS")
        print("="*70)
        
        # Ordenar por mejor accuracy
        sorted_results = sorted(self.results, key=lambda x: x['best_val_acc'], reverse=True)
        
        print(f"\n🏆 RANKING POR VALIDATION ACCURACY:")
        for i, result in enumerate(sorted_results, 1):
            print(f"\n{i}. {result['experiment_name']}")
            print(f"   Descripción: {result['description']}")
            print(f"   Val Accuracy: {result['best_val_acc']:.2f}%")
            print(f"   Train Accuracy: {result['final_train_acc']:.2f}%")
            print(f"   Mejor época: {result['best_epoch']}")
            print(f"   Hiperparámetros clave:")
            print(f"     - Hidden size: {result['config']['hidden_size']}")
            print(f"     - Num layers: {result['config']['num_layers']}")
            print(f"     - Learning rate: {result['config']['learning_rate']}")
            print(f"     - Dropout: {result['config']['dropout']}")
        
        # Mejor modelo
        best = sorted_results[0]
        print(f"\n🥇 MEJOR MODELO: {best['experiment_name']}")
        print(f"   Validation Accuracy: {best['best_val_acc']:.2f}%")
        print(f"   Modelo guardado en: {best['model_path']}")
        
        # Análisis de overfitting
        print(f"\n📈 ANÁLISIS DE OVERFITTING:")
        for result in sorted_results:
            gap = result['final_train_acc'] - result['best_val_acc']
            status = "⚠️ Overfitting" if gap > 10 else "✅ Bien generalizado"
            print(f"   {result['experiment_name']}: Gap = {gap:.2f}% - {status}")
    
    def save_results(self):
        """Guarda resultados en archivo JSON"""
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"experiment_results_{timestamp}.json"
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.results, f, indent=2, ensure_ascii=False)
        
        print(f"\n💾 Resultados guardados en: {filename}")

def main():
    """Función principal"""
    
    runner = ExperimentRunner()
    runner.run_all_experiments()

if __name__ == "__main__":
    main()
