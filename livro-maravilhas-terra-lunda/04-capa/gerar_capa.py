#!/usr/bin/env python3
"""Capa frontal e contracapa de As Maravilhas da Terra Lunda.

Formato de corte A5: 1748 x 2480 px a 300 dpi, RGB.
A sangria de 3 mm (versão 1819 x 2551 px) fica para a fase de gráfica.
Execução: python3 gerar_capa.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1748, 2480
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"

CASTANHO = (74, 44, 23)
OCRE = (127, 79, 36)
CREME = (255, 243, 214)
PELE_1 = (122, 74, 42)
PELE_2 = (156, 102, 68)


def gradiente(d, topo, fundo, y0, y1):
    for y in range(y0, y1):
        f = (y - y0) / max(1, y1 - y0 - 1)
        cor = tuple(int(topo[i] + (fundo[i] - topo[i]) * f) for i in range(3))
        d.line([(0, y), (W, y)], fill=cor)


def cordilheira(d, cor, base, amp, freq, fase, larg=W):
    pts = []
    for x in range(0, W + 9, 8):
        y = base + amp * math.sin(freq * x + fase) + amp * 0.45 * math.sin(freq * 2.3 * x + fase * 1.7)
        pts.append((x, y))
    d.polygon(pts + [(W, H), (0, H)], fill=cor)


def arvore(d, x, base, h, cor_copa, cor_tronco=OCRE):
    d.rectangle([x - h * 0.04, base - h * 0.5, x + h * 0.04, base], fill=cor_tronco)
    copa_r = h * 0.32
    d.ellipse([x - copa_r * 1.25, base - h * 0.5 - copa_r * 1.1,
               x + copa_r * 1.25, base - h * 0.5 + copa_r * 0.9], fill=cor_copa)


def cubata(d, x, base, w, h, parede=(244, 225, 193), palha=(196, 127, 44)):
    d.rectangle([x - w / 2, base - h * 0.5, x + w / 2, base], fill=parede, outline=CASTANHO, width=6)
    d.polygon([(x - w * 0.62, base - h * 0.46), (x, base - h), (x + w * 0.62, base - h * 0.46)],
              fill=palha, outline=CASTANHO)
    d.rectangle([x - w * 0.13, base - h * 0.28, x + w * 0.13, base], fill=CASTANHO)


def crianca(d, x, base, h, pele, cabelo, camisa, calcas, vestido=False, tranças=False):
    r = h * 0.14
    cy = base - h + r
    ov = base - h * 0.66
    sw = h * 0.17
    # pernas
    for s in (-1, 1):
        d.line([(x + s * h * 0.09, base - h * 0.36), (x + s * h * 0.10, base - h * 0.02)],
               fill=calcas, width=int(h * 0.07))
    # cabelo atrás da cabeça
    if tranças:
        for dx in (-0.7, -0.25, 0.25, 0.7):
            d.line([(x + dx * r, cy - r * 0.9), (x + dx * r * 1.25, cy + r * 0.3),
                    (x + dx * r * 1.1, cy + r * 1.9)], fill=cabelo, width=int(h * 0.025))
    else:
        for a in range(180, 361, 30):
            cx = x + math.cos(math.radians(a)) * r * 1.02
            cyy = cy + math.sin(math.radians(a)) * r * 1.02
            d.ellipse([cx - r * 0.44, cyy - r * 0.44, cx + r * 0.44, cyy + r * 0.44], fill=cabelo)
    # tronco
    if vestido:
        corpo = [(x - sw * 0.95, ov), (x + sw * 0.95, ov), (x + sw * 0.80, base - h * 0.34),
                 (x + h * 0.25, base - h * 0.12), (x - h * 0.25, base - h * 0.12),
                 (x - sw * 0.80, base - h * 0.34)]
        d.polygon(corpo, fill=camisa, outline=CASTANHO)
    else:
        corpo = [(x - sw, ov), (x + sw, ov), (x + sw * 0.82, base - h * 0.36), (x - sw * 0.82, base - h * 0.36)]
        d.polygon(corpo, fill=camisa, outline=CASTANHO)
    # braços
    for s in (-1, 1):
        ox, oy = x + s * sw * 0.95, ov + h * 0.03
        E = (x + s * (sw + h * 0.10), ov + h * 0.22)
        M = (x + s * (sw + h * 0.12), ov + h * 0.37)
        d.line([(ox, oy), E, M], fill=pele, width=int(h * 0.05), joint="curve")
    # cabeça
    d.ellipse([x - r, cy - r, x + r, cy + r], fill=pele, outline=CASTANHO, width=4)
    d.ellipse([x - r * 0.36 - r * 0.1, cy - r * 0.12, x - r * 0.36 + r * 0.1, cy + r * 0.08], fill=CASTANHO)
    d.ellipse([x + r * 0.36 - r * 0.1, cy - r * 0.12, x + r * 0.36 + r * 0.1, cy + r * 0.08], fill=CASTANHO)
    d.arc([x - r * 0.42, cy + r * 0.0, x + r * 0.42, cy + r * 0.5], 20, 160, fill=CASTANHO, width=6)


def lusona(d, cx, cy, A, B, cor, espessura=10):
    pts = []
    for i in range(361):
        t = 2 * math.pi * i / 360
        pts.append((cx + A * math.sin(3 * t + 0.3), cy + B * math.sin(2 * t)))
    d.line(pts, fill=cor, width=espessura, joint="curve")


def rio(d, cor, cor_onda):
    esq = [(1040, H), (1010, 2000), (1060, 1800), (1020, 1640), (1050, 1500), (1060, 1400)]
    dir_ = [(1260, H), (1230, 2000), (1280, 1800), (1240, 1640), (1270, 1500), (1260, 1400)]
    pts = esq + dir_[::-1]
    d.polygon(pts, fill=cor)
    for y in (1760, 1900, 2060, 2220):
        d.arc([1080, y - 30, 1240, y + 30], 200, 340, fill=cor_onda, width=8)


def fundo_paisagem(d):
    gradiente(d, (246, 196, 83), (247, 224, 168), 0, 1500)
    d.ellipse([1040, 330, 1420, 710], fill=(255, 240, 176), outline=(244, 162, 97), width=12)
    for k in range(14):
        a = math.radians(k * 360 / 14)
        d.line([(1230 + 220 * math.cos(a), 520 + 220 * math.sin(a)),
                (1230 + 300 * math.cos(a), 520 + 300 * math.sin(a))], fill=(244, 162, 97), width=12)
    cordilheira(d, (167, 201, 87), 1260, 70, 0.0030, 0.5)
    cordilheira(d, (106, 153, 78), 1420, 60, 0.0042, 2.1)
    for (x, b, hh) in [(120, 1400, 260), (340, 1450, 300), (560, 1390, 240), (1600, 1440, 280)]:
        arvore(d, x, b, hh, (56, 102, 65))
    cubata(d, 720, 1440, 180, 170)
    cubata(d, 940, 1420, 150, 140)
    rio(d, (58, 134, 168), (142, 202, 230))


def capa():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    fundo_paisagem(d)
    cordilheira(d, (56, 102, 65), 1880, 45, 0.0060, 1.0)
    d.rectangle([0, 1990, W, H], fill=(56, 102, 65))
    lusona(d, 1300, 2270, 280, 70, (244, 162, 97), 14)
    crianca(d, 520, 2330, 700, PELE_1, (26, 20, 18), (214, 40, 40), (38, 70, 83), vestido=True, tranças=True)
    crianca(d, 1030, 2330, 640, PELE_2, (26, 20, 18), (42, 157, 143), (38, 70, 83))
    # título
    fonte = ImageFont.truetype(FONT_B, 150)
    for linha, y in (("AS MARAVILHAS", 120), ("DA TERRA LUNDA", 300)):
        larg = d.textlength(linha, font=fonte)
        x = (W - larg) / 2
        d.text((x + 9, y + 9), linha, font=fonte, fill=CASTANHO)
        d.text((x, y), linha, font=fonte, fill=(255, 255, 255))
    faixa = ImageFont.truetype(FONT_R, 62)
    texto = "Contos, Lendas e Fábulas do Povo Cokwe"
    larg = d.textlength(texto, font=faixa)
    d.rounded_rectangle([(W - larg) / 2 - 50, 520, (W + larg) / 2 + 50, 620], radius=26, fill=CASTANHO)
    d.text(((W - larg) / 2, 540), texto, font=faixa, fill=CREME)
    return img


def contracapa():
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    gradiente(d, (246, 196, 83), (247, 224, 168), 0, 1100)
    d.ellipse([1180, 140, 1520, 480], fill=(255, 240, 176), outline=(244, 162, 97), width=10)
    cordilheira(d, (167, 201, 87), 1000, 50, 0.0034, 0.7)
    cordilheira(d, (106, 153, 78), 1120, 40, 0.0048, 2.4)
    arvore(d, 380, 1110, 360, (56, 102, 65))
    cubata(d, 1040, 1100, 200, 190)
    d.rectangle([0, 1120, W, H], fill=(56, 102, 65))
    d.rounded_rectangle([110, 1300, 1638, 1990], radius=36, fill=CREME)
    fonte = ImageFont.truetype(FONT_R, 50)
    linhas = [
        "Vinte histórias originais, inspiradas na tradição oral",
        "e nos costumes do povo Cokwe, de Angola.",
        "Cada história tem uma ilustração para colorir, uma",
        "pergunta de compreensão e uma palavra em Cokwe.",
        "Para crianças dos 5 aos 10 anos.",
    ]
    y = 1340
    for linha in linhas:
        d.text((170, y), linha, font=fonte, fill=CASTANHO)
        y += 66
    frase = ImageFont.truetype(FONT_B, 50)
    d.text((170, y + 30), "Conhecer as nossas raízes é aprender", font=frase, fill=OCRE)
    d.text((170, y + 94), "a valorizar quem somos, respeitar a nossa", font=frase, fill=OCRE)
    d.text((170, y + 158), "cultura e construir o nosso futuro.", font=frase, fill=OCRE)
    lusona(d, 480, 2260, 260, 60, (244, 162, 97), 12)
    # área reservada ao código de barras (47 x 30 mm, sem texto)
    d.rectangle([1060, 2080, 1620, 2440], fill=(255, 255, 255))
    return img


if __name__ == "__main__":
    os.makedirs(HERE, exist_ok=True)
    capa().save(os.path.join(HERE, "capa-frontal.png"), dpi=(300, 300))
    contracapa().save(os.path.join(HERE, "contracapa.png"), dpi=(300, 300))
    print("capa e contracapa geradas")
