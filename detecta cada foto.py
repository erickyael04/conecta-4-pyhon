import cv2
import numpy as np
import os

# --- CONFIGURACIÓN ---
CAMERA_URL = 'http://192.168.1.82:8080/video'   # <--- cambia por tu IP
COORDS_FILE = "cell_coords.npy"
R_ADAPT = 20
MIN_RATIO = 0.12
MORPH_KERNEL = np.ones((3, 3), np.uint8)

# --- RANGOS HSV ---
LOWER_YELLOW = np.array([15, 80, 80])
UPPER_YELLOW = np.array([40, 255, 255])
LOWER_RED1 = np.array([0, 90, 70])
UPPER_RED1 = np.array([10, 255, 255])
LOWER_RED2 = np.array([160, 90, 70])
UPPER_RED2 = np.array([180, 255, 255])

REF_RED_BGR = np.array([0, 0, 255], dtype=np.float32)
REF_YELLOW_BGR = np.array([0, 255, 255], dtype=np.float32)

# --- FUNCIONES AUXILIARES ---
def circle_mask(h, w, cx, cy, r):
    Y, X = np.ogrid[:h, :w]
    dist = (X - cx)**2 + (Y - cy)**2
    return ((dist <= r*r) * 255).astype(np.uint8)

def mean_bgr_in_mask(img_bgr, mask):
    mask_bool = mask.astype(bool)
    if mask_bool.sum() == 0:
        return np.array([0, 0, 0], dtype=np.float32)
    return img_bgr[mask_bool].mean(axis=0).astype(np.float32)

def safe_load_coords():
    if not os.path.exists(COORDS_FILE):
        raise FileNotFoundError("No existe cell_coords.npy. Calibra primero (presiona 'c').")
    coords = np.load(COORDS_FILE)
    return coords.astype(int)

# --- CALIBRACIÓN DE COORDENADAS ---
def calibrar_coords(frame):
    coords = []
    clone = frame.copy()
    h, w = frame.shape[:2]

    print("\n🟡 Modo calibración:")
    print("Haz clic en el CENTRO de cada celda (42 en total).")
    print("Presiona 's' para guardar y salir, o 'q' para cancelar.\n")

    def click_event(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            coords.append((x, y))
            cv2.circle(clone, (x, y), 4, (0, 255, 0), -1)
            cv2.putText(clone, str(len(coords)), (x + 5, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            cv2.imshow("Calibración", clone)

    cv2.imshow("Calibración", clone)
    cv2.setMouseCallback("Calibración", click_event)

    while True:
        key = cv2.waitKey(1) & 0xFF
        if key == ord('s'):
            np.save(COORDS_FILE, np.array(coords))
            print(f"\n✅ {len(coords)} coordenadas guardadas en {COORDS_FILE}.")
            break
        elif key == ord('q'):
            print("\n❌ Calibración cancelada.")
            break

    cv2.destroyWindow("Calibración")

# --- DETECCIÓN DE TABLERO ---
def detectar_tablero(frame, coords):
    img_h, img_w = frame.shape[:2]
    img_vis = frame.copy()
    img_hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    filas, columnas = 6, 7
    tablero = [['.' for _ in range(columnas)] for _ in range(filas)]

    for idx, (cx, cy) in enumerate(coords):
        cx, cy = int(cx), int(cy)
        mask = circle_mask(img_h, img_w, cx, cy, R_ADAPT)
        x1, y1 = max(cx - R_ADAPT, 0), max(cy - R_ADAPT, 0)
        x2, y2 = min(cx + R_ADAPT, img_w-1), min(cy + R_ADAPT, img_h-1)
        roi_hsv = img_hsv[y1:y2+1, x1:x2+1]
        roi_bgr = frame[y1:y2+1, x1:x2+1]
        mask_local = mask[y1:y2+1, x1:x2+1]

        mask_y = cv2.inRange(roi_hsv, LOWER_YELLOW, UPPER_YELLOW)
        mask_r = cv2.bitwise_or(cv2.inRange(roi_hsv, LOWER_RED1, UPPER_RED1),
                                cv2.inRange(roi_hsv, LOWER_RED2, UPPER_RED2))
        mask_y = cv2.bitwise_and(mask_y, mask_local)
        mask_r = cv2.bitwise_and(mask_r, mask_local)
        mask_y = cv2.morphologyEx(mask_y, cv2.MORPH_OPEN, MORPH_KERNEL)
        mask_r = cv2.morphologyEx(mask_r, cv2.MORPH_OPEN, MORPH_KERNEL)

        cnt_y, cnt_r = int(cv2.countNonZero(mask_y)), int(cv2.countNonZero(mask_r))
        area_mask = int(cv2.countNonZero(mask_local))
        ratio_y, ratio_r = cnt_y / float(max(1, area_mask)), cnt_r / float(max(1, area_mask))

        detected, color_draw = '.', (200, 200, 200)
        if ratio_y >= MIN_RATIO and ratio_y > ratio_r:
            detected, color_draw = 'Y', (0, 255, 255)
        elif ratio_r >= MIN_RATIO and ratio_r > ratio_y:
            detected, color_draw = 'R', (0, 0, 255)

        col = idx // 6  # orden arriba-abajo primero
        fila = idx % 6
        tablero[fila][col] = detected
        cv2.circle(img_vis, (cx, cy), R_ADAPT, color_draw, 2)
        cv2.putText(img_vis, detected, (cx-10, cy+5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,0), 2)

    print("\n--- TABLERO DETECTADO ---")
    for fila in tablero:
        print(" ".join(fila))

    cv2.imshow("Resultado", img_vis)

# --- PRUEBA DE DETECCIÓN DE COLOR ---
def prueba_colores(frame):
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask_r = cv2.bitwise_or(cv2.inRange(hsv, LOWER_RED1, UPPER_RED1),
                            cv2.inRange(hsv, LOWER_RED2, UPPER_RED2))
    mask_y = cv2.inRange(hsv, LOWER_YELLOW, UPPER_YELLOW)
    cv2.imshow("Rojo", mask_r)
    cv2.imshow("Amarillo", mask_y)

# --- MAIN ---
if __name__ == "__main__":
    cap = cv2.VideoCapture(CAMERA_URL)
    if not cap.isOpened():
        print("❌ No se pudo abrir la cámara.")
        exit()

    print("Comandos:")
    print("  [s] Capturar y analizar tablero")
    print("  [c] Calibrar coordenadas (seleccionar 42 puntos)")
    print("  [t] Probar detección de colores")
    print("  [q] Salir\n")

    coords = None
    if os.path.exists(COORDS_FILE):
        coords = safe_load_coords()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error al leer frame.")
            break

        cv2.imshow("Vista cámara", frame)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('s'):
            if coords is None:
                print("Primero calibra con 'c'.")
            else:
                detectar_tablero(frame, coords)
                cv2.waitKey(0)
                cv2.destroyWindow("Resultado")

        elif key == ord('c'):
            calibrar_coords(frame)
            coords = safe_load_coords()

        elif key == ord('t'):
            prueba_colores(frame)
            cv2.waitKey(0)
            cv2.destroyAllWindows()

        elif key == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()
