import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader
import pickle
import numpy as np
from torchvision import models, transforms

class SequenceDataset(Dataset):
    def __init__(self, data_path):
        with open(data_path, 'rb') as f:
            self.data = pickle.load(f)
        
        self.transform = transforms.Compose([
            transforms.ToPILImage(),
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])
    
    def __len__(self):
        return len(self.data)
    
    def __getitem__(self, idx):
        item = self.data[idx]
        frames = item['frames']
        label = item['label']
        
        # Transformar cada frame
        transformed_frames = []
        for frame in frames:
            frame_tensor = self.transform(frame)
            transformed_frames.append(frame_tensor)
        
        sequence = torch.stack(transformed_frames)
        return sequence, label

class BullyingLSTM(nn.Module):
    def __init__(self, num_classes=2, hidden_size=256, num_layers=2):
        super(BullyingLSTM, self).__init__()
        
        # CNN para extraer características de cada frame
        resnet = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
        self.cnn = nn.Sequential(*list(resnet.children())[:-1])
        
        # Congelar CNN
        for param in self.cnn.parameters():
            param.requires_grad = False
        
        # LSTM para análisis temporal
        self.lstm = nn.LSTM(
            input_size=512,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=0.5
        )
        
        # Clasificador
        self.fc = nn.Sequential(
            nn.Linear(hidden_size, 128),
            nn.ReLU(),
            nn.Dropout(0.5),
            nn.Linear(128, num_classes)
        )
    
    def forward(self, x):
        batch_size, seq_len, c, h, w = x.size()
        
        # Extraer características CNN de cada frame
        cnn_features = []
        for t in range(seq_len):
            frame = x[:, t, :, :, :]
            features = self.cnn(frame)
            features = features.view(batch_size, -1)
            cnn_features.append(features)
        
        cnn_features = torch.stack(cnn_features, dim=1)
        
        # LSTM
        lstm_out, _ = self.lstm(cnn_features)
        
        # Usar último estado
        last_output = lstm_out[:, -1, :]
        
        # Clasificación
        output = self.fc(last_output)
        
        return output

def train_sequence_model():
    """Entrena modelo LSTM para detección de bullying temporal"""
    
    print("="*60)
    print("ENTRENAMIENTO DE MODELO TEMPORAL (LSTM)")
    print("="*60)
    
    # Cargar datasets
    train_dataset = SequenceDataset('dataset_sequences/train/sequences.pkl')
    val_dataset = SequenceDataset('dataset_sequences/val/sequences.pkl')
    
    train_loader = DataLoader(train_dataset, batch_size=4, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=4, shuffle=False)
    
    print(f"Train: {len(train_dataset)} secuencias")
    print(f"Val: {len(val_dataset)} secuencias")
    
    # Modelo
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    print(f"Dispositivo: {device}")
    
    model = BullyingLSTM().to(device)
    
    # Pesos de clase para reducir sensibilidad al bullying
    # [peso_bullying, peso_normal] - Mayor peso a normal = menos sensible a bullying
    class_weights = torch.tensor([0.4, 0.6]).to(device)  # Favorece clase normal
    criterion = nn.CrossEntropyLoss(weight=class_weights)
    optimizer = optim.Adam(model.parameters(), lr=0.001)
    
    # Entrenamiento
    num_epochs = 30
    best_acc = 0.0
    
    for epoch in range(num_epochs):
        # Train
        model.train()
        train_loss = 0.0
        train_correct = 0
        train_total = 0
        
        for sequences, labels in train_loader:
            sequences = sequences.to(device)
            labels = labels.to(device)
            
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
        
        # Validation
        model.eval()
        val_correct = 0
        val_total = 0
        
        with torch.no_grad():
            for sequences, labels in val_loader:
                sequences = sequences.to(device)
                labels = labels.to(device)
                
                outputs = model(sequences)
                _, predicted = torch.max(outputs.data, 1)
                val_total += labels.size(0)
                val_correct += (predicted == labels).sum().item()
        
        val_acc = 100 * val_correct / val_total
        
        print(f"Epoch {epoch+1}/{num_epochs} - "
              f"Train Loss: {train_loss/len(train_loader):.4f}, "
              f"Train Acc: {train_acc:.2f}%, "
              f"Val Acc: {val_acc:.2f}%")
        
        # Guardar mejor modelo
        if val_acc > best_acc:
            best_acc = val_acc
            torch.save(model.state_dict(), 'models/bullying_lstm.pth')
            print(f"  Mejor modelo guardado! Val Acc: {val_acc:.2f}%")
    
    print("\n" + "="*60)
    print("ENTRENAMIENTO COMPLETADO")
    print(f"Mejor precisión: {best_acc:.2f}%")
    print("Modelo guardado: models/bullying_lstm.pth")
    print("="*60)

if __name__ == "__main__":
    train_sequence_model()