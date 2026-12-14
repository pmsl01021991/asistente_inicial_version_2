
import os
import mimetypes
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("No se encontró GEMINI_API_KEY en el archivo .env")

cliente = genai.Client(api_key=API_KEY)


def analizar_producto(rutas_imagenes):
    if isinstance(rutas_imagenes, str):
        rutas_imagenes = [rutas_imagenes]

    if not rutas_imagenes:
        raise ValueError("No se proporcionaron fotografías")

    contenidos = [
        (
            "Analiza todas estas fotografías del mismo producto. "
            "Compara sus detalles para identificar categoría, marca, "
            "modelo exacto y características. Busca logotipos, nombres, "
            "números de modelo y etiquetas visibles. "
            "Diferencia los datos confirmados de las suposiciones. "
            "No inventes marcas ni modelos. "
            "Si no puedes confirmar alguno, indícalo claramente. "
            "Responde en español con estas secciones: categoría, marca, "
            "modelo, características, evidencias encontradas y nivel de certeza."
        )
    ]

    for ruta in rutas_imagenes:
        if not os.path.exists(ruta):
            raise FileNotFoundError(f"No existe la imagen: {ruta}")

        tipo_mime, _ = mimetypes.guess_type(ruta)

        if not tipo_mime or not tipo_mime.startswith("image/"):
            raise ValueError(f"Formato de imagen no compatible: {ruta}")

        with open(ruta, "rb") as archivo:
            imagen = archivo.read()

        contenidos.append(
            types.Part.from_bytes(
                data=imagen,
                mime_type=tipo_mime
            )
        )

    for modelo in ("gemini-3.8-flash", "gemini-3.5-flash-lite"):
        for intento in range(2):
            try:
                respuesta = cliente.models.generate_content(
                    model=modelo,
                    contents=contenidos
                )

                if not respuesta.text:
                    raise RuntimeError("Gemini no devolvió información")

                return respuesta.text

            except Exception as e:
                mensaje = str(e)

                if "503" not in mensaje and "UNAVAILABLE" not in mensaje:
                    raise

                if intento == 0:
                    time.sleep(3)

        print(f"Modelo {modelo} no disponible. Probando el siguiente.")

    raise RuntimeError(
        "Los modelos de Gemini no están disponibles temporalmente."
    )
