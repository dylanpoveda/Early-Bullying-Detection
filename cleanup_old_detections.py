"""
Script para limpiar detecciones antiguas del sistema
"""
import os
import json
import argparse
from datetime import datetime, timedelta

class DetectionCleaner:
    def __init__(self, evidence_dir='detections_evidence'):
        self.evidence_dir = evidence_dir
        self.images_dir = os.path.join(evidence_dir, 'images')
        self.logs_dir = os.path.join(evidence_dir, 'logs')
    
    def get_old_detections(self, days=30):
        """Obtiene detecciones más antiguas que X días"""
        cutoff_date = datetime.now() - timedelta(days=days)
        old_detections = []
        
        if not os.path.exists(self.logs_dir):
            return old_detections
        
        for log_file in os.listdir(self.logs_dir):
            if log_file.endswith('.json'):
                log_path = os.path.join(self.logs_dir, log_file)
                
                with open(log_path, 'r', encoding='utf-8') as f:
                    detections = json.load(f)
                
                for det in detections:
                    det_date = datetime.strptime(det['timestamp'], '%Y-%m-%d %H:%M:%S')
                    
                    if det_date < cutoff_date:
                        old_detections.append({
                            'detection': det,
                            'log_file': log_path
                        })
        
        return old_detections
    
    def clean_old_detections(self, days=30, dry_run=True):
        """Elimina detecciones antiguas"""
        old_detections = self.get_old_detections(days)
        
        if not old_detections:
            print(f"No hay detecciones más antiguas que {days} días")
            return 0
        
        print(f"\nEncontradas {len(old_detections)} detecciones antiguas (>{days} días)")
        
        if dry_run:
            print("\n[MODO SIMULACIÓN - No se eliminará nada]")
            for item in old_detections:
                det = item['detection']
                print(f"  - Detección #{det['detection_id']:04d} ({det['timestamp']})")
            print(f"\nPara eliminar realmente, ejecuta con --confirm")
            return 0
        
        # Confirmar eliminación
        response = input(f"\n¿Eliminar {len(old_detections)} detecciones? (si/no): ")
        if response.lower() not in ['si', 'sí', 's', 'yes', 'y']:
            print("Operación cancelada")
            return 0
        
        deleted_count = 0
        
        # Eliminar imágenes
        for item in old_detections:
            det = item['detection']
            image_path = det.get('image_path')
            
            if image_path and os.path.exists(image_path):
                try:
                    os.remove(image_path)
                    print(f"✓ Imagen eliminada: {os.path.basename(image_path)}")
                    deleted_count += 1
                except Exception as e:
                    print(f"✗ Error eliminando imagen: {e}")
        
        # Actualizar archivos JSON (eliminar entradas antiguas)
        log_files_to_update = {}
        for item in old_detections:
            log_file = item['log_file']
            if log_file not in log_files_to_update:
                log_files_to_update[log_file] = []
            log_files_to_update[log_file].append(item['detection']['detection_id'])
        
        for log_file, ids_to_remove in log_files_to_update.items():
            try:
                with open(log_file, 'r', encoding='utf-8') as f:
                    detections = json.load(f)
                
                # Filtrar detecciones antiguas
                updated_detections = [d for d in detections if d['detection_id'] not in ids_to_remove]
                
                if updated_detections:
                    # Guardar archivo actualizado
                    with open(log_file, 'w', encoding='utf-8') as f:
                        json.dump(updated_detections, f, indent=2, ensure_ascii=False)
                    print(f"✓ Log actualizado: {os.path.basename(log_file)}")
                else:
                    # Eliminar archivo si está vacío
                    os.remove(log_file)
                    print(f"✓ Log vacío eliminado: {os.path.basename(log_file)}")
                
            except Exception as e:
                print(f"✗ Error actualizando log: {e}")
        
        print(f"\n✓ Limpieza completada: {deleted_count} archivos eliminados")
        return deleted_count
    
    def get_storage_info(self):
        """Obtiene información de almacenamiento"""
        total_size = 0
        file_count = 0
        
        if os.path.exists(self.images_dir):
            for filename in os.listdir(self.images_dir):
                filepath = os.path.join(self.images_dir, filename)
                if os.path.isfile(filepath):
                    total_size += os.path.getsize(filepath)
                    file_count += 1
        
        return {
            'total_size_mb': total_size / (1024 * 1024),
            'file_count': file_count,
            'avg_size_kb': (total_size / file_count / 1024) if file_count > 0 else 0
        }
    
    def print_storage_info(self):
        """Imprime información de almacenamiento"""
        info = self.get_storage_info()
        
        print("\n" + "="*70)
        print("INFORMACIÓN DE ALMACENAMIENTO")
        print("="*70)
        print(f"Total de archivos: {info['file_count']}")
        print(f"Espacio utilizado: {info['total_size_mb']:.2f} MB")
        print(f"Tamaño promedio por archivo: {info['avg_size_kb']:.2f} KB")
        print("="*70)


def main():
    parser = argparse.ArgumentParser(description='Limpieza de detecciones antiguas')
    parser.add_argument('--days', type=int, default=30, 
                       help='Días de antigüedad para eliminar (default: 30)')
    parser.add_argument('--confirm', action='store_true',
                       help='Confirmar eliminación (sin esto solo simula)')
    parser.add_argument('--info', action='store_true',
                       help='Mostrar información de almacenamiento')
    
    args = parser.parse_args()
    
    cleaner = DetectionCleaner()
    
    if args.info:
        cleaner.print_storage_info()
    else:
        cleaner.clean_old_detections(days=args.days, dry_run=not args.confirm)


if __name__ == '__main__':
    main()
