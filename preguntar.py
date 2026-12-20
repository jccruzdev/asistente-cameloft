"""Conversar con el asistente en la consola, sin Telegram.

    python preguntar.py
Sirve para probar el RAG antes de conectarlo a un canal de chat.
"""
import time

from rag.responder import responder

print("Asistente de Cameloft Analytics en consola. Escriba 'salir' para terminar.\n")
while True:
    pregunta = input("Usted: ").strip()
    if not pregunta:
        continue
    if pregunta.lower() == "salir":
        break
    inicio = time.time()
    respuesta, fuentes, *datos = responder(pregunta)
    segundos = time.time() - inicio
    if datos:  # El RAG de Cameloft devuelve la distancia y los fragmentos recuperados.
        _, fragmentos = datos
        fuentes = [f"{f['documento']} ({f['ubicacion']})" for f in fuentes]
    print(f"\nCami: {respuesta}")
    print(f"  ({segundos:.3f} s · fuentes: {'; '.join(fuentes) or 'ninguna'})\n")
    if datos:
        for f in fragmentos:
            print(f"  Recuperado: {f['documento']} · distancia {f['distancia']:.4f}")
