# -*- coding: utf-8 -*-
"""
comun.py  ·  @strawberry_bits  ·  #StrawberryCode
Todo lo que se repite entre episodios: formato 9:16, paleta, tipografías, fondo con cuadrícula y halos,
marca NEÓN, zonas seguras de Shorts, mascota "Fresi", corazones kawaii, tarjeta de código,
consola, sellos, globos de diálogo, confeti y una escena base (StrawberryScene).

USO en un episodio (escena.py):

    import os, sys
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from comun import *
    from comun import _s

    class EP06While(StrawberryScene):
        EP = 6
        CARPETA = os.path.dirname(os.path.abspath(__file__))
        DURACIONES = [8, 8, 14, 8, 4]          # solo si todavía no existe tiempos.json
        def guion(self):
            ...                                 # aquí va tu animación

Zonas seguras de YouTube Shorts (se respetan en todo el paquete):
    - 15 % superior (y > Y_SEGURO_ALTO)  y  22 % inferior (y < Y_SEGURO_BAJO) → nada clave ahí.
    - Prueba visual:  SAFE=1 manim ...   dibuja las dos líneas guía en el render.
"""
import json
import os
import random
import unicodedata

import numpy as np
from manim import *

# ───────────────────────── Formato vertical 9:16 · 30 fps ────────────────
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_height = 16.0
config.frame_width = 9.0
config.frame_rate = 30

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS_COMUNES = os.path.join(HERE, "assets_comunes")

# ───────────────────────── Paleta #StrawberryCode ────────────────────────
BG = "#0E101A"
GRID = "#1E2235"
CARD = "#161929"
ROSA, ROSA_D = "#FDA4AF", "#F28BA0"
MENTA, MENTA_D = "#86EFAC", "#5FD68A"
LAV, LAV_D = "#E9D5FF", "#C4A8F0"
DURAZNO, DURAZNO_D = "#FDE68A", "#F5C85C"
TEXTO = "#F4F1FA"
GRIS = "#8B90AE"
DIM = "#3A3F5C"
OP = "#9CA3C7"          # operadores en el código
TINTA = "#4B3B63"       # ojitos y boquitas
NEON_NUCLEO = "#FFE4EA"

FONT_UI = "Plus Jakarta Sans"
FONT_CODE = "JetBrains Mono"

# ───────────────────────── Zonas seguras (frame de 16 de alto) ───────────
Y_SEGURO_ALTO = 5.6      # 15 % superior = de 8.0 a 5.6
Y_SEGURO_BAJO = -4.48    # 22 % inferior = de -4.48 a -8.0
Y_CONTENIDO = 3.85       # primer y útil debajo del encabezado de marca


# ───────────────────────── Texto y código ────────────────────────────────
def _s(txt, color):
    """Tramo coloreado para MarkupText (resaltado de sintaxis)."""
    return f'<span foreground="{color}">{txt}</span>'


def fit(m, ancho_max):
    if m.width > ancho_max:
        m.scale_to_fit_width(ancho_max)
    return m


def T(s, size=36, color=TEXTO, weight="NORMAL", font=FONT_UI, maxw=None, t2c=None):
    kw = {"t2c": t2c} if t2c else {}
    t = Text(s, font=font, font_size=size, color=color, weight=weight, **kw)
    return fit(t, maxw) if maxw else t


def _sin_acentos(s):
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s if unicodedata.category(c) != "Mn").lower().strip(".,;:¿?¡!\"'()")


# ───────────────────────── MARCA NEÓN ────────────────────────────────────
def neon(txt, size=34, color=ROSA):
    """Texto estilo luz neón: núcleo claro + capas de resplandor que 'respiran'."""
    nucleo = Text(txt, font=FONT_UI, font_size=size, weight="BOLD", color=NEON_NUCLEO)
    nucleo.set_stroke(color, width=1.4, opacity=1)
    capas = VGroup()
    for w, o in [(16, 0.04), (10, 0.07), (6, 0.12), (3, 0.22)]:
        capas.add(nucleo.copy().set_fill(color, opacity=0).set_stroke(color, width=w, opacity=o))
    base = [c.get_stroke_opacity() for c in capas]
    estado = {"t": 0.0}

    def respirar(m, dt):
        estado["t"] += dt
        k = 0.85 + 0.15 * np.sin(estado["t"] * 2.4)
        for c, o in zip(capas, base):
            c.set_stroke(opacity=o * k)

    capas.add_updater(respirar)
    return VGroup(capas, nucleo)


