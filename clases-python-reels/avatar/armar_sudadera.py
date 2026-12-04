from PIL import Image
import numpy as np

# 1. Cargar los 3 archivos
plantilla = Image.open("plantilla_hoodie.png").convert("RGBA")
icono_fresa = Image.open("fresa_icon.png").convert("RGBA")
texto_img = Image.open("texto_strawberry.png").convert("RGBA")

w, h = plantilla.size
arr = np.array(plantilla)

# 2. Pintar las dos mangas superiores en lavanda (#E9D5FF)
lavanda = np.array([233, 213, 255], dtype=np.uint8)
x_izq, x_der = int(w * 0.34), int(w * 0.66)
y_mangas = int(h * 0.51)

arr[:y_mangas, :x_izq, :3][arr[:y_mangas, :x_izq, 3] > 10] = lavanda
arr[:y_mangas, x_der:, :3][arr[:y_mangas, x_der:, 3] > 10] = lavanda
resultado = Image.fromarray(arr, "RGBA")

# 3. Quitar fondo negro puro de la fresa
f_arr = np.array(icono_fresa)
es_negro = (f_arr[:, :, 0] < 10) & (f_arr[:, :, 1] < 10) & (f_arr[:, :, 2] < 10)
f_arr[:, :, 3][es_negro] = 0
icono_fresa = Image.fromarray(f_arr, "RGBA")
if icono_fresa.getbbox():
    icono_fresa = icono_fresa.crop(icono_fresa.getbbox())

# 4. Quitar fondo rosa conservando el borde blanco grueso (diff < 35)
t_arr = np.array(texto_img)
fondo_rgb = t_arr[0, 0, :3].astype(int)
diff = np.abs(t_arr[:, :, :3].astype(int) - fondo_rgb).sum(axis=2)
t_arr[:, :, 3][diff < 35] = 0
texto_img = Image.fromarray(t_arr, "RGBA")
if texto_img.getbbox():
    texto_img = texto_img.crop(texto_img.getbbox())

# 5. Subir el logo justo debajo del cuello (Y = 0.60) y compactar la fresa (0.10)
centro_pecho_x = int(w * 0.50)
pecho_top_y = int(h * 0.60)

ancho_fresa = int(w * 0.10)
alto_fresa = int(ancho_fresa * (icono_fresa.height / icono_fresa.width))
fresa_final = icono_fresa.resize((ancho_fresa, alto_fresa), Image.Resampling.LANCZOS)

ancho_texto = int(w * 0.23)
alto_texto = int(ancho_texto * (texto_img.height / texto_img.width))
texto_final = texto_img.resize((ancho_texto, alto_texto), Image.Resampling.LANCZOS)

resultado.paste(fresa_final, (centro_pecho_x - ancho_fresa // 2, pecho_top_y), fresa_final)
resultado.paste(texto_final, (centro_pecho_x - ancho_texto // 2, pecho_top_y + alto_fresa), texto_final)
alto_texto = int(ancho_texto * (texto_img.height / texto_img.width))
texto_final = texto_img.resize((ancho_texto, alto_texto), Image.Resampling.LANCZOS)

resultado.paste(fresa_final, (centro_pecho_x - ancho_fresa // 2, pecho_top_y), fresa_final)
resultado.paste(texto_final, (centro_pecho_x - ancho_texto // 2, pecho_top_y + alto_fresa + int(h * 0.002)), texto_final)

# 6. Guardar la textura final
resultado.save("sudadera_final2.png")
print("¡Listo! Revisa la nueva sudadera_final2.png")