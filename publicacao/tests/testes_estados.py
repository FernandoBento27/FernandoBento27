from django.test import SimpleTestCase

from publicacao.estados import ESTADOS_ACEITES, TRANSICOES, Estado, TransicaoInvalida, mudar_estado


class _VersaoFalsa:
    """Só o campo de estado. A tabela de transições não depende da base de dados."""

    def __init__(self, estado):
        self.estado = estado
        self.gravacoes = []

    def save(self, update_fields=None):
        self.gravacoes.append(update_fields)


class TransicoesTests(SimpleTestCase):
    """As transições seguem o diagrama de estados da fase 1."""

    PERMITIDAS = {
        (Estado.RASCUNHO, Estado.ANALISE),
        (Estado.ANALISE, Estado.REJEITADA),
        (Estado.ANALISE, Estado.REVISAO),
        (Estado.REVISAO, Estado.REJEITADA),
        (Estado.REVISAO, Estado.APROVADA),
        (Estado.APROVADA, Estado.PUBLICADA),
        (Estado.PUBLICADA, Estado.SUSPENSA),
        (Estado.SUSPENSA, Estado.PUBLICADA),
    }

    def test_todas_as_transicoes_do_diagrama_estao_na_tabela(self):
        encontradas = {(origem, destino) for origem, destinos in TRANSICOES.items() for destino in destinos}
        self.assertEqual(encontradas, self.PERMITIDAS)

    def test_cada_par_fora_do_diagrama_e_recusado(self):
        for origem in Estado:
            for destino in Estado:
                if (origem, destino) in self.PERMITIDAS:
                    continue
                with self.subTest(origem=origem, destino=destino):
                    with self.assertRaises(TransicaoInvalida):
                        mudar_estado(_VersaoFalsa(origem), destino)

    def test_rejeitada_nao_tem_saida(self):
        self.assertEqual(TRANSICOES[Estado.REJEITADA], set())

    def test_mudar_estado_grava_so_o_campo_estado(self):
        versao = _VersaoFalsa(Estado.ANALISE)
        mudar_estado(versao, Estado.REVISAO)
        self.assertEqual(versao.estado, Estado.REVISAO)
        self.assertEqual(versao.gravacoes, [["estado"]])

    def test_estados_aceites_para_as_verificacoes_da_loja(self):
        self.assertEqual(ESTADOS_ACEITES, {Estado.REVISAO, Estado.APROVADA, Estado.PUBLICADA, Estado.SUSPENSA})