def cabecera_marca(ep):
    """Fresa + @strawberry_bits en neón + píldora 'BERRYBITS.PY • EP. NN' (dentro de la zona segura)."""
    icono = fresa(0.5)
    handle = neon("@strawberry_bits", 32)
    fila = VGroup(icono, handle).arrange(RIGHT, buff=0.22).move_to([0, 5.05, 0])
    txt = T(f"BERRYBITS.PY  •  EP. {ep:02d}", 22, ROSA, "BOLD")
    pildora = RoundedRectangle(corner_radius=0.27, width=txt.width + 0.85, height=0.55,
                               fill_color=ROSA, fill_opacity=0.12, stroke_color=ROSA, stroke_width=2)
    return VGroup(fila, VGroup(pildora, txt).move_to([0, 4.35, 0]))


# ───────────────────────── Fondo ─────────────────────────────────────────
def halo(color, radio, pos):
    n = 12
    g = VGroup(*[Circle(radius=radio * (1 - i / n)).set_fill(color, opacity=0.016).set_stroke(width=0)
                 for i in range(n)])
    return g.move_to(pos)


def flotar(mob, amp=0.25, vel=0.35, fase=0.0):
    base = mob.get_center().copy()
    estado = {"t": fase}

    def up(m, dt):
        estado["t"] += dt * vel
        t = estado["t"]
        m.move_to(base + amp * np.array([np.sin(t), np.cos(t * 0.8), 0]))

    mob.add_updater(up)


def fondo_kawaii():
    lineas = VGroup()
    for x in np.arange(-4.5, 4.51, 1):
        lineas.add(Line([x, -8, 0], [x, 8, 0]))
    for y in range(-8, 9):
        lineas.add(Line([-4.5, y, 0], [4.5, y, 0]))
    lineas.set_stroke(GRID, width=1, opacity=0.7)
    halos = [halo(ROSA, 3.6, [-3.0, 4.8, 0]), halo(LAV, 4.2, [3.6, -1.0, 0]), halo(MENTA, 3.4, [-2.2, -5.8, 0])]
    for i, h in enumerate(halos):
        flotar(h, amp=0.3, vel=0.3 + 0.07 * i, fase=i * 2.0)
    return lineas, halos


# ───────────────────────── Imágenes PNG con fallback ─────────────────────
FALTANTES = set()
RUTAS_ASSETS = [ASSETS_COMUNES]


def _placeholder(nombre, alto, ancho):
    caja = RoundedRectangle(corner_radius=0.25, width=ancho, height=alto, fill_color=CARD, fill_opacity=0.55,
                            stroke_color=LAV, stroke_width=2, stroke_opacity=0.45)
    return VGroup(caja, T(nombre, 16, GRIS, font=FONT_CODE, maxw=ancho - 0.2).move_to(caja))


def imagen(nombre, alto, aspecto=0.8, requerido=True):
    """ImageMobject desde assets/ (del episodio o comunes); si no existe → recuadro discreto + aviso."""
    for carpeta in RUTAS_ASSETS:
        ruta = os.path.join(carpeta, nombre)
        if os.path.exists(ruta):
            try:
                im = ImageMobject(ruta)
                im.scale_to_fit_height(alto)
                if im.width > alto * 1.8:
                    im.scale_to_fit_width(alto * 1.8)
                return im
            except Exception:
                break
    if requerido:
        FALTANTES.add(nombre)
    return _placeholder(nombre, alto, alto * aspecto)


