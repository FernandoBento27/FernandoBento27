import base64

from django.contrib.auth import authenticate, login, logout
from django.shortcuts import get_object_or_404
from django_otp import login as otp_login
from django_otp.plugins.otp_totp.models import TOTPDevice
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from auditoria import servicos
from contas import limites
from contas.models import PerfilProgramador, Utilizador
from contas.perfis import perfis_de, tem_capacidade
from contas.permissoes import DoisFactoresNecessarios, pode, sessao_verificada
from contas.serializers import (
    CodigoSerializer,
    EntrarSerializer,
    PapelSerializer,
    PerfilProgramadorBancarioSerializer,
    PerfilProgramadorCriarSerializer,
    PerfilProgramadorSerializer,
    RegistoSerializer,
    UtilizadorSerializer,
)

LIMITE_ENTRAR_EMAIL = 5
LIMITE_ENTRAR_IP = 30
JANELA_ENTRAR = 15 * 60
LIMITE_REGISTOS = 10
JANELA_REGISTOS = 60 * 60
LIMITE_CODIGO = 5
JANELA_CODIGO = 15 * 60


def _origem(request):
    return request.META.get("REMOTE_ADDR", "")


def _limite_excedido():
    return Response(
        {
            "detail": "Demasiadas tentativas. Tente de novo dentro de 15 minutos.",
            "codigo": "limite_excedido",
        },
        status=status.HTTP_429_TOO_MANY_REQUESTS,
    )


def dados_da_conta(utilizador):
    dispositivo_confirmado = TOTPDevice.objects.filter(user=utilizador, confirmed=True).exists()
    return {
        "id": utilizador.pk,
        "email": utilizador.email,
        "telefone": utilizador.telefone,
        "perfil": next(iter(perfis_de(utilizador))),
        "papel_interno": utilizador.papel_interno,
        "tem_perfil_programador": hasattr(utilizador, "perfil_programador"),
        "dois_factores": {
            "configurados": dispositivo_confirmado,
            "verificados": dispositivo_confirmado and sessao_verificada(utilizador),
        },
    }


class RegistarView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        origem = _origem(request)
        chave = f"registar:ip:{origem}"
        if limites.atingido(chave, LIMITE_REGISTOS):
            return _limite_excedido()
        limites.somar(chave, JANELA_REGISTOS)

        serializer = RegistoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        utilizador = serializer.save()
        servicos.registar("registar", actor=utilizador, objecto=f"Utilizador:{utilizador.pk}", origem=origem)
        return Response(dados_da_conta(utilizador), status=status.HTTP_201_CREATED)


