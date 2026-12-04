import asyncio
import json
from pathlib import Path
import av
import edge_tts

BLOQUES = [
    (
        "intro_cajas",
        "¿Cuáles son los tipos de datos básicos en Páiton? "
        "Imagina que guardas comida en una caja, y ropa en otra distinta; cada cosa va en su propio espacio.",
    ),
    (
        "str",
        "En Páiton pasa igual: clasifica cada dato según lo que es. "
        "Primero, estring: texto siempre entre comillas, como Valeria.",
    ),
    (
        "int",
        "Segundo, int: números enteros sin punto decimal, como veintiuno.",
    ),
    (
        "float",
        "Tercero, flóut: números con punto decimal, como nueve punto ocho.",
    ),
    (
        "bool",
        "Y cuarto, bul: valores lógicos que solo pueden ser verdadero o falso.",
    ),
    (
        "type",
        "Si alguna vez dudas qué tipo tiene un dato, usa la función táip y Páiton te lo dirá al instante.",
    ),
]


def duracion_mp3_real(ruta: Path) -> float:
    with av.open(str(ruta)) as contenedor:
        stream = contenedor.streams.audio[0]
        if stream.duration is not None and stream.time_base is not None:
            return float(stream.duration * stream.time_base)
        if contenedor.duration is not None:
            return float(contenedor.duration / av.time_base)
    return 4.5


async def generar_audio_y_tiempos(
    salida_mp3: str = "narracion.mp3",
    salida_json: str = "tiempos.json",
    voz_nombre: str = "es-MX-DaliaNeural",
    velocidad: str = "-5%",
):
    carpeta = Path(__file__).resolve().parent
    destino_mp3 = carpeta / salida_mp3
    destino_json = carpeta / salida_json

    tiempos = {}
    audio_final = bytearray()

    for clave, texto in BLOQUES:
        temp_mp3 = carpeta / f"_temp_{clave}.mp3"
        comunicador = edge_tts.Communicate(
            " ".join(texto.split()),
            voice=voz_nombre,
            rate=velocidad,
        )
        await comunicador.save(str(temp_mp3))

        duracion = duracion_mp3_real(temp_mp3)
        tiempos[clave] = round(duracion, 3)

        audio_final.extend(temp_mp3.read_bytes())
        temp_mp3.unlink(missing_ok=True)

    destino_mp3.write_bytes(audio_final)
    destino_json.write_text(json.dumps(tiempos, indent=2), encoding="utf-8")
    print(f"Audio guardado en: {destino_mp3}")
    print(f"Tiempos exactos: {tiempos}")
    print(f"Duración total: {round(sum(tiempos.values()), 2)}s")


if __name__ == "__main__":
    asyncio.run(generar_audio_y_tiempos())