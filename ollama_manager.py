import requests
import json

from memoria import (
    memoria,
    historial_conversacion,
    analizar_y_guardar_info,
    guardar_memoria
)

MODELO = "llama3.2:3b"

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
                "Responde de forma natural y con suficiente detalle para explicar bien la respuesta, normalmente entre 2 y 5 frases. Si la pregunta es sencilla, responde brevemente. Si requiere explicación, puedes extenderte."
            )
        }

    def preguntar(self, texto):

        # Analizar si el usuario enseñó información nueva
        analizar_y_guardar_info(texto)

        # Construir contexto con la memoria
        contexto_memoria = (
            "Toda la información a continuación pertenece al usuario que está hablando. "
            "El usuario ha dado permiso explícito para recordar y utilizar estos datos personales "
            "para responder correctamente.\n"
            + json.dumps(memoria, ensure_ascii=False)
        )

        # Agregar pregunta al historial persistente
        historial_conversacion.append({
            "role": "user",
            "content": contexto_memoria + "\n\n" + texto
        })

        # Limitar historial
        mensajes = historial_conversacion[-8:]

        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": MODELO,
                "messages": [self.system_prompt] + mensajes,
                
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

        respuesta = response.json()["message"]["content"].strip()
        print("Respuesta de Ollama:", respuesta)
        # Guardar respuesta
        historial_conversacion.append({
            "role": "assistant",
            "content": respuesta
        })

        return respuesta
    
    def preguntar_por_etapas(self, texto):

        analizar_y_guardar_info(texto)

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
    - No describas imágenes imaginarias ni utilices metáforas extrañas.

    EJEMPLO PARA UN ROUTER:

    Etapa 1:
    Explicar qué es un router y mostrar un router real.

    Etapa 2:
    Explicar cómo recibe y distribuye los paquetes de datos.
    Mostrar un diagrama de un router conectado a varios dispositivos.

    Etapa 3:
    Explicar la dirección IP, Wi-Fi y configuración.
    Mostrar una interfaz de administración de router.

    Etapa 4:
    Explicar cómo se conectan los dispositivos a Internet.
    Mostrar un diagrama de una red doméstica.

    IMPORTANTE:
    El ejemplo anterior es solamente una referencia.
    Adapta las cuatro etapas al tema que solicite el usuario.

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
                        "IMPORTANTE: La respuesta anterior no cumplió "
                        "con el formato requerido. Genera nuevamente "
                        "EXACTAMENTE cuatro etapas completas. "
                        "No omitas ninguna.\n\n"
                        "Tema: " + texto
                    )

                response = requests.post(
                    "http://localhost:11434/api/chat",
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

                contenido = response.json()["message"]["content"].strip()

                resultado = json.loads(contenido)

                etapas = resultado.get("etapas", [])

                if not isinstance(etapas, list) or len(etapas) != 4:
                    raise ValueError(
                        f"Se esperaban 4 etapas y se recibieron "
                        f"{len(etapas) if isinstance(etapas, list) else 0}."
                    )

                etapas_validas = []

                for etapa in etapas:

                    if not isinstance(etapa, dict):
                        raise ValueError("Una etapa no tiene formato válido.")

                    titulo = etapa.get("titulo", "")
                    narracion = etapa.get("narracion", "")
                    busqueda = etapa.get("busqueda", "")

                    if not all(
                        isinstance(valor, str) and valor.strip()
                        for valor in (titulo, narracion, busqueda)
                    ):
                        raise ValueError("Una etapa tiene campos incompletos.")

                    etapas_validas.append({
                        "titulo": titulo.strip(),
                        "narracion": narracion.strip(),
                        "busqueda": busqueda.strip()
                    })

                resumen = "\n\n".join(
                    f"{etapa['titulo']}: {etapa['narracion']}"
                    for etapa in etapas_validas
                )

                historial_conversacion.append({
                    "role": "user",
                    "content": texto
                })

                historial_conversacion.append({
                    "role": "assistant",
                    "content": resumen
                })

                print("Explicación visual generada:")
                print(resumen)

                print(f"Jarvis preparó {len(etapas_validas)} etapas.")

                return etapas_validas

            except (
                json.JSONDecodeError,
                ValueError,
                KeyError,
                TypeError
            ) as e:

                print(f"Error estructurando explicación (intento {intento + 1}):", e)

                if intento == 1:
                    raise ValueError(
                        "No se pudo generar una explicación estructurada."
                    )

            except requests.RequestException as e:

                print("Error de conexión con Ollama:", e)
                raise
    
    def continuar_conversacion(self, instruccion):

        mensajes = self.historial.copy()

        mensajes.append({
            "role": "system",
            "content": instruccion
        })

        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": MODELO,
                "messages": mensajes,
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

        respuesta = response.json()["message"]["content"].strip()

        self.historial.append({
            "role": "assistant",
            "content": respuesta
        })

        return respuesta

    def limpiar_memoria(self):

        self.historial = [self.historial[0]]

    def agregar_contexto(self, texto):

        self.historial.append({
            "role": "system",
            "content": texto
        })


ollama = OllamaManager()