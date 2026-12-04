# -*- coding: utf-8 -*-
"""
escena.py  ·  @strawberry_bits  ·  #StrawberryCode  ·  EP. 03: Condicionales (if / elif / else)

Flujo de trabajo:
    1) python voz.py                                   -> voz.mp3 + tiempos.json
    2) manim -r 1080,1920 --fps 30 escena.py EP03Condicionales
       (previsualización rápida:  manim -r 540,960 --fps 15 -p escena.py EP03Condicionales)

Si no existe tiempos.json / voz.mp3 la escena se renderiza igual con duraciones por defecto.

Fuentes (instálalas en el sistema para que Manim las encuentre):
    Plus Jakarta Sans  ·  JetBrains Mono
"""
import json
import os

import numpy as np
from manim import *

# ───────────────────────── Formato vertical 9:16 ─────────────────────────
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_height = 16.0
config.frame_width = 9.0
config.frame_rate = 30

AQUI = os.path.dirname(os.path.abspath(__file__))

# ───────────────────────── Paleta "kawaii tech" nocturna ─────────────────
BG = "#0E101A"
GRID = "#1E2235"
CARD = "#161929"
ROSA = "#FDA4AF"      # rosa fresa
MENTA = "#86EFAC"     # menta pastel
LAV = "#E9D5FF"       # lavanda suave
DURAZNO = "#FDE68A"   # durazno suave
TEXTO = "#F4F1FA"
GRIS = "#8B90AE"      # texto secundario
DIM = "#3A3F5C"       # bordes apagados
OP = "#9CA3C7"        # operadores en el código

FONT_UI = "Plus Jakarta Sans"
FONT_CODE = "JetBrains Mono"

# ───────────────────────── Código mostrado en el editor ──────────────────
def _s(txt, color):
    return f'<span foreground="{color}">{txt}</span>'


def _print(msg):
    return "    " + _s("print", LAV) + _s("(", OP) + _s(f'"{msg}"', MENTA) + _s(")", OP)


LINEAS_CODIGO = [
    _s("bateria", TEXTO) + " " + _s("=", OP) + " " + _s("15", DURAZNO),        # 0
    "",                                                                          # 1
    _s("if", ROSA) + " bateria " + _s("&gt;", OP) + " " + _s("50", DURAZNO) + _s(":", OP),     # 2
    _print("Batería llena"),                                                     # 3
    _s("elif", DURAZNO) + " bateria " + _s("&gt;", OP) + " " + _s("20", DURAZNO) + _s(":", OP),  # 4
    _print("Batería media"),                                                     # 5
    _s("else", MENTA) + _s(":", OP),                                             # 6
    _print("Conecta tu cargador"),                                               # 7
]
AJUSTE_Y_LINEAS = 0.0   # si el resaltado queda un pelín arriba/abajo, mueve este valor (unidades de escena)


# ───────────────────────── Utilidades ────────────────────────────────────
def fit(m, ancho_max):
    if m.width > ancho_max:
        m.scale_to_fit_width(ancho_max)
    return m


def T(s, size=36, color=TEXTO, weight="NORMAL", font=FONT_UI, maxw=None):
    t = Text(s, font=font, font_size=size, color=color, weight=weight)
    return fit(t, maxw) if maxw else t


def halo(color, radio, pos):
    """Halo circular difuminado: círculos concéntricos de muy baja opacidad."""
    n = 12
    g = VGroup(*[
        Circle(radius=radio * (1 - i / n)).set_fill(color, opacity=0.016).set_stroke(width=0)
        for i in range(n)
    ])
    return g.move_to(pos)


def flotar(mob, amp=0.25, vel=0.35, fase=0.0):
    """Movimiento suave y continuo (para los halos del fondo)."""
    base = mob.get_center().copy()
    estado = {"t": fase}

    def up(m, dt):
        estado["t"] += dt * vel
        t = estado["t"]
        m.move_to(base + amp * np.array([np.sin(t), np.cos(t * 0.8), 0]))

    mob.add_updater(up)


