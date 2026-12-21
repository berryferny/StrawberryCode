# -*- coding: utf-8 -*-
"""
escena.py  ·  @strawberry_bits  ·  #StrawberryCode  ·  EP. 05: Cómo usar range() en Python

Flujo de trabajo (en este orden):
    1) python voz.py                                   -> voz.mp3 + tiempos.json
    2) manim -r 1080,1920 --fps 30 escena.py EP05Range
    3) python unir.py                                  -> EP05_final.mp4 (video + voz)

Ilustraciones: PNG con fondo transparente en  assets/  (ver assets/LEEME.txt).
Si falta alguno, se dibuja un recuadro discreto y el render NO truena.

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
ROSA = "#FDA4AF"
MENTA = "#86EFAC"
LAV = "#E9D5FF"
DURAZNO = "#FDE68A"
TEXTO = "#F4F1FA"
GRIS = "#8B90AE"
DIM = "#3A3F5C"
OP = "#9CA3C7"
NEON_NUCLEO = "#FFE4EA"

FONT_UI = "Plus Jakarta Sans"
FONT_CODE = "JetBrains Mono"

# Cada argumento de range() tiene su color fijo en TODO el episodio (código, chips, riel, resumen)
C_INICIO, C_FIN, C_SALTO = MENTA, ROSA, DURAZNO

N_CELDAS = 7                                   # el riel muestra los números 0..6
PASO_X = 1.15
XS = (np.arange(N_CELDAS) - (N_CELDAS - 1) / 2) * PASO_X


def _s(txt, color):
    return f'<span foreground="{color}">{txt}</span>'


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


# ───────────────────────── Imágenes PNG con fallback ─────────────────────
FALTANTES = set()


def _placeholder(nombre, alto, ancho):
    caja = RoundedRectangle(corner_radius=0.25, width=ancho, height=alto, fill_color=CARD, fill_opacity=0.55,
                            stroke_color=LAV, stroke_width=2, stroke_opacity=0.45)
    t = T(nombre, 16, GRIS, font=FONT_CODE, maxw=ancho - 0.2).move_to(caja)
    return VGroup(caja, t)


def imagen(nombre, alto, aspecto=0.8, requerido=True):
    """ImageMobject desde assets/<nombre>; si no existe → recuadro discreto (y aviso en consola)."""
    ruta = os.path.join(ASSETS, nombre)
    if os.path.exists(ruta):
        try:
            im = ImageMobject(ruta)
            im.scale_to_fit_height(alto)
            if im.width > alto * 1.8:
                im.scale_to_fit_width(alto * 1.8)
            return im
        except Exception:
            pass
    if requerido:
        FALTANTES.add(nombre)
    return _placeholder(nombre, alto, alto * aspecto)


def ticket(n, color):
    """Ticket de turno: usa assets/ticket_turno.png si existe; si no, una etiqueta vectorial."""
    ruta = os.path.join(ASSETS, "ticket_turno.png")
    if os.path.exists(ruta):
        try:
            im = ImageMobject(ruta)
            im.scale_to_fit_height(1.0)
            num = T(str(n), 34, BG, "BOLD", font=FONT_CODE).move_to(im)
            return Group(im, num)
        except Exception:
            pass
    caja = RoundedRectangle(corner_radius=0.2, width=1.0, height=0.95, fill_color=color, fill_opacity=0.16,
                            stroke_color=color, stroke_width=2.5)
    return VGroup(caja, T(str(n), 34, color, "BOLD", font=FONT_CODE).move_to(caja))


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


# ───────────────────────── Piezas del diagrama ───────────────────────────
def celda(n):
    caja = RoundedRectangle(corner_radius=0.18, width=1.0, height=1.0, fill_color=CARD, fill_opacity=1,
                            stroke_color=DIM, stroke_width=2.5)
    return VGroup(caja, T(str(n), 34, GRIS, "BOLD", font=FONT_CODE).move_to(caja))


def chip_arg(nombre, valor, color, activo):
    """Chip de argumento: activo (lo escribiste tú) o apagado (valor por defecto)."""
    caja = RoundedRectangle(corner_radius=0.28, width=2.55, height=1.05, fill_color=color,
                            fill_opacity=0.14 if activo else 0.04, stroke_color=color if activo else DIM,
                            stroke_width=2.5)
    et = T(nombre if activo else f"{nombre} (defecto)", 22, color if activo else GRIS, "BOLD", maxw=2.2)
    val = T(str(valor), 38, color if activo else GRIS, "BOLD", font=FONT_CODE)
    VGroup(et, val).arrange(DOWN, buff=0.06).move_to(caja)
    return VGroup(caja, et, val)


def markup_codigo(args):
    """for turno in range(...):  +  print(turno), con cada argumento en su color."""
    partes = _s(", ", OP).join(_s(str(v), c) for v, c in args)
    l1 = (_s("for", LAV) + " turno " + _s("in", LAV) + " " + _s("range", TEXTO) + _s("(", OP)
          + partes + _s("):", OP))
    l2 = "    " + _s("print", LAV) + _s("(", OP) + "turno" + _s(")", OP)
    return l1 + "\n" + l2


# ═══════════════════════════════ ESCENA ══════════════════════════════════
class EP05Range(Scene):

    # ───────── tiempos (sincronía con la voz) ─────────
    def cargar_tiempos(self):
        try:
            with open(os.path.join(AQUI, "tiempos.json"), encoding="utf-8") as f:
                self.dur = [s["duracion"] for s in json.load(f)["segmentos"]]
        except Exception:
            self.dur = [8.0, 8.0, 8.5, 8.5, 9.0]   # valores por defecto (~42 s)
        self.ini, acc = [], 0.0
        for d in self.dur:
            self.ini.append(acc)
            acc += d

    def en(self, i, frac=0.0):
        objetivo = self.ini[i] + frac * self.dur[i]
        resto = objetivo - self.renderer.time
        if resto > 0.02:
            self.wait(resto)

    def limpiar(self, run_time=0.45):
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
        txt = T("BERRYBITS.PY  •  EP. 05", 24, ROSA, "BOLD")
        pildora = RoundedRectangle(corner_radius=0.3, width=txt.width + 0.9, height=0.62,
                                   fill_color=ROSA, fill_opacity=0.12, stroke_color=ROSA, stroke_width=2)
        return VGroup(fila, VGroup(pildora, txt).move_to([0, 6.05, 0]))

    # ───────── construcción ─────────
    def construct(self):
        self.camera.background_color = BG
        self.cargar_tiempos()
        self.fondo()

        audio = os.path.join(AQUI, "voz.mp3")
        if os.path.exists(audio):
            self.add_sound(audio)

        self.play(FadeIn(self.cabecera(), shift=DOWN * 0.3), run_time=0.7)
        self.base = list(self.mobjects)

        self.seccion_intro()
        self.ejemplo(1, "Un número: solo el fin", 0, 3, 1, True, True, "Empieza en 0 y para antes del 3", LAV)
        self.ejemplo(2, "Dos números: inicio y fin", 1, 4, 1, False, True, "El 4 nunca se incluye", ROSA)
        self.ejemplo(3, "Tres números: con salto", 0, 6, 2, False, False, "Salta de 2 en 2:  0 · 2 · 4", DURAZNO)
        self.seccion_resumen()
        self.wait(0.35)

        if FALTANTES:
            print("\n[assets] No encontré estos PNG (se usó un recuadro en su lugar): "
                  + ", ".join(sorted(FALTANTES)) + f"\n         Colócalos en: {ASSETS}\n")

    # ───────── 1 · Intro: el puesto de malteadas ─────────
    def seccion_intro(self):
        titulo = T("¿Cómo usar range()?", 58, TEXTO, "BOLD", maxw=7.8, t2c={"range()": ROSA}).move_to([0, 4.55, 0])
        puesto = imagen("puesto_malteadas.png", 3.7, aspecto=1.25).move_to([0, 1.9, 0])

        codigo = MarkupText(
            _s("for", LAV) + " turno " + _s("in", LAV) + " " + _s("range", TEXTO) + _s("(", OP) + _s("...", GRIS)
            + _s("):", OP), font=FONT_CODE, font_size=34, color=TEXTO)
        fit(codigo, 6.8)
        card = RoundedRectangle(corner_radius=0.3, width=7.8, height=1.2, fill_color=CARD, fill_opacity=1,
                                stroke_color=LAV, stroke_width=1.5, stroke_opacity=0.3).move_to([0, -1.3, 0])
        codigo.move_to(card)

        xs = [-3.0, -1.5, 0.0, 1.5, 3.0]
        cols = [ROSA, MENTA, DURAZNO, LAV, ROSA]
        tickets = [ticket(n, cols[n]).move_to([x, -3.3, 0]) for n, x in enumerate(xs)]

        self.en(0, 0.04)
        self.play(Write(titulo), run_time=0.9)
        self.en(0, 0.22)
        self.play(FadeIn(puesto, shift=UP * 0.25), run_time=0.8)
        self.en(0, 0.50)
        self.play(FadeIn(card, shift=UP * 0.2), FadeIn(codigo, shift=UP * 0.2), run_time=0.6)
        self.en(0, 0.68)
        self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.3) for t in tickets], lag_ratio=0.22), run_time=1.5)
        self.en(0, 1.0)

    # ───────── 2-4 · Un ejemplo de range(): código + argumentos + riel + vasos ─────────
    def ejemplo(self, seg, subtxt, ini, fin, salto, ini_def, salto_def, nota_txt, nota_color):
        self.limpiar()
        lit = list(range(ini, fin, salto))
        c_lit = {1: ROSA, 2: MENTA, 3: DURAZNO}[seg]   # color de las celdas encendidas en cada ejemplo

        # subtítulo + código
        sub = T(subtxt, 40, LAV, "BOLD", maxw=7.8).move_to([0, 4.8, 0])
        if ini_def and salto_def:
            args = [(fin, C_FIN)]
        elif salto_def:
            args = [(ini, C_INICIO), (fin, C_FIN)]
        else:
            args = [(ini, C_INICIO), (fin, C_FIN), (salto, C_SALTO)]
        codigo = MarkupText(markup_codigo(args), font=FONT_CODE, font_size=36, color=TEXTO)
        fit(codigo, 7.0)
        card = RoundedRectangle(corner_radius=0.35, width=8.0, height=codigo.height + 0.9, fill_color=CARD,
                                fill_opacity=1, stroke_color=LAV, stroke_width=1.5,
                                stroke_opacity=0.3).move_to([0, 3.3, 0])
        codigo.move_to(card)

        # chips de argumentos (apagados = valores por defecto)
        chips = VGroup(chip_arg("inicio", ini, C_INICIO, not ini_def),
                       chip_arg("fin", fin, C_FIN, True),
                       chip_arg("salto", salto, C_SALTO, not salto_def))
        chips.arrange(RIGHT, buff=0.25).move_to([0, 1.45, 0])

        # riel numérico 0..6
        celdas = [celda(n).move_to([x, -0.35, 0]) for n, x in enumerate(XS)]
        riel = VGroup(*celdas)

        # vasos de cada turno (uno bajo cada celda encendida)
        vasos = {n: imagen("vaso_fresa.png", 1.6).move_to([XS[n], -2.55, 0]) for n in lit}

        nota = T(nota_txt, 34, nota_color, "BOLD", maxw=7.2)
        pill = VGroup(RoundedRectangle(corner_radius=0.35, width=nota.width + 0.9, height=0.85,
                                       fill_color=nota_color, fill_opacity=0.12, stroke_color=nota_color,
                                       stroke_width=2), nota).move_to([0, -4.55, 0])

        # 1) título + código
        self.en(seg, 0.03)
        self.play(FadeIn(sub, shift=DOWN * 0.2), FadeIn(card, shift=UP * 0.2), FadeIn(codigo, shift=UP * 0.2),
                  run_time=0.6)
        # 2) argumentos
        self.en(seg, 0.20)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.2) for c in chips], lag_ratio=0.2), run_time=0.8)
        # 3) riel
        self.en(seg, 0.33)
        self.play(LaggedStart(*[FadeIn(c, shift=UP * 0.15) for c in celdas], lag_ratio=0.06), run_time=0.7)
        # 4) cada número del range se enciende y sale un vaso
        previo = None
        for k, n in enumerate(lit):
            self.en(seg, 0.42 + 0.30 * k / max(1, len(lit)))
            anims = [celdas[n][0].animate.set_fill(c_lit, 0.25).set_stroke(c_lit, 3.5),
                     celdas[n][1].animate.set_color(TEXTO),
                     FadeIn(vasos[n], shift=UP * 0.3)]
            if salto > 1 and previo is not None:
                salto_arco = ArcBetweenPoints(celdas[previo].get_top() + UP * 0.05,
                                              celdas[n].get_top() + UP * 0.05, angle=-PI / 2.2,
                                              color=C_SALTO, stroke_width=5).add_tip(tip_length=0.2)
                etq = T(f"+{salto}", 26, C_SALTO, "BOLD", font=FONT_CODE).move_to(
                    (celdas[previo].get_top() + celdas[n].get_top()) / 2 + UP * 0.72)
                anims += [Create(salto_arco), FadeIn(etq)]
            self.play(*anims, run_time=0.5)
            previo = n
        # 5) el fin nunca entra
        self.en(seg, 0.76)
        stop = fin if fin < N_CELDAS else None
        anims = []
        for n in range(N_CELDAS):
            if n not in lit and n != stop:
                anims.append(celdas[n].animate.set_opacity(0.35))
        if stop is not None:
            c = celdas[stop]
            x = Cross(c[0], stroke_color=ROSA, stroke_width=6).scale(0.55)
            anims += [c[0].animate.set_fill(ROSA, 0.08).set_stroke(ROSA, 3), c[1].animate.set_color(ROSA), Create(x)]
        self.play(*anims, run_time=0.6)
        # 6) nota
        self.en(seg, 0.87)
        self.play(FadeIn(pill, shift=UP * 0.2), run_time=0.5)
        self.en(seg, 1.0)

    # ───────── 5 · Resumen + cierre ─────────
    def seccion_resumen(self):
        self.limpiar()
        titulo = T("Recuerda", 54, TEXTO, "BOLD").move_to([0, 4.85, 0])

        firma = MarkupText(_s("range", TEXTO) + _s("(", OP) + _s("inicio", C_INICIO) + _s(",", OP) + " "
                           + _s("fin", C_FIN) + _s(",", OP) + " " + _s("salto", C_SALTO) + _s(")", OP),
                           font=FONT_CODE, font_size=38, color=TEXTO)
        fit(firma, 7.0)
        caja_firma = RoundedRectangle(corner_radius=0.35, width=8.0, height=1.3, fill_color=CARD, fill_opacity=1,
                                      stroke_color=LAV, stroke_width=1.5, stroke_opacity=0.3).move_to([0, 3.3, 0])
        firma.move_to(caja_firma)

        def fila(etq, desc, color, y):
            caja = RoundedRectangle(corner_radius=0.35, width=8.0, height=1.6, fill_color=CARD, fill_opacity=1,
                                    stroke_color=color, stroke_width=2.5)
            chip = RoundedRectangle(corner_radius=0.22, width=2.4, height=0.85, fill_color=color,
                                    fill_opacity=0.16, stroke_color=color, stroke_width=2)
            t_etq = T(etq, 34, color, "BOLD", font=FONT_CODE, maxw=2.1)
            badge = VGroup(chip, t_etq.move_to(chip)).move_to(caja.get_left() + RIGHT * 1.6)
            t_desc = T(desc, 34, TEXTO, "BOLD", maxw=4.3).next_to(badge, RIGHT, buff=0.4)
            return VGroup(caja, badge, t_desc).move_to([0, y, 0])

        f1 = fila("inicio", "por defecto: 0", C_INICIO, 1.3)
        f2 = fila("fin", "nunca se incluye", C_FIN, -0.65)
        f3 = fila("salto", "por defecto: 1", C_SALTO, -2.6)

        fresa_cta = fresa(0.8)
        cta_txt = VGroup(T("Sígueme para más", 32, TEXTO, "BOLD"),
                         T("#StrawberryCode", 36, ROSA, "BOLD")).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        cta = VGroup(fresa_cta, cta_txt).arrange(RIGHT, buff=0.4).move_to([0, -4.6, 0])

        self.en(4, 0.02)
        self.play(FadeIn(titulo, shift=DOWN * 0.2), FadeIn(caja_firma), FadeIn(firma, shift=UP * 0.2), run_time=0.45)
        self.en(4, 0.14)
        self.play(FadeIn(f1, shift=UP * 0.2), run_time=0.45)
        self.en(4, 0.31)
        self.play(FadeIn(f2, shift=UP * 0.2), run_time=0.45)
        self.en(4, 0.48)
        self.play(FadeIn(f3, shift=UP * 0.2), run_time=0.45)
        self.en(4, 0.67)
        self.play(FadeIn(cta, shift=UP * 0.2), run_time=0.5)
        self.play(Wiggle(fresa_cta, scale_value=1.15, rotation_angle=0.08 * TAU), run_time=0.8)
        self.en(4, 1.0)