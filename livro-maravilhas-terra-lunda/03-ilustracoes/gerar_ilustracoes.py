#!/usr/bin/env python3
"""Ilustrações para colorir de As Maravilhas da Terra Lunda.

Cada PNG tem 1748 x 2480 px (A5 a 300 dpi) e é 1 bit: só preto e branco puro.
O desenho faz-se com o dobro da resolução e reduz-se com LANCZOS.
Depois, o limiar de 128 elimina os tons de cinzento.

Execução: python3 gerar_ilustracoes.py
"""
import math
import os

from PIL import Image, ImageChops, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
PNG_DIR = os.path.join(HERE, "png")
os.makedirs(PNG_DIR, exist_ok=True)

UW, UH = 1000.0, 1418.9          # unidades de desenho (proporção A5)
PX_W, PX_H = 1748, 2480          # A5 a 300 dpi
SS = 2                           # sobreamostragem
S = PX_W * SS / UW               # píxeis de render por unidade
T = 13.0                         # espessura do contorno, em unidades


class Tela:
    def __init__(self):
        self.im = Image.new("L", (PX_W * SS, PX_H * SS), 255)
        self.d = ImageDraw.Draw(self.im)

    def _p(self, pts):
        return [(x * S, y * S) for (x, y) in pts]

    def disco(self, cx, cy, r, v=255):
        self.d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=v)

    def elipse(self, cx, cy, rx, ry, v=255, t=T):
        o = t / 2
        self.d.ellipse([(cx - rx - o) * S, (cy - ry - o) * S,
                        (cx + rx + o) * S, (cy + ry + o) * S], fill=0)
        self.d.ellipse([(cx - rx + o) * S, (cy - ry + o) * S,
                        (cx + rx - o) * S, (cy + ry - o) * S], fill=v)

    def linha(self, pts, t=T):
        P = self._p(pts)
        if len(P) < 2:
            return
        self.d.line(P, fill=0, width=max(1, round(t * S)), joint="curve")
        r = t * S / 2
        for (x, y) in (P[0], P[-1]):
            self.d.ellipse([x - r, y - r, x + r, y + r], fill=0)

    def poligono(self, pts, v=255, t=T):
        self.d.polygon(self._p(pts), fill=v)
        self.linha(list(pts) + [pts[0]], t)

    def pontilhado(self, pts, r=6.0, passo=36.0):
        for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
            L = math.hypot(x1 - x0, y1 - y0)
            n = max(1, int(L / passo))
            for i in range(n + 1):
                f = i / n
                self.disco(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, r, 0)

    def fundir(self, outra):
        # mínimo dos píxeis: o preto de ambas as telas fica
        self.im.paste(ImageChops.darker(self.im, outra.im))

    def imagem(self):
        im = self.im.resize((PX_W, PX_H), Image.LANCZOS)
        return im.point(lambda v: 255 if v >= 128 else 0).convert("1")


def arco(cx, cy, rx, a0, a1, ry=None, n=28):
    ry = rx if ry is None else ry
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    return pts


def suave(pts, fechado=False, n=10):
    """Curva Catmull-Rom que passa pelos pontos."""
    N = len(pts)
    out = []
    segs = N if fechado else N - 1
    for i in range(segs):
        if fechado:
            p0, p1, p2, p3 = pts[(i - 1) % N], pts[i], pts[(i + 1) % N], pts[(i + 2) % N]
        else:
            p0 = pts[i - 1] if i > 0 else pts[i]
            p1, p2 = pts[i], pts[i + 1]
            p3 = pts[i + 2] if i + 2 < N else pts[i + 1]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            x = 0.5 * ((2 * p1[0]) + (-p0[0] + p2[0]) * t
                       + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t2
                       + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t3)
            y = 0.5 * ((2 * p1[1]) + (-p0[1] + p2[1]) * t
                       + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t2
                       + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t3)
            out.append((x, y))
    if not fechado:
        out.append(pts[-1])
    return out


def uniao(t, discos, v=255):
    """Silhueta de vários discos com um só contorno."""
    for (cx, cy, r) in discos:
        t.disco(cx, cy, r + T / 2, 0)
    for (cx, cy, r) in discos:
        t.disco(cx, cy, max(r - T / 2, 1), v)


def chao(t, y, x0=60, x1=940):
    t.linha([(x0, y), (x1, y)], t=T * 0.6)


