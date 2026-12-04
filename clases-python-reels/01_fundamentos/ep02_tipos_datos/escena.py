import json
from pathlib import Path
from manim import *

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9.0
config.frame_height = 16.0
config.background_color = "#0E101A"

ROSA_FRESA = "#FDA4AF"
MENTA_PASTEL = "#86EFAC"
LAVANDA_SUAVE = "#E9D5FF"
DURAZNO_SUAVE = "#FDE68A"
FONDO_NOCHE = "#0E101A"
FONDO_TARJETA = "#161929"

FONT_TITULO = "Plus Jakarta Sans"
FONT_CODIGO = "JetBrains Mono"


def cargar_tiempos() -> dict:
    ruta = Path(__file__).resolve().parent / "tiempos.json"
    if ruta.exists():
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        # Verificamos que sean los tiempos largos (~33s) y no un archivo viejo
        if sum(datos.values()) > 25:
            return datos
    return {
        "intro_cajas": 7.5,
        "str": 6.8,
        "int": 4.4,
        "float": 4.6,
        "bool": 4.7,
        "type": 5.8,
    }


def crear_fresita_discreta(escala: float = 0.34) -> VGroup:
    cuerpo = Ellipse(
        width=0.95,
        height=1.1,
        color=ROSA_FRESA,
        fill_color=ROSA_FRESA,
        fill_opacity=0.95,
        stroke_width=2.5,
    ).scale(0.55)
    hoja_izq = (
        Ellipse(
            width=0.45,
            height=0.18,
            color=MENTA_PASTEL,
            fill_color=MENTA_PASTEL,
            fill_opacity=0.95,
            stroke_width=2,
        )
        .rotate(25 * DEGREES)
        .next_to(cuerpo, UP, buff=-0.04)
        .shift(LEFT * 0.14)
    )
    hoja_der = (
        Ellipse(
            width=0.45,
            height=0.18,
            color=MENTA_PASTEL,
            fill_color=MENTA_PASTEL,
            fill_opacity=0.95,
            stroke_width=2,
        )
        .rotate(-25 * DEGREES)
        .next_to(cuerpo, UP, buff=-0.04)
        .shift(RIGHT * 0.14)
    )
    semillas = VGroup(
        Dot(radius=0.025, color=FONDO_NOCHE).shift(LEFT * 0.08 + UP * 0.03),
        Dot(radius=0.025, color=FONDO_NOCHE).shift(RIGHT * 0.09 + UP * 0.02),
        Dot(radius=0.025, color=FONDO_NOCHE).shift(DOWN * 0.08),
    )
    return VGroup(cuerpo, hoja_izq, hoja_der, semillas).scale(escala)


def crear_icono_comida() -> VGroup:
    base = Polygon(
        [-0.44, 0.0, 0],
        [0.44, 0.0, 0],
        [0.32, -0.55, 0],
        [-0.32, -0.55, 0],
        color=DURAZNO_SUAVE,
        fill_color=DURAZNO_SUAVE,
        fill_opacity=0.92,
        stroke_width=2.2,
    )
    betun = Ellipse(
        width=1.1,
        height=0.56,
        color=ROSA_FRESA,
        fill_color=ROSA_FRESA,
        fill_opacity=0.96,
        stroke_width=2.2,
    ).shift(UP * 0.14)
    cereza = Dot(radius=0.12, color="#FB7185").shift(UP * 0.45)
    return VGroup(base, betun, cereza)


