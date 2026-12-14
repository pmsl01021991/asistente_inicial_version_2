import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types
from memoria import ( memoria, historial_conversacion, analizar_y_guardar_info,  guardar_memoria)
import sys

if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

load_dotenv(os.path.join(BASE_DIR, ".env"))

API_KEY = os.getenv("GEMINI_API_KEY")
MODELO = "gemini-3.5-flash-lite"

if not API_KEY:
    raise ValueError("No se encontró GEMINI_API_KEY en el archivo .env")

cliente = genai.Client(api_key=API_KEY)


class OllamaManager:

    
    def __init__(self):
        self.system_prompt = (
            "Eres Jarvis, el asistente personal del usuario. "
            "Habla de forma natural, educada e inteligente. "
            "Nunca digas que eres un modelo de IA. "
            "Mantén el contexto de todas las conversaciones anteriores. "
            "No inventes información cuando no la conozcas. "
            "Responde con suficiente detalle, normalmente entre "
            "2 y 5 frases. Si la pregunta es sencilla, responde brevemente."
        )
        self.historial = historial_conversacion


        self.historial = historial_conversacion

    def obtener_contexto_memoria(self):

        datos_seguros = {
            clave: valor
            for clave, valor in memoria.items()
            if clave.lower() not in (
                "password",
                "contrasena",
                "contraseña",
                "clave",
                "token",
                "secret"
            )
        }
        

        return (
            "Información que el usuario ha decidido guardar "
            "en la memoria de Jarvis:\n"
            + json.dumps(datos_seguros, ensure_ascii=False)
        )

    def limitar_historial(self):

        if len(self.historial) > 25:
            del self.historial[:-25]

    def _generar_respuesta(
        self,
        mensajes,
        temperatura=0.25,
        max_tokens=600,
        json_mode=False
    ):

        instrucciones = [
            self.system_prompt,
            self.obtener_contexto_memoria()
        ]
        contenidos = []

        for mensaje in mensajes:
            rol = mensaje.get("role")
            texto = mensaje.get("content", "")

            if rol == "system":
                instrucciones.append(texto)

            elif rol in ("user", "assistant"):
                contenidos.append({
                    "role": "model" if rol == "assistant" else "user",
                    "parts": [{"text": texto}]
                })

        configuracion = types.GenerateContentConfig(
            system_instruction="\n\n".join(instrucciones),
            temperature=temperatura,
            max_output_tokens=max_tokens,
            response_mime_type="application/json" if json_mode else "text/plain"
        )

        respuesta = cliente.models.generate_content(
            model=MODELO,
            contents=contenidos,
            config=configuracion
        )

        if not respuesta.text:
            raise ValueError("Gemini no devolvió una respuesta.")

        return respuesta.text.strip()

    def preguntar(self, texto):

        if not texto or not texto.strip():
            return "No he recibido ninguna pregunta, señor."

        analizar_y_guardar_info(texto)

        self.historial.append({
            "role": "user",
            "content": texto
        })

        self.limitar_historial()

        try:

            respuesta = self._generar_respuesta(
                self.historial[-25:],
                temperatura=0.25,
                max_tokens=600
            )


            self.historial.append({
                "role": "assistant",
                "content": respuesta
            })

            self.limitar_historial()
            guardar_memoria()

            return respuesta

        except Exception as e:

            print("Error de conexión con Gemini:", e)
            guardar_memoria()
            raise

    def preguntar_por_etapas(self, texto):

        instrucciones = """
Eres Jarvis, un asistente educativo que explica temas técnicos.

Debes explicar el tema solicitado mediante EXACTAMENTE 4 etapas.

REGLAS:
- Genera siempre 4 etapas.
- Cada etapa debe explicar una parte diferente.
- Sigue un orden lógico y progresivo.
- Cada narración debe tener entre 2 y 3 oraciones.
- Utiliza lenguaje natural y fácil de comprender.
- No repitas información.
- No inventes datos técnicos.
- Cada búsqueda debe corresponder a su narración.
- El campo busqueda debe estar en INGLÉS.
- Utiliza términos concretos para encontrar fotografías,
  diagramas o ilustraciones técnicas en Wikimedia Commons.

Devuelve exclusivamente un JSON válido con esta estructura:

{
    "etapas": [
        {
            "titulo": "Introducción",
            "narracion": "Explicación de la primera etapa.",
            "busqueda": "wireless wifi router device"
        },
        {
            "titulo": "Funcionamiento",
            "narracion": "Explicación de la segunda etapa.",
            "busqueda": "network router connected devices diagram"
        },
        {
            "titulo": "Configuración",
            "narracion": "Explicación de la tercera etapa.",
            "busqueda": "wireless router web administration interface"
        },
        {
            "titulo": "Conclusión",
            "narracion": "Explicación de la cuarta etapa.",
            "busqueda": "home network router ethernet wifi diagram"
        }
    ]
}
"""

        for intento in range(2):

            try:

                prompt = texto

                if intento == 1:
                    prompt = (
                        "La respuesta anterior no cumplió el formato. "
                        "Genera EXACTAMENTE cuatro etapas completas.\n\n"
                        "Tema: " + texto
                    )

                contenido = self._generar_respuesta(
                    [
                        {"role": "system", "content": instrucciones},
                        {"role": "user", "content": prompt}
                    ],
                    temperatura=0.1,
                    max_tokens=1800,
                    json_mode=True
                )

                resultado = json.loads(contenido)
                etapas = resultado.get("etapas", [])

                if not isinstance(etapas, list) or len(etapas) != 4:
                    raise ValueError(
                        "Gemini no generó exactamente cuatro etapas."
                    )

                etapas_validas = []

                for etapa in etapas:

                    if not isinstance(etapa, dict):
                        raise ValueError("Etapa inválida.")

                    titulo = etapa.get("titulo", "")
                    narracion = etapa.get("narracion", "")
                    busqueda = etapa.get("busqueda", "")

                    if not all(
                        isinstance(valor, str) and valor.strip()
                        for valor in (titulo, narracion, busqueda)
                    ):
                        raise ValueError("Etapa incompleta.")

                    etapas_validas.append({
                        "titulo": titulo.strip(),
                        "narracion": narracion.strip(),
                        "busqueda": busqueda.strip()
                    })

                resumen = "\n\n".join(
                    f"{etapa['titulo']}: {etapa['narracion']}"
                    for etapa in etapas_validas
                )

                self.historial.append({
                    "role": "user",
                    "content": texto
                })

                self.historial.append({
                    "role": "assistant",
                    "content": resumen
                })

                self.limitar_historial()
                guardar_memoria()

                return etapas_validas

            except (json.JSONDecodeError, ValueError, KeyError, TypeError) as e:

                print(
                    f"Error estructurando explicación "
                    f"(intento {intento + 1}):",
                    e
                )

                if intento == 1:
                    raise ValueError(
                        "No se pudo generar una explicación estructurada."
                    )

            except Exception as e:
                print("Error de Gemini en explicación visual:", e)
                raise

    def continuar_conversacion(self, instruccion):

        if not instruccion or not instruccion.strip():
            return "Necesito que me indique cómo continuar, señor."

        self.historial.append({
            "role": "user",
            "content": instruccion
        })

        self.limitar_historial()

        try:

            respuesta = self._generar_respuesta(
                self.historial[-25:],
                temperatura=0.25,
                max_tokens=600
            )

            self.historial.append({
                "role": "assistant",
                "content": respuesta
            })

            self.limitar_historial()
            guardar_memoria()

            return respuesta

        except Exception as e:

            print("Error al continuar conversación con Gemini:", e)
            guardar_memoria()
            raise

    def limpiar_memoria(self):

        self.historial.clear()
        guardar_memoria()

        print("Historial de conversación limpiado.")

    def agregar_contexto(self, texto):

        if not texto:
            return

        self.historial.append({
            "role": "system",
            "content": texto
        })

        self.limitar_historial()
        guardar_memoria()


ollama = OllamaManager()
