# -*- coding: utf-8 -*-
"""
unir.py  ·  Une el video de Manim con voz.mp3  ->  EP03_final.mp4

Uso (después de correr voz.py y manim):
    python unir.py
    python unir.py ruta/al/video.mp4      # si quieres indicar el video a mano

No re-codifica el video (-c:v copy), solo reemplaza/añade la pista de audio.
"""
import glob
import os
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
VOZ = os.path.join(AQUI, "voz.mp3")
SALIDA = os.path.join(AQUI, "EP03_final.mp4")


def buscar_video():
    if len(sys.argv) > 1:
        return sys.argv[1]
    candidatos = glob.glob(os.path.join(AQUI, "media", "videos", "**", "EP03Condicionales.mp4"), recursive=True)
    candidatos = [c for c in candidatos if "partial_movie_files" not in c]
    if not candidatos:
        sys.exit("No encuentro EP03Condicionales.mp4. Corre primero:\n"
                 "  manim -r 1080,1920 --fps 30 escena.py EP03Condicionales")
    return max(candidatos, key=os.path.getmtime)


def main():
    if not shutil.which("ffmpeg"):
        sys.exit("Error: ffmpeg no está en el PATH.")
    if not os.path.exists(VOZ):
        sys.exit("No existe voz.mp3. Corre primero:  python voz.py")

    video = buscar_video()
    print(f"Video: {video}\nAudio: {VOZ}")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-i", video, "-i", VOZ,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart", SALIDA,
    ], check=True)
    print(f"\nListo ✔  {SALIDA}")


if __name__ == "__main__":
    main()