def pessoa(t, x, pe, h, cabelo="afro", saia=False, maos=("baixo", "baixo"),
           padrao=False, lenco=False, barba=False):
    """Pessoa de corpo inteiro. x: centro; pe: linha dos pés; h: altura."""
    r = h * 0.14
    cy = pe - h + r
    ov = pe - h * 0.66
    sw = h * 0.17
    for s in (-1, 1):
        if saia:
            t.linha([(x + s * h * 0.10, pe - h * 0.30), (x + s * h * 0.12, pe - h * 0.03)], t=T * 0.85)
            t.elipse(x + s * h * 0.15, pe - h * 0.02, h * 0.055, h * 0.025)
        else:
            t.linha([(x + s * h * 0.09, pe - h * 0.36), (x + s * h * 0.10, pe - h * 0.03)], t=T * 0.85)
            t.elipse(x + s * h * 0.13, pe - h * 0.02, h * 0.065, h * 0.03)
    if cabelo == "afro":
        discos = [(x + math.cos(math.radians(a)) * r * 1.02,
                   cy + math.sin(math.radians(a)) * r * 1.02, r * 0.42)
                  for a in range(180, 361, 36)]
        discos.append((x, cy - r * 0.1, r * 0.92))
        uniao(t, discos)
    elif cabelo == "tranças":
        for dx in (-0.7, -0.25, 0.25, 0.7):
            t.linha([(x + dx * r, cy - r * 0.9), (x + dx * r * 1.25, cy + r * 0.3),
                     (x + dx * r * 1.1, cy + r * 1.9)], t=T * 0.6)
    elif cabelo == "coque":
        t.elipse(x, cy - r * 1.02, r * 0.36, r * 0.36)
    if saia:
        corpo = [(x - sw * 0.95, ov), (x + sw * 0.95, ov), (x + sw * 0.80, pe - h * 0.34),
                 (x + h * 0.25, pe - h * 0.12), (x - h * 0.25, pe - h * 0.12),
                 (x - sw * 0.80, pe - h * 0.34)]
    else:
        corpo = [(x - sw, ov), (x + sw, ov), (x + sw * 0.82, pe - h * 0.36),
                 (x - sw * 0.82, pe - h * 0.36)]
    t.poligono(corpo)
    if padrao:
        if saia:
            yz, wz = pe - h * 0.22, h * 0.36
        else:
            yz, wz = ov + h * 0.18, sw * 1.6
        pts = [(x - wz / 2 + i * wz / 8, yz + (T * 0.8 if i % 2 else -T * 0.8)) for i in range(9)]
        t.linha(pts, t=T * 0.55)
    mao = []
    for s, pose in zip((-1, 1), maos):
        ox, oy = x + s * sw * 0.95, ov + h * 0.03
        if pose == "cima":
            E = (x + s * (sw + h * 0.14), ov - h * 0.06)
            M = (x + s * (sw + h * 0.06), ov - h * 0.30)
        elif pose == "fora":
            E = (x + s * (sw + h * 0.14), ov + h * 0.02)
            M = (x + s * (sw + h * 0.24), ov + h * 0.05)
        elif pose == "frente":
            E = (x + s * (sw + h * 0.12), ov + h * 0.24)
            M = (x + s * h * 0.07, ov + h * 0.28)
        elif pose == "apontar":
            E = (x + s * (sw + h * 0.12), ov - h * 0.02)
            M = (x + s * (sw + h * 0.22), ov - h * 0.22)
        else:
            E = (x + s * (sw + h * 0.10), ov + h * 0.22)
            M = (x + s * (sw + h * 0.12), ov + h * 0.37)
        t.linha([(ox, oy), E, M], t=T * 0.9)
        t.elipse(M[0], M[1], h * 0.034, h * 0.034)
        mao.append(M)
    t.elipse(x, cy, r, r)
    if lenco:
        t.linha(arco(x, cy, r * 1.03, 200, 340), t=T * 0.9)
    t.disco(x - r * 0.36, cy - r * 0.08, r * 0.11, 0)
    t.disco(x + r * 0.36, cy - r * 0.08, r * 0.11, 0)
    t.linha(arco(x, cy + r * 0.14, r * 0.42, 25, 155), t=T * 0.7)
    if barba:
        t.linha(arco(x, cy + r * 0.2, r * 0.6, 20, 160), t=T * 0.7)
    return {"mao": mao, "cabeca": (x, cy), "r": r, "ov": ov}


def arvore(t, x, pe, h, w=None):
    w = w or h * 0.55
    t.poligono([(x - w * 0.09, pe), (x - w * 0.06, pe - h * 0.45),
                (x + w * 0.06, pe - h * 0.45), (x + w * 0.09, pe)])
    cy = pe - h * 0.66
    rx, ry = w * 0.62, h * 0.40
    discos = [(x + rx * math.cos(2 * math.pi * k / 12), cy + ry * math.sin(2 * math.pi * k / 12), w * 0.2)
              for k in range(12)]
    discos.append((x, cy, w * 0.42))
    uniao(t, discos)


