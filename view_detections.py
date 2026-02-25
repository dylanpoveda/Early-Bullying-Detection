"""
Script para visualizar y gestionar las detecciones de bullying guardadas
"""
import json
import os
from datetime import datetime
import cv2

class DetectionViewer:
    def __init__(self, evidence_dir='detections_evidence'):
        self.evidence_dir = evidence_dir
        self.images_dir = os.path.join(evidence_dir, 'images')
        self.logs_dir = os.path.join(evidence_dir, 'logs')
    
    def list_all_detections(self):
        """Lista todas las detecciones guardadas"""
        all_detections = []
        
        if not os.path.exists(self.logs_dir):
            print("No hay detecciones guardadas")
            return []
        
        # Leer todos los archivos de log
        for log_file in sorted(os.listdir(self.logs_dir)):
            if log_file.endswith('.json'):
                log_path = os.path.join(self.logs_dir, log_file)
                with open(log_path, 'r', encoding='utf-8') as f:
                    detections = json.load(f)
                    all_detections.extend(detections)
        
        return all_detections
    
    def print_summary(self):
        """Imprime resumen de todas las detecciones"""
        detections = self.list_all_detections()
        
        if not detections:
            print("No hay detecciones registradas")
            return
        
        print("\n" + "="*70)
        print(f"RESUMEN DE DETECCIONES DE BULLYING")
        print("="*70)
        print(f"Total de detecciones: {len(detections)}")
        print("="*70)
        
        for det in detections:
            print(f"\nDetección #{det['detection_id']:04d}")
            print(f"  Fecha/Hora: {det['timestamp']}")
            print(f"  Confianza: {det['confidence']:.2f}")
            print(f"  Ratio de detección: {det['detection_ratio']}")
            print(f"  Personas detectadas: {det['people_count']}")
            print(f"  Armas detectadas: {det['weapons_count']}")
            print(f"  Imagen: {os.path.basename(det['image_path']) if det['image_path'] else 'N/A'}")
            print("-"*70)
    
    def get_statistics(self):
        """Obtiene estadísticas de las detecciones"""
        detections = self.list_all_detections()
        
        if not detections:
            return None
        
        stats = {
            'total_detections': len(detections),
            'avg_confidence': sum(d['confidence'] for d in detections) / len(detections),
            'max_confidence': max(d['confidence'] for d in detections),
            'min_confidence': min(d['confidence'] for d in detections),
            'total_people': sum(d['people_count'] for d in detections),
            'avg_people': sum(d['people_count'] for d in detections) / len(detections),
            'detections_with_weapons': sum(1 for d in detections if d['weapons_count'] > 0),
            'dates': list(set(d['timestamp'].split()[0] for d in detections))
        }
        
        return stats
    
    def print_statistics(self):
        """Imprime estadísticas de las detecciones"""
        stats = self.get_statistics()
        
        if not stats:
            print("No hay estadísticas disponibles")
            return
        
        print("\n" + "="*70)
        print("ESTADÍSTICAS DE DETECCIONES")
        print("="*70)
        print(f"Total de detecciones: {stats['total_detections']}")
        print(f"Confianza promedio: {stats['avg_confidence']:.2f}")
        print(f"Confianza máxima: {stats['max_confidence']:.2f}")
        print(f"Confianza mínima: {stats['min_confidence']:.2f}")
        print(f"Total de personas detectadas: {stats['total_people']}")
        print(f"Promedio de personas por detección: {stats['avg_people']:.2f}")
        print(f"Detecciones con armas: {stats['detections_with_weapons']}")
        print(f"Días con detecciones: {len(stats['dates'])}")
        print("="*70)
    
    def view_detection_image(self, detection_id):
        """Muestra la imagen de una detección específica"""
        detections = self.list_all_detections()
        
        detection = next((d for d in detections if d['detection_id'] == detection_id), None)
        
        if not detection:
            print(f"Detección #{detection_id} no encontrada")
            return
        
        image_path = detection['image_path']
        
        if not image_path or not os.path.exists(image_path):
            print(f"Imagen no encontrada: {image_path}")
            return
        
        # Cargar y mostrar imagen
        img = cv2.imread(image_path)
        
        # Añadir información en la imagen
        info_text = [
            f"Deteccion #{detection['detection_id']:04d}",
            f"Fecha: {detection['timestamp']}",
            f"Confianza: {detection['confidence']:.2f}",
            f"Personas: {detection['people_count']}"
        ]
        
        y_offset = 30
        for text in info_text:
            cv2.putText(img, text, (10, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            y_offset += 30
        
        # Mostrar imagen
        cv2.imshow(f"Deteccion #{detection_id}", img)
        print(f"\nMostrando detección #{detection_id}")
        print("Presiona cualquier tecla para cerrar...")
        cv2.waitKey(0)
        cv2.destroyAllWindows()
    
    def export_report(self, output_file='detection_report.txt'):
        """Exporta un reporte de todas las detecciones"""
        detections = self.list_all_detections()
        stats = self.get_statistics()
        
        if not detections:
            print("No hay detecciones para exportar")
            return
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("="*70 + "\n")
            f.write("REPORTE DE DETECCIONES DE BULLYING\n")
            f.write(f"Generado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("="*70 + "\n\n")
            
            # Estadísticas
            f.write("ESTADÍSTICAS GENERALES\n")
            f.write("-"*70 + "\n")
            f.write(f"Total de detecciones: {stats['total_detections']}\n")
            f.write(f"Confianza promedio: {stats['avg_confidence']:.2f}\n")
            f.write(f"Confianza máxima: {stats['max_confidence']:.2f}\n")
            f.write(f"Confianza mínima: {stats['min_confidence']:.2f}\n")
            f.write(f"Promedio de personas: {stats['avg_people']:.2f}\n")
            f.write(f"Detecciones con armas: {stats['detections_with_weapons']}\n")
            f.write(f"Días con detecciones: {len(stats['dates'])}\n\n")
            
            # Detalle de cada detección
            f.write("DETALLE DE DETECCIONES\n")
            f.write("="*70 + "\n\n")
            
            for det in detections:
                f.write(f"Detección #{det['detection_id']:04d}\n")
                f.write(f"  Fecha/Hora: {det['timestamp']}\n")
                f.write(f"  Confianza: {det['confidence']:.2f}\n")
                f.write(f"  Ratio: {det['detection_ratio']}\n")
                f.write(f"  Personas: {det['people_count']}\n")
                f.write(f"  Armas: {det['weapons_count']}\n")
                f.write(f"  Imagen: {os.path.basename(det['image_path']) if det['image_path'] else 'N/A'}\n")
                f.write("-"*70 + "\n\n")
        
        print(f"✓ Reporte exportado a: {output_file}")


def main():
    """Función principal con menú interactivo"""
    viewer = DetectionViewer()
    
    while True:
        print("\n" + "="*70)
        print("VISOR DE DETECCIONES DE BULLYING")
        print("="*70)
        print("1. Ver resumen de todas las detecciones")
        print("2. Ver estadísticas")
        print("3. Ver imagen de una detección específica")
        print("4. Exportar reporte completo")
        print("5. Salir")
        print("="*70)
        
        choice = input("\nSelecciona una opción: ").strip()
        
        if choice == '1':
            viewer.print_summary()
        elif choice == '2':
            viewer.print_statistics()
        elif choice == '3':
            try:
                det_id = int(input("Ingresa el ID de la detección: "))
                viewer.view_detection_image(det_id)
            except ValueError:
                print("ID inválido")
        elif choice == '4':
            filename = input("Nombre del archivo (Enter para 'detection_report.txt'): ").strip()
            if not filename:
                filename = 'detection_report.txt'
            viewer.export_report(filename)
        elif choice == '5':
            print("Saliendo...")
            break
        else:
            print("Opción inválida")


if __name__ == '__main__':
    main()
