import os
import time
import asyncio
import threading
import tempfile
import pygame
import edge_tts


class VozManager:

    def __init__(self):

        self.jarvis_hablando = False
        self.ultimo_audio = 0

        self.bloqueo_reproduccion = threading.RLock()

        self.audio_inicializado = False

        try:

            if not pygame.mixer.get_init():
                pygame.mixer.init()

            self.audio_inicializado = True

            print("Sistema de audio inicializado correctamente.")

        except Exception as e:

            print("Error al inicializar el audio:", e)

    def esta_hablando(self):

        return self.jarvis_hablando

    def hablar(self, texto, mostrar=False, lang="es"):

        if not texto or not texto.strip():
            return

        if mostrar:
            print("Jarvis:", texto)

        with self.bloqueo_reproduccion:

            if not self.audio_inicializado:
                print("El sistema de audio no está disponible.")
                return

            self.jarvis_hablando = True

            try:

                asyncio.run(self._hablar(texto, lang))

            except Exception as e:

                print("Error de reproducción de voz:", e)

            finally:

                self.jarvis_hablando = False
                self.ultimo_audio = time.time()

    async def _hablar(self, texto, lang="es"):

        archivo = None

        try:

            descriptor, archivo = tempfile.mkstemp(
                suffix=".mp3",
                prefix="jarvis_voz_"
            )

            os.close(descriptor)

            voces = {
                "es": "es-PE-CamilaNeural",
                "en": "en-US-AriaNeural",
                "fr": "fr-FR-DeniseNeural",
                "de": "de-DE-KatjaNeural",
                "it": "it-IT-ElsaNeural",
                "pt": "pt-BR-FranciscaNeural",
                "ru": "ru-RU-SvetlanaNeural",
                "ja": "ja-JP-NanamiNeural",
                "ko": "ko-KR-SunHiNeural",
                "zh-CN": "zh-CN-XiaoxiaoNeural",
                "ar": "ar-SA-ZariyahNeural"
            }

            voz = voces.get(lang, "es-PE-CamilaNeural")

            communicate = edge_tts.Communicate(
                text=texto,
                voice=voz,
                rate="+15%"
            )

            await communicate.save(archivo)

            pygame.mixer.music.load(archivo)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():

                await asyncio.sleep(0.05)

            pygame.mixer.music.unload()

        except Exception as e:

            print("Error al generar o reproducir voz:", e)

            try:
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()
            except Exception:
                pass

        finally:

            if archivo and os.path.exists(archivo):

                try:
                    os.remove(archivo)

                except OSError as e:

                    print("No se pudo eliminar el audio temporal:", e)


voz_manager = VozManager()


def hablar(texto, mostrar=False, lang="es"):
    voz_manager.hablar(texto, mostrar, lang)


def esta_hablando():

    return voz_manager.esta_hablando()
