"""Especificação de quem pode fazer o quê.

Esta tabela é a fonte legível das permissões. Se mudar contas/perfis.py,
este ficheiro tem de mudar também, de forma deliberada.
"""

from django.contrib.auth.models import AnonymousUser
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase

from contas.models import PerfilProgramador, Utilizador
from contas.perfis import (
    CAPACIDADES,
    PAPEIS_INTERNOS,
    exige_dois_factores,
    perfis_de,
    tem_capacidade,
)
from contas.tests.apoio import criar_utilizador

PERFIS_DECLARADOS = (
    "visitante",
    "utilizador",
    "programador",
    "revisor",
    "gestor_financeiro",
    "administrador",
)

ESPECIFICACAO = {
    "ver_catalogo": {"visitante", "utilizador", "programador", "revisor", "gestor_financeiro", "administrador"},
    "comprar_app": {"utilizador", "programador"},
    "pedir_reembolso": {"utilizador", "programador"},
    "denunciar_app": {"utilizador", "programador"},
    "avaliar_app": {"utilizador", "programador"},
    "criar_perfil_programador": {"utilizador"},
    "ver_perfil_programador_proprio": {"programador"},
    "gerir_apps_proprias": {"programador"},
    "ver_dados_bancarios": {"programador", "gestor_financeiro"},
    "ver_perfis_programadores": {"revisor", "gestor_financeiro", "administrador"},
    "rever_versoes": {"revisor"},
    "confirmar_transferencias": {"gestor_financeiro"},
    "tratar_reembolsos": {"gestor_financeiro"},
    "pagar_programadores": {"gestor_financeiro"},
    "gerir_utilizadores": {"administrador"},
    "gerir_categorias": {"administrador"},
    "gerir_comissoes": {"administrador"},
    "gerir_configuracoes": {"administrador"},
    "ver_auditoria": {"administrador"},
}


class MatrizDePermissoesTests(SimpleTestCase):
    def test_especificacao_cobre_todas_as_capacidades(self):
        self.assertEqual(set(ESPECIFICACAO), set(CAPACIDADES))

    def test_cada_perfil_em_cada_capacidade(self):
        for capacidade, permitidos in ESPECIFICACAO.items():
            for perfil in PERFIS_DECLARADOS:
                with self.subTest(perfil=perfil, capacidade=capacidade):
                    self.assertEqual(
                        tem_capacidade(frozenset({perfil}), capacidade),
                        perfil in permitidos,
                    )

    def test_capacidade_desconhecida_falha_de_forma_explicita(self):
        with self.assertRaises(KeyError):
            tem_capacidade(frozenset({"utilizador"}), "acao_inventada")

    def test_perfil_sem_capacidades_nao_passa_em_nenhuma(self):
        for capacidade in CAPACIDADES:
            with self.subTest(capacidade=capacidade):
                self.assertFalse(tem_capacidade(frozenset({"desconhecido"}), capacidade))


class PerfilEfectivoDaContaTests(TestCase):
    def test_sem_sessao_o_perfil_e_visitante(self):
        self.assertEqual(perfis_de(AnonymousUser()), frozenset({"visitante"}))

    def test_conta_sem_perfil_de_programador_e_utilizador(self):
        utilizador = criar_utilizador()
        self.assertEqual(perfis_de(utilizador), frozenset({"utilizador"}))

    def test_conta_com_perfil_de_programador_e_programador(self):
        utilizador = criar_utilizador()
        PerfilProgramador.objects.create(utilizador=utilizador, tipo="individual", nome="Ana", nif="1")
        recarregado = Utilizador.objects.get(pk=utilizador.pk)
        self.assertEqual(perfis_de(recarregado), frozenset({"programador"}))

    def test_papel_interno_substitui_o_perfil_de_utilizador(self):
        for papel in PAPEIS_INTERNOS:
            with self.subTest(papel=papel):
                utilizador = criar_utilizador(f"{papel}@exemplo.ao", papel_interno=papel)
                self.assertEqual(perfis_de(utilizador), frozenset({papel}))

    def test_equipa_interna_exige_dois_factores(self):
        for papel in PAPEIS_INTERNOS:
            with self.subTest(papel=papel):
                utilizador = criar_utilizador(f"{papel}@exemplo.ao", papel_interno=papel)
                self.assertTrue(exige_dois_factores(utilizador))

    def test_utilizador_comum_nao_exige_dois_factores(self):
        self.assertFalse(exige_dois_factores(criar_utilizador()))
        self.assertFalse(exige_dois_factores(AnonymousUser()))

    def test_programador_so_exige_dois_factores_com_apps_pagas(self):
        utilizador = criar_utilizador()
        perfil = PerfilProgramador.objects.create(
            utilizador=utilizador, tipo="individual", nome="Ana", nif="1", tem_apps_pagas=False
        )
        self.assertFalse(exige_dois_factores(Utilizador.objects.get(pk=utilizador.pk)))
        perfil.tem_apps_pagas = True
        perfil.save()
        self.assertTrue(exige_dois_factores(Utilizador.objects.get(pk=utilizador.pk)))

    def test_conta_interna_nao_pode_ter_perfil_de_programador(self):
        utilizador = criar_utilizador("revisor@exemplo.ao", papel_interno="revisor")
        PerfilProgramador.objects.create(utilizador=utilizador, tipo="individual", nome="Ana", nif="1")
        with self.assertRaises(ValidationError):
            Utilizador.objects.get(pk=utilizador.pk).clean()
