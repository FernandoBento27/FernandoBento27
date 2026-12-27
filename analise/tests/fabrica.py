"""Constrói APK de teste com as ferramentas reais: aapt, apksigner e keytool.

Os APK são criados em tempo de teste, numa pasta temporária. Nenhum binário fica no repositório.
"""

import os
import shutil
import subprocess

ANDROID_JAR = os.environ.get("ANGOAPPS_ANDROID_JAR", "/usr/lib/android-sdk/platforms/android-23/android.jar")
FERRAMENTA_AAPT = os.environ.get("ANGOAPPS_FERRAMENTA_AAPT", "aapt2")
FERRAMENTA_APKSIGNER = os.environ.get("ANGOAPPS_FERRAMENTA_APKSIGNER", "apksigner")
FERRAMENTA_CLAMSCAN = os.environ.get("ANGOAPPS_FERRAMENTA_CLAMSCAN", "clamscan")
SENHA_CHAVE = "segredo-de-teste-123"


def verificar_ferramentas():
    """Falha com mensagem clara se as ferramentas não existirem. Não há testes que passem sem elas."""
    em_falta = [
        nome
        for nome in (FERRAMENTA_AAPT, FERRAMENTA_APKSIGNER, "keytool")
        if shutil.which(nome) is None
    ]
    if not os.path.exists(ANDROID_JAR):
        em_falta.append(ANDROID_JAR)
    if em_falta:
        raise RuntimeError(
            "Ferramentas em falta para os testes de APK: "
            + ", ".join(em_falta)
            + ". Ver docs/fase-3-publicacao.md, secção Ferramentas."
        )


def _correr(comando, cwd):
    resultado = subprocess.run(comando, capture_output=True, text=True, cwd=cwd, check=False)
    if resultado.returncode != 0:
        raise RuntimeError(f"Falhou: {' '.join(comando)}\n{resultado.stdout}\n{resultado.stderr}")
    return resultado


def criar_chave(diretorio, nome):
    """Cria um keystore próprio para o teste. Devolve (caminho, alias)."""
    caminho = os.path.join(diretorio, f"{nome}.jks")
    alias = "assinatura"
    _correr(
        [
            "keytool", "-genkeypair", "-keystore", caminho, "-storepass", SENHA_CHAVE,
            "-keypass", SENHA_CHAVE, "-alias", alias, "-keyalg", "RSA", "-keysize", "2048",
            "-validity", "3650", "-dname", f"CN={nome}, O=Teste, C=AO",
        ],
        diretorio,
    )
    return caminho, alias


def _manifesto(pacote, version_code, version_name, min_sdk, permissoes):
    linhas_permissoes = "\n".join(
        f'  <uses-permission android:name="{permissao}"/>' for permissao in permissoes
    )
    return f"""<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="{pacote}" android:versionCode="{version_code}" android:versionName="{version_name}">
  <uses-sdk android:minSdkVersion="{min_sdk}" android:targetSdkVersion="34"/>
{linhas_permissoes}
  <application android:label="Teste"/>
</manifest>
"""


def _compilar(diretorio, manifesto, saida):
    caminho_manifesto = os.path.join(diretorio, "AndroidManifest.xml")
    with open(caminho_manifesto, "w", encoding="utf-8") as ficheiro:
        ficheiro.write(manifesto)
    if os.path.basename(FERRAMENTA_AAPT).startswith("aapt2"):
        comando = [FERRAMENTA_AAPT, "link", "-o", saida, "--manifest", caminho_manifesto, "-I", ANDROID_JAR]
    else:
        comando = [FERRAMENTA_AAPT, "package", "-f", "-M", caminho_manifesto, "-I", ANDROID_JAR, "-F", saida]
    _correr(comando, diretorio)


def criar_apk(diretorio, nome, pacote, version_code, *, chave=None, version_name=None,
              min_sdk=21, permissoes=(), assinar=True):
    """Cria um APK. Se `chave` for None e `assinar` for verdadeiro, cria uma chave nova."""
    version_name = version_name or f"{version_code}.0"
    bruto = os.path.join(diretorio, f"{nome}-bruto.apk")
    _compilar(diretorio, _manifesto(pacote, version_code, version_name, min_sdk, permissoes), bruto)
    if not assinar:
        return bruto
    caminho_chave, alias = chave or criar_chave(diretorio, f"chave-{nome}")
    saida = os.path.join(diretorio, f"{nome}.apk")
    _correr(
        [
            FERRAMENTA_APKSIGNER, "sign", "--ks", caminho_chave, "--ks-pass", f"pass:{SENHA_CHAVE}",
            "--key-pass", f"pass:{SENHA_CHAVE}", "--ks-key-alias", alias, "--out", saida, bruto,
        ],
        diretorio,
    )
    return saida
