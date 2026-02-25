"""
Configuración de hiperparámetros para entrenamiento del modelo BullyingLSTM
Modifica estos valores para experimentar con diferentes configuraciones
"""

# Configuraciones de experimentos
EXPERIMENTS = {
    'experiment_1_baseline': {
        'name': 'Baseline - Configuración original',
        'hidden_size': 256,
        'num_layers': 2,
        'dropout': 0.5,
        'batch_size': 4,
        'learning_rate': 0.001,
        'num_epochs': 30,
        'class_weights': [0.4, 0.6],  # [bullying, normal]
        'optimizer': 'adam'
    },
    
    'experiment_2_more_capacity': {
        'name': 'Mayor capacidad - LSTM más grande',
        'hidden_size': 512,
        'num_layers': 3,
        'dropout': 0.5,
        'batch_size': 4,
        'learning_rate': 0.001,
        'num_epochs': 30,
        'class_weights': [0.4, 0.6],
        'optimizer': 'adam'
    },
    
    'experiment_3_balanced_weights': {
        'name': 'Pesos balanceados - Sin sesgo',
        'hidden_size': 256,
        'num_layers': 2,
        'dropout': 0.5,
        'batch_size': 4,
        'learning_rate': 0.001,
        'num_epochs': 30,
        'class_weights': [0.5, 0.5],  # Balanceado
        'optimizer': 'adam'
    },
    
    'experiment_4_higher_lr': {
        'name': 'Learning rate alto - Convergencia rápida',
        'hidden_size': 256,
        'num_layers': 2,
        'dropout': 0.5,
        'batch_size': 4,
        'learning_rate': 0.005,  # 5x más alto
        'num_epochs': 30,
        'class_weights': [0.4, 0.6],
        'optimizer': 'adam'
    },
    
    'experiment_5_regularization': {
        'name': 'Mayor regularización - Prevenir overfitting',
        'hidden_size': 256,
        'num_layers': 2,
        'dropout': 0.7,  # Más dropout
        'batch_size': 4,
        'learning_rate': 0.001,
        'num_epochs': 30,
        'class_weights': [0.4, 0.6],
        'optimizer': 'adam'
    }
}

# Configuración por defecto (si no se especifica experimento)
DEFAULT_CONFIG = EXPERIMENTS['experiment_1_baseline']
