import os

from django.test import Client

from catalogo.tests.apoio import BaseCatalogoTests
from publicacao.estados import Estado


class PaginaDaAppTests(BaseCatalogoTests):
    def setUp(self):
        super().setUp()
        self.visitante = Client()

    def test_mostra_preco_tamanho_versao_android_e_permissoes(self):
        app = self.criar_app(
            "Calculadora", preco_cent=500000, tamanho=2_500_000, sdk=26,
            permissoes=["android.permission.INTERNET", "android.permission.READ_SMS"],
        )
        resposta = self.visitante.get(f"/apps/{app.pk}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, "5\u00a0000,00\u00a0Kz")
        self.assertContains(resposta, "2,4\u00a0MB")
        self.assertContains(resposta, "Android 8.0 (API 26) ou superior")
        self.assertContains(resposta, "INTERNET</code>")
        self.assertContains(resposta, "READ_SMS</code>")
        self.assertContains(resposta, "Sensível: ler SMS")

    def test_app_gratuita_mostra_gratuita(self):
        app = self.criar_app("Gratuita", preco_cent=0)
        self.assertContains(self.visitante.get(f"/apps/{app.pk}/"), "Gratuita")

    def test_sem_permissoes_e_sem_avaliacoes_diz_isso(self):
        app = self.criar_app("Simples")
        resposta = self.visitante.get(f"/apps/{app.pk}/")
        self.assertContains(resposta, "Esta versão não pede permissões.")
        self.assertContains(resposta, "Ainda não há avaliações para esta app.")

    def test_pacote_registado_na_google_e_indicado(self):
        app = self.criar_app("Registada")
        self.assertContains(self.visitante.get(f"/apps/{app.pk}/"), "Pacote registado na Google")

    def test_avaliacoes_com_media_e_resposta_do_programador(self):
        from django.contrib.auth import get_user_model

        app = self.criar_app("Avaliada")
        utilizador_a = get_user_model().objects.create_user("a@exemplo.ao", "palavra-passe-longa-2026")
        utilizador_b = get_user_model().objects.create_user("b@exemplo.ao", "palavra-passe-longa-2026")
        primeira = self.avaliacao(app, utilizador_a, 5, "Muito útil")
        self.avaliacao(app, utilizador_b, 4)
        self.resposta(primeira)
        resposta = self.visitante.get(f"/apps/{app.pk}/")
        self.assertContains(resposta, "4,5 de 5 (2 avaliações)")
        self.assertContains(resposta, "Muito útil")
        self.assertContains(resposta, "Obrigado pelo comentário.")

    def test_descricao_e_escapada(self):
        app = self.criar_app("Descrição")
        app.descricao = "<b>x</b>"
        app.save(update_fields=["descricao"])
        resposta = self.visitante.get(f"/apps/{app.pk}/")
        self.assertNotContains(resposta, "<b>x</b>")
        self.assertContains(resposta, "&lt;b&gt;x&lt;/b&gt;")

    def test_app_inexistente_mostra_pagina_com_proximo_passo(self):
        resposta = self.visitante.get("/apps/99999/")
        self.assertEqual(resposta.status_code, 404)
        self.assertContains(resposta, "Esta página não existe", status_code=404)
        self.assertContains(resposta, "Ir para a pesquisa", status_code=404)

    def test_app_nao_publicada_nao_tem_pagina(self):
        app = self.criar_app("Em rascunho", estado=Estado.RASCUNHO)
        self.assertEqual(self.visitante.get(f"/apps/{app.pk}/").status_code, 404)

    def test_imagem_publica_e_servida_em_webp_com_cache(self):
        app = self.criar_app("Com ícone")
        resposta = self.visitante.get(f"/imagens/{app.icone}")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta["Content-Type"], "image/webp")
        self.assertIn("max-age=", resposta["Cache-Control"])

    def test_chave_que_sai_da_pasta_publica_e_recusada(self):
        pasta = self.pasta_privada
        os.makedirs(pasta, exist_ok=True)
        with open(os.path.join(pasta, "segredo.apk"), "wb") as ficheiro:
            ficheiro.write(b"privado")
        self.assertEqual(self.visitante.get("/imagens/../privado/segredo.apk").status_code, 404)
