"""Contagem de tentativas com a cache do Django (Redis em produção)."""

from django.core.cache import cache


def atingido(chave, maximo):
    return cache.get(chave, 0) >= maximo


def somar(chave, janela_segundos):
    if not cache.add(chave, 1, janela_segundos):
        try:
            cache.incr(chave)
        except ValueError:
            cache.set(chave, 1, janela_segundos)


def limpar(chave):
    cache.delete(chave)
