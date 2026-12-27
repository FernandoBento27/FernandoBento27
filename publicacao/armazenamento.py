"""Armazenamento privado de APK e de imagens.

Os ficheiros recebem nomes aleatórios e nunca são servidos directamente. A entrega a utilizadores
usa ligações assinadas, que entram na fase 5. Nesta fase o armazenamento é uma pasta local.
A fase 7 troca-o por um armazenamento compatível com S3.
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
    chave = f"{pasta}/{uuid.uuid4().hex}.webp"
    destino = raiz() / chave
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_bytes(conteudo)
    return chave


def caminho_absoluto(chave):
    """Resolve uma chave para um caminho dentro do armazenamento. Recusa caminhos que saiam dele."""
    base = raiz().resolve()
    alvo = (base / chave).resolve()
    if base not in alvo.parents:
        raise ValueError("A chave aponta para fora do armazenamento privado.")
    return alvo