def casa(t, x, pe, w, h):
    t.poligono([(x - w / 2, pe), (x - w / 2, pe - h * 0.5),
                (x + w / 2, pe - h * 0.5), (x + w / 2, pe)])
    t.poligono([(x - w * 0.6, pe - h * 0.46), (x, pe - h), (x + w * 0.6, pe - h * 0.46)])
    for k in (-0.3, 0.0, 0.3):
        t.linha([(x + k * w, pe - h * 0.66), (x + k * w + 12, pe - h * 0.56)], t=T * 0.5)
    t.poligono([(x - w * 0.15, pe), (x - w * 0.15, pe - h * 0.3),
                (x + w * 0.15, pe - h * 0.3), (x + w * 0.15, pe)])


def sol(t, x, y, r):
    t.elipse(x, y, r, r)
    for k in range(12):
        a = math.radians(k * 30)
        t.linha([(x + (r + 25) * math.cos(a), y + (r + 25) * math.sin(a)),
                 (x + (r + 75) * math.cos(a), y + (r + 75) * math.sin(a))], t=T * 0.8)


def lua(t, x, y, r):
    d = 0.35 * r
    t.poligono(arco(x, y, r, 80, 280) + arco(x + d, y, r, 260, 100))


def estrela(t, x, y, R, f=0.45):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = R if k % 2 == 0 else R * f
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a)))
    t.poligono(pts)


def ondas(t, x0, x1, y, amp=18, per=60):
    pts, x = [], x0
    while x <= x1:
        pts.append((x, y + amp * math.sin((x - x0) / per * 2 * math.pi)))
        x += 6
    t.linha(pts, t=T * 0.6)


def lusona(t, cx, cy, A, B, a=3, b=2, fase=0.3, n=500):
    pts = []
    for i in range(n + 1):
        tt = 2 * math.pi * i / n
        pts.append((cx + A * math.sin(a * tt + fase), cy + B * math.sin(b * tt)))
    t.linha(pts, t=T * 0.8)


def peixe(t, x, y, s=1.0, dir=1):
    d = dir
    t.poligono([(x - 20 * s * d, y - 70 * s), (x + 20 * s * d, y - 150 * s), (x + 70 * s * d, y - 70 * s)])
    t.poligono([(x - 120 * s * d, y), (x - 210 * s * d, y - 85 * s), (x - 210 * s * d, y + 85 * s)])
    t.elipse(x, y, 150 * s, 85 * s)
    t.disco(x + 95 * s * d, y - 25 * s, 14 * s, 0)
    for k in range(3):
        t.linha(arco(x - 30 * s * d + k * 45 * s * d, y, 30 * s, 200, 340), t=T * 0.5)


def passaro(t, x, y, s=1.0):
    t.poligono([(x - 100 * s, y + 10 * s), (x - 175 * s, y - 35 * s), (x - 170 * s, y + 45 * s)])
    t.elipse(x, y, 110 * s, 80 * s)
    t.elipse(x + 75 * s, y - 65 * s, 52 * s, 50 * s)
    t.poligono([(x + 118 * s, y - 75 * s), (x + 160 * s, y - 62 * s), (x + 118 * s, y - 50 * s)])
    t.disco(x + 88 * s, y - 75 * s, 9 * s, 0)
    t.linha(arco(x - 12 * s, y - 12 * s, 62 * s, 200, 330), t=T * 0.6)
    t.linha([(x - 10 * s, y + 80 * s), (x - 10 * s, y + 125 * s)], t=T * 0.7)
    t.linha([(x + 25 * s, y + 80 * s), (x + 25 * s, y + 125 * s)], t=T * 0.7)


def tartaruga(t, x, y, s=1.0):
    for dx in (-150, 150):
        t.elipse(x + dx * s, y + 25 * s, 40 * s, 28 * s)
    t.linha([(x + 190 * s, y - 30 * s), (x + 260 * s, y - 80 * s)], t=T * 1.6)
    t.elipse(x + 290 * s, y - 100 * s, 48 * s, 42 * s)
    t.disco(x + 305 * s, y - 110 * s, 9 * s, 0)
    t.poligono(arco(x, y, 230 * s, 180, 360, ry=150 * s))
    t.elipse(x, y - 60 * s, 70 * s, 45 * s)
    for a in (200, 340):
        ar = math.radians(a)
        t.linha([(x + 70 * s * math.cos(ar), y - 60 * s + 45 * s * math.sin(ar)),
                 (x + 190 * s * math.cos(ar), y - 60 * s + 110 * s * math.sin(ar))], t=T * 0.6)


