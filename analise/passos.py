"""Verificações técnicas de um APK: passos 1, 2, 3, 7 e 8 da fase 1.

Este módulo corre num processo próprio. Não importa o Django e não acede à base de dados.
Lê o ficheiro com ferramentas de assinatura e de manifesto, e nunca o executa.
Os passos 4, 5, 6 e 9 dependem de dados da loja e ficam na aplicação principal.

A análise para no primeiro passo que falha. Os passos seguintes não correm.
"""

import hashlib
import os
import re
import subprocess
import tempfile
import zipfile

PERMISSOES_SENSIVEIS = {
    "android.permission.SEND_SMS": "enviar SMS",
    "android.permission.RECEIVE_SMS": "receber SMS",
    "android.permission.READ_SMS": "ler SMS",
    "android.permission.RECEIVE_MMS": "receber MMS",
    "android.permission.RECEIVE_WAP_PUSH": "receber mensagens WAP push",
    "android.permission.CALL_PHONE": "fazer chamadas",
    "android.permission.READ_CALL_LOG": "ler o registo de chamadas",
    "android.permission.WRITE_CALL_LOG": "escrever o registo de chamadas",
    "android.permission.PROCESS_OUTGOING_CALLS": "interceptar chamadas em saída",
    "android.permission.ANSWER_PHONE_CALLS": "atender chamadas",
    "android.permission.BIND_ACCESSIBILITY_SERVICE": "serviço de acessibilidade",
    "android.permission.BIND_DEVICE_ADMIN": "administração do aparelho",
    "android.permission.REQUEST_INSTALL_PACKAGES": "instalação de pacotes",
}

RE_PACOTE = re.compile(r"^package: name='([^']*)' versionCode='([^']*)' versionName='([^']*)'", re.M)
RE_SDK_MINIMO = re.compile(r"^sdkVersion:'(\d+)'", re.M)
RE_PERMISSAO = re.compile(r"^uses-permission(?:-sdk-\d+)?: name='([^']+)'", re.M)
RE_CERTIFICADO = re.compile(r"certificate SHA-256 digest: ([0-9a-f]{64})")
RE_INFECTADO = re.compile(r": (.+) FOUND$", re.M)
RE_NOME_PACOTE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z][A-Za-z0-9_]*)+$")
MAGIA_ZIP = b"PK\x03\x04"
TAMANHO_BLOCO = 1024 * 1024


class Falha(Exception):
    """Um passo falhou. A mensagem diz porquê, em português, para o revisor e o programador."""


def ambiente_minimo():
    """Só as variáveis que as ferramentas precisam. Credenciais e endereços da aplicação ficam de fora."""
    ambiente = {"PATH": os.environ.get("PATH", ""), "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"}
    if os.environ.get("JAVA_HOME"):
        ambiente["JAVA_HOME"] = os.environ["JAVA_HOME"]
    return ambiente


def _correr(comando, timeout, diretorio):
    try:
        return subprocess.run(
            comando,
            capture_output=True,
            text=True,
            timeout=timeout,
            cwd=diretorio,
            env=ambiente_minimo(),
            check=False,
        )
    except FileNotFoundError:
        raise Falha(f"ferramenta ausente nesta instalação: {comando[0]}")
    except subprocess.TimeoutExpired:
        raise Falha(f"{os.path.basename(comando[0])} excedeu o tempo limite de {timeout} segundos")


def sha256_do_ficheiro(caminho):
    digest = hashlib.sha256()
    with open(caminho, "rb") as ficheiro:
        for bloco in iter(lambda: ficheiro.read(TAMANHO_BLOCO), b""):
            digest.update(bloco)
    return digest.hexdigest()


def verificar_tipo_e_tamanho(caminho, limite_bytes):
    tamanho = os.path.getsize(caminho)
    if tamanho == 0:
        raise Falha("o ficheiro está vazio")
    if tamanho > limite_bytes:
        raise Falha(f"o ficheiro tem {tamanho} bytes e o limite é {limite_bytes}")
    with open(caminho, "rb") as ficheiro:
        if ficheiro.read(4) != MAGIA_ZIP:
            raise Falha("o conteúdo não é um ficheiro ZIP, e um APK tem de o ser")
    try:
        with zipfile.ZipFile(caminho) as pacote:
            nomes = pacote.namelist()
    except zipfile.BadZipFile:
        raise Falha("o ficheiro ZIP está corrompido")
    if "AndroidManifest.xml" not in nomes:
        raise Falha("o pacote não contém AndroidManifest.xml")
    return tamanho


def verificar_assinatura(caminho, apksigner, timeout, diretorio):
    resultado = _correr([apksigner, "verify", "--print-certs", caminho], timeout, diretorio)
    if resultado.returncode != 0:
        raise Falha("a assinatura não é válida, ou o APK não está assinado")
    certificados = set(RE_CERTIFICADO.findall(resultado.stdout))
    if not certificados:
        raise Falha("não foi possível ler o certificado de assinatura")
    if len(certificados) > 1:
        raise Falha("o APK tem mais de um certificado de assinatura")
    return certificados.pop()


