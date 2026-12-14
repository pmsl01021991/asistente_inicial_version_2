import os
import time
import asyncio
import threading
import tempfile
import pygame
import edge_tts
import json

class VozManager:

    def __init__(self):

        self.jarvis_hablando = False
        self.ultimo_audio = 0
        self.voces_espanol = {
            "Perú - Camila (Mujer)": "es-PE-CamilaNeural",
            "Perú - Alex (Hombre)": "es-PE-AlexNeural",
            "México - Dalia (Mujer)": "es-MX-DaliaNeural",
            "México - Jorge (Hombre)": "es-MX-JorgeNeural",
            "España - Elvira (Mujer)": "es-ES-ElviraNeural",
            "España - Álvaro (Hombre)": "es-ES-AlvaroNeural",
            "Argentina - Elena": "es-AR-ElenaNeural",
            "Colombia - Salomé (Mujer)": "es-CO-SalomeNeural",
            "Chile - Catalina (Mujer)": "es-CL-CatalinaNeural",
            "Chile - Lorenzo (Hombre)": "es-CL-LorenzoNeural",
            "Francia - Denise (Mujer)": "fr-FR-DeniseNeural",
            "Japón - Nanami (Mujer)": "ja-JP-NanamiNeural",
            "Guatemala - Andres": "es-GT-AndresNeural"
        }

        self.voz_predeterminada = "es-PE-CamilaNeural"

        carpeta_config = os.path.join(
            os.getenv("APPDATA", os.path.expanduser("~")),
            "Jarvis"
        )

        os.makedirs(carpeta_config, exist_ok=True)

        self.archivo_config = os.path.join(
            carpeta_config,
            "config_voz.json"
        )

        self.voz_seleccionada = self.voz_predeterminada
        self.cargar_voz()

        self.bloqueo_reproduccion = threading.RLock()

        self.audio_inicializado = False

        try:

            if not pygame.mixer.get_init():
                pygame.mixer.init()

            self.audio_inicializado = True

            print("Sistema de audio inicializado correctamente.")

        except Exception as e:

            print("Error al inicializar el audio:", e)
            
    def cargar_voz(self):
        try:
            if os.path.exists(self.archivo_config):
                with open(self.archivo_config, "r", encoding="utf-8") as archivo:
                    configuracion = json.load(archivo)

                voz = configuracion.get("voz")

                if voz in self.voces_espanol.values():
                    self.voz_seleccionada = voz
                    

        except Exception as e:
            print("Error cargando configuración de voz:", e)


    def cambiar_voz(self, voz):
        if voz not in self.voces_espanol.values():
            return False

        self.voz_seleccionada = voz

        try:
            with open(self.archivo_config, "w", encoding="utf-8") as archivo:
                json.dump({"voz": voz}, archivo, ensure_ascii=False, indent=4)
            return True

        except Exception as e:
            print("Error guardando configuración de voz:", e)
            return False


    def obtener_voces_espanol(self):

        return self.voces_espanol

    def esta_hablando(self):

        return self.jarvis_hablando

    def hablar(self, texto, mostrar=False, lang=None):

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

    async def _hablar(self, texto, lang=None):

        archivo = None

        try:

            descriptor, archivo = tempfile.mkstemp(
                suffix=".mp3",
                prefix="jarvis_voz_"
            )

            os.close(descriptor)

            voces = {
                "en": "en-US-AriaNeural",
                "fr": "fr-FR-DeniseNeural",
                "de": "de-DE-KatjaNeural",
                "it": "it-IT-ElsaNeural",
                "pt": "pt-BR-FranciscaNeural",
                "ru": "ru-RU-SvetlanaNeural",
                "ja": "ja-JP-NanamiNeural",
                "ko": "ko-KR-SunHiNeural",
                "zh-CN": "zh-CN-XiaoxiaoNeural",
                "ar": "es-AR-ElenaNeural",
                "gt":"es-GT-AndresNeural"
            }

            voz = self.voz_seleccionada if lang is None else voces.get(lang, self.voz_seleccionada)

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


def hablar(texto, mostrar=False, lang=None):
    voz_manager.hablar(texto, mostrar, lang)


def esta_hablando():

    return voz_manager.esta_hablando()
