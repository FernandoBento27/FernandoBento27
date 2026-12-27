from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from contas.perfis import perfis_de, tem_capacidade
from contas.permissoes import DoisFactoresNecessarios, exigir_dois_factores_confirmados, pode
from publicacao import consultas, servicos
from publicacao.estados import Estado
from publicacao.models import App, VersaoApp
from publicacao.serializers import (
    AppCriarSerializer,
    CategoriaCriarSerializer,
    CategoriaSerializer,
    RevisaoSerializer,
)
from publicacao.servicos import DadosInvalidos, OperacaoInvalida


def _origem(request):
    return request.META.get("REMOTE_ADDR", "")


def _erro(erro):
    estado = status.HTTP_400_BAD_REQUEST if isinstance(erro, DadosInvalidos) else status.HTTP_409_CONFLICT
    return Response({"detail": str(erro)}, status=estado)


def _preco_atual(app):
    preco = consultas.preco_atual(app)
    return preco.valor_cent if preco else None


def _app_dados(app):
    return {
        "id": app.pk,
        "tipo": app.tipo,
        "nome": app.nome,
        "descricao": app.descricao,
        "politica_privacidade": app.politica_privacidade,
        "contacto_apoio": app.contacto_apoio,
        "classificacao_etaria": app.classificacao_etaria,
        "preco_cent": _preco_atual(app),
        "criado_em": app.criado_em,
    }


def _versao_dados(versao, resultados=False):
    dados = {
        "id": versao.pk,
        "app_id": versao.app_id,
        "estado": versao.estado,
        "numero_versao": versao.numero_versao,
        "version_code": versao.version_code,
        "nome_pacote": versao.nome_pacote,
        "sdk_minimo": versao.sdk_minimo,
        "sha256": versao.sha256,
        "certificado_sha256": versao.certificado_sha256,
        "permissoes": versao.permissoes,
        "tamanho": versao.tamanho,
        "registo_google": versao.registo_google,
        "motivo_rejeicao": versao.motivo_rejeicao,
        "submetida_em": versao.submetida_em,
        "publicada_em": versao.publicada_em,
    }
    if resultados:
        dados["analise"] = [
            {"passo": r.passo, "verificacao": r.verificacao, "resultado": r.resultado, "detalhe": r.detalhe}
            for r in versao.resultados.all()
        ]
    return dados


def _e_dono(utilizador, versao):
    return versao.app.programador.utilizador_id == utilizador.pk


class AppsView(APIView):
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    permission_classes = [pode("gerir_apps_proprias"), DoisFactoresNecessarios]

    def get(self, request):
        apps = App.objects.filter(programador__utilizador=request.user).prefetch_related("precos")
        return Response([_app_dados(app) for app in apps])

    def post(self, request):
        serializer = AppCriarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        capturas = request.FILES.getlist("capturas")
        if serializer.validated_data["preco_cent"] > 0:
            # Uma app paga exige dois factores já na criação, e não só depois dela.
            exigir_dois_factores_confirmados(request.user)
        try:
            app = servicos.criar_app(
                request.user.perfil_programador,
                serializer.validated_data,
                serializer.validated_data["icone"],
                capturas,
                origem=_origem(request),
            )
        except OperacaoInvalida as erro:
            return _erro(erro)
        return Response(_app_dados(app), status=status.HTTP_201_CREATED)


class AppDetalheView(APIView):
    permission_classes = [pode("gerir_apps_proprias"), DoisFactoresNecessarios]

    def get(self, request, pk):
        app = get_object_or_404(App.objects.prefetch_related("precos"), pk=pk, programador__utilizador=request.user)
        dados = _app_dados(app)
        dados["versoes"] = [_versao_dados(versao) for versao in app.versoes.all()]
        return Response(dados)


