from django.core.cache import cache
from django.test import TestCase

from auditoria.models import RegistoAuditoria
from contas.models import PerfilProgramador
from contas.tests.apoio import (
    SENHA,
    activar_dois_factores,
    cliente_interno,
    criar_programador,
    criar_utilizador,
    entrar,
)

IBAN_VALIDO = "AO06004000000123456789101"


class PerfilProgramadorTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_utilizador_cria_perfil_de_programador(self):
        criar_utilizador("ana@exemplo.ao")
        cliente = entrar("ana@exemplo.ao")
        resposta = cliente.post(
            "/api/contas/programador/",
            {"tipo": "individual", "nome": "Ana", "nif": "5401234567", "iban": IBAN_VALIDO},
            format="json",
        )
        self.assertEqual(resposta.status_code, 201, resposta.data)
        self.assertEqual(resposta.data["iban"], IBAN_VALIDO)
        self.assertTrue(RegistoAuditoria.objects.filter(accao="criar_perfil_programador").exists())
        self.assertEqual(cliente.get("/api/contas/eu/").data["perfil"], "programador")

    def test_programador_nao_cria_segundo_perfil(self):
        utilizador, _ = criar_programador("ana@exemplo.ao")
        cliente = entrar("ana@exemplo.ao")
        resposta = cliente.post(
            "/api/contas/programador/",
            {"tipo": "empresa", "nome": "Outra", "nif": "1"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 403)
        self.assertEqual(PerfilProgramador.objects.filter(utilizador=utilizador).count(), 1)

    def test_revisor_nao_cria_perfil_de_programador(self):
        cliente, _ = cliente_interno("revisor", "revisor@exemplo.ao")
        resposta = cliente.post(
            "/api/contas/programador/",
            {"tipo": "individual", "nome": "Rita", "nif": "1"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 403)

    def test_iban_com_formato_errado_e_rejeitado(self):
        criar_utilizador("ana@exemplo.ao")
        cliente = entrar("ana@exemplo.ao")
        resposta = cliente.post(
            "/api/contas/programador/",
            {"tipo": "individual", "nome": "Ana", "nif": "1", "iban": "PT50000201231234567890154"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("iban", resposta.data)

    def test_programador_so_le_o_proprio_perfil(self):
        criar_programador("ana@exemplo.ao", nome="Ana", iban=IBAN_VALIDO)
        criar_programador("bento@exemplo.ao", nome="Bento", iban="AO06000000000000000000001")
        cliente = entrar("ana@exemplo.ao")
        resposta = cliente.get("/api/contas/programador/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["nome"], "Ana")
        self.assertEqual(resposta.data["iban"], IBAN_VALIDO)

    def test_programador_nao_le_perfil_de_outro_por_identificador(self):
        _, perfil_bento = criar_programador("bento@exemplo.ao", nome="Bento")
        criar_programador("ana@exemplo.ao", nome="Ana")
        cliente = entrar("ana@exemplo.ao")
        resposta = cliente.get(f"/api/contas/programadores/{perfil_bento.pk}/")
        self.assertEqual(resposta.status_code, 403)

    def test_utilizador_comum_nao_le_perfis_de_programadores(self):
        _, perfil = criar_programador("bento@exemplo.ao")
        criar_utilizador("ana@exemplo.ao")
        cliente = entrar("ana@exemplo.ao")
        self.assertEqual(cliente.get(f"/api/contas/programadores/{perfil.pk}/").status_code, 403)

    def test_revisor_ve_perfil_sem_dados_bancarios(self):
        _, perfil = criar_programador("bento@exemplo.ao", iban=IBAN_VALIDO)
        cliente, _ = cliente_interno("revisor", "revisor@exemplo.ao")
        resposta = cliente.get(f"/api/contas/programadores/{perfil.pk}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["nome"], "Ana Programadora")
        self.assertNotIn("iban", resposta.data)

    def test_administrador_ve_perfil_sem_dados_bancarios(self):
        _, perfil = criar_programador("bento@exemplo.ao", iban=IBAN_VALIDO)
        cliente, _ = cliente_interno("administrador", "admin@exemplo.ao")
        resposta = cliente.get(f"/api/contas/programadores/{perfil.pk}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertNotIn("iban", resposta.data)

    def test_gestor_financeiro_ve_dados_bancarios_e_fica_registado(self):
        _, perfil = criar_programador("bento@exemplo.ao", iban=IBAN_VALIDO)
        cliente, _ = cliente_interno("gestor_financeiro", "gestor@exemplo.ao")
        resposta = cliente.get(f"/api/contas/programadores/{perfil.pk}/")
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.data["iban"], IBAN_VALIDO)
        registo = RegistoAuditoria.objects.get(accao="ver_dados_bancarios")
        self.assertEqual(registo.objecto, f"PerfilProgramador:{perfil.pk}")

    def test_programador_com_apps_pagas_exige_dois_factores(self):
        utilizador, perfil = criar_programador("ana@exemplo.ao", tem_apps_pagas=True)
        cliente = entrar("ana@exemplo.ao")
        resposta = cliente.get("/api/contas/programador/")
        self.assertEqual(resposta.status_code, 403)
        self.assertIn("Active a autenticação de dois factores", resposta.data["detail"])

        activar_dois_factores(cliente, utilizador)
        self.assertEqual(cliente.get("/api/contas/programador/").status_code, 200)

    def test_programador_sem_apps_pagas_nao_precisa_de_dois_factores(self):
        criar_programador("ana@exemplo.ao", tem_apps_pagas=False)
        cliente = entrar("ana@exemplo.ao")
        self.assertEqual(cliente.get("/api/contas/programador/").status_code, 200)


class EquipaInternaTests(TestCase):
    def setUp(self):
        cache.clear()

    def test_admin_sem_dois_factores_configurados_fica_bloqueado(self):
        criar_utilizador("admin@exemplo.ao", papel_interno="administrador")
        cliente = entrar("admin@exemplo.ao")
        resposta = cliente.get("/api/contas/utilizadores/")
        self.assertEqual(resposta.status_code, 403)
        self.assertIn("Active a autenticação de dois factores", resposta.data["detail"])

    def test_admin_com_dois_factores_por_verificar_fica_bloqueado(self):
        utilizador = criar_utilizador("admin@exemplo.ao", papel_interno="administrador")
        cliente = entrar("admin@exemplo.ao")
        activar_dois_factores(cliente, utilizador)
        cliente.post("/api/contas/sair/", format="json")
        nova = entrar("admin@exemplo.ao")
        resposta = nova.get("/api/contas/utilizadores/")
        self.assertEqual(resposta.status_code, 403)
        self.assertIn("Introduza o código de dois factores", resposta.data["detail"])

    def test_admin_com_dois_factores_lista_utilizadores(self):
        cliente, _ = cliente_interno("administrador", "admin@exemplo.ao")
        resposta = cliente.get("/api/contas/utilizadores/")
        self.assertEqual(resposta.status_code, 200)
        self.assertIn("admin@exemplo.ao", [u["email"] for u in resposta.data])

    def test_revisor_e_gestor_nao_listam_utilizadores(self):
        for papel in ("revisor", "gestor_financeiro"):
            with self.subTest(papel=papel):
                cliente, _ = cliente_interno(papel, f"{papel}@exemplo.ao")
                self.assertEqual(cliente.get("/api/contas/utilizadores/").status_code, 403)

    def test_admin_altera_papel_e_fica_registado_com_de_e_para(self):
        cliente, _ = cliente_interno("administrador", "admin@exemplo.ao")
        revisor = criar_utilizador("rita@exemplo.ao")
        resposta = cliente.patch(
            f"/api/contas/utilizadores/{revisor.pk}/papel/",
            {"papel_interno": "revisor"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 200, resposta.data)
        revisor.refresh_from_db()
        self.assertEqual(revisor.papel_interno, "revisor")
        registo = RegistoAuditoria.objects.get(accao="alterar_papel_interno")
        self.assertEqual(registo.dados, {"de": "", "para": "revisor"})

    def test_admin_nao_retira_o_proprio_papel(self):
        cliente, admin = cliente_interno("administrador", "admin@exemplo.ao")
        resposta = cliente.patch(
            f"/api/contas/utilizadores/{admin.pk}/papel/",
            {"papel_interno": ""},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)
        admin.refresh_from_db()
        self.assertEqual(admin.papel_interno, "administrador")

    def test_papel_interno_nao_se_atribui_a_programador(self):
        cliente, _ = cliente_interno("administrador", "admin@exemplo.ao")
        utilizador, _ = criar_programador("bento@exemplo.ao")
        resposta = cliente.patch(
            f"/api/contas/utilizadores/{utilizador.pk}/papel/",
            {"papel_interno": "revisor"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)

    def test_utilizador_comum_nao_altera_papeis(self):
        criar_utilizador("ana@exemplo.ao")
        alvo = criar_utilizador("bento@exemplo.ao")
        cliente = entrar("ana@exemplo.ao")
        resposta = cliente.patch(
            f"/api/contas/utilizadores/{alvo.pk}/papel/",
            {"papel_interno": "administrador"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 403)
        alvo.refresh_from_db()
        self.assertEqual(alvo.papel_interno, "")

    def test_revisor_nao_altera_papeis(self):
        cliente, _ = cliente_interno("revisor", "revisor@exemplo.ao")
        alvo = criar_utilizador("bento@exemplo.ao")
        resposta = cliente.patch(
            f"/api/contas/utilizadores/{alvo.pk}/papel/",
            {"papel_interno": "administrador"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 403)

    def test_auditoria_so_para_administrador_com_dois_factores(self):
        cliente_revisor, _ = cliente_interno("revisor", "revisor@exemplo.ao")
        self.assertEqual(cliente_revisor.get("/api/auditoria/").status_code, 403)

        cliente_admin, _ = cliente_interno("administrador", "admin@exemplo.ao")
        resposta = cliente_admin.get("/api/auditoria/")
        self.assertEqual(resposta.status_code, 200)
        self.assertTrue(any(r["accao"] == "2fa_activar" for r in resposta.data))

    def test_auditoria_filtra_por_accao(self):
        cliente_admin, _ = cliente_interno("administrador", "admin@exemplo.ao")
        resposta = cliente_admin.get("/api/auditoria/?accao=2fa_activar")
        self.assertTrue(resposta.data)
        self.assertTrue(all(r["accao"] == "2fa_activar" for r in resposta.data))

    def test_palavra_passe_do_utilizador_nunca_aparece_na_auditoria(self):
        cliente_admin, _ = cliente_interno("administrador", "admin@exemplo.ao")
        for registo in RegistoAuditoria.objects.all():
            self.assertNotIn(SENHA, str(registo.dados))
        self.assertEqual(cliente_admin.get("/api/auditoria/").status_code, 200)
