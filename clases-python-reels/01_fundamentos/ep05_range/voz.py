# -*- coding: utf-8 -*-
"""
voz.py  ·  @strawberry_bits  ·  #StrawberryCode  ·  EP. 05: Cómo usar range()

Genera la narración del episodio con edge-tts (voces neuronales de Microsoft, gratis)
y deja dos archivos junto a este script:

    voz.mp3        -> narración completa (segmentos unidos, con micro-pausas)
    tiempos.json   -> inicio y duración de cada segmento (escena.py lo lee para sincronizar)

Requisitos:
    pip install edge-tts
    ffmpeg y ffprobe en el PATH (ya los necesitas para Manim)

Uso:
    python voz.py                          # voz por defecto (es-MX-DaliaNeural)
    python voz.py --voz es-MX-JorgeNeural  # otra voz
    python voz.py --velocidad +10%         # más rápido (rango típico: -10% a +15%)
    python voz.py --listar                 # lista voces en español
"""
import argparse
import asyncio
import json
import os
import re
import shutil
import subprocess
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(AQUI, "_audio_tmp")
SALIDA_MP3 = os.path.join(AQUI, "voz.mp3")
SALIDA_JSON = os.path.join(AQUI, "tiempos.json")

VOZ_POR_DEFECTO = "es-MX-DaliaNeural"
VELOCIDAD_POR_DEFECTO = "+0%"
TONO_POR_DEFECTO = "+0Hz"
PAUSA_ENTRE_SEGMENTOS = 0.35  # segundos de silencio al final de cada segmento

# ----------------------------------------------------------------------------
# GUION  (~40-48 s). Cada segmento corresponde a una sección de escena.py:
#   0 intro (puesto)  ·  1 range(fin)  ·  2 range(inicio, fin)
#   3 range(inicio, fin, salto)  ·  4 resumen + cierre
# ----------------------------------------------------------------------------
SEGMENTOS = [
    {
        "id": "intro",
        "texto": (
            "Imagina que repartes turnos en tu puesto de malteadas. "
            "Con range en Python armas la fila de turnos sin escribirlos uno por uno."
        ),
    },
    {
        "id": "un_numero",
        "texto": (
            "Con un solo número, como range de tres, empieza en cero "
            "y para antes de tres: cero, uno y dos."
        ),
    },
    {
        "id": "dos_numeros",
        "texto": (
            "Con inicio y fin, como range de uno a cuatro, "
            "atiendes los turnos uno, dos y tres. El cuatro nunca se incluye."
        ),
    },
    {
        "id": "tres_numeros",
        "texto": (
            "Con un tercer número eliges el salto. "
            "Range de cero, seis, dos va de dos en dos: cero, dos y cuatro."
        ),
    },
    {
        "id": "resumen",
        "texto": (
            "Recuerda: empieza en cero por defecto, el final nunca entra, "
            "y el tercer valor es el salto. Sígueme para más Strawberry Code."
        ),
    },
]

# Respelling para que una voz en español lea bien los términos en inglés.
PRONUNCIACION = {
    "range": "réinch",
    "python": "Páiton",
    "strawberry code": "Estróberi Cod",
}


def preparar_texto(texto: str) -> str:
    claves = sorted(PRONUNCIACION, key=len, reverse=True)
    patron = re.compile(r"\b(" + "|".join(re.escape(k) for k in claves) + r")\b", re.IGNORECASE)
    return patron.sub(lambda m: PRONUNCIACION[m.group(1).lower()], texto)


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], check=True)


def duracion(ruta: str) -> float:
    salida = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", ruta],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    return float(salida)


async def sintetizar(texto, voz, velocidad, tono, ruta):
    import edge_tts  # import tardío: así otros scripts pueden importar este módulo sin edge-tts
    await edge_tts.Communicate(texto, voz, rate=velocidad, pitch=tono).save(ruta)


async def listar_voces():
    import edge_tts
    voces = await edge_tts.list_voices()
    for v in sorted(voces, key=lambda x: x["ShortName"]):
        if v["Locale"].lower().startswith("es-"):
            print(f'{v["ShortName"]:<28} {v["Gender"]:<7} {v["Locale"]}')


async def generar(voz, velocidad, tono):
    os.makedirs(TMP, exist_ok=True)
    wavs, info = [], []
    inicio = 0.0

    for i, seg in enumerate(SEGMENTOS, start=1):
        mp3 = os.path.join(TMP, f"seg_{i:02d}.mp3")
        wav = os.path.join(TMP, f"seg_{i:02d}.wav")
        print(f"[{i}/{len(SEGMENTOS)}] {seg['id']}: sintetizando…")
        await sintetizar(preparar_texto(seg["texto"]), voz, velocidad, tono, mp3)

        # Normalizamos formato y añadimos una micro-pausa al final de cada segmento
        ffmpeg("-i", mp3, "-af", f"apad=pad_dur={PAUSA_ENTRE_SEGMENTOS}",
               "-ar", "44100", "-ac", "1", wav)
        d = duracion(wav)
        info.append({"id": seg["id"], "texto": seg["texto"],
                     "inicio": round(inicio, 3), "duracion": round(d, 3)})
        inicio += d
        wavs.append(wav)

    lista = os.path.join(TMP, "lista.txt")
    with open(lista, "w", encoding="utf-8") as f:
        for w in wavs:
            f.write("file '" + w.replace("\\", "/").replace("'", r"'\''") + "'\n")

    # Unión + normalización de volumen (-16 LUFS, estándar para Shorts/Reels)
    ffmpeg("-f", "concat", "-safe", "0", "-i", lista,
           "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
           "-c:a", "libmp3lame", "-b:a", "192k", SALIDA_MP3)

    with open(SALIDA_JSON, "w", encoding="utf-8") as f:
        json.dump({"voz": voz, "total": round(inicio, 3), "segmentos": info},
                  f, ensure_ascii=False, indent=2)

    shutil.rmtree(TMP, ignore_errors=True)
    print(f"\nListo ✔  voz.mp3 + tiempos.json  ·  duración total: {inicio:.1f} s")
    if not 38 <= inicio <= 50:
        print("Aviso: fuera del objetivo de 40-48 s. Ajusta --velocidad o el guion.")


def main():
    ap = argparse.ArgumentParser(description="Genera la narración del EP. 05: Cómo usar range()")
    ap.add_argument("--voz", default=VOZ_POR_DEFECTO)
    ap.add_argument("--velocidad", default=VELOCIDAD_POR_DEFECTO, help='ej. "+10%%" o "-5%%"')
    ap.add_argument("--tono", default=TONO_POR_DEFECTO, help='ej. "+2Hz"')
    ap.add_argument("--listar", action="store_true", help="lista voces en español y sale")
    args = ap.parse_args()

    if args.listar:
        asyncio.run(listar_voces())
        return

    if not (shutil.which("ffmpeg") and shutil.which("ffprobe")):
        sys.exit("Error: no encuentro ffmpeg/ffprobe en el PATH.")
    try:
        import edge_tts  # noqa: F401
    except ImportError:
        sys.exit("Error: falta edge-tts →  pip install edge-tts")

    asyncio.run(generar(args.voz, args.velocidad, args.tono))


if __name__ == "__main__":
    main()

    