def ler_metadados(caminho, aapt, timeout, diretorio):
    resultado = _correr([aapt, "dump", "badging", caminho], timeout, diretorio)
    if resultado.returncode != 0:
        raise Falha("não foi possível ler o manifesto com aapt")
    texto = resultado.stdout
    cabecalho = RE_PACOTE.search(texto)
    if not cabecalho:
        raise Falha("o manifesto não tem o nome do pacote")
    nome_pacote, version_code, version_name = cabecalho.groups()
    if not RE_NOME_PACOTE.match(nome_pacote):
        raise Falha(f"nome de pacote inválido: {nome_pacote}")
    if not version_code.isdigit():
        raise Falha("o manifesto não tem um versionCode numérico")
    sdk_minimo = RE_SDK_MINIMO.search(texto)
    if not sdk_minimo:
        raise Falha("o manifesto não tem minSdkVersion")
    return {
        "nome_pacote": nome_pacote,
        "version_code": int(version_code),
        "version_name": version_name,
        "sdk_minimo": int(sdk_minimo.group(1)),
        "permissoes": sorted(set(RE_PERMISSAO.findall(texto))),
    }


def verificar_antivirus(caminho, clamscan, base_de_dados, timeout, diretorio):
    comando = [clamscan, "--no-summary", "--infected"]
    if base_de_dados:
        comando += ["-d", base_de_dados]
    comando.append(caminho)
    resultado = _correr(comando, timeout, diretorio)
    if resultado.returncode == 0:
        return "nenhuma ameaça encontrada"
    if resultado.returncode == 1:
        encontrado = RE_INFECTADO.search(resultado.stdout)
        nome = encontrado.group(1) if encontrado else "nome desconhecido"
        raise Falha(f"ameaça encontrada pelo antivírus: {nome}")
    raise Falha("a análise antivírus não foi concluída")


def analisar(caminho, *, limite_bytes, aapt, apksigner, clamscan, base_de_dados=None, timeout=120):
    """Corre os passos por ordem e devolve o relatório que a aplicação grava."""
    passos = []
    relatorio = {"ok": False, "passos": passos, "metadados": None, "permissoes_sensiveis": []}

    def registar(numero, verificacao, resultado, detalhe):
        passos.append({"passo": numero, "verificacao": verificacao, "resultado": resultado, "detalhe": detalhe})

    # Guarda o passo em curso para que uma falha seja registada no passo certo.
    etapa = (1, "tipo_ficheiro")
    with tempfile.TemporaryDirectory() as diretorio:
        try:
            tamanho = verificar_tipo_e_tamanho(caminho, limite_bytes)
            registar(1, "tipo_ficheiro", "ok", f"ZIP válido com AndroidManifest.xml, {tamanho} bytes")

            etapa = (2, "assinatura")
            certificado = verificar_assinatura(caminho, apksigner, timeout, diretorio)
            registar(2, "assinatura", "ok", f"assinatura válida, certificado {certificado[:16]}...")

            etapa = (2, "metadados")
            metadados = ler_metadados(caminho, aapt, timeout, diretorio)
            registar(2, "metadados", "ok", f"pacote {metadados['nome_pacote']}, versionCode {metadados['version_code']}")

            etapa = (3, "impressao_digital")
            sha256 = sha256_do_ficheiro(caminho)
            registar(3, "impressao_digital", "ok", f"SHA-256 do ficheiro {sha256[:16]}...")

            etapa = (7, "antivirus")
            registar(7, "antivirus", "ok", verificar_antivirus(caminho, clamscan, base_de_dados, timeout, diretorio))
            registar(7, "analise_estatica_mobsf", "nao_executado", "integração com MobSF ainda não implementada")

            etapa = (8, "permissoes_sensiveis")
            sensiveis = [
                {"permissao": permissao, "uso": PERMISSOES_SENSIVEIS[permissao]}
                for permissao in metadados["permissoes"]
                if permissao in PERMISSOES_SENSIVEIS
            ]
            if sensiveis:
                usos = ", ".join(item["uso"] for item in sensiveis)
                registar(8, "permissoes_sensiveis", "assinalado", f"permissões sensíveis para revisão: {usos}")
            else:
                registar(8, "permissoes_sensiveis", "ok", "nenhuma permissão sensível")

            metadados.update({"sha256": sha256, "certificado_sha256": certificado, "tamanho": tamanho})
            relatorio.update({"ok": True, "metadados": metadados, "permissoes_sensiveis": sensiveis})
        except Falha as erro:
            numero, verificacao = etapa
            registar(numero, verificacao, "falhou", str(erro))
    return relatorio
