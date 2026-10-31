
import threading
from buscador_imagenes import buscar_y_descargar_imagen


class ExplicacionVisual:

    def __init__(self, ollama_manager, jarvis_ui, hablar_func):

        self.ollama = ollama_manager
        self.jarvis_ui = jarvis_ui
        self.hablar = hablar_func

        self.ejecutando = False

        self.bloqueo_estado = threading.Lock()
        self.bloqueo_voz = threading.Lock()

        self.hilo = None

    # --------------------------------
    # INICIAR EXPLICACIÓN
    # --------------------------------

    def iniciar(self, pregunta):

        with self.bloqueo_estado:

            if self.ejecutando:
                print("Ya existe una explicación en ejecución.")
                return False

            self.ejecutando = True

        self.hilo = threading.Thread(
            target=self._procesar_explicacion,
            args=(pregunta,),
            daemon=True
        )

        self.hilo.start()

        return True

    # --------------------------------
    # PROCESAR EXPLICACIÓN
    # --------------------------------

    def _procesar_explicacion(self, pregunta):

        try:

            self.jarvis_ui.actualizar_estado(
                "Preparando explicación..."
            )

            # 1. Solicitar etapas a Ollama

            etapas = self.ollama.preguntar_por_etapas(
                pregunta
            )

            total = len(etapas)

            if not total:
                raise ValueError(
                    "Ollama no generó etapas."
                )

            print(
                f"Jarvis preparó {total} etapas."
            )

            # Limpiar imágenes de una explicación anterior.
            # Las nuevas permanecerán visibles durante
            # toda esta explicación.

            self.jarvis_ui.limpiar_imagenes()

            # 2. Recorrer las etapas

            for indice, etapa in enumerate(etapas):

                titulo = etapa["titulo"]
                narracion = etapa["narracion"]
                busqueda = etapa["busqueda"]

                print("\n------------------------")
                print(f"ETAPA {indice + 1}: {titulo}")
                print("------------------------")

                self.jarvis_ui.actualizar_estado(
                    f"Etapa {indice + 1}/{total}: {titulo}"
                )

                # 3. Buscar imagen en Internet

                resultado = buscar_y_descargar_imagen(
                    busqueda,
                    f"explicacion_etapa_{indice + 1}"
                )

                # 4. Mostrar imagen si se encontró

                if resultado:

                    self.jarvis_ui.mostrar_imagen_etapa(
                        ruta=resultado["ruta"],
                        titulo=titulo,
                        fuente=resultado["fuente"],
                        licencia=resultado["licencia"],
                        indice=indice,
                        total=total
                    )

                else:

                    print(
                        "No se encontró imagen para:",
                        titulo
                    )

                # 5. Narrar la etapa correspondiente

                self.jarvis_ui.actualizar_estado(
                    f"Jarvis explicando: {titulo}"
                )

                with self.bloqueo_voz:

                    self.hablar(
                        narracion,
                        mostrar=False
                    )

            # 6. Finalizar explicación

            self.jarvis_ui.actualizar_estado(
                "Explicación finalizada. Esperando comando..."
            )

            print("\nExplicación visual finalizada.")

        except Exception as e:

            print(
                "Error en explicación visual:",
                e
            )

            self.jarvis_ui.actualizar_estado(
                "No se pudo completar la explicación."
            )

        finally:

            with self.bloqueo_estado:
                self.ejecutando = False

    # --------------------------------
    # CONSULTAR ESTADO
    # --------------------------------

    def esta_ejecutando(self):

        with self.bloqueo_estado:
            return self.ejecutando
