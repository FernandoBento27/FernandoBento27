from rest_framework.test import APIClient

from catalogo import servicos
from catalogo.models import Avaliacao, Denuncia, Instalacao, RespostaAvaliacao
from catalogo.tests.apoio import BaseCatalogoTests
from contas.tests.apoio import criar_programador, criar_utilizador, entrar
from publicacao.estados import Estado
from publicacao.servicos import OperacaoInvalida


class InstalacaoTests(BaseCatalogoTests):
    def test_so_se_regista_instalacao_de_app_visivel(self):
        rascunho = self.criar_app("Em rascunho", estado=Estado.RASCUNHO)
        utilizador = criar_utilizador("c@exemplo.ao")
        with self.assertRaises(OperacaoInvalida):
            servicos.registar_instalacao(utilizador, rascunho)
        self.assertFalse(Instalacao.objects.exists())

    def test_instalar_duas_vezes_regista_uma_so(self):
        app = self.criar_app("Calculadora")
        utilizador = criar_utilizador("c@exemplo.ao")
        servicos.registar_instalacao(utilizador, app)
        servicos.registar_instalacao(utilizador, app)
        self.assertEqual(Instalacao.objects.filter(utilizador=utilizador, app=app).count(), 1)


class AvaliarTests(BaseCatalogoTests):
    def setUp(self):
        super().setUp()
        self.app = self.criar_app("Calculadora")
        self.utilizador = criar_utilizador("c@exemplo.ao")
        self.cliente = entrar("c@exemplo.ao")

    def avaliar(self, estrelas=4, texto="Boa"):
        return self.cliente.post(
            f"/api/catalogo/apps/{self.app.pk}/avaliacoes/", {"estrelas": estrelas, "texto": texto}, format="json"
        )

    def test_quem_nao_instalou_nao_pode_avaliar(self):
        resposta = self.avaliar()
        self.assertEqual(resposta.status_code, 403)
        self.assertIn("Só pode avaliar as apps que instalou.", resposta.data["detail"])
        self.assertFalse(Avaliacao.objects.exists())

    def test_visitante_nao_pode_avaliar(self):
        resposta = APIClient().post(
            f"/api/catalogo/apps/{self.app.pk}/avaliacoes/", {"estrelas": 4}, format="json"
        )
        self.assertIn(resposta.status_code, (401, 403))
        self.assertFalse(Avaliacao.objects.exists())

    def test_quem_instalou_pode_avaliar_e_a_media_aparece(self):
        servicos.registar_instalacao(self.utilizador, self.app)
        resposta = self.avaliar(4, "Boa")
        self.assertEqual(resposta.status_code, 201, resposta.data)
        resumo = APIClient().get(f"/api/catalogo/apps/{self.app.pk}/avaliacoes/").data
        self.assertEqual(resumo["total"], 1)
        self.assertEqual(resumo["media"], 4.0)
        self.assertNotIn("utilizador", resumo["avaliacoes"][0])
        self.assertNotIn("email", str(resumo))

    def test_cada_utilizador_avalia_cada_app_uma_vez(self):
        servicos.registar_instalacao(self.utilizador, self.app)
        self.assertEqual(self.avaliar(4).status_code, 201)
        resposta = self.avaliar(5)
        self.assertEqual(resposta.status_code, 409)
        self.assertIn("Cada utilizador avalia cada app uma vez.", resposta.data["detail"])
        self.assertEqual(Avaliacao.objects.get().estrelas, 4)

    def test_estrelas_fora_do_intervalo_sao_recusadas_com_mensagem(self):
        servicos.registar_instalacao(self.utilizador, self.app)
        for valor in (0, 6):
            resposta = self.avaliar(valor)
            self.assertEqual(resposta.status_code, 400)
            self.assertIn("Escolha de 1 a 5 estrelas.", str(resposta.data["estrelas"]))
        self.assertFalse(Avaliacao.objects.exists())

    def test_app_fora_do_catalogo_nao_recebe_avaliacao(self):
        rascunho = self.criar_app("Em rascunho", estado=Estado.RASCUNHO)
        servicos.registar_instalacao(self.utilizador, self.app)
        resposta = self.cliente.post(
            f"/api/catalogo/apps/{rascunho.pk}/avaliacoes/", {"estrelas": 3}, format="json"
        )
        self.assertEqual(resposta.status_code, 404)


