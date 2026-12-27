"""Auxiliares dos testes de publicação. Os APK são reais: constroem-se com aapt e assinam-se com apksigner."""

import hashlib
import io
import os
import shutil
import tempfile
import uuid

from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from PIL import Image

from analise.tests import fabrica
from contas.tests.apoio import cliente_interno, criar_programador, entrar
from publicacao.models import Categoria

PROGRAMADOR_A = "programador-a@exemplo.ao"
PROGRAMADOR_B = "programador-b@exemplo.ao"
PRIVACIDADE = "https://exemplo.ao/privacidade"
CONTACTO = "apoio@exemplo.ao"


def categoria_de_teste():
    categoria, _ = Categoria.objects.get_or_create(slug="ferramentas", defaults={"nome": "Ferramentas"})
    return categoria


def imagem(formato="PNG", tamanho=(512, 512)):
    buffer = io.BytesIO()
    Image.new("RGB", tamanho, (10, 120, 200)).save(buffer, format=formato)
    extensao = formato.lower()
    return SimpleUploadedFile(f"imagem.{extensao}", buffer.getvalue(), content_type=f"image/{extensao}")


class BaseFluxoTests(TestCase):
    """Cada teste recebe uma pasta de armazenamento, uma base de assinaturas do ClamAV e as chaves."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        fabrica.verificar_ferramentas()
        cls.pasta_chaves = tempfile.mkdtemp()
        cls.chave_a = fabrica.criar_chave(cls.pasta_chaves, "a")
        cls.chave_b = fabrica.criar_chave(cls.pasta_chaves, "b")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.pasta_chaves, ignore_errors=True)
        super().tearDownClass()

    def setUp(self):
        super().setUp()
        cache.clear()
        self.pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.pasta, True)
        self.bd = self.escrever_bd([])
        self.enterContext(self.settings(
            ANGOAPPS_ARMAZENAMENTO=os.path.join(self.pasta, "armazenamento"),
            ANGOAPPS_ARMAZENAMENTO_PUBLICO=os.path.join(self.pasta, "publico"),
            ANGOAPPS_CLAMAV_BD=self.bd,
        ))

    def escrever_bd(self, infetados):
        """Base de assinaturas .hdb do ClamAV. Tem sempre uma entrada, porque uma base vazia é recusada."""
        sentinela = b"sentinela de teste, nao corresponde a nenhum APK"
        linhas = [f"{hashlib.md5(sentinela).hexdigest()}:{len(sentinela)}:Teste.SENTINELA"]
        for caminho, nome in infetados:
            with open(caminho, "rb") as ficheiro:
                conteudo = ficheiro.read()
            linhas.append(f"{hashlib.md5(conteudo).hexdigest()}:{len(conteudo)}:{nome}")
        caminho_bd = os.path.join(self.pasta, f"assinaturas-{uuid.uuid4().hex}.hdb")
        with open(caminho_bd, "w", encoding="utf-8") as ficheiro:
            ficheiro.write("\n".join(linhas) + "\n")
        return caminho_bd

    def apk(self, nome, pacote, codigo, chave=None, permissoes=(), assinar=True):
        return fabrica.criar_apk(
            self.pasta, nome, pacote, codigo, chave=chave or self.chave_a,
            permissoes=permissoes, assinar=assinar,
        )

    def cliente_programador(self, email):
        """Conta de programador com perfil criado. Não tem apps pagas, por isso não precisa de dois factores."""
        criar_programador(email)
        return entrar(email)

    def criar_app(self, cliente, nome="App de teste", icone=None, preco_cent=0):
        dados = {
            "nome": nome,
            "categoria": categoria_de_teste().pk,
            "descricao": "Descrição de teste.",
            "politica_privacidade": PRIVACIDADE,
            "contacto_apoio": CONTACTO,
            "classificacao_etaria": 12,
            "preco_cent": preco_cent,
            "icone": icone or imagem(),
        }
        resposta = cliente.post("/api/publicacao/apps/", dados, format="multipart")
        self.assertEqual(resposta.status_code, 201, resposta.data)
        return resposta.data

    def submeter(self, cliente, app_id, caminho_apk):
        """Envia o APK. Os callbacks de commit correm no fim, como na fila em modo imediato."""
        with open(caminho_apk, "rb") as ficheiro:
            with self.captureOnCommitCallbacks(execute=True):
                return cliente.post(
                    f"/api/publicacao/apps/{app_id}/versoes/", {"apk": ficheiro}, format="multipart"
                )

    def estado(self, versao_id):
        from publicacao.models import VersaoApp

        return VersaoApp.objects.get(pk=versao_id).estado

    def publicar_completa(self, cliente_prog, cliente_rev, app_id, caminho_apk):
        """Submete, confirma o registo, aprova e publica. Devolve o id da versão."""
        resposta = self.submeter(cliente_prog, app_id, caminho_apk)
        self.assertEqual(resposta.status_code, 202, resposta.data)
        versao_id = resposta.data["id"]
        self.assertEqual(self.estado(versao_id), "revisao_humana", resposta.data)
        confirmacao = cliente_rev.post(
            f"/api/publicacao/versoes/{versao_id}/revisao/",
            {"decisao": "confirmar_registo", "motivo": "Prova de registo do ensaio, enviada pelo programador."},
            format="json",
        )
        self.assertEqual(confirmacao.status_code, 200, confirmacao.data)
        aprovacao = cliente_rev.post(
            f"/api/publicacao/versoes/{versao_id}/revisao/", {"decisao": "aprovar"}, format="json"
        )
        self.assertEqual(aprovacao.status_code, 200, aprovacao.data)
        publicacao = cliente_prog.post(f"/api/publicacao/versoes/{versao_id}/publicar/", format="json")
        self.assertEqual(publicacao.status_code, 200, publicacao.data)
        return versao_id

    def cliente_revisor(self, email="revisor@exemplo.ao"):
        cliente, _ = cliente_interno("revisor", email)
        return cliente
