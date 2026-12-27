"""Categorias do catálogo e a exigência de dois factores para apps pagas (RF-18)."""

import os
import shutil
import tempfile

from django.test import TestCase
from rest_framework.test import APIClient

from auditoria.models import RegistoAuditoria
from contas.perfis import exige_dois_factores
from contas.tests.apoio import activar_dois_factores, cliente_interno, criar_programador, entrar
from publicacao.models import App, Categoria
from publicacao.tests.apoio import PRIVACIDADE, CONTACTO, imagem


class CategoriasTests(TestCase):
    def setUp(self):
        super().setUp()
        Categoria.objects.create(nome="Ferramentas", slug="ferramentas")
        Categoria.objects.create(nome="Arquivo", slug="arquivo", ativa=False)

    def test_visitante_ve_so_as_categorias_ativas(self):
        resposta = APIClient().get("/api/publicacao/categorias/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual([c["slug"] for c in resposta.data], ["ferramentas"])

    def test_administrador_cria_categoria_e_fica_registado(self):
        cliente, _ = cliente_interno("administrador", "admin@exemplo.ao")
        resposta = cliente.post(
            "/api/publicacao/categorias/", {"nome": "Educação", "slug": "educacao"}, format="json"
        )
        self.assertEqual(resposta.status_code, 201, resposta.data)
        self.assertTrue(RegistoAuditoria.objects.filter(accao="criar_categoria").exists())

    def test_nome_ou_identificador_repetido_e_recusado(self):
        cliente, _ = cliente_interno("administrador", "admin@exemplo.ao")
        resposta = cliente.post(
            "/api/publicacao/categorias/", {"nome": "FERRAMENTAS", "slug": "outra"}, format="json"
        )
        self.assertEqual(resposta.status_code, 409)
        self.assertEqual(Categoria.objects.count(), 2)

    def test_revisor_e_programador_nao_criam_categorias(self):
        cliente_revisor, _ = cliente_interno("revisor", "revisor@exemplo.ao")
        self.assertEqual(
            cliente_revisor.post("/api/publicacao/categorias/", {"nome": "X", "slug": "x"}, format="json").status_code,
            403,
        )
        criar_programador("ana@exemplo.ao")
        cliente_prog = entrar("ana@exemplo.ao")
        self.assertEqual(
            cliente_prog.post("/api/publicacao/categorias/", {"nome": "X", "slug": "x"}, format="json").status_code,
            403,
        )


class AppPagaTests(TestCase):
    def setUp(self):
        super().setUp()
        pasta = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, pasta, True)
        self.enterContext(self.settings(
            ANGOAPPS_ARMAZENAMENTO=os.path.join(pasta, "privado"),
            ANGOAPPS_ARMAZENAMENTO_PUBLICO=os.path.join(pasta, "publico"),
        ))
        self.categoria = Categoria.objects.create(nome="Ferramentas", slug="ferramentas")
        self.utilizador, self.perfil = criar_programador("ana@exemplo.ao")
        self.cliente = entrar("ana@exemplo.ao")

    def dados(self, preco_cent, categoria=None):
        return {
            "nome": "Calculadora", "categoria": (categoria or self.categoria).pk,
            "descricao": "Descrição.", "politica_privacidade": PRIVACIDADE,
            "contacto_apoio": CONTACTO, "classificacao_etaria": 0,
            "preco_cent": preco_cent, "icone": imagem(),
        }

    def test_app_paga_sem_dois_factores_nao_e_criada(self):
        resposta = self.cliente.post("/api/publicacao/apps/", self.dados(500000), format="multipart")
        self.assertEqual(resposta.status_code, 403)
        self.assertEqual(resposta.data["detail"], "Active a autenticação de dois factores para usar esta área.")
        self.assertFalse(App.objects.exists())
        self.perfil.refresh_from_db()
        self.assertFalse(self.perfil.tem_apps_pagas)

    def test_app_paga_com_dois_factores_ativa_a_exigencia_para_a_conta(self):
        activar_dois_factores(self.cliente, self.utilizador)
        resposta = self.cliente.post("/api/publicacao/apps/", self.dados(500000), format="multipart")
        self.assertEqual(resposta.status_code, 201, resposta.data)
        self.perfil.refresh_from_db()
        self.assertTrue(self.perfil.tem_apps_pagas)
        self.assertTrue(exige_dois_factores(self.utilizador))
        self.assertTrue(RegistoAuditoria.objects.filter(accao="ativar_apps_pagas").exists())

    def test_app_gratuita_nao_ativa_a_exigencia(self):
        resposta = self.cliente.post("/api/publicacao/apps/", self.dados(0), format="multipart")
        self.assertEqual(resposta.status_code, 201, resposta.data)
        self.perfil.refresh_from_db()
        self.assertFalse(self.perfil.tem_apps_pagas)

    def test_app_sem_categoria_valida_e_recusada_com_mensagem(self):
        dados = self.dados(0)
        del dados["categoria"]
        resposta = self.cliente.post("/api/publicacao/apps/", dados, format="multipart")
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("Escolha uma categoria da lista.", str(resposta.data["categoria"]))

    def test_categoria_inativa_e_recusada(self):
        inativa = Categoria.objects.create(nome="Arquivo", slug="arquivo", ativa=False)
        resposta = self.cliente.post("/api/publicacao/apps/", self.dados(0, inativa), format="multipart")
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("Escolha uma categoria da lista.", str(resposta.data["categoria"]))