class VersoesView(APIView):
    parser_classes = [MultiPartParser, FormParser]
    permission_classes = [pode("gerir_apps_proprias"), DoisFactoresNecessarios]

    def post(self, request, pk):
        app = get_object_or_404(App, pk=pk, programador__utilizador=request.user)
        ficheiro = request.FILES.get("apk")
        if ficheiro is None:
            return Response({"detail": "Envie o APK no campo 'apk'."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            versao = servicos.submeter_versao(app, ficheiro, request.user, origem=_origem(request))
        except OperacaoInvalida as erro:
            return _erro(erro)
        # Com a fila em modo imediato, a análise já correu. Relê-se a versão para devolver o estado actual.
        versao.refresh_from_db()
        return Response(_versao_dados(versao), status=status.HTTP_202_ACCEPTED)


class VersaoDetalheView(APIView):
    """O programador dono vê a versão. Um revisor vê qualquer versão, com dois factores. Os outros recebem 404."""

    def get(self, request, pk):
        versao = get_object_or_404(VersaoApp.objects.select_related("app__programador"), pk=pk)
        if _e_dono(request.user, versao):
            return Response(_versao_dados(versao, resultados=True))
        if tem_capacidade(perfis_de(request.user), "rever_versoes"):
            DoisFactoresNecessarios().has_permission(request, self)
            return Response(_versao_dados(versao, resultados=True))
        return Response({"detail": "Não encontrado."}, status=status.HTTP_404_NOT_FOUND)


class PublicarVersaoView(APIView):
    permission_classes = [pode("gerir_apps_proprias"), DoisFactoresNecessarios]

    def post(self, request, pk):
        versao = get_object_or_404(VersaoApp.objects.select_related("app__programador"), pk=pk,
                                   app__programador__utilizador=request.user)
        try:
            servicos.publicar(versao, request.user, origem=_origem(request))
        except OperacaoInvalida as erro:
            return _erro(erro)
        return Response(_versao_dados(versao, resultados=True))


class FilaRevisaoView(APIView):
    permission_classes = [pode("rever_versoes"), DoisFactoresNecessarios]

    def get(self, request):
        versoes = (
            VersaoApp.objects.filter(estado=Estado.REVISAO)
            .select_related("app__programador")
            .order_by("submetida_em", "id")
        )
        return Response([_versao_dados(versao, resultados=True) for versao in versoes])


class RevisarVersaoView(APIView):
    permission_classes = [pode("rever_versoes"), DoisFactoresNecessarios]

    def post(self, request, pk):
        serializer = RevisaoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        versao = get_object_or_404(VersaoApp.objects.select_related("app__programador"), pk=pk)
        acao = serializer.validated_data["decisao"]
        motivo = serializer.validated_data["motivo"]
        try:
            if acao == "aprovar":
                servicos.aprovar(versao, request.user)
            elif acao == "rejeitar":
                servicos.rejeitar(versao, request.user, motivo)
            else:
                servicos.confirmar_registo(versao, request.user, motivo)
        except OperacaoInvalida as erro:
            return _erro(erro)
        return Response(_versao_dados(versao, resultados=True))


class CatalogoView(APIView):
    """Lista as apps com uma versão publicada. A fase 4 acrescenta categorias, pesquisa e paginação."""

    permission_classes = [AllowAny]

    def get(self, request):
        resposta = []
        for app in consultas.apps_no_catalogo().order_by("-publicada_em", "-id"):
            versao = consultas.versao_publicada(app)
            if versao is None:
                continue
            resposta.append({
                "id": app.pk,
                "nome": app.nome,
                "descricao": app.descricao,
                "classificacao_etaria": app.classificacao_etaria,
                "preco_cent": _preco_atual(app),
                "nome_pacote": versao.nome_pacote,
                "versao": versao.numero_versao,
                "version_code": versao.version_code,
                "tamanho": versao.tamanho,
            })
        return Response(resposta)


class CategoriasView(APIView):
    """Lista as categorias activas. Criar uma categoria exige a capacidade do administrador e dois factores."""

    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [pode("gerir_categorias")(), DoisFactoresNecessarios()]

    def get(self, request):
        return Response(CategoriaSerializer(consultas.categorias_ativas(), many=True).data)

    def post(self, request):
        serializer = CategoriaCriarSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            categoria = servicos.criar_categoria(
                serializer.validated_data, request.user, origem=_origem(request)
            )
        except OperacaoInvalida as erro:
            return _erro(erro)
        return Response(CategoriaSerializer(categoria).data, status=status.HTTP_201_CREATED)
