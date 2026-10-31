from buscador_imagenes import buscar_y_descargar_imagen

resultado = buscar_y_descargar_imagen(
    "fiber optic cable",
    "prueba_fibra"
)

if resultado:

    print("\nIMAGEN ENCONTRADA")

    print("Ruta:", resultado["ruta"])
    print("Título:", resultado["titulo"])
    print("Fuente:", resultado["fuente"])
    print("Licencia:", resultado["licencia"])
    print("Autor:", resultado["autor"])

else:
    print("No se pudo descargar ninguna imagen.")