from django.db.models import Avg, Count
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from catalogo import servicos
from catalogo.models import Avaliacao
from catalogo.serializers import AvaliacaoCriarSerializer, DenunciaCriarSerializer, RespostaCriarSerializer
from contas.permissoes import pode
from publicacao import consultas
from publicacao.servicos import DadosInvalidos, OperacaoInvalida

MAXIMO_AVALIACOES_NA_RESPOSTA = 50


def _erro(erro):
    if isinstance(erro, servicos.NaoPermitido):
        return Response({"detail": str(erro)}, status=status.HTTP_403_FORBIDDEN)
    if isinstance(erro, DadosInvalidos):
        return Response({"detail": str(erro)}, status=status.HTTP_400_BAD_REQUEST)
    return Response({"detail": str(erro)}, status=status.HTTP_409_CONFLICT)


def _avaliacao_dados(avaliacao):
    dados = {
        "id": avaliacao.pk,
        "app_id": avaliacao.app_id,
        "estrelas": avaliacao.estrelas,
        "texto": avaliacao.texto,
        "criado_em": avaliacao.criado_em,
        "resposta": None,
    }
    resposta = getattr(avaliacao, "resposta", None)
    if resposta is not None:
        dados["resposta"] = {"texto": resposta.texto, "criado_em": resposta.criado_em}
    return dados


class AvaliacoesView(APIView):
    """Lista as avaliações de uma app, com a média. Avaliar exige a capacidade de avaliar e uma instalação."""

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [pode("avaliar_app")()]

    def get(self, request, pk):
        app = get_object_or_404(consultas.apps_no_catalogo(), pk=pk)
        avaliacoes = Avaliacao.objects.filter(app=app).select_related("resposta")[:MAXIMO_AVALIACOES_NA_RESPOSTA]
        resumo = Avaliacao.objects.filter(app=app).aggregate(media=Avg("estrelas"), total=Count("id"))
        return Response({
            "media": round(resumo["media"], 1) if resumo["media"] is not None else None,
            "total": resumo["total"],
            "avaliacoes": [_avaliacao_dados(avaliacao) for avaliacao in avaliacoes],
        })

    def post(self, request, pk):
        app = get_object_or_404(consultas.apps_no_catalogo(), pk=pk)
        serializer = AvaliacaoCriarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            avaliacao = servicos.avaliar(
                request.user, app,
                serializer.validated_data["estrelas"], serializer.validated_data["texto"],
            )
        except (servicos.NaoPermitido, DadosInvalidos, OperacaoInvalida) as erro:
            return _erro(erro)
        return Response(_avaliacao_dados(avaliacao), status=status.HTTP_201_CREATED)


class RespostaAvaliacaoView(APIView):
    """O programador responde a uma avaliação da sua app. Uma única resposta por avaliação."""

    permission_classes = [pode("gerir_apps_proprias")]

    def post(self, request, pk):
        avaliacao = get_object_or_404(Avaliacao.objects.select_related("app"), pk=pk)
        serializer = RespostaCriarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            servicos.responder_avaliacao(
                request.user.perfil_programador, avaliacao, serializer.validated_data["texto"]
            )
        except (servicos.NaoPermitido, DadosInvalidos, OperacaoInvalida) as erro:
            return _erro(erro)
        avaliacao.refresh_from_db()
        return Response(_avaliacao_dados(avaliacao), status=status.HTTP_201_CREATED)


class DenunciasView(APIView):
    permission_classes = [pode("denunciar_app")]

    def post(self, request, pk):
        app = get_object_or_404(consultas.apps_no_catalogo(), pk=pk)
        serializer = DenunciaCriarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            denuncia = servicos.denunciar(
                request.user, app,
                serializer.validated_data["motivo"], serializer.validated_data["detalhe"],
            )
        except (DadosInvalidos, OperacaoInvalida) as erro:
            return _erro(erro)
        return Response({"id": denuncia.pk, "app_id": app.pk, "motivo": denuncia.motivo}, status=status.HTTP_201_CREATED)
