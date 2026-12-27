#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Paginação A5 (PDF) e versão editável (DOCX) de As Maravilhas da Terra Lunda.

Lê os textos de 02-textos/01-historias.md e as imagens de 03-ilustracoes/png
e 04-capa. Produz 50 páginas: capa, ficha, dedicatória, apresentação, cultura,
20 histórias em duas páginas cada e 5 páginas de actividades.

Execução: python3 construir_livro.py
"""
import glob
import os
import re
from xml.sax.saxutils import escape

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A5
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

HERE = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(HERE)
HIST = os.path.join(RAIZ, "02-textos", "01-historias.md")
ILU = os.path.join(RAIZ, "03-ilustracoes", "png")
CAPA = os.path.join(RAIZ, "04-capa")
SAIDA = os.path.join(RAIZ, "06-exportacao")
os.makedirs(SAIDA, exist_ok=True)

FD = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("Serif", FD + "DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("Serif-Bold", FD + "DejaVuSerif-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Sans", FD + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("Sans-Bold", FD + "DejaVuSans-Bold.ttf"))

AW, AH = A5
TOPO, BASE = 15 * mm, 18 * mm
PX_W, PX_H = 1748, 2480
TITULO = "As Maravilhas da Terra Lunda"
SUBTITULO = "Contos, Lendas e Fábulas do Povo Cokwe"

FICHA = [
    "<b>As Maravilhas da Terra Lunda</b>",
    "Contos, Lendas e Fábulas do Povo Cokwe",
    "Livro infantil para colorir. 50 páginas interiores, formato A5 vertical (148 × 210 mm).",
    "Idiomas: português e Cokwe. Público-alvo: crianças dos 5 aos 10 anos.",
    "Autoria: a indicar pelo editor. Editora: a indicar pelo editor.",
    "ISBN: não atribuído. O número é pedido antes da publicação à entidade nacional competente.",
    "Ilustrações: desenhos vectoriais produzidos para esta edição. Recomenda-se revisão por um ilustrador profissional.",
    "Revisão cultural e linguística: pendente. As palavras em Cokwe aguardam validação de um falante. As histórias 2 e 3 aguardam validação de um investigador e de um ancião. As histórias 6, 7 e 17 aguardam confirmação de origem.",
    "© 2026. Todos os direitos reservados ao titular indicado pelo editor. Nenhuma parte deste livro pode ser reproduzida sem autorização escrita.",
]

DEDICATORIA = [
    "Às crianças de Angola, que herdam as histórias.",
    "Às avós e aos avôs que as guardam e as contam ao lume.",
]

APRESENTACAO = [
    "Este livro reúne vinte histórias para crianças dos 5 aos 10 anos, inspiradas na cultura do povo Cokwe, na Lunda, em Angola. Cada história tem uma página de texto e uma ilustração para colorir. A página de texto traz uma mensagem educativa, uma pergunta para pensar e uma palavra em Cokwe.",
    "As histórias falam de amizade, coragem, respeito pelos mais velhos, partilha, cuidado com a natureza e honestidade. Algumas usam personagens que aparecem nas fontes escritas sobre a região, como Chibinda Ilunga e Lueji. Os episódios são novos. Outras histórias são originais e foram pensadas para este livro.",
    "As últimas páginas propõem actividades: padrões de desenhos na areia, figuras para completar, ligações entre animais e habitats, palavras em Cokwe e um desenho da terra onde vives.",
    "Conhecer as nossas raízes é aprender a valorizar quem somos, respeitar a nossa cultura e construir o nosso futuro.",
]

CULTURA = [
    "Os Cokwe vivem sobretudo no nordeste de Angola, nas províncias da Lunda Norte, da Lunda Sul e do Moxico. Também há Cokwe na Zâmbia e na República Democrática do Congo.",
    "A língua cokwe pertence ao grupo bantu. Ainda não há palavras validadas por falantes neste livro. Por isso, as traduções aparecem assinaladas para revisão.",
    "Os desenhos na areia chamam-se lusona. Desenham-se com um traço contínuo, sem levantar a mão. Ensinam fábulas, provérbios e cenas do dia a dia. Há quem os estude na matemática.",
    "Lueji e Chibinda Ilunga são personagens de tradições orais da Lunda. Aparecem também no livro de Henrique Augusto Dias de Carvalho, publicado em Lisboa em 1890.",
    "Nota para as famílias: as histórias são de três tipos. As histórias 2 e 3 têm personagens documentadas, mas os episódios são originais. As histórias 6, 7 e 17 seguem motivos comuns da tradição oral africana. As restantes são originais e inspiram-se em costumes e objectos da região.",
]

ACTIVIDADES = {
    46: ("Padrões sona", "Segue o modelo do primeiro quadrado e continua os desenhos nos pontos vazios."),
    47: ("Completar desenhos", "Desenha a outra metade de cada figura. A linha pontilhada é o eixo."),
    48: ("Ligar animais aos habitats", "Liga cada animal ao lugar onde vive, com uma linha de um ponto ao outro."),
    49: ("Aprender palavras em Cokwe", "Escreve o nome de cada imagem em português. Depois, pede a um mais velho que te ensine a palavra em Cokwe."),
    50: ("O meu desenho da terra Lunda", "Desenha aqui a tua terra: a aldeia, o rio, as árvores e as pessoas de que gostas."),
}


def esc(t):
    return escape(t)


def estilo(nome, fonte, tam, lead, alin=TA_LEFT, espaco=0):
    s = ParagraphStyle(nome, fontName=fonte, fontSize=tam, leading=lead, alignment=alin)
    s.spaceAfter = espaco
    return s


def ler_historias():
    txt = open(HIST, encoding="utf-8").read()
    blocos = re.split(r"^## ", txt, flags=re.M)[1:]
    saida = []
    for b in blocos:
        linhas = b.split("\n")
        num, titulo = linhas[0].strip().split(". ", 1)
        h = {"num": int(num), "titulo": titulo, "categoria": "", "paragrafos": [],
             "mensagem": "", "pergunta": "", "cokwe": "", "nota": ""}
        for linha in linhas[1:]:
            s = linha.strip()
            if not s:
                continue
            if s.startswith("Categoria:"):
                h["categoria"] = s.split(":", 1)[1].strip()
            elif s.startswith("Mensagem educativa:"):
                h["mensagem"] = s.split(":", 1)[1].strip()
            elif s.startswith("Pergunta de compreensão:"):
                h["pergunta"] = s.split(":", 1)[1].strip()
            elif s.startswith("Palavra Cokwe:"):
                h["cokwe"] = s.split(":", 1)[1].strip()
            elif s.startswith("Nota editorial:"):
                h["nota"] = s.split(":", 1)[1].strip()
            else:
                h["paragrafos"].append(s)
        saida.append(h)
    assert len(saida) == 20, "as histórias têm de ser 20"
    return saida


def png_de(prefixo):
    ficheiros = glob.glob(os.path.join(ILU, f"{prefixo:02d}-*.png"))
    assert len(ficheiros) == 1, (prefixo, ficheiros)
    return ficheiros[0]


def margens(n):
    # páginas ímpares são da direita: a lombada fica à esquerda
    if n % 2 == 1:
        return 20 * mm, 15 * mm
    return 15 * mm, 20 * mm


def altura(paragrafos, larg):
    tot = 0
    for p in paragrafos:
        _, h = p.wrap(larg, 2000)
        tot += h + p.style.spaceAfter
    return tot


def desenhar(c, paragrafos, x, y_topo, larg):
    y = y_topo
    for p in paragrafos:
        _, h = p.wrap(larg, 2000)
        p.drawOn(c, x, y - h)
        y -= h + p.style.spaceAfter
    return y


def fim_de_pagina(c):
    # o reportlab repõe Helvetica a cada página: volta a definir a fonte embutida
    c.showPage()
    c.setFont("Sans", 10)


def numero(c, n):
    if n == 1:
        return
    esq, dir_ = margens(n)
    c.setFont("Sans", 8.5)
    if n % 2 == 1:
        c.drawRightString(AW - dir_, 8 * mm, str(n))
    else:
        c.drawString(esq, 8 * mm, str(n))


def pagina_texto(c, n, titulo, paragrafos, centrado=False):
    esq, dir_ = margens(n)
    larg = AW - esq - dir_
    alin = TA_CENTER if centrado else TA_LEFT
    tit = Paragraph(esc(titulo), estilo("tt", "Sans-Bold", 19, 24, alin, 12))
    corpo = [Paragraph(t, estilo("cp", "Serif", 13, 19, alin, 7)) for t in paragrafos]
    total = altura([tit], larg) + altura(corpo, larg)
    if centrado:
        y = (AH + total) / 2
    else:
        y = AH - TOPO
    y = desenhar(c, [tit], esq, y, larg)
    desenhar(c, corpo, esq, y - 2 * mm, larg)


def pagina_historia(c, n, h):
    esq, dir_ = margens(n)
    larg = AW - esq - dir_
    pad = 4 * mm
    tit = Paragraph(esc(h["titulo"]), estilo("tt", "Sans-Bold", 19, 24, TA_LEFT, 12))
    info = []
    st_i = estilo("ii", "Sans", 10, 13.5, TA_LEFT, 4)
    if h["mensagem"]:
        info.append(Paragraph("<b>Mensagem:</b> " + esc(h["mensagem"]), st_i))
    if h["pergunta"]:
        info.append(Paragraph("<b>Pergunta:</b> " + esc(h["pergunta"]), st_i))
    if h["cokwe"]:
        info.append(Paragraph("<b>Palavra em Cokwe:</b> " + esc(h["cokwe"]), st_i))
    alt_info = altura(info, larg - 2 * pad) + 2 * pad
    disponivel = AH - TOPO - BASE
    escolhido = None
    for tam in (13, 12.5, 12, 11.5, 11):
        corpo = [Paragraph(esc(t), estilo("cp", "Serif", tam, round(tam * 1.45, 2), TA_LEFT, 7))
                 for t in h["paragrafos"]]
        if altura([tit], larg) + altura(corpo, larg) + 6 * mm + alt_info <= disponivel:
            escolhido = tam
            break
    if escolhido is None:
        escolhido = 11
        print("AVISO: história", h["num"], "não cabe nem a 11 pt")
    y = desenhar(c, [tit], esq, AH - TOPO, larg)
    desenhar(c, corpo, esq, y - 2 * mm, larg)
    c.setLineWidth(0.6)
    c.roundRect(esq, BASE, larg, alt_info, 3 * mm, stroke=1, fill=0)
    desenhar(c, info, esq + pad, BASE + alt_info - pad, larg - 2 * pad)


def pagina_ilustracao(c, n, png):
    w = 128 * mm
    h = w * PX_H / PX_W
    x = (AW - w) / 2
    y = AH - 12 * mm - h
    c.drawImage(png, x, y, width=w, height=h)


def pagina_actividade(c, n, titulo, instrucao, png, w_mm=104, topo_mm=46):
    esq, dir_ = margens(n)
    larg = AW - esq - dir_
    tit = Paragraph(esc(titulo), estilo("tt", "Sans-Bold", 19, 24, TA_LEFT, 4))
    ins = Paragraph(esc(instrucao), estilo("ai", "Serif", 11.5, 15.5))
    y = desenhar(c, [tit, ins], esq, AH - TOPO, larg)
    w = w_mm * mm
    h = w * PX_H / PX_W
    x = (AW - w) / 2
    y_img_topo = AH - topo_mm * mm
    if png:
        c.drawImage(png, x, y_img_topo - h, width=w, height=h)
    return x, y_img_topo, w


def pagina_ficha_cultura(c, n, titulo, paragrafos):
    pagina_texto(c, n, titulo, paragrafos)


def construir_pdf(hs, caminho):
    c = canvas.Canvas(caminho, pagesize=A5, initialFontName="Sans", initialFontSize=10)
    c.setTitle(TITULO)
    c.setSubject(SUBTITULO)
    c.setKeywords("livro infantil, colorir, Cokwe, Lunda, Angola")
    # página 1: capa
    c.drawImage(os.path.join(CAPA, "capa-frontal.png"), 0, 0, width=AW, height=AH)
    fim_de_pagina(c)
    n = 2
    # página 2: ficha técnica
    pagina_texto(c, n, "Ficha técnica e direitos", FICHA)
    numero(c, n); fim_de_pagina(c); n += 1
    # página 3: dedicatória
    pagina_texto(c, n, "Dedicatória", DEDICATORIA, centrado=True)
    numero(c, n); fim_de_pagina(c); n += 1
    # página 4: apresentação
    pagina_texto(c, n, "Apresentação do livro", APRESENTACAO)
    numero(c, n); fim_de_pagina(c); n += 1
    # página 5: cultura
    pagina_texto(c, n, "Conhecendo a cultura Lunda Cokwe", CULTURA)
    numero(c, n); fim_de_pagina(c); n += 1
    # páginas 6 a 45: histórias
    for h in hs:
        assert n == 6 + 2 * (h["num"] - 1), ("paginação fora do previsto", h["num"], n)
        pagina_historia(c, n, h)
        numero(c, n); fim_de_pagina(c); n += 1
        pagina_ilustracao(c, n, png_de(h["num"]))
        numero(c, n); fim_de_pagina(c); n += 1
    # páginas 46 a 49: actividades com imagem
    for pg, png in ((46, "46-padroes-sona.png"), (47, "47-completar-desenhos.png"),
                    (48, "48-ligar-animais-habitats.png")):
        assert n == pg
        tit, ins = ACTIVIDADES[pg]
        pagina_actividade(c, n, tit, ins, os.path.join(ILU, png))
        numero(c, n); fim_de_pagina(c); n += 1
    # página 49: palavras em Cokwe, com ícones e linhas
    assert n == 49
    tit, ins = ACTIVIDADES[49]
    x, y_topo, w = pagina_actividade(c, n, tit, ins, os.path.join(ILU, "49-palavras-icones.png"))
    k = w / 1000.0
    etiquetas = [(170, 470, "árvore"), (500, 450, "peixe"), (830, 470, "tambor"),
                 (170, 1000, "casa"), (500, 1000, "lua"), (830, 1000, "água")]
    desvio = {"árvore": 75, "peixe": 95, "tambor": 75, "casa": 150, "lua": 150, "água": 150}
    c.setFont("Sans", 12)
    for ux, base, palavra in etiquetas:
        X = x + ux * k
        Y = y_topo - (base + desvio[palavra]) * k
        c.drawCentredString(X, Y, palavra)
        c.setLineWidth(0.8)
        c.line(X - 17 * mm, Y - 6 * mm, X + 17 * mm, Y - 6 * mm)
    numero(c, n); fim_de_pagina(c); n += 1
    # página 50: desenho livre
    assert n == 50
    tit, ins = ACTIVIDADES[50]
    pagina_actividade(c, n, tit, ins, None)
    numero(c, n); fim_de_pagina(c); n += 1
    assert n == 51, "o livro tem de ter 50 páginas"
    c.save()
    return n - 1


def campo_pagina(par):
    run = par.add_run()
    a = OxmlElement("w:fldChar"); a.set(qn("w:fldCharType"), "begin")
    b = OxmlElement("w:instrText"); b.set(qn("xml:space"), "preserve"); b.text = "PAGE"
    d = OxmlElement("w:fldChar"); d.set(qn("w:fldCharType"), "end")
    run._r.append(a); run._r.append(b); run._r.append(d)


def construir_docx(hs, caminho):
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = "Georgia"
    st.font.size = Pt(12)
    # secção 1: capa, sem margens e sem número de página
    sec0 = doc.sections[0]
    sec0.page_width, sec0.page_height = Cm(14.8), Cm(21.0)
    for m in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(sec0, m, Cm(0.3))

    def quebra():
        doc.add_page_break()

    def par(texto, tam=13, negrito=False, centro=False, espaco=6, fonte=None):
        p = doc.add_paragraph()
        r = p.add_run(texto)
        r.font.size = Pt(tam)
        r.bold = negrito
        if fonte:
            r.font.name = fonte
        if centro:
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(espaco)
        return p

    def imagem(caminho_png, largura_cm):
        doc.add_picture(caminho_png, width=Cm(largura_cm))
        doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER

    # página 1: capa
    imagem(os.path.join(CAPA, "capa-frontal.png"), 14.0)
    # secção 2: miolo, com margens e número de página
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    sec.page_width, sec.page_height = Cm(14.8), Cm(21.0)
    sec.top_margin, sec.bottom_margin = Cm(1.5), Cm(1.6)
    sec.left_margin, sec.right_margin = Cm(2.0), Cm(1.5)
    sec.footer.is_linked_to_previous = False
    rodape = sec.footer.paragraphs[0]
    rodape.alignment = WD_ALIGN_PARAGRAPH.CENTER
    campo_pagina(rodape)
    # página 2: ficha
    par("Ficha técnica e direitos", 16, True, fonte="Arial")
    for t in FICHA:
        par(t.replace("<b>", "").replace("</b>", ""), 10.5, espaco=4)
    quebra()
    # página 3: dedicatória
    par("")
    for t in DEDICATORIA:
        par(t, 14, centro=True, espaco=10)
    quebra()
    # página 4: apresentação
    par("Apresentação do livro", 16, True, fonte="Arial")
    for t in APRESENTACAO:
        par(t, 12)
    quebra()
    # página 5: cultura
    par("Conhecendo a cultura Lunda Cokwe", 16, True, fonte="Arial")
    for t in CULTURA:
        par(t, 12)
    quebra()
    for h in hs:
        par(h["titulo"], 15, True, fonte="Arial", espaco=6)
        for t in h["paragrafos"]:
            par(t, 12, espaco=4)
        par("Mensagem: " + h["mensagem"], 10.5, espaco=3)
        par("Pergunta: " + h["pergunta"], 10.5, espaco=3)
        par("Palavra em Cokwe: " + h["cokwe"], 10.5)
        quebra()
        imagem(png_de(h["num"]), 11.2)
        quebra()
    for pg in (46, 47, 48):
        tit, ins = ACTIVIDADES[pg]
        par(tit, 16, True, fonte="Arial")
        par(ins, 11.5)
        imagem(os.path.join(ILU, {46: "46-padroes-sona.png", 47: "47-completar-desenhos.png",
                                   48: "48-ligar-animais-habitats.png"}[pg]), 9.6)
        quebra()
    tit, ins = ACTIVIDADES[49]
    par(tit, 16, True, fonte="Arial")
    par(ins, 11.5)
    imagem(os.path.join(ILU, "49-palavras-icones.png"), 8.6)
    par("Escreve aqui a palavra em Cokwe: ______________________________", 11)
    quebra()
    tit, ins = ACTIVIDADES[50]
    par(tit, 16, True, fonte="Arial")
    par(ins, 11.5)
    doc.save(caminho)


if __name__ == "__main__":
    historias = ler_historias()
    pdf = os.path.join(SAIDA, "AS-MARAVILHAS-DA-TERRA-LUNDA_miolo-A5.pdf")
    paginas = construir_pdf(historias, pdf)
    print("PDF:", pdf, "| páginas:", paginas)
    docx = os.path.join(SAIDA, "AS-MARAVILHAS-DA-TERRA-LUNDA_editavel.docx")
    construir_docx(historias, docx)
    print("DOCX:", docx)