def lebre(t, x, y, s=1.0):
    for dx in (-70, 60):
        t.linha([(x + dx * s, y - 90 * s), (x + dx * s, y - 8 * s)], t=T * 0.9)
        t.elipse(x + dx * s + 12 * s, y - 4 * s, 26 * s, 12 * s)
    t.elipse(x - 135 * s, y - 180 * s, 28 * s, 28 * s)
    t.elipse(x, y - 170 * s, 135 * s, 92 * s)
    t.elipse(x + 110 * s, y - 370 * s, 22 * s, 85 * s)
    t.elipse(x + 150 * s, y - 362 * s, 22 * s, 85 * s)
    t.elipse(x + 130 * s, y - 265 * s, 72 * s, 62 * s)
    t.disco(x + 160 * s, y - 280 * s, 9 * s, 0)
    t.linha(arco(x + 185 * s, y - 250 * s, 14 * s, 20, 160), t=T * 0.5)


def elefante(t, x, y, s=1.0):
    for dx in (-150, -55, 90, 175):
        t.linha([(x + dx * s, y - 190 * s), (x + dx * s, y - 8 * s)], t=T * 0.9)
        t.elipse(x + dx * s, y - 4 * s, 38 * s, 18 * s)
    t.linha([(x - 255 * s, y - 330 * s), (x - 300 * s, y - 240 * s), (x - 290 * s, y - 170 * s)], t=T * 0.6)
    t.elipse(x + 170 * s, y - 415 * s, 105 * s, 150 * s)
    t.elipse(x, y - 330 * s, 260 * s, 170 * s)
    t.linha(suave([(x + 320 * s, y - 400 * s), (x + 370 * s, y - 320 * s), (x + 355 * s, y - 230 * s),
                   (x + 320 * s, y - 150 * s), (x + 375 * s, y - 95 * s)]), t=T * 0.9)
    t.elipse(x + 240 * s, y - 440 * s, 130 * s, 120 * s)
    t.disco(x + 285 * s, y - 468 * s, 12 * s, 0)


def veado(t, x, y, s=1.0):
    for dx in (-120, -50, 60, 120):
        t.linha([(x + dx * s, y - 200 * s), (x + dx * s, y - 4 * s)], t=T * 0.9)
    t.poligono([(x + 110 * s, y - 330 * s), (x + 180 * s, y - 430 * s), (x + 230 * s, y - 420 * s),
                (x + 190 * s, y - 300 * s)])
    t.elipse(x, y - 300 * s, 170 * s, 85 * s)
    t.poligono([(x - 165 * s, y - 300 * s), (x - 215 * s, y - 250 * s), (x - 170 * s, y - 230 * s)])
    t.elipse(x + 220 * s, y - 455 * s, 55 * s, 42 * s)
    t.disco(x + 240 * s, y - 468 * s, 8 * s, 0)
    t.linha([(x + 205 * s, y - 495 * s), (x + 190 * s, y - 580 * s)], t=T * 0.8)
    t.linha([(x + 235 * s, y - 495 * s), (x + 258 * s, y - 580 * s)], t=T * 0.8)
    t.linha([(x + 192 * s, y - 545 * s), (x + 160 * s, y - 565 * s)], t=T * 0.6)


def ninho(t, x, y, w):
    t.poligono(arco(x, y, w / 2, 0, 180, ry=w * 0.28))
    t.elipse(x, y, w / 2, w * 0.1)


def cesto(t, x, pe, w, h):
    yb = pe - h * 0.5
    t.poligono(arco(x, yb, w / 2, 0, 180, ry=h * 0.5))
    t.elipse(x, yb, w / 2, h * 0.1)
    for k in range(1, 5):
        yy = yb + h * 0.5 * k / 5
        xh = (w / 2) * math.sqrt(max(0.0, 1 - (k / 5) ** 2))
        t.linha([(x - xh, yy), (x + xh, yy)], t=T * 0.6)


def tambor(t, x, pe, w, h):
    top = pe - h
    t.poligono([(x - w / 2, top), (x - w / 2, pe), (x + w / 2, pe), (x + w / 2, top)])
    t.elipse(x, pe, w / 2, w * 0.12)
    t.elipse(x, top, w / 2, w * 0.12)
    pts = [(x - w / 2 + i * w / 9, top + h * 0.18 + (T * 2.2 if i % 2 else -T * 2.2)) for i in range(10)]
    t.linha(pts, t=T * 0.5)


