import hashlib
import os
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from unittest import mock

from analise import passos
from analise.passos import Falha, analisar, ler_metadados, verificar_assinatura, verificar_tipo_e_tamanho
from analise.tests import fabrica

LIMITE = 200 * 1024 * 1024
AAPT = fabrica.FERRAMENTA_AAPT
APKSIGNER = fabrica.FERRAMENTA_APKSIGNER
CLAMSCAN = fabrica.FERRAMENTA_CLAMSCAN

SAIDA_AAPT = """package: name='ao.exemplo.app' versionCode='7' versionName='2.1' platformBuildVersionName='6.0.1'
sdkVersion:'21'
targetSdkVersion:'34'
uses-permission: name='android.permission.INTERNET'
uses-permission: name='android.permission.SEND_SMS'
uses-permission-sdk-23: name='android.permission.READ_SMS'
"""


def _correr_falso(stdout, returncode=0):
    return subprocess.CompletedProcess(args=[], returncode=returncode, stdout=stdout, stderr="")


class PassosSemFerramentasTests(unittest.TestCase):
    """Estes testes correm sem aapt nem apksigner. Usam ficheiros construídos à mão ou saídas simuladas."""

    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.pasta, True)

    def _ficheiro(self, nome, conteudo):
        caminho = os.path.join(self.pasta, nome)
        with open(caminho, "wb") as ficheiro:
            ficheiro.write(conteudo)
        return caminho

    def _zip_com(self, nomes):
        caminho = os.path.join(self.pasta, "pacote.apk")
        with zipfile.ZipFile(caminho, "w") as pacote:
            for nome in nomes:
                pacote.writestr(nome, b"conteudo")
        return caminho

    def test_ficheiro_vazio_e_recusado(self):
        caminho = self._ficheiro("vazio.apk", b"")
        with self.assertRaisesRegex(Falha, "vazio"):
            verificar_tipo_e_tamanho(caminho, LIMITE)

    def test_texto_com_extensao_apk_falha_no_passo_1(self):
        caminho = self._ficheiro("falso.apk", b"isto nao e um apk, e um texto qualquer")
        relatorio = analisar(caminho, limite_bytes=LIMITE, aapt=AAPT, apksigner=APKSIGNER, clamscan=CLAMSCAN)
        self.assertFalse(relatorio["ok"])
        self.assertEqual(relatorio["passos"], [
            {"passo": 1, "verificacao": "tipo_ficheiro", "resultado": "falhou",
             "detalhe": "o conteúdo não é um ficheiro ZIP, e um APK tem de o ser"},
        ])

    def test_zip_sem_manifesto_e_recusado(self):
        caminho = self._zip_com(["classes.dex"])
        with self.assertRaisesRegex(Falha, "AndroidManifest"):
            verificar_tipo_e_tamanho(caminho, LIMITE)

    def test_zip_corrompido_e_recusado(self):
        caminho = self._ficheiro("partido.apk", b"PK\x03\x04" + b"\x00" * 40)
        with self.assertRaisesRegex(Falha, "corrompido"):
            verificar_tipo_e_tamanho(caminho, LIMITE)

    def test_tamanho_acima_do_limite_e_recusado(self):
        caminho = self._zip_com(["AndroidManifest.xml"])
        tamanho = os.path.getsize(caminho)
        with self.assertRaisesRegex(Falha, "limite"):
            verificar_tipo_e_tamanho(caminho, tamanho - 1)

    def test_ferramenta_ausente_falha_em_vez_de_passar(self):
        caminho = self._zip_com(["AndroidManifest.xml"])
        relatorio = analisar(caminho, limite_bytes=LIMITE, aapt=AAPT, apksigner="/nao/existe/apksigner",
                             clamscan=CLAMSCAN)
        self.assertFalse(relatorio["ok"])
        falha = relatorio["passos"][-1]
        self.assertEqual((falha["passo"], falha["verificacao"], falha["resultado"]), (2, "assinatura", "falhou"))
        self.assertIn("ferramenta ausente", falha["detalhe"])

    def test_duas_assinaturas_diferentes_sao_recusadas(self):
        saida = (
            "Signer #1 certificate SHA-256 digest: " + "a" * 64 + "\n"
            "Signer #2 certificate SHA-256 digest: " + "b" * 64 + "\n"
        )
        with mock.patch.object(passos, "_correr", return_value=_correr_falso(saida)):
            with self.assertRaisesRegex(Falha, "mais de um certificado"):
                verificar_assinatura("x.apk", "apksigner", 5, self.pasta)

    def test_mesma_assinatura_repetida_conta_como_uma(self):
        saida = (
            "Signer #1 certificate SHA-256 digest: " + "c" * 64 + "\n"
            "Signer #1 certificate SHA-256 digest: " + "c" * 64 + "\n"
        )
        with mock.patch.object(passos, "_correr", return_value=_correr_falso(saida)):
            self.assertEqual(verificar_assinatura("x.apk", "apksigner", 5, self.pasta), "c" * 64)

    def test_metadados_lidos_da_saida_do_aapt(self):
        with mock.patch.object(passos, "_correr", return_value=_correr_falso(SAIDA_AAPT)):
            metadados = ler_metadados("x.apk", "aapt", 5, self.pasta)
        self.assertEqual(metadados["nome_pacote"], "ao.exemplo.app")
        self.assertEqual(metadados["version_code"], 7)
        self.assertEqual(metadados["version_name"], "2.1")
        self.assertEqual(metadados["sdk_minimo"], 21)
        self.assertEqual(metadados["permissoes"], [
            "android.permission.INTERNET",
            "android.permission.READ_SMS",
            "android.permission.SEND_SMS",
        ])

    def test_version_code_vazio_e_recusado(self):
        saida = SAIDA_AAPT.replace("versionCode='7'", "versionCode=''")
        with mock.patch.object(passos, "_correr", return_value=_correr_falso(saida)):
            with self.assertRaisesRegex(Falha, "versionCode numérico"):
                ler_metadados("x.apk", "aapt", 5, self.pasta)

    def test_nome_de_pacote_invalido_e_recusado(self):
        saida = SAIDA_AAPT.replace("ao.exemplo.app", "1ao..app")
        with mock.patch.object(passos, "_correr", return_value=_correr_falso(saida)):
            with self.assertRaisesRegex(Falha, "nome de pacote inválido"):
                ler_metadados("x.apk", "aapt", 5, self.pasta)

    def test_tempo_limite_vira_falha_e_nao_excecao(self):
        with mock.patch.object(passos.subprocess, "run", side_effect=subprocess.TimeoutExpired("apksigner", 5)):
            with self.assertRaisesRegex(Falha, "tempo limite"):
                verificar_assinatura("x.apk", "apksigner", 5, self.pasta)

    def test_ambiente_das_ferramentas_nao_herda_credenciais(self):
        with mock.patch.dict(os.environ, {"ANGOAPPS_DB_PASSWORD": "segredo", "PATH": "/usr/bin"}):
            ambiente = passos.ambiente_minimo()
        self.assertNotIn("ANGOAPPS_DB_PASSWORD", ambiente)
        self.assertEqual(ambiente["PATH"], "/usr/bin")


