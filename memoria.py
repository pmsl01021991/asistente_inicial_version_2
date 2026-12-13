
import json
import os
import sys
import re
import unicodedata

from cryptography.fernet import Fernet


# ==========================================
# CARPETA DONDE GUARDAR MEMORIA
# ==========================================

if getattr(sys, "frozen", False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))


historial_conversacion = []
memoria = {}

ARCHIVO_MEMORIA = os.path.join(BASE_DIR, "memoria_jarvis.json")
ARCHIVO_LLAVE = os.path.join(BASE_DIR, "clave_secreta.key")


print("BASE_DIR:", BASE_DIR)
print("ARCHIVO_MEMORIA:", ARCHIVO_MEMORIA)
print("ARCHIVO_LLAVE:", ARCHIVO_LLAVE)


# ==========================================
# NORMALIZAR TEXTO
# ==========================================

def normalizar_texto(texto):

    texto = texto.lower()

    return "".join(
        caracter
        for caracter in unicodedata.normalize("NFD", texto)
        if unicodedata.category(caracter) != "Mn"
    )


# ==========================================
# GENERAR O CARGAR LLAVE
# ==========================================

def cargar_o_crear_llave():

    if os.path.exists(ARCHIVO_LLAVE):

        with open(ARCHIVO_LLAVE, "rb") as archivo:
            llave = archivo.read()

        return Fernet(llave)

    llave = Fernet.generate_key()

    with open(ARCHIVO_LLAVE, "wb") as archivo:
        archivo.write(llave)

    return Fernet(llave)


fernet = cargar_o_crear_llave()


# ==========================================
# GUARDAR MEMORIA ENCRIPTADA
# ==========================================

def guardar_memoria():

    print("Guardando memoria en:", ARCHIVO_MEMORIA)

    datos = {
        "memoria": memoria,
        "historial": historial_conversacion[-25:]
    }

    texto = json.dumps(
        datos,
        ensure_ascii=False
    ).encode("utf-8")

    texto_encriptado = fernet.encrypt(texto)

    archivo_temporal = ARCHIVO_MEMORIA + ".tmp"

    with open(archivo_temporal, "wb") as archivo:
        archivo.write(texto_encriptado)

    os.replace(archivo_temporal, ARCHIVO_MEMORIA)

    print("Memoria guardada y encriptada correctamente.")


# ==========================================
# CARGAR MEMORIA ENCRIPTADA
# ==========================================

def cargar_memoria():

    global memoria, historial_conversacion

    print("Cargando memoria desde:", ARCHIVO_MEMORIA)

    if not os.path.exists(ARCHIVO_MEMORIA):

        print("No hay memoria previa.")
        return

    try:

        with open(ARCHIVO_MEMORIA, "rb") as archivo:
            texto_encriptado = archivo.read()

        texto = fernet.decrypt(texto_encriptado)

        datos = json.loads(texto.decode("utf-8"))

        memoria.clear()
        memoria.update(datos.get("memoria", {}))

        historial_conversacion.clear()
        historial_conversacion.extend(
            datos.get("historial", [])
        )

        print("Memoria cargada correctamente.")

    except Exception as e:

        print("Error cargando memoria:", e)

        memoria.clear()
        historial_conversacion.clear()


# ==========================================
# ANALIZAR Y GUARDAR INFORMACIÓN
# ==========================================

def analizar_y_guardar_info(texto):

    if not isinstance(texto, str) or not texto.strip():
        return

    texto_original = texto.strip()
    texto_normalizado = normalizar_texto(texto_original)

    cambios = False

    # --------------------------------------
    # GUARDAR NOTAS CON "GUARDA:"
    # --------------------------------------

    if texto_normalizado.startswith("guarda:"):

        contenido = texto_original.split(":", 1)[1].strip()

        if contenido:

            memoria.setdefault("notas", []).append(contenido)

            print("Información guardada:", contenido)

        return

    # --------------------------------------
    # NOMBRE DEL USUARIO
    # --------------------------------------

    coincidencia = re.search(
        r"mi nombre es\s+(.+)",
        texto_original,
        re.IGNORECASE
    )

    if coincidencia:

        memoria["nombre_usuario"] = coincidencia.group(1).strip()
        cambios = True

    # --------------------------------------
    # FAMILIARES
    # --------------------------------------

    familiares = {
        "mama": "nombre_mama",
        "papá": "nombre_papa",
        "papa": "nombre_papa",
        "hermano": "nombre_hermano",
        "hermana": "nombre_hermana"
    }

    for termino, clave in familiares.items():

        patron = rf"mi {re.escape(termino)} se llama\s+(.+)"

        coincidencia = re.search(
            patron,
            texto_original,
            re.IGNORECASE
        )

        if coincidencia:

            memoria[clave] = coincidencia.group(1).strip()
            cambios = True
            break

    # --------------------------------------
    # EDAD
    # --------------------------------------

    if "tengo" in texto_normalizado:

        coincidencia = re.search(
            r"tengo\s+(\d+)\s+(?:anos|años)",
            texto_normalizado
        )

        if coincidencia:

            memoria["edad"] = int(coincidencia.group(1))
            cambios = True

    # --------------------------------------
    # CUMPLEAÑOS
    # --------------------------------------

    coincidencia = re.search(
        r"mi cumple(?:anos|años) es\s+(.+)",
        texto_original,
        re.IGNORECASE
    )

    if coincidencia:

        memoria["cumpleaños"] = coincidencia.group(1).strip()
        cambios = True

    # --------------------------------------
    # ACTIVIDADES Y RECORDATORIOS
    # --------------------------------------

    if (
        "recuerdame" in texto_normalizado
        or "recordarme" in texto_normalizado
    ):

        coincidencia = re.search(
            r"(?:recuérdame|recuerdame|recordarme)\s+(?:que\s+)?(.+)",
            texto_original,
            re.IGNORECASE
        )

        if coincidencia:

            actividad = coincidencia.group(1).strip()

            if actividad:

                memoria.setdefault("actividades", []).append(
                    actividad
                )

                cambios = True

    # --------------------------------------
    # CORREO ELECTRÓNICO
    # --------------------------------------

    coincidencia = re.search(
        r"mi correo es\s+(.+)",
        texto_original,
        re.IGNORECASE
    )

    if coincidencia:

        memoria["correo"] = coincidencia.group(1).strip()
        cambios = True

    # --------------------------------------
    # CONTRASEÑAS
    # --------------------------------------

    if (
        "mi contrasena es" in texto_normalizado
        or "mi clave es" in texto_normalizado
    ):

        print(
            "Por seguridad, JARVIS no almacena "
            "contraseñas personales en su memoria."
        )

    # --------------------------------------
    # GUARDAR CAMBIOS
    # --------------------------------------

    if cambios:

        print("Nueva información detectada en la memoria.")
