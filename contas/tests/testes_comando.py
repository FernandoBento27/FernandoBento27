import os
from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from auditoria.models import RegistoAuditoria
from contas.models import Utilizador
from contas.tests.apoio import SENHA, criar_utilizador


class CriarAdministradorTests(TestCase):
    def test_cria_administrador_com_palavra_passe_de_ambiente(self):
        saida = StringIO()
        with mock.patch.dict(os.environ, {"ANGOAPPS_SENHA_ADMIN": SENHA}):
            call_command("criar_administrador", "--email", "Admin@Exemplo.AO", stdout=saida)
        admin = Utilizador.objects.get(email="admin@exemplo.ao")
        self.assertEqual(admin.papel_interno, "administrador")
        self.assertTrue(admin.check_password(SENHA))
        self.assertIn("Administrador criado", saida.getvalue())
        self.assertTrue(RegistoAuditoria.objects.filter(accao="criar_administrador").exists())

    def test_recusa_email_ja_existente(self):
        criar_utilizador("admin@exemplo.ao")
        with mock.patch.dict(os.environ, {"ANGOAPPS_SENHA_ADMIN": SENHA}):
            with self.assertRaises(CommandError):
                call_command("criar_administrador", "--email", "admin@exemplo.ao")

    def test_recusa_palavra_passe_fraca(self):
        with mock.patch.dict(os.environ, {"ANGOAPPS_SENHA_ADMIN": "123"}):
            with self.assertRaises(CommandError):
                call_command("criar_administrador", "--email", "admin@exemplo.ao")
        self.assertFalse(Utilizador.objects.filter(email="admin@exemplo.ao").exists())
