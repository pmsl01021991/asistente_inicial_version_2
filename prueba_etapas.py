from ollama_manager import ollama

try:
    etapas = ollama.preguntar_por_etapas(
        "Explícame cómo funciona una red de fibra óptica"
    )

    for i, etapa in enumerate(etapas, 1):
        print(f"\nETAPA {i}: {etapa['titulo']}")
        print("Narración:", etapa["narracion"])
        print("Búsqueda:", etapa["busqueda"])

except Exception as e:
    print("Error:", e)