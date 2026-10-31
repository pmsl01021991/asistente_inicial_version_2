from buscador_imagenes import buscar_y_descargar_imagen

resultado = buscar_y_descargar_imagen(
    "router wifi ethernet",
    "prueba_router"
)

if resultado:
    print("\nIMAGEN ENCONTRADA")
    print("Ruta:", resultado["ruta"])
    print("Título:", resultado["titulo"])
    print("Licencia:", resultado["licencia"])
else:
    print("\nNO SE ENCONTRÓ NINGUNA IMAGEN")