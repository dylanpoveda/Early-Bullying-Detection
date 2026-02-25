import cv2
import asyncio
import time
from config import Config
from camera_capture import TapoCameraCapture
from temporal_detector import TemporalBullyingDetector as BullyingDetector
from alert_system import AlertSystem

class BullyingMonitoringSystem:
    def __init__(self):
        self.config = Config()
        self.camera = TapoCameraCapture(self.config)
        self.detector = BullyingDetector(self.config)
        self.alert_system = AlertSystem(self.config)
        self.running = False
        
    async def start_monitoring(self):
        """Inicia el sistema de monitoreo"""
        print("Iniciando sistema de deteccion de bullying...")
        
        # Probar conexión con Telegram
        if await self.alert_system.test_connection():
            print("Conexion con Telegram establecida")
        else:
            print("Telegram no configurado o error de conexion")
        
        # Iniciar captura de cámara
        if not self.camera.start_capture():
            print("Error conectando con la camara")
            return
        
        print("Camara conectada exitosamente")
        print("Iniciando deteccion en tiempo real...")
        print("Presiona 'q' para salir")
        
        self.running = True
        frame_count = 0
        
        try:
            while self.running:
                frame = self.camera.get_frame()
                
                if frame is not None:
                    frame_count += 1
                    
                    # Procesar cada N frames para optimizar rendimiento
                    if frame_count % self.config.frame_skip == 0:
                        # Detectar violencia
                        results = self.detector.detect_violence(frame)
                        
                        # Dibujar detecciones
                        annotated_frame = self.detector.draw_detections(frame, results)
                        
                        # Enviar alerta si se detecta violencia
                        if results['violence_detected']:
                            await self.alert_system.send_alert(results, annotated_frame)
                            self.alert_system.log_incident(results)
                        
                        # Mostrar frame con detecciones
                        cv2.imshow('Deteccion de Bullying - Modelo Temporal', annotated_frame)
                        
                        # Mostrar estadísticas en consola
                        if frame_count % 30 == 0:
                            self._print_stats(results)
                    
                    # Salir con 'q'
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
                
                await asyncio.sleep(0.01)
                
        except KeyboardInterrupt:
            print("\nDeteniendo sistema...")
        finally:
            self.stop_monitoring()
    
    def stop_monitoring(self):
        """Detiene el sistema de monitoreo"""
        self.running = False
        self.camera.stop_capture()
        cv2.destroyAllWindows()
        print("Sistema detenido correctamente")
    
    def _print_stats(self, results):
        """Imprime estadisticas del sistema"""
        status = "BULLYING" if results['violence_detected'] else "NORMAL"
        bullying_type = results.get('bullying_type', 'temporal')
        print(f"{status} | Confianza: {results['confidence']:.2f} | Tipo: {bullying_type}")

async def main():
    """Funcion principal"""
    system = BullyingMonitoringSystem()
    
    try:
        await system.start_monitoring()
    except Exception as e:
        print(f"Error en el sistema: {e}")
    finally:
        system.stop_monitoring()

if __name__ == "__main__":
    asyncio.run(main())