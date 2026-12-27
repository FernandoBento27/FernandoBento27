#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Controlo de qualidade automático de As Maravilhas da Terra Lunda (ETAPA 6).

Verifica estrutura, contagens, imagens, fontes, marcas de validação e regras
de estilo. Escreve o resultado em relatorio-controlo-qualidade.md.
Execução: python3 controlo_qualidade.py
"""
import glob
import os
import re
import subprocess

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(HERE)
HIST = os.path.join(RAIZ, "02-textos", "01-historias.md")
PDF = os.path.join(RAIZ, "06-exportacao", "AS-MARAVILHAS-DA-TERRA-LUNDA_miolo-A5.pdf")
ILU = os.path.join(RAIZ, "03-ilustracoes", "png")
CAPA = os.path.join(RAIZ, "04-capa")
RELATORIO = os.path.join(HERE, "relatorio-controlo-qualidade.md")

PROIBIDAS = ["além disso", "robusto", "meticuloso", "fomentar", "potenciar",
             "vibrante", "inovador", "de renome", "desafios e perspectivas",
             "papel crucial", "panorama em evolução"]

resultados = []


def registar(nome, ok, detalhe=""):
    resultados.append((nome, ok, detalhe))


def corre(cmd):
    return subprocess.run(cmd, capture_output=True, text=True).stdout


def ler_historias():
    txt = open(HIST, encoding="utf-8").read()
    blocos = re.split(r"^## ", txt, flags=re.M)[1:]
    out = []
    for b in blocos:
        linhas = b.split("\n")
        num = int(linhas[0].split(".", 1)[0])
        corpo, meta = [], {}
        for l in linhas[1:]:
            s = l.strip()
            if not s:
                continue
            m = re.match(r"(Categoria|Mensagem educativa|Pergunta de compreensão|Palavra Cokwe|Nota editorial):", s)
            if m:
                meta[m.group(1)] = s[m.end():].strip()
            else:
                corpo.append(s)
        out.append({"num": num, "palavras": sum(len(c.split()) for c in corpo), "meta": meta, "texto": " ".join(corpo)})
    return out


def main():
    hs = ler_historias()

    # 1. histórias
    registar("Número de histórias = 20", len(hs) == 20, str(len(hs)))
    fora = [h["num"] for h in hs if not 100 <= h["palavras"] <= 160]
    registar("Cada história tem 100 a 160 palavras", not fora,
           "fora do intervalo: " + str(fora) if fora else "todas dentro do intervalo")
    sem_cat = [h["num"] for h in hs if h["meta"].get("Categoria", "")[:1] not in ("A", "B", "C")]
    registar("Cada história tem categoria A, B ou C", not sem_cat,
           "sem categoria: " + str(sem_cat) if sem_cat else "ok")
    sem_msg = [h["num"] for h in hs if not h["meta"].get("Mensagem educativa") or not h["meta"].get("Pergunta de compreensão")]
    registar("Cada história tem mensagem educativa e pergunta", not sem_msg, str(sem_msg) if sem_msg else "ok")
    sem_val = [h["num"] for h in hs if "[VALIDAR COM FALANTE COKWE]" not in h["meta"].get("Palavra Cokwe", "")
               and "VALIDAR" not in h["meta"].get("Palavra Cokwe", "")]
    registar("Cada campo Cokwe está marcado para validação", not sem_val,
           "campos sem marca: " + str(sem_val) if sem_val else "20 de 20 marcados")

    # 2. imagens
    pngs = sorted(glob.glob(os.path.join(ILU, "*.png")))
    erros = []
    for f in pngs:
        im = Image.open(f)
        if im.mode != "1" or im.size != (1748, 2480):
            erros.append(os.path.basename(f) + " " + im.mode + " " + str(im.size))
    registar("Ilustrações PNG em 1 bit (preto e branco) e 1748 × 2480 px", not erros,
           "; ".join(erros) if erros else str(len(pngs)) + " ficheiros conformes")
    capa = Image.open(os.path.join(CAPA, "capa-frontal.png"))
    cont = Image.open(os.path.join(CAPA, "contracapa.png"))
    registar("Capa e contracapa em RGB 1748 × 2480 px",
           capa.mode == "RGB" and cont.mode == "RGB" and capa.size == (1748, 2480) and cont.size == (1748, 2480),
           str(capa.size) + " / " + str(cont.size))

    # 3. PDF
    paginas = re.search(r"Pages:\s+(\d+)", corre(["pdfinfo", PDF])).group(1)
    registar("PDF com 50 páginas", paginas == "50", paginas)
    tamanho = re.search(r"Page size:\s+([\d.]+) x ([\d.]+)", corre(["pdfinfo", PDF]))
    ok_tam = tamanho and abs(float(tamanho.group(1)) - 419.5) < 1 and abs(float(tamanho.group(2)) - 595.3) < 1
    registar("PDF em A5 vertical (148 × 210 mm)", bool(ok_tam), tamanho.group(0) if tamanho else "")
    fontes = corre(["pdffonts", PDF]).splitlines()[2:]
    nao_emb = [l.split()[0] for l in fontes if l.strip() and " no " in l]
    registar("Todas as fontes do PDF estão incorporadas", not nao_emb,
           "não incorporadas: " + ", ".join(nao_emb) if nao_emb else "todas incorporadas")

    # 4. paginação: cada história na sua página de texto e de ilustração
    paginas_txt = []
    for n in range(1, 51):
        paginas_txt.append(corre(["pdftotext", "-f", str(n), "-l", str(n), "-layout", PDF, "-"]))
    falhas = []
    for h in hs:
        pt = 6 + 2 * (h["num"] - 1)
        pi = pt + 1
        titulo = h["meta"].get("Categoria", "")  # placeholder para não confundir
        if "VALIDAR" not in paginas_txt[pt - 1] and "Palavra em Cokwe" not in paginas_txt[pt - 1]:
            falhas.append(f"história {h['num']} sem campo Cokwe na página {pt}")
        img = corre(["pdfimages", "-f", str(pi), "-l", str(pi), "-list", PDF]).splitlines()[2:]
        if not img:
            falhas.append(f"página {pi} sem ilustração")
    registar("Cada história tem texto e ilustração nas páginas previstas", not falhas,
           "; ".join(falhas) if falhas else "páginas 6 a 45 conformes")
    vazias = [n for n, t in enumerate(paginas_txt, start=1)
              if not t.strip() and not corre(["pdfimages", "-f", str(n), "-l", str(n), "-list", PDF]).splitlines()[2:]
              and n != 1]
    registar("Nenhuma página vazia (sem texto nem imagem)", not vazias,
           "páginas vazias: " + str(vazias) if vazias else "nenhuma")
    marcas = sum(t.count("VALIDAR COM FALANTE COKWE") for t in paginas_txt)
    registar("Marcas [VALIDAR COM FALANTE COKWE] no PDF", marcas == 20, f"{marcas} marcas")

    # 5. estilo e linguagem
    textos = [HIST] + glob.glob(os.path.join(RAIZ, "01-planeamento", "*.md")) + \
             glob.glob(os.path.join(RAIZ, "02-textos", "*.md")) + glob.glob(os.path.join(RAIZ, "07-producao", "*.md"))
    travessoes, proibidas = 0, []
    for f in textos:
        if os.path.basename(f) == os.path.basename(RELATORIO):
            continue
        s = open(f, encoding="utf-8").read()
        travessoes += s.count("\u2014")
        for w in PROIBIDAS:
            if w in s.lower():
                proibidas.append(f"{os.path.basename(f)}: {w}")
    registar("Sem travessão longo nos documentos", travessoes == 0, f"{travessoes} ocorrências")
    registar("Sem vocabulário típico de IA nas expressões proibidas", not proibidas,
           "; ".join(proibidas) if proibidas else "nenhuma ocorrência")

    # escrever relatório
    linhas = ["# Controlo de qualidade: As Maravilhas da Terra Lunda", "",
              "Relatório gerado por `controlo_qualidade.py`. Cobre a verificação automática (ETAPA 6).",
              "A revisão humana por editor, falante Cokwe e investigador continua pendente.", "",
              "| Verificação | Resultado | Detalhe |", "|---|---|---|"]
    for nome, ok, det in resultados:
        linhas.append(f"| {nome} | {'passou' if ok else 'falhou'} | {det} |")
    passaram = sum(1 for _, ok, _ in resultados if ok)
    linhas += ["", f"Total: {passaram} de {len(resultados)} verificações passaram.", ""]
    open(RELATORIO, "w", encoding="utf-8").write("\n".join(linhas))
    for nome, ok, det in resultados:
        print("OK  " if ok else "FALHA", nome, "|", det)
    print("relatório:", RELATORIO)


if __name__ == "__main__":
    main()
