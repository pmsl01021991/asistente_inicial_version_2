import os
import time
import threading
from interfaz_jarvis import InterfazJarvisAnimada
from memoria import (  memoria,  cargar_memoria)
from ollama_manager import ollama
from explicacion_visual import ExplicacionVisual
import reconocimiento_facial
from reconocimiento_facial import ( registrar_rostro, reconocer_rostro)
from seguridad_asistente import ( configurar_clave, verificar_clave, cargar_clave)
from iniciar_whatsapp_server import iniciar_servidor_whatsapp
from voz.voz_manager import voz_manager
from voz.voz_reconocimiento_voz import ReconocimientoVoz
from comandos.comandos_router import ComandosRouter
from seguridad.solicitar_nombre import solicitar_nombre
from utilidades.recursos import recurso
from utilidades.utilidades_texto import normalizar_texto


jarvis_ui = None
reconocimiento = None
comandos = None
explicacion_visual = None

estado = {}
aplicacion_activa = True

def hablar(texto, mostrar=False, lang=None):
    global estado
    estado["jarvis_hablando"] = True

    try:
        voz_manager.hablar(texto, mostrar, lang=lang)

    finally:
        estado["jarvis_hablando"] = False
        estado["ultimo_audio"] = time.time()

        if reconocimiento is not None:
            reconocimiento.ultimo_audio = estado["ultimo_audio"]



def obtener_nombre():

    return solicitar_nombre(jarvis_ui)


def autenticar_jarvis():

    rostro_validado = False

    try:

        rostro_registrado = (
            os.path.exists(reconocimiento_facial.ARCHIVO_ROSTRO)
            and os.path.exists(reconocimiento_facial.ARCHIVO_NOMBRES)
        )

        if not rostro_registrado:

            hablar(
                "No hay un rostro registrado. Vamos a registrarlo."
            )

            rostro_validado = registrar_rostro(
                hablar,
                obtener_nombre
            )

        else:

            nombre_reconocido = reconocer_rostro(hablar)

            rostro_validado = nombre_reconocido is not None

    except Exception as e:

        print("Error en autenticación facial:", e)

        hablar(
            "No pude verificar el rostro. Usaremos la clave de voz."
        )

    if not rostro_validado:

        if not cargar_clave():

            hablar(
                "No hay una clave configurada. "
                "Vamos a establecer una nueva clave."
            )

            if not configurar_clave(
                hablar,
                reconocimiento.escuchar_comando
            ):

                hablar(
                    "No se pudo establecer la clave. "
                    "El asistente se cerrará."
                )

                return False

        else:

            if not verificar_clave(
                hablar,
                reconocimiento.escuchar_comando
            ):

                hablar("Autenticación incorrecta.")
                return False

    else:

        print("Autenticación facial correcta.")

    return True


def iniciar_jarvis():

    global aplicacion_activa

    try:

        if not autenticar_jarvis():

            cerrar_aplicacion()
            return

        hora_actual = time.localtime().tm_hour

        if hora_actual < 12:
            saludo = "Buenos días, señor."

        elif hora_actual < 18:
            saludo = "Buenas tardes, señor."

        else:
            saludo = "Buenas noches, señor."

        hablar(
            f"{saludo} Bienvenido. Jarvis listo para asistirle."
        )

        reconocimiento.calibrar_microfono()


        while aplicacion_activa:

            try:

                if not jarvis_ui.ventana.winfo_exists():
                    break

                if not reconocimiento.escuchando:

                    if reconocimiento.escuchar_activador():

                        reconocimiento.activar_microfono()

                    continue

                if (
                    voz_manager.esta_hablando()
                    or explicacion_visual.esta_ejecutando()
                    or estado.get("jarvis_hablando", False)
                    or time.time() - estado.get("ultimo_audio", 0) < 2
                ):

                    time.sleep(0.1)
                    continue

                # ESCUCHAR COMANDO

                jarvis_ui.cambiar_color_texto("escuchando")

                jarvis_ui.actualizar_estado(
                    "🎤 Escuchando..."
                )

                comando = reconocimiento.escuchar_comando()

                if not comando:
                    continue

                comando = normalizar_texto(comando)

                print("Tú:", comando)

                jarvis_ui.mostrar_texto_escuchado(comando)

                # EJECUTAR COMANDO

                comandos.ejecutar_comando(comando)

            except Exception as e:

                print("Error en el bucle principal:", e)

                time.sleep(0.3)

    except Exception as e:

        print("Error al iniciar JARVIS:", e)

        try:

            hablar(
                "Ocurrió un problema al iniciar el asistente."
            )

        except Exception:
            pass


def cerrar_aplicacion():

    global aplicacion_activa

    aplicacion_activa = False

    try:

        if jarvis_ui and jarvis_ui.ventana.winfo_exists():
            jarvis_ui.ventana.destroy()

    except Exception as e:

        print("Error al cerrar la interfaz:", e)


def main():

    global jarvis_ui
    global reconocimiento
    global comandos
    global explicacion_visual
    global estado

    cargar_memoria()
    print("MEMORIA CARGADA:", memoria)

    if not iniciar_servidor_whatsapp():

        print(
            "No se pudo iniciar el servidor de WhatsApp."
        )


    jarvis_ui = InterfazJarvisAnimada(recurso)
    jarvis_ui.configurar_selector_voz(voz_manager)

    estado = {
        "recurso": recurso,
        "jarvis_hablando": False,
        "escuchando": True,
        "microfono_bloqueado": False,
        "ultimo_audio": 0,
        "efecto_explosion": lambda: None
    }


    reconocimiento = ReconocimientoVoz(
        jarvis_ui,
        hablar,
        memoria,
        estado
    )

    estado["reconocimiento"] = reconocimiento

    explicacion_visual = ExplicacionVisual(
        ollama,
        jarvis_ui,
        hablar
    )


    comandos = ComandosRouter(
        hablar=hablar,
        reconocimiento=reconocimiento,
        jarvis_ui=jarvis_ui,
        ollama=ollama,
        explicacion_visual=explicacion_visual,
        estado=estado,
        solicitar_nombre=obtener_nombre,
        cerrar_aplicacion=cerrar_aplicacion
    )

    jarvis_ui.ventana.protocol(
        "WM_DELETE_WINDOW",
        cerrar_aplicacion
    )

    jarvis_ui.ventana.after(
        100,
        lambda: threading.Thread(
            target=iniciar_jarvis,
            daemon=True
        ).start()
    )


    jarvis_ui.ventana.mainloop()


if __name__ == "__main__":
    main()
