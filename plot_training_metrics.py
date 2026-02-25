import json
import matplotlib.pyplot as plt
import numpy as np

# Cargar resultados de experimentos
with open('experiment_results_20260216_001403.json', 'r') as f:
    experiments = json.load(f)

# Configurar estilo
plt.style.use('seaborn-v0_8-darkgrid')
colors = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#6A994E']

# Crear figura con subplots
fig, axes = plt.subplots(2, 2, figsize=(15, 10))
fig.suptitle('Evolución de Métricas de Entrenamiento - Modelo LSTM Bullying', fontsize=16, fontweight='bold')

# 1. Precisión de Entrenamiento vs Validación (Baseline)
ax1 = axes[0, 0]
baseline = experiments[0]
epochs = range(1, len(baseline['history']['train_acc']) + 1)
ax1.plot(epochs, baseline['history']['train_acc'], 'o-', color=colors[0], label='Train', linewidth=2, markersize=4)
ax1.plot(epochs, baseline['history']['val_acc'], 's-', color=colors[1], label='Validation', linewidth=2, markersize=4)
ax1.axvline(x=baseline['best_epoch'], color='red', linestyle='--', alpha=0.7, label=f'Best Epoch ({baseline["best_epoch"]})')
ax1.set_xlabel('Época', fontsize=11)
ax1.set_ylabel('Precisión (%)', fontsize=11)
ax1.set_title('Baseline - Precisión Train vs Validation', fontsize=12, fontweight='bold')
ax1.legend(loc='lower right')
ax1.grid(True, alpha=0.3)
ax1.set_ylim([50, 100])

# 2. Loss de Entrenamiento (Baseline)
ax2 = axes[0, 1]
ax2.plot(epochs, baseline['history']['train_loss'], 'o-', color=colors[2], linewidth=2, markersize=4)
ax2.axvline(x=baseline['best_epoch'], color='red', linestyle='--', alpha=0.7, label=f'Best Epoch ({baseline["best_epoch"]})')
ax2.set_xlabel('Época', fontsize=11)
ax2.set_ylabel('Loss', fontsize=11)
ax2.set_title('Baseline - Evolución del Loss', fontsize=12, fontweight='bold')
ax2.legend(loc='upper right')
ax2.grid(True, alpha=0.3)

# 3. Comparación de Precisión de Validación entre Experimentos
ax3 = axes[1, 0]
for i, exp in enumerate(experiments):
    if exp['best_val_acc'] > 70:  # Solo mostrar experimentos exitosos
        epochs_exp = range(1, len(exp['history']['val_acc']) + 1)
        ax3.plot(epochs_exp, exp['history']['val_acc'], 'o-', 
                color=colors[i % len(colors)], label=exp['config']['name'], 
                linewidth=2, markersize=3, alpha=0.8)
ax3.set_xlabel('Época', fontsize=11)
ax3.set_ylabel('Precisión de Validación (%)', fontsize=11)
ax3.set_title('Comparación de Experimentos - Validación', fontsize=12, fontweight='bold')
ax3.legend(loc='lower right', fontsize=8)
ax3.grid(True, alpha=0.3)
ax3.set_ylim([65, 100])

# 4. Mejor Precisión por Experimento (Gráfico de Barras)
ax4 = axes[1, 1]
exp_names = ['Baseline', 'Mayor\nCapacidad', 'Pesos\nBalanceados', 'LR Alto', 'Mayor\nRegularización']
best_accs = [exp['best_val_acc'] for exp in experiments]
bars = ax4.bar(exp_names, best_accs, color=colors, alpha=0.8, edgecolor='black')

# Añadir valores sobre las barras
for i, (bar, acc) in enumerate(zip(bars, best_accs)):
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height,
            f'{acc:.2f}%',
            ha='center', va='bottom', fontsize=9, fontweight='bold')

ax4.set_ylabel('Mejor Precisión de Validación (%)', fontsize=11)
ax4.set_title('Comparación de Mejor Precisión por Experimento', fontsize=12, fontweight='bold')
ax4.set_ylim([0, 100])
ax4.grid(True, alpha=0.3, axis='y')
ax4.tick_params(axis='x', labelsize=9)

