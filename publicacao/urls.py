from django.urls import path

from publicacao import views

urlpatterns = [
    path("apps/", views.AppsView.as_view()),
    path("apps/<int:pk>/", views.AppDetalheView.as_view()),
    path("apps/<int:pk>/versoes/", views.VersoesView.as_view()),
    path("versoes/<int:pk>/", views.VersaoDetalheView.as_view()),
    path("versoes/<int:pk>/publicar/", views.PublicarVersaoView.as_view()),
    path("versoes/<int:pk>/revisao/", views.RevisarVersaoView.as_view()),
    path("revisao/", views.FilaRevisaoView.as_view()),
    path("catalogo/", views.CatalogoView.as_view()),
    path("categorias/", views.CategoriasView.as_view()),
]
