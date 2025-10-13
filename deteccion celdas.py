import cv2
import numpy as np
import os

# --- CONFIGURACIÓN ---
IMAGEN_TABLERO = "tablero1.jpg"  # ← Cambia este nombre por el de tu imagen
ARCHIVO_COORDS = "cell_coords.npy"
NUM_FILAS = 6
NUM_COLUMNAS = 7

# --- FUNCIONES ---

coords = []  # para guardar clics


def mouse_callback(event, x, y, flags, param):
    """Guarda coordenadas al hacer clic con el mouse."""
    global coords
    if event == cv2.EVENT_LBUTTONDOWN:
        coords.append((x, y))
        print(f"Celda {len(coords)}: ({x}, {y})")


def calibrar_tablero():
    """Permite seleccionar manualmente las coordenadas de las celdas."""
    global coords
    coords = []

    if not os.path.exists(IMAGEN_TABLERO):
        print(f"❌ No se encontró la imagen: {IMAGEN_TABLERO}")
        return

    img = cv2.imread(IMAGEN_TABLERO)
    cv2.imshow("Selecciona centros de las celdas (42 en total)", img)
    cv2.setMouseCallback("Selecciona centros de las celdas (42 en total)", mouse_callback)

    print("🔹 Haz clic en el centro de cada celda (42 veces).")
    print("🔹 Presiona 's' cuando termines para guardar.")
    print("🔹 Si te equivocas, presiona 'r' para reiniciar.")

    while True:
        temp = img.copy()
        for (x, y) in coords:
            cv2.circle(temp, (x, y), 5, (0, 255, 0), -1)
        cv2.imshow("Selecciona centros de las celdas (42 en total)", temp)
        key = cv2.waitKey(1) & 0xFF

        if key == ord('s'):
            if len(coords) != NUM_FILAS * NUM_COLUMNAS:
                print(f"⚠️ Debes seleccionar {NUM_FILAS * NUM_COLUMNAS} celdas, llevas {len(coords)}.")
            else:
                np.save(ARCHIVO_COORDS, np.array(coords))
                print(f"✅ Coordenadas guardadas en {ARCHIVO_COORDS}")
                break
        elif key == ord('r'):
            coords = []
            print("↩️ Reiniciado, selecciona nuevamente.")
        elif key == 27:  # ESC para salir
            break

    cv2.destroyAllWindows()


def detectar_colores():
    """Usa las coordenadas guardadas para detectar el color de cada celda."""
    if not os.path.exists(ARCHIVO_COORDS):
        print("❌ No existen coordenadas guardadas. Ejecuta primero calibrar_tablero().")
        return

    if not os.path.exists(IMAGEN_TABLERO):
        print(f"❌ No se encontró la imagen: {IMAGEN_TABLERO}")
        return

    img = cv2.imread(IMAGEN_TABLERO)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    coords = np.load(ARCHIVO_COORDS)

    # Rangos de color para las fichas
    lower_red1 = np.array([0, 120, 70])
    upper_red1 = np.array([10, 255, 255])
    lower_red2 = np.array([170, 120, 70])
    upper_red2 = np.array([180, 255, 255])

    lower_yellow = np.array([20, 100, 100])
    upper_yellow = np.array([35, 255, 255])

    tablero = [["" for _ in range(NUM_COLUMNAS)] for _ in range(NUM_FILAS)]

    for i, (x, y) in enumerate(coords):
        pixel = hsv[int(y), int(x)]

        # Crear máscaras
        mask_red = cv2.inRange(np.uint8([[pixel]]), lower_red1, upper_red1) or cv2.inRange(np.uint8([[pixel]]), lower_red2, upper_red2)
        mask_yellow = cv2.inRange(np.uint8([[pixel]]), lower_yellow, upper_yellow)

        fila = i // NUM_COLUMNAS
        col = i % NUM_COLUMNAS

        if mask_red.any():
            tablero[fila][col] = "R"
        elif mask_yellow.any():
            tablero[fila][col] = "Y"
        else:
            tablero[fila][col] = "."

    print("\n🧩 Estado del tablero detectado:\n")
    for fila in tablero:
        print(" ".join(fila))

    # Mostrar puntos sobre la imagen
    for i, (x, y) in enumerate(coords):
        cv2.circle(img, (x, y), 8, (0, 255, 0), 2)
        cv2.putText(img, str(i + 1), (x + 5, y - 5), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

    cv2.imshow("Celdas detectadas", img)
    cv2.waitKey(0)
    cv2.destroyAllWindows()


# --- MENÚ PRINCIPAL ---
if __name__ == "__main__":
    print("\n=== 🔧 Conecta 4 - Calibración y Detección ===")
    print("1. Calibrar (definir celdas manualmente)")
    print("2. Detectar colores usando coordenadas guardadas")
    opcion = input("Selecciona una opción: ")

    if opcion == "1":
        calibrar_tablero()
    elif opcion == "2":
        detectar_colores()
    else:
        print("❌ Opción no válida.")