# ───────────────────────── Dibujos kawaii vectoriales ────────────────────
def fresa(s=1.0):
    pts = [(-0.55, 0.30), (-0.30, 0.52), (0.30, 0.52), (0.55, 0.30), (0.0, -0.62)]
    cuerpo = Polygon(*[np.array([x, y, 0]) for x, y in pts], fill_color=ROSA, fill_opacity=1,
                     stroke_width=0).round_corners(0.2)
    semillas = VGroup(*[
        Ellipse(width=0.07, height=0.12, fill_color=DURAZNO, fill_opacity=1, stroke_width=0).move_to([x, y, 0])
        for x, y in [(-0.27, 0.22), (0.03, 0.30), (0.29, 0.20), (-0.10, -0.02), (0.16, -0.06), (-0.02, -0.30)]])
    hojas = VGroup(*[
        Ellipse(width=0.34, height=0.14, fill_color=MENTA, fill_opacity=1, stroke_width=0).rotate(a).move_to([x, 0.55, 0])
        for a, x in [(0.5, -0.20), (0.0, 0.0), (-0.5, 0.20)]])
    tallo = RoundedRectangle(corner_radius=0.04, width=0.08, height=0.2, fill_color=MENTA, fill_opacity=1,
                             stroke_width=0).move_to([0, 0.68, 0])
    return VGroup(cuerpo, semillas, hojas, tallo).scale(s)


def _forma_corazon(alto, color, borde):
    f = lambda t: np.array([16 * np.sin(t) ** 3,
                            13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t), 0])
    h = ParametricFunction(f, t_range=[0, TAU, 0.05])
    h.set_fill(color, 1).set_stroke(borde, 4)
    h.scale_to_fit_height(alto).move_to(ORIGIN)
    return h


def corazon(vivo=True, alto=1.3):
    """Corazón kawaii: vivo (rosa, sonriente) o apagado (gris-lavanda, ojitos X)."""
    k = alto / 1.3
    if vivo:
        cuerpo = _forma_corazon(alto, ROSA, ROSA_D)
        brillo = Ellipse(width=0.22 * k, height=0.12 * k, fill_color="#FFFFFF", fill_opacity=0.65,
                         stroke_width=0).rotate(0.6).move_to([-0.33 * k, 0.33 * k, 0])
        ojos = VGroup(Dot([-0.2 * k, 0.02 * k, 0], radius=0.055 * k, color=TINTA),
                      Dot([0.2 * k, 0.02 * k, 0], radius=0.055 * k, color=TINTA))
        boca = Arc(radius=0.09 * k, start_angle=PI * 1.15, angle=PI * 0.7, color=TINTA,
                   stroke_width=4).move_to([0, -0.13 * k, 0])
        rubor = VGroup(*[Ellipse(width=0.17 * k, height=0.1 * k, fill_color="#FF7F9C", fill_opacity=0.5,
                                 stroke_width=0).move_to([x * k, -0.1 * k, 0]) for x in (-0.33, 0.33)])
        return VGroup(cuerpo, brillo, rubor, ojos, boca)
    cuerpo = _forma_corazon(alto, "#262B45", "#4A5078")
    xs = VGroup()
    for x in (-0.2, 0.2):
        d = 0.05 * k
        xs.add(VGroup(Line([x * k - d, 0.07 * k, 0], [x * k + d, -0.03 * k, 0]),
                      Line([x * k - d, -0.03 * k, 0], [x * k + d, 0.07 * k, 0])).set_stroke("#7A80A8", 4))
    boca = Arc(radius=0.08 * k, start_angle=PI * 0.15, angle=PI * 0.7, color="#7A80A8",
               stroke_width=4).move_to([0, -0.15 * k, 0])
    return VGroup(cuerpo, xs, boca)


