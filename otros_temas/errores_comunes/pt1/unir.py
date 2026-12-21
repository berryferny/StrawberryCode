# -*- coding: utf-8 -*-
"""unir.py · EP. 07 — une el video de Manim con voz.mp3 (ffprobe + ffmpeg) → EP07_final.mp4"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comun_voz import unir_cli

if __name__ == "__main__":
    unir_cli(os.path.dirname(os.path.abspath(__file__)), "EP07Errores", "EP07_final.mp4")