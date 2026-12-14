from ollama_manager import ollama

etapas = ollama.preguntar_por_etapas(
    "Cómo funciona una red WiFi"
)

for etapa in etapas:
    print("\n", etapa["titulo"])
    print(etapa["narracion"])
    print("Búsqueda:", etapa["busqueda"])