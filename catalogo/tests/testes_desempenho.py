"""Medidas da primeira visita à página inicial, do contraste e da marcação da página.

O limite de 300 KB é medido sobre o HTML, o CSS e o JavaScript descarregados na primeira visita.
As imagens ficam fora da conta porque têm carregamento tardio: só entram quando aparecem no ecrã.
O teste mede os ficheiros sem compressão, que é o pior caso. Com compressão o total desce.
"""

import re
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles import finders
from django.test import Client

from catalogo.tests.apoio import BaseCatalogoTests

LIMITE_PRIMEIRA_VISITA = 300 * 1024
CONFIGURACAO_TAILWIND = Path(settings.BASE_DIR, "frontend", "tailwind.config.js")


def luminancia(hexadecimal):
    """Luminância relativa de uma cor, pela fórmula do WCAG 2.x."""
    valores = [int(hexadecimal[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    canais = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in valores]
    return 0.2126 * canais[0] + 0.7152 * canais[1] + 0.0722 * canais[2]


def contraste(cor_a, cor_b):
    claro, escuro = sorted([luminancia(cor_a), luminancia(cor_b)], reverse=True)
    return (claro + 0.05) / (escuro + 0.05)


def cores_da_configuracao():
    """Lê as cores do tailwind.config.js. O teste fica com a paleta que o CSS usa."""
    texto = CONFIGURACAO_TAILWIND.read_text(encoding="utf-8")
    return dict(re.findall(r'^\s*"?([a-z-]+)"?:\s*"(#[0-9A-Fa-f]{6})"', texto, re.M))


class DesempenhoDaPaginaInicialTests(BaseCatalogoTests):
    def test_primeira_visita_fica_abaixo_de_300_kb(self):
        for numero in range(1, 13):
            self.criar_app(f"App {numero:02d}", capturas=2)
        resposta = Client().get("/")
        self.assertEqual(resposta.status_code, 200)
        css = Path(finders.find("catalogo/css/app.css")).stat().st_size
        js = Path(finders.find("catalogo/js/htmx.min.js")).stat().st_size
        total = len(resposta.content) + css + js
        self.assertLess(total, LIMITE_PRIMEIRA_VISITA, f"Primeira visita com {total} bytes.")

    def test_todas_as_imagens_da_pagina_inicial_tem_carregamento_tardio(self):
        for numero in range(1, 5):
            self.criar_app(f"App {numero:02d}")
        html = Client().get("/").content.decode()
        imagens = re.findall(r"<img\b[^>]*>", html)
        self.assertTrue(imagens)
        for imagem in imagens:
            self.assertIn('loading="lazy"', imagem)

    def test_pagina_declara_idioma_e_largura_do_ecra(self):
        html = Client().get("/").content.decode()
        self.assertIn('lang="pt-AO"', html)
        self.assertIn('name="viewport" content="width=device-width, initial-scale=1"', html)

    def test_imagens_de_apps_tem_texto_alternativo(self):
        app = self.criar_app("Calculadora", capturas=1)
        html = Client().get(f"/apps/{app.pk}/").content.decode()
        self.assertIn('alt="Ícone de Calculadora"', html)
        self.assertIn('alt="Captura de ecrã 1 de Calculadora"', html)


class ContrasteTests(BaseCatalogoTests):
    """Pares de texto e fundo da paleta, com o mínimo do WCAG AA: 4,5 para texto normal."""

    PARES = [
        ("texto", "fundo"),
        ("texto-suave", "fundo"),
        ("texto-suave", "superficie"),
        ("primaria", "fundo"),
        ("primaria", "superficie"),
        ("destaque", "fundo"),
        ("erro", "fundo"),
        ("superficie", "primaria"),
        ("superficie", "primaria-escura"),
    ]

    def test_pares_de_texto_passam_wcag_aa(self):
        cores = cores_da_configuracao()
        self.assertGreaterEqual(len(cores), 9)
        for texto, fundo in self.PARES:
            with self.subTest(texto=texto, fundo=fundo):
                razao = contraste(cores[texto], cores[fundo])
                self.assertGreaterEqual(razao, 4.5, f"{texto} sobre {fundo}: {razao:.2f}")


class PaletaCompiladaTests(BaseCatalogoTests):
    def test_css_compilado_inclui_as_classes_dos_templates(self):
        css = Path(finders.find("catalogo/css/app.css")).read_text(encoding="utf-8")
        for classe in (".botao", ".campo", ".cartao", ".etiqueta", ".sr-only"):
            with self.subTest(classe=classe):
                self.assertIn(classe, css)
