"""Consulta ao registo de pacotes na Google, passo 9 da análise.

A consulta à Android Developer ID Status API ainda não está implementada. O endereço e o formato
do pedido vêm da documentação oficial da Google, que não foi possível ler a partir deste ambiente.
Sem a consulta, o passo fica por confirmar e o revisor confirma a prova de registo.
"""

import logging

from django.conf import settings

logger = logging.getLogger(__name__)

REGISTADO = "registado"
NAO_REGISTADO = "nao_registado"
POR_CONFIRMAR = "por_confirmar"


def consultar(nome_pacote, certificado_sha256):
    """Devolve REGISTADO, NAO_REGISTADO ou POR_CONFIRMAR. Nunca devolve REGISTADO sem a consulta real."""
    if settings.ANGOAPPS_GOOGLE_API_CHAVE:
        logger.warning("Chave da Google definida, mas a consulta ainda não está implementada: fica por confirmar.")
    return POR_CONFIRMAR
