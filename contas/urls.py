from django.urls import path

from contas import views

urlpatterns = [
    path("registar/", views.RegistarView.as_view()),
    path("entrar/", views.EntrarView.as_view()),
    path("sair/", views.SairView.as_view()),
    path("eu/", views.EuView.as_view()),
    path("2fa/configurar/", views.ConfigurarDoisFactoresView.as_view()),
    path("2fa/confirmar/", views.ConfirmarDoisFactoresView.as_view()),
    path("2fa/verificar/", views.VerificarDoisFactoresView.as_view()),
    path("programador/", views.PerfilProgramadorView.as_view()),
    path("programadores/<int:pk>/", views.ProgramadorDetalheView.as_view()),
    path("utilizadores/", views.UtilizadoresView.as_view()),
    path("utilizadores/<int:pk>/papel/", views.UtilizadorPapelView.as_view()),
]