class EntrarView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        origem = _origem(request)
        email = str(request.data.get("email", "")).strip().lower()
        chave_email = f"entrar:email:{email}"
        chave_ip = f"entrar:ip:{origem}"
        if limites.atingido(chave_email, LIMITE_ENTRAR_EMAIL) or limites.atingido(chave_ip, LIMITE_ENTRAR_IP):
            return _limite_excedido()

        serializer = EntrarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        utilizador = authenticate(
            request._request,
            username=email,
            password=serializer.validated_data["palavra_passe"],
        )
        if utilizador is None or not utilizador.is_active:
            limites.somar(chave_email, JANELA_ENTRAR)
            limites.somar(chave_ip, JANELA_ENTRAR)
            servicos.registar("entrar_falhou", dados={"email": email}, origem=origem)
            return Response(
                {"detail": "Email ou palavra-passe incorrectos."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        limites.limpar(chave_email)
        login(request._request, utilizador)
        servicos.registar("entrar", actor=utilizador, origem=origem)
        return Response(dados_da_conta(utilizador))


class SairView(APIView):
    def post(self, request):
        utilizador = request.user
        servicos.registar("sair", actor=utilizador, origem=_origem(request))
        logout(request._request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class EuView(APIView):
    def get(self, request):
        return Response(dados_da_conta(request.user))


class ConfigurarDoisFactoresView(APIView):
    def post(self, request):
        utilizador = request.user
        if TOTPDevice.objects.filter(user=utilizador, confirmed=True).exists():
            return Response(
                {"detail": "Os dois factores já estão activos."},
                status=status.HTTP_409_CONFLICT,
            )
        TOTPDevice.objects.filter(user=utilizador, confirmed=False).delete()
        dispositivo = TOTPDevice.objects.create(user=utilizador, name="principal", confirmed=False)
        servicos.registar(
            "2fa_configurar",
            actor=utilizador,
            objecto=f"TOTPDevice:{dispositivo.pk}",
            origem=_origem(request),
        )
        segredo = base64.b32encode(dispositivo.bin_key).decode("ascii").rstrip("=")
        return Response(
            {"segredo": segredo, "url": dispositivo.config_url},
            status=status.HTTP_201_CREATED,
        )


class ConfirmarDoisFactoresView(APIView):
    def post(self, request):
        utilizador = request.user
        serializer = CodigoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dispositivo = TOTPDevice.objects.filter(user=utilizador, confirmed=False).order_by("-id").first()
        if dispositivo is None:
            return Response(
                {"detail": "Configure primeiro os dois factores."},
                status=status.HTTP_404_NOT_FOUND,
            )
        chave = f"2fa:utilizador:{utilizador.pk}"
        if limites.atingido(chave, LIMITE_CODIGO):
            return _limite_excedido()

        if not dispositivo.verify_token(serializer.validated_data["codigo"]):
            limites.somar(chave, JANELA_CODIGO)
            servicos.registar("2fa_falhou", actor=utilizador, origem=_origem(request))
            return Response(
                {"detail": "Código incorrecto."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        dispositivo.confirmed = True
        dispositivo.save(update_fields=["confirmed"])
        otp_login(request._request, dispositivo)
        limites.limpar(chave)
        servicos.registar("2fa_activar", actor=utilizador, origem=_origem(request))
        return Response(dados_da_conta(utilizador))


class VerificarDoisFactoresView(APIView):
    def post(self, request):
        utilizador = request.user
        serializer = CodigoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        dispositivo = TOTPDevice.objects.filter(user=utilizador, confirmed=True).order_by("-id").first()
        if dispositivo is None:
            return Response(
                {"detail": "Não tem dois factores activos."},
                status=status.HTTP_404_NOT_FOUND,
            )
        chave = f"2fa:utilizador:{utilizador.pk}"
        if limites.atingido(chave, LIMITE_CODIGO):
            return _limite_excedido()

        if not dispositivo.verify_token(serializer.validated_data["codigo"]):
            limites.somar(chave, JANELA_CODIGO)
            servicos.registar("2fa_falhou", actor=utilizador, origem=_origem(request))
            return Response(
                {"detail": "Código incorrecto ou já utilizado."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        otp_login(request._request, dispositivo)
        limites.limpar(chave)
        servicos.registar("2fa_verificar", actor=utilizador, origem=_origem(request))
        return Response(dados_da_conta(utilizador))


class PerfilProgramadorView(APIView):
    def get_permissions(self):
        if self.request.method == "POST":
            return [pode("criar_perfil_programador")()]
        return [pode("ver_perfil_programador_proprio")(), DoisFactoresNecessarios()]

    def get(self, request):
        perfil = request.user.perfil_programador
        servicos.registar(
            "ver_dados_bancarios",
            actor=request.user,
            objecto=f"PerfilProgramador:{perfil.pk}",
            origem=_origem(request),
        )
        return Response(PerfilProgramadorBancarioSerializer(perfil).data)

    def post(self, request):
        if PerfilProgramador.objects.filter(utilizador=request.user).exists():
            return Response(
                {"detail": "Esta conta já tem perfil de programador."},
                status=status.HTTP_409_CONFLICT,
            )
        serializer = PerfilProgramadorCriarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        perfil = serializer.save(utilizador=request.user)
        servicos.registar(
            "criar_perfil_programador",
            actor=request.user,
            objecto=f"PerfilProgramador:{perfil.pk}",
            origem=_origem(request),
        )
        return Response(PerfilProgramadorBancarioSerializer(perfil).data, status=status.HTTP_201_CREATED)


class ProgramadorDetalheView(APIView):
    permission_classes = [pode("ver_perfis_programadores"), DoisFactoresNecessarios]

    def get(self, request, pk):
        perfil = get_object_or_404(PerfilProgramador, pk=pk)
        if tem_capacidade(perfis_de(request.user), "ver_dados_bancarios"):
            servicos.registar(
                "ver_dados_bancarios",
                actor=request.user,
                objecto=f"PerfilProgramador:{perfil.pk}",
                origem=_origem(request),
            )
            return Response(PerfilProgramadorBancarioSerializer(perfil).data)
        return Response(PerfilProgramadorSerializer(perfil).data)


class UtilizadoresView(APIView):
    permission_classes = [pode("gerir_utilizadores"), DoisFactoresNecessarios]

    def get(self, request):
        utilizadores = Utilizador.objects.order_by("id")
        return Response(UtilizadorSerializer(utilizadores, many=True).data)


class UtilizadorPapelView(APIView):
    permission_classes = [pode("gerir_utilizadores"), DoisFactoresNecessarios]

    def patch(self, request, pk):
        alvo = get_object_or_404(Utilizador, pk=pk)
        serializer = PapelSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        novo = serializer.validated_data["papel_interno"]

        if alvo.pk == request.user.pk and alvo.papel_interno == "administrador" and novo != "administrador":
            return Response(
                {"detail": "Não pode retirar o seu próprio papel de administrador."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if novo and PerfilProgramador.objects.filter(utilizador=alvo).exists():
            return Response(
                {"detail": "Um programador não pode ter papel interno."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        anterior = alvo.papel_interno
        alvo.papel_interno = novo
        alvo.save(update_fields=["papel_interno"])
        servicos.registar(
            "alterar_papel_interno",
            actor=request.user,
            objecto=f"Utilizador:{alvo.pk}",
            dados={"de": anterior, "para": novo},
            origem=_origem(request),
        )
        return Response(UtilizadorSerializer(alvo).data)