def mascara(t, x, y, w, h):
    t.elipse(x, y, w / 2, h / 2)
    t.elipse(x - w * 0.2, y - h * 0.08, w * 0.1, h * 0.075)
    t.elipse(x + w * 0.2, y - h * 0.08, w * 0.1, h * 0.075)
    t.disco(x - w * 0.2, y - h * 0.08, w * 0.04, 0)
    t.disco(x + w * 0.2, y - h * 0.08, w * 0.04, 0)
    t.linha(arco(x, y + h * 0.12, w * 0.26, 15, 165), t=T * 0.9)
    pts = [(x - w * 0.3 + i * w * 0.075, y - h * 0.36 + (T * 1.2 if i % 2 else -T * 1.2)) for i in range(9)]
    t.linha(pts, t=T * 0.6)


def pontos_numa_linha(t, pts):
    t.pontilhado(pts)


# ---------------------------------------------------------------- cenas

CENAS = []


def cena(num, nome):
    def reg(f):
        CENAS.append((f"{num:02d}-{nome}.png", f))
        return f
    return reg


@cena(1, "a-menina-e-os-desenhos-na-areia")
def c01():
    t = Tela()
    sol(t, 150, 210, 80)
    chao(t, 1240)
    pessoa(t, 360, 1240, 560, cabelo="tranças", saia=True, maos=("baixo", "frente"), padrao=True)
    pessoa(t, 690, 1240, 640, cabelo="afro", saia=True, maos=("frente", "apontar"), lenco=True, padrao=True)
    lusona(t, 500, 1345, 330, 60, 3, 2, 0.3)
    return t


@cena(2, "chibinda-ilunga-e-a-coragem")
def c02():
    t = Tela()
    lua(t, 170, 230, 90)
    for k in range(7):
        x = 600 + k * 45
        y = 150 + (k % 2) * 60
        t.linha([(x, y), (x - 24, y + 70)], t=T * 0.6)
    chao(t, 1240)
    arvore(t, 800, 1240, 700, w=230)
    m = pessoa(t, 330, 1240, 700, cabelo="afro", maos=("frente", "frente"))
    mx, my = m["mao"][0]
    t.linha(arco(mx - 40, my, 60, 90, 270, ry=200), t=T * 0.9)
    t.linha([(mx - 40, my - 200), (mx - 40, my + 200)], t=T * 0.4)
    hx, hy = m["mao"][1]
    t.linha([(hx, hy), (hx + 30, hy - 260)], t=T * 0.9)
    t.poligono(suave([(hx + 30, hy - 260), (hx + 60, hy - 330), (hx + 30, hy - 400), (hx, hy - 330)], fechado=True, n=8))
    pessoa(t, 690, 1240, 380, cabelo="afro", maos=("baixo", "cima"))
    return t


@cena(3, "lueji-e-o-valor-da-lideranca")
def c03():
    t = Tela()
    chao(t, 1240)
    pessoa(t, 220, 1240, 470, cabelo="tranças", maos=("cima", "baixo"))
    pessoa(t, 500, 1240, 720, cabelo="coque", saia=True, lenco=True, maos=("frente", "frente"), padrao=True)
    pessoa(t, 715, 1240, 640, cabelo="afro", maos=("fora", "baixo"), barba=True)
    pessoa(t, 910, 1240, 430, cabelo="coque", maos=("cima", "cima"))
    ondas(t, 60, 940, 1300, 18, 70)
    return t


@cena(4, "o-velho-contador-de-historias")
def c04():
    t = Tela()
    chao(t, 1240)
    velho = pessoa(t, 240, 1240, 780, cabelo="afro", barba=True, maos=("fora", "baixo"))
    hx, hy = velho["mao"][0]
    t.linha([(hx, hy), (hx - 25, 1240)], t=T * 0.8)
    pessoa(t, 520, 1240, 420, cabelo="tranças", maos=("baixo", "baixo"))
    pessoa(t, 680, 1240, 440, cabelo="afro", maos=("cima", "baixo"))
    pessoa(t, 840, 1240, 380, cabelo="coque", maos=("baixo", "cima"))
    t.poligono(suave([(400, 1300), (420, 1225), (440, 1270), (460, 1205), (480, 1300)], fechado=True, n=6))
    return t


@cena(5, "o-tambor-que-uniu-a-aldeia")
def c05():
    t = Tela()
    chao(t, 1240)
    tambor(t, 500, 1240, 300, 400)
    pessoa(t, 250, 1240, 470, cabelo="tranças", saia=True, maos=("frente", "frente"))
    pessoa(t, 720, 1240, 660, cabelo="afro", maos=("cima", "cima"))
    pessoa(t, 100, 1240, 580, cabelo="coque", saia=True, maos=("baixo", "cima"))
    pessoa(t, 900, 1240, 560, cabelo="tranças", maos=("cima", "baixo"))
    return t


