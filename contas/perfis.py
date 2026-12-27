"""Perfis, capacidades e regras de dois factores.

Cada pedido tem um perfil efectivo. Uma conta com papel interno tem só esse
papel. Uma conta sem papel interno é "programador" se tiver perfil de
programador, e "utilizador" nos outros casos. Um visitante é quem não tem sessão.

A tabela CAPACIDADES diz que perfis podem realizar cada acção. A especificação
completa está em contas/tests/testes_perfis.py e tem de mudar com esta tabela.
"""

VISITANTE = "visitante"
UTILIZADOR = "utilizador"
PROGRAMADOR = "programador"
REVISOR = "revisor"
GESTOR_FINANCEIRO = "gestor_financeiro"
ADMINISTRADOR = "administrador"

PAPEIS_INTERNOS = (REVISOR, GESTOR_FINANCEIRO, ADMINISTRADOR)

CAPACIDADES = {
    "ver_catalogo": frozenset(
        {VISITANTE, UTILIZADOR, PROGRAMADOR, REVISOR, GESTOR_FINANCEIRO, ADMINISTRADOR}
    ),
    "comprar_app": frozenset({UTILIZADOR, PROGRAMADOR}),
    "pedir_reembolso": frozenset({UTILIZADOR, PROGRAMADOR}),
    "denunciar_app": frozenset({UTILIZADOR, PROGRAMADOR}),
    "avaliar_app": frozenset({UTILIZADOR, PROGRAMADOR}),
    "criar_perfil_programador": frozenset({UTILIZADOR}),
    "ver_perfil_programador_proprio": frozenset({PROGRAMADOR}),
    "gerir_apps_proprias": frozenset({PROGRAMADOR}),
    "ver_dados_bancarios": frozenset({PROGRAMADOR, GESTOR_FINANCEIRO}),
    "ver_perfis_programadores": frozenset({REVISOR, GESTOR_FINANCEIRO, ADMINISTRADOR}),
    "rever_versoes": frozenset({REVISOR}),
    "confirmar_transferencias": frozenset({GESTOR_FINANCEIRO}),
    "tratar_reembolsos": frozenset({GESTOR_FINANCEIRO}),
    "pagar_programadores": frozenset({GESTOR_FINANCEIRO}),
    "gerir_utilizadores": frozenset({ADMINISTRADOR}),
    "gerir_categorias": frozenset({ADMINISTRADOR}),
    "gerir_comissoes": frozenset({ADMINISTRADOR}),
    "gerir_configuracoes": frozenset({ADMINISTRADOR}),
    "ver_auditoria": frozenset({ADMINISTRADOR}),
}


def perfis_de(utilizador):
    if utilizador is None or not utilizador.is_authenticated:
        return frozenset({VISITANTE})
    if utilizador.papel_interno:
        return frozenset({utilizador.papel_interno})
    if hasattr(utilizador, "perfil_programador"):
        return frozenset({PROGRAMADOR})
    return frozenset({UTILIZADOR})


def tem_capacidade(perfis, capacidade):
    return not perfis.isdisjoint(CAPACIDADES[capacidade])


def exige_dois_factores(utilizador):
    if utilizador is None or not utilizador.is_authenticated:
        return False
    if utilizador.papel_interno:
        return True
    perfil = getattr(utilizador, "perfil_programador", None)
    return perfil is not None and perfil.tem_apps_pagas
