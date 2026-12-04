from pathlib import Path
from manim import *
import mutagen

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9.0
config.frame_height = 16.0
config.background_color = "#0E101A"

ROSA_FRESA = "#FDA4AF"
MENTA_PASTEL = "#86EFAC"
LAVANDA_SUAVE = "#E9D5FF"
FONDO_NOCHE = "#0E101A"
FONDO_TARJETA = "#161929"

FONT_TITULO = "Plus Jakarta Sans"
FONT_CODIGO = "JetBrains Mono"



def obtener_duracion_audio(ruta_audio: str, respaldo: float = 13.5) -> float:
    archivo = Path(__file__).resolve().parent / ruta_audio
    if archivo.exists():
        info = mutagen.File(str(archivo))
        if info is not None and getattr(info, "info", None) and getattr(info.info, "length", None):
            return float(info.info.length)
    return respaldo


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


class Escena(Scene):
    def construct(self):
        audio_path = "narracion.mp3"
        duracion_total = obtener_duracion_audio(audio_path, respaldo=13.5)
        self.add_sound(audio_path)

        # 1. Cuadrícula nocturna sutil + resplandores suaves en fresa, menta y lavanda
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
            UP * 3.8 + RIGHT * 1.6
        )
        halo_menta = Circle(radius=3.3, stroke_width=0, fill_color=MENTA_PASTEL, fill_opacity=0.07).move_to(
            DOWN * 3.4 + LEFT * 1.8
        )
        halo_lavanda = Circle(radius=3.0, stroke_width=0, fill_color=LAVANDA_SUAVE, fill_opacity=0.07).move_to(DOWN * 1.2)
        self.add(grid, halo_fresa, halo_menta, halo_lavanda)

        # 2. Encabezado de marca + título
        fresa_top = crear_fresita_discreta(0.32)
        canal = Text("@strawberry_bits", font=FONT_CODIGO, font_size=24, color=ROSA_FRESA, weight=BOLD)
        barra_canal = VGroup(fresa_top, canal).arrange(RIGHT, buff=0.14).to_edge(UP, buff=0.82)

        pill = RoundedRectangle(
            corner_radius=0.28,
            width=5.1,
            height=0.58,
            color=LAVANDA_SUAVE,
            fill_color=FONDO_TARJETA,
            fill_opacity=0.92,
            stroke_width=1.8,
        )
        pill_txt = Text("BERRYBITS.PY  •  EP. 01", font=FONT_CODIGO, font_size=19, color=LAVANDA_SUAVE, weight=BOLD).move_to(pill)

        t1 = Text("¿Qué es una", font=FONT_TITULO, font_size=50, color="#F8FAFC", weight=BOLD)
        t2 = Text("VARIABLE?", font=FONT_TITULO, font_size=66, color=ROSA_FRESA, weight=BOLD)
        VGroup(VGroup(pill, pill_txt), t1, t2).arrange(DOWN, buff=0.22).next_to(barra_canal, DOWN, buff=0.42)

        # 3. Ventana de código
        editor_bg = RoundedRectangle(
            corner_radius=0.26,
            width=7.8,
            height=3.45,
            color=LAVANDA_SUAVE,
            fill_color=FONDO_TARJETA,
            fill_opacity=0.95,
            stroke_width=2.2,
        ).move_to(UP * 1.75)

        puntos = (
            VGroup(
                Dot(color=ROSA_FRESA, radius=0.09),
                Dot(color=LAVANDA_SUAVE, radius=0.09),
                Dot(color=MENTA_PASTEL, radius=0.09),
            )
            .arrange(RIGHT, buff=0.14)
            .align_to(editor_bg, UL)
            .shift(RIGHT * 0.35 + DOWN * 0.32)
        )
        archivo_lbl = Text("berrybits.py", font=FONT_CODIGO, font_size=21, color="#CBD5E1").next_to(puntos, RIGHT, buff=0.32)

        def linea_codigo(num: str, var: str, val: str, val_color: str):
            n_txt = Text(num, font=FONT_CODIGO, font_size=31, color="#64748B")
            v_txt = Text(f"{var} = ", font=FONT_CODIGO, font_size=31, color="#F8FAFC", weight=BOLD)
            d_txt = Text(val, font=FONT_CODIGO, font_size=31, color=val_color, weight=BOLD)
            return VGroup(n_txt, v_txt, d_txt).arrange(RIGHT, buff=0.2)

        l1 = linea_codigo("1", "nombre", '"Valeria"', MENTA_PASTEL)
        l2 = linea_codigo("2", "nivel", "1", LAVANDA_SUAVE)
        l3 = linea_codigo("3", "nivel", "2", ROSA_FRESA)

        lineas = VGroup(l1, l2, l3).arrange(DOWN, aligned_edge=LEFT, buff=0.34).move_to(editor_bg.get_center() + DOWN * 0.22)
        resaltado_linea = RoundedRectangle(
            corner_radius=0.12,
            width=7.2,
            height=0.56,
            color=ROSA_FRESA,
            fill_color=ROSA_FRESA,
            fill_opacity=0.14,
            stroke_width=1.6,
        ).move_to(l1.get_center())

        editor = VGroup(editor_bg, puntos, archivo_lbl, resaltado_linea, lineas)

        # 4. Etiquetas en memoria
        mem_titulo = Text("CAJAS CON ETIQUETA", font=FONT_TITULO, font_size=22, color=LAVANDA_SUAVE, weight=BOLD).move_to(DOWN * 0.65)

        caja1 = RoundedRectangle(
            corner_radius=0.24,
            width=3.55,
            height=2.6,
            color=ROSA_FRESA,
            fill_color=FONDO_TARJETA,
            fill_opacity=0.92,
            stroke_width=2.8,
        )
        header_c1 = (
            RoundedRectangle(
                corner_radius=0.14,
                width=3.55,
                height=0.62,
                color=ROSA_FRESA,
                fill_color=ROSA_FRESA,
                fill_opacity=0.25,
                stroke_width=0,
            )
            .align_to(caja1, UP)
        )
        etiq1 = Text("nombre", font=FONT_CODIGO, font_size=26, color="#FFF1F2", weight=BOLD).move_to(header_c1)
        tipo1 = Text("texto (str)", font=FONT_CODIGO, font_size=20, color=ROSA_FRESA).align_to(caja1, DOWN).shift(UP * 0.22)
        grupo_c1 = VGroup(caja1, header_c1, etiq1, tipo1).move_to(LEFT * 2.05 + DOWN * 2.52)

        dato1_origen = Text('"Valeria"', font=FONT_CODIGO, font_size=34, color=MENTA_PASTEL, weight=BOLD).move_to(l1[-1].get_center())
        dato1_destino = Text('"Valeria"', font=FONT_CODIGO, font_size=38, color=MENTA_PASTEL, weight=BOLD).move_to(
            caja1.get_center() + DOWN * 0.04
        )

        caja2 = RoundedRectangle(
            corner_radius=0.24,
            width=3.55,
            height=2.6,
            color=LAVANDA_SUAVE,
            fill_color=FONDO_TARJETA,
            fill_opacity=0.92,
            stroke_width=2.8,
        )
        header_c2 = (
            RoundedRectangle(
                corner_radius=0.14,
                width=3.55,
                height=0.62,
                color=LAVANDA_SUAVE,
                fill_color=LAVANDA_SUAVE,
                fill_opacity=0.25,
                stroke_width=0,
            )
            .align_to(caja2, UP)
        )
        etiq2 = Text("nivel", font=FONT_CODIGO, font_size=26, color="#FAF5FF", weight=BOLD).move_to(header_c2)
        tipo2 = Text("número (int)", font=FONT_CODIGO, font_size=20, color=LAVANDA_SUAVE).align_to(caja2, DOWN).shift(UP * 0.22)
        grupo_c2 = VGroup(caja2, header_c2, etiq2, tipo2).move_to(RIGHT * 2.05 + DOWN * 2.52)

        dato2_origen = Text("1", font=FONT_CODIGO, font_size=36, color=LAVANDA_SUAVE, weight=BOLD).move_to(l2[-1].get_center())
        dato2_destino = Text("1", font=FONT_CODIGO, font_size=48, color=LAVANDA_SUAVE, weight=BOLD).move_to(
            caja2.get_center() + DOWN * 0.04
        )

        dato3_origen = Text("2", font=FONT_CODIGO, font_size=36, color=MENTA_PASTEL, weight=BOLD).move_to(l3[-1].get_center())
        dato3_destino = Text("2", font=FONT_CODIGO, font_size=48, color=MENTA_PASTEL, weight=BOLD).move_to(
            caja2.get_center() + DOWN * 0.04
        )

        # 5. Nota de cierre
        resumen_bg = RoundedRectangle(
            corner_radius=0.22,
            width=7.8,
            height=1.35,
            color=ROSA_FRESA,
            fill_color=FONDO_TARJETA,
            fill_opacity=0.95,
            stroke_width=2,
        )
        resumen_txt = (
            VGroup(
                Text("Guardas un dato con etiqueta", font=FONT_TITULO, font_size=23, color="#F8FAFC", weight=BOLD),
                Text("y puedes actualizarlo cuando quieras", font=FONT_TITULO, font_size=23, color=MENTA_PASTEL, weight=BOLD),
            )
            .arrange(DOWN, buff=0.08)
            .move_to(resumen_bg)
        )
        resumen = VGroup(resumen_bg, resumen_txt).to_edge(DOWN, buff=1.05)

        tiempo_animaciones = 5.4
        sobrante = max(0.0, duracion_total - tiempo_animaciones)
        p_titulo = sobrante * 0.15
        p_cajita = sobrante * 0.23
        p_caja1 = sobrante * 0.22
        p_caja2 = sobrante * 0.22
        p_final = sobrante * 0.18 + 0.35

        self.play(
            FadeIn(barra_canal, shift=DOWN * 0.15),
            FadeIn(pill, pill_txt, shift=DOWN * 0.2),
            FadeIn(t1, shift=UP * 0.15, run_time=0.45),
            FadeIn(t2, scale=0.92, run_time=0.55),
        )
        self.play(FadeIn(editor, shift=UP * 0.25), run_time=0.65)
        if p_titulo > 0:
            self.wait(p_titulo)

        self.play(FadeIn(mem_titulo), run_time=0.5)
        if p_cajita > 0:
            self.wait(p_cajita)

        self.play(FadeIn(grupo_c1, scale=0.92), run_time=0.5)
        self.play(
            TransformFromCopy(dato1_origen, dato1_destino),
            Flash(caja1, color=ROSA_FRESA, line_length=0.25),
            run_time=0.75,
        )
        if p_caja1 > 0:
            self.wait(p_caja1)

        self.play(resaltado_linea.animate.move_to(l2.get_center()), run_time=0.4)
        self.play(FadeIn(grupo_c2, scale=0.92), run_time=0.5)
        self.play(
            TransformFromCopy(dato2_origen, dato2_destino),
            Flash(caja2, color=MENTA_PASTEL, line_length=0.25),
            run_time=0.75,
        )
        if p_caja2 > 0:
            self.wait(p_caja2)

        self.play(resaltado_linea.animate.move_to(l3.get_center()), run_time=0.4)
        self.play(
            FadeOut(dato2_destino, shift=DOWN * 0.4, scale=0.6),
            TransformFromCopy(dato3_origen, dato3_destino),
            caja2.animate.set_stroke(MENTA_PASTEL, width=3.5),
            header_c2.animate.set_fill(MENTA_PASTEL, opacity=0.28),
            etiq2.animate.set_color("#DCFCE7"),
            tipo2.animate.set_color(MENTA_PASTEL),
            run_time=0.85,
        )
        self.play(FadeIn(resumen, shift=UP * 0.25), run_time=0.55)
        self.wait(p_final)