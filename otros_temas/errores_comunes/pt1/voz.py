# -*- coding: utf-8 -*-
"""
voz.py  ·  @strawberry_bits  ·  #StrawberryCode  ·  EP. 07: 5 errores en Python (versión de risa)

    python voz.py        ->  voz.mp3 + tiempos.json   (voz es-MX-DaliaNeural, rate -2 %)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comun_voz import generar_cli

SEGMENTOS = [
    {"id": "gancho", "texto": (
        "Cinco errores que todos cometemos en Python. "
        "Y sí, Python siempre reacciona muy dramático.")},
    {"id": "mayusculas", "texto": (
        "Uno: mayúsculas. Para Python, Sabores y sabores son dos personas distintas. "
        "Resultado: NameError. Escríbelo igualito y listo.")},
    {"id": "infinito", "texto": (
        "Dos: el ciclo infinito. Si nunca sumas uno a vasos, sirve malteadas para siempre. "
        "Agrega vasos más igual uno.")},
    {"id": "dos_puntos", "texto": (
        "Tres: sin dos puntos ni sangría, Python se ofende. "
        "Ponle sus dos puntos y deja espacio antes del print.")},
    {"id": "igual", "texto": (
        "Cuatro: un igual guarda, dos iguales preguntan. "
        "Si preguntas con uno, Python se confunde. Usa doble igual.")},
    {"id": "indice", "texto": (
        "Cinco: las listas empiezan en cero. "
        "Pedir el índice dos es pedir una malteada que no existe. Usa el uno.")},
    {"id": "cierre", "texto": "¿Cuál te ha pasado? Comenta y sígueme para más Strawberry Code."},
]

PRONUNCIACION = {"nameerror": "Néim Érror"}

if __name__ == "__main__":
    generar_cli(os.path.dirname(os.path.abspath(__file__)), SEGMENTOS, PRONUNCIACION, objetivo=(40, 48))