@cena(6, "a-lebre-e-o-elefante")
def c06():
    t = Tela()
    chao(t, 1240)
    elefante(t, 270, 1240, 1.0)
    lebre(t, 810, 1240, 0.95)
    return t


@cena(7, "a-tartaruga-e-a-sabedoria")
def c07():
    t = Tela()
    tartaruga(t, 380, 1090, s=1.25)
    passaro(t, 170, 430, s=1.5)
    veado(t, 860, 1240, s=0.6)
    ondas(t, 60, 940, 1300, 20, 70)
    return t


@cena(8, "o-passarinho-e-a-grande-arvore")
def c08():
    t = Tela()
    arvore(t, 500, 1240, 1000, w=520)
    ninho(t, 500, 735, 230)
    t.elipse(455, 752, 14, 18)
    t.elipse(500, 760, 14, 18)
    t.elipse(545, 752, 14, 18)
    passaro(t, 500, 660, s=0.85)
    t.linha(arco(170, 520, 70, 200, 330), t=T * 0.6)
    t.linha(arco(160, 600, 70, 200, 330), t=T * 0.6)
    t.linha(arco(830, 520, 70, -150, 10), t=T * 0.6)
    t.linha(arco(840, 600, 70, -150, 10), t=T * 0.6)
    pessoa(t, 160, 1240, 380, cabelo="tranças", maos=("cima", "cima"))
    pessoa(t, 840, 1240, 400, cabelo="afro", maos=("cima", "cima"))
    return t


@cena(9, "a-menina-que-protegia-o-rio")
def c09():
    t = Tela()
    ondas(t, 60, 940, 880, 22, 70)
    ondas(t, 60, 940, 960, 22, 70)
    peixe(t, 220, 920, 0.9, dir=1)
    peixe(t, 620, 930, 0.75, dir=-1)
    t.poligono(suave([(740, 1000), (780, 975), (820, 1000), (830, 1040), (800, 1062), (760, 1050)], fechado=True, n=6))
    t.poligono([(860, 1040), (900, 1040), (900, 990), (885, 980), (885, 955), (875, 955), (875, 980), (860, 990)])
    chao(t, 1240)
    pessoa(t, 340, 1240, 520, cabelo="tranças", saia=True, maos=("baixo", "frente"))
    t.poligono([(420, 1240), (500, 1240), (490, 1160), (430, 1160)])
    t.linha(arco(460, 1160, 30, 180, 360, ry=30), t=T * 0.7)
    return t


@cena(10, "o-segredo-do-cesto")
def c10():
    t = Tela()
    chao(t, 1240)
    pessoa(t, 230, 1240, 680, cabelo="coque", saia=True, lenco=True, maos=("frente", "frente"), padrao=True)
    pessoa(t, 770, 1240, 470, cabelo="afro", maos=("frente", "frente"))
    cesto(t, 500, 1240, 300, 240)
    return t


@cena(11, "a-mascara-misteriosa")
def c11():
    t = Tela()
    chao(t, 1240)
    tambor(t, 120, 1240, 130, 160)
    pessoa(t, 330, 1240, 780, cabelo="afro", maos=("cima", "cima"))
    mascara(t, 330, 575, 260, 300)
    pessoa(t, 700, 1240, 430, cabelo="tranças", maos=("frente", "baixo"))
    pessoa(t, 855, 1240, 660, cabelo="coque", saia=True, lenco=True, maos=("baixo", "baixo"))
    return t


@cena(12, "o-pequeno-escultor")
def c12():
    t = Tela()
    chao(t, 1240)
    pessoa(t, 170, 1240, 680, cabelo="afro", barba=True, maos=("fora", "baixo"))
    pessoa(t, 430, 1240, 480, cabelo="afro", maos=("frente", "frente"))
    t.poligono([(380, 1030), (480, 1030), (480, 1085), (380, 1085)])
    t.poligono([(690, 1240), (830, 1240), (815, 1190), (705, 1190)])
    t.poligono([(725, 1095), (795, 1095), (780, 1185), (740, 1185)])
    t.elipse(760, 1060, 40, 44)
    t.linha(arco(760, 1025, 60, 200, 340, ry=30), t=T * 0.8)
    return t


@cena(13, "a-festa-da-colheita")
def c13():
    t = Tela()
    chao(t, 1240)
    pessoa(t, 470, 1240, 640, cabelo="afro", maos=("fora", "baixo"), barba=True)
    t.poligono([(260, 1040), (760, 1040), (760, 1070), (260, 1070)])
    t.linha([(290, 1070), (290, 1240)], t=T * 0.9)
    t.linha([(730, 1070), (730, 1240)], t=T * 0.9)
    for xx in (330, 470, 610):
        t.poligono(arco(xx, 1040, 55, 0, 180, ry=40))
        t.elipse(xx, 1040, 55, 14)
    t.elipse(700, 1000, 28, 48)
    pessoa(t, 120, 1240, 430, cabelo="tranças", maos=("frente", "frente"))
    pessoa(t, 880, 1240, 640, cabelo="coque", saia=True, lenco=True, maos=("frente", "baixo"))
    return t