# ───────────────────────── Dibujos vectoriales kawaii ────────────────────
def fresa(s=1.0):
    pts = [(-0.55, 0.30), (-0.30, 0.52), (0.30, 0.52), (0.55, 0.30), (0.0, -0.62)]
    cuerpo = Polygon(*[np.array([x, y, 0]) for x, y in pts],
                     fill_color=ROSA, fill_opacity=1, stroke_width=0).round_corners(0.2)
    semillas = VGroup(*[
        Ellipse(width=0.07, height=0.12, fill_color=DURAZNO, fill_opacity=1, stroke_width=0).move_to([x, y, 0])
        for x, y in [(-0.27, 0.22), (0.03, 0.30), (0.29, 0.20), (-0.10, -0.02), (0.16, -0.06), (-0.02, -0.30)]
    ])
    hojas = VGroup(*[
        Ellipse(width=0.34, height=0.14, fill_color=MENTA, fill_opacity=1, stroke_width=0).rotate(a).move_to([x, 0.55, 0])
        for a, x in [(0.5, -0.20), (0.0, 0.0), (-0.5, 0.20)]
    ])
    tallo = RoundedRectangle(corner_radius=0.04, width=0.08, height=0.2,
                             fill_color=MENTA, fill_opacity=1, stroke_width=0).move_to([0, 0.68, 0])
    return VGroup(cuerpo, semillas, hojas, tallo).scale(s)


def nube():
    circulos = [Circle(radius=r).move_to([x, y, 0])
                for r, x, y in [(0.30, -0.42, 0.0), (0.42, -0.05, 0.14), (0.30, 0.40, 0.0)]]
    base = RoundedRectangle(corner_radius=0.17, width=1.2, height=0.34).move_to([0, -0.10, 0])
    return VGroup(*circulos, base).set_fill(LAV, 1).set_stroke(width=0)


def gotas(x0, y0):
    return VGroup(*[
        Line([x0 + dx, y0, 0], [x0 + dx - 0.1, y0 - 0.32, 0], stroke_width=5, color=LAV)
        for dx in (-0.45, 0.0, 0.45)
    ])


def paraguas(color=ROSA):
    dosel = Sector(radius=0.75, angle=PI, start_angle=0, fill_color=color, fill_opacity=1, stroke_width=0)
    nervios = VGroup(*[
        Line(ORIGIN, 0.75 * np.array([np.cos(a), np.sin(a), 0]), stroke_width=3, color=BG, stroke_opacity=0.35)
        for a in (PI / 3, PI / 2, 2 * PI / 3)
    ])
    mango = Line(ORIGIN, [0, -0.75, 0], stroke_width=6, color=LAV)
    gancho = Arc(radius=0.15, start_angle=PI, angle=PI, stroke_width=6, color=LAV).move_to([-0.15, -0.75, 0])
    gancho.shift(np.array([0, -0.0, 0]))
    return VGroup(dosel, nervios, mango, gancho)


def sol():
    """Devuelve (sol, lentes) por separado para poder animar los lentes."""
    rayos = VGroup(*[
        Line(0.82 * np.array([np.cos(a), np.sin(a), 0]), 1.02 * np.array([np.cos(a), np.sin(a), 0]),
             stroke_width=7, color=DURAZNO)
        for a in np.arange(0, 2 * PI, PI / 4)
    ])
    disco = Circle(radius=0.62, fill_color=DURAZNO, fill_opacity=1, stroke_width=0)
    sonrisa = Arc(radius=0.22, start_angle=PI * 1.15, angle=PI * 0.7, stroke_width=4, color=BG).move_to([0, -0.2, 0])
    lentes = VGroup(
        RoundedRectangle(corner_radius=0.09, width=0.42, height=0.27, fill_color=BG, fill_opacity=0.95,
                         stroke_color=LAV, stroke_width=3).move_to([-0.23, 0.12, 0]),
        RoundedRectangle(corner_radius=0.09, width=0.42, height=0.27, fill_color=BG, fill_opacity=0.95,
                         stroke_color=LAV, stroke_width=3).move_to([0.23, 0.12, 0]),
        Line([-0.02, 0.14, 0], [0.02, 0.14, 0], stroke_width=3, color=LAV),
    )
    return VGroup(rayos, disco, sonrisa), lentes


