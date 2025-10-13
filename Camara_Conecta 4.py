import cv2
import numpy as np
import requests
import time
from urllib.request import urlopen
import threading

class AndroidCamera:
    def __init__(self, device_ip="192.168.1.100", port=8080, timeout=5):
        self.device_ip = device_ip
        self.port = port
        self.timeout = timeout
        self.base_url = f"http://{device_ip}:{port}"
        self.is_connected = False
        
    def test_connection(self):
        """Verifica que la cámara esté disponible"""
        try:
            response = requests.get(f"{self.base_url}/status.json", timeout=3)
            if response.status_code == 200:
                self.is_connected = True
                print("✅ Cámara Android conectada exitosamente")
                return True
        except Exception as e:
            print(f"❌ Error conectando a cámara: {e}")
        return False
    
    def get_frame(self):
        """Obtiene frame de la cámara Android"""
        try:
            # Opción 1: Usando URL directa (más rápido)
            img_url = f"{self.base_url}/shot.jpg"
            img_resp = requests.get(img_url, timeout=self.timeout)
            img_arr = np.array(bytearray(img_resp.content), dtype=np.uint8)
            frame = cv2.imdecode(img_arr, -1)
            return True, frame
            
        except Exception as e:
            print(f"Error obteniendo frame: {e}")
            return False, None
    
    def get_video_stream(self):
        """Obtiene stream de video (para mayor fluidez)"""
        try:
            video_url = f"{self.base_url}/video"
            cap = cv2.VideoCapture(video_url)
            return cap
        except Exception as e:
            print(f"Error con stream de video: {e}")
            return None
    
    def get_available_settings(self):
        """Obtiene configuraciones disponibles de la cámara"""
        try:
            settings_url = f"{self.base_url}/settings.json"
            response = requests.get(settings_url)
            return response.json()
        except:
            return None

