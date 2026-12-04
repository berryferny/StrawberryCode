import io
import zipfile
from PIL import Image
import numpy as np

archivo_item = "emhiArt3D_Holiday_Bow_Headphones.vroidcustomitem"

imagenes_unicas = []
firma_inicio = b"\x89PNG\r\n\x1a\n"
firma_fin = b"IEND\xaeB`\x82"

with zipfile.ZipFile(archivo_item, "r") as z:
    for nombre in z.namelist():
        if nombre.endswith((".transferable", ".basetransferable")):
            datos = z.read(nombre)
            pos = 0
            while True:
                inicio = datos.find(firma_inicio, pos)
                if inicio == -1:
                    break
                fin = datos.find(firma_fin, inicio)
                if fin == -1:
                    break
                fin += len(firma_fin)
                img = Image.open(io.BytesIO(datos[inicio:fin])).convert("RGBA")
                arr_check = np.array(img)
                # Solo guardar si los píxeles no son idénticos a una ya guardada
                if not any(np.array_equal(arr_check, prev) for prev in imagenes_unicas):
                    imagenes_unicas.append(arr_check)
                pos = fin

ROSA_PASTEL = np.array([253, 164, 175], dtype=np.float32)     # #FDA4AF
MENTA_PASTEL = np.array([134, 239, 172], dtype=np.float32)    # #86EFAC
LAVANDA_PASTEL = np.array([233, 213, 255], dtype=np.float32)  # #E9D5FF

for idx, arr_orig in enumerate(imagenes_unicas, start=1):
    arr = arr_orig.astype(np.float32)
    r, g, b, a = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2], arr[:, :, 3]
    visible = a > 10

    lum = np.clip(arr[:, :, :3].max(axis=2, keepdims=True) / 210.0, 0.55, 1.15)

    es_rojo = visible & (r > g * 1.35) & (r > b * 1.35) & (r > 60)
    es_verde = visible & (g > r * 1.20) & (g > b * 1.15) & (g > 50)
    es_dorado = visible & (r > 140) & (g > 110) & (b < r * 0.65) & (~es_rojo)

    arr[es_rojo, :3] = ROSA_PASTEL * lum[es_rojo]
    arr[es_verde, :3] = MENTA_PASTEL * lum[es_verde]
    arr[es_dorado, :3] = LAVANDA_PASTEL * lum[es_dorado]

    salida = f"audifonos_pastel_{idx}.png"
    Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA").save(salida)
    print(f"¡Listo! Se guardó {salida}")