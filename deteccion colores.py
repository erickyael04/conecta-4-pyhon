import cv2
import numpy as np

# === CONFIGURACIÓN ===
imagen_tablero = "tablero1.jpg"
coords_file = "cell_coords.npy"

# === FUNCIÓN DE DETECCIÓN SIMPLE ===
def detectar_color(bgr):
    b, g, r = bgr
    if r > 120 and g < 100 and b < 100:
        return 'R'
    elif r > 100 and g > 100 and b < 80:
        return 'Y'
    else:
        return '.'

# === CARGA ===
frame = cv2.imread(imagen_tablero)
if frame is None:
    raise FileNotFoundError(f"No se pudo cargar {imagen_tablero}")

coords = np.load(coords_file)

# === ORDEN CORRECTO SEGÚN TU SELECCIÓN ===
# (primero arriba–abajo, luego izquierda–derecha)
filas = 6
columnas = 7
tablero = [['.' for _ in range(columnas)] for _ in range(filas)]

for col in range(columnas):
    for fila in range(filas):
        idx = col * filas + fila
        if idx < len(coords):
            x, y = map(int, coords[idx])
            color = detectar_color(frame[y, x])
            tablero[fila][col] = color
            # Dibujo para visualizar
            cv2.circle(frame, (x, y), 6, (255, 255, 255), -1)
            cv2.putText(frame, color, (x + 5, y - 5),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255,255,255), 1)

# === MOSTRAR RESULTADOS ===
print("\nTablero detectado (fila superior = fila 0):")
for fila in tablero:
    print(' '.join(fila))

cv2.imshow("Detección corregida", frame)
cv2.waitKey(0)
cv2.destroyAllWindows()
