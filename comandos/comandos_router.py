import os
import threading
import datetime
import comandos_camara
import reconocimiento_facial
from comandos_whatsapp import ( enviar_whatsapp_web, interpretar_whatsapp)
from comandos_multimedia import ( tomar_foto_y_enviar, grabar_video_y_enviar)
from comandos_sistema import confirmar_accion_por_voz
from comandos_archivos import procesar_archivo
from efectos_sonido import (reproducir_aplausos, reproducir_risas, reproducir_snap_tony, reproducir_efecto_personalizado)
from utilidades.utilidades_texto import ( normalizar_texto, es_consulta_explicativa)
import subprocess
import webbrowser
import urllib.parse
import time
from utilidades.recursos import recurso
from google_busquedas import buscar_en_google_es, obtener_primer_video_youtube
from google_busquedas import traducir_y_hablar
from reconocimiento_productos import analizar_producto


class ComandosRouter:

    def __init__(
        self,
        hablar,
        reconocimiento,
        jarvis_ui,
        ollama,
        explicacion_visual,
        estado,
        solicitar_nombre,
        cerrar_aplicacion
    ):

        self.hablar = hablar
        self.reconocimiento = reconocimiento
        self.jarvis_ui = jarvis_ui
        self.ollama = ollama
        self.explicacion_visual = explicacion_visual
        self.estado = estado
        self.solicitar_nombre = solicitar_nombre
        self.cerrar_aplicacion = cerrar_aplicacion
        self.busqueda_pendiente = None


    def ejecutar_comando(self, comando):

        comando = normalizar_texto(comando)

        if comando.strip() == "12":
            comando = "tose"

        if ( "registrar mi rostro" in comando  or "registrar rostro" in comando):

            try:

                reconocimiento_facial.registrar_rostro(
                    self.hablar,
                    self.solicitar_nombre
                )

            except Exception as e:

                print("Error en registro facial:", e)

                self.hablar(
                    "No pude completar el registro facial."
                )

            return

        elif ( "reconoce mi rostro" in comando or "reconocer mi rostro" in comando or "quien esta frente a la camara" in comando):

            try:

                reconocimiento_facial.reconocer_rostro(
                    self.hablar
                )

            except Exception as e:

                print("Error en reconocimiento facial:", e)

                self.hablar(
                    "Ocurrió un problema al reconocer el rostro."
                )

            return

        elif ( "cuantas personas hay" in comando  or "cuantas personas ves" in comando):

            try:

                reconocimiento_facial.contar_personas(
                    self.hablar
                )

            except Exception as e:

                print("Error al contar rostros:", e)
                self.hablar("No pude contar los rostros.")

            return

        elif "establecer clave" in comando:

            from seguridad_asistente import configurar_clave

            configurar_clave(
                self.hablar,
                self.reconocimiento.escuchar_comando
            )

            return


        elif (  "desactivar microfono" in comando or "desactiva el microfono" in comando ):
   
            self.reconocimiento.desactivar_microfono()
            return

        elif ("activa el microfono" in comando or "activar el microfono" in comando or "enciende el microfono" in comando):    

            self.reconocimiento.activar_microfono()
            return

        elif ( "que hora es" in comando  or "dime la hora" in comando  ):

            hora = datetime.datetime.now().strftime("%H:%M")

            self.hablar(f"Son las {hora}")
            return

        elif "que dia es hoy" in comando:

            fecha = datetime.datetime.now().strftime(
                "%d de %B del %Y"
            )

            self.hablar(f"Hoy es {fecha}")
            return

        elif ( "aplausos" in comando or "aplaude" in comando  or "jarvis aplaude" in comando or "aplaude jarvis porfavor" in comando or "porfavor jarvis aplaude" in comando ):
      
            reproducir_aplausos(
                self.hablar,
                self.jarvis_ui,
                self.estado
            )

            return

        elif ( "risas" in comando  or "riete" in comando  or "jarvis riete" in comando  or "riete jarvis" in comando):
        
            reproducir_risas(
                self.hablar,
                self.jarvis_ui,
                self.estado
            )

            return

        elif ( "yo soy airon man" in comando  or "yo soy iron man" in comando or "airon man" in comando):
        
            reproducir_snap_tony(
                self.hablar,
                self.jarvis_ui,
                self.estado
            )

            return

        elif "llora" in comando or "jarvis llora" in comando:

            reproducir_efecto_personalizado(
                "llorar.mp3",
                "Llorando",
                self.hablar,
                self.jarvis_ui,
                self.estado
            )

            return

        elif "estornuda" in comando or "jarvis estornuda" in comando:

            reproducir_efecto_personalizado(
                "estornudar.mp3",
                "Estornudando",
                self.hablar,
                self.jarvis_ui,
                self.estado
            )

            return

        elif any(
            palabra in comando.split()
            for palabra in ["tose", "doce", "toser", "12"]
        ):

            reproducir_efecto_personalizado(
                "toser.mp3",
                "Tosiendo",
                self.hablar,
                self.jarvis_ui,
                self.estado
            )

            return

        elif ( "toma una foto y mandalo a" in comando  or "toma una foto y mandarlo a" in comando ):

            try:

                contacto = comando.replace(
                    "tomame una foto y mandalo a", ""
                )

                contacto = contacto.replace(
                    "toma una foto y mandalo a", ""
                ).strip()

                tomar_foto_y_enviar(
                    self.hablar,
                    contacto
                )

            except Exception as e:

                self.hablar("No pude enviar la fotografía.")
                print(e)

            return

        elif ( "abrir whatsapp" in comando  or "abre whatsapp" in comando  or "inicia whatsapp" in comando or "abrir el whatsapp" in comando
            or "abre el whatsapp" in comando or "jarvis abrir whatsapp" in comando ):

            self.hablar("Abriendo WhatsApp, señor.")

            os.system("start whatsapp:")

            return

        contacto, mensaje = interpretar_whatsapp(comando)

        if contacto and mensaje:

            self.hablar(f"Enviando mensaje a {contacto}")

            enviar_whatsapp_web(
                self.hablar,
                contacto,
                mensaje
            )

            return


        elif ( "vaciar papelera" in comando or "limpiar papelera" in comando ):

            self.hablar(
                "Vaciando la papelera de reciclaje, señor."
            )

            os.system(
                'PowerShell -Command "Clear-RecycleBin -Force"'
            )

            self.hablar("Papelera limpia señor.")
            return

        elif ("apagar el sistema" in comando or "apagar computadora" in comando):
        
            confirmar_accion_por_voz(
                "apagar",
                self.hablar,
                self.reconocimiento.escuchar_comando,
                self.jarvis_ui
            )

            return

        elif ( "reiniciar el sistema" in comando or "reiniciar computadora" in comando ):

            confirmar_accion_por_voz(
                "reiniciar",
                self.hablar,
                self.reconocimiento.escuchar_comando,
                self.jarvis_ui
            )

            return

        elif ("suspender el sistema" in comando or "modo suspension" in comando ):
       
            confirmar_accion_por_voz(
                "suspender",
                self.hablar,
                self.reconocimiento.escuchar_comando,
                self.jarvis_ui
            )

            return

        elif "gracias" in comando:

            self.hablar("Para servirle señor.")
            return

        elif "salir" in comando or "cerrar" in comando:

            self.hablar("Hasta luego señor.")

            self.jarvis_ui.ventana.after(
                100,
                self.cerrar_aplicacion
            )

            return
                
        elif any(frase in comando for frase in (
            "identifica lo que te muestro",
            "identifica este objeto",
            "que objeto es este",
            "reconoce este objeto",
            "identifica esto"
        )):
            resultado = comandos_camara.identificar_objeto(self.hablar)

            if resultado:
                try:
                    self.hablar("Ahora analizaremos varias partes del producto, señor.")

                    fotografias = comandos_camara.capturar_varias_fotos(
                        self.hablar
                    )

                    if not fotografias:
                        return

                    detalles = analizar_producto(fotografias)

                    consulta = urllib.parse.quote_plus(detalles[:1000])

                    enlaces = [
                        (
                            "Buscar en Mercado Libre",
                            f"https://listado.mercadolibre.com.pe/{consulta}"
                        ),
                        (
                            "Buscar en Google Shopping",
                            f"https://www.google.com/search?tbm=shop&q={consulta}"
                        ),
                        (
                            "Buscar más información",
                            f"https://www.google.com/search?q={consulta}"
                        )
                    ]

                    self.jarvis_ui.mostrar_resultados_objeto(
                        nombre=resultado["nombre"],
                        detalles=detalles,
                        enlaces=enlaces,
                        ruta_imagen=fotografias[0]
                    )

                    self.hablar("Análisis del producto completado, señor.")

                except Exception as e:
                    print("Error analizando producto:", e)
                    self.hablar("No pude completar el análisis del producto, señor.")

            return


        elif ( "jarvis vision" in comando or "jarvis visión" in comando):
        
            if comandos_camara.modo_camara_activo:

                self.hablar(
                    "La visión ya está activa señor."
                )

                return

            threading.Thread(
                target=comandos_camara.modo_vision_jarvis,
                args=(self.hablar,),
                daemon=True
            ).start()

            return

        elif "detener vision" in comando:

            comandos_camara.modo_camara_activo = False

            self.hablar("Cerrando visión señor.")
            return

        elif ("toma un selfi" in comando or "tomame una selfi" in comando):
        
            comandos_camara.tomar_foto(self.hablar)
            return

        elif ("graba un video y mandalo a" in comando or "graba un video y mandarlo a" in comando):

            contacto = comando.replace(
                "graba un video y mandalo a", ""
            )

            contacto = contacto.replace(
                "graba un video y mandarlo a", ""
            ).strip()

            grabar_video_y_enviar(
                self.hablar,
                contacto,
                duracion=20
            )

            return

        elif "grabar video" in comando:

            comandos_camara.grabar_video(
                self.hablar
            )

            return

        elif "envia" in comando or "manda" in comando:

            procesar_archivo(
                self.hablar,
                comando
            )

            return


        elif comando.startswith((
            "explicame visualmente",
            "explicame de forma visual",
            "haz una explicacion visual",
            "prepara una explicacion visual",
            "muestrame una explicacion visual",
            "quiero una explicacion visual"
        )):

            self.jarvis_ui.cambiar_color_texto("pensando")

            self.jarvis_ui.actualizar_estado(
                "Preparando explicación visual..."
            )

            iniciado = self.explicacion_visual.iniciar(
                comando
            )

            if not iniciado:

                self.hablar(
                    "Señor, ya estoy realizando una explicación."
                )

            return

        if "cómo se dice" in comando or "como se dice" in comando:
            if traducir_y_hablar(comando, self.hablar):
                return

        if self.busqueda_pendiente == "google":
            consulta = comando.strip()

            if consulta:
                self.hablar(f"Buscando {consulta} en Google, señor.")

                resumen, enlace = buscar_en_google_es(consulta, self.hablar, recurso)

                if not enlace:
                    enlace = "https://www.google.com/search?q=" + urllib.parse.quote_plus(consulta) + "&hl=es"

                try:
                    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
                    comando_chrome = f'"{chrome_path}" --new-window "{enlace}" --no-first-run --no-default-browser-check'
                    subprocess.Popen(comando_chrome, shell=True)
                except Exception as e:
                    print("Error abriendo Chrome:", e)
                    webbrowser.open(enlace)

                if resumen:
                    self.hablar(resumen)
                else:
                    self.hablar("No encontré un resumen directo, señor. Puede revisar los resultados que abrí en Google.")
            else:
                self.hablar("No escuché lo que quería buscar, señor.")

            self.busqueda_pendiente = None
            return
        
        if comando.startswith(("reproducir en youtube", "abrir youtube")):
            consulta = comando

            for prefijo in ("reproducir en youtube", "abrir youtube"):
                if consulta.startswith(prefijo):
                    consulta = consulta[len(prefijo):].strip()
                    break

            if not consulta:
                self.hablar("¿Qué video desea reproducir, señor?")
                return

            self.hablar(f"Buscando el video {consulta}, señor.")

            enlace = obtener_primer_video_youtube(consulta)

            if enlace:
                webbrowser.open(enlace)
                self.hablar("Reproduciendo el video, señor.")
            else:
                self.hablar("No encontré ese video, señor.")

            return        
        
        prefijos_google = (
            "buscar en google",
            "buscar"
        )

        if comando.startswith(prefijos_google):
            consulta = comando

            for prefijo in prefijos_google:
                if comando.startswith(prefijo):
                    consulta = comando[len(prefijo):].strip()
                    break

            if not consulta:
                self.hablar("¿Qué desea que busque en Google, señor?")
                self.busqueda_pendiente = "google"
                return

            self.hablar(f"Buscando {consulta} en Google, señor.")

            resumen, enlace = buscar_en_google_es(consulta, self.hablar, recurso)

            if not enlace:
                enlace = "https://www.google.com/search?q=" + urllib.parse.quote_plus(consulta) + "&hl=es"

            try:
                chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
                comando_chrome = f'"{chrome_path}" --new-window "{enlace}" --no-first-run --no-default-browser-check'
                subprocess.Popen(comando_chrome, shell=True)
            except Exception as e:
                print("Error abriendo Chrome:", e)
                webbrowser.open(enlace)

            if resumen:
                self.hablar(resumen)
            else:
                self.hablar("No encontré un resumen directo, señor. Puede revisar los resultados que abrí en Google.")

            return

        else:

            self.jarvis_ui.cambiar_color_texto("pensando")

            self.jarvis_ui.actualizar_estado(
                "🧠 Pensando..."
            )

            try:

                respuesta = self.ollama.preguntar(comando)

                self.jarvis_ui.cambiar_color_texto("hablando")

                self.jarvis_ui.actualizar_estado(
                    "🗣️ Hablando..."
                )

                self.hablar(respuesta, mostrar=False)

                self.jarvis_ui.cambiar_color_texto("Esperando")

                self.jarvis_ui.actualizar_estado(
                    "Esperando comando..."
                )

            except Exception as e:

                print("Error al consultar Ollama:", e)

                self.hablar(
                    "Señor, ocurrió un problema al procesar su solicitud."
                )
