"""Auxiliares dos testes do catálogo.

As apps são criadas directamente nos modelos, porque o pipeline de análise já tem os seus testes
na fase 3. Estes testes verificam o que o catálogo mostra e quem pode fazer o quê depois de publicar.
"""

import io
import os
import shutil
import tempfile

from django.core.cache import cache
from django.test import TestCase
from django.utils import timezone
from PIL import Image

from catalogo.models import Avaliacao, RespostaAvaliacao
from contas.tests.apoio import criar_programador
from publicacao import armazenamento
from publicacao.estados import Estado
from publicacao.models import App, CapturaEcra, Categoria, Preco, RegistoGoogle, VersaoApp

PRIVACIDADE = "https://exemplo.ao/privacidade"
APOIO = "apoio@exemplo.ao"


def webp_bytes(tamanho=(96, 96)):
    buffer = io.BytesIO()
    Image.new("RGB", tamanho, (14, 94, 92)).save(buffer, format="WEBP")
    return buffer.getvalue()


class BaseCatalogoTests(TestCase):
    def setUp(self):
        super().setUp()
        cache.clear()
        pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, pasta, True)
        self.pasta_privada = os.path.join(pasta, "privado")
        self.enterContext(self.settings(
            ANGOAPPS_ARMAZENAMENTO=self.pasta_privada,
            ANGOAPPS_ARMAZENAMENTO_PUBLICO=os.path.join(pasta, "publico"),
        ))
        self.ferramentas = Categoria.objects.create(nome="Ferramentas", slug="ferramentas")
        self.educacao = Categoria.objects.create(nome="Educação", slug="educacao")
        self.utilizador_programador, self.perfil = criar_programador("ana@exemplo.ao", nome="Ana Programadora")

    def imagem(self, pasta):
        return armazenamento.guardar_imagem(webp_bytes(), pasta)

    def criar_app(self, nome="Calculadora", perfil=None, categoria=None, preco_cent=0, estado=Estado.PUBLICADA,
                  permissoes=(), version_code=1, tamanho=2_500_000, sdk=26, capturas=0):
        """Cria uma app com uma versão no estado indicado, um preço válido e as imagens guardadas."""
        app = App.objects.create(
            programador=perfil or self.perfil,
            categoria=categoria or self.ferramentas,
            nome=nome,
            descricao="Uma calculadora.\nCom duas linhas.",
            politica_privacidade=PRIVACIDADE,
            contacto_apoio=APOIO,
            classificacao_etaria=0,
            icone=self.imagem("icones"),
        )
        Preco.objects.create(app=app, valor_cent=preco_cent, valido_de=timezone.localdate())
        for ordem in range(1, capturas + 1):
            CapturaEcra.objects.create(app=app, ficheiro=self.imagem("capturas"), ordem=ordem)
        VersaoApp.objects.create(
            app=app,
            estado=estado,
            numero_versao="1.0",
            version_code=version_code,
            nome_pacote=f"ao.exemplo.app{app.pk}",
            sdk_minimo=sdk,
            permissoes=list(permissoes),
            tamanho=tamanho,
            registo_google=RegistoGoogle.REGISTADO,
            publicada_em=timezone.now() if estado == Estado.PUBLICADA else None,
        )
        return app

    def adicionar_versao(self, app, estado, version_code=2):
        return VersaoApp.objects.create(
            app=app, estado=estado, numero_versao="2.0", version_code=version_code,
            nome_pacote=app.versoes.first().nome_pacote, sdk_minimo=26, permissoes=[],
            tamanho=1000, registo_google=RegistoGoogle.REGISTADO,
            publicada_em=timezone.now() if estado == Estado.PUBLICADA else None,
        )

    def avaliacao(self, app, utilizador, estrelas, texto=""):
        return Avaliacao.objects.create(app=app, utilizador=utilizador, estrelas=estrelas, texto=texto)

    def resposta(self, avaliacao, texto="Obrigado pelo comentário."):
        return RespostaAvaliacao.objects.create(avaliacao=avaliacao, texto=texto)
