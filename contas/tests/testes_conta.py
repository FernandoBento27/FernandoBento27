from django.core.cache import cache
from django.test import TestCase
from rest_framework.test import APIClient

from auditoria.models import RegistoAuditoria
from contas.models import Utilizador
from contas.tests.apoio import (
    SENHA,
    activar_dois_factores,
    codigo_para,
    configurar_dois_factores,
    criar_utilizador,
    entrar,
    verificar_nova_sessao,
)


class RegistoETests(TestCase):
    def setUp(self):
        cache.clear()

    def test_registo_cria_conta_com_email_em_minusculas_e_regista_auditoria(self):
        resposta = APIClient().post(
            "/api/contas/registar/",
            {"email": "Ana@Exemplo.AO", "palavra_passe": SENHA},
            format="json",
        )
        self.assertEqual(resposta.status_code, 201, resposta.data)
        self.assertEqual(resposta.data["email"], "ana@exemplo.ao")
        self.assertEqual(resposta.data["perfil"], "utilizador")
        utilizador = Utilizador.objects.get(email="ana@exemplo.ao")
        self.assertTrue(utilizador.check_password(SENHA))
        registo = RegistoAuditoria.objects.get(accao="registar")
        self.assertEqual(registo.actor_id, utilizador.pk)
        self.assertEqual(registo.actor_email, "ana@exemplo.ao")

    def test_registo_rejeita_palavra_passe_fraca(self):
        resposta = APIClient().post(
            "/api/contas/registar/",
            {"email": "ana@exemplo.ao", "palavra_passe": "123"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("palavra_passe", resposta.data)

    def test_registo_rejeita_email_ja_usado(self):
        criar_utilizador("ana@exemplo.ao")
        resposta = APIClient().post(
            "/api/contas/registar/",
            {"email": "ana@exemplo.ao", "palavra_passe": SENHA},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)
        self.assertIn("email", resposta.data)

    def test_visitante_nao_consulta_a_propria_conta(self):
        resposta = APIClient().get("/api/contas/eu/")
        self.assertEqual(resposta.status_code, 403)


class EntrarETests(TestCase):
    def setUp(self):
        cache.clear()
        criar_utilizador("ana@exemplo.ao")

    def test_palavra_passe_errada_nao_abre_sessao_e_regista_falha(self):
        cliente = APIClient()
        resposta = cliente.post(
            "/api/contas/entrar/",
            {"email": "ana@exemplo.ao", "palavra_passe": "errada-mas-longa-2026"},
            format="json",
        )
        self.assertEqual(resposta.status_code, 401)
        self.assertEqual(cliente.get("/api/contas/eu/").status_code, 403)
        self.assertTrue(RegistoAuditoria.objects.filter(accao="entrar_falhou").exists())

    def test_cinco_falhas_bloqueiam_mesmo_com_palavra_passe_certa(self):
        cliente = APIClient()
        for _ in range(5):
            cliente.post(
                "/api/contas/entrar/",
                {"email": "ana@exemplo.ao", "palavra_passe": "errada-mas-longa-2026"},
                format="json",
            )
        resposta = cliente.post(
            "/api/contas/entrar/",
            {"email": "ana@exemplo.ao", "palavra_passe": SENHA},
            format="json",
        )
        self.assertEqual(resposta.status_code, 429)
        self.assertEqual(resposta.data["codigo"], "limite_excedido")

    def test_entrada_certa_limpa_as_falhas_anteriores(self):
        cliente = APIClient()
        for _ in range(4):
            cliente.post(
                "/api/contas/entrar/",
                {"email": "ana@exemplo.ao", "palavra_passe": "errada-mas-longa-2026"},
                format="json",
            )
        entrar("ana@exemplo.ao")
        for _ in range(4):
            cliente.post(
                "/api/contas/entrar/",
                {"email": "ana@exemplo.ao", "palavra_passe": "errada-mas-longa-2026"},
                format="json",
            )
        self.assertEqual(
            cliente.post(
                "/api/contas/entrar/",
                {"email": "ana@exemplo.ao", "palavra_passe": SENHA},
                format="json",
            ).status_code,
            200,
        )

    def test_sair_termina_a_sessao(self):
        cliente = entrar("ana@exemplo.ao")
        self.assertEqual(cliente.post("/api/contas/sair/", format="json").status_code, 204)
        self.assertEqual(cliente.get("/api/contas/eu/").status_code, 403)
        self.assertTrue(RegistoAuditoria.objects.filter(accao="sair").exists())


class DoisFactoresTests(TestCase):
    def setUp(self):
        cache.clear()
        self.utilizador = criar_utilizador("ana@exemplo.ao")

    def test_configurar_devolve_segredo_e_url_sem_activar(self):
        cliente = entrar("ana@exemplo.ao")
        resposta = cliente.post("/api/contas/2fa/configurar/", format="json")
        self.assertEqual(resposta.status_code, 201)
        self.assertTrue(resposta.data["url"].startswith("otpauth://totp/"))
        self.assertTrue(resposta.data["segredo"])
        self.assertFalse(cliente.get("/api/contas/eu/").data["dois_factores"]["configurados"])

    def test_configurar_depois_de_activo_devolve_conflito(self):
        cliente = entrar("ana@exemplo.ao")
        activar_dois_factores(cliente, self.utilizador)
        resposta = cliente.post("/api/contas/2fa/configurar/", format="json")
        self.assertEqual(resposta.status_code, 409)

    def test_confirmar_com_codigo_errado_nao_activa(self):
        cliente = entrar("ana@exemplo.ao")
        configurar_dois_factores(cliente, self.utilizador)
        resposta = cliente.post("/api/contas/2fa/confirmar/", {"codigo": "000000"}, format="json")
        self.assertEqual(resposta.status_code, 400)
        self.assertTrue(RegistoAuditoria.objects.filter(accao="2fa_falhou").exists())
        self.assertFalse(cliente.get("/api/contas/eu/").data["dois_factores"]["configurados"])

    def test_confirmar_activa_e_verifica_a_sessao(self):
        cliente = entrar("ana@exemplo.ao")
        activar_dois_factores(cliente, self.utilizador)
        dados = cliente.get("/api/contas/eu/").data["dois_factores"]
        self.assertEqual(dados, {"configurados": True, "verificados": True})
        self.assertTrue(RegistoAuditoria.objects.filter(accao="2fa_activar").exists())

    def test_nova_sessao_precisa_de_codigo_e_depois_fica_verificada(self):
        cliente = entrar("ana@exemplo.ao")
        activar_dois_factores(cliente, self.utilizador)
        cliente.post("/api/contas/sair/", format="json")

        nova = entrar("ana@exemplo.ao")
        self.assertEqual(
            nova.get("/api/contas/eu/").data["dois_factores"],
            {"configurados": True, "verificados": False},
        )
        verificar_nova_sessao("ana@exemplo.ao", self.utilizador)
        verificada = entrar("ana@exemplo.ao")
        self.assertFalse(verificada.get("/api/contas/eu/").data["dois_factores"]["verificados"])

    def test_codigo_ja_usado_na_confirmacao_nao_serve_de_novo(self):
        cliente = entrar("ana@exemplo.ao")
        dispositivo = activar_dois_factores(cliente, self.utilizador)
        cliente.post("/api/contas/sair/", format="json")
        nova = entrar("ana@exemplo.ao")
        resposta = nova.post(
            "/api/contas/2fa/verificar/",
            {"codigo": codigo_para(dispositivo, 0)},
            format="json",
        )
        self.assertEqual(resposta.status_code, 400)

    def test_cinco_codigos_errados_bloqueiam_mesmo_com_codigo_certo(self):
        cliente = entrar("ana@exemplo.ao")
        dispositivo = activar_dois_factores(cliente, self.utilizador)
        cliente.post("/api/contas/sair/", format="json")
        nova = entrar("ana@exemplo.ao")
        for _ in range(5):
            nova.post("/api/contas/2fa/verificar/", {"codigo": "000001"}, format="json")
        resposta = nova.post(
            "/api/contas/2fa/verificar/",
            {"codigo": codigo_para(dispositivo, 1)},
            format="json",
        )
        self.assertEqual(resposta.status_code, 429)
