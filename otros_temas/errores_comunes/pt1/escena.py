# -*- coding: utf-8 -*-
"""
escena.py  ·  @strawberry_bits  ·  #StrawberryCode  ·  EP. 07: 5 errores en Python (versión de risa)

Flujo (en este orden):
    1) python voz.py                                         -> voz.mp3 + tiempos.json
    2) manim -r 1080,1920 --fps 30 escena.py EP07Errores
    3) python unir.py                                        -> EP07_final.mp4  (video + voz)

Cada error sigue el mismo ritmo:  código → explicación visual → ¡error! (Fresi reacciona) → arreglo en menta.
Todo lo compartido (marca neón, fondo, mascota, zonas seguras…) vive en ../comun.py
Prueba de zonas seguras:  SAFE=1 manim -r 1080,1920 --fps 30 escena.py EP07Errores
"""
import os
import sys
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comun import *
from comun import _s   # (el * no importa nombres que empiezan con guion bajo)


# ───────────────────────── Piezas propias de este episodio ───────────────
def lista_sabores(nombre="sabores", color=TEXTO):
    return (_s(nombre, color) + " " + _s("=", OP) + " " + _s("[", OP) + _s('"fresa"', MENTA) + _s(",", OP) + " "
            + _s('"mango"', MENTA) + _s("]", OP))


def insignia_ok(color=MENTA, r=0.24):
    chk = VMobject().set_points_as_corners([[-0.11, 0, 0], [-0.03, -0.09, 0], [0.12, 0.1, 0]]).set_stroke(BG, 5)
    return VGroup(Circle(radius=r, fill_color=color, fill_opacity=1, stroke_width=0), chk)


def etiqueta_cara(txt, color, w=3.3):
    """Etiqueta de nombre con carita (para 'Sabores' vs 'sabores')."""
    caja = RoundedRectangle(corner_radius=0.3, width=w, height=0.95, fill_color=color, fill_opacity=0.14,
                            stroke_color=color, stroke_width=3)
    cara = VGroup(Dot([-0.1, 0.07, 0], radius=0.045, color=TINTA), Dot([0.1, 0.07, 0], radius=0.045, color=TINTA),
                  Arc(radius=0.08, start_angle=PI * 1.15, angle=PI * 0.7, color=TINTA,
                      stroke_width=4).move_to([0, -0.07, 0]))
    cara.move_to([-w / 2 + 0.55, 0, 0])
    t = T(txt, 30, color, "BOLD", font=FONT_CODE, maxw=w - 1.3).move_to([0.45, 0, 0])
    return VGroup(caja, cara, t)


def chip_regla(glifo, etiqueta, color, w=3.9, h=1.3):
    """Chip 'símbolo + etiqueta' (glifo a la izquierda, texto a la derecha, sin encimarse)."""
    caja = RoundedRectangle(corner_radius=0.3, width=w, height=h, fill_color=color, fill_opacity=0.12,
                            stroke_color=color, stroke_width=3)
    fit(glifo, w * 0.46)
    glifo.move_to([-w / 2 + 0.25 + glifo.width / 2, 0, 0])
    lab = T(etiqueta, 26, TEXTO, "BOLD", maxw=w - glifo.width - 0.75)
    lab.move_to([w / 2 - 0.25 - lab.width / 2, 0, 0])
    return VGroup(caja, glifo, lab)


def icono_caja(color=DURAZNO):
    return VGroup(Square(side_length=0.46, stroke_color=color, stroke_width=4, fill_color=color, fill_opacity=0.2),
                  Line([-0.28, 0.23, 0], [0.28, 0.23, 0], color=color, stroke_width=6))


def icono_lupa(color=MENTA):
    return VGroup(Circle(radius=0.2, stroke_color=color, stroke_width=5),
                  Line([0.14, -0.14, 0], [0.33, -0.33, 0], color=color, stroke_width=7))


def recolorear(grupo, color):
    """Anima un chip/etiqueta (caja, glifo, texto) hacia otro color."""
    return [grupo[0].animate.set_stroke(color, 3).set_fill(color, 0.14)]


