from django.db import DatabaseError, transaction
from django.test import TestCase

from auditoria import servicos
from auditoria.models import RegistoAuditoria
from contas.tests.apoio import criar_utilizador


class AuditoriaSoDeAcrescimoTests(TestCase):
    def test_registo_guarda_actor_accao_e_origem(self):
        utilizador = criar_utilizador("ana@exemplo.ao")
        registo = servicos.registar(
            "teste", actor=utilizador, objecto="Teste:1", dados={"campo": "valor"}, origem="10.0.0.1"
        )
        registo.refresh_from_db()
        self.assertEqual(registo.accao, "teste")
        self.assertEqual(registo.actor_id, utilizador.pk)
        self.assertEqual(registo.actor_email, "ana@exemplo.ao")
        self.assertEqual(registo.dados, {"campo": "valor"})
        self.assertEqual(registo.origem, "10.0.0.1")

    def test_registo_sem_actor_fica_anonimo(self):
        registo = servicos.registar("entrar_falhou", dados={"email": "x@exemplo.ao"})
        self.assertIsNone(registo.actor_id)
        self.assertEqual(registo.actor_email, "")

    def test_metodo_save_recusa_alterar_registo_existente(self):
        registo = servicos.registar("teste")
        registo.accao = "alterado"
        with self.assertRaises(RuntimeError):
            registo.save()

    def test_metodo_delete_recusa_apagar(self):
        registo = servicos.registar("teste")
        with self.assertRaises(RuntimeError):
            registo.delete()

    def test_a_base_de_dados_recusa_update(self):
        registo = servicos.registar("teste")
        with self.assertRaises(DatabaseError), transaction.atomic():
            RegistoAuditoria.objects.filter(pk=registo.pk).update(accao="alterado")

    def test_a_base_de_dados_recusa_delete(self):
        registo = servicos.registar("teste")
        with self.assertRaises(DatabaseError), transaction.atomic():
            RegistoAuditoria.objects.filter(pk=registo.pk).delete()
        self.assertTrue(RegistoAuditoria.objects.filter(pk=registo.pk).exists())