def cara_fresi(expr="normal"):
    """Cara de la mascota 'Fresi' (coordenadas locales, centrada en el cuerpo)."""
    ojo = lambda x, y, r=0.045: Dot([x, y, 0], radius=r, color=TINTA)
    rub = lambda x: Ellipse(width=0.17, height=0.1, fill_color="#FF7F9C", fill_opacity=0.5,
                            stroke_width=0).move_to([x, -0.12, 0])
    sonrisa = lambda y=-0.1, r=0.09, a=0.7: Arc(radius=r, start_angle=PI * (1.5 - a / 2), angle=PI * a,
                                                color=TINTA, stroke_width=4).move_to([0, y, 0])
    g = VGroup()
    if expr == "normal":
        g.add(rub(-0.33), rub(0.33), ojo(-0.2, 0.05), ojo(0.2, 0.05), sonrisa())
    elif expr == "feliz":
        for x in (-0.2, 0.2):
            g.add(Arc(radius=0.07, start_angle=0, angle=PI, color=TINTA, stroke_width=5).move_to([x, 0.06, 0]))
        g.add(rub(-0.33), rub(0.33), sonrisa(-0.08, 0.14, 0.85))
    elif expr == "shock":
        for x in (-0.2, 0.2):
            g.add(Circle(radius=0.085, fill_color="#FFFFFF", fill_opacity=1, stroke_color=TINTA,
                         stroke_width=3).move_to([x, 0.06, 0]), ojo(x, 0.06, 0.03))
        g.add(Circle(radius=0.055, fill_color=TINTA, fill_opacity=1, stroke_width=0).move_to([0, -0.12, 0]),
              Ellipse(width=0.1, height=0.16, fill_color=LAV, fill_opacity=1, stroke_width=0).move_to([0.42, 0.22, 0]))
    elif expr == "enojo":
        g.add(ojo(-0.2, 0.04), ojo(0.2, 0.04),
              Line([-0.32, 0.2, 0], [-0.1, 0.12, 0], color=TINTA, stroke_width=5),
              Line([0.1, 0.12, 0], [0.32, 0.2, 0], color=TINTA, stroke_width=5),
              Arc(radius=0.1, start_angle=PI * 0.15, angle=PI * 0.7, color=TINTA, stroke_width=4).move_to([0, -0.14, 0]),
              VGroup(Line([0.34, 0.3, 0], [0.5, 0.42, 0]), Line([0.34, 0.42, 0], [0.5, 0.3, 0])).set_stroke("#F87171", 5))
    elif expr == "mareo":
        for x in (-0.2, 0.2):
            g.add(ParametricFunction(lambda t, x=x: np.array([x + 0.007 * t * np.cos(t), 0.06 + 0.007 * t * np.sin(t), 0]),
                                     t_range=[0, 4 * PI, 0.2], color=TINTA, stroke_width=3))
        g.add(ParametricFunction(lambda t: np.array([t, -0.12 + 0.025 * np.sin(t * 28), 0]), t_range=[-0.13, 0.13, 0.01],
                                 color=TINTA, stroke_width=4),
              Star(n=5, outer_radius=0.08, inner_radius=0.035, fill_color=DURAZNO, fill_opacity=1,
                   stroke_width=0).move_to([-0.45, 0.4, 0]),
              Star(n=5, outer_radius=0.06, inner_radius=0.025, fill_color=LAV, fill_opacity=1,
                   stroke_width=0).move_to([0.46, 0.32, 0]))
    elif expr == "llanto":
        for x in (-0.2, 0.2):
            g.add(Arc(radius=0.065, start_angle=PI, angle=PI, color=TINTA, stroke_width=5).move_to([x, 0.07, 0]),
                  Line([x, 0.0, 0], [x + (-0.03 if x < 0 else 0.03), -0.3, 0], color="#9ED0FF", stroke_width=7))
        g.add(Arc(radius=0.09, start_angle=PI * 0.15, angle=PI * 0.7, color=TINTA, stroke_width=4).move_to([0, -0.16, 0]))
    return g