class EP07Errores(StrawberryScene):
    EP = 7
    CARPETA = os.path.dirname(os.path.abspath(__file__))
    DURACIONES = [5.5, 7.8, 7.0, 7.2, 6.8, 7.4, 3.6]     # solo se usan si todavía no existe tiempos.json

    def guion(self):
        self.s_gancho()
        self.e1_mayusculas()
        self.e2_infinito()
        self.e3_puntos()
        self.e4_igual()
        self.e5_indice()
        self.s_cierre()

    # ───────── utilidades del "molde" de cada error ─────────
    def abrir_error(self, num, titulo, lineas, expr="normal", destacar_etiqueta=False):
        self.limpiar()
        etiqueta = chip(f"ERROR {num}/5", ROSA, w=2.4, size=24)
        tit = T(titulo, 40, TEXTO, "BOLD", maxw=5.1)
        fila = VGroup(etiqueta, tit).arrange(RIGHT, buff=0.3).move_to([0, 3.45, 0])
        tc = TarjetaCodigo(lineas, "ejemplo.py", y_top=2.95, size=32, alto_min=3.2)
        masc = Mascota(expr, 1.0, [-3.3, -3.55, 0])
        ctx = SimpleNamespace(tc=tc, codigo=tc.codigo, hls=[], marca=None, consola=None, masc=masc, globo=None)
        extras = [Indicate(etiqueta, color=MENTA, scale_factor=1.15)] if destacar_etiqueta else []
        self.play(FadeIn(fila, shift=DOWN * 0.2), FadeIn(tc.marco, shift=UP * 0.2), Write(tc.codigo),
                  FadeIn(masc.grupo), *extras, run_time=1.2)
        return ctx

    def estado(self, ctx, lineas=None, hl=None, color=ROSA, marca=None, con=None, expr=None, dicho=None,
               extra=(), run_time=0.6):
        """Cambia a la vez: código, resaltado de línea, marca (!/✓), consola, cara de Fresi y su globo."""
        anims = []
        if lineas is not None:
            nuevo = ctx.tc.codigo_nuevo(lineas)
            anims.append(FadeTransform(ctx.codigo, nuevo))
            ctx.codigo = nuevo
        if hl is not None:
            anims += [FadeOut(r) for r in ctx.hls]
            ctx.hls = [ctx.tc.hl(i, color, 0.2) for i in hl]
            anims += [FadeIn(r) for r in ctx.hls]
            if marca:
                nueva = (insignia_error() if marca == "error" else insignia_ok()).move_to([3.55, ctx.tc.y(hl[0]), 0])
                anims.append(ReplacementTransform(ctx.marca, nueva) if ctx.marca else GrowFromCenter(nueva))
                ctx.marca = nueva
        if con is not None:
            nueva = consola(con[0], con[1], y=-2.35)
            anims.append(FadeTransform(ctx.consola, nueva) if ctx.consola else FadeIn(nueva, shift=UP * 0.2))
            ctx.consola = nueva
        if expr:
            anims.append(ctx.masc.expr(expr))
        if dicho:
            g = globo(dicho[0], dicho[1], size=26, maxw=4.6).move_to([0, -3.55, 0]).align_to(np.array([-2.55, 0, 0]), LEFT)
            anims.append(FadeTransform(ctx.globo, g) if ctx.globo else FadeIn(g, shift=RIGHT * 0.2))
            ctx.globo = g
        self.play(*anims, *extra, run_time=run_time)

    def arreglo(self, ctx, centro_confeti=(-3.3, -3.3, 0), semilla=3, extra=()):
        self.confeti(list(centro_confeti), semilla=semilla, run_time=0.9, extra=extra)

    # ───────── 0 · Gancho ─────────
    def s_gancho(self):
        titulo = T("5 errores en Python", 58, TEXTO, "BOLD", maxw=7.8, t2c={"5": ROSA}).move_to([0, 3.3, 0])
        fresi = Mascota("shock", 2.1, [0, 0.9, 0])
        insignias = VGroup(*[VGroup(Circle(radius=0.4, fill_color=c, fill_opacity=0.18, stroke_color=c, stroke_width=3.5),
                                   T(str(n), 36, c, "BOLD", font=FONT_CODE))
                             for n, c in zip(range(1, 6), [ROSA, DURAZNO, MENTA, LAV, ROSA])]).arrange(RIGHT, buff=0.35)
        for ins in insignias:
            ins[1].move_to(ins[0])
        insignias.move_to([0, -1.5, 0])
        pie = pildora("¡El #4 te ahorrará horas!", LAV, size=30, maxw=7.4).move_to([0, -2.9, 0])
        g = globo("¡Ay no, otra vez!", LAV, size=28).move_to([2.9, 1.9, 0])

        self.en(0, 0.02)
        self.play(Write(titulo), GrowFromCenter(fresi.grupo),
                  Wiggle(fresi.grupo, scale_value=1.08, rotation_angle=0.04 * TAU), run_time=0.9)
        self.en_p(0, "principiante", 0, frac=0.25)
        self.play(LaggedStart(*[GrowFromCenter(i) for i in insignias], lag_ratio=0.18), run_time=1.1)
        self.en_p(0, "cuarto", 0, frac=0.65)
        self.play(FadeIn(g, shift=LEFT * 0.2), Indicate(insignias[3], color=ROSA, scale_factor=1.18), run_time=0.5)
        self.play(FadeIn(pie, shift=UP * 0.2), run_time=0.6)
        self.en(0, 1.0)

    # ───────── 1 · Mayúsculas vs minúsculas (NameError) ─────────
    def e1_mayusculas(self):
        ctx = self.abrir_error(1, "¡Sabores ≠ sabores!", [
            lista_sabores("Sabores"),
            _s("print", LAV) + _s("(", OP) + _s("sabores", ROSA) + _s(")", OP)], "normal")
        t1, t2 = etiqueta_cara("Sabores", ROSA), etiqueta_cara("sabores", LAV)
        t1.move_to([-2.35, -1.05, 0]), t2.move_to([2.35, -1.05, 0])
        distinto = T("≠", 64, DURAZNO, "BOLD").move_to([0, -1.05, 0])

        self.en_p(1, "para", 0, frac=0.13)
        self.play(GrowFromCenter(t1), GrowFromCenter(t2), FadeIn(distinto, scale=0.5), run_time=0.8)
        self.en_p(1, "resultado", 0, frac=0.52)
        self.estado(ctx, hl=[1], marca="error", con=("NameError: name 'sabores' is not defined", ROSA),
                    expr="shock", dicho=("¿¿Quién es sabores??", LAV),
                    extra=[Wiggle(ctx.codigo, scale_value=1.02, rotation_angle=0.015 * TAU)])
        self.en_p(1, "escribelo", 0, frac=0.76)
        igual = T("=", 64, MENTA, "BOLD").move_to(distinto)
        t2_ok = etiqueta_cara("Sabores", MENTA).move_to(t2)
        self.estado(ctx, lineas=[lista_sabores("Sabores"),
                                 _s("print", LAV) + _s("(", OP) + _s("Sabores", MENTA) + _s(")", OP)],
                    hl=[1], color=MENTA, marca="ok", con=("['fresa', 'mango']", MENTA), expr="feliz",
                    dicho=("¡Igualito!", MENTA),
                    extra=[ReplacementTransform(t2, t2_ok), ReplacementTransform(distinto, igual)])
        self.arreglo(ctx)
        self.en(1, 1.0)

    # ───────── 2 · Bucle infinito ─────────
    def e2_infinito(self):
        antes = [_s("vasos", TEXTO) + " " + _s("=", OP) + " " + _s("0", DURAZNO),
                 _s("while", ROSA) + " " + _s("vasos", TEXTO) + " " + _s("&lt;", OP) + " " + _s("3", DURAZNO) + _s(":", OP),
                 "    " + _s("print", LAV) + _s("(", OP) + _s('"Sirviendo malteada"', MENTA) + _s(")", OP)]
        ctx = self.abrir_error(2, "¡Malteadas sin parar!", antes, "normal")

        centro = np.array([-3.0, -1.05, 0])
        lazo = Arc(radius=0.5, start_angle=PI * 0.3, angle=PI * 1.5, color=ROSA, stroke_width=8)
        lazo.add_tip(tip_length=0.22).move_to(centro)
        lazo.add_updater(lambda m, dt: m.rotate(dt * 3.5, about_point=centro))
        cont = T("vasos = 0", 34, DURAZNO, "BOLD", font=FONT_CODE).move_to([-0.6, -1.05, 0])
        vasos = [imagen("vaso_fresa.png", 1.15).move_to([1.4 + i * 0.62, -1.05, 0]) for i in range(5)]
        infinito = T("∞", 60, ROSA, "BOLD").move_to([4.0, -1.05, 0])

        self.en_p(2, "nunca", 0, frac=0.28)
        self.estado(ctx, hl=[1, 2], marca="error", con=("Sirviendo malteada… Sirviendo malteada…", ROSA),
                    expr="mareo", dicho=("¡Estoy mareada!", LAV),
                    extra=[FadeIn(lazo), FadeIn(cont, shift=UP * 0.2)])
        self.play(LaggedStart(*[FadeIn(v, shift=UP * 0.3) for v in vasos], lag_ratio=0.15),
                  FadeIn(infinito), Indicate(cont, color=ROSA, scale_factor=1.15), run_time=0.9)
        self.en_p(2, "agrega", 0, frac=0.72)
        lazo.clear_updaters()
        nuevo_cont = T("vasos = 3", 34, MENTA, "BOLD", font=FONT_CODE).move_to(cont)
        self.estado(ctx, lineas=antes + ["    " + _s("vasos", TEXTO) + " " + _s("+=", OP) + " " + _s("1", MENTA)],
                    hl=[3], color=MENTA, marca="ok", con=("Sirviendo malteada  (3 veces)", MENTA), expr="feliz",
                    dicho=("¡Por fin paró!", MENTA),
                    extra=[FadeOut(lazo), FadeOut(infinito), FadeOut(Group(*vasos[3:])),
                           ReplacementTransform(cont, nuevo_cont)])
        self.arreglo(ctx, semilla=7)
        self.en(2, 1.0)

    # ───────── 3 · Dos puntos y espacios al inicio ─────────
    def e3_puntos(self):
        def lineas(colon, sangria):
            return [lista_sabores(),
                    _s("for", ROSA) + " sabor " + _s("in", ROSA) + " sabores" + (_s(":", MENTA) if colon else ""),
                    ("    " if sangria else "") + _s("print", LAV) + _s("(", OP) + "sabor" + _s(")", OP)]

        ctx = self.abrir_error(3, "¡Python es delicado!", lineas(False, False), "normal")
        dp = chip_regla(T(":", 70, ROSA, "BOLD", font=FONT_CODE), "dos puntos", ROSA).move_to([-2.1, -1.05, 0])
        cuadros = VGroup(*[Square(side_length=0.26, stroke_color=ROSA, stroke_width=3, fill_color=ROSA,
                                  fill_opacity=0.2) for _ in range(4)]).arrange(RIGHT, buff=0.06)
        sg = chip_regla(cuadros, "4 espacios", ROSA).move_to([2.1, -1.05, 0])

        self.en(3, 0.04)
        self.estado(ctx, hl=[1, 2], marca="error", con=("SyntaxError: expected ':'", ROSA), expr="enojo",
                    dicho=("¡Me ofendiste!", LAV),
                    extra=[GrowFromCenter(dp), GrowFromCenter(sg),
                           Wiggle(ctx.codigo, scale_value=1.02, rotation_angle=0.015 * TAU)])
        self.en_p(3, "ponle", 0, frac=0.50)
        self.estado(ctx, lineas=lineas(True, False), hl=[2], marca="error",
                    con=("IndentationError: expected an indented block", ROSA), expr="enojo",
                    dicho=("Faltan espacios…", LAV), extra=recolorear(dp, MENTA) + [dp[1].animate.set_color(MENTA)])
        self.en_p(3, "empuja", 0, frac=0.74)
        self.estado(ctx, lineas=lineas(True, True), hl=[1, 2], color=MENTA, marca="ok",
                    con=("fresa · mango", MENTA), expr="feliz", dicho=("Mucho mejor.", MENTA),
                    extra=recolorear(sg, MENTA) + [VGroup(*cuadros).animate.set_color(MENTA)])
        self.arreglo(ctx, semilla=11)
        self.en(3, 1.0)

    # ───────── 4 · = vs == ─────────
    def e4_igual(self):
        def lineas(doble):
            return [_s("pedido", TEXTO) + " " + _s("=", OP) + " " + _s('"fresa"', MENTA),
                    _s("if", ROSA) + " pedido " + (_s("==", MENTA) if doble else _s("=", ROSA)) + " "
                    + _s('"fresa"', MENTA) + _s(":", OP),
                    "    " + _s("print", LAV) + _s("(", OP) + _s('"¡Malteada lista!"', MENTA) + _s(")", OP)]

        ctx = self.abrir_error(4, "¡Un igual no pregunta!", lineas(False), "normal", destacar_etiqueta=True)
        uno = chip_regla(VGroup(icono_caja(), T("=", 60, DURAZNO, "BOLD", font=FONT_CODE)).arrange(RIGHT, buff=0.15),
                         "guarda", DURAZNO).move_to([-2.1, -1.05, 0])
        dos = chip_regla(VGroup(icono_lupa(), T("==", 60, MENTA, "BOLD", font=FONT_CODE)).arrange(RIGHT, buff=0.15),
                         "pregunta", MENTA).move_to([2.1, -1.05, 0])

        self.en_p(4, "un", 0, frac=0.08)
        self.play(GrowFromCenter(uno), run_time=0.5)
        self.en_p(4, "dos", 0, frac=0.22)
        self.play(GrowFromCenter(dos), run_time=0.5)
        self.en_p(4, "si", 0, frac=0.45)
        self.estado(ctx, hl=[1], marca="error", con=("SyntaxError: ¿quisiste decir '=='?", ROSA), expr="shock",
                    dicho=("¿Me das o me preguntas?", LAV),
                    extra=recolorear(uno, ROSA) + [Wiggle(ctx.codigo, scale_value=1.02, rotation_angle=0.015 * TAU)])
        self.en_p(4, "usa", 0, frac=0.76)
        self.estado(ctx, lineas=lineas(True), hl=[1], color=MENTA, marca="ok", con=("¡Malteada lista!", MENTA),
                    expr="feliz", dicho=("¡Ahora sí!", MENTA),
                    extra=recolorear(uno, DURAZNO) + [Indicate(dos, color=MENTA, scale_factor=1.08)])
        self.arreglo(ctx, semilla=5)
        self.en(4, 1.0)

    # ───────── 5 · Índice fuera de rango ─────────
    def e5_indice(self):
        def lineas(i, color):
            return [lista_sabores(),
                    _s("print", LAV) + _s("(", OP) + "sabores" + _s("[", OP) + _s(str(i), color) + _s("]", OP)
                    + _s(")", OP)]

        ctx = self.abrir_error(5, "¡Ese vaso no existe!", lineas(2, ROSA), "normal")
        c0 = imagen("vaso_fresa.png", 1.1).move_to([-2.6, -0.85, 0])
        c1 = imagen("vaso_mango.png", 1.1).move_to([0.0, -0.85, 0])
        fantasma = DashedVMobject(RoundedRectangle(corner_radius=0.2, width=0.95, height=1.1, stroke_color=ROSA,
                                                   stroke_width=3), num_dashes=26).move_to([2.6, -0.85, 0])
        cruz = Cross(fantasma, stroke_color=ROSA, stroke_width=6).scale(0.6)
        idx = [T(f"[{i}]", 28, c, "BOLD", font=FONT_CODE).move_to([x, -1.62, 0])
               for i, x, c in [(0, -2.6, LAV), (1, 0.0, LAV), (2, 2.6, ROSA)]]

        self.en_p(5, "empiezan", 0, frac=0.08)
        self.play(FadeIn(c0, shift=UP * 0.2), FadeIn(c1, shift=UP * 0.2), FadeIn(idx[0]), FadeIn(idx[1]), run_time=0.7)
        self.en_p(5, "pides", 0, frac=0.45)
        self.estado(ctx, hl=[1], marca="error", con=("IndexError: list index out of range", ROSA), expr="llanto",
                    dicho=("Ese vaso no existe…", LAV),
                    extra=[Create(fantasma), Create(cruz), FadeIn(idx[2]),
                           Wiggle(ctx.codigo, scale_value=1.02, rotation_angle=0.015 * TAU)])
        self.en_p(5, "usa", 0, frac=0.78)
        self.estado(ctx, lineas=lineas(1, MENTA), hl=[1], color=MENTA, marca="ok", con=("mango", MENTA),
                    expr="feliz", dicho=("¡Aquí está!", MENTA),
                    extra=[FadeOut(fantasma), FadeOut(cruz), idx[2].animate.set_opacity(0.0),
                           idx[1].animate.set_color(MENTA)])
        self.arreglo(ctx, semilla=9, extra=[c1.animate.scale(1.12)])
        self.en(5, 1.0)

    # ───────── 6 · Cierre ─────────
    def s_cierre(self):
        self.limpiar()
        fresi = Mascota("feliz", 1.9, [0, 1.3, 0])
        txt = T("¡Cero drama!", 56, TEXTO, "BOLD", maxw=7.8, t2c={"drama": ROSA}).move_to([0, -0.7, 0])
        guarda = pildora("¿Cuál te ha pasado? 👇", DURAZNO, size=26, maxw=7.6).move_to([0, -1.75, 0])
        cta_txt = VGroup(T("#StrawberryCode", 36, ROSA, "BOLD")).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        cta = VGroup(fresa(0.8), cta_txt).arrange(RIGHT, buff=0.4).move_to([0, -3.2, 0])
        self.en(6, 0.0)
        self.play(GrowFromCenter(fresi.grupo), FadeIn(txt, shift=UP * 0.2), run_time=0.6)
        self.play(FadeIn(guarda, shift=UP * 0.2), FadeIn(cta, shift=UP * 0.25), run_time=0.6)
        self.confeti([0, 1.3, 0], run_time=0.9)
        self.en(6, 1.0)