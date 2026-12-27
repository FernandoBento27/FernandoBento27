import os

from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework.test import APIClient

from contas.tests.apoio import cliente_interno, criar_utilizador, entrar
from publicacao.estados import Estado
from publicacao.models import VersaoApp
from publicacao.tests.apoio import PROGRAMADOR_A, BaseFluxoTests, imagem


class CriterioDeAceitacaoTests(BaseFluxoTests):
    """Critério da fase 3: um APK válido chega ao catálogo, e são recusados um com certificado diferente,
    um com versão inferior e um ficheiro falso."""

    def setUp(self):
        super().setUp()
        self.prog = self.cliente_programador(PROGRAMADOR_A)
        self.app = self.criar_app(self.prog, nome="Teste Catálogo")
        self.rev = self.cliente_revisor()

    def _catalogo(self):
        return APIClient().get("/api/publicacao/catalogo/")

    def test_apk_valido_chega_ao_catalogo(self):
        self.assertEqual(self._catalogo().data, [])
        apk = self.apk("v1", "ao.exemplo.catalogo", 1, permissoes=["android.permission.INTERNET"])

        self.publicar_completa(self.prog, self.rev, self.app["id"], apk)

        catalogo = self._catalogo()
        self.assertEqual(catalogo.status_code, 200)
        self.assertEqual(len(catalogo.data), 1)
        item = catalogo.data[0]
        self.assertEqual(item["nome"], "Teste Catálogo")
        self.assertEqual(item["nome_pacote"], "ao.exemplo.catalogo")
        self.assertEqual(item["version_code"], 1)
        self.assertEqual(item["preco_cent"], 0)

    def test_certificado_diferente_e_recusado(self):
        self.publicar_completa(self.prog, self.rev, self.app["id"], self.apk("v1", "ao.exemplo.cert", 1, chave=self.chave_a))

        resposta = self.submeter(self.prog, self.app["id"], self.apk("v2", "ao.exemplo.cert", 2, chave=self.chave_b))

        self.assertEqual(resposta.status_code, 202)
        versao = VersaoApp.objects.get(pk=resposta.data["id"])
        self.assertEqual(versao.estado, Estado.REJEITADA)
        self.assertIn("certificado", versao.motivo_rejeicao)
        self.assertEqual(versao.resultados.get(passo=4).resultado, "falhou")
        self.assertEqual([item["version_code"] for item in self._catalogo().data], [1])

    def test_versao_inferior_e_recusada(self):
        self.publicar_completa(self.prog, self.rev, self.app["id"], self.apk("v3", "ao.exemplo.versao", 3))

        resposta = self.submeter(self.prog, self.app["id"], self.apk("v2", "ao.exemplo.versao", 2))

        versao = VersaoApp.objects.get(pk=resposta.data["id"])
        self.assertEqual(versao.estado, Estado.REJEITADA)
        self.assertIn("versionCode 2 não é superior", versao.motivo_rejeicao)
        self.assertEqual([item["version_code"] for item in self._catalogo().data], [3])

    def test_ficheiro_falso_e_recusado(self):
        caminho = os.path.join(self.pasta, "falso.apk")
        with open(caminho, "wb") as ficheiro:
            ficheiro.write(b"Isto nao e um APK. E um texto com extensao .apk.\n")

        resposta = self.submeter(self.prog, self.app["id"], caminho)

        versao = VersaoApp.objects.get(pk=resposta.data["id"])
        self.assertEqual(versao.estado, Estado.REJEITADA)
        self.assertEqual(versao.resultados.get(passo=1).resultado, "falhou")
        self.assertEqual(self._catalogo().data, [])

    def test_apk_com_ameaca_conhecida_e_recusado_no_antivirus(self):
        apk = self.apk("infetado", "ao.exemplo.virus", 1)
        self.enterContext(self.settings(ANGOAPPS_CLAMAV_BD=self.escrever_bd([(apk, "Teste.INFETADO")])))

        resposta = self.submeter(self.prog, self.app["id"], apk)

        versao = VersaoApp.objects.get(pk=resposta.data["id"])
        self.assertEqual(versao.estado, Estado.REJEITADA)
        falha = versao.resultados.get(passo=7, verificacao="antivirus")
        self.assertEqual(falha.resultado, "falhou")
        self.assertIn("Teste.INFETADO", falha.detalhe)