def bola():
    """El 'programa': una bolita fresa con aura."""
    return VGroup(
        Circle(radius=0.38, fill_color=ROSA, fill_opacity=0.2, stroke_width=0),
        Dot(radius=0.2, color=ROSA),
    )


def chip(txt, color, w=0.95):
    caja = RoundedRectangle(corner_radius=0.25, width=w, height=0.5, fill_color=color, fill_opacity=0.15,
                            stroke_color=color, stroke_width=2)
    t = T(txt, 26, color, "BOLD", font=FONT_CODE)
    return VGroup(caja, t)


def icono_bateria(nivel=0.15):
    cuerpo = RoundedRectangle(corner_radius=0.08, width=0.8, height=0.38, stroke_color=LAV, stroke_width=3,
                              fill_opacity=0)
    punta = RoundedRectangle(corner_radius=0.02, width=0.07, height=0.16, fill_color=LAV, fill_opacity=1,
                             stroke_width=0).next_to(cuerpo, RIGHT, buff=0.02)
    relleno = RoundedRectangle(corner_radius=0.03, width=(0.8 - 0.12) * nivel, height=0.26, fill_color=ROSA,
                               fill_opacity=1, stroke_width=0)
    relleno.align_to(cuerpo.get_left() + RIGHT * 0.06, LEFT).set_y(cuerpo.get_y())
    pct = T(f"{int(nivel * 100)}%", 22, ROSA, "BOLD", font=FONT_CODE).next_to(punta, RIGHT, buff=0.15)
    return VGroup(cuerpo, punta, relleno, pct)


def nodo(texto, color, w=2.3, h=1.0, mono=True, size=24):
    caja = RoundedRectangle(corner_radius=0.25, width=w, height=h, fill_color=CARD, fill_opacity=1,
                            stroke_color=DIM, stroke_width=2.5)
    t = T(texto, size, color, "BOLD", font=FONT_CODE if mono else FONT_UI, maxw=w - 0.3)
    t.move_to(caja)
    return VGroup(caja, t)


def flecha(a, b, color=DIM):
    return Arrow(a, b, buff=0.06, color=color, stroke_width=4, tip_length=0.18,
                 max_tip_length_to_length_ratio=0.6, max_stroke_width_to_length_ratio=30)