class PassosComFerramentasTests(unittest.TestCase):
    """Estes testes constroem APK reais com aapt e apksigner e correm o ClamAV com uma base de teste."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        fabrica.verificar_ferramentas()
        cls.pasta = tempfile.mkdtemp()
        cls.chave_a = fabrica.criar_chave(cls.pasta, "a")
        cls.chave_b = fabrica.criar_chave(cls.pasta, "b")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.pasta, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        self.pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.pasta, True)

    def _analisar(self, caminho, bd=None):
        return analisar(caminho, limite_bytes=LIMITE, aapt=AAPT, apksigner=APKSIGNER, clamscan=CLAMSCAN,
                        base_de_dados=bd, timeout=120)

    def _base_de_dados(self, infetados=()):
        """Base de assinaturas .hdb do ClamAV. Tem sempre uma assinatura, porque uma base vazia é recusada.

        `infetados` é uma lista de (caminho, nome). Cada ficheiro passa a ser detectado por soma MD5.
        """
        sentinela = b"assinatura sentinela, nao corresponde a nenhum APK de teste"
        linhas = [f"{hashlib.md5(sentinela).hexdigest()}:{len(sentinela)}:Teste.SENTINELA"]
        for caminho, nome in infetados:
            with open(caminho, "rb") as ficheiro:
                conteudo = ficheiro.read()
            linhas.append(f"{hashlib.md5(conteudo).hexdigest()}:{len(conteudo)}:{nome}")
        caminho_bd = os.path.join(self.pasta, "assinaturas.hdb")
        with open(caminho_bd, "w", encoding="utf-8") as ficheiro:
            ficheiro.write("\n".join(linhas) + "\n")
        return caminho_bd

    def test_apk_valido_passa_todos_os_passos(self):
        apk = fabrica.criar_apk(self.pasta, "valido", "ao.exemplo.valido", 3, chave=self.chave_a,
                                permissoes=["android.permission.INTERNET"])
        bd = self._base_de_dados()
        relatorio = self._analisar(apk, bd)
        self.assertTrue(relatorio["ok"], relatorio["passos"])
        self.assertEqual([p["passo"] for p in relatorio["passos"]], [1, 2, 2, 3, 7, 7, 8])
        self.assertEqual(relatorio["metadados"]["nome_pacote"], "ao.exemplo.valido")
        self.assertEqual(relatorio["metadados"]["version_code"], 3)
        self.assertEqual(len(relatorio["metadados"]["sha256"]), 64)
        self.assertEqual(len(relatorio["metadados"]["certificado_sha256"]), 64)
        self.assertEqual(relatorio["permissoes_sensiveis"], [])

    def test_mesma_chave_da_o_mesmo_certificado(self):
        apk_1 = fabrica.criar_apk(self.pasta, "v1", "ao.exemplo.cert", 1, chave=self.chave_a)
        apk_2 = fabrica.criar_apk(self.pasta, "v2", "ao.exemplo.cert", 2, chave=self.chave_a)
        bd = self._base_de_dados()
        cert_1 = self._analisar(apk_1, bd)["metadados"]["certificado_sha256"]
        cert_2 = self._analisar(apk_2, bd)["metadados"]["certificado_sha256"]
        self.assertEqual(cert_1, cert_2)

    def test_chave_diferente_da_um_certificado_diferente(self):
        apk_a = fabrica.criar_apk(self.pasta, "chave-a", "ao.exemplo.cert", 1, chave=self.chave_a)
        apk_b = fabrica.criar_apk(self.pasta, "chave-b", "ao.exemplo.cert", 2, chave=self.chave_b)
        bd = self._base_de_dados()
        cert_a = self._analisar(apk_a, bd)["metadados"]["certificado_sha256"]
        cert_b = self._analisar(apk_b, bd)["metadados"]["certificado_sha256"]
        self.assertNotEqual(cert_a, cert_b)

    def test_apk_sem_assinatura_falha_no_passo_2(self):
        apk = fabrica.criar_apk(self.pasta, "nao-assinado", "ao.exemplo.naoassinado", 1, assinar=False)
        relatorio = self._analisar(apk, self._base_de_dados())
        self.assertFalse(relatorio["ok"])
        falha = relatorio["passos"][-1]
        self.assertEqual((falha["passo"], falha["verificacao"], falha["resultado"]), (2, "assinatura", "falhou"))

    def test_apk_infetado_falha_no_antivirus(self):
        apk = fabrica.criar_apk(self.pasta, "infetado", "ao.exemplo.infetado", 1, chave=self.chave_a)
        bd = self._base_de_dados([(apk, "Teste.INFETADO")])
        relatorio = self._analisar(apk, bd)
        self.assertFalse(relatorio["ok"])
        falha = relatorio["passos"][-1]
        self.assertEqual((falha["passo"], falha["verificacao"], falha["resultado"]), (7, "antivirus", "falhou"))
        self.assertIn("Teste.INFETADO", falha["detalhe"])

    def test_sem_base_de_dados_do_clamav_a_analise_falha_fechada(self):
        """Sem assinaturas, o antivírus não pode dar luz verde. Recusa o APK em vez de o deixar passar."""
        apk = fabrica.criar_apk(self.pasta, "sem-bd", "ao.exemplo.sembd", 1, chave=self.chave_a)
        relatorio = self._analisar(apk, bd=os.path.join(self.pasta, "nao-existe.hdb"))
        self.assertFalse(relatorio["ok"])
        falha = relatorio["passos"][-1]
        self.assertEqual((falha["passo"], falha["verificacao"], falha["resultado"]), (7, "antivirus", "falhou"))

    def test_permissoes_sensiveis_sao_assinaladas_sem_recusar(self):
        apk = fabrica.criar_apk(self.pasta, "sensivel", "ao.exemplo.sensivel", 1, chave=self.chave_a,
                                permissoes=["android.permission.SEND_SMS", "android.permission.BIND_DEVICE_ADMIN"])
        relatorio = self._analisar(apk, self._base_de_dados())
        self.assertTrue(relatorio["ok"], relatorio["passos"])
        usos ={item["uso"] for item in relatorio["permissoes_sensiveis"]}
        self.assertEqual(usos, {"enviar SMS", "administração do aparelho"})
        passo_8 = [p for p in relatorio["passos"] if p["passo"] == 8][0]
        self.assertEqual(passo_8["resultado"], "assinalado")

    def test_limite_de_tamanho_recusa_apk_valido(self):
        apk = fabrica.criar_apk(self.pasta, "grande", "ao.exemplo.grande", 1, chave=self.chave_a)
        relatorio = analisar(apk, limite_bytes=10, aapt=AAPT, apksigner=APKSIGNER, clamscan=CLAMSCAN)
        self.assertFalse(relatorio["ok"])
        self.assertEqual(relatorio["passos"][-1]["passo"], 1)
