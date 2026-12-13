import re
import time
import urllib.parse
import requests
from bs4 import BeautifulSoup


def obtener_primer_video_youtube(busqueda):
    try:
        query = urllib.parse.quote_plus(busqueda)
        url = f"https://www.youtube.com/results?search_query={query}"

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36",
            "Accept-Language": "es-ES,es;q=0.9"
        }

        r = requests.get(url, headers=headers, timeout=10)
        html = r.text

        # Buscar el primer videoId dentro del HTML (ytInitialData)
        m = re.search(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
        if not m:
            return None

        video_id = m.group(1)
        return f"https://www.youtube.com/watch?v={video_id}"

    except Exception as e:
        print("Error al buscar video:", e)
        return None


def buscar_en_google_es(consulta, hablar, recurso):
    headers = {
        "User-Agent": "JarvisAssistant/1.0",
        "Accept-Language": "es"
    }

    consulta_codificada = urllib.parse.quote_plus(consulta)
    url_google = f"https://www.google.com/search?q={consulta_codificada}&hl=es"

    try:
        url_ddg = f"https://html.duckduckgo.com/html/?q={consulta_codificada}&kl=es-es"
        respuesta = requests.get(url_ddg, headers=headers, timeout=12)
        respuesta.raise_for_status()

        soup = BeautifulSoup(respuesta.text, "html.parser")
        resultados = []

        for elemento in soup.select(".result__snippet"):
            texto = elemento.get_text(" ", strip=True)

            if len(texto.split()) >= 8:
                resultados.append(texto)

            if len(resultados) >= 3:
                break

        if resultados:
            print("Resultados recuperados:", len(resultados))
            return " ".join(resultados), url_google

    except Exception as e:
        print("Error en DuckDuckGo:", e)

    try:
        parametros = {
            "action": "query",
            "list": "search",
            "srsearch": consulta,
            "format": "json",
            "srlimit": 1
        }

        respuesta = requests.get(
            "https://es.wikipedia.org/w/api.php",
            params=parametros,
            headers=headers,
            timeout=12
        )
        respuesta.raise_for_status()

        datos = respuesta.json()
        articulos = datos.get("query", {}).get("search", [])

        if articulos:
            titulo = articulos[0]["title"]
            url_resumen = "https://es.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(titulo.replace(" ", "_"))

            respuesta = requests.get(
                url_resumen,
                headers=headers,
                timeout=12
            )
            respuesta.raise_for_status()

            resumen = respuesta.json().get("extract", "").strip()

            if resumen:
                print("Información recuperada de Wikipedia:", titulo)
                return resumen, url_google

    except Exception as e:
        print("Error consultando Wikipedia:", e)

    return f"No pude encontrar información sobre {consulta}, señor.", url_google


    
def traducir_y_hablar(comando, hablar):
    """
    Detecta: 'cómo se dice X en Y' y lo dice con voz del idioma.
    No abre navegador.
    """
    try:
        patron = re.search(r"(?:cómo se dice|como se dice)\s+(.+?)\s+(?:en|al)\s+(.+)", comando, re.IGNORECASE)
        if not patron:
            return False

        texto_a_traducir = patron.group(1).strip(" ?¡!.,")
        idioma_destino = patron.group(2).strip(" ?¡!.,").lower()

        idiomas = {
            "chino": "zh-CN",
            "mandarín": "zh-CN",
            "ingles": "en", "inglés": "en",
            "frances": "fr", "francés": "fr",
            "aleman": "de", "alemán": "de",
            "italiano": "it",
            "portugues": "pt", "portugués": "pt",
            "ruso": "ru",
            "japones": "ja", "japonés": "ja",
            "coreano": "ko",
            "arabe": "ar", "árabe": "ar",
            "español": "es"
        }

        lang_code = idiomas.get(idioma_destino)
        if not lang_code:
            hablar(f"No tengo configurado el idioma {idioma_destino}. Dime otro, señor.")
            return True

        # Traducción rápida (sin Google web, solo API)
        headers = {"User-Agent": "Mozilla/5.0"}
        texto_codificado = urllib.parse.quote_plus(texto_a_traducir)

        url = (
            "https://translate.googleapis.com/translate_a/single"
            f"?client=gtx&sl=auto&tl={lang_code}&dt=t&q={texto_codificado}"
        )

        resp = requests.get(url, headers=headers, timeout=6)
        traduccion = resp.json()[0][0][0].strip()

        # 1) decir la palabra/frase en el idioma destino (voz extranjera)
        hablar(traduccion, lang=lang_code)

        # 2) luego explicarlo en español
        hablar(f"'{texto_a_traducir}' en {idioma_destino} se dice: {traduccion}.", lang="es")
        return True

    except Exception as e:
        print("❌ Error en traducir_y_hablar:", e)
        hablar("Tuve un problema traduciendo, señor.")
        return True