class RespostaDoProgramadorTests(BaseCatalogoTests):
    def setUp(self):
        super().setUp()
        self.app = self.criar_app("Calculadora")
        utilizador = criar_utilizador("c@exemplo.ao")
        servicos.registar_instalacao(utilizador, self.app)
        self.avaliacao = self.avaliacao_de(utilizador)
        self.cliente_programador = entrar("ana@exemplo.ao")
        self.cliente_outro = self._cliente_de_outro_programador()

    def avaliacao_de(self, utilizador):
        return Avaliacao.objects.create(app=self.app, utilizador=utilizador, estrelas=3, texto="Razoável")

    def _cliente_de_outro_programador(self):
        criar_programador("bruno@exemplo.ao", nome="Bruno Dev")
        return entrar("bruno@exemplo.ao")

    def responder(self, cliente, texto="Obrigado pelo feedback."):
        return cliente.post(
            f"/api/catalogo/avaliacoes/{self.avaliacao.pk}/resposta/", {"texto": texto}, format="json"
        )

    def test_o_programador_da_app_responde(self):
        resposta = self.responder(self.cliente_programador)
        self.assertEqual(resposta.status_code, 201, resposta.data)
        self.assertEqual(resposta.data["resposta"]["texto"], "Obrigado pelo feedback.")

    def test_uma_avaliacao_admite_uma_so_resposta(self):
        self.responder(self.cliente_programador)
        resposta = self.responder(self.cliente_programador, "Segunda resposta")
        self.assertEqual(resposta.status_code, 409)
        self.assertEqual(RespostaAvaliacao.objects.count(), 1)

    def test_outro_programador_nao_responde(self):
        resposta = self.responder(self.cliente_outro)
        self.assertEqual(resposta.status_code, 403)
        self.assertFalse(RespostaAvaliacao.objects.exists())

    def test_utilizador_sem_perfil_de_programador_nao_responde(self):
        criar_utilizador("d@exemplo.ao")
        resposta = self.responder(entrar("d@exemplo.ao"))
        self.assertEqual(resposta.status_code, 403)
        self.assertFalse(RespostaAvaliacao.objects.exists())

    def test_resposta_vazia_e_recusada(self):
        resposta = self.responder(self.cliente_programador, "   ")
        self.assertEqual(resposta.status_code, 400)
        self.assertFalse(RespostaAvaliacao.objects.exists())


class DenunciaTests(BaseCatalogoTests):
    def setUp(self):
        super().setUp()
        self.app = self.criar_app("Calculadora")
        self.utilizador = criar_utilizador("c@exemplo.ao")
        self.cliente = entrar("c@exemplo.ao")

    def denunciar(self, motivo="malware", detalhe=""):
        return self.cliente.post(
            f"/api/catalogo/apps/{self.app.pk}/denuncias/", {"motivo": motivo, "detalhe": detalhe}, format="json"
        )

    def test_denuncia_com_motivo_da_lista(self):
        resposta = self.denunciar("malware", "Pede acesso a tudo")
        self.assertEqual(resposta.status_code, 201, resposta.data)
        denuncia = Denuncia.objects.get()
        self.assertEqual((denuncia.motivo, denuncia.detalhe, denuncia.utilizador), ("malware", "Pede acesso a tudo", self.utilizador))

    def test_cada_utilizador_denuncia_cada_app_uma_vez(self):
        self.denunciar()
        resposta = self.denunciar("enganosa")
        self.assertEqual(resposta.status_code, 409)
        self.assertIn("Já denunciou esta app.", resposta.data["detail"])
        self.assertEqual(Denuncia.objects.count(), 1)

    def test_motivo_fora_da_lista_e_recusado(self):
        resposta = self.denunciar("inventado")
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("Escolha um motivo da lista.", str(resposta.data["motivo"]))
        self.assertFalse(Denuncia.objects.exists())

    def test_visitante_nao_denuncia(self):
        resposta = APIClient().post(
            f"/api/catalogo/apps/{self.app.pk}/denuncias/", {"motivo": "malware"}, format="json"
        )
        self.assertIn(resposta.status_code, (401, 403))
        self.assertFalse(Denuncia.objects.exists())

    def test_app_fora_do_catalogo_nao_recebe_denuncia(self):
        self.adicionar_versao(self.app, Estado.SUSPENSA)
        resposta = self.denunciar()
        self.assertEqual(resposta.status_code, 404)
        self.assertFalse(Denuncia.objects.exists())
