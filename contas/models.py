import re

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.core.exceptions import ValidationError
from django.db import models

from contas.perfis import ADMINISTRADOR, GESTOR_FINANCEIRO, REVISOR

PAPEIS_INTERNOS_CHOICES = [
    (REVISOR, "Revisor"),
    (GESTOR_FINANCEIRO, "Gestor financeiro"),
    (ADMINISTRADOR, "Administrador"),
]

TIPOS_PROGRAMADOR = [
    ("individual", "Individual"),
    ("empresa", "Empresa"),
]


def validar_iban_angolano(valor):
    """Aceita AO seguido de 23 dígitos, 25 caracteres ao todo.

    Este formato foi escrito a partir do IBAN angolano conhecido e ainda tem de
    ser confirmado com o banco antes da fase 6.
    """
    if not re.fullmatch(r"AO\d{23}", valor):
        raise ValidationError("O IBAN tem de começar por AO e ter 25 caracteres, sem espaços.")


class UtilizadorManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_campos):
        if not email:
            raise ValueError("O email é obrigatório.")
        utilizador = self.model(email=self.normalize_email(email).lower(), **extra_campos)
        utilizador.set_password(password)
        utilizador.save(using=self._db)
        return utilizador


class Utilizador(AbstractBaseUser):
    email = models.EmailField(unique=True)
    telefone = models.CharField(max_length=20, blank=True)
    papel_interno = models.CharField(
        max_length=30, choices=PAPEIS_INTERNOS_CHOICES, blank=True, default=""
    )
    is_active = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    objects = UtilizadorManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        verbose_name = "utilizador"
        verbose_name_plural = "utilizadores"

    def __str__(self):
        return self.email

    def clean(self):
        super().clean()
        if self.papel_interno and self.pk is not None:
            if PerfilProgramador.objects.filter(utilizador_id=self.pk).exists():
                raise ValidationError(
                    "Um programador não pode ter papel interno, para que quem revê "
                    "não reveja as próprias apps."
                )


class PerfilProgramador(models.Model):
    utilizador = models.OneToOneField(
        Utilizador, on_delete=models.PROTECT, related_name="perfil_programador"
    )
    tipo = models.CharField(max_length=20, choices=TIPOS_PROGRAMADOR)
    nome = models.CharField(max_length=200)
    nif = models.CharField(max_length=20)
    iban = models.CharField(max_length=34, blank=True)
    tem_apps_pagas = models.BooleanField(
        default=False,
        help_text="Passa a verdadeiro na fase 3, quando o programador publica uma app paga.",
    )
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "perfil de programador"
        verbose_name_plural = "perfis de programador"

    def __str__(self):
        return self.nome
