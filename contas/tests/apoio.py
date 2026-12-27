import time

from django_otp.oath import TOTP
from django_otp.plugins.otp_totp.models import TOTPDevice
from rest_framework.test import APIClient

from contas.models import Utilizador

SENHA = "palavra-passe-longa-2026"


def criar_utilizador(email="ana@exemplo.ao", **extra):
    return Utilizador.objects.create_user(email, SENHA, **extra)


def entrar(email, senha=SENHA):
    cliente = APIClient()
    resposta = cliente.post(
        "/api/contas/entrar/", {"email": email, "palavra_passe": senha}, format="json"
    )
    assert resposta.status_code == 200, resposta.data
    return cliente


def codigo_para(dispositivo, passos=0):
    """Código TOTP do instante actual deslocado em `passos` intervalos de 30 segundos."""
    totp = TOTP(
        dispositivo.bin_key,
        dispositivo.step,
        dispositivo.t0,
        dispositivo.digits,
        dispositivo.drift,
    )
    totp.time = time.time() + passos * dispositivo.step
    return str(totp.token()).zfill(dispositivo.digits)


def configurar_dois_factores(cliente, utilizador):
    resposta = cliente.post("/api/contas/2fa/configurar/", format="json")
    assert resposta.status_code == 201, resposta.data
    return TOTPDevice.objects.get(user=utilizador, confirmed=False)


def activar_dois_factores(cliente, utilizador):
    """Configura e confirma os dois factores. A sessão fica verificada."""
    dispositivo = configurar_dois_factores(cliente, utilizador)
    resposta = cliente.post(
        "/api/contas/2fa/confirmar/", {"codigo": codigo_para(dispositivo, 0)}, format="json"
    )
    assert resposta.status_code == 200, resposta.data
    return TOTPDevice.objects.get(user=utilizador, confirmed=True)


def verificar_nova_sessao(email, utilizador, passos=1):
    """Entra de novo e verifica os dois factores com um código de um passo seguinte.

    O código do mesmo passo já foi usado na confirmação, por isso o padrão é o passo seguinte.
    """
    cliente = entrar(email)
    dispositivo = TOTPDevice.objects.get(user=utilizador, confirmed=True)
    resposta = cliente.post(
        "/api/contas/2fa/verificar/", {"codigo": codigo_para(dispositivo, passos)}, format="json"
    )
    assert resposta.status_code == 200, resposta.data
    return cliente


def cliente_interno(papel, email):
    """Conta interna com dois factores activos e sessão verificada."""
    utilizador = criar_utilizador(email, papel_interno=papel)
    cliente = entrar(email)
    activar_dois_factores(cliente, utilizador)
    return cliente, utilizador


def criar_programador(email, nome="Ana Programadora", tem_apps_pagas=False, iban=""):
    from contas.models import PerfilProgramador

    utilizador = criar_utilizador(email)
    perfil = PerfilProgramador.objects.create(
        utilizador=utilizador,
        tipo="individual",
        nome=nome,
        nif="5401234567",
        iban=iban,
        tem_apps_pagas=tem_apps_pagas,
    )
    return utilizador, perfil
