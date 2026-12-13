
import unicodedata


def normalizar_texto(texto):
    texto = texto.lower()

    texto = ''.join(
        c for c in unicodedata.normalize("NFD", texto)
        if unicodedata.category(c) != "Mn"
    )

    return texto


def es_consulta_explicativa(comando):

    patrones = [
        "explicame",
        "explica",
        "como funciona",
        "como funcionan",
        "como se produce",
        "como se realiza",
        "como trabaja",
        "que es",
        "que son",
        "describe",
        "ensename",
        "quiero aprender",
        "quiero saber como"
    ]

    return any(
        patron in comando
        for patron in patrones
    )


def limpiar_texto(texto):
    return texto.replace("\n", " ").strip()[:500]


def corregir_texto(texto, memoria):

    texto = texto.lower()

    correcciones = memoria.get("correcciones", {})

    for mal, bien in correcciones.items():
        texto = texto.replace(mal, bien)

    return texto
