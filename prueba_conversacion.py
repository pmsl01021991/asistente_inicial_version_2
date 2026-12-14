from ollama_manager import ollama

respuesta = ollama.preguntar(
    "Hola Jarvis, ¿qué puedes hacer?"
)

print("\nJARVIS:", respuesta)