def crear_icono_ropa() -> VGroup:
    torso = RoundedRectangle(
        corner_radius=0.14,
        width=0.84,
        height=0.98,
        color=LAVANDA_SUAVE,
        fill_color=LAVANDA_SUAVE,
        fill_opacity=0.94,
        stroke_width=2.2,
    )
    manga_izq = (
        RoundedRectangle(
            corner_radius=0.08,
            width=0.38,
            height=0.32,
            color=LAVANDA_SUAVE,
            fill_color=LAVANDA_SUAVE,
            fill_opacity=0.94,
            stroke_width=2.2,
        )
        .rotate(30 * DEGREES)
        .move_to(torso.get_corner(UL) + LEFT * 0.13 + DOWN * 0.18)
    )
    manga_der = (
        RoundedRectangle(
            corner_radius=0.08,
            width=0.38,
            height=0.32,
            color=LAVANDA_SUAVE,
            fill_color=LAVANDA_SUAVE,
            fill_opacity=0.94,
            stroke_width=2.2,
        )
        .rotate(-30 * DEGREES)
        .move_to(torso.get_corner(UR) + RIGHT * 0.13 + DOWN * 0.18)
    )
    cuello = Circle(
        radius=0.17,
        color=FONDO_TARJETA,
        fill_color=FONDO_TARJETA,
        fill_opacity=1.0,
        stroke_width=0,
    ).move_to(torso.get_top())
    corazon = Dot(radius=0.08, color=ROSA_FRESA).move_to(torso.get_center() + DOWN * 0.05)
    return VGroup(manga_izq, manga_der, torso, cuello, corazon)


def crear_caja_abierta(color_borde: str) -> VGroup:
    cuerpo = RoundedRectangle(
        corner_radius=0.22,
        width=3.35,
        height=2.35,
        color=color_borde,
        fill_color=FONDO_TARJETA,
        fill_opacity=0.95,
        stroke_width=3.2,
    )
    solapa_izq = Polygon(
        [-1.67, 1.17, 0],
        [-0.10, 1.17, 0],
        [-0.45, 1.62, 0],
        [-1.95, 1.62, 0],
        color=color_borde,
        fill_color=color_borde,
        fill_opacity=0.28,
        stroke_width=2.6,
    )
    solapa_der = Polygon(
        [1.67, 1.17, 0],
        [0.10, 1.17, 0],
        [0.45, 1.62, 0],
        [1.95, 1.62, 0],
        color=color_borde,
        fill_color=color_borde,
        fill_opacity=0.28,
        stroke_width=2.6,
    )
    return VGroup(solapa_izq, solapa_der, cuerpo)


def crear_tarjeta_tipo(etiqueta: str, subtitulo: str, color_acento: str) -> VGroup:
    caja = RoundedRectangle(
        corner_radius=0.22,
        width=3.65,
        height=2.15,
        color=color_acento,
        fill_color=FONDO_TARJETA,
        fill_opacity=0.92,
        stroke_width=2.6,
    )
    header = (
        RoundedRectangle(
            corner_radius=0.12,
            width=3.65,
            height=0.54,
            color=color_acento,
            fill_color=color_acento,
            fill_opacity=0.24,
            stroke_width=0,
        )
        .align_to(caja, UP)
    )
    etiq_txt = Text(etiqueta, font=FONT_CODIGO, font_size=25, color="#F8FAFC", weight=BOLD).move_to(header)
    sub_txt = Text(subtitulo, font=FONT_TITULO, font_size=19, color=color_acento, weight=BOLD).align_to(caja, DOWN).shift(UP * 0.18)
    return VGroup(caja, header, etiq_txt, sub_txt)