plt.tight_layout()
plt.savefig('training_metrics_evolution.png', dpi=300, bbox_inches='tight')
print("✓ Gráfico guardado como 'training_metrics_evolution.png'")

# Crear segundo gráfico: Análisis detallado del mejor modelo
fig2, axes2 = plt.subplots(1, 2, figsize=(14, 5))
fig2.suptitle('Análisis Detallado - Experimento 3: Pesos Balanceados (Mejor Modelo)', 
              fontsize=14, fontweight='bold')

best_exp = experiments[2]  # Experimento 3 tiene mejor precisión
epochs_best = range(1, len(best_exp['history']['train_acc']) + 1)

# Gráfico 1: Train vs Validation Accuracy
ax1 = axes2[0]
ax1.plot(epochs_best, best_exp['history']['train_acc'], 'o-', 
        color='#2E86AB', label='Train', linewidth=2.5, markersize=5)
ax1.plot(epochs_best, best_exp['history']['val_acc'], 's-', 
        color='#A23B72', label='Validation', linewidth=2.5, markersize=5)
ax1.axvline(x=best_exp['best_epoch'], color='red', linestyle='--', 
           linewidth=2, alpha=0.7, label=f'Mejor Época: {best_exp["best_epoch"]}')
ax1.axhline(y=best_exp['best_val_acc'], color='green', linestyle=':', 
           linewidth=2, alpha=0.7, label=f'Mejor Val Acc: {best_exp["best_val_acc"]:.2f}%')

# Marcar el punto óptimo
ax1.plot(best_exp['best_epoch'], best_exp['best_val_acc'], 
        'r*', markersize=20, label='Punto Óptimo')

ax1.set_xlabel('Época', fontsize=12)
ax1.set_ylabel('Precisión (%)', fontsize=12)
ax1.set_title('Evolución de Precisión', fontsize=13, fontweight='bold')
ax1.legend(loc='lower right', fontsize=10)
ax1.grid(True, alpha=0.3)
ax1.set_ylim([70, 100])

# Gráfico 2: Gap entre Train y Validation (Overfitting)
ax2 = axes2[1]
gap = [train - val for train, val in zip(best_exp['history']['train_acc'], 
                                          best_exp['history']['val_acc'])]
ax2.plot(epochs_best, gap, 'o-', color='#F18F01', linewidth=2.5, markersize=5)
ax2.axhline(y=0, color='black', linestyle='-', linewidth=1, alpha=0.5)
ax2.axvline(x=best_exp['best_epoch'], color='red', linestyle='--', 
           linewidth=2, alpha=0.7, label=f'Mejor Época: {best_exp["best_epoch"]}')
ax2.fill_between(epochs_best, 0, gap, where=[g > 0 for g in gap], 
                alpha=0.3, color='orange', label='Overfitting')
ax2.fill_between(epochs_best, 0, gap, where=[g < 0 for g in gap], 
                alpha=0.3, color='green', label='Underfitting')

ax2.set_xlabel('Época', fontsize=12)
ax2.set_ylabel('Gap Train-Validation (%)', fontsize=12)
ax2.set_title('Análisis de Overfitting', fontsize=13, fontweight='bold')
ax2.legend(loc='upper right', fontsize=10)
ax2.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('best_model_analysis.png', dpi=300, bbox_inches='tight')
print("✓ Gráfico guardado como 'best_model_analysis.png'")

# Imprimir resumen estadístico
print("\n" + "="*60)
print("RESUMEN DE EXPERIMENTOS")
print("="*60)
for i, exp in enumerate(experiments, 1):
    print(f"\nExperimento {i}: {exp['config']['name']}")
    print(f"  - Mejor Precisión Validación: {exp['best_val_acc']:.2f}%")
    print(f"  - Mejor Época: {exp['best_epoch']}")
    print(f"  - Precisión Final Train: {exp['final_train_acc']:.2f}%")
    print(f"  - Gap Train-Val: {exp['final_train_acc'] - exp['history']['val_acc'][-1]:.2f}%")

print("\n" + "="*60)
print("MODELO SELECCIONADO: Experimento 3 - Pesos Balanceados")
print(f"Razón: Mejor precisión de validación ({best_exp['best_val_acc']:.2f}%)")
print(f"       con gap train-val controlado en época {best_exp['best_epoch']}")
print("="*60)

plt.show()