@cena(14, "o-cacador-e-a-floresta")
def c14():
    t = Tela()
    chao(t, 1240)
    arvore(t, 130, 1240, 800, w=200)
    c = pessoa(t, 330, 1240, 700, cabelo="afro", maos=("frente", "frente"))
    mx, my = c["mao"][0]
    t.linha(arco(mx - 40, my, 60, 90, 270, ry=200), t=T * 0.9)
    t.linha([(mx - 40, my - 200), (mx - 40, my + 200)], t=T * 0.4)
    pessoa(t, 530, 1240, 460, cabelo="tranças", maos=("baixo", "baixo"))
    veado(t, 760, 1240, 0.7)
    return t


@cena(15, "a-amizade-dos-dois-irmaos")
def c15():
    t = Tela()
    chao(t, 1240)
    pessoa(t, 300, 1240, 480, cabelo="tranças", saia=True, maos=("frente", "frente"))
    pessoa(t, 700, 1240, 500, cabelo="afro", maos=("baixo", "fora"))
    cesto(t, 500, 1240, 220, 180)
    peixe(t, 500, 1125, 0.4, dir=1)
    return t


@cena(16, "o-caminho-das-estrelas")
def c16():
    t = Tela()
    lua(t, 170, 230, 100)
    estrela(t, 420, 170, 42)
    estrela(t, 640, 260, 50)
    estrela(t, 820, 150, 38)
    estrela(t, 330, 420, 34)
    estrela(t, 850, 420, 40)
    t.pontilhado([(560, 420), (620, 400), (700, 410), (740, 480), (640, 500), (590, 480), (560, 420)], r=5.5, passo=30)
    pessoa(t, 300, 1240, 440, cabelo="tranças", maos=("cima", "baixo"))
    pessoa(t, 480, 1240, 460, cabelo="afro", maos=("baixo", "cima"))
    pessoa(t, 780, 1240, 640, cabelo="coque", saia=True, lenco=True, maos=("baixo", "cima"))
    chao(t, 1240)
    return t


@cena(17, "o-peixe-que-salvou-a-aldeia")
def c17():
    t = Tela()
    for y in (200, 290, 380):
        ondas(t, 80, 380, y, 12, 90)
        ondas(t, 520, 920, y, 12, 90)
    peixe(t, 520, 600, 1.4, dir=-1)
    ondas(t, 60, 940, 880, 20, 80)
    ondas(t, 60, 940, 960, 20, 80)
    t.poligono([(180, 1100), (820, 1100), (740, 1190), (260, 1190)])
    pessoa(t, 350, 1100, 360, cabelo="afro", maos=("frente", "cima"))
    pessoa(t, 650, 1100, 360, cabelo="tranças", maos=("cima", "baixo"))
    return t


@cena(18, "a-avo-e-a-menina-curiosa")
def c18():
    t = Tela()
    chao(t, 1240)
    casa(t, 860, 1240, 230, 280)
    pessoa(t, 300, 1240, 500, cabelo="tranças", saia=True, maos=("baixo", "cima"), padrao=True)
    q = arco(300, 560, 55, 200, 380, ry=50) + [(330, 630), (300, 660)]
    t.linha(q, t=T * 0.7)
    t.disco(300, 700, 12, 0)
    pessoa(t, 620, 1240, 660, cabelo="coque", saia=True, lenco=True, maos=("frente", "frente"))
    return t


@cena(19, "o-valor-da-palavra")
def c19():
    t = Tela()
    chao(t, 1240)
    tito = pessoa(t, 300, 1240, 520, cabelo="afro", maos=("baixo", "frente"))
    hx, hy = tito["mao"][1]
    t.linha([(hx, hy), (hx + 60, hy - 70)], t=T * 0.9)
    t.poligono([(hx + 40, hy - 100), (hx + 95, hy - 75), (hx + 80, hy - 50), (hx + 25, hy - 75)])
    pessoa(t, 610, 1240, 480, cabelo="tranças", maos=("baixo", "apontar"))
    t.linha([(860, 1240), (860, 1000)], t=T * 0.8)
    casa(t, 860, 1000, 170, 190)
    t.disco(860, 950, 16, 0)
    t.poligono([(410, 1180), (590, 1180), (590, 1210), (410, 1210)])
    t.poligono([(440, 1140), (620, 1140), (620, 1170), (440, 1170)])
    return t


