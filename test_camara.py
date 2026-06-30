import cv2

print("Probando camara...")
cap = cv2.VideoCapture(0)

if not cap.isOpened():
    print("ERROR: No se pudo abrir la camara con indice 0")
    cap = cv2.VideoCapture(1)
    if not cap.isOpened():
        print("ERROR: Tampoco funciona con indice 1")
    else:
        print("Camara encontrada en indice 1")
else:
    print("Camara encontrada en indice 0")
    ret, frame = cap.read()
    if ret:
        print(f"Frame capturado: {frame.shape}")
        cv2.imshow("Test", frame)
        cv2.waitKey(2000)
    else:
        print("ERROR: No se pudo leer frame")

cap.release()
cv2.destroyAllWindows()
print("Listo")