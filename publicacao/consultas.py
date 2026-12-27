"""Consultas do catálogo público.

Uma app aparece no catálogo quando tem uma versão publicada e nenhuma versão suspensa. A suspensão
de uma versão retira a app inteira do catálogo, porque a versão anterior pode conter o mesmo problema.
"""

from django.db.models import Max, Q
from django.utils import timezone

from publicacao.estados import Estado
from publicacao.models import App, Categoria, Preco, VersaoApp

TAMANHO_PAGINA = 12


def apps_no_catalogo():
    return (
        App.objects.filter(versoes__estado=Estado.PUBLICADA)
        .exclude(versoes__estado=Estado.SUSPENSA)
        .annotate(publicada_em=Max("versoes__publicada_em", filter=Q(versoes__estado=Estado.PUBLICADA)))
        .select_related("categoria", "programador")
    )


def pesquisar(termo="", categoria_slug=""):
    """Filtra por nome da app ou do programador, e por categoria. Ordena por nome."""
    resultados = apps_no_catalogo()
    termo = (termo or "").strip()
    if termo:
        resultados = resultados.filter(Q(nome__icontains=termo) | Q(programador__nome__icontains=termo))
    if categoria_slug:
        resultados = resultados.filter(categoria__slug=categoria_slug)
    return resultados.order_by("nome", "id")


def recentes(limite=TAMANHO_PAGINA):
    return apps_no_catalogo().order_by("-publicada_em", "-id")[:limite]


def categorias_ativas():
    return Categoria.objects.filter(ativa=True)


def versao_publicada(app):
    """A versão publicada mais recente da app, por código de versão e depois por data de publicação."""
    return (
        VersaoApp.objects.filter(app=app, estado=Estado.PUBLICADA)
        .order_by("-version_code", "-publicada_em", "-id")
        .first()
    )


def preco_atual(app, hoje=None):
    """O preço válido na data indicada, ou None se nenhum preço cobre essa data."""
    hoje = hoje or timezone.localdate()
    return (
        Preco.objects.filter(app=app, valido_de__lte=hoje)
        .filter(Q(valido_ate__isnull=True) | Q(valido_ate__gte=hoje))
        .order_by("-valido_de", "-id")
        .first()
    )