class Mascota:
    """'Fresi', la fresita de la serie. m.grupo para mostrarla · m.expr('shock') devuelve la animación."""

    def __init__(self, expr="normal", s=1.0, pos=ORIGIN):
        self.s, self.pos = s, np.array(pos, dtype=float)
        pts = [(-0.55, 0.30), (-0.30, 0.52), (0.30, 0.52), (0.55, 0.30), (0.0, -0.62)]
        cuerpo = Polygon(*[np.array([x, y, 0]) for x, y in pts], fill_color=ROSA, fill_opacity=1,
                         stroke_color=ROSA_D, stroke_width=5).round_corners(0.2)
        semillas = VGroup(*[
            Ellipse(width=0.07, height=0.12, fill_color=DURAZNO, fill_opacity=1, stroke_width=0)
            .rotate(r).move_to([x, y, 0])
            for x, y, r in [(-0.38, 0.12, -0.3), (0.38, 0.12, 0.3), (-0.22, 0.38, -0.3), (0.22, 0.38, 0.3),
                            (0.0, 0.42, 0), (-0.2, -0.3, -0.3), (0.2, -0.3, 0.3), (0.0, -0.48, 0)]])
        hojas = VGroup(*[Ellipse(width=0.34, height=0.14, fill_color=MENTA, fill_opacity=1, stroke_color=MENTA_D,
                                 stroke_width=2).rotate(a).move_to([x, 0.55, 0])
                         for a, x in [(0.5, -0.20), (0.0, 0.0), (-0.5, 0.20)]])
        tallo = RoundedRectangle(corner_radius=0.04, width=0.08, height=0.2, fill_color=MENTA_D, fill_opacity=1,
                                 stroke_width=0).move_to([0, 0.68, 0])
        self.cuerpo = VGroup(cuerpo, semillas, hojas, tallo)
        self.cara = cara_fresi(expr)
        self.grupo = VGroup(self.cuerpo, self.cara)
        self.grupo.scale(s, about_point=ORIGIN).shift(self.pos)

    def _cara_nueva(self, expr):
        c = cara_fresi(expr)
        return c.scale(self.s, about_point=ORIGIN).shift(self.pos)

    def expr(self, nombre, run_time=0.35):
        return Transform(self.cara, self._cara_nueva(nombre), run_time=run_time)


# ───────────────────────── Piezas de interfaz ────────────────────────────
def chip(txt, color, w=1.9, size=26, mono=True):
    caja = RoundedRectangle(corner_radius=0.25, width=w, height=0.5, fill_color=color, fill_opacity=0.15,
                            stroke_color=color, stroke_width=2)
    t = T(txt, size, color, "BOLD", font=FONT_CODE if mono else FONT_UI, maxw=w - 0.3)
    return VGroup(caja, t.move_to(caja))


def pildora(txt, color, size=30, relleno=0.12, mono=False, maxw=7.4, alto=0.8, opaco=False):
    """Píldora de texto. opaco=True pone un fondo sólido detrás (para tapar lo que haya debajo)."""
    t = T(txt, size, color, "BOLD", font=FONT_CODE if mono else FONT_UI, maxw=maxw)
    caja = RoundedRectangle(corner_radius=alto / 2.3, width=t.width + 0.9, height=alto, fill_color=color,
                            fill_opacity=relleno, stroke_color=color, stroke_width=2)
    g = VGroup(caja, t.move_to(caja))
    if opaco:
        g.add_to_back(RoundedRectangle(corner_radius=alto / 2.3, width=caja.width, height=alto, fill_color=CARD,
                                       fill_opacity=1, stroke_width=0).move_to(caja))
    return g


def insignia_bool(valor, size=34, w=2.1):
    """Insignia True (verde menta) / False (rosa fresa)."""
    c = MENTA if valor else ROSA
    caja = RoundedRectangle(corner_radius=0.3, width=w, height=0.8, fill_color=c, fill_opacity=0.18,
                            stroke_color=c, stroke_width=3.5)
    return VGroup(caja, T("True" if valor else "False", size, c, "BOLD", font=FONT_CODE).move_to(caja))


def sello(texto, color=ROSA, size=34, angulo=-6):
    t = T(texto, size, color, "BOLD", font=FONT_CODE)
    c1 = RoundedRectangle(corner_radius=0.15, width=t.width + 0.6, height=t.height + 0.45, fill_color=color,
                          fill_opacity=0.12, stroke_color=color, stroke_width=5)
    c2 = RoundedRectangle(corner_radius=0.2, width=t.width + 0.8, height=t.height + 0.65, stroke_color=color,
                          stroke_width=1.5, fill_opacity=0)
    return VGroup(c2, c1, t).rotate(angulo * DEGREES)