class PermissoesDoFluxoTests(BaseFluxoTests):
    """Quem pode criar, ver, rever e publicar. Cada recusa tem de vir com o código HTTP certo."""

    def setUp(self):
        super().setUp()
        self.prog_a = self.cliente_programador(PROGRAMADOR_A)
        self.app_a = self.criar_app(self.prog_a)
        self.rev = self.cliente_revisor()

    def test_visitante_nao_cria_app_nem_ve_versoes(self):
        visitante = APIClient()
        self.assertEqual(visitante.post("/api/publicacao/apps/", {}, format="json").status_code, 403)
        self.assertEqual(visitante.get("/api/publicacao/versoes/1/").status_code, 403)

    def test_utilizador_sem_perfil_de_programador_nao_cria_app(self):
        criar_utilizador("comum@exemplo.ao")
        cliente = entrar("comum@exemplo.ao")
        resposta = cliente.post("/api/publicacao/apps/", {}, format="json")
        self.assertEqual(resposta.status_code, 403)

    def test_outro_programador_nao_ve_nem_altera_a_app(self):
        prog_b = self.cliente_programador("programador-b@exemplo.ao")
        self.assertEqual(prog_b.get(f"/api/publicacao/apps/{self.app_a['id']}/").status_code, 404)
        self.assertEqual(
            prog_b.post(f"/api/publicacao/apps/{self.app_a['id']}/versoes/", {}, format="multipart").status_code, 404
        )

    def test_outro_programador_nao_ve_a_versao(self):
        resposta = self.submeter(self.prog_a, self.app_a["id"], self.apk("v1", "ao.exemplo.privada", 1))
        versao_id = resposta.data["id"]
        prog_b = self.cliente_programador("programador-b@exemplo.ao")
        self.assertEqual(prog_b.get(f"/api/publicacao/versoes/{versao_id}/").status_code, 404)
        self.assertEqual(prog_b.post(f"/api/publicacao/versoes/{versao_id}/publicar/", format="json").status_code, 404)

    def test_gestor_financeiro_nao_revê_versoes(self):
        cliente, _ = cliente_interno("gestor_financeiro", "gestor@exemplo.ao")
        self.assertEqual(cliente.get("/api/publicacao/revisao/").status_code, 403)
        self.assertEqual(
            cliente.post("/api/publicacao/versoes/1/revisao/", {"decisao": "aprovar"}, format="json").status_code,
            403,
        )

    def test_revisor_sem_dois_factores_nao_acede_a_fila(self):
        criar_utilizador("revisor-novo@exemplo.ao", papel_interno="revisor")
        cliente = entrar("revisor-novo@exemplo.ao")
        resposta = cliente.get("/api/publicacao/revisao/")
        self.assertEqual(resposta.status_code, 403)
        self.assertIn("Active a autenticação de dois factores", resposta.data["detail"])

    def test_programador_nao_publica_versao_que_nao_foi_aprovada(self):
        resposta = self.submeter(self.prog_a, self.app_a["id"], self.apk("v1", "ao.exemplo.naopublica", 1))
        publicacao = self.prog_a.post(f"/api/publicacao/versoes/{resposta.data['id']}/publicar/", format="json")
        self.assertEqual(publicacao.status_code, 409)

    def test_aprovacao_sem_registo_confirmado_e_recusada(self):
        resposta = self.submeter(self.prog_a, self.app_a["id"], self.apk("v1", "ao.exemplo.semregisto", 1))
        aprovacao = self.rev.post(
            f"/api/publicacao/versoes/{resposta.data['id']}/revisao/", {"decisao": "aprovar"}, format="json"
        )
        self.assertEqual(aprovacao.status_code, 409)
        self.assertIn("registo do pacote na Google", aprovacao.data["detail"])

    def test_rejeicao_sem_motivo_e_recusada(self):
        resposta = self.submeter(self.prog_a, self.app_a["id"], self.apk("v1", "ao.exemplo.semmotivo", 1))
        rejeicao = self.rev.post(
            f"/api/publicacao/versoes/{resposta.data['id']}/revisao/", {"decisao": "rejeitar", "motivo": "  "},
            format="json",
        )
        self.assertEqual(rejeicao.status_code, 400)

    def test_revisor_ve_versao_com_os_resultados_da_analise(self):
        resposta = self.submeter(self.prog_a, self.app_a["id"], self.apk("v1", "ao.exemplo.detalhe", 1))
        detalhe = self.rev.get(f"/api/publicacao/versoes/{resposta.data['id']}/")
        self.assertEqual(detalhe.status_code, 200)
        self.assertEqual([p["passo"] for p in detalhe.data["analise"]][:2], [1, 2])

    def test_permissoes_sensiveis_aparecem_na_fila_para_o_revisor(self):
        apk = self.apk("sensivel", "ao.exemplo.sensivel", 1, permissoes=["android.permission.SEND_SMS"])
        self.submeter(self.prog_a, self.app_a["id"], apk)
        fila = self.rev.get("/api/publicacao/revisao/")
        self.assertEqual(len(fila.data), 1)
        passo_8 = [p for p in fila.data[0]["analise"] if p["passo"] == 8][0]
        self.assertEqual(passo_8["resultado"], "assinalado")
        self.assertIn("enviar SMS", passo_8["detalhe"])

    def test_fila_so_mostra_versoes_em_revisao(self):
        self.submeter(self.prog_a, self.app_a["id"], self.apk("v1", "ao.exemplo.fila", 1))
        self.submeter(self.prog_a, self.app_a["id"], self.apk("v2", "ao.exemplo.fila", 1))
        fila = self.rev.get("/api/publicacao/revisao/")
        self.assertEqual(len(fila.data), 1)
        self.assertEqual(fila.data[0]["estado"], Estado.REVISAO)


