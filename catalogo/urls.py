from django.urls import path

from catalogo import views

urlpatterns = [
    path("", views.inicio, name="inicio"),
    path("pesquisa/", views.pesquisa, name="pesquisa"),
    path("apps/<int:pk>/", views.app_detalhe, name="app_detalhe"),
    path("imagens/<path:chave>", views.imagem_publica, name="imagem"),
]
