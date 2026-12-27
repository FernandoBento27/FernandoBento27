"""Páginas públicas do catálogo. Qualquer visitante as vê sem conta.

Os pedidos do HTMX recebem só o fragmento da lista de resultados. Os outros recebem a página completa.
"""

from urllib.parse import urlencode

from django.core.paginator import Paginator
from django.db.models import Avg, Count
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_GET

from analise.passos import PERMISSOES_SENSIVEIS
from catalogo.models import Avaliacao
from publicacao import armazenamento, consultas
from publicacao.models import RegistoGoogle

REGISTOS_CONFIRMADOS = (RegistoGoogle.REGISTADO, RegistoGoogle.CONFIRMADO_PELO_REVISOR)
MAXIMO_AVALIACOES_NA_PAGINA = 50
MAXIMO_TERMO = 100


def _com_preco(apps):
    for app in apps:
        app.preco = consultas.preco_atual(app)
    return apps


@require_GET
def inicio(request):
    return render(request, "catalogo/inicio.html", {
        "categorias": consultas.categorias_ativas(),
        "recentes": _com_preco(list(consultas.recentes())),
    })


@require_GET
def pesquisa(request):
    termo = request.GET.get("q", "").strip()[:MAXIMO_TERMO]
    categoria = request.GET.get("categoria", "").strip()[:60]
    pagina = Paginator(consultas.pesquisar(termo, categoria), consultas.TAMANHO_PAGINA).get_page(
        request.GET.get("pagina")
    )
    _com_preco(pagina)
    contexto = {
        "termo": termo,
        "categoria": categoria,
        "categorias": consultas.categorias_ativas(),
        "pagina": pagina,
        "query_base": urlencode({"q": termo, "categoria": categoria}),
    }
    modelo = "catalogo/_resultados.html" if request.headers.get("HX-Request") else "catalogo/pesquisa.html"
    return render(request, modelo, contexto)


@require_GET
def app_detalhe(request, pk):
    app = get_object_or_404(consultas.apps_no_catalogo(), pk=pk)
    versao = consultas.versao_publicada(app)
    if versao is None:
        raise Http404
    avaliacoes = Avaliacao.objects.filter(app=app).select_related("resposta")[:MAXIMO_AVALIACOES_NA_PAGINA]
    resumo = Avaliacao.objects.filter(app=app).aggregate(media=Avg("estrelas"), total=Count("id"))
    media = None
    if resumo["media"] is not None:
        media = f"{resumo['media']:.1f}".replace(".", ",")
    return render(request, "catalogo/app.html", {
        "app": app,
        "versao": versao,
        "preco": consultas.preco_atual(app),
        "capturas": app.capturas.all(),
        "permissoes": [
            {"nome": permissao.removeprefix("android.permission."), "uso": PERMISSOES_SENSIVEIS.get(permissao)}
            for permissao in versao.permissoes
        ],
        "registo_confirmado": versao.registo_google in REGISTOS_CONFIRMADOS,
        "avaliacoes": avaliacoes,
        "media": media,
        "total": resumo["total"],
    })


@require_GET
def imagem_publica(request, chave):
    try:
        caminho = armazenamento.caminho_publico(chave)
    except ValueError:
        raise Http404
    if not caminho.is_file():
        raise Http404
    resposta = FileResponse(open(caminho, "rb"), content_type="image/webp")
    resposta["Cache-Control"] = "public, max-age=2592000"
    return resposta
