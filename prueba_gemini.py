from reconocimiento_productos import analizar_producto

imagenes = [
    "foto_frontal.jpg",
    "foto_trasera.jpg",
    "foto_etiqueta.jpg"
]

resultado = analizar_producto(imagenes)

print("\nRESULTADO DE GEMINI:\n")
print(resultado)