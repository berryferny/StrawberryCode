import os
from PIL import Image
import numpy as np

# 1. Detectar automáticamente cuál guía dejaste en la carpeta
archivo_guia = "guide_2.png" if os.path.exists("guide_2.png") else "guide.png"
tenis = Image.open(archivo_guia).convert("RGBA")
icono_fresa = Image.open("fresa_icon.png").convert("RGBA")

w, h = tenis.size
arr = np.array(tenis, dtype=np.float32)
alpha = arr[:, :, 3]
visible = alpha > 10

# Calcular el sombreado 3D original para conservar costuras y pliegues
sombra = np.clip(arr[:, :, :3].mean(axis=2, keepdims=True) / 242.0, 0.45, 1.0)

rosa_pastel = np.array([253, 164, 175], dtype=np.float32)     # #FDA4AF
lavanda_pastel = np.array([233, 213, 255], dtype=np.float32)  # #E9D5FF

y_idx, x_idx = np.indices((h, w))

# Zonas del mapa UV del tenis
es_arriba = visible & (y_idx < int(h * 0.09))
es_suela = visible & (y_idx >= int(h * 0.09)) & (y_idx < int(h * 0.34))
es_plantilla = visible & (y_idx >= int(h * 0.34)) & (y_idx < int(h * 0.51)) & (x_idx > int(w * 0.30)) & (x_idx < int(w * 0.70))
es_agujetas = visible & (y_idx >= int(h * 0.55)) & (y_idx < int(h * 0.83)) & (x_idx > int(w * 0.41)) & (x_idx < int(w * 0.59))

# 2. Aplicar colores pastel manteniendo las sombras originales
arr[es_suela | es_agujetas | es_arriba, :3] = rosa_pastel * sombra[es_suela | es_agujetas | es_arriba]
arr[es_plantilla, :3] = lavanda_pastel * sombra[es_plantilla]

resultado = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

# 3. Quitar fondo negro de la fresita conservando el contorno café
f_arr = np.array(icono_fresa)
es_negro = (f_arr[:, :, 0] < 10) & (f_arr[:, :, 1] < 10) & (f_arr[:, :, 2] < 10)
f_arr[:, :, 3][es_negro] = 0
icono_fresa = Image.fromarray(f_arr, "RGBA")
if icono_fresa.getbbox():
    icono_fresa = icono_fresa.crop(icono_fresa.getbbox())

# 4. Escalar y orientar las fresitas en los dos costados
tam_fresa = int(w * 0.115)
alto_fresa = int(tam_fresa * (icono_fresa.height / icono_fresa.width))
fresa_base = icono_fresa.resize((tam_fresa, alto_fresa), Image.Resampling.LANCZOS)

fresa_izq = fresa_base.rotate(-32, expand=True, resample=Image.Resampling.BICUBIC)
pos_izq = (int(w * 0.22) - fresa_izq.width // 2, int(h * 0.53) - fresa_izq.height // 2)

fresa_der = fresa_base.rotate(32, expand=True, resample=Image.Resampling.BICUBIC)
pos_der = (int(w * 0.78) - fresa_der.width // 2, int(h * 0.53) - fresa_der.height // 2)

resultado.paste(fresa_izq, pos_izq, fresa_izq)
resultado.paste(fresa_der, pos_der, fresa_der)

# 5. Guardar textura final
resultado.save("tenis_final.png")
print(f"¡Listo! Se creó tenis_final.png usando {archivo_guia}")