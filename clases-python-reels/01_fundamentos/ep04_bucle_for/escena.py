# -*- coding: utf-8 -*-
"""
escena.py  ·  @strawberry_bits  ·  #StrawberryCode  ·  EP. 04: El bucle for en Python

Flujo de trabajo (en este orden):
    1) python voz.py                        -> voz.mp3 + tiempos.json
    2) manim escena.py EP04BucleFor

Si no existe tiempos.json / voz.mp3 la escena se renderiza igual con duraciones por defecto.

Ilustraciones: coloca tus PNG (fondo transparente) en  assets/  (ver assets/LEEME.txt).
Si falta alguno, se dibuja un recuadro discreto con su nombre y el render no truena.

Fuentes del sistema:  Plus Jakarta Sans  ·  JetBrains Mono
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
ASSETS = os.path.join(AQUI, "assets")

# ───────────────────────── Paleta "kawaii tech" nocturna ─────────────────
BG = "#0E101A"
GRID = "#1E2235"
CARD = "#161929"
ROSA = "#FDA4AF"      # rosa fresa
MENTA = "#86EFAC"
LAV = "#E9D5FF"
DURAZNO = "#FDE68A"
TEXTO = "#F4F1FA"
GRIS = "#8B90AE"
DIM = "#3A3F5C"
OP = "#9CA3C7"
NEON_NUCLEO = "#FFE4EA"   # centro casi blanco-rosado del neón

FONT_UI = "Plus Jakarta Sans"
FONT_CODE = "JetBrains Mono"

SABORES = ["fresa", "mango", "uva"]
COLORES = [ROSA, DURAZNO, LAV]                       # acento de cada sabor
TONO_FALLBACK = {"fresa": 0, "mango": 55, "uva": -80}  # grados de giro de tono si falta vaso_<sabor>.png


# ───────────────────────── Código mostrado en el editor ──────────────────
def _s(txt, color):
    return f'<span foreground="{color}">{txt}</span>'


LINEAS_CODIGO = [
    _s("sabores", TEXTO) + " " + _s("=", OP) + " " + _s("[", OP)
    + _s('"fresa"', MENTA) + _s(",", OP) + " " + _s('"mango"', MENTA) + _s(",", OP) + " " + _s('"uva"', MENTA)
    + _s("]", OP),                                                                    # 0
    "",                                                                               # 1
    _s("for", ROSA) + " " + _s("sabor", DURAZNO) + " " + _s("in", ROSA) + " sabores" + _s(":", OP),  # 2
    "    " + _s("print", LAV) + _s("(", OP) + _s('"Preparando:"', MENTA) + _s(",", OP) + " "
    + _s("sabor", DURAZNO) + _s(")", OP),                                             # 3
]
AJUSTE_Y_LINEAS = 0.0   # si el resaltado queda un pelín arriba/abajo, mueve este valor


# ───────────────────────── Utilidades de texto ───────────────────────────
def fit(m, ancho_max):
    if m.width > ancho_max:
        m.scale_to_fit_width(ancho_max)
    return m


def T(s, size=36, color=TEXTO, weight="NORMAL", font=FONT_UI, maxw=None, t2c=None):
    kw = {"t2c": t2c} if t2c else {}
    t = Text(s, font=font, font_size=size, color=color, weight=weight, **kw)
    return fit(t, maxw) if maxw else t


def neon(txt, size=34, color=ROSA):
    """Texto estilo luz neón: núcleo claro + capas de resplandor que 'respiran'."""
    nucleo = Text(txt, font=FONT_UI, font_size=size, weight="BOLD", color=NEON_NUCLEO)
    nucleo.set_stroke(color, width=1.4, opacity=1)
    capas = VGroup()
    for w, o in [(16, 0.04), (10, 0.07), (6, 0.12), (3, 0.22)]:
        c = nucleo.copy().set_fill(color, opacity=0).set_stroke(color, width=w, opacity=o)
        capas.add(c)
    base = [c.get_stroke_opacity() for c in capas]
    estado = {"t": 0.0}

    def respirar(m, dt):
        estado["t"] += dt
        k = 0.85 + 0.15 * np.sin(estado["t"] * 2.4)
        for c, o in zip(capas, base):
            c.set_stroke(opacity=o * k)

    capas.add_updater(respirar)
    return VGroup(capas, nucleo)


def halo(color, radio, pos):
    n = 12
    g = VGroup(*[
        Circle(radius=radio * (1 - i / n)).set_fill(color, opacity=0.016).set_stroke(width=0)
        for i in range(n)
    ])
    return g.move_to(pos)


def flotar(mob, amp=0.25, vel=0.35, fase=0.0):
    base = mob.get_center().copy()
    estado = {"t": fase}

    def up(m, dt):
        estado["t"] += dt * vel
        t = estado["t"]
        m.move_to(base + amp * np.array([np.sin(t), np.cos(t * 0.8), 0]))

    mob.add_updater(up)


# ───────────────────────── Imágenes PNG con fallback ─────────────────────
FALTANTES = set()


def _tintar(ruta, grados):
    """Gira el tono de un PNG (sirve de 'vaso de mango/uva' si solo hay vaso_fresa.png)."""
    from PIL import Image
    img = Image.open(ruta).convert("RGBA")
    alfa = img.split()[3]
    hsv = np.array(img.convert("RGB").convert("HSV"), dtype=np.int16)
    hsv[..., 0] = (hsv[..., 0] + int(grados * 255 / 360)) % 256
    rgb = Image.fromarray(hsv.astype(np.uint8), mode="HSV").convert("RGB")
    rgb.putalpha(alfa)
    return np.array(rgb)


def _placeholder(nombre, alto, ancho):
    caja = RoundedRectangle(corner_radius=0.25, width=ancho, height=alto, fill_color=CARD, fill_opacity=0.55,
                            stroke_color=LAV, stroke_width=2, stroke_opacity=0.45)
    t = T(nombre, 16, GRIS, font=FONT_CODE, maxw=ancho - 0.2).move_to(caja)
    return VGroup(caja, t)


def imagen(nombre, alto, aspecto=0.8, hue=0):
    """ImageMobject desde assets/<nombre>; si no existe → recuadro discreto (y aviso en consola)."""
    ruta = os.path.join(ASSETS, nombre)
    if os.path.exists(ruta):
        try:
            fuente = ruta
            if hue:
                try:
                    fuente = _tintar(ruta, hue)
                except Exception:
                    fuente = ruta
            im = ImageMobject(fuente)
            im.scale_to_fit_height(alto)
            if im.width > alto * 1.6:
                im.scale_to_fit_width(alto * 1.6)
            return im
        except Exception:
            pass
    FALTANTES.add(nombre)
    return _placeholder(nombre, alto, alto * aspecto)


def vaso(sabor, alto):
    """vaso_<sabor>.png → si falta, vaso_fresa.png con otro tono → si falta, recuadro."""
    if os.path.exists(os.path.join(ASSETS, f"vaso_{sabor}.png")):
        return imagen(f"vaso_{sabor}.png", alto)
    if os.path.exists(os.path.join(ASSETS, "vaso_fresa.png")):
        return imagen("vaso_fresa.png", alto, hue=TONO_FALLBACK.get(sabor, 0))
    return imagen(f"vaso_{sabor}.png", alto)


# ───────────────────────── Elementos vectoriales mínimos ─────────────────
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


def chip(txt, color, w=1.9):
    caja = RoundedRectangle(corner_radius=0.25, width=w, height=0.5, fill_color=color, fill_opacity=0.15,
                            stroke_color=color, stroke_width=2)
    return VGroup(caja, T(txt, 26, color, "BOLD", font=FONT_CODE, maxw=w - 0.3).move_to(caja))


def insignia(n, color=DURAZNO):
    return VGroup(Circle(radius=0.26, fill_color=color, fill_opacity=1, stroke_width=0),
                  T(str(n), 28, BG, "BOLD"))


# ═══════════════════════════════ ESCENA ══════════════════════════════════
class EP04BucleFor(Scene):

    # ───────── tiempos (sincronía con la voz) ─────────
    def cargar_tiempos(self):
        try:
            with open(os.path.join(AQUI, "tiempos.json"), encoding="utf-8") as f:
                self.dur = [s["duracion"] for s in json.load(f)["segmentos"]]
        except Exception:
            self.dur = [10.5, 7.5, 12.0, 7.0, 11.0]
        self.ini, acc = [], 0.0
        for d in self.dur:
            self.ini.append(acc)
            acc += d

    def en(self, i, frac=0.0):
        objetivo = self.ini[i] + frac * self.dur[i]
        resto = objetivo - self.renderer.time
        if resto > 0.02:
            self.wait(resto)

    def limpiar(self, run_time=0.55):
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
        handle = neon("@strawberry_bits", 34)
        fila = VGroup(icono, handle).arrange(RIGHT, buff=0.25).move_to([0, 7.0, 0])
        txt = T("BERRYBITS.PY  •  EP. 04", 24, ROSA, "BOLD")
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
        self.base = list(self.mobjects)

        self.seccion_intro()
        self.seccion_editor()
        self.seccion_vueltas()
        self.seccion_resultado()
        self.seccion_resumen()
        self.wait(0.4)

        if FALTANTES:
            print("\n[assets] No encontré estos PNG (se usó un recuadro en su lugar): "
                  + ", ".join(sorted(FALTANTES)) + f"\n         Colócalos en: {ASSETS}\n")

    # ───────── 1 · Analogía: a mano vs. con for ─────────
    def seccion_intro(self):
        titulo = T("El bucle for en Python", 60, TEXTO, "BOLD", maxw=7.8, t2c={"for": ROSA}).move_to([0, 4.75, 0])
        self.play(Write(titulo), run_time=1.15)

        chip_a = chip("a mano", LAV).move_to([-3.2, 3.55, 0])
        xs_a = [-2.4, 0.0, 2.4]
        vasos_a = [imagen("vaso_fresa.png", 2.0).move_to([x, 2.1, 0]) for x in xs_a]
        marcas = [insignia(i + 1).move_to(v.get_center() + np.array([0.75, 0.9, 0])) for i, v in enumerate(vasos_a)]
        self.play(FadeIn(chip_a, shift=RIGHT * 0.2), run_time=0.45)
        for i, f in enumerate([0.08, 0.20, 0.32]):
            self.en(0, f)
            self.play(FadeIn(vasos_a[i], shift=UP * 0.3), GrowFromCenter(marcas[i]), run_time=0.55)

        self.en(0, 0.52)
        chip_b = chip("con for", ROSA).move_to([-3.1, 0.15, 0])
        centro_lazo = np.array([-1.55, 0.15, 0])
        lazo = Arc(radius=0.3, start_angle=PI * 0.2, angle=PI * 1.6, color=ROSA, stroke_width=6)
        lazo.add_tip(tip_length=0.2).move_to(centro_lazo)
        lazo.add_updater(lambda m, dt: m.rotate(dt * 2.0, about_point=centro_lazo))
        canasta = imagen("canasta_fresas.png", 2.0, aspecto=1.1).move_to([-3.4, -2.0, 0])
        xs_b = [-1.0, 1.2, 3.4]
        vasos_b = [imagen("vaso_fresa.png", 1.7).move_to([x, -2.0, 0]) for x in xs_b]

        self.play(FadeIn(chip_b, shift=RIGHT * 0.2), FadeIn(lazo), FadeIn(canasta, shift=UP * 0.3), run_time=0.7)
        self.en(0, 0.72)
        self.play(LaggedStart(*[FadeIn(v, shift=UP * 0.3) for v in vasos_b], lag_ratio=0.25), run_time=1.1)

        self.en(0, 0.88)
        regla_txt = T("mismo paso · cada elemento", 30, LAV, "BOLD")
        regla = VGroup(RoundedRectangle(corner_radius=0.35, width=regla_txt.width + 0.9, height=0.8, fill_color=LAV,
                                        fill_opacity=0.12, stroke_color=LAV, stroke_width=2),
                       regla_txt).move_to([0, -4.5, 0])
        self.play(FadeIn(regla, shift=UP * 0.2), run_time=0.55)
        self.en(0, 1.0)
        lazo.clear_updaters()

    # ───────── 2 · Editor de código + lista de sabores ─────────
    def seccion_editor(self):
        self.limpiar()

        codigo = MarkupText("\n".join(LINEAS_CODIGO), font=FONT_CODE, font_size=30, color=TEXTO)
        fit(codigo, 6.9)
        card = RoundedRectangle(corner_radius=0.35, width=8.0, height=codigo.height + 1.5, fill_color=CARD,
                                fill_opacity=1, stroke_color=LAV, stroke_width=1.5, stroke_opacity=0.25)
        card.move_to([0, 4.9 - card.height / 2, 0])
        top, cb = card.get_top()[1], card.get_bottom()[1]
        codigo.move_to(card.get_center() + DOWN * 0.45)
        codigo.align_to(np.array([-3.5, 0, 0]), LEFT)
        codigo.set_z_index(3)

        dots = VGroup(*[Dot(radius=0.09, color=c) for c in (ROSA, DURAZNO, MENTA)]).arrange(RIGHT, buff=0.18)
        dots.move_to([-3.2, top - 0.5, 0])
        nombre = T("bucle_for.py", 24, GRIS, font=FONT_CODE).next_to(dots, RIGHT, buff=0.35)

        paso = codigo.height / (len(LINEAS_CODIGO) - 0.25)
        cima = codigo.get_top()[1]
        self.y_linea = lambda i: cima - paso * (i + 0.5) + AJUSTE_Y_LINEAS

        def resaltado(i, color, op=0.16):
            r = Rectangle(width=7.6, height=paso * 0.92, fill_color=color, fill_opacity=op, stroke_width=0)
            return r.move_to([0, self.y_linea(i), 0]).set_z_index(1)

        cards_y = cb - 1.95
        var_y = cards_y - 2.55
        term_y = var_y - 1.8
        xs = [-2.7, 0.0, 2.7]
        self.tarjetas = []
        for sab, col, x in zip(SABORES, COLORES, xs):
            caja = RoundedRectangle(corner_radius=0.3, width=2.5, height=2.7, fill_color=CARD, fill_opacity=1,
                                    stroke_color=DIM, stroke_width=2.5)
            img = vaso(sab, 1.5).move_to(caja.get_center() + UP * 0.35)
            lbl = T(f'"{sab}"', 26, col, "BOLD", font=FONT_CODE).move_to(caja.get_bottom() + UP * 0.38)
            self.tarjetas.append(Group(caja, img, lbl).move_to([x, cards_y, 0]))

        self.var_y = var_y
        self.var_caja = RoundedRectangle(corner_radius=0.3, width=7.6, height=0.9, fill_color=CARD, fill_opacity=1,
                                         stroke_color=LAV, stroke_width=1.5, stroke_opacity=0.3).move_to([0, var_y, 0])
        self.vuelta_txt = self._vuelta_mk(0)
        self.var_txt = self._var_mk(None)

        self.term = RoundedRectangle(corner_radius=0.3, width=8.0, height=1.8, fill_color=CARD, fill_opacity=1,
                                     stroke_color=LAV, stroke_width=1.5, stroke_opacity=0.25).move_to([0, term_y, 0])
        self.term_y = term_y
        self.term_lineas = []
        self.hl = resaltado(2, ROSA)
        self.resaltado = resaltado
        self.codigo = codigo

        self.play(FadeIn(card, shift=UP * 0.3), FadeIn(dots), FadeIn(nombre), run_time=0.7)
        self.play(Write(codigo), run_time=1.75)

        hl0 = resaltado(0, MENTA)
        self.play(FadeIn(hl0), run_time=0.45)
        self.en(1, 0.35)
        self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.25) for t in self.tarjetas], lag_ratio=0.25), run_time=1.15)
        self.play(FadeOut(hl0), FadeIn(self.var_caja), FadeIn(self.vuelta_txt), FadeIn(self.var_txt),
                  FadeIn(self.term), run_time=0.65)
        self.en(1, 1.0)

    def _var_mk(self, sabor, color=ROSA):
        valor = _s("?", GRIS) if sabor is None else _s(f'"{sabor}"', MENTA)
        t = MarkupText(_s("sabor", DURAZNO) + " " + _s("=", OP) + " " + valor,
                       font=FONT_CODE, font_size=30, color=TEXTO)
        return t.move_to([1.2, self.var_y, 0])

    def _vuelta_mk(self, n):
        t = T(f"vuelta {n}", 28, ROSA, "BOLD", font=FONT_UI)
        return t.move_to([-2.4, self.var_y, 0])

    # ───────── 3 · Las tres vueltas ─────────
    def seccion_vueltas(self):
        self.en(2, 0.02)
        self.play(FadeIn(self.hl), run_time=0.3)

        def vuelta(i):
            sab, col, tarj = SABORES[i], COLORES[i], self.tarjetas[i]
            nuevo_var, nueva_vuelta = self._var_mk(sab), self._vuelta_mk(i + 1)

            self.play(FadeOut(self.var_txt), FadeOut(self.vuelta_txt), run_time=0.2)

            self.play(
                self.hl.animate.move_to([0, self.y_linea(2), 0]).set_fill(ROSA, 0.16),
                tarj[0].animate.set_stroke(col, 4),
                tarj.animate.shift(UP * 0.15),
                FadeIn(nuevo_var),
                FadeIn(nueva_vuelta),
                run_time=0.5,
            )
            self.var_txt, self.vuelta_txt = nuevo_var, nueva_vuelta

            linea = MarkupText(_s("&gt;", ROSA) + f"  Preparando: {sab}", font=FONT_CODE, font_size=28, color=col)
            linea.align_to(np.array([-3.5, 0, 0]), LEFT).set_y(self.term_y + 0.5 - 0.5 * i)
            self.term_lineas.append(linea)
            self.play(
                self.hl.animate.move_to([0, self.y_linea(3), 0]).set_fill(MENTA, 0.16),
                tarj[1].animate.scale(1.12),
                FadeIn(linea, shift=RIGHT * 0.25),
                run_time=0.55,
            )

            self.play(
                tarj[0].animate.set_stroke(DIM, 2.5),
                tarj[1].animate.scale(1 / 1.12),
                tarj.animate.shift(DOWN * 0.15),
                run_time=0.3,
            )

        for i, f in enumerate([0.04, 0.35, 0.66]):
            self.en(2, f)
            vuelta(i)
        self.en(2, 1.0)

    # ───────── 4 · Resultado ─────────
    def seccion_resultado(self):
        self.en(3, 0.02)
        pill_txt = T("3 vueltas  ·  2 líneas de código", 30, MENTA, "BOLD", maxw=6.8)
        pill = VGroup(RoundedRectangle(corner_radius=0.35, width=pill_txt.width + 0.9, height=0.9, fill_color=MENTA,
                                       fill_opacity=0.12, stroke_color=MENTA, stroke_width=2),
                      pill_txt).move_to([0, self.var_y, 0])
        self.play(FadeOut(self.hl), FadeOut(self.var_caja), FadeOut(self.var_txt), FadeOut(self.vuelta_txt),
                  FadeIn(pill, shift=UP * 0.2), run_time=0.65)
        self.en(3, 0.25)
        self.play(LaggedStart(*[Indicate(l, color=c, scale_factor=1.06)
                                for l, c in zip(self.term_lineas, COLORES)], lag_ratio=0.5), run_time=1.8)
        self.en(3, 1.0)

    # ───────── 5 · Resumen + cierre ─────────
    def seccion_resumen(self):
        self.limpiar()
        titulo = T("Recuerda", 54, TEXTO, "BOLD").move_to([0, 4.85, 0])

        def tarjeta(kw, texto, color, y, mono=True):
            caja = RoundedRectangle(corner_radius=0.35, width=8.0, height=1.8, fill_color=CARD, fill_opacity=1,
                                    stroke_color=color, stroke_width=2.5)
            pastilla = RoundedRectangle(corner_radius=0.25, width=2.3, height=0.9, fill_color=color,
                                        fill_opacity=0.16, stroke_color=color, stroke_width=2)
            kw_t = T(kw, 38, color, "BOLD", font=FONT_CODE if mono else FONT_UI, maxw=2.0)
            chipv = VGroup(pastilla, kw_t.move_to(pastilla)).move_to(caja.get_left() + RIGHT * 1.55)
            desc = T(texto, 36, TEXTO, "BOLD", maxw=4.2).next_to(chipv, RIGHT, buff=0.4)
            return VGroup(caja, chipv, desc).move_to([0, y, 0])

        c1 = tarjeta("for", "recorre una lista", ROSA, 3.0)
        c2 = tarjeta("sangría", "se repite cada vuelta", DURAZNO, 0.8, mono=False)
        c3 = tarjeta("range()", "cuenta N veces", MENTA, -1.4)

        regla_txt = T("range(3)  →  0, 1, 2", 32, LAV, "BOLD", font=FONT_CODE)
        regla = VGroup(RoundedRectangle(corner_radius=0.35, width=regla_txt.width + 0.9, height=0.8, fill_color=LAV,
                                        fill_opacity=0.12, stroke_color=LAV, stroke_width=2),
                       regla_txt).move_to([0, -3.15, 0])

        fresa_cta = fresa(0.8)
        cta_txt = VGroup(T("Sígueme para más", 32, TEXTO, "BOLD"),
                         T("#StrawberryCode", 36, ROSA, "BOLD")).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        cta = VGroup(fresa_cta, cta_txt).arrange(RIGHT, buff=0.4).move_to([0, -4.95, 0])

        self.en(4, 0.04)
        self.play(FadeIn(titulo, shift=DOWN * 0.2), FadeIn(c1, shift=UP * 0.3), run_time=0.75)
        self.en(4, 0.24)
        self.play(FadeIn(c2, shift=UP * 0.3), run_time=0.7)
        self.en(4, 0.46)
        self.play(FadeIn(c3, shift=UP * 0.3), run_time=0.7)
        self.en(4, 0.62)
        self.play(FadeIn(regla, shift=UP * 0.2), run_time=0.7)
        self.en(4, 0.80)
        self.play(FadeIn(cta, shift=UP * 0.3), run_time=0.7)
        self.play(Wiggle(fresa_cta, scale_value=1.15, rotation_angle=0.08 * TAU), run_time=0.9)
        self.en(4, 1.0)