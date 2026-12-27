from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Instalacao(models.Model):
    """Um utilizador instalou uma app. Só estes registos permitem avaliá-la (RF-06).

    A app Android cria estes registos na fase 5. Até lá, só o serviço registar_instalacao os cria.
    """

    utilizador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="instalacoes")
    app = models.ForeignKey("publicacao.App", on_delete=models.PROTECT, related_name="instalacoes")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["utilizador", "app"], name="instalacao_unica_por_utilizador"),
        ]


class Avaliacao(models.Model):
    """Avaliação de uma app. Cada utilizador avalia cada app uma vez (RF-06)."""

    app = models.ForeignKey("publicacao.App", on_delete=models.PROTECT, related_name="avaliacoes")
    utilizador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="avaliacoes")
    estrelas = models.PositiveSmallIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(5)]
    )
    texto = models.CharField(max_length=1000, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["app", "utilizador"], name="avaliacao_unica_por_utilizador"),
        ]


class RespostaAvaliacao(models.Model):
    """Resposta do programador. Cada avaliação admite uma única resposta (RF-14)."""

    avaliacao = models.OneToOneField(Avaliacao, on_delete=models.CASCADE, related_name="resposta")
    texto = models.CharField(max_length=1000)
    criado_em = models.DateTimeField(auto_now_add=True)


MOTIVOS_DENUNCIA = [
    ("malware", "Suspeita de malware ou comportamento perigoso"),
    ("enganosa", "Descrição ou imagens enganosas"),
    ("ilegal", "Conteúdo ilegal ou ofensivo"),
    ("privacidade", "Recolhe dados pessoais sem aviso"),
    ("direitos", "Viola direitos de autor ou de marca"),
    ("outro", "Outro motivo"),
]


class Denuncia(models.Model):
    """Denúncia de uma app. Cada utilizador denuncia cada app uma vez (RF-08)."""

    app = models.ForeignKey("publicacao.App", on_delete=models.PROTECT, related_name="denuncias")
    utilizador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="denuncias")
    motivo = models.CharField(max_length=20, choices=MOTIVOS_DENUNCIA)
    detalhe = models.CharField(max_length=1000, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em", "-id"]
        constraints = [
            models.UniqueConstraint(fields=["app", "utilizador"], name="denuncia_unica_por_utilizador"),
        ]
