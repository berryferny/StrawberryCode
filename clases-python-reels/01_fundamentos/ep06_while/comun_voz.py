# -*- coding: utf-8 -*-
"""
comun_voz.py  ·  @strawberry_bits  ·  #StrawberryCode
Motor compartido de voz y unión de video (edge-tts + ffmpeg/ffprobe). Los voz.py y unir.py de cada
episodio solo definen el guion y llaman a estas funciones.

Requisitos:  pip install edge-tts   ·   ffmpeg y ffprobe en el PATH
"""
import argparse
import asyncio
import glob
import json
import os
import re
import shutil
import subprocess
import sys

VOZ = "es-MX-DaliaNeural"
VELOCIDAD = "-2%"
TONO = "+0Hz"
PAUSA = 0.30          # silencio al final de cada bloque (s)

PRONUNCIACION_BASE = {          # respelling para que la voz lea bien los términos en inglés
    "python": "Páiton",
    "strawberry code": "Estróberi Cod",
}


# ───────────────────────── Utilidades ────────────────────────────────────
def _ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def duracion(ruta):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=noprint_wrappers=1:nokey=1", ruta],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def _preparar(texto, extra):
    mapa = {**PRONUNCIACION_BASE, **(extra or {})}
    claves = sorted(mapa, key=len, reverse=True)
    patron = re.compile(r"\b(" + "|".join(re.escape(k) for k in claves) + r")\b", re.IGNORECASE)
    return patron.sub(lambda m: mapa[m.group(1).lower()], texto)


async def _sintetizar(texto, voz, velocidad, tono, ruta):
    """Guarda el mp3 del bloque y devuelve las marcas de tiempo por palabra (si el servicio las envía)."""
    import edge_tts
    try:
        com = edge_tts.Communicate(texto, voz, rate=velocidad, pitch=tono, boundary="WordBoundary")
    except TypeError:                       # versiones antiguas de edge-tts
        com = edge_tts.Communicate(texto, voz, rate=velocidad, pitch=tono)
    palabras = []
    with open(ruta, "wb") as f:
        async for chunk in com.stream():
            if chunk["type"] == "audio":
                f.write(chunk["data"])
            elif chunk["type"] == "WordBoundary":
                palabras.append({"t": round(chunk["offset"] / 1e7, 3), "d": round(chunk["duration"] / 1e7, 3),
                                 "texto": chunk["text"]})
    return palabras


# ───────────────────────── voz.mp3 + tiempos.json ────────────────────────
async def _generar(carpeta, segmentos, pronunciacion, voz, velocidad, tono, objetivo):
    tmp = os.path.join(carpeta, "_audio_tmp")
    os.makedirs(tmp, exist_ok=True)
    wavs, info, inicio = [], [], 0.0

    for i, seg in enumerate(segmentos, start=1):
        mp3 = os.path.join(tmp, f"seg_{i:02d}.mp3")
        wav = os.path.join(tmp, f"seg_{i:02d}.wav")
        print(f"[{i}/{len(segmentos)}] {seg['id']}: sintetizando…")
        palabras = await _sintetizar(_preparar(seg["texto"], pronunciacion), voz, velocidad, tono, mp3)
        _ffmpeg("-i", mp3, "-af", f"apad=pad_dur={PAUSA}", "-ar", "44100", "-ac", "1", wav)
        d = duracion(wav)                   # duración exacta medida con ffprobe
        info.append({"id": seg["id"], "texto": seg["texto"], "inicio": round(inicio, 3),
                     "duracion": round(d, 3), "fin": round(inicio + d, 3), "palabras": palabras})
        inicio += d
        wavs.append(wav)

    lista = os.path.join(tmp, "lista.txt")
    with open(lista, "w", encoding="utf-8") as f:
        for w in wavs:
            f.write("file '" + w.replace("\\", "/").replace("'", r"'\''") + "'\n")

    salida_mp3 = os.path.join(carpeta, "voz.mp3")
    _ffmpeg("-f", "concat", "-safe", "0", "-i", lista, "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
            "-c:a", "libmp3lame", "-b:a", "192k", salida_mp3)

    with open(os.path.join(carpeta, "tiempos.json"), "w", encoding="utf-8") as f:
        json.dump({"voz": voz, "velocidad": velocidad, "total": round(inicio, 3), "segmentos": info},
                  f, ensure_ascii=False, indent=2)
    shutil.rmtree(tmp, ignore_errors=True)

    print(f"\nListo ✔  voz.mp3 + tiempos.json  ·  {inicio:.1f} s")
    if not objetivo[0] <= inicio <= objetivo[1]:
        print(f"Aviso: fuera del objetivo de {objetivo[0]}-{objetivo[1]} s. Ajusta --velocidad o el guion.")


def generar_cli(carpeta, segmentos, pronunciacion=None, objetivo=(38, 48)):
    ap = argparse.ArgumentParser(description="Genera voz.mp3 y tiempos.json")
    ap.add_argument("--voz", default=VOZ)
    ap.add_argument("--velocidad", default=VELOCIDAD, help='ej. "+10%%" o "-5%%"')
    ap.add_argument("--tono", default=TONO)
    ap.add_argument("--listar", action="store_true", help="lista las voces en español")
    a = ap.parse_args()

    if a.listar:
        import edge_tts

        async def listar():
            for v in sorted(await edge_tts.list_voices(), key=lambda x: x["ShortName"]):
                if v["Locale"].lower().startswith("es-"):
                    print(f'{v["ShortName"]:<28} {v["Gender"]:<7} {v["Locale"]}')
        asyncio.run(listar())
        return
    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        sys.exit("Error: no encuentro ffmpeg/ffprobe en el PATH.")
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        sys.exit("Error: falta edge-tts →  pip install edge-tts")
    asyncio.run(_generar(carpeta, segmentos, pronunciacion, a.voz, a.velocidad, a.tono, objetivo))


# ───────────────────────── Unir video + voz ──────────────────────────────
def unir_cli(carpeta, clase, salida):
    """Une el MP4 de Manim (escena.mp4 / <Clase>.mp4) con voz.mp3 → archivo final."""
    if len(sys.argv) > 1:
        video = sys.argv[1]
    else:
        patrones = [os.path.join(carpeta, "media", "videos", "**", f"{n}.mp4") for n in (clase, "escena")]
        cand = [c for p in patrones for c in glob.glob(p, recursive=True) if "partial_movie_files" not in c]
        if not cand:
            sys.exit(f"No encuentro {clase}.mp4. Corre primero:\n  manim -r 1080,1920 --fps 30 escena.py {clase}")
        video = max(cand, key=os.path.getmtime)
    voz = os.path.join(carpeta, "voz.mp3")
    if not os.path.exists(voz):
        sys.exit("No existe voz.mp3. Corre primero:  python voz.py")
    if not shutil.which("ffmpeg"):
        sys.exit("Error: ffmpeg no está en el PATH.")

    dv, da = duracion(video), duracion(voz)
    print(f"Video: {video}  ({dv:.2f} s)\nVoz:   {voz}  ({da:.2f} s)")
    if da > dv + 0.3:
        print("Aviso: la voz dura más que el video; se recortará al final del video.")

    destino = os.path.join(carpeta, salida)
    # apad + shortest → la salida dura lo que el video; si la voz es más corta se rellena con silencio
    _ffmpeg("-i", video, "-i", voz, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy",
            "-c:a", "aac", "-b:a", "192k", "-af", "apad", "-shortest", "-movflags", "+faststart", destino)
    print(f"\nListo ✔  {destino}  ({duracion(destino):.2f} s)")