class ValidacoesDeEntradaTests(BaseFluxoTests):
    def setUp(self):
        super().setUp()
        self.prog = self.cliente_programador(PROGRAMADOR_A)

    def test_apk_em_falta_e_recusado(self):
        app = self.criar_app(self.prog)
        resposta = self.prog.post(f"/api/publicacao/apps/{app['id']}/versoes/", {}, format="multipart")
        self.assertEqual(resposta.status_code, 400)

    def test_apk_acima_do_limite_e_recusado(self):
        app = self.criar_app(self.prog)
        with self.settings(ANGOAPPS_LIMITE_APK_MB=0):
            resposta = self.submeter(self.prog, app["id"], self.apk("grande", "ao.exemplo.grande", 1))
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("limite", resposta.data["detail"])

    def test_icone_que_nao_e_imagem_e_recusado(self):
        from publicacao.tests.apoio import categoria_de_teste

        dados = {
            "nome": "Sem imagem", "categoria": categoria_de_teste().pk, "descricao": "x",
            "politica_privacidade": "https://exemplo.ao/p",
            "contacto_apoio": "apoio@exemplo.ao", "classificacao_etaria": 0, "preco_cent": 0,
            "icone": SimpleUploadedFile("icone.png", b"isto nao e uma imagem", content_type="image/png"),
        }
        resposta = self.prog.post("/api/publicacao/apps/", dados, format="multipart")
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("imagem", resposta.data["detail"])

    def test_icone_jpeg_e_guardado_em_webp(self):
        from publicacao.models import App

        self.criar_app(self.prog, icone=imagem("JPEG"))
        self.assertTrue(App.objects.get().icone.endswith(".webp"))

    def test_mais_de_oito_capturas_sao_recusadas(self):
        dados = {
            "nome": "Muitas capturas", "descricao": "x", "politica_privacidade": "https://exemplo.ao/p",
            "contacto_apoio": "apoio@exemplo.ao", "classificacao_etaria": 0, "preco_cent": 0,
            "icone": imagem(),
            "capturas": [imagem(tamanho=(64, 64)) for _ in range(9)],
        }
        resposta = self.prog.post("/api/publicacao/apps/", dados, format="multipart")
        self.assertEqual(resposta.status_code, 400)

    def test_classificacao_fora_da_lista_e_recusada(self):
        dados = {
            "nome": "Idade", "descricao": "x", "politica_privacidade": "https://exemplo.ao/p",
            "contacto_apoio": "apoio@exemplo.ao", "classificacao_etaria": 7, "icone": imagem(),
        }
        resposta = self.prog.post("/api/publicacao/apps/", dados, format="multipart")
        self.assertEqual(resposta.status_code, 400)

