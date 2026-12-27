from django.urls import path

from auditoria import views

urlpatterns = [
    path("", views.AuditoriaView.as_view()),
]
