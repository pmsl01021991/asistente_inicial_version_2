import cv2
import time
import os

modo_camara_activo = False

ultima_deteccion = set()
ultima_vision = []

def modo_vision_jarvis(hablar):
    
    from ultralytics import YOLO

    modelo = YOLO("yolov8s.pt")

    global modo_camara_activo, ultima_deteccion, ultima_vision

    modo_camara_activo = True
    ultima_deteccion.clear()

    hablar("Modo visión activado señor")

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    
    if not cap.isOpened():
        hablar("No pude abrir la cámara señor")
        modo_camara_activo = False
        return

    while modo_camara_activo:

        ret, frame = cap.read()
        if not ret:
            break

        resultados = modelo(frame)

        objetos_detectados = []

        for r in resultados:
            for box in r.boxes:
                clase = int(box.cls[0])
                nombre = modelo.names[clase]
                objetos_detectados.append(nombre)
        if objetos_detectados:
            objetos_unicos = list(set(objetos_detectados))
            ultima_vision.clear()
            ultima_vision.extend(objetos_unicos)

        # 🔥 TRADUCCIONES (DENTRO DEL WHILE)
        traducciones = {
            "person": "persona",
            "bicycle": "bicicleta",
            "car": "carro",
            "motorcycle": "motocicleta",
            "airplane": "avión",
            "bus": "bus",
            "train": "tren",
            "truck": "camión",
            "boat": "bote",
            "traffic light": "semáforo",
            "fire hydrant": "hidrante",
            "stop sign": "señal de pare",
            "parking meter": "parquímetro",
            "bench": "banca",
            "bird": "pájaro",
            "cat": "gato",
            "dog": "perro",
            "horse": "caballo",
            "sheep": "oveja",
            "cow": "vaca",
            "elephant": "elefante",
            "bear": "oso",
            "zebra": "cebra",
            "giraffe": "jirafa",
            "backpack": "mochila",
            "umbrella": "paraguas",
            "handbag": "bolso",
            "tie": "corbata",
            "suitcase": "maleta",
            "frisbee": "frisbee",
            "skis": "esquís",
            "snowboard": "snowboard",
            "sports ball": "pelota",
            "kite": "cometa",
            "baseball bat": "bate",
            "baseball glove": "guante de béisbol",
            "skateboard": "patineta",
            "surfboard": "tabla de surf",
            "tennis racket": "raqueta de tenis",
            "bottle": "botella",
            "wine glass": "copa de vino",
            "cup": "taza",
            "fork": "tenedor",
            "knife": "cuchillo",
            "spoon": "cuchara",
            "bowl": "tazón",
            "banana": "plátano",
            "apple": "manzana",
            "sandwich": "sándwich",
            "orange": "naranja",
            "broccoli": "brócoli",
            "carrot": "zanahoria",
            "hot dog": "hot dog",
            "pizza": "pizza",
            "donut": "dona",
            "cake": "pastel",
            "chair": "silla",
            "couch": "sofá",
            "potted plant": "planta",
            "bed": "cama",
            "dining table": "mesa",
            "toilet": "inodoro",
            "tv": "televisor",
            "laptop": "laptop",
            "mouse": "mouse",
            "remote": "control remoto",
            "keyboard": "teclado",
            "cell phone": "teléfono",
            "microwave": "microondas",
            "oven": "horno",
            "toaster": "tostadora",
            "sink": "lavadero",
            "refrigerator": "refrigeradora",
            "book": "libro",
            "clock": "reloj",
            "vase": "florero",
            "scissors": "tijeras",
            "teddy bear": "oso de peluche",
            "hair drier": "secadora de cabello",
            "toothbrush": "cepillo de dientes"
        }

        
        # 🔥 detectar objetos nuevos (SIN HABLAR)
        for obj in objetos_detectados:
            if obj not in ultima_deteccion:
                ultima_deteccion.add(obj)

        # 🔥 lógica de mano (SIN HABLAR)
        if "person" in objetos_detectados:
            objetos_sin_persona = [o for o in objetos_detectados if o != "person"]


        # 🔥 MOSTRAR CÁMARA (también dentro del while)
        annotated = resultados[0].plot()
        cv2.imshow("Jarvis Vision", annotated)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    
    modo_camara_activo = False

    hablar("Modo visión finalizado señor")


