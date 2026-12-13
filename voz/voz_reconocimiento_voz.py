import speech_recognition as sr
import time
from utilidades.utilidades_texto import ( corregir_texto, normalizar_texto)


ACTIVADORES = (
    "jarvis",
    "hola jarvis",
    "oye jarvis",
    "jarvis estas ahi"
)


class ReconocimientoVoz:

    def __init__(self, jarvis_ui, hablar, memoria, estado=None):

        self.jarvis_ui = jarvis_ui
        self.hablar = hablar
        self.memoria = memoria
        self.estado = estado if estado is not None else {}

        self.recognizer = sr.Recognizer()

        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 1.8
        self.recognizer.non_speaking_duration = 0.8
        self.recognizer.operation_timeout = 5

        self.escuchando = True
        self.microfono_bloqueado = False
        self.ultimo_audio = 0
        self.ultima_interaccion = time.time()

        self.estado["escuchando"] = True
        self.estado["microfono_bloqueado"] = False

    def normalizar(self, texto):
        return normalizar_texto(texto)

    def calibrar_microfono(self):

        print("Calibrando micrófono...")

        try:
            with sr.Microphone() as source:
                self.recognizer.adjust_for_ambient_noise(
                    source,
                    duration=2
                )

            print("Micrófono calibrado correctamente.")

        except Exception as e:
            print("Error al calibrar el micrófono:", e)
            raise

    def escuchar_comando(self, silencioso=False):

        if not self.escuchando:
            return ""

        try:
            with sr.Microphone() as source:

                self.ultima_interaccion = time.time()

                print("🎙️ Escuchando comando...")

                audio = self.recognizer.listen(
                    source,
                    timeout=5,
                    phrase_time_limit=10
                )

            comando = self.recognizer.recognize_google(
                audio,
                language="es-PE"
            )

            comando = corregir_texto(
                comando,
                self.memoria
            )

            comando = comando.lower().strip()

            self.ultima_interaccion = time.time()

            self.jarvis_ui.cambiar_color_texto("escuchando")
            self.jarvis_ui.mostrar_texto_escuchado(comando)

            return comando

        except sr.WaitTimeoutError:
            return ""

        except sr.UnknownValueError:
            return ""

        except sr.RequestError:

            if not silencioso:
                self.hablar(
                    "Señor, hubo un problema con el reconocimiento de voz."
                )

            return ""

        except Exception as e:
            print("Error al escuchar comando:", e)
            return ""

    def escuchar_activador(self):

        if self.escuchando:
            return False

        try:
            with sr.Microphone() as source:

                print("Esperando palabra de activación...")

                audio = self.recognizer.listen(
                    source,
                    timeout=3,
                    phrase_time_limit=3
                )

            texto = self.recognizer.recognize_google(
                audio,
                language="es-PE"
            )

            texto = self.normalizar(texto)

            print("Activador detectado:", texto)

            return self.es_activador(texto)

        except sr.WaitTimeoutError:
            return False

        except sr.UnknownValueError:
            return False

        except sr.RequestError:
            print("No se pudo conectar con el reconocimiento de voz.")
            return False

        except Exception as e:
            print("Error al escuchar activador:", e)
            return False

    def desactivar_microfono(self):

        self.microfono_bloqueado = True
        self.escuchando = False

        self.estado["escuchando"] = False
        self.estado["microfono_bloqueado"] = True

        self.jarvis_ui.cambiar_color_texto(
            "microfono_desactivado"
        )

        self.jarvis_ui.actualizar_estado(
            "🎙️ Micrófono desactivado"
        )

        self.hablar("Micrófono desactivado.")

    def activar_microfono(self):

        self.microfono_bloqueado = False
        self.escuchando = True

        self.estado["escuchando"] = True
        self.estado["microfono_bloqueado"] = False

        self.jarvis_ui.cambiar_color_texto(
            "microfono_activado"
        )

        self.jarvis_ui.actualizar_estado(
            "🎙️ Micrófono activado"
        )

        self.hablar("Micrófono activado.")

    def es_activador(self, texto):

        texto = self.normalizar(texto)

        return any(
            self.normalizar(activador) in texto
            for activador in ACTIVADORES
        )
