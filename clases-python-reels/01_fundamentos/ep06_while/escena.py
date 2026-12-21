# -*- coding: utf-8 -*-
"""
escena.py  ·  @strawberry_bits  ·  #StrawberryCode  ·  EP. 06: El ciclo while (las vidas del videojuego)

Flujo (en este orden):
    1) python voz.py                                         -> voz.mp3 + tiempos.json
    2) manim -r 1080,1920 --fps 30 escena.py EP06While
    3) python unir.py                                        -> EP06_final.mp4  (video + voz)

Todo lo compartido (marca neón, fondo, corazones, mascota, zonas seguras…) vive en ../comun.py
Prueba de zonas seguras:  SAFE=1 manim -r 1080,1920 --fps 30 escena.py EP06While
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from comun import *
from comun import _s   # (el * no importa nombres que empiezan con guion bajo)

LINEAS = [
    _s("vidas", TEXTO) + " " + _s("=", OP) + " " + _s("3", DURAZNO),                                       # 0
    "",                                                                                                      # 1
    _s("while", ROSA) + " " + _s("vidas", TEXTO) + " " + _s("&gt;", OP) + " " + _s("0", DURAZNO) + _s(":", OP),  # 2
    "    " + _s("jugar_nivel", LAV) + _s("()", OP),                                                          # 3
    "    " + _s("vidas", TEXTO) + " " + _s("-=", OP) + " " + _s("1", DURAZNO),                               # 4
    "",                                                                                                      # 5
    _s("print", LAV) + _s("(", OP) + _s('"Game Over"', MENTA) + _s(")", OP),                                 # 6
]


def expr_mk(valor, y, x=-0.1):
    """'vidas > 0' (genérico) o '3 > 0' (con el valor real)."""
    v = _s("vidas", TEXTO) if valor is None else _s(str(valor), DURAZNO)
    t = MarkupText(v + " " + _s("&gt;", OP) + " " + _s("0", DURAZNO), font=FONT_CODE, font_size=36, color=TEXTO)
    return t.move_to([x, y, 0])


class EP06While(StrawberryScene):
    EP = 6
    CARPETA = os.path.dirname(os.path.abspath(__file__))
    DURACIONES = [9.0, 7.8, 13.0, 8.2, 3.5]     # solo se usan si todavía no existe tiempos.json

    def guion(self):
        self.s_gancho()
        self.s_codigo()
        self.s_vueltas()
        self.s_tip()
        self.s_cierre()

    # ───────── 1 · Gancho: for vs while ─────────
    def s_gancho(self):
        def tarjeta(x, color, nombre, caption):
            caja = RoundedRectangle(corner_radius=0.35, width=3.9, height=3.4, fill_color=CARD, fill_opacity=1,
                                    stroke_color=color, stroke_width=2.5).move_to([x, 1.5, 0])
            cab = chip(nombre, color, w=1.7).move_to([x, 2.75, 0])
            cap = T(caption, 28, TEXTO, "BOLD", maxw=3.5).move_to([x, 0.3, 0])
            return caja, cab, cap

        c_for, cab_for, cap_for = tarjeta(-2.15, LAV, "for", "3 vueltas fijas")
        c_wh, cab_wh, cap_wh = tarjeta(2.15, MENTA, "while", "mientras sea verdad")
        pasos = VGroup(*[VGroup(Circle(radius=0.34, fill_color=LAV, fill_opacity=0.2, stroke_color=LAV, stroke_width=3),
                                T(str(n), 32, LAV, "BOLD", font=FONT_CODE)).move_to([-2.15 + (n - 2) * 0.95, 1.55, 0])
                         for n in (1, 2, 3)])
        for p in pasos:
            p[1].move_to(p[0])
        mini = VGroup(*[corazon(True, 0.85).move_to([2.15 + (n - 1) * 0.95, 1.55, 0]) for n in (0, 1, 2)])

        pill = MarkupText(_s("while", ROSA) + " " + _s("vidas", TEXTO) + " " + _s("&gt;", OP) + " " + _s("0", DURAZNO)
                          + _s(":", OP), font=FONT_CODE, font_size=40, color=TEXTO)
        caja_pill = RoundedRectangle(corner_radius=0.3, width=7.0, height=1.2, fill_color=CARD, fill_opacity=1,
                                     stroke_color=ROSA, stroke_width=2.5).move_to([0, -1.5, 0])
        pill.move_to(caja_pill)
        sub = pildora("while  =  mientras te queden vidas", LAV, size=28, maxw=7.6).move_to([0, -3.0, 0])

        self.en(0, 0.02)
        self.play(FadeIn(c_for, shift=UP * 0.2), FadeIn(cab_for), LaggedStart(*[GrowFromCenter(p) for p in pasos],
                  lag_ratio=0.25), FadeIn(cap_for), run_time=1.2)
        self.en_p(0, "pero", 0, frac=0.30)
        self.play(FadeIn(c_wh, shift=UP * 0.2), FadeIn(cab_wh), LaggedStart(*[GrowFromCenter(h) for h in mini],
                  lag_ratio=0.25), FadeIn(cap_wh), run_time=1.2)
        self.en_p(0, "guail", 0, frac=0.62)
        self.play(FadeIn(caja_pill, shift=UP * 0.2), FadeIn(pill, shift=UP * 0.2), run_time=0.6)
        self.en_p(0, "mientras", 1, frac=0.82)
        self.play(FadeIn(sub, shift=UP * 0.2), run_time=0.5)
        self.en(0, 1.0)

    # ───────── 2 · Código + panel de estado ─────────
    def s_codigo(self):
        self.limpiar()
        tc = TarjetaCodigo(LINEAS, "vidas.py", y_top=Y_CONTENIDO, size=32)
        self.tc = tc

        top = tc.fondo_y - 0.3
        panel_h = top - (-4.35)
        panel = RoundedRectangle(corner_radius=0.35, width=8.0, height=panel_h, fill_color=CARD, fill_opacity=1,
                                 stroke_color=LAV, stroke_width=1.5, stroke_opacity=0.25).move_to([0, top - panel_h / 2, 0])
        self.row_a, self.row_b = top - 0.8, top - 2.45
        etiqueta = T("estado en vivo", 18, GRIS, font=FONT_CODE).move_to(panel.get_corner(UL) + np.array([1.0, -0.28, 0]))

        self.chip_v = T("vuelta 0", 28, ROSA, "BOLD").move_to([-2.9, self.row_a, 0])
        self.expr = expr_mk(None, self.row_a)
        self.badge = None
        self.xs_h = [-3.0, -1.55, -0.1]
        self.hearts = [corazon(True, 1.25).move_to([x, self.row_b, 0]) for x in self.xs_h]
        self.vidas_lbl = T("vidas", 24, GRIS, font=FONT_CODE).move_to([2.7, self.row_b + 0.6, 0])
        self.contador = T("3", 76, DURAZNO, "BOLD", font=FONT_CODE).move_to([2.7, self.row_b - 0.1, 0])
        self.panel = VGroup(panel, etiqueta)

        self.en(1, 0.02)
        self.play(FadeIn(tc.marco, shift=UP * 0.2), run_time=0.5)
        self.play(Write(tc.codigo), run_time=1.3)

        self.hl = tc.hl(0, MENTA)
        self.en_p(1, "tres", 0, frac=0.22)
        self.play(FadeIn(self.hl), FadeIn(self.panel, shift=UP * 0.2), FadeIn(self.chip_v), FadeIn(self.expr),
                  LaggedStart(*[GrowFromCenter(h) for h in self.hearts], lag_ratio=0.25),
                  FadeIn(self.vidas_lbl), FadeIn(self.contador), run_time=1.2)
        self.en_p(1, "guail", 0, frac=0.45)
        self.play(self.hl.animate.move_to([0, tc.y(2), 0]).set_fill(ROSA, 0.16), run_time=0.4)
        self.en_p(1, "juegas", 0, frac=0.70)
        self.play(self.hl.animate.move_to([0, tc.y(3), 0]).set_fill(MENTA, 0.16), run_time=0.35)
        self.en_p(1, "pierdes", 0, frac=0.84)
        self.play(self.hl.animate.move_to([0, tc.y(4), 0]).set_fill(DURAZNO, 0.16), run_time=0.35)
        self.en(1, 1.0)

    # ───────── 3 · Vuelta por vuelta ─────────
    def s_vueltas(self):
        tc = self.tc
        v_start = [0.02, 0.27, 0.52]
        v_baja = [0.13, 0.39, 0.64]

        for k in range(3):
            valor = 3 - k
            self.en_p(2, "vuelta", k, frac=v_start[k])
            nuevo_expr = expr_mk(valor, self.row_a)
            nuevo_chip = T(f"vuelta {k + 1}", 28, ROSA, "BOLD").move_to([-2.9, self.row_a, 0])
            self.play(self.hl.animate.move_to([0, tc.y(2), 0]).set_fill(ROSA, 0.16),
                      ReplacementTransform(self.expr, nuevo_expr), ReplacementTransform(self.chip_v, nuevo_chip),
                      run_time=0.5)
            self.expr, self.chip_v = nuevo_expr, nuevo_chip
            if self.badge is None:
                self.badge = insignia_bool(True).move_to([2.8, self.row_a, 0])
                self.play(GrowFromCenter(self.badge), run_time=0.4)
            else:
                self.play(Indicate(self.badge, color=MENTA, scale_factor=1.18), run_time=0.45)
            self.play(self.hl.animate.move_to([0, tc.y(3), 0]).set_fill(MENTA, 0.16), run_time=0.35)

            self.en_p(2, "bajas", k, frac=v_baja[k])
            idx = 2 - k
            corazon_vivo = self.hearts[idx]
            apagado = corazon(False, 1.25).move_to(corazon_vivo)
            menos = T("-1", 40, ROSA, "BOLD", font=FONT_CODE).move_to(corazon_vivo.get_center() + UP * 0.2)
            nuevo_cont = T(str(valor - 1), 76, DURAZNO, "BOLD", font=FONT_CODE).move_to(self.contador)
            self.play(self.hl.animate.move_to([0, tc.y(4), 0]).set_fill(DURAZNO, 0.16),
                      Wiggle(corazon_vivo, scale_value=1.15, rotation_angle=0.06 * TAU), run_time=0.5)
            self.play(ReplacementTransform(corazon_vivo, apagado), ReplacementTransform(self.contador, nuevo_cont),
                      FadeOut(menos, shift=UP * 0.7), run_time=0.5)
            self.hearts[idx], self.contador = apagado, nuevo_cont

        # 0 > 0 → False
        self.en_p(2, "ahora", 0, frac=0.74)
        expr0 = expr_mk(0, self.row_a)
        chip_fin = T("fin del ciclo", 26, ROSA, "BOLD").move_to([-2.9, self.row_a, 0])
        falso = insignia_bool(False).move_to([2.8, self.row_a, 0])
        self.play(self.hl.animate.move_to([0, tc.y(2), 0]).set_fill(ROSA, 0.2),
                  ReplacementTransform(self.expr, expr0), ReplacementTransform(self.chip_v, chip_fin),
                  ReplacementTransform(self.badge, falso), run_time=0.6)
        self.play(Wiggle(falso, scale_value=1.2, rotation_angle=0.05 * TAU), run_time=0.5)

        # Game Over
        self.en_p(2, "sale", 0, frac=0.90)
        banner = pildora("GAME OVER", ROSA, size=46, relleno=0.25, mono=True, maxw=5.0, alto=1.1, opaco=True)
        banner.move_to([-1.55, self.row_b, 0])
        self.play(self.hl.animate.move_to([0, tc.y(6), 0]).set_fill(ROSA, 0.2), GrowFromCenter(banner), run_time=0.6)
        self.en(2, 1.0)

    # ───────── 4 · Tip: ciclo infinito ─────────
    def s_tip(self):
        self.limpiar()
        tc = TarjetaCodigo([
            _s("while", ROSA) + " " + _s("vidas", TEXTO) + " " + _s("&gt;", OP) + " " + _s("0", DURAZNO) + _s(":", OP),
            "    " + _s("jugar_nivel", LAV) + _s("()", OP),
            "    " + _s("# ¡falta  vidas -= 1 !", DURAZNO),
        ], "vidas.py", y_top=Y_CONTENIDO, size=32)
        hl = tc.hl(2, DURAZNO, 0.2)

        centro = np.array([-2.4, 0.3, 0])
        lazo = Arc(radius=0.8, start_angle=PI * 0.3, angle=PI * 1.5, color=ROSA, stroke_width=9)
        lazo.add_tip(tip_length=0.3).move_to(centro)
        lazo.add_updater(lambda m, dt: m.rotate(dt * 3.0, about_point=centro))
        estado = VGroup(T("vidas = 3", 30, TEXTO, "BOLD", font=FONT_CODE),
                        insignia_bool(True, 30, 1.9)).arrange(DOWN, buff=0.25).move_to([1.7, 0.3, 0])
        corazones = VGroup(*[corazon(True, 1.25) for _ in range(3)]).arrange(RIGHT, buff=0.45).move_to([0, -1.75, 0])
        aviso = sello("CICLO INFINITO", ROSA, size=40, angulo=-4).move_to([0, -3.6, 0])

        self.en(3, 0.02)
        self.play(FadeIn(tc.marco, shift=UP * 0.2), Write(tc.codigo), run_time=1.1)
        self.en_p(3, "olvidas", 0, frac=0.15)
        self.play(FadeIn(hl), Indicate(tc.codigo, color=DURAZNO, scale_factor=1.03), run_time=0.7)
        self.en_p(3, "nunca", 0, frac=0.40)
        self.play(FadeIn(lazo), FadeIn(estado, shift=UP * 0.2),
                  LaggedStart(*[GrowFromCenter(h) for h in corazones], lag_ratio=0.2), run_time=0.9)
        self.play(Indicate(estado[1], color=MENTA, scale_factor=1.2), run_time=0.35)
        self.play(Indicate(estado[1], color=MENTA, scale_factor=1.2), run_time=0.35)
        self.en_p(3, "siempre", 0, frac=0.62)
        self.play(GrowFromCenter(aviso), Wiggle(tc.codigo, scale_value=1.03, rotation_angle=0.015), run_time=0.5)
        self.en(3, 1.0)
        lazo.clear_updaters()

    # ───────── 5 · Cierre ─────────
    def s_cierre(self):
        self.limpiar()
        fresi = Mascota("feliz", 2.0, [0, 1.6, 0])
        txt = T("¡Ya dominas while!", 54, TEXTO, "BOLD", maxw=7.8, t2c={"while": ROSA}).move_to([0, -0.4, 0])
        sub = pildora("¿Qué tema explicamos con juegos? Comenta 👇", MENTA, size=25, maxw=7.6).move_to([0, -1.5, 0])
        cta_txt = VGroup(T("Sígueme para más", 32, TEXTO, "BOLD"),
                         T("#StrawberryCode", 36, ROSA, "BOLD")).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        cta = VGroup(fresa(0.8), cta_txt).arrange(RIGHT, buff=0.4).move_to([0, -3.1, 0])

        self.en(4, 0.0)
        self.play(GrowFromCenter(fresi.grupo), FadeIn(txt, shift=UP * 0.2), FadeIn(sub, shift=UP * 0.2), run_time=0.7)
        self.play(FadeIn(cta, shift=UP * 0.25), run_time=0.5)
        self.confeti([0, 1.6, 0], run_time=0.9)
        self.en(4, 1.0)