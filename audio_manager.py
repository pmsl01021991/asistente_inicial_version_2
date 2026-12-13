
import os
import threading
import time
import pygame

from voz.voz_manager import voz_manager


_lock = threading.RLock()

_hilo_actual = None
_hablando = False
_detener = False
_pausado = False


def esta_hablando():
    return _hablando or voz_manager.esta_hablando()


def esta_pausado():
    return _pausado


def detener():

    global _detener

    _detener = True

    try:
        pygame.mixer.music.stop()
    except Exception:
        pass


def pausar():

    global _pausado

    if _hablando:

        try:
            pygame.mixer.music.pause()
            _pausado = True

        except Exception as e:
            print("Error al pausar audio:", e)


def reanudar():

    global _pausado

    if _pausado:

        try:
            pygame.mixer.music.unpause()
            _pausado = False

        except Exception as e:
            print("Error al reanudar audio:", e)


def reproducir(ruta_audio):

    global _hablando
    global _detener
    global _pausado

    if not os.path.exists(ruta_audio):
        print("No existe el archivo de audio:", ruta_audio)
        return

    with _lock:

        _detener = False
        _pausado = False
        _hablando = True

        try:

            # Esperar a que JARVIS termine de hablar.
            while voz_manager.esta_hablando():

                if _detener:
                    return

                time.sleep(0.05)

            pygame.mixer.music.load(ruta_audio)
            pygame.mixer.music.play()

            while True:

                if _detener:
                    pygame.mixer.music.stop()
                    break

                if _pausado:
                    time.sleep(0.05)
                    continue

                if not pygame.mixer.music.get_busy():
                    break

                time.sleep(0.02)

        except Exception as e:

            print("Error al reproducir audio:", e)

        finally:

            _hablando = False
            _detener = False
            _pausado = False

            try:
                pygame.mixer.music.unload()
            except Exception:
                pass


def reproducir_async(ruta_audio):

    global _hilo_actual

    detener()

    if _hilo_actual and _hilo_actual.is_alive():
        _hilo_actual.join(timeout=1)

    _hilo_actual = threading.Thread(
        target=reproducir,
        args=(ruta_audio,),
        daemon=True
    )

    _hilo_actual.start()


def esperar_fin():

    if _hilo_actual:
        _hilo_actual.join()
