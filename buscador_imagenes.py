import os
import re
import requests

from io import BytesIO
from PIL import Image


# --------------------------------
# CONFIGURACIÓN
# --------------------------------

if getattr(os, "frozen", False):
    BASE_DIR = os.path.dirname(os.path.abspath(os.sys.executable))
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

CARPETA_IMAGENES = os.path.join(BASE_DIR, "imagenes_jarvis")
os.makedirs(CARPETA_IMAGENES, exist_ok=True)

API_COMMONS = "https://commons.wikimedia.org/w/api.php"

SESION = requests.Session()
SESION.headers.update({
    "User-Agent": "JarvisAssistant/1.0 (educational image search)"
})


# --------------------------------
# PREPARAR BÚSQUEDAS ALTERNATIVAS
# --------------------------------

def preparar_consultas(consulta):

    consulta = consulta.lower().strip()

    consulta = re.sub(
        r"^(imagen|fotografía|foto|diagrama|ilustración) de ",
        "",
        consulta
    )

    palabras_genericas = {
        "un", "una", "el", "la", "los", "las", "que",
        "con", "en", "del", "para", "y", "de", "se",
        "muestra", "indiquen", "representando", "centro",
        "imagen", "fotografía", "foto", "diagrama",
        "etiquetas", "conexiones", "dispositivos"
    }

    palabras = re.findall(r"[a-záéíóúñ0-9]+", consulta)

    palabras = [
        palabra for palabra in palabras
        if palabra not in palabras_genericas
        and len(palabra) > 2
    ]

    consultas = [consulta]

    if palabras:
        consultas.append(" ".join(palabras[:4]))

    # Búsquedas generales adicionales
    if palabras:
        consultas.append(palabras[0])

    # Evitar búsquedas repetidas
    return list(dict.fromkeys(consultas))


# --------------------------------
# BUSCAR Y DESCARGAR IMAGEN
# --------------------------------

def buscar_y_descargar_imagen(consulta, nombre_archivo):

    try:

        consultas = preparar_consultas(consulta)

        for busqueda in consultas:

            print(f"Buscando imagen en Wikimedia: {busqueda}")

            parametros = {
                "action": "query",
                "format": "json",
                "generator": "search",
                "gsrsearch": busqueda,
                "gsrnamespace": 6,
                "gsrlimit": 15,
                "prop": "imageinfo",
                "iiprop": "url|extmetadata|mime",
                "iiurlwidth": 700
            }

            respuesta = SESION.get(
                API_COMMONS,
                params=parametros,
                timeout=25
            )

            respuesta.raise_for_status()

            datos = respuesta.json()

            paginas = datos.get("query", {}).get("pages", {})

            if not paginas:
                continue

            for pagina in paginas.values():

                informacion = pagina.get("imageinfo", [])

                if not informacion:
                    continue

                info = informacion[0]

                mime = info.get("mime", "")

                if mime not in (
                    "image/jpeg",
                    "image/png",
                    "image/webp"
                ):
                    continue

                url_imagen = info.get("thumburl") or info.get("url")

                if not url_imagen:
                    continue

                try:

                    descarga = SESION.get(
                        url_imagen,
                        timeout=30
                    )

                    descarga.raise_for_status()

                    contenido = descarga.content

                    if len(contenido) > 8 * 1024 * 1024:
                        continue

                    imagen = Image.open(BytesIO(contenido))
                    imagen.verify()

                    imagen = Image.open(BytesIO(contenido))
                    imagen.load()

                    if imagen.width < 120 or imagen.height < 100:
                        continue

                    imagen = imagen.convert("RGB")

                    ruta = os.path.join(
                        CARPETA_IMAGENES,
                        f"{nombre_archivo}.jpg"
                    )

                    imagen.save(
                        ruta,
                        "JPEG",
                        quality=90
                    )

                    metadatos = info.get("extmetadata", {})

                    licencia = metadatos.get(
                        "LicenseShortName", {}
                    ).get("value", "No especificada")

                    autor = metadatos.get(
                        "Artist", {}
                    ).get("value", "No especificado")

                    print("Imagen descargada:", ruta)
                    print("Título:", pagina.get("title"))
                    print("Licencia:", licencia)

                    return {
                        "ruta": ruta,
                        "titulo": pagina.get("title", ""),
                        "fuente": info.get("descriptionurl", ""),
                        "licencia": licencia,
                        "autor": autor
                    }

                except Exception as e:
                    print("Imagen descartada:", e)
                    continue

        print("No se encontró imagen para:", consulta)
        return None

    except requests.RequestException as e:

        print("Error de conexión buscando imágenes:", e)
        return None

    except Exception as e:

        print("Error descargando imagen:", e)
        return None