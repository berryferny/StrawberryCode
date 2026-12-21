# -*- coding: utf-8 -*-
"""
voz.py  ·  @strawberry_bits  ·  #StrawberryCode  ·  EP. 04: El ciclo for en Python

Genera:
    - voz.mp3
    - tiempos.json
"""
import asyncio
import json
import os
import tempfile
import av
import edge_tts

AQUI = os.path.dirname(os.path.abspath(__file__))
VOZ = "es-MX-DaliaNeural"
VELOCIDAD = "-2%"

SEGMENTOS = [
    (
        "intro",
        "Imagina preparar tres malteadas una por una a mano. "
        "Con un ciclo for en páiton repites el mismo paso por cada elemento de una lista."
    ),
    (
        "editor",
        "Aquí tenemos la lista sabores con fresa, mango y uva, "
        "y un ciclo for que recorre cada sabor."
    ),
    (
        "vueltas",
        "Primera vuelta, sabor vale fresa y se imprime Preparando fresa. "
        "Segunda vuelta, mango, y se imprime Preparando mango. "
        "Tercera vuelta, uva, y se imprime Preparando uva."
    ),
    (
        "resultado",
        "En tres vueltas con dos líneas de código quedó listo todo el recorrido."
    ),
    (
        "resumen",
        "Recuerda: for recorre una lista, la sangría marca lo que se repite "
        "en cada vuelta, y range de tres cuenta cero, uno y dos. "
        "Sígueme para más en Strawberry Code."
    ),
]


def _duracion_mp3(ruta_mp3):
    with av.open(ruta_mp3) as contenedor:
        if contenedor.duration is not None:
            return float(contenedor.duration / av.time_base)
        stream = next((s for s in contenedor.streams if s.type == "audio"), None)
        if stream and stream.duration is not None and stream.time_base is not None:
            return float(stream.duration * stream.time_base)
    return 5.0


async def _sintetizar_segmento(texto, ruta_salida):
    comunicador = edge_tts.Communicate(texto, voice=VOZ, rate=VELOCIDAD)
    await comunicador.save(ruta_salida)


def _concatenar_mp3(rutas_partes, ruta_final):
    salida = av.open(ruta_final, mode="w")
    out_stream = None
    pts_actual = 0

    for ruta in rutas_partes:
        with av.open(ruta, mode="r") as entrada:
            in_stream = next((s for s in entrada.streams if s.type == "audio"), None)
            if in_stream is None:
                continue
            if out_stream is None:
                out_stream = salida.add_stream("mp3", rate=in_stream.rate or 24000)
                if in_stream.layout:
                    out_stream.layout = in_stream.layout
            for frame in entrada.decode(in_stream):
                frame.pts = pts_actual
                pts_actual += frame.samples
                for packet in out_stream.encode(frame):
                    salida.mux(packet)

    if out_stream is not None:
        for packet in out_stream.encode(None):
            salida.mux(packet)

    salida.close()


async def main():
    partes_tmp = []
    datos_segmentos = []
    inicio_acum = 0.0

    with tempfile.TemporaryDirectory() as tmpdir:
        for idx, (nombre, texto) in enumerate(SEGMENTOS):
            ruta_parte = os.path.join(tmpdir, f"seg_{idx:02d}_{nombre}.mp3")
            await _sintetizar_segmento(texto, ruta_parte)
            dur = _duracion_mp3(ruta_parte)
            partes_tmp.append(ruta_parte)
            datos_segmentos.append({
                "indice": idx,
                "nombre": nombre,
                "inicio": round(inicio_acum, 4),
                "duracion": round(dur, 4),
                "fin": round(inicio_acum + dur, 4),
                "texto": texto,
            })
            inicio_acum += dur

        ruta_voz = os.path.join(AQUI, "voz.mp3")
        _concatenar_mp3(partes_tmp, ruta_voz)

    ruta_tiempos = os.path.join(AQUI, "tiempos.json")
    payload = {
        "voz": VOZ,
        "velocidad": VELOCIDAD,
        "duracion_total": round(inicio_acum, 4),
        "segmentos": datos_segmentos,
    }
    with open(ruta_tiempos, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(f"Listo -> {ruta_voz} y {ruta_tiempos} ({inicio_acum:.2f}s)")


if __name__ == "__main__":
    asyncio.run(main())