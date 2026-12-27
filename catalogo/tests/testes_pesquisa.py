from django.test import Client

from catalogo.tests.apoio import BaseCatalogoTests
from contas.tests.apoio import criar_programador
from publicacao.estados import Estado


class PesquisaTests(BaseCatalogoTests):
    def setUp(self):
        super().setUp()
        self.visitante = Client()

    def test_inicio_sem_conta_mostra_so_apps_publicadas(self):
        self.criar_app("Calculadora")
        self.criar_app("Rascunho reservado", estado=Estado.RASCUNHO)
        resposta = self.visitante.get("/")
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Calculadora")
        self.assertNotContains(resposta, "Rascunho reservado")
        self.assertContains(resposta, "?categoria=ferramentas")

    def test_pesquisa_por_nome_da_app(self):
        self.criar_app("Calculadora")
        self.criar_app("Diario Angolano", categoria=self.educacao)
        resposta = self.visitante.get("/pesquisa/", {"q": "calc"})
        self.assertContains(resposta, "Calculadora")
        self.assertNotContains(resposta, "Diario Angolano")

    def test_pesquisa_por_nome_do_programador(self):
        _, outro = criar_programador("bento@exemplo.ao", nome="Bento Dev")
        self.criar_app("Calculadora")
        self.criar_app("Diario Angolano", perfil=outro, categoria=self.educacao)
        resposta = self.visitante.get("/pesquisa/", {"q": "bento"})
        self.assertContains(resposta, "Diario Angolano")
        self.assertNotContains(resposta, "Calculadora")

    def test_filtro_por_categoria(self):
        self.criar_app("Calculadora")
        self.criar_app("Diario Angolano", categoria=self.educacao)
        resposta = self.visitante.get("/pesquisa/", {"categoria": "educacao"})
        self.assertContains(resposta, "Diario Angolano")
        self.assertNotContains(resposta, "Calculadora")

    def test_app_com_versao_suspensa_sai_do_catalogo(self):
        app = self.criar_app("Versao suspensa")
        self.adicionar_versao(app, Estado.SUSPENSA)
        resposta = self.visitante.get("/pesquisa/", {"q": "suspensa"})
        self.assertNotContains(resposta, "Versao suspensa")
        self.assertEqual(self.visitante.get(f"/apps/{app.pk}/").status_code, 404)

    def test_app_com_duas_versoes_publicadas_aparece_uma_vez(self):
        app = self.criar_app("Calculadora")
        self.adicionar_versao(app, Estado.PUBLICADA, version_code=2)
        resposta = self.visitante.get("/pesquisa/")
        self.assertEqual(resposta.content.decode().count("Calculadora"), 1)

    def test_app_com_versao_nova_em_analise_continua_visivel_com_a_publicada(self):
        app = self.criar_app("Calculadora")
        self.adicionar_versao(app, Estado.ANALISE, version_code=2)
        resposta = self.visitante.get("/pesquisa/", {"q": "calc"})
        self.assertContains(resposta, "Calculadora")

    def test_resultados_paginados_em_doze(self):
        for numero in range(1, 14):
            self.criar_app(f"App {numero:02d}")
        primeira = self.visitante.get("/pesquisa/")
        self.assertEqual(len(primeira.context["pagina"].object_list), 12)
        segunda = self.visitante.get("/pesquisa/", {"pagina": 2})
        self.assertEqual(len(segunda.context["pagina"].object_list), 1)

    def test_pedido_do_htmx_recebe_so_o_fragmento(self):
        self.criar_app("Calculadora")
        resposta = self.visitante.get("/pesquisa/", {"q": "calc"}, HTTP_HX_REQUEST="true")
        self.assertNotContains(resposta, "<html")
        self.assertContains(resposta, "Calculadora")

    def test_sem_resultados_diz_o_que_fazer(self):
        resposta = self.visitante.get("/pesquisa/", {"q": "inexistente"})
        self.assertContains(resposta, "Nenhuma app corresponde a esta pesquisa.")
        self.assertContains(resposta, "Tente outro nome ou escolha outra categoria.")

    def test_termo_da_pesquisa_e_escapado(self):
        resposta = self.visitante.get("/pesquisa/", {"q": "<script>alert(1)</script>"})
        self.assertNotContains(resposta, "<script>alert(1)</script>")
        self.assertContains(resposta, "&lt;script&gt;alert(1)&lt;/script&gt;")

    def test_pagina_invalida_nao_quebra_a_pesquisa(self):
        self.criar_app("Calculadora")
        resposta = self.visitante.get("/pesquisa/", {"pagina": "abc"})
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "Calculadora")

    def test_pesquisa_nao_exige_conta(self):
        self.criar_app("Calculadora")
        self.assertEqual(self.visitante.get("/pesquisa/").status_code, 200)