# ═══════════════════════════════ ESCENA ══════════════════════════════════
class EP03Condicionales(Scene):

    # ───────── tiempos (sincronía con la voz) ─────────
    def cargar_tiempos(self):
        try:
            with open(os.path.join(AQUI, "tiempos.json"), encoding="utf-8") as f:
                self.dur = [s["duracion"] for s in json.load(f)["segmentos"]]
        except Exception:
            self.dur = [11.0, 8.5, 8.5, 6.5, 10.0]   # valores por defecto (~44 s)
        self.ini, acc = [], 0.0
        for d in self.dur:
            self.ini.append(acc)
            acc += d

    def en(self, i, frac=0.0):
        """Espera hasta (inicio del segmento i) + frac * duración del segmento."""
        objetivo = self.ini[i] + frac * self.dur[i]
        resto = objetivo - self.renderer.time
        if resto > 0.02:
            self.wait(resto)

    def limpiar(self, run_time=0.6):
        extra = [m for m in self.mobjects if m not in self.base]
        if extra:
            self.play(*[FadeOut(m) for m in extra], run_time=run_time)

    # ───────── fondo y branding ─────────
    def fondo(self):
        lineas = VGroup()
        for x in np.arange(-4.5, 4.51, 1):
            lineas.add(Line([x, -8, 0], [x, 8, 0]))
        for y in range(-8, 9):
            lineas.add(Line([-4.5, y, 0], [4.5, y, 0]))
        lineas.set_stroke(GRID, width=1, opacity=0.7)

        halos = [halo(ROSA, 3.6, [-3.0, 4.8, 0]),
                 halo(LAV, 4.2, [3.6, -1.0, 0]),
                 halo(MENTA, 3.4, [-2.2, -5.8, 0])]
        for i, h in enumerate(halos):
            flotar(h, amp=0.3, vel=0.3 + 0.07 * i, fase=i * 2.0)
        self.add(lineas, *halos)

    def cabecera(self):
        icono = fresa(0.55)
        handle = T("@strawberry_bits", 34, TEXTO, "BOLD")
        fila = VGroup(icono, handle).arrange(RIGHT, buff=0.25).move_to([0, 7.0, 0])
        txt = T("BERRYBITS.PY  •  EP. 03", 24, ROSA, "BOLD")
        pildora = RoundedRectangle(corner_radius=0.3, width=txt.width + 0.9, height=0.62,
                                   fill_color=ROSA, fill_opacity=0.12, stroke_color=ROSA, stroke_width=2)
        pie = VGroup(pildora, txt).move_to([0, 6.05, 0])
        return VGroup(fila, pie)

    # ───────── construcción ─────────
    def construct(self):
        self.camera.background_color = BG
        self.cargar_tiempos()
        self.fondo()

        audio = os.path.join(AQUI, "voz.mp3")
        if os.path.exists(audio):
            self.add_sound(audio)

        self.play(FadeIn(self.cabecera(), shift=DOWN * 0.3), run_time=0.8)
        self.base = list(self.mobjects)   # fondo + cabecera: se quedan siempre

        self.seccion_intro()
        self.seccion_editor()
        self.seccion_evalua()
        self.seccion_else()
        self.seccion_resumen()
        self.wait(0.8)

    # ───────── 1 · Analogía: la bifurcación ─────────
    def seccion_intro(self):
        titulo = T("Condicionales en Python", 60, TEXTO, "BOLD", maxw=7.8).move_to([0, 4.6, 0])
        sub = MarkupText(
            f'<span foreground="{ROSA}">if</span>  ·  <span foreground="{DURAZNO}">elif</span>'
            f'  ·  <span foreground="{MENTA}">else</span>',
            font=FONT_CODE, font_size=34).move_to([0, 3.8, 0])

        # caminos
        p_tronco = Line([0, 2.9, 0], [0, 0.6, 0])
        p_izq = CubicBezier(np.array([0, 0.6, 0]), np.array([0, -0.5, 0]),
                            np.array([-2.4, 0.3, 0]), np.array([-2.4, -1.6, 0]))
        p_der = CubicBezier(np.array([0, 0.6, 0]), np.array([0, -0.5, 0]),
                            np.array([2.4, 0.3, 0]), np.array([2.4, -1.6, 0]))
        for p in (p_tronco, p_izq, p_der):
            p.set_stroke(LAV, 16, opacity=0.3)

        fork = VGroup(Circle(radius=0.42, fill_color=DURAZNO, fill_opacity=1, stroke_width=0),
                      T("?", 44, BG, "BOLD")).move_to([0, 0.6, 0])
        chip_if = chip("if", ROSA).move_to([-3.35, -0.5, 0])
        chip_else = chip("else", MENTA).move_to([3.3, -0.5, 0])

        # escena de lluvia (izquierda) y de sol (derecha)
        nube_l = nube().move_to([-2.4, -2.3, 0])
        lluvia = gotas(-2.4, -2.85)
        umb_abierto = paraguas().move_to([-2.4, -4.2, 0])
        umb_cerrado = umb_abierto.copy().stretch_to_fit_width(0.18)
        sol_g, lentes = sol()
        sol_g.move_to([2.4, -3.2, 0])
        lentes.move_to([2.4, -3.2 + 0.12, 0])

        self.play(Write(titulo), FadeIn(sub, shift=UP * 0.2), run_time=1.2)
        self.play(Create(p_tronco), run_time=0.5)
        self.play(Create(p_izq), Create(p_der), GrowFromCenter(fork),
                  FadeIn(chip_if), FadeIn(chip_else), run_time=0.9)

        b = bola().move_to(p_tronco.get_start())
        self.play(GrowFromCenter(b), run_time=0.3)
        self.play(MoveAlongPath(b, p_tronco), run_time=0.7)

        # → si llueve: paraguas
        self.en(0, 0.40)
        self.add(umb_cerrado)
        self.play(MoveAlongPath(b, p_izq), FadeIn(nube_l, shift=DOWN * 0.2),
                  LaggedStart(*[Create(g) for g in lluvia], lag_ratio=0.3), run_time=1.0)
        self.play(Transform(umb_cerrado, umb_abierto), FadeOut(b), run_time=0.7)

        # → si hay sol: lentes
        self.en(0, 0.68)
        b2 = bola().move_to([0, 0.6, 0])
        self.play(GrowFromCenter(b2), run_time=0.25)
        self.play(MoveAlongPath(b2, p_der), FadeIn(sol_g), run_time=1.0)
        self.play(FadeOut(b2), FadeIn(lentes, shift=DOWN * 0.5), run_time=0.7)
        self.en(0, 1.0)

    # ───────── 2 · Editor de código + diagrama de flujo ─────────
    def seccion_editor(self):
        self.limpiar()

        codigo = MarkupText("\n".join(LINEAS_CODIGO), font=FONT_CODE, font_size=28, color=TEXTO)
        fit(codigo, 6.9)

        card = RoundedRectangle(corner_radius=0.35, width=8.0, height=codigo.height + 1.5,
                                fill_color=CARD, fill_opacity=1, stroke_color=LAV, stroke_width=1.5,
                                stroke_opacity=0.25)
        card.move_to([0, 4.9 - card.height / 2, 0])
        top, cb = card.get_top()[1], card.get_bottom()[1]

        codigo.move_to(card.get_center() + DOWN * 0.45)
        codigo.align_to(np.array([-3.5, 0, 0]), LEFT)
        codigo.set_z_index(3)

        dots = VGroup(*[Dot(radius=0.09, color=c) for c in (ROSA, DURAZNO, MENTA)]).arrange(RIGHT, buff=0.18)
        dots.move_to([-3.2, top - 0.5, 0])
        nombre = T("condicionales.py", 24, GRIS, font=FONT_CODE).next_to(dots, RIGHT, buff=0.35)
        bateria = icono_bateria(0.15).move_to([3.15, top - 0.5, 0])

        # geometría de líneas (para el resaltado)
        paso = codigo.height / (len(LINEAS_CODIGO) - 0.25)
        cima = codigo.get_top()[1]

        def y_linea(i):
            return cima - paso * (i + 0.5) + AJUSTE_Y_LINEAS

        def resaltado(i, color, op=0.16):
            r = Rectangle(width=7.6, height=paso * 0.92, fill_color=color, fill_opacity=op, stroke_width=0)
            r.move_to([0, y_linea(i), 0]).set_z_index(1)
            return r

        # diagrama de decisión
        lab_y, nodo_y, out_y = cb - 0.5, cb - 1.45, cb - 1.45 - 1.8
        xs = [-2.95, 0.0, 2.95]
        nodos = [nodo("bateria > 50", ROSA), nodo("bateria > 20", DURAZNO), nodo("else", MENTA)]
        for n, x in zip(nodos, xs):
            n.move_to([x, nodo_y, 0])
        salidas = [nodo("Batería llena", ROSA, mono=False, size=24),
                   nodo("Batería media", DURAZNO, mono=False, size=24),
                   nodo("Conecta tu\ncargador", MENTA, mono=False, size=24)]
        for s, x in zip(salidas, xs):
            s.move_to([x, out_y, 0])

        f_lat = [flecha(nodos[0].get_right(), nodos[1].get_left()),
                 flecha(nodos[1].get_right(), nodos[2].get_left())]
        f_baj = [flecha(nodos[i].get_bottom(), salidas[i].get_top()) for i in range(3)]
        no_lbl = [T("no", 20, GRIS).next_to(f, UP, buff=0.08) for f in f_lat]
        si_lbl = [T("sí", 20, GRIS).next_to(f_baj[i], RIGHT, buff=0.1) for i in range(2)]

        # terminal de salida
        term = RoundedRectangle(corner_radius=0.3, width=8.0, height=1.2, fill_color=CARD, fill_opacity=1,
                                stroke_color=LAV, stroke_width=1.5, stroke_opacity=0.25).move_to([0, out_y - 1.75, 0])
        term_lbl = T("salida", 20, GRIS, font=FONT_CODE).move_to(term.get_corner(UL) + np.array([0.75, -0.3, 0]))

        # guardamos lo necesario para las siguientes secciones
        self.nodos, self.salidas, self.f_lat, self.f_baj = nodos, salidas, f_lat, f_baj
        self.no_lbl, self.si_lbl = no_lbl, si_lbl
        self.codigo, self.bateria, self.term, self.lab_y, self.xs = codigo, bateria, term, lab_y, xs
        self.y_linea, self.resaltado = y_linea, resaltado

        self.play(FadeIn(card, shift=UP * 0.3), FadeIn(dots), FadeIn(nombre), run_time=0.7)
        self.play(Write(codigo), run_time=2.2)

        hl0 = resaltado(0, MENTA)
        self.play(FadeIn(hl0), FadeIn(bateria, shift=LEFT * 0.2), run_time=0.6)
        self.en(1, 0.55)

        flujo = [*nodos, *f_lat, *no_lbl, *f_baj, *si_lbl, *salidas, term, term_lbl]
        self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.15) for m in flujo], lag_ratio=0.08, run_time=2.0))
        self.play(FadeOut(hl0), run_time=0.3)
        self.en(1, 1.0)

    # ───────── 3 · if y elif se evalúan (False, False) ─────────
    def seccion_evalua(self):
        n, f_lat, no_lbl = self.nodos, self.f_lat, self.no_lbl

        def evaluacion(txt, color, x):
            return T(txt, 24, color, "BOLD", font=FONT_CODE, maxw=2.7).move_to([x, self.lab_y, 0])

        self.en(2, 0.12)
        hl = self.resaltado(2, ROSA)
        ev1 = evaluacion("15 > 50  →  False", ROSA, self.xs[0])
        self.play(FadeIn(hl), n[0][0].animate.set_stroke(ROSA, 3.5), FadeIn(ev1, shift=DOWN * 0.15),
                  Indicate(n[0], color=ROSA, scale_factor=1.06), run_time=0.8)
        self.play(f_lat[0].animate.set_color(DURAZNO), no_lbl[0].animate.set_color(DURAZNO), run_time=0.4)

        self.en(2, 0.55)
        ev2 = evaluacion("15 > 20  →  False", DURAZNO, self.xs[1])
        self.play(hl.animate.move_to([0, self.y_linea(4), 0]).set_fill(DURAZNO, 0.16),
                  n[0][0].animate.set_stroke(DIM, 2.5),
                  n[1][0].animate.set_stroke(DURAZNO, 3.5), FadeIn(ev2, shift=DOWN * 0.15),
                  Indicate(n[1], color=DURAZNO, scale_factor=1.06), run_time=0.8)
        self.play(f_lat[1].animate.set_color(MENTA), no_lbl[1].animate.set_color(MENTA), run_time=0.4)

        self.hl, self.ev = hl, [ev1, ev2]
        self.en(2, 1.0)

    # ───────── 4 · Entra else y se imprime ─────────
    def seccion_else(self):
        n, s = self.nodos, self.salidas

        self.en(3, 0.05)
        self.play(self.hl.animate.move_to([0, self.y_linea(6), 0]).set_fill(MENTA, 0.16),
                  n[1][0].animate.set_stroke(DIM, 2.5),
                  n[2][0].animate.set_stroke(MENTA, 3.5),
                  Indicate(n[2], color=MENTA, scale_factor=1.06), run_time=0.8)

        self.en(3, 0.38)
        self.play(self.hl.animate.move_to([0, self.y_linea(7), 0]),
                  self.f_baj[2].animate.set_color(MENTA),
                  s[2][0].animate.set_fill(MENTA, 0.2).set_stroke(MENTA, 3.5),
                  Indicate(self.bateria, color=ROSA, scale_factor=1.12), run_time=0.8)

        salida = MarkupText(f'<span foreground="{ROSA}">&gt;</span>  Conecta tu cargador',
                            font=FONT_CODE, font_size=32, color=MENTA)
        fit(salida, 7.0).align_to(np.array([-3.5, 0, 0]), LEFT).set_y(self.term.get_y() - 0.1)
        self.play(Write(salida), run_time=1.0)
        self.play(Indicate(salida, color=MENTA, scale_factor=1.05), run_time=0.6)
        self.en(3, 1.0)

    # ───────── 5 · Resumen + cierre ─────────
    def seccion_resumen(self):
        self.limpiar()

        titulo = T("Recuerda", 54, TEXTO, "BOLD").move_to([0, 4.85, 0])

        def tarjeta(kw, texto, color, y):
            caja = RoundedRectangle(corner_radius=0.35, width=8.0, height=1.8, fill_color=CARD, fill_opacity=1,
                                    stroke_color=color, stroke_width=2.5)
            pastilla = RoundedRectangle(corner_radius=0.25, width=2.2, height=0.9, fill_color=color,
                                        fill_opacity=0.16, stroke_color=color, stroke_width=2)
            kw_t = T(kw, 40, color, "BOLD", font=FONT_CODE)
            chipv = VGroup(pastilla, kw_t.move_to(pastilla)).move_to(caja.get_left() + RIGHT * 1.5)
            desc = T(texto, 36, TEXTO, "BOLD", maxw=4.3).next_to(chipv, RIGHT, buff=0.45)
            return VGroup(caja, chipv, desc).move_to([0, y, 0])

        c1 = tarjeta("if", "pregunta primero", ROSA, 3.0)
        c2 = tarjeta("elif", "prueba otras opciones", DURAZNO, 0.8)
        c3 = tarjeta("else", "tu plan B", MENTA, -1.4)

        regla_txt = T("Solo se ejecuta UNA rama", 32, LAV, "BOLD")
        regla = VGroup(
            RoundedRectangle(corner_radius=0.35, width=regla_txt.width + 0.9, height=0.8, fill_color=LAV,
                             fill_opacity=0.12, stroke_color=LAV, stroke_width=2),
            regla_txt).move_to([0, -3.15, 0])

        fresa_cta = fresa(0.8)
        cta_txt = VGroup(T("Sígueme para más", 32, TEXTO, "BOLD"),
                         T("#StrawberryCode", 36, ROSA, "BOLD")).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        cta = VGroup(fresa_cta, cta_txt).arrange(RIGHT, buff=0.4).move_to([0, -4.95, 0])

        self.en(4, 0.04)
        self.play(FadeIn(titulo, shift=DOWN * 0.2), FadeIn(c1, shift=UP * 0.3), run_time=0.7)
        self.en(4, 0.22)
        self.play(FadeIn(c2, shift=UP * 0.3), run_time=0.6)
        self.en(4, 0.40)
        self.play(FadeIn(c3, shift=UP * 0.3), run_time=0.6)
        self.en(4, 0.60)
        self.play(FadeIn(regla, shift=UP * 0.2), run_time=0.6)
        self.en(4, 0.80)
        self.play(FadeIn(cta, shift=UP * 0.3), run_time=0.6)
        self.play(Wiggle(fresa_cta, scale_value=1.15, rotation_angle=0.08 * TAU), run_time=0.9)
        self.en(4, 1.0)