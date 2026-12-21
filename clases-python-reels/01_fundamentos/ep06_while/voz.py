# -*- coding: utf-8 -*-
"""
voz.py  ·  @strawberry_bits  ·  #StrawberryCode  ·  EP. 06: El ciclo while (las vidas del videojuego)

    python voz.py        ->  voz.mp3 + tiempos.json   (voz es-MX-DaliaNeural, rate -2 %)
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comun_voz import generar_cli

SEGMENTOS = [
    {"id": "gancho", "texto": (
        "En Python, el ciclo for sabe cuántas vueltas dar. Pero con while repites mientras algo sea verdad, "
        "como cuando juegas mientras te queden vidas.")},
    {"id": "codigo", "texto": (
        "Empezamos con tres vidas. While pregunta: ¿vidas es mayor que cero? "
        "Si sí, juegas un nivel y pierdes una vida.")},
    {"id": "vueltas", "texto": (
        "Vuelta uno: tres mayor que cero, verdad. Bajas a dos. "
        "Vuelta dos: sigues vivo. Bajas a uno. "
        "Vuelta tres: última oportunidad. Bajas a cero. "
        "Ahora, cero mayor que cero: falso. Se acaba el ciclo y sale: Game Over.")},
    {"id": "tip", "texto": (
        "Ojo: si olvidas restar la vida, la condición nunca será falsa y tu programa se traba para siempre. "
        "¡Siempre actualiza la variable!")},
    {"id": "cierre", "texto": "¿Qué tema explicamos con juegos? Déjalo en comentarios y sígueme para más Strawberry Code."},
]

PRONUNCIACION = {"while": "guáil", "game over": "Guéim Óver"}

if __name__ == "__main__":
    generar_cli(os.path.dirname(os.path.abspath(__file__)), SEGMENTOS, PRONUNCIACION, objetivo=(38, 48))