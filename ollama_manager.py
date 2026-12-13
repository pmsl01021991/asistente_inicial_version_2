
import requests
import json

from memoria import (
    memoria,
    historial_conversacion,
    analizar_y_guardar_info,
    guardar_memoria
)


MODELO = "llama3.2:3b"

URL_OLLAMA = "http://localhost:11434/api/chat"


class OllamaManager:

    def __init__(self):

        self.system_prompt = {
            "role": "system",
            "content": (
                "Eres Jarvis, el asistente personal del usuario. "
                "Habla de forma natural, educada e inteligente. "
                "Nunca digas que eres un modelo de IA. "
                "Mantén el contexto de la conversación. "
                "No inventes información cuando no la conozcas. "
                "Responde de forma natural y con suficiente detalle "
                "para explicar bien la respuesta, normalmente entre "
                "2 y 5 frases. Si la pregunta es sencilla, responde "
                "brevemente. Si requiere explicación, puedes extenderte."
            )
        }

        self.historial = historial_conversacion

    # ==========================================
    # CONTEXTO SEGURO DE MEMORIA
    # ==========================================

    def obtener_contexto_memoria(self):

        # No enviar contraseñas, claves ni tokens al modelo.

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
            "Información que el usuario ha decidido "
            "guardar en la memoria de Jarvis:\n"
            + json.dumps(
                datos_seguros,
                ensure_ascii=False
            )
        )

    # ==========================================
    # CONTROLAR TAMAÑO DEL HISTORIAL
    # ==========================================

    def limitar_historial(self):

        if len(self.historial) > 25:

            del self.historial[:-25]

    # ==========================================
    # CONSULTA NORMAL A OLLAMA
    # ==========================================

    def preguntar(self, texto):

        if not texto or not texto.strip():
            return "No he recibido ninguna pregunta, señor."

        # Analizar información nueva.

        analizar_y_guardar_info(texto)

        # Construir contexto seguro.

        contexto_memoria = self.obtener_contexto_memoria()

        # Registrar pregunta.

        self.historial.append({
            "role": "user",
            "content": (
                contexto_memoria
                + "\n\nPregunta del usuario: "
                + texto
            )
        })

        self.limitar_historial()

        try:

            response = requests.post(
                URL_OLLAMA,
                json={
                    "model": MODELO,
                    "messages": [
                        self.system_prompt
                    ] + self.historial[-8:],
                    "stream": False,
                    "keep_alive": "20m",
                    "options": {
                        "temperature": 0.25,
                        "top_p": 0.75,
                        "top_k": 15,
                        "repeat_penalty": 1.05,
                        "num_predict": 100,
                        "num_ctx": 1024
                    }
                },
                timeout=60
            )

            response.raise_for_status()

            respuesta = (
                response.json()["message"]["content"].strip()
            )

            print("Respuesta de Ollama:", respuesta)

            self.historial.append({
                "role": "assistant",
                "content": respuesta
            })

            self.limitar_historial()

            # Guardar pregunta y respuesta.

            guardar_memoria()

            return respuesta

        except requests.RequestException as e:

            print("Error de conexión con Ollama:", e)

            # Conservar la pregunta en el historial.

            guardar_memoria()

            raise

        except (KeyError, ValueError) as e:

            print("Respuesta inválida de Ollama:", e)

            guardar_memoria()

            raise

    # ==========================================
    # EXPLICACIÓN VISUAL POR ETAPAS
    # ==========================================

    def preguntar_por_etapas(self, texto):

        instrucciones = """
Eres Jarvis, un asistente educativo que explica temas técnicos.

Debes explicar el tema solicitado mediante EXACTAMENTE 4 etapas.

REGLAS:
- Genera siempre 4 etapas, ni más ni menos.
- Cada etapa debe explicar una parte diferente del tema.
- Sigue un orden lógico y progresivo.
- Cada narración debe tener entre 2 y 3 oraciones.
- Utiliza lenguaje natural y fácil de comprender.
- No repitas información.
- No inventes datos técnicos.
- Cada búsqueda debe corresponder exactamente a su narración.
- El campo busqueda debe estar en INGLÉS.
- Utiliza términos concretos que permitan encontrar fotografías,
  diagramas o ilustraciones técnicas en Wikimedia Commons.

Devuelve exclusivamente un objeto JSON válido con esta estructura:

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

                prompt_usuario = texto

                if intento == 1:

                    prompt_usuario = (
                        "La respuesta anterior no cumplió "
                        "con el formato requerido. Genera "
                        "EXACTAMENTE cuatro etapas completas.\n\n"
                        "Tema: " + texto
                    )

                response = requests.post(
                    URL_OLLAMA,
                    json={
                        "model": MODELO,
                        "messages": [
                            {
                                "role": "system",
                                "content": instrucciones
                            },
                            {
                                "role": "user",
                                "content": prompt_usuario
                            }
                        ],
                        "stream": False,
                        "format": "json",
                        "keep_alive": "20m",
                        "options": {
                            "temperature": 0.1,
                            "top_p": 0.8,
                            "top_k": 20,
                            "repeat_penalty": 1.05,
                            "num_predict": 1400,
                            "num_ctx": 4096
                        }
                    },
                    timeout=120
                )

                response.raise_for_status()

                contenido = (
                    response.json()["message"]["content"].strip()
                )

                resultado = json.loads(contenido)

                etapas = resultado.get("etapas", [])

                if not isinstance(etapas, list) or len(etapas) != 4:

                    raise ValueError(
                        "Ollama no generó exactamente cuatro etapas."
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

                        raise ValueError(
                            "Una etapa contiene campos incompletos."
                        )

                    etapas_validas.append({
                        "titulo": titulo.strip(),
                        "narracion": narracion.strip(),
                        "busqueda": busqueda.strip()
                    })

                resumen = "\n\n".join(
                    f"{etapa['titulo']}: {etapa['narracion']}"
                    for etapa in etapas_validas
                )

                # Registrar explicación en historial.

                self.historial.append({
                    "role": "user",
                    "content": texto
                })

                self.historial.append({
                    "role": "assistant",
                    "content": resumen
                })

                self.limitar_historial()

                # Guardar historial cifrado.

                guardar_memoria()

                print("Explicación visual generada:")
                print(resumen)

                print("Jarvis preparó cuatro etapas.")

                return etapas_validas

            except (
                json.JSONDecodeError,
                ValueError,
                KeyError,
                TypeError
            ) as e:

                print(
                    f"Error estructurando explicación "
                    f"(intento {intento + 1}):",
                    e
                )

                if intento == 1:

                    raise ValueError(
                        "No se pudo generar una explicación estructurada."
                    )

            except requests.RequestException as e:

                print("Error de conexión con Ollama:", e)
                raise

    # ==========================================
    # CONTINUAR CONVERSACIÓN
    # ==========================================

    def continuar_conversacion(self, instruccion):

        if not instruccion or not instruccion.strip():
            return "Necesito que me indique cómo continuar, señor."

        self.historial.append({
            "role": "user",
            "content": instruccion
        })

        self.limitar_historial()

        try:

            response = requests.post(
                URL_OLLAMA,
                json={
                    "model": MODELO,
                    "messages": [
                        self.system_prompt
                    ] + self.historial[-8:],
                    "stream": False,
                    "keep_alive": "20m",
                    "options": {
                        "temperature": 0.25,
                        "top_p": 0.9,
                        "top_k": 15,
                        "repeat_penalty": 1.1,
                        "num_predict": 120,
                        "num_ctx": 2048
                    }
                },
                timeout=60
            )

            response.raise_for_status()

            respuesta = (
                response.json()["message"]["content"].strip()
            )

            self.historial.append({
                "role": "assistant",
                "content": respuesta
            })

            self.limitar_historial()

            guardar_memoria()

            return respuesta

        except requests.RequestException as e:

            print("Error al continuar conversación:", e)

            guardar_memoria()

            raise

    # ==========================================
    # LIMPIAR HISTORIAL DE CONVERSACIÓN
    # ==========================================

    def limpiar_memoria(self):

        self.historial.clear()

        guardar_memoria()

        print("Historial de conversación limpiado.")

    # ==========================================
    # AGREGAR CONTEXTO
    # ==========================================

    def agregar_contexto(self, texto):

        if not texto:
            return

        self.historial.append({
            "role": "system",
            "content": texto
        })

        self.limitar_historial()

        guardar_memoria()


# ==========================================
# INSTANCIA GLOBAL
# ==========================================

ollama = OllamaManager()
