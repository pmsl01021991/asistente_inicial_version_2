
import os
import time
import pygame

from voz.voz_manager import voz_manager


# ==========================================
# ACTUALIZAR INTERFAZ DE FORMA SEGURA
# ==========================================

def _actualizar_interfaz(jarvis_ui, metodo, *args):

    try:

        jarvis_ui.ventana.after(
            0,
            lambda: getattr(jarvis_ui, metodo)(*args)
        )

    except Exception as e:

        print("Error actualizando interfaz:", e)


# ==========================================
# REPRODUCIR ARCHIVO
# ==========================================

def _reproducir_archivo(archivo):

    # Utilizar el mismo bloqueo que la voz de Jarvis.

    with voz_manager.bloqueo_reproduccion:

        if not pygame.mixer.get_init():
            pygame.mixer.init()

        try:

            pygame.mixer.music.load(archivo)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():

                time.sleep(0.05)

        finally:

            try:
                pygame.mixer.music.stop()
                pygame.mixer.music.unload()

            except Exception:
                pass


# ==========================================
# INICIAR EFECTO
# ==========================================

def _iniciar_efecto(jarvis_ui, estado, nombre):

    estado["jarvis_hablando"] = True
    estado["escuchando"] = False

    _actualizar_interfaz(
        jarvis_ui,
        "actualizar_estado",
        nombre
    )


# ==========================================
# FINALIZAR EFECTO
# ==========================================

def _finalizar_efecto(jarvis_ui, estado):

    estado["jarvis_hablando"] = False
    estado["ultimo_audio"] = time.time()

    reconocimiento = estado.get("reconocimiento")

    if not estado.get("microfono_bloqueado", False):

        estado["escuchando"] = True

        if reconocimiento is not None:
            reconocimiento.escuchando = True

        _actualizar_interfaz(
            jarvis_ui,
            "cambiar_color_texto",
            "Esperando"
        )

        _actualizar_interfaz(
            jarvis_ui,
            "actualizar_estado",
            "Esperando comando..."
        )

    else:

        estado["escuchando"] = False

        if reconocimiento is not None:
            reconocimiento.escuchando = False

        _actualizar_interfaz(
            jarvis_ui,
            "cambiar_color_texto",
            "microfono_desactivado"
        )

        _actualizar_interfaz(
            jarvis_ui,
            "actualizar_estado",
            "🎙️ Micrófono desactivado"
        )


# ==========================================
# REPRODUCIR EFECTO GENERAL
# ==========================================

def _reproducir_efecto(
    archivo,
    nombre_efecto,
    hablar,
    jarvis_ui,
    estado
):

    if not os.path.exists(archivo):

        hablar(
            f"No encontré el audio de {nombre_efecto}, señor."
        )

        return

    try:

        _iniciar_efecto(
            jarvis_ui,
            estado,
            nombre_efecto
        )

        _reproducir_archivo(archivo)

        estado["ultimo_audio"] = time.time()

        time.sleep(0.3)

    except Exception as e:

        print(
            f"Error reproduciendo {nombre_efecto}:",
            e
        )

    finally:

        _finalizar_efecto(
            jarvis_ui,
            estado
        )


# ==========================================
# APLAUSOS
# ==========================================

def reproducir_aplausos(hablar, jarvis_ui, estado):

    archivo = estado["recurso"]("aplausos.mp3")

    _reproducir_efecto(
        archivo,
        "👏 Aplausos",
        hablar,
        jarvis_ui,
        estado
    )


# ==========================================
# RISAS
# ==========================================

def reproducir_risas(hablar, jarvis_ui, estado):

    archivo = estado["recurso"]("risas.mp3")

    _reproducir_efecto(
        archivo,
        "😂 Riendo",
        hablar,
        jarvis_ui,
        estado
    )


# ==========================================
# CHASQUIDO DE TONY STARK
# ==========================================

def reproducir_snap_tony(hablar, jarvis_ui, estado):

    audio_tony = estado["recurso"]("tony_stark_snap.mp3")
    audio_explosion = estado["recurso"]("explosion.mp3")

    if not os.path.exists(audio_tony):

        hablar("No encontré el audio de Tony Stark, señor.")
        return

    if not os.path.exists(audio_explosion):

        hablar("No encontré el audio de la explosión, señor.")
        return

    try:

        _iniciar_efecto(
            jarvis_ui,
            estado,
            "🫰 Yo soy Iron Man..."
        )

        # Primer sonido: Tony Stark.

        _reproducir_archivo(audio_tony)

        time.sleep(0.1)

        # Efecto visual de explosión.

        estado["efecto_explosion"]()

        _actualizar_interfaz(
            jarvis_ui,
            "actualizar_estado",
            "💥"
        )

        # Segundo sonido: explosión.

        _reproducir_archivo(audio_explosion)

        estado["ultimo_audio"] = time.time()

    except Exception as e:

        print("Error reproduciendo snap:", e)

    finally:

        _finalizar_efecto(
            jarvis_ui,
            estado
        )


# ==========================================
# EFECTOS PERSONALIZADOS
# ==========================================

def reproducir_efecto_personalizado(
    nombre_archivo,
    nombre_efecto,
    hablar,
    jarvis_ui,
    estado
):

    archivo = estado["recurso"](nombre_archivo)

    _reproducir_efecto(
        archivo,
        f"🔊 {nombre_efecto}",
        hablar,
        jarvis_ui,
        estado
    )
