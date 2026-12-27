from unittest import mock

from django.test import override_settings

from publicacao import analise, registo_google
from publicacao.estados import Estado
from publicacao.models import RegistoGoogle, ResultadoAnalise, VersaoApp
from publicacao.tests.apoio import PROGRAMADOR_A, BaseFluxoTests


class RegrasDaLojaTests(BaseFluxoTests):
    """Regras que dependem do estado da loja: passos 4, 5, 6 e 9. Usam APK reais e o pedido HTTP de submissão."""

    def setUp(self):
        super().setUp()
        self.cliente = self.cliente_programador(PROGRAMADOR_A)
        self.app = self.criar_app(self.cliente)

    def test_registo_por_confirmar_fica_a_revisao_com_estado_visivel(self):
        resposta = self.submeter(self.cliente, self.app["id"], self.apk("v1", "ao.exemplo.regra", 1))
        versao = VersaoApp.objects.get(pk=resposta.data["id"])
        self.assertEqual(versao.estado, Estado.REVISAO)
        self.assertEqual(versao.registo_google, RegistoGoogle.POR_CONFIRMAR)
        self.assertEqual(versao.resultados.get(passo=9).resultado, "por_confirmar")

    def test_registo_nao_registado_rejeita_no_passo_9(self):
        with mock.patch.object(registo_google, "consultar", return_value=registo_google.NAO_REGISTADO):
            resposta = self.submeter(self.cliente, self.app["id"], self.apk("v1", "ao.exemplo.naoreg", 1))
        versao = VersaoApp.objects.get(pk=resposta.data["id"])
        self.assertEqual(versao.estado, Estado.REJEITADA)
        self.assertEqual(versao.registo_google, RegistoGoogle.NAO_REGISTADO)
        self.assertIn("não está registado na Google", versao.motivo_rejeicao)

    def test_registo_confirmado_pela_consulta_fica_registado(self):
        with mock.patch.object(registo_google, "consultar", return_value=registo_google.REGISTADO):
            resposta = self.submeter(self.cliente, self.app["id"], self.apk("v1", "ao.exemplo.registado", 1))
        versao = VersaoApp.objects.get(pk=resposta.data["id"])
        self.assertEqual(versao.estado, Estado.REVISAO)
        self.assertEqual(versao.registo_google, RegistoGoogle.REGISTADO)

    def test_falha_de_execucao_do_worker_rejeita_a_versao(self):
        falha = {"ok": False, "metadados": None, "permissoes_sensiveis": [],
                 "passos": [{"passo": 0, "verificacao": "execucao_worker", "resultado": "falhou",
                             "detalhe": "a análise excedeu o tempo limite"}]}
        with mock.patch.object(analise, "correr_worker", return_value=falha):
            resposta = self.submeter(self.cliente, self.app["id"], self.apk("v1", "ao.exemplo.falha", 1))
        versao = VersaoApp.objects.get(pk=resposta.data["id"])
        self.assertEqual(versao.estado, Estado.REJEITADA)
        self.assertEqual(versao.motivo_rejeicao, "a análise excedeu o tempo limite")

    def test_analise_repetida_nao_duplica_resultados(self):
        resposta = self.submeter(self.cliente, self.app["id"], self.apk("v1", "ao.exemplo.idem", 1))
        versao_id = resposta.data["id"]
        total = ResultadoAnalise.objects.filter(versao_id=versao_id).count()
        analise.executar_analise(versao_id)
        self.assertEqual(ResultadoAnalise.objects.filter(versao_id=versao_id).count(), total)

    def test_analise_nao_corre_fora_do_estado_de_analise(self):
        resposta = self.submeter(self.cliente, self.app["id"], self.apk("v1", "ao.exemplo.fora", 1))
        with mock.patch.object(analise, "correr_worker") as worker:
            analise.executar_analise(resposta.data["id"])
        worker.assert_not_called()

    def test_versao_inferior_e_recusada_pelo_passo_6(self):
        cliente_rev = self.cliente_revisor()
        self.publicar_completa(self.cliente, cliente_rev, self.app["id"],
                               self.apk("v5", "ao.exemplo.codigo", 5))
        resposta = self.submeter(self.cliente, self.app["id"], self.apk("v3", "ao.exemplo.codigo", 3))
        versao = VersaoApp.objects.get(pk=resposta.data["id"])
        self.assertEqual(versao.estado, Estado.REJEITADA)
        passo_6 = versao.resultados.get(passo=6)
        self.assertEqual(passo_6.resultado, "falhou")
        self.assertIn("não é superior ao já aceite (5)", passo_6.detalhe)

    def test_pacote_diferente_na_mesma_app_e_recusado_pelo_passo_5(self):
        cliente_rev = self.cliente_revisor()
        self.publicar_completa(self.cliente, cliente_rev, self.app["id"], self.apk("v1", "ao.exemplo.um", 1))
        resposta = self.submeter(self.cliente, self.app["id"], self.apk("v2", "ao.exemplo.outro", 2))
        versao = VersaoApp.objects.get(pk=resposta.data["id"])
        self.assertEqual(versao.estado, Estado.REJEITADA)
        self.assertEqual(versao.resultados.get(passo=5).resultado, "falhou")

    def test_consulta_google_com_chave_mas_sem_implementacao_fica_por_confirmar(self):
        with override_settings(ANGOAPPS_GOOGLE_API_CHAVE="chave-de-teste"):
            with self.assertLogs("publicacao.registo_google", level="WARNING"):
                estado = registo_google.consultar("ao.exemplo.app", "a" * 64)
        self.assertEqual(estado, registo_google.POR_CONFIRMAR)
