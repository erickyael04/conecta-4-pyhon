import cv2

# === RUTA DE TU IMAGEN ===
IMG_PATH = "tablero.jpg"  # cambia el nombre según tu archivo
img = cv2.imread(IMG_PATH)

# Verifica que la imagen se cargó
if img is None:
    print("❌ No se pudo cargar la imagen. Verifica la ruta.")
    exit()

# Crear una copia para dibujar
img_copy = img.copy()

# Función para capturar clics
def mostrar_coordenadas(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:  # clic izquierdo
        print(f"Coordenadas: x={x}, y={y}")
        cv2.circle(img_copy, (x, y), 4, (0, 255, 0), -1)
        cv2.putText(img_copy, f"({x},{y})", (x + 10, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
        cv2.imshow("Selecciona puntos", img_copy)

# Ventana interactiva
cv2.namedWindow("Selecciona puntos")
cv2.setMouseCallback("Selecciona puntos", mostrar_coordenadas)

print("🖱️ Haz clic en la imagen para ver coordenadas (presiona ESC para salir)")

while True:
    cv2.imshow("Selecciona puntos", img_copy)
    if cv2.waitKey(1) & 0xFF == 27:  # ESC para salir
        break

cv2.destroyAllWindows()
