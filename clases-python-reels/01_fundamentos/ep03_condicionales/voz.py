# -*- coding: utf-8 -*-
"""
voz.py  ·  @strawberry_bits  ·  #StrawberryCode  ·  EP. 03: Condicionales (if / elif / else)
"""
import argparse
import asyncio
import json
import os
import re
import shutil
import sys
import av

AQUI = os.path.dirname(os.path.abspath(__file__))
TMP = os.path.join(AQUI, "_audio_tmp")
SALIDA_MP3 = os.path.join(AQUI, "voz.mp3")
SALIDA_JSON = os.path.join(AQUI, "tiempos.json")

VOZ_POR_DEFECTO = "es-MX-DaliaNeural"
VELOCIDAD_POR_DEFECTO = "-5%"
TONO_POR_DEFECTO = "+0Hz"
PAUSA_ENTRE_SEGMENTOS = 0.35

SEGMENTOS = [
    {
        "id": "intro",
        "texto": (
            "¿Sabías que tu código también puede tomar decisiones? "
            "Igual que tú cuando ves el cielo: si llueve, llevas paraguas; "
            "si hay sol, te pones tus lentes."
        ),
    },
    {
        "id": "editor",
        "texto": (
            "Eso son los condicionales. En Python los escribimos con if, elif y else. "
            "Mira este ejemplo: la batería vale quince."
        ),
    },
    {
        "id": "evalua",
        "texto": (
            "Primero, if pregunta: ¿la batería es mayor a cincuenta? No. "
            "Entonces elif prueba otra: ¿mayor a veinte? Tampoco."
        ),
    },
    {
        "id": "else",
        "texto": (
            "Como ninguna se cumplió, entra else, el plan B, "
            "e imprime: Conecta tu cargador."
        ),
    },
    {
        "id": "resumen",
        "texto": (
            "Recuerda: if pregunta primero, elif prueba otras opciones, "
            "y else es el plan B. Solo se ejecuta una rama. "
            "Sígueme para más Strawberry Code."
        ),
    },
]

PRONUNCIACION = {
    "if": "íf",
    "elif": "élif",
    "else": "els",
    "python": "Páiton",
    "strawberry code": "Estróberi Cod",
}


def preparar_texto(texto: str) -> str:
    claves = sorted(PRONUNCIACION, key=len, reverse=True)
    patron = re.compile(r"\b(" + "|".join(re.escape(k) for k in claves) + r")\b", re.IGNORECASE)
    return patron.sub(lambda m: PRONUNCIACION[m.group(1).lower()], texto)


def duracion_mp3(ruta: str) -> float:
    with av.open(ruta) as contenedor:
        stream = contenedor.streams.audio[0]
        if stream.duration is not None and stream.time_base is not None:
            return float(stream.duration * stream.time_base)
        if contenedor.duration is not None:
            return float(contenedor.duration / av.time_base)
    return 4.5


async def sintetizar(texto, voz, velocidad, tono, ruta):
    import edge_tts
    await edge_tts.Communicate(texto, voz, rate=velocidad, pitch=tono).save(ruta)


async def listar_voces():
    import edge_tts
    voces = await edge_tts.list_voices()
    for v in sorted(voces, key=lambda x: x["ShortName"]):
        if v["Locale"].lower().startswith("es-"):
            print(f'{v["ShortName"]:<28} {v["Gender"]:<7} {v["Locale"]}')


async def generar(voz, velocidad, tono):
    os.makedirs(TMP, exist_ok=True)
    info = []
    audio_final = bytearray()
    inicio = 0.0

    for i, seg in enumerate(SEGMENTOS, start=1):
        mp3 = os.path.join(TMP, f"seg_{i:02d}.mp3")
        print(f"[{i}/{len(SEGMENTOS)}] {seg['id']}: sintetizando…")
        await sintetizar(preparar_texto(seg["texto"]), voz, velocidad, tono, mp3)

        d = duracion_mp3(mp3) + PAUSA_ENTRE_SEGMENTOS
        info.append({
            "id": seg["id"],
            "texto": seg["texto"],
            "inicio": round(inicio, 3),
            "duracion": round(d, 3),
        })
        inicio += d
        with open(mp3, "rb") as f:
            audio_final.extend(f.read())

    with open(SALIDA_MP3, "wb") as f:
        f.write(audio_final)

    with open(SALIDA_JSON, "w", encoding="utf-8") as f:
        json.dump(
            {"voz": voz, "total": round(inicio, 3), "segmentos": info},
            f,
            ensure_ascii=False,
            indent=2,
        )

    shutil.rmtree(TMP, ignore_errors=True)
    print(f"\nListo ✔  voz.mp3 + tiempos.json  ·  duración total: {inicio:.1f} s")
    if not 38 <= inicio <= 48:
        print("Aviso: fuera del objetivo de 40-45 s. Ajusta --velocidad o el guion.")


def main():
    ap = argparse.ArgumentParser(description="Genera la narración del EP. 03")
    ap.add_argument("--voz", default=VOZ_POR_DEFECTO)
    ap.add_argument("--velocidad", default=VELOCIDAD_POR_DEFECTO, help='ej. "+10%%" o "-5%%"')
    ap.add_argument("--tono", default=TONO_POR_DEFECTO, help='ej. "+2Hz"')
    ap.add_argument("--listar", action="store_true", help="lista voces en español y sale")
    args = ap.parse_args()

    if args.listar:
        asyncio.run(listar_voces())
        return

    try:
        import edge_tts  # noqa: F401
    except ImportError:
        sys.exit("Error: falta edge-tts →  pip install edge-tts")

    asyncio.run(generar(args.voz, args.velocidad, args.tono))


if __name__ == "__main__":
    main()