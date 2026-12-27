"""Armazenamento de APK e de imagens.

Há duas pastas. A privada guarda os APK e nunca é servida directamente: a entrega a utilizadores
usa ligações assinadas, que entram na fase 5. A pública guarda ícones e capturas de ecrã, que o
catálogo mostra a qualquer visitante. Ambas recebem nomes aleatórios.

Nesta fase o armazenamento é uma pasta local. A fase 7 troca-o por um armazenamento compatível com S3.
"""

import uuid
from pathlib import Path

from django.conf import settings


class LimiteExcedido(Exception):
    pass


def raiz():
    pasta = Path(settings.ANGOAPPS_ARMAZENAMENTO)
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def raiz_publica():
    pasta = Path(settings.ANGOAPPS_ARMAZENAMENTO_PUBLICO)
    pasta.mkdir(parents=True, exist_ok=True)
    return pasta


def guardar_apk(ficheiro, limite_bytes):
    """Copia o APK recebido para o armazenamento. Apaga o ficheiro parcial se passar do limite."""
    chave = f"apks/{uuid.uuid4().hex}.apk"
    destino = raiz() / chave
    destino.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    try:
        with open(destino, "wb") as saida:
            for bloco in ficheiro.chunks():
                total += len(bloco)
                if total > limite_bytes:
                    raise LimiteExcedido(f"O APK ultrapassa o limite de {limite_bytes} bytes.")
                saida.write(bloco)
    except LimiteExcedido:
        destino.unlink(missing_ok=True)
        raise
    return chave


def guardar_imagem(conteudo, pasta):
    """Grava uma imagem já convertida para WebP na pasta pública e devolve a chave."""
    chave = f"{pasta}/{uuid.uuid4().hex}.webp"
    destino = raiz_publica() / chave
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(conteudo)
    return chave


def caminho_absoluto(chave):
    """Resolve uma chave para um caminho dentro do armazenamento privado. Recusa caminhos que saiam dele."""
    return _dentro_de(raiz(), chave)


def caminho_publico(chave):
    """Resolve uma chave para um caminho dentro da pasta pública. Recusa caminhos que saiam dela."""
    return _dentro_de(raiz_publica(), chave)


def _dentro_de(pasta, chave):
    base = pasta.resolve()
    alvo = (base / chave).resolve()
    if base not in alvo.parents:
        raise ValueError("A chave aponta para fora do armazenamento.")
    return alvo
