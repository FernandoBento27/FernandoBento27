from django.conf import settings
from django.test import SimpleTestCase

from angoapps.marca import MARCA


class MarcaTests(SimpleTestCase):
    def test_nome_provisorio_vem_do_ficheiro_de_marca(self):
        self.assertEqual(MARCA["nome"], "AngoApps")
        self.assertTrue(MARCA["nome_provisorio"])

    def test_fuso_horario_e_de_angola(self):
        self.assertEqual(settings.TIME_ZONE, "Africa/Luanda")
        self.assertEqual(MARCA["fuso_horario"], "Africa/Luanda")

    def test_nome_da_marca_aparece_na_app_de_dois_factores(self):
        self.assertEqual(settings.OTP_TOTP_ISSUER, MARCA["nome"])
