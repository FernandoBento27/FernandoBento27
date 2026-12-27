"""Operações do catálogo: instalar, avaliar, responder a uma avaliação e denunciar uma app.

Cada regra de quem pode fazer o quê fica aqui, e não só nas vistas. A API e as páginas usam o mesmo código.
"""

from django.db import IntegrityError, transaction

from catalogo.models import MOTIVOS_DENUNCIA, Avaliacao, Denuncia, Instalacao, RespostaAvaliacao
from publicacao import consultas
from publicacao.servicos import DadosInvalidos, OperacaoInvalida

ESTRELAS_MINIMAS = 1
ESTRELAS_MAXIMAS = 5


class NaoPermitido(Exception):
    """A conta não pode fazer esta operação. A API responde 403."""


def registar_instalacao(utilizador, app):
    """Regista que o utilizador instalou a app. Só funciona para apps visíveis no catálogo."""
    if not consultas.apps_no_catalogo().filter(pk=app.pk).exists():
        raise OperacaoInvalida("Esta app não está disponível no catálogo.")
    instalacao, _ = Instalacao.objects.get_or_create(utilizador=utilizador, app=app)
    return instalacao


def avaliar(utilizador, app, estrelas, texto=""):
    if not Instalacao.objects.filter(utilizador=utilizador, app=app).exists():
        raise NaoPermitido("Só pode avaliar as apps que instalou.")
    if not isinstance(estrelas, int) or not ESTRELAS_MINIMAS <= estrelas <= ESTRELAS_MAXIMAS:
        raise DadosInvalidos("Escolha de 1 a 5 estrelas.")
    texto = (texto or "").strip()
    try:
        with transaction.atomic():
            return Avaliacao.objects.create(app=app, utilizador=utilizador, estrelas=estrelas, texto=texto)
    except IntegrityError:
        raise OperacaoInvalida("Já avaliou esta app. Cada utilizador avalia cada app uma vez.")


def responder_avaliacao(perfil, avaliacao, texto):
    """Só o programador da app pode responder, e só uma vez por avaliação."""
    if avaliacao.app.programador_id != perfil.pk:
        raise NaoPermitido("Só o programador da app pode responder a esta avaliação.")
    texto = (texto or "").strip()
    if not texto:
        raise DadosInvalidos("Escreva a resposta antes de a enviar.")
    try:
        with transaction.atomic():
            return RespostaAvaliacao.objects.create(avaliacao=avaliacao, texto=texto)
    except IntegrityError:
        raise OperacaoInvalida("Esta avaliação já tem resposta. Cada avaliação admite uma única resposta.")


def denunciar(utilizador, app, motivo, detalhe=""):
    if motivo not in dict(MOTIVOS_DENUNCIA):
        raise DadosInvalidos("Escolha um motivo da lista.")
    if not consultas.apps_no_catalogo().filter(pk=app.pk).exists():
        raise OperacaoInvalida("Esta app já não está disponível para denúncia.")
    try:
        with transaction.atomic():
            return Denuncia.objects.create(
                app=app, utilizador=utilizador, motivo=motivo, detalhe=(detalhe or "").strip()
            )
    except IntegrityError:
        raise OperacaoInvalida("Já denunciou esta app.")
