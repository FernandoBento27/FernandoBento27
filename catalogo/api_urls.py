from django.urls import path

from catalogo import api

urlpatterns = [
    path("apps/<int:pk>/avaliacoes/", api.AvaliacoesView.as_view()),
    path("apps/<int:pk>/denuncias/", api.DenunciasView.as_view()),
    path("avaliacoes/<int:pk>/resposta/", api.RespostaAvaliacaoView.as_view()),
]
