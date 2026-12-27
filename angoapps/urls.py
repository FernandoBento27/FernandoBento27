from django.urls import include, path

urlpatterns = [
    path("api/contas/", include("contas.urls")),
    path("api/auditoria/", include("auditoria.urls")),
]