def globo(texto, color=LAV, size=28, maxw=4.2):
    """Globo de diálogo con colita a la izquierda (hacia la mascota)."""
    t = T(texto, size, BG, "BOLD", maxw=maxw)
    caja = RoundedRectangle(corner_radius=0.3, width=t.width + 0.7, height=t.height + 0.5, fill_color=color,
                            fill_opacity=1, stroke_width=0)
    x = -caja.width / 2
    cola = Polygon([x + 0.02, 0.12, 0], [x - 0.3, -0.12, 0], [x + 0.02, -0.14, 0], fill_color=color,
                   fill_opacity=1, stroke_width=0)
    return VGroup(cola, caja, t.move_to(caja))


def consola(texto, color, y=-2.2, ancho=8.0, alto=0.95, etiqueta="consola", size=24):
    card = RoundedRectangle(corner_radius=0.28, width=ancho, height=alto, fill_color=CARD, fill_opacity=1,
                            stroke_color=color, stroke_width=2.5, stroke_opacity=0.7)
    lab = T(etiqueta, 17, GRIS, font=FONT_CODE).move_to(card.get_corner(UL) + np.array([0.7, -0.22, 0]))
    t = T(texto, size, color, "BOLD", font=FONT_CODE, maxw=ancho - 0.8).move_to(card.get_center() + DOWN * 0.1)
    return VGroup(card, lab, t).move_to([0, y, 0])


def insignia_error(color=ROSA, r=0.24):
    return VGroup(Circle(radius=r, fill_color=color, fill_opacity=1, stroke_width=0),
                  T("!", int(r * 130), BG, "BOLD"))


class TarjetaCodigo:
    """Editor de código con sintaxis resaltada y resaltado de línea (hl)."""

    def __init__(self, lineas, archivo="codigo.py", y_top=Y_CONTENIDO, ancho=8.0, size=28, alto_min=0,
                 pad_top=0.95, pad_bot=0.45):
        self.n, self.ancho, self.size = len(lineas), ancho, size
        self.codigo = fit(MarkupText("\n".join(lineas), font=FONT_CODE, font_size=size, color=TEXTO), ancho - 1.0)
        h = max(self.codigo.height + pad_top + pad_bot, alto_min)
        self.card = RoundedRectangle(corner_radius=0.35, width=ancho, height=h, fill_color=CARD, fill_opacity=1,
                                     stroke_color=LAV, stroke_width=1.5, stroke_opacity=0.25).move_to([0, y_top - h / 2, 0])
        top, bajo = self.card.get_top()[1], self.card.get_bottom()[1]
        self.dots = VGroup(*[Dot(radius=0.09, color=c) for c in (ROSA, DURAZNO, MENTA)]).arrange(RIGHT, buff=0.18)
        self.dots.move_to([-ancho / 2 + 0.8, top - 0.5, 0])
        self.nombre = T(archivo, 22, GRIS, font=FONT_CODE).next_to(self.dots, RIGHT, buff=0.3)
        self.codigo.move_to([0, ((top - pad_top) + (bajo + pad_bot)) / 2, 0]).align_to(np.array([-ancho / 2 + 0.55, 0, 0]), LEFT)
        self.codigo.set_z_index(3)
        self.paso = self.codigo.height / (self.n - 0.25)
        self.cima = self.codigo.get_top()[1]

    @property
    def marco(self):
        return VGroup(self.card, self.dots, self.nombre)

    @property
    def fondo_y(self):
        return self.card.get_bottom()[1]

    def y(self, i):
        return self.cima - self.paso * (i + 0.5)

    def hl(self, i, color, op=0.16):
        r = Rectangle(width=self.ancho - 0.4, height=self.paso * 0.92, fill_color=color, fill_opacity=op,
                      stroke_width=0)
        return r.move_to([0, self.y(i), 0]).set_z_index(1)

    def codigo_nuevo(self, lineas):
        """Misma posición, otro texto (para animar correcciones con FadeTransform)."""
        c = MarkupText("\n".join(lineas), font=FONT_CODE, font_size=self.size, color=TEXTO)
        fit(c, self.ancho - 1.0)
        c.align_to(self.codigo, LEFT).align_to(self.codigo, UP).set_z_index(3)
        return c


