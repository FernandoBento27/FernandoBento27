"""Lê a identidade da marca a partir de marca.toml, na raiz do repositório."""

import tomllib
from pathlib import Path

CAMINHO_MARCA = Path(__file__).resolve().parent.parent / "marca.toml"


def carregar_marca(caminho=CAMINHO_MARCA):
    with open(caminho, "rb") as ficheiro:
        return tomllib.load(ficheiro)


MARCA = carregar_marca()