# ===============================
# 📸 TOMAR FOTO
# ===============================
def tomar_foto(hablar):

    hablar("Preparando cámara señor")

    cap = cv2.VideoCapture(
        0,
        cv2.CAP_DSHOW
    )

    if not cap.isOpened():
        hablar("No pude abrir la cámara señor")
        return None

    time.sleep(2)

    ret, frame = cap.read()

    if ret:

        nombre = f"foto_jarvis_{int(time.time())}.jpg"

        cv2.imwrite(nombre, frame)

        hablar("Foto tomada señor")

        cap.release()
        cv2.destroyAllWindows()

        return nombre

    else:

        hablar("No pude capturar la imagen señor")

        cap.release()
        cv2.destroyAllWindows()

        return None

def grabar_video(hablar, duracion=20):

    import subprocess
    import os
    import time
    import cv2

    hablar(f"Grabando video durante {duracion} segundos señor")

    nombre = f"video_jarvis_{int(time.time())}.mp4"

    ffmpeg = os.path.join(
        os.path.dirname(__file__),
        "ffmpeg",
        "ffmpeg.exe"
    )

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        hablar("No pude abrir la cámara señor")
        return None

    ancho = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    alto = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = 30

    comando = [
        ffmpeg,
        "-y",

        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "bgr24",
        "-s", f"{ancho}x{alto}",
        "-r", str(fps),
        "-i", "-",

        "-f", "dshow",
        "-i", "audio=Microphone Array (AMD Audio Device)",

        "-map", "0:v:0",
        "-map", "1:a:0",

        "-c:v", "libx264",
        "-preset", "veryfast",
        "-pix_fmt", "yuv420p",

        "-c:a", "aac",
        "-b:a", "192k",

        "-shortest",
        nombre
    ]

    proceso = subprocess.Popen(
        comando,
        stdin=subprocess.PIPE
    )

    inicio = time.time()

    while time.time() - inicio < duracion:

        ret, frame = cap.read()

        if not ret:
            break

        proceso.stdin.write(frame.tobytes())

        cv2.imshow("Grabando Video - Jarvis", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()

    proceso.stdin.close()
    proceso.wait()

    hablar("Grabación finalizada señor")

    return nombre



_modelo_identificacion = None

def identificar_objeto(hablar):
    global _modelo_identificacion

    if modo_camara_activo:
        hablar("Primero debe detener el modo visión, señor.")
        return None

    try:
        from ultralytics import YOLO
        import urllib.parse

        if _modelo_identificacion is None:
            _modelo_identificacion = YOLO("yolov8s.pt")

        hablar("Muéstreme el objeto frente a la cámara, señor.")

        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

        if not cap.isOpened():
            hablar("No pude abrir la cámara, señor.")
            return None

        frame = None

        for _ in range(20):
            ret, imagen = cap.read()
            if ret:
                frame = imagen
            time.sleep(0.05)

        cap.release()

        if frame is None:
            hablar("No pude capturar la imagen, señor.")
            return None

        resultados = _modelo_identificacion(frame, verbose=False)

        if not resultados or resultados[0].boxes is None:
            hablar("No pude reconocer el objeto, señor.")
            return None

        detecciones_validas = [
            caja for caja in resultados[0].boxes
            if float(caja.conf[0]) >= 0.35
            and _modelo_identificacion.names[int(caja.cls[0])] != "person"
        ]

        if not detecciones_validas:
            hablar("No pude reconocer el objeto. Intente acercarlo a la cámara.")
            return None

        mejor_deteccion = max(
            detecciones_validas,
            key=lambda caja: float(caja.conf[0])
        )

        nombre_original = _modelo_identificacion.names[
            int(mejor_deteccion.cls[0])
        ]

        traducciones = {
            "cell phone": "teléfono celular",
            "laptop": "computadora portátil",
            "mouse": "ratón de computadora",
            "keyboard": "teclado",
            "remote": "control remoto",
            "tv": "televisor",
            "bottle": "botella",
            "cup": "taza",
            "book": "libro",
            "clock": "reloj",
            "scissors": "tijeras",
            "backpack": "mochila",
            "handbag": "bolso",
            "suitcase": "maleta",
            "chair": "silla",
            "couch": "sofá",
            "car": "automóvil",
            "bicycle": "bicicleta",
            "motorcycle": "motocicleta",
            "person": "persona",
            "dog": "perro",
            "cat": "gato",
            "sports ball": "pelota",
            "banana": "plátano",
            "apple": "manzana"
        }

        nombre = traducciones.get(
            nombre_original,
            nombre_original.replace("_", " ")
        )

        ruta_imagen = os.path.abspath("objeto_identificado.jpg")
        imagen_anotada = resultados[0].plot()
        cv2.imwrite(ruta_imagen, imagen_anotada)

        consulta = urllib.parse.quote_plus(nombre)

        enlaces = [
            (
                "Buscar en Mercado Libre",
                f"https://listado.mercadolibre.com.pe/{consulta}"
            ),
            (
                "Buscar en Google Shopping",
                f"https://www.google.com/search?tbm=shop&q={consulta}"
            ),
            (
                "Buscar información",
                f"https://www.google.com/search?q={consulta}+caracteristicas"
            )
        ]

        confianza = round(float(mejor_deteccion.conf[0]) * 100, 1)

        hablar(f"He identificado un objeto: {nombre}, señor.")

        return {
            "nombre": nombre,
            "nombre_original": nombre_original,
            "confianza": confianza,
            "ruta_imagen": ruta_imagen,
            "detalles": f"Categoría identificada: {nombre}. Confianza: {confianza}%. Marca y modelo no confirmados.",
            "enlaces": enlaces
        }

    except Exception as e:
        print("Error identificando objeto:", e)
        hablar("Tuve un problema al identificar el objeto, señor.")
        return None
    

def capturar_varias_fotos(hablar):
    if modo_camara_activo:
        hablar("Primero debe detener el modo visión, señor.")
        return None

    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if not cap.isOpened():
        hablar("No pude abrir la cámara, señor.")
        return None

    capturas = [
        ("frontal", "Muestre la parte frontal del producto."),
        ("trasera", "Ahora muestre la parte trasera del producto."),
        ("etiqueta", "Muestre el logotipo o la etiqueta del producto.")
    ]

    rutas = []

    try:
        for nombre, mensaje in capturas:
            hablar(mensaje)

            inicio = time.time()
            frame = None

            while time.time() - inicio < 5:
                ret, imagen = cap.read()

                if ret:
                    frame = imagen
                    cv2.imshow("JARVIS - Reconocimiento de producto", frame)

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    hablar("Captura cancelada, señor.")
                    return None

            if frame is None:
                hablar("No pude capturar una de las fotografías, señor.")
                return None

            ruta = os.path.abspath(
                f"producto_{nombre}_{int(time.time())}.jpg"
            )

            if not cv2.imwrite(ruta, frame):
                hablar("No pude guardar una fotografía, señor.")
                return None

            rutas.append(ruta)

    except Exception as e:
        print("Error capturando fotografías:", e)
        hablar("Ocurrió un problema con la cámara, señor.")
        return None

    finally:
        cap.release()
        cv2.destroyAllWindows()

    hablar("Las tres fotografías fueron capturadas correctamente, señor.")

    return rutas



    