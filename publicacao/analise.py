"""Análise automática de uma versão: worker isolado mais as verificações da loja.

Os passos 1, 2, 3, 7 e 8 correm no worker, num processo à parte, sem Django e sem base de dados.
Os passos 4, 5, 6 e 9 precisam de dados da loja e correm aqui, depois de o worker devolver o relatório.
A falha em qualquer passo rejeita a versão, com o motivo gravado.
"""

import json
import logging
import subprocess
import sys

from django.conf import settings
from django.db import transaction
from django.db.models import Max

from analise.passos import ambiente_minimo
from auditoria import servicos as auditoria
from publicacao import armazenamento, registo_google
from publicacao.estados import ESTADOS_ACEITES, Estado, mudar_estado
from publicacao.models import RegistoGoogle, ResultadoAnalise, VersaoApp

logger = logging.getLogger(__name__)
MEGABYTE = 1024 * 1024


def _falha_de_execucao(detalhe):
    return {
        "ok": False,
        "metadados": None,
        "permissoes_sensiveis": [],
        "passos": [{"passo": 0, "verificacao": "execucao_worker", "resultado": "falhou", "detalhe": detalhe}],
    }


def correr_worker(caminho):
    """Corre o worker num processo à parte, com ambiente mínimo. Qualquer erro de execução vira falha."""
    tempo_ferramenta = settings.ANGOAPPS_TEMPO_LIMITE_FERRAMENTA_S
    comando = [
        sys.executable, "-m", "analise", str(caminho),
        "--limite-bytes", str(settings.ANGOAPPS_LIMITE_APK_MB * MEGABYTE),
        "--aapt", settings.ANGOAPPS_FERRAMENTA_AAPT,
        "--apksigner", settings.ANGOAPPS_FERRAMENTA_APKSIGNER,
        "--clamscan", settings.ANGOAPPS_FERRAMENTA_CLAMSCAN,
        "--timeout", str(tempo_ferramenta),
    ]
    if settings.ANGOAPPS_CLAMAV_BD:
        comando += ["--bd-clamav", settings.ANGOAPPS_CLAMAV_BD]
    try:
        resultado = subprocess.run(
            comando,
            capture_output=True,
            text=True,
            timeout=tempo_ferramenta * 5,
            cwd=settings.BASE_DIR,
            env=ambiente_minimo(),
            check=False,
        )
    except subprocess.TimeoutExpired:
        return _falha_de_execucao("a análise excedeu o tempo limite")
    if resultado.returncode != 0:
        logger.error("Worker de análise terminou com código %s: %s", resultado.returncode, resultado.stderr[-500:])
        return _falha_de_execucao(f"o worker de análise terminou com código {resultado.returncode}")
    try:
        return json.loads(resultado.stdout)
    except ValueError:
        return _falha_de_execucao("o worker de análise não devolveu um relatório válido")


def _anteriores_aceites(versao):
    return VersaoApp.objects.filter(app=versao.app, estado__in=ESTADOS_ACEITES).exclude(pk=versao.pk)


