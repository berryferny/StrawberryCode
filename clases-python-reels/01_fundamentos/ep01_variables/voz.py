import asyncio
from pathlib import Path
import edge_tts

TEXTO = (
    "¿Qué es una variable en Páiton? Imagínala como una caja con etiqueta "
    "donde guardas un dato. Creamos la caja nombre y guardamos Valeria. "
    "Luego nivel con el número uno. Y si quieres actualizarla, guardas un valor nuevo."
)


def preparar_texto(texto: str) -> str:
    return " ".join(texto.split())


async def generar_audio(
    texto: str = TEXTO,
    salida_mp3: str = "narracion.mp3",
    voz_nombre: str = "es-MX-DaliaNeural",
    velocidad: str = "-5%",
) -> Path:
    destino = Path(__file__).resolve().parent / salida_mp3
    comunicador = edge_tts.Communicate(
        preparar_texto(texto),
        voice=voz_nombre,
        rate=velocidad,
    )
    await comunicador.save(str(destino))
    print(f"Listo, guardé el audio en: {destino}")
    return destino


if __name__ == "__main__":
    asyncio.run(generar_audio())