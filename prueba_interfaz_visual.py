import os
import tkinter as tk

from interfaz_jarvis import InterfazJarvisAnimada


def recurso(nombre):
    return os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        nombre
    )


jarvis_ui = InterfazJarvisAnimada(recurso)

carpeta = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "imagenes_jarvis"
)

imagen = os.path.join(carpeta, "prueba_fibra.jpg")

def mostrar():

    jarvis_ui.actualizar_estado(
        "Explicación visual: Fibra óptica"
    )

    jarvis_ui.mostrar_imagen_etapa(
        imagen,
        "Instalación de fibra óptica",
        indice=0,
        total=4
    )

    jarvis_ui.mostrar_imagen_etapa(
        imagen,
        "Transmisión de información",
        indice=1,
        total=4
    )

    jarvis_ui.mostrar_imagen_etapa(
        imagen,
        "Recepción de información",
        indice=2,
        total=4
    )

    jarvis_ui.mostrar_imagen_etapa(
        imagen,
        "Conexión de redes",
        indice=3,
        total=4
    )


jarvis_ui.ventana.after(1000, mostrar)

jarvis_ui.ventana.mainloop()