@cena(20, "as-raizes-da-nossa-terra")
def c20():
    t = Tela()
    chao(t, 1240, 20, 980)
    arvore(t, 230, 1240, 920, w=340)
    t.linha(suave([(230, 1240), (180, 1268), (120, 1262), (70, 1284)]), t=T * 0.8)
    t.linha(suave([(260, 1240), (300, 1275), (360, 1270), (400, 1290)]), t=T * 0.8)
    pessoa(t, 500, 1240, 440, cabelo="tranças", saia=True, maos=("baixo", "baixo"), padrao=True)
    pessoa(t, 690, 1240, 640, cabelo="coque", saia=True, lenco=True, maos=("apontar", "baixo"))
    pessoa(t, 880, 1240, 460, cabelo="afro", maos=("baixo", "cima"))
    lusona(t, 500, 1345, 120, 26, 3, 2, 0.1)
    return t


# ----------------------------------------------- páginas de actividades

def atividade_46():
    """Padrões sona: pontos de apoio e um modelo."""
    t = Tela()
    for linha_i in range(4):
        for col in range(3):
            x0 = 110 + col * 290
            y0 = 120 + linha_i * 300
            pts = [(x0 + i * 80, y0 + j * 80) for i in range(4) for j in range(4)]
            for (px, py) in pts:
                t.disco(px, py, 7, 0)
            if linha_i == 0 and col == 0:
                lusona(t, x0 + 120, y0 + 120, 110, 90, 3, 2, 0.4)
    return t


def atividade_47():
    """Completar desenhos: metade de cada figura, com eixo pontilhado."""
    t = Tela()

    def meio(desenho, eixo, y1, y2):
        tmp = Tela()
        desenho(tmp)
        tmp.d.rectangle([eixo * S, 0, PX_W * SS, PX_H * SS], fill=255)
        tmp.pontilhado([(eixo, y1), (eixo, y2)], r=6, passo=40)
        t.fundir(tmp)

    meio(lambda q: arvore(q, 250, 640, 470, 300), 250, 170, 640)
    meio(lambda q: casa(q, 750, 640, 280, 320), 750, 320, 640)
    meio(lambda q: tambor(q, 250, 1100, 260, 340), 250, 760, 1100)
    meio(lambda q: mascara(q, 750, 1000, 300, 340), 750, 830, 1170)
    return t


def atividade_48():
    """Ligar animais aos habitats: pontos de ligação."""
    t = Tela()
    peixe(t, 180, 260, 0.6, dir=1)
    passaro(t, 170, 620, 0.7)
    tartaruga(t, 190, 980, 0.6)
    lebre(t, 170, 1300, 0.6)
    ondas(t, 640, 960, 260, 20, 90)
    ondas(t, 640, 960, 300, 20, 90)
    arvore(t, 800, 680, 300, w=200)
    for k, gx in enumerate((660, 720, 790, 860)):
        t.linha([(gx, 1010), (gx - 30, 960)], t=T * 0.6)
        t.linha([(gx, 1010), (gx, 955)], t=T * 0.6)
        t.linha([(gx, 1010), (gx + 30, 960)], t=T * 0.6)
    t.linha([(640, 1010), (960, 1010)], t=T * 0.6)
    t.poligono(arco(790, 1300, 100, 180, 360, ry=60))
    t.elipse(790, 1300, 30, 18)
    for y in (260, 620, 980, 1300):
        t.disco(350, y, 12, 0)
    for y in (280, 680, 1000, 1300):
        t.disco(600, y, 12, 0)
    return t


def atividade_49():
    """Aprender palavras: ícones para a criança ver antes de escrever."""
    t = Tela()
    arvore(t, 170, 470, 260, w=160)
    peixe(t, 500, 450, 0.5, dir=1)
    tambor(t, 830, 470, 150, 200)
    casa(t, 170, 1000, 220, 230)
    lua(t, 500, 1000, 110)
    ondas(t, 700, 960, 1000, 20, 60)
    ondas(t, 700, 960, 1040, 20, 60)
    return t


def gerar():
    for nome, f in CENAS:
        f().imagem().save(os.path.join(PNG_DIR, nome), dpi=(300, 300))
        print("ok", nome)
    for nome, f in [("46-padroes-sona.png", atividade_46),
                    ("47-completar-desenhos.png", atividade_47),
                    ("48-ligar-animais-habitats.png", atividade_48),
                    ("49-palavras-icones.png", atividade_49)]:
        f().imagem().save(os.path.join(PNG_DIR, nome), dpi=(300, 300))
        print("ok", nome)


if __name__ == "__main__":
    gerar()