# ═══════════════════════════ ESCENA BASE ═════════════════════════════════
class StrawberryScene(Scene):
    EP = 0
    CARPETA = HERE
    DURACIONES = [8.0, 8.0, 8.0, 8.0, 8.0]

    # ───────── tiempos / sincronía ─────────
    def _cargar_tiempos(self):
        self.palabras = []
        try:
            with open(os.path.join(self.CARPETA, "tiempos.json"), encoding="utf-8") as f:
                segs = json.load(f)["segmentos"]
            self.dur = [s["duracion"] for s in segs]
            self.palabras = [s.get("palabras", []) for s in segs]
        except Exception:
            self.dur = list(self.DURACIONES)
            self.palabras = [[] for _ in self.dur]
        self.ini, acc = [], 0.0
        for d in self.dur:
            self.ini.append(acc)
            acc += d

    def _esperar_hasta(self, t):
        resto = t - self.renderer.time
        if resto > 0.02:
            self.wait(resto)

    def en(self, i, frac=0.0):
        """Espera hasta (inicio del bloque i) + frac × duración."""
        self._esperar_hasta(self.ini[i] + frac * self.dur[i])

    def en_p(self, i, palabra, n=0, frac=0.0, adelanto=0.1):
        """Espera hasta que la voz dice la n-ésima 'palabra' del bloque i (si no hay marcas, usa frac)."""
        objetivo = None
        coinc = [w for w in self.palabras[i] if _sin_acentos(w.get("texto", "")) == _sin_acentos(palabra)]
        if len(coinc) > n:
            objetivo = self.ini[i] + coinc[n]["t"] - adelanto
        if objetivo is None:
            objetivo = self.ini[i] + frac * self.dur[i]
        self._esperar_hasta(objetivo)

    def limpiar(self, run_time=0.5):
        extra = [m for m in self.mobjects if m not in self.base]
        if extra:
            self.play(*[FadeOut(m) for m in extra], run_time=run_time)

    def confeti(self, centro, n=18, radio=1.7, semilla=3, run_time=0.9, extra=()):
        rng = random.Random(semilla)
        piezas, anims = VGroup(), []
        for _ in range(n):
            forma = rng.choice([Circle(radius=0.06), Square(side_length=0.11),
                                Star(n=5, outer_radius=0.11, inner_radius=0.045)])
            forma.set_fill(rng.choice([ROSA, MENTA, LAV, DURAZNO]), 1).set_stroke(width=0).move_to(centro)
            piezas.add(forma)
            a, d = rng.uniform(0, TAU), rng.uniform(0.6, radio)
            anims.append(forma.animate.shift([d * np.cos(a), d * np.sin(a) + 0.4, 0]).rotate(rng.uniform(-3, 3))
                         .set_opacity(0))
        self.add(piezas)
        self.play(*extra, *anims, run_time=run_time)
        self.remove(piezas)

    # ───────── construcción ─────────
    def guion(self):
        raise NotImplementedError

    def construct(self):
        self.camera.background_color = BG
        RUTAS_ASSETS.insert(0, os.path.join(self.CARPETA, "assets"))
        self._cargar_tiempos()
        lineas, halos = fondo_kawaii()
        self.add(lineas, *halos)

        audio = os.path.join(self.CARPETA, "voz.mp3")
        if os.path.exists(audio):
            self.add_sound(audio)

        self.play(FadeIn(cabecera_marca(self.EP), shift=DOWN * 0.3), run_time=0.7)
        if os.environ.get("SAFE"):
            g = VGroup(*[DashedLine([-4.5, y, 0], [4.5, y, 0], color=ROSA, stroke_width=3) for y in (Y_SEGURO_ALTO, Y_SEGURO_BAJO)])
            self.add(g)
        self.base = list(self.mobjects)

        self.guion()
        self.wait(0.6)

        if FALTANTES:
            print("\n[assets] No encontré estos PNG (se usó un recuadro en su lugar): "
                  + ", ".join(sorted(FALTANTES)) + "\n         Ponlos en assets/ del episodio o en 01_fundamentos/assets_comunes/\n")