class Escena(Scene):
    def construct(self):
        tiempos = cargar_tiempos()
        self.add_sound("narracion.mp3")

        # 1. Fondo nocturno con cuadrícula y halos suaves
        grid = NumberPlane(
            x_range=[-5, 5, 0.75],
            y_range=[-9, 9, 0.75],
            background_line_style={
                "stroke_color": "#1E2235",
                "stroke_width": 1.2,
                "stroke_opacity": 0.45,
            },
            axis_config={"stroke_opacity": 0},
        )
        halo_fresa = Circle(radius=3.5, stroke_width=0, fill_color=ROSA_FRESA, fill_opacity=0.09).move_to(
            UP * 4.0 + RIGHT * 1.6
        )
        halo_menta = Circle(radius=3.3, stroke_width=0, fill_color=MENTA_PASTEL, fill_opacity=0.07).move_to(
            DOWN * 3.6 + LEFT * 1.8
        )
        halo_lavanda = Circle(radius=3.0, stroke_width=0, fill_color=LAVANDA_SUAVE, fill_opacity=0.07).move_to(DOWN * 1.0)
        self.add(grid, halo_fresa, halo_menta, halo_lavanda)

        # 2. Encabezado de marca + título
        fresa_top = crear_fresita_discreta(0.32)
        canal = Text("@strawberry_bits", font=FONT_CODIGO, font_size=24, color=ROSA_FRESA, weight=BOLD)
        barra_canal = VGroup(fresa_top, canal).arrange(RIGHT, buff=0.14).to_edge(UP, buff=0.78)

        pill = RoundedRectangle(
            corner_radius=0.28,
            width=5.1,
            height=0.56,
            color=LAVANDA_SUAVE,
            fill_color=FONDO_TARJETA,
            fill_opacity=0.92,
            stroke_width=1.8,
        )
        pill_txt = Text("BERRYBITS.PY  •  EP. 02", font=FONT_CODIGO, font_size=19, color=LAVANDA_SUAVE, weight=BOLD).move_to(pill)

        t1 = Text("Tipos de datos", font=FONT_TITULO, font_size=48, color="#F8FAFC", weight=BOLD)
        t2 = Text("en PYTHON", font=FONT_TITULO, font_size=62, color=ROSA_FRESA, weight=BOLD)
        VGroup(VGroup(pill, pill_txt), t1, t2).arrange(DOWN, buff=0.20).next_to(barra_canal, DOWN, buff=0.38)

        # --- BLOQUE 1: CAJAS CON DIBUJOS ENTRANDO ADENTRO ---
        caja_izq = crear_caja_abierta(ROSA_FRESA).move_to(LEFT * 2.05 + DOWN * 0.85)
        caja_der = crear_caja_abierta(LAVANDA_SUAVE).move_to(RIGHT * 2.05 + DOWN * 0.85)

        dibujo_comida = crear_icono_comida().scale(1.45).move_to(caja_izq[2].get_center())
        dibujo_ropa = crear_icono_ropa().scale(1.45).move_to(caja_der[2].get_center())

        grupo_analogia = VGroup(caja_izq, caja_der, dibujo_comida, dibujo_ropa)

        t_b1 = tiempos["intro_cajas"]
        self.play(
            FadeIn(barra_canal, shift=DOWN * 0.15),
            FadeIn(pill, pill_txt, shift=DOWN * 0.2),
            FadeIn(t1, shift=UP * 0.15),
            FadeIn(t2, scale=0.92),
            run_time=0.80,
        )
        # Espera mientras hace la pregunta inicial "¿Cuáles son los tipos de datos básicos en Python?"
        self.wait(max(0.2, t_b1 * 0.36 - 0.80))

        # Aparecen cajas y cae el dibujo de comida
        self.play(
            FadeIn(caja_izq, scale=0.90),
            FadeIn(caja_der, scale=0.90),
            run_time=0.45,
        )
        self.play(
            FadeIn(dibujo_comida, shift=DOWN * 1.1, scale=0.85),
            Flash(caja_izq[2], color=ROSA_FRESA, line_length=0.25),
            run_time=0.65,
        )
        self.wait(max(0.2, t_b1 * 0.28 - 1.10))

        # Cae el dibujo de ropa en la derecha
        self.play(
            FadeIn(dibujo_ropa, shift=DOWN * 1.1, scale=0.85),
            Flash(caja_der[2], color=LAVANDA_SUAVE, line_length=0.25),
            run_time=0.65,
        )
        self.wait(max(0.2, t_b1 * 0.36 - 0.65))

        # --- PREPARAR EDITOR Y 4 TARJETAS ---
        editor_bg = RoundedRectangle(
            corner_radius=0.26,
            width=7.8,
            height=3.65,
            color=LAVANDA_SUAVE,
            fill_color=FONDO_TARJETA,
            fill_opacity=0.95,
            stroke_width=2.2,
        ).move_to(UP * 2.15)

        puntos = (
            VGroup(
                Dot(color=ROSA_FRESA, radius=0.09),
                Dot(color=LAVANDA_SUAVE, radius=0.09),
                Dot(color=MENTA_PASTEL, radius=0.09),
            )
            .arrange(RIGHT, buff=0.14)
            .align_to(editor_bg, UL)
            .shift(RIGHT * 0.35 + DOWN * 0.30)
        )
        archivo_lbl = Text("tipos_datos.py", font=FONT_CODIGO, font_size=21, color="#CBD5E1").next_to(puntos, RIGHT, buff=0.32)

        def linea_codigo(num: str, var: str, val: str, val_color: str):
            n_txt = Text(num, font=FONT_CODIGO, font_size=29, color="#64748B")
            v_txt = Text(f"{var} = ", font=FONT_CODIGO, font_size=29, color="#F8FAFC", weight=BOLD)
            d_txt = Text(val, font=FONT_CODIGO, font_size=29, color=val_color, weight=BOLD)
            return VGroup(n_txt, v_txt, d_txt).arrange(RIGHT, buff=0.18)

        l1 = linea_codigo("1", "nombre", '"Valeria"', ROSA_FRESA)
        l2 = linea_codigo("2", "edad", "21", LAVANDA_SUAVE)
        l3 = linea_codigo("3", "promedio", "9.8", MENTA_PASTEL)
        l4 = linea_codigo("4", "activo", "True", DURAZNO_SUAVE)

        lineas = VGroup(l1, l2, l3, l4).arrange(DOWN, aligned_edge=LEFT, buff=0.26).move_to(editor_bg.get_center() + DOWN * 0.22)

        # Helper para centrar la barra de resaltado exactamente en X con el editor
        def pos_resaltado(linea_obj):
            return [editor_bg.get_center()[0], linea_obj.get_center()[1], 0]

        resaltado_linea = RoundedRectangle(
            corner_radius=0.12,
            width=7.1,
            height=0.50,
            color=ROSA_FRESA,
            fill_color=ROSA_FRESA,
            fill_opacity=0.15,
            stroke_width=1.6,
        ).move_to(pos_resaltado(l1))

        editor = VGroup(editor_bg, puntos, archivo_lbl, resaltado_linea, lineas)
        sec_titulo = Text("4 TIPOS BÁSICOS", font=FONT_TITULO, font_size=22, color=LAVANDA_SUAVE, weight=BOLD).move_to(DOWN * 0.10)

        card_str = crear_tarjeta_tipo("str", "Texto con comillas", ROSA_FRESA).move_to(LEFT * 2.0 + DOWN * 1.55)
        card_int = crear_tarjeta_tipo("int", "Número entero", LAVANDA_SUAVE).move_to(RIGHT * 2.0 + DOWN * 1.55)
        card_float = crear_tarjeta_tipo("float", "Número decimal", MENTA_PASTEL).move_to(LEFT * 2.0 + DOWN * 3.95)
        card_bool = crear_tarjeta_tipo("bool", "Verdadero / Falso", DURAZNO_SUAVE).move_to(RIGHT * 2.0 + DOWN * 3.95)

        val1_orig = Text('"Valeria"', font=FONT_CODIGO, font_size=31, color=ROSA_FRESA, weight=BOLD).move_to(l1[-1].get_center())
        val1_dest = Text('"Valeria"', font=FONT_CODIGO, font_size=34, color=ROSA_FRESA, weight=BOLD).move_to(
            card_str[0].get_center() + DOWN * 0.04
        )

        val2_orig = Text("21", font=FONT_CODIGO, font_size=31, color=LAVANDA_SUAVE, weight=BOLD).move_to(l2[-1].get_center())
        val2_dest = Text("21", font=FONT_CODIGO, font_size=42, color=LAVANDA_SUAVE, weight=BOLD).move_to(
            card_int[0].get_center() + DOWN * 0.04
        )

        val3_orig = Text("9.8", font=FONT_CODIGO, font_size=31, color=MENTA_PASTEL, weight=BOLD).move_to(l3[-1].get_center())
        val3_dest = Text("9.8", font=FONT_CODIGO, font_size=42, color=MENTA_PASTEL, weight=BOLD).move_to(
            card_float[0].get_center() + DOWN * 0.04
        )

        val4_orig = Text("True", font=FONT_CODIGO, font_size=31, color=DURAZNO_SUAVE, weight=BOLD).move_to(l4[-1].get_center())
        val4_dest = Text("True", font=FONT_CODIGO, font_size=38, color=DURAZNO_SUAVE, weight=BOLD).move_to(
            card_bool[0].get_center() + DOWN * 0.04
        )

        # --- BLOQUE 2: TRANSICIÓN AL EDITOR + str ---
        t_b2 = tiempos["str"]
        self.play(
            FadeOut(grupo_analogia, shift=DOWN * 0.25),
            FadeIn(editor, shift=UP * 0.25),
            FadeIn(sec_titulo),
            run_time=0.65,
        )
        self.wait(max(0.2, t_b2 * 0.45 - 0.65))
        self.play(FadeIn(card_str, scale=0.92), run_time=0.45)
        self.play(
            TransformFromCopy(val1_orig, val1_dest),
            Flash(card_str[0], color=ROSA_FRESA, line_length=0.22),
            run_time=0.65,
        )
        self.wait(max(0.2, t_b2 * 0.55 - 1.10))

        # --- BLOQUE 3: int ---
        t_b3 = tiempos["int"]
        self.play(
            resaltado_linea.animate.move_to(pos_resaltado(l2)).set_color(LAVANDA_SUAVE).set_fill(LAVANDA_SUAVE, opacity=0.15),
            FadeIn(card_int, scale=0.92),
            run_time=0.45,
        )
        self.play(
            TransformFromCopy(val2_orig, val2_dest),
            Flash(card_int[0], color=LAVANDA_SUAVE, line_length=0.22),
            run_time=0.65,
        )
        self.wait(max(0.2, t_b3 - 1.10))

        # --- BLOQUE 4: float ---
        t_b4 = tiempos["float"]
        self.play(
            resaltado_linea.animate.move_to(pos_resaltado(l3)).set_color(MENTA_PASTEL).set_fill(MENTA_PASTEL, opacity=0.15),
            FadeIn(card_float, scale=0.92),
            run_time=0.45,
        )
        self.play(
            TransformFromCopy(val3_orig, val3_dest),
            Flash(card_float[0], color=MENTA_PASTEL, line_length=0.22),
            run_time=0.65,
        )
        self.wait(max(0.2, t_b4 - 1.10))

        # --- BLOQUE 5: bool ---
        t_b5 = tiempos["bool"]
        self.play(
            resaltado_linea.animate.move_to(pos_resaltado(l4)).set_color(DURAZNO_SUAVE).set_fill(DURAZNO_SUAVE, opacity=0.15),
            FadeIn(card_bool, scale=0.92),
            run_time=0.45,
        )
        self.play(
            TransformFromCopy(val4_orig, val4_dest),
            Flash(card_bool[0], color=DURAZNO_SUAVE, line_length=0.22),
            run_time=0.65,
        )
        self.wait(max(0.2, t_b5 - 1.10))

        # --- BLOQUE 6: CIERRE CON type() ---
        resumen_bg = RoundedRectangle(
            corner_radius=0.22,
            width=7.8,
            height=1.40,
            color=MENTA_PASTEL,
            fill_color=FONDO_TARJETA,
            fill_opacity=0.95,
            stroke_width=2.2,
        )
        resumen_linea1 = VGroup(
            Text("type(", font=FONT_CODIGO, font_size=26, color=LAVANDA_SUAVE, weight=BOLD),
            Text("promedio", font=FONT_CODIGO, font_size=26, color="#F8FAFC", weight=BOLD),
            Text(")  →  ", font=FONT_CODIGO, font_size=26, color=LAVANDA_SUAVE, weight=BOLD),
            Text("<class 'float'>", font=FONT_CODIGO, font_size=26, color=MENTA_PASTEL, weight=BOLD),
        ).arrange(RIGHT, buff=0.06)
        resumen_linea2 = Text(
            "Usa type() para saber el tipo de cualquier dato",
            font=FONT_TITULO,
            font_size=21,
            color="#CBD5E1",
            weight=BOLD,
        )
        resumen_txt = VGroup(resumen_linea1, resumen_linea2).arrange(DOWN, buff=0.12).move_to(resumen_bg)
        resumen = VGroup(resumen_bg, resumen_txt).to_edge(DOWN, buff=0.82)

        t_b6 = tiempos["type"]
        self.play(
            resaltado_linea.animate.move_to(pos_resaltado(l3)).set_color(MENTA_PASTEL).set_fill(MENTA_PASTEL, opacity=0.18),
            FadeIn(resumen, shift=UP * 0.25),
            Flash(card_float[0], color=MENTA_PASTEL, line_length=0.25),
            run_time=0.65,
        )
        self.wait(max(0.4, t_b6 - 0.65 + 0.40))