
import tkinter as tk
from PIL import Image, ImageTk, ImageSequence
import os
import math


class InterfazJarvisAnimada:

    def __init__(self, recurso):

        self.recurso = recurso

        self.ventana = tk.Tk()
        self.ventana.title("JARVIS HUD")

        ancho, alto = 900, 720
        self.centrar_ventana_en_pantalla(ancho, alto)

        self.ventana.resizable(False, False)
        self.ventana.overrideredirect(True)
        self.ventana.wm_attributes("-transparentcolor", "black")
        self.ventana.configure(bg="black")

        self.ventana.update_idletasks()

        # --------------------------------
        # CONFIGURACIÓN DEL GIF CENTRAL
        # --------------------------------

        self.gif = Image.open(self.recurso("jarvis4.gif"))

        ancho_gif, alto_gif = self.gif.size

        factor = min(
            260 / ancho_gif,
            260 / alto_gif,
            1
        )

        nuevo_tamano = (
            int(ancho_gif * factor),
            int(alto_gif * factor)
        )

        self.frames = [
            ImageTk.PhotoImage(
                frame.copy()
                .convert("RGBA")
                .resize(nuevo_tamano, Image.Resampling.LANCZOS)
            )
            for frame in ImageSequence.Iterator(self.gif)
        ]

        self.frame_index = 0

        # --------------------------------
        # GIF EN EL CENTRO
        # --------------------------------

        self.label_imagen = tk.Label(
            self.ventana,
            bg="black",
            bd=0
        )

        self.label_imagen.place(
            x=450,
            y=350,
            anchor="center"
        )

        # --------------------------------
        # CONTENEDORES DE IMÁGENES
        # --------------------------------

        self.paneles_imagenes = []
        self.referencias_imagenes = []

        # --------------------------------
        # ESTADO DE JARVIS
        # --------------------------------

        self.estado = tk.Label(
            self.ventana,
            text="Esperando comando...",
            fg="cyan",
            bg="black",
            font=("Courier", 14)
        )

        self.estado.place(
            x=450,
            y=685,
            anchor="center"
        )

        self.animar()

    # --------------------------------
    # ANIMACIÓN DEL GIF
    # --------------------------------

    def animar(self):

        frame = self.frames[self.frame_index]

        self.label_imagen.config(image=frame)

        self.frame_index = (
            self.frame_index + 1
        ) % len(self.frames)

        self.ventana.after(80, self.animar)

    # --------------------------------
    # MOSTRAR IMAGEN DE UNA ETAPA
    # --------------------------------

    def mostrar_imagen_etapa(
        self,
        ruta,
        titulo="",
        fuente="",
        licencia="",
        indice=0,
        total=4
    ):

        self.ventana.after(
            0,
            lambda: self._mostrar_imagen(
                ruta,
                titulo,
                fuente,
                licencia,
                indice,
                total
            )
        )

    def _mostrar_imagen(
        self,
        ruta,
        titulo,
        fuente,
        licencia,
        indice,
        total
    ):

        try:

            if not os.path.exists(ruta):
                print("No existe la imagen:", ruta)
                return

            imagen = Image.open(ruta).convert("RGB")

            imagen.thumbnail(
                (155, 105),
                Image.Resampling.LANCZOS
            )

            foto = ImageTk.PhotoImage(imagen)

            # --------------------------------
            # DISTRIBUCIÓN EN ARCO
            # --------------------------------

            centro_x = 450
            centro_y = 350

            radio_x = 350
            radio_y = 260

            if total > 1:

                angulo = (
                    210 - (240 * indice / (total - 1))
                )

            else:
                angulo = 90

            radianes = math.radians(angulo)

            x = centro_x + radio_x * math.cos(radianes)
            y = centro_y + radio_y * math.sin(radianes)

            # --------------------------------
            # PANEL VISUAL
            # --------------------------------

            panel = tk.Frame(
                self.ventana,
                bg="black",
                bd=0,
                highlightbackground="#00d9ff",
                highlightthickness=1
            )

            panel.place(
                x=int(x),
                y=int(y),
                anchor="center",
                width=175,
                height=145
            )

            etiqueta_imagen = tk.Label(
                panel,
                image=foto,
                bg="black",
                bd=0
            )

            etiqueta_imagen.place(
                relx=0.5,
                y=3,
                anchor="n"
            )

            etiqueta_titulo = tk.Label(
                panel,
                text=titulo,
                fg="cyan",
                bg="black",
                font=("Courier", 9),
                wraplength=165,
                justify="center"
            )

            etiqueta_titulo.place(
                relx=0.5,
                rely=1,
                y=-3,
                anchor="s"
            )

            # Mantener referencias para evitar que
            # Python elimine las imágenes de Tkinter.

            self.paneles_imagenes.append(panel)

            self.referencias_imagenes.append({
                "foto": foto,
                "titulo": titulo,
                "fuente": fuente,
                "licencia": licencia
            })

            print("Imagen mostrada:", titulo)

        except Exception as e:

            print("Error mostrando imagen:", e)

    # --------------------------------
    # LIMPIAR IMÁGENES
    # --------------------------------

    def limpiar_imagenes(self):

        def limpiar():

            for panel in self.paneles_imagenes:
                panel.destroy()

            self.paneles_imagenes.clear()
            self.referencias_imagenes.clear()

        self.ventana.after(0, limpiar)

    # --------------------------------
    # ACTUALIZAR ESTADO
    # --------------------------------

    def actualizar_estado(self, texto):

        self.ventana.after(
            0,
            lambda: self.estado.config(text=texto)
        )

    def cambiar_color_texto(self, estado):

        colores = {
            "escuchando": "cyan",
            "Esperando": "lime",
            "pensando": "#b084ff",
            "microfono_activado": "green",
            "microfono_desactivado": "red",
            "hablando": "#00ff88"
        }

        color = colores.get(estado, "cyan")

        self.ventana.after(
            0,
            lambda: self.estado.config(fg=color)
        )

    def mostrar_texto_escuchado(self, texto):

        self.ventana.after(
            0,
            lambda: self.estado.config(
                text=f"🎧 Escuchado: {texto}"
            )
        )

    # --------------------------------
    # EFECTO FLASH
    # --------------------------------

    def flash_blanco(self, repeticiones=2, duracion=80):

        def flash(contador=0):

            if contador >= repeticiones * 2:
                self.ventana.configure(bg="black")
                return

            color = (
                "white" if contador % 2 == 0
                else "black"
            )

            self.ventana.configure(bg=color)

            self.ventana.after(
                duracion,
                lambda: flash(contador + 1)
            )

        flash()

    # --------------------------------
    # EFECTO VIBRACIÓN
    # --------------------------------

    def vibrar(
        self,
        intensidad=10,
        repeticiones=15,
        velocidad=20
    ):

        x = self.ventana.winfo_x()
        y = self.ventana.winfo_y()

        def mover(i=0):

            if i >= repeticiones:

                self.ventana.geometry(f"+{x}+{y}")
                return

            desplazamiento = (
                intensidad if i % 2 == 0
                else -intensidad
            )

            self.ventana.geometry(
                f"+{x + desplazamiento}+{y}"
            )

            self.ventana.after(
                velocidad,
                lambda: mover(i + 1)
            )

        mover()

    # --------------------------------
    # CENTRAR VENTANA
    # --------------------------------

    def centrar_ventana_en_pantalla(
        self,
        ancho,
        alto
    ):

        self.ventana.update_idletasks()

        pantalla_ancho = self.ventana.winfo_screenwidth()
        pantalla_alto = self.ventana.winfo_screenheight()

        x = (pantalla_ancho // 2) - (ancho // 2)
        y = (pantalla_alto // 2) - (alto // 2)

        self.ventana.geometry(
            f"{ancho}x{alto}+{x}+{y}"
        )


# --------------------------------
# EFECTOS EXTERNOS
# --------------------------------

def efecto_explosion(jarvis_ui):

    jarvis_ui.flash_blanco(
        repeticiones=4,
        duracion=60
    )

    jarvis_ui.vibrar(
        intensidad=20,
        repeticiones=25,
        velocidad=15
    )


def crear_estado(
    jarvis_hablando,
    escuchando,
    microfono_bloqueado,
    ultimo_audio,
    recurso,
    jarvis_ui
):

    return {
        "jarvis_hablando": jarvis_hablando,
        "escuchando": escuchando,
        "microfono_bloqueado": microfono_bloqueado,
        "ultimo_audio": ultimo_audio,
        "recurso": recurso,
        "efecto_explosion": lambda: efecto_explosion(jarvis_ui)
    }
