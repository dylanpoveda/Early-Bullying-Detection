import cv2
import asyncio
import os
from config import Config
from temporal_detector import TemporalBullyingDetector as BullyingDetector
from alert_system import AlertSystem

class VideoMonitoringSystem:
    def __init__(self, video_path):
        self.config = Config()
        self.video_path = video_path
        self.detector = BullyingDetector(self.config)
        self.alert_system = AlertSystem(self.config)
        self.running = False
        
    async def start_monitoring(self):
        """Inicia el sistema de monitoreo con video"""
        
        if not os.path.exists(self.video_path):
            print(f"❌ Error: Video no encontrado: {self.video_path}")
            return
        
        print(f"Iniciando análisis de video: {self.video_path}")
        
        # Probar conexión con Telegram
        if await self.alert_system.test_connection():
            print("✅ Conexión con Telegram establecida")
        else:
            print("⚠️ Telegram no configurado o error de conexión")
        
        # Abrir video
        cap = cv2.VideoCapture(self.video_path)
        
        if not cap.isOpened():
            print("❌ Error abriendo video")
            return
        
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = total_frames / fps if fps > 0 else 0
        
        print(f"✅ Video cargado:")
        print(f"   FPS: {fps}")
        print(f"   Frames totales: {total_frames}")
        print(f"   Duración: {duration:.2f}s")
        print("🔍 Iniciando detección...")
        print("Presiona 'q' para salir\n")
        
        self.running = True
        frame_count = 0
        alerts_sent = 0
        
        try:
            while self.running:
                ret, frame = cap.read()
                
                if not ret:
                    print("\n✅ Video completado")
                    break
                
                frame_count += 1
                
                # Procesar cada N frames
                if frame_count % self.config.frame_skip == 0:
                    # Detectar violencia
                    results = self.detector.detect_violence(frame)
                    
                    # Dibujar detecciones
                    annotated_frame = self.detector.draw_detections(frame, results)
                    
                    # Enviar alerta si se detecta violencia
                    if results['violence_detected']:
                        print(f"🚨 BULLYING CONFIRMADO - Frame {frame_count}")
                        print(f"   Confianza: {results['confidence']:.2f}")
                        print(f"   Detecciones: {results.get('detection_ratio', 'N/A')}")
                        await self.alert_system.send_alert(results, annotated_frame)
                        self.alert_system.log_incident(results)
                        alerts_sent += 1
                    
                    # Mostrar frame con detecciones
                    cv2.imshow('Análisis de Video - Detección de Bullying', annotated_frame)
                    
                    # Mostrar progreso cada 30 frames
                    if frame_count % 30 == 0:
                        progress = (frame_count / total_frames) * 100
                        self._print_stats(results, frame_count, progress)
                
                # Salir con 'q'
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    print("\n🛑 Análisis detenido por usuario")
                    break
                
                await asyncio.sleep(0.001)
                
        except KeyboardInterrupt:
            print("\n🛑 Deteniendo análisis...")
        finally:
            cap.release()
            cv2.destroyAllWindows()
            self._print_summary(frame_count, alerts_sent, duration)
    
    def _print_stats(self, results, frame_count, progress):
        """Imprime estadísticas del sistema"""
        status = "BULLYING" if results['violence_detected'] else "NORMAL"
        detection_ratio = results.get('detection_ratio', 'N/A')
        print(f"[{progress:.1f}%] Frame {frame_count} | {status} | Confianza: {results['confidence']:.2f} | Detecciones: {detection_ratio}")
    
    def _print_summary(self, frames_processed, alerts_sent, duration):
        """Imprime resumen final"""
        print("\n" + "="*60)
        print("RESUMEN DEL ANÁLISIS")
        print("="*60)
        print(f"Video: {os.path.basename(self.video_path)}")
        print(f"Duración: {duration:.2f}s")
        print(f"Frames procesados: {frames_processed}")
        print(f"Alertas enviadas: {alerts_sent}")
        print("="*60)

async def main():
    """Función principal"""
    
    print("="*60)
    print("SISTEMA DE DETECCIÓN DE BULLYING - ANÁLISIS DE VIDEO")
    print("="*60)
    
    # Solicitar ruta del video
    print("\nEjemplos de rutas:")
    print("  Relativa: DatasetPropio/Bullying/gancho.mp4")
    print("  Absoluta: C:\\TFM\\Model-Bullying\\DatasetPropio\\Bullying\\gancho.mp4")
    
    video_path = input("\nRuta del video: ").strip()
    
    if not video_path:
        print("❌ No se proporcionó ruta de video")
        return
    
    system = VideoMonitoringSystem(video_path)
    
    try:
        await system.start_monitoring()
    except Exception as e:
        print(f"❌ Error en el sistema: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
