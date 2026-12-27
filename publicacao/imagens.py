"""Validação e conversão de ícones e capturas de ecrã para WebP.

A validação aceita PNG, JPEG e WebP, com até 4096 pixels de lado. Os requisitos de dimensão
exactos do ícone e das capturas ainda não foram definidos na fase 1.
"""

from io import BytesIO

from PIL import Image, UnidentifiedImageError

FORMATOS = {"PNG", "JPEG", "WEBP"}
LADO_MAXIMO = 4096
QUALIDADE_WEBP = 85


class ImagemInvalida(Exception):
    pass


def normalizar_para_webp(ficheiro):
    try:
        ficheiro.seek(0)
        with Image.open(ficheiro) as imagem:
            if imagem.format not in FORMATOS:
                raise ImagemInvalida("A imagem tem de ser PNG, JPEG ou WebP.")
            largura, altura = imagem.size
            if max(largura, altura) > LADO_MAXIMO:
                raise ImagemInvalida(f"A imagem tem mais de {LADO_MAXIMO} pixels de lado.")
            imagem.load()
            saida = BytesIO()
            imagem.convert("RGBA").save(saida, format="WEBP", quality=QUALIDADE_WEBP)
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        raise ImagemInvalida("O ficheiro não é uma imagem válida.")
    return saida.getvalue()
