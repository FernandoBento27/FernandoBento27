import getpass
import os

from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from auditoria import servicos
from contas.models import Utilizador
from contas.perfis import ADMINISTRADOR


class Command(BaseCommand):
    help = (
        "Cria a primeira conta de administrador. A palavra-passe vem de "
        "ANGOAPPS_SENHA_ADMIN ou é pedida no terminal."
    )

    def add_arguments(self, parser):
        parser.add_argument("--email", required=True)

    def handle(self, *args, **opcoes):
        email = opcoes["email"].strip().lower()
        if Utilizador.objects.filter(email=email).exists():
            raise CommandError("Já existe uma conta com este email.")

        palavra_passe = os.environ.get("ANGOAPPS_SENHA_ADMIN") or getpass.getpass("Palavra-passe: ")
        try:
            validate_password(palavra_passe, Utilizador(email=email))
        except ValidationError as erro:
            raise CommandError(" ".join(erro.messages))

        with transaction.atomic():
            utilizador = Utilizador.objects.create_user(email, palavra_passe, papel_interno=ADMINISTRADOR)
            servicos.registar(
                "criar_administrador",
                objecto=f"Utilizador:{utilizador.pk}",
                dados={"origem": "comando"},
            )
        self.stdout.write(f"Administrador criado: {email}")
