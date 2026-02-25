import cv2
import threading
import queue
import time
from config import Config

class TapoCameraCapture:
    def __init__(self, config: Config):
        self.config = config
        self.frame_queue = queue.Queue(maxsize=10)
        self.running = False
        self.capture_thread = None
        self.cap = None
        
    def connect(self):
        """Conecta a la cámara Tapo C211 via RTSP"""
        rtsp_url = f"rtsp://{self.config.camera_user}:{self.config.camera_pass}@{self.config.camera_ip}:554/stream1"
        
        self.cap = cv2.VideoCapture(rtsp_url)
        if not self.cap.isOpened():
            # Fallback a HTTP si RTSP falla
            http_url = f"http://{self.config.camera_ip}/stream"
            self.cap = cv2.VideoCapture(http_url)
            
        return self.cap.isOpened()
    
    def start_capture(self):
        """Inicia la captura en un hilo separado"""
        if self.connect():
            self.running = True
            self.capture_thread = threading.Thread(target=self._capture_frames)
            self.capture_thread.start()
            return True
        return False
    
    def _capture_frames(self):
        """Captura frames continuamente"""
        while self.running:
            ret, frame = self.cap.read()
            if ret:
                if not self.frame_queue.full():
                    self.frame_queue.put(frame)
                else:
                    # Descarta frame más antiguo
                    try:
                        self.frame_queue.get_nowait()
                        self.frame_queue.put(frame)
                    except queue.Empty:
                        pass
            time.sleep(0.033)  # ~30 FPS
    
    def get_frame(self):
        """Obtiene el frame más reciente"""
        try:
            return self.frame_queue.get_nowait()
        except queue.Empty:
            return None
    
    def stop_capture(self):
        """Detiene la captura"""
        self.running = False
        if self.capture_thread:
            self.capture_thread.join()
        if self.cap:
            self.cap.release()