class Connect4AndroidGame:
    def __init__(self, device_ip="192.168.1.100"):
        self.camera = AndroidCamera(device_ip=device_ip)
        self.vision = Connect4Vision() # type: ignore
        self.current_board = np.zeros((6, 7), dtype=int)
        self.previous_board = np.zeros((6, 7), dtype=int)
        
    def initialize_android_camera(self):
        """Inicializa la cámara Android con IP Webcam"""
        print("🔧 Inicializando cámara Android...")
        
        if not self.camera.test_connection():
            print("""
            📱 Configuración requerida en Android:
            
            1. Instala 'IP Webcam' desde Play Store
            2. Abre la app y presiona 'Start server'
            3. Anota la IP que aparece (ej: {self.camera.device_ip})
            4. Asegúrate de que estén en la misma red WiFi
            
            💡 Tips:
            - Desactiva el VPN temporalmente
            - Verifica que el firewall permita la conexión
            - La URL debe ser: http://{ip}:8080
            """)
            return False
        
        # Probar obtener un frame
        success, test_frame = self.camera.get_frame()
        if success and test_frame is not None:
            print(f"✅ Cámara lista. Resolución: {test_frame.shape[1]}x{test_frame.shape[0]}")
            return True
        else:
            print("❌ No se pudo obtener imagen de la cámara")
            return False
    
    def calibrate_board_detection(self):
        """Calibración interactiva del tablero"""
        print("\n🎯 Calibrando detección del tablero...")
        print("Instrucciones:")
        print("1. Asegúrate de que el tablero esté completamente visible")
        print("2. Presiona 'c' para capturar la calibración")
        print("3. Presiona 'q' para salir")
        
        calibration_frames = []
        
        while True:
            success, frame = self.camera.get_frame()
            if not success:
                continue
            
            # Intentar detectar tablero automáticamente
            board_detected, corners = self.vision.detect_board(frame)
            
            # Mostrar frame con detección
            display_frame = frame.copy()
            if board_detected:
                cv2.polylines(display_frame, [corners.astype(int)], True, (0, 255, 0), 3)
                cv2.putText(display_frame, "Tablero detectado - Presiona 'c'", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            else:
                cv2.putText(display_frame, "Tablero NO detectado", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            cv2.imshow("Calibracion - Android IP Webcam", display_frame)
            
            key = cv2.waitKey(1) & 0xFF
            if key == ord('c') and board_detected:
                self.vision.board_roi = corners
                print("✅ Calibración exitosa! Tablero guardado.")
                cv2.destroyAllWindows()
                return True
            elif key == ord('q'):
                cv2.destroyAllWindows()
                return False
    
    def monitor_game(self):
        """Monitorea el juego en tiempo real"""
        print("\n🎮 Monitoreo activo - Conecta 4 Android")
        print("Presiona 'q' para salir")
        print("Esperando movimientos...")
        
        frame_count = 0
        last_move_time = time.time()
        
        while True:
            success, frame = self.camera.get_frame()
            if not success:
                continue
            
            frame_count += 1
            
            # Procesar cada 3 frames para mejor performance
            if frame_count % 3 == 0:
                self.process_frame(frame)
            
            # Mostrar información en pantalla
            display_frame = self.add_overlay(frame)
            cv2.imshow("Conecta 4 - Android IP Webcam", display_frame)
            
            # Salir con 'q'
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cv2.destroyAllWindows()
    
    def process_frame(self, frame):
        """Procesa un frame para detectar movimientos"""
        # Detectar tablero
        board_detected, _ = self.vision.detect_board(frame)
        if not board_detected:
            return
        
        # Extraer y analizar celdas
        cells = self.vision.extract_cells(frame)
        if cells is None:
            return
        
        # Actualizar estado del tablero
        new_board = np.zeros((6, 7), dtype=int)
        for row, col, cell_img in cells:
            state = self.vision.analyze_cell(cell_img)
            new_board[row, col] = state
        
        # Detectar movimiento humano
        human_move = self.detect_human_move(self.current_board, new_board)
        if human_move is not None:
            print(f"🎯 Movimiento humano detectado en columna: {human_move}")
            self.current_board = new_board.copy()
            self.on_human_move(human_move)
    
    def detect_human_move(self, old_board, new_board):
        """Detecta el movimiento del humano comparando tableros"""
        for col in range(7):
            old_col = old_board[:, col]
            new_col = new_board[:, col]
            
            # Encontrar diferencias
            diff_mask = old_col != new_col
            if np.any(diff_mask):
                # Verificar que sea ficha humana (valor 1)
                for row in range(6):
                    if diff_mask[row] and new_board[row, col] == 1:
                        return col
        return None
    
    def on_human_move(self, column):
        """Se ejecuta cuando se detecta movimiento humano"""
        print(f"🤖 Procesando respuesta para columna {column}...")
        
        # Aquí iría la lógica de IA para decidir movimiento del robot
        robot_move = self.calculate_robot_move(column)
        
        print(f"🤖 Robot moviendo en columna: {robot_move}")
        # Enviar comando al robot físico
        
        # Actualizar tablero con movimiento del robot
        self.update_robot_move(robot_move)
    
    def calculate_robot_move(self, human_column):
        """Calcula el movimiento del robot (IA simple)"""
        # Lógica básica de Conecta 4
        available_columns = [col for col in range(7) if self.current_board[0, col] == 0]
        
        # Priorizar: bloquear humano, ganar, luego aleatorio
        import random
        if available_columns:
            return random.choice(available_columns)
        return 0
    
    def update_robot_move(self, column):
        """Actualiza el tablero con movimiento del robot"""
        for row in range(5, -1, -1):
            if self.current_board[row, column] == 0:
                self.current_board[row, column] = 2  # 2 = robot
                break
    
    def add_overlay(self, frame):
        """Añade información overlay al frame"""
        display_frame = frame.copy()
        
        # Información del estado
        cv2.putText(display_frame, "Conecta 4 - Android IP Webcam", 
                   (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        cv2.putText(display_frame, "Presiona 'q' para salir", 
                   (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        # Mostrar estado del tablero actual
        human_pieces = np.sum(self.current_board == 1)
        robot_pieces = np.sum(self.current_board == 2)
        cv2.putText(display_frame, f"Humano: {human_pieces} | Robot: {robot_pieces}", 
                   (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return display_frame

# Configuración rápida para probar
def quick_setup():
    """Configuración rápida para empezar"""
    print("🚀 Configuración rápida Conecta 4 - Android")
    
    # Pedir IP del dispositivo
    ip = input("📱 Ingresa la IP de tu Android (ej: 192.168.1.100): ").strip()
    
    if not ip:
        ip = "192.168.1.100"  # IP por defecto
    
    game = Connect4AndroidGame(device_ip=ip)
    
    if game.initialize_android_camera():
        if game.calibrate_board_detection():
            game.monitor_game()

if __name__ == "__main__":
    quick_setup()