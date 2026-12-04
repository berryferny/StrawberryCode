from PIL import Image, ImageDraw
import numpy as np

# 1. Cargar tu fresita para estamparla en los audífonos
icono_fresa = Image.open("fresa_icon.png").convert("RGBA")
f_arr = np.array(icono_fresa)
es_negro = (f_arr[:, :, 0] < 10) & (f_arr[:, :, 1] < 10) & (f_arr[:, :, 2] < 10)
f_arr[:, :, 3][es_negro] = 0
icono_fresa = Image.fromarray(f_arr, "RGBA")
if icono_fresa.getbbox():
    icono_fresa = icono_fresa.crop(icono_fresa.getbbox())

# 2. Textura de Audífonos Verde Menta (#86EFAC) con brillo anime y fresita
tam = 512
y_idx, x_idx = np.indices((tam, tam))
gradiente = (y_idx / tam)[:, :, None]

menta_claro = np.array([167, 243, 208], dtype=np.float32)  # Brillo superior
menta_base = np.array([134, 239, 172], dtype=np.float32)   # #86EFAC
menta_sombra = np.array([74, 222, 128], dtype=np.float32)  # Sombra almohadilla

aud_rgb = menta_base * (1 - gradiente * 0.35) + menta_sombra * (gradiente * 0.35)
# Franja de brillo estilo anime en la parte superior
brillo_mask = (y_idx > int(tam * 0.14)) & (y_idx < int(tam * 0.22))
aud_rgb[brillo_mask] = menta_claro

aud_rgba = np.dstack([aud_rgb, np.full((tam, tam, 1), 255)]).astype(np.uint8)
textura_audifonos = Image.fromarray(aud_rgba, "RGBA")

# Pegar la fresita centrada para las copas laterales
ancho_f = int(tam * 0.34)
alto_f = int(ancho_f * (icono_fresa.height / icono_fresa.width))
fresa_aud = icono_fresa.resize((ancho_f, alto_f), Image.Resampling.LANCZOS)
textura_audifonos.paste(fresa_aud, ((tam - ancho_f) // 2, (tam - alto_f) // 2), fresa_aud)
textura_audifonos.save("textura_audifonos.png")

# 3. Textura de Broches Pastel (Rosa #FDA4AF + Lavanda #E9D5FF con brillo blanco)
b_tam = 256
broche = Image.new("RGBA", (b_tam, b_tam), (253, 164, 175, 255))
draw = ImageDraw.Draw(broche)
# Mitad inferior en lavanda y línea blanca de brillo en medio
draw.rectangle([0, b_tam // 2, b_tam, b_tam], fill=(233, 213, 255, 255))
draw.rectangle([0, int(b_tam * 0.22), b_tam, int(b_tam * 0.30)], fill=(255, 255, 255, 190))
broche.save("textura_broches.png")

print("¡Listo! Se crearon textura_audifonos.png y textura_broches.png")