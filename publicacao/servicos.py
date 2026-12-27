"""Operações de publicação: criar uma app, submeter uma versão, aprovar, rejeitar e publicar.

Cada operação que muda o estado de uma versão regista-se na auditoria.
"""

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from auditoria import servicos as auditoria
from publicacao import armazenamento, imagens
from publicacao.estados import Estado, mudar_estado
from publicacao.models import App, Categoria, CapturaEcra, Preco, Revisao, RegistoGoogle, VersaoApp
from publicacao.tasks import analisar_versao

MAXIMO_CAPTURAS = 8
MEGABYTE = 1024 * 1024


class OperacaoInvalida(Exception):
    """A operação não é permitida no estado actual. A API responde 409."""


class DadosInvalidos(OperacaoInvalida):
    """Os dados enviados não cumprem a regra. A API responde 400."""


def criar_categoria(dados, administrador, origem=""):
    """Cria uma categoria do catálogo. O nome e o identificador não podem repetir-se."""
    if Categoria.objects.filter(Q(nome__iexact=dados["nome"]) | Q(slug=dados["slug"])).exists():
        raise OperacaoInvalida("Já existe uma categoria com este nome ou este identificador.")
    with transaction.atomic():
        categoria = Categoria.objects.create(nome=dados["nome"], slug=dados["slug"], ativa=dados["ativa"])
        auditoria.registar("criar_categoria", actor=administrador, objecto=f"Categoria:{categoria.pk}", origem=origem)
    return categoria


def criar_app(perfil, dados, icone, capturas, origem=""):
    """Cria a app com o ícone, as capturas e o preço inicial. As imagens são validadas antes de gravar."""
    if len(capturas) > MAXIMO_CAPTURAS:
        raise DadosInvalidos(f"Pode enviar até {MAXIMO_CAPTURAS} capturas de ecrã.")
    try:
        icone_webp = imagens.normalizar_para_webp(icone)
        capturas_webp = [imagens.normalizar_para_webp(ficheiro) for ficheiro in capturas]
    except imagens.ImagemInvalida as erro:
        raise DadosInvalidos(str(erro))

    preco_cent = dados.get("preco_cent", 0)
    with transaction.atomic():
        app = App.objects.create(
            programador=perfil,
            categoria=dados["categoria"],
            nome=dados["nome"],
            descricao=dados["descricao"],
            politica_privacidade=dados["politica_privacidade"],
            contacto_apoio=dados["contacto_apoio"],
            classificacao_etaria=dados["classificacao_etaria"],
            icone=armazenamento.guardar_imagem(icone_webp, "icones"),
        )
        Preco.objects.create(app=app, valor_cent=preco_cent, valido_de=timezone.localdate())
        for ordem, conteudo in enumerate(capturas_webp, start=1):
            CapturaEcra.objects.create(app=app, ficheiro=armazenamento.guardar_imagem(conteudo, "capturas"), ordem=ordem)
        auditoria.registar("criar_app", actor=perfil.utilizador, objecto=f"App:{app.pk}", origem=origem)
        if preco_cent > 0 and not perfil.tem_apps_pagas:
            # A partir daqui a conta fica sujeita aos dois factores em todas as áreas de programador (RF-18).
            perfil.tem_apps_pagas = True
            perfil.save(update_fields=["tem_apps_pagas"])
            auditoria.registar("ativar_apps_pagas", actor=perfil.utilizador, objecto=f"PerfilProgramador:{perfil.pk}", origem=origem)
    return app


def submeter_versao(app, ficheiro, utilizador, origem=""):
    """Guarda o APK e põe a versão em análise automática. A análise corre depois do commit."""
    limite = settings.ANGOAPPS_LIMITE_APK_MB * MEGABYTE
    try:
        chave = armazenamento.guardar_apk(ficheiro, limite)
    except armazenamento.LimiteExcedido as erro:
        raise DadosInvalidos(str(erro))

    with transaction.atomic():
        versao = VersaoApp.objects.create(app=app, caminho=chave)
        mudar_estado(versao, Estado.ANALISE)
        versao.submetida_em = timezone.now()
        versao.save(update_fields=["submetida_em"])
        auditoria.registar("submeter_versao", actor=utilizador, objecto=f"VersaoApp:{versao.pk}", origem=origem)
        transaction.on_commit(lambda: analisar_versao.delay(versao.pk))
    return versao


def _exigir_estado(versao, *estados):
    if versao.estado not in estados:
        atual = versao.get_estado_display()
        raise OperacaoInvalida(f"A versão está '{atual}' e esta operação não se aplica a esse estado.")


def aprovar(versao, revisor):
    _exigir_estado(versao, Estado.REVISAO)
    if versao.registo_google not in (RegistoGoogle.REGISTADO, RegistoGoogle.CONFIRMADO_PELO_REVISOR):
        raise OperacaoInvalida("O registo do pacote na Google ainda não foi confirmado.")
    with transaction.atomic():
        mudar_estado(versao, Estado.APROVADA)
        Revisao.objects.create(versao=versao, revisor=revisor, decisao=Revisao.Decisao.APROVADA)
        auditoria.registar("aprovar_versao", actor=revisor, objecto=f"VersaoApp:{versao.pk}")
    return versao


def rejeitar(versao, revisor, motivo):
    motivo = (motivo or "").strip()
    if not motivo:
        raise DadosInvalidos("O motivo da rejeição é obrigatório.")
    _exigir_estado(versao, Estado.REVISAO)
    with transaction.atomic():
        mudar_estado(versao, Estado.REJEITADA)
        versao.motivo_rejeicao = motivo
        versao.save(update_fields=["motivo_rejeicao"])
        Revisao.objects.create(versao=versao, revisor=revisor, decisao=Revisao.Decisao.REJEITADA, motivo=motivo)
        auditoria.registar("rejeitar_versao", actor=revisor, objecto=f"VersaoApp:{versao.pk}", dados={"motivo": motivo})
    return versao


def confirmar_registo(versao, revisor, prova):
    prova = (prova or "").strip()
    if not prova:
        raise DadosInvalidos("Indique a prova de registo do pacote na Google.")
    _exigir_estado(versao, Estado.REVISAO)
    if versao.registo_google != RegistoGoogle.POR_CONFIRMAR:
        raise OperacaoInvalida("Esta versão não está à espera de confirmação do registo.")
    with transaction.atomic():
        versao.registo_google = RegistoGoogle.CONFIRMADO_PELO_REVISOR
        versao.save(update_fields=["registo_google"])
        Revisao.objects.create(versao=versao, revisor=revisor, decisao=Revisao.Decisao.REGISTO_CONFIRMADO, motivo=prova)
        auditoria.registar("confirmar_registo_google", actor=revisor, objecto=f"VersaoApp:{versao.pk}", dados={"prova": prova})
    return versao


def publicar(versao, utilizador, origem=""):
    _exigir_estado(versao, Estado.APROVADA)
    with transaction.atomic():
        mudar_estado(versao, Estado.PUBLICADA)
        versao.publicada_em = timezone.now()
        versao.save(update_fields=["publicada_em"])
        auditoria.registar("publicar_versao", actor=utilizador, objecto=f"VersaoApp:{versao.pk}", origem=origem)
    return versao

