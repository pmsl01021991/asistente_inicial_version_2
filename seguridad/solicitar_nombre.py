
import tkinter as tk
import threading


class SolicitarNombre:

    def __init__(self, jarvis_ui):
        self.jarvis_ui = jarvis_ui

    def solicitar(self):

        resultado = {"nombre": None}
        evento = threading.Event()

        def mostrar_ventana():

            ventana = tk.Toplevel(
                self.jarvis_ui.ventana
            )

            ventana.title("Registro de usuario")

            ancho = 420
            alto = 250

            ventana.update_idletasks()

            pantalla_ancho = ventana.winfo_screenwidth()
            pantalla_alto = ventana.winfo_screenheight()

            x = (pantalla_ancho // 2) - (ancho // 2)
            y = (pantalla_alto // 2) - (alto // 2)

            ventana.geometry(
                f"{ancho}x{alto}+{x}+{y}"
            )

            ventana.resizable(False, False)

            ventana.transient(
                self.jarvis_ui.ventana
            )

            ventana.grab_set()

            tk.Label(
                ventana,
                text="Registro facial completado",
                font=("Arial", 13, "bold")
            ).pack(pady=(20, 10))

            tk.Label(
                ventana,
                text="Ingrese su nombre:"
            ).pack()

            entrada = tk.Entry(
                ventana,
                font=("Arial", 12),
                width=28
            )

            entrada.pack(pady=10)

            mensaje = tk.Label(
                ventana,
                text="",
                fg="red"
            )

            mensaje.pack()

            def aceptar():

                nombre = entrada.get().strip()

                if not nombre:

                    mensaje.config(
                        text="Debe ingresar un nombre."
                    )

                    entrada.focus_set()

                    return

                resultado["nombre"] = nombre

                ventana.destroy()
                evento.set()

            def cancelar():

                ventana.destroy()
                evento.set()

            tk.Button(
                ventana,
                text="ACEPTAR",
                command=aceptar,
                font=("Arial", 12, "bold"),
                width=16,
                height=2,
                bg="#0078D7",
                fg="white",
                activebackground="#005A9E",
                activeforeground="white",
                cursor="hand2",
                relief="flat",
                bd=0
            ).pack(pady=12)

            ventana.protocol(
                "WM_DELETE_WINDOW",
                cancelar
            )

            entrada.bind(
                "<Return>",
                lambda event: aceptar()
            )

            entrada.focus_set()

        self.jarvis_ui.ventana.after(
            0,
            mostrar_ventana
        )

        evento.wait()

        return resultado["nombre"]


def solicitar_nombre(jarvis_ui):
    return SolicitarNombre(jarvis_ui).solicitar()