def verificar_loja(versao, metadados):
    """Passos 4, 5, 6 e 9. Devolve (lista de passos, estado do registo na Google).

    A lista para no primeiro passo que falha. Os passos seguintes não são avaliados.
    """
    passos = []
    certificado = metadados["certificado_sha256"]
    pacote = metadados["nome_pacote"]
    codigo = metadados["version_code"]
    anteriores = _anteriores_aceites(versao)

    # Passo 4: mesmo certificado das versões aceites desta app. A rotação de chave não está implementada.
    if anteriores.exists() and anteriores.exclude(certificado_sha256=certificado).exists():
        passos.append((4, "certificado", "falhou",
                       "o certificado é diferente do das versões anteriores; a rotação de chave não está suportada nesta fase"))
        return passos, None
    passos.append((4, "certificado", "ok",
                   "mesmo certificado das versões anteriores" if anteriores.exists() else "primeira versão aceite desta app"))

    # Passo 5: o nome do pacote não pode pertencer a outra app, nem mudar entre versões da mesma app.
    outra_app = (
        VersaoApp.objects.exclude(app=versao.app)
        .filter(nome_pacote=pacote)
        .exclude(estado__in=[Estado.RASCUNHO, Estado.REJEITADA])
        .exists()
    )
    if outra_app:
        passos.append((5, "nome_pacote", "falhou", f"o nome de pacote {pacote} já pertence a outra app da loja"))
        return passos, None
    if anteriores.exclude(nome_pacote=pacote).exists():
        passos.append((5, "nome_pacote", "falhou", "o nome de pacote é diferente do das versões anteriores desta app"))
        return passos, None
    passos.append((5, "nome_pacote", "ok", f"nome de pacote {pacote} disponível para esta app"))

    # Passo 6: versionCode estritamente superior a todas as versões aceites desta app.
    maior = anteriores.aggregate(maximo=Max("version_code"))["maximo"]
    if maior is not None and codigo <= maior:
        passos.append((6, "version_code", "falhou",
                       f"o versionCode {codigo} não é superior ao já aceite ({maior})"))
        return passos, None
    passos.append((6, "version_code", "ok", f"versionCode {codigo} superior a {maior if maior is not None else 'nenhum'}"))

    # Passo 9: registo do pacote na Google. Sem a consulta, fica por confirmar pelo revisor.
    estado_registo = registo_google.consultar(pacote, certificado)
    if estado_registo == registo_google.REGISTADO:
        passos.append((9, "registo_google", "ok", "pacote registado na Google"))
        return passos, RegistoGoogle.REGISTADO
    if estado_registo == registo_google.NAO_REGISTADO:
        passos.append((9, "registo_google", "falhou", "o pacote não está registado na Google"))
        return passos, RegistoGoogle.NAO_REGISTADO
    passos.append((9, "registo_google", "por_confirmar",
                   "a consulta à Google não está configurada: o revisor confirma a prova de registo"))
    return passos, RegistoGoogle.POR_CONFIRMAR


def _aplicar_metadados(versao, metadados):
    versao.numero_versao = metadados["version_name"][:40]
    versao.version_code = metadados["version_code"]
    versao.nome_pacote = metadados["nome_pacote"]
    versao.sdk_minimo = metadados["sdk_minimo"]
    versao.sha256 = metadados["sha256"]
    versao.certificado_sha256 = metadados["certificado_sha256"]
    versao.permissoes = metadados["permissoes"]
    versao.tamanho = metadados["tamanho"]


def executar_analise(versao_id):
    """Corre a análise completa de uma versão e aplica a transição de estado. Idempotente."""
    versao = VersaoApp.objects.select_related("app").get(pk=versao_id)
    if versao.estado != Estado.ANALISE:
        return versao

    relatorio = correr_worker(armazenamento.caminho_absoluto(versao.caminho))
    passos = [dict(passo) for passo in relatorio["passos"]]
    falha = None

    with transaction.atomic():
        versao = VersaoApp.objects.select_for_update().select_related("app").get(pk=versao_id)
        if versao.estado != Estado.ANALISE:
            return versao

        if relatorio["ok"]:
            _aplicar_metadados(versao, relatorio["metadados"])
            passos_loja, estado_registo = verificar_loja(versao, relatorio["metadados"])
            passos += [
                {"passo": n, "verificacao": v, "resultado": r, "detalhe": d}
                for n, v, r, d in passos_loja
            ]
            if estado_registo:
                versao.registo_google = estado_registo
            falha = next((p["detalhe"] for p in passos if p["resultado"] == "falhou"), None)
        else:
            falha = next(p["detalhe"] for p in passos if p["resultado"] == "falhou")

        ResultadoAnalise.objects.bulk_create([
            ResultadoAnalise(versao=versao, passo=p["passo"], verificacao=p["verificacao"],
                             resultado=p["resultado"], detalhe=p["detalhe"])
            for p in passos
        ])

        if falha:
            versao.motivo_rejeicao = falha
            mudar_estado(versao, Estado.REJEITADA)
        else:
            mudar_estado(versao, Estado.REVISAO)
        versao.save()

        auditoria.registar(
            "analise_concluida",
            objecto=f"VersaoApp:{versao.pk}",
            dados={"estado": versao.estado, "motivo": versao.motivo_rejeicao},
            origem="analise",
        )
    return versao
