"""Estados de uma versão de app e as transições permitidas entre eles.

As transições seguem o diagrama de estados da fase 1, em docs/fase-1-especificacao.md.
Qualquer mudança de estado passa por `mudar_estado`, que recusa as transições fora da tabela.
"""

from django.db import models


class Estado(models.TextChoices):
    RASCUNHO = "rascunho", "Rascunho"
    ANALISE = "analise_automatica", "Em análise automática"
    REVISAO = "revisao_humana", "Em revisão humana"
    APROVADA = "aprovada", "Aprovada"
    PUBLICADA = "publicada", "Publicada"
    REJEITADA = "rejeitada", "Rejeitada"
    SUSPENSA = "suspensa", "Suspensa"


TRANSICOES = {
    Estado.RASCUNHO: {Estado.ANALISE},
    Estado.ANALISE: {Estado.REJEITADA, Estado.REVISAO},
    Estado.REVISAO: {Estado.REJEITADA, Estado.APROVADA},
    Estado.APROVADA: {Estado.PUBLICADA},
    Estado.PUBLICADA: {Estado.SUSPENSA},
    Estado.SUSPENSA: {Estado.PUBLICADA},
    Estado.REJEITADA: set(),
}

# Versões que já passaram a análise automática e não foram rejeitadas.
# Contam para as verificações de certificado, pacote e versionCode.
ESTADOS_ACEITES = {Estado.REVISAO, Estado.APROVADA, Estado.PUBLICADA, Estado.SUSPENSA}


class TransicaoInvalida(Exception):
    pass


def mudar_estado(versao, novo):
    if novo not in TRANSICOES[versao.estado]:
        raise TransicaoInvalida(f"Não é possível passar de {versao.estado} para {novo}.")
    versao.estado = novo
    versao.save(update_fields=["estado"])
    return versao
