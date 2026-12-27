from django.db import migrations

SQL_CRIAR = """
CREATE OR REPLACE FUNCTION auditoria_bloquear_alteracoes() RETURNS trigger
LANGUAGE plpgsql AS $$
BEGIN
    RAISE EXCEPTION 'RegistoAuditoria é só de acréscimo: não pode ser alterado nem apagado.';
    RETURN NULL;
END;
$$;

CREATE TRIGGER auditoria_sem_alteracoes
BEFORE UPDATE OR DELETE ON auditoria_registoauditoria
FOR EACH ROW EXECUTE FUNCTION auditoria_bloquear_alteracoes();
"""

SQL_REMOVER = """
DROP TRIGGER IF EXISTS auditoria_sem_alteracoes ON auditoria_registoauditoria;
DROP FUNCTION IF EXISTS auditoria_bloquear_alteracoes();
"""


class Migration(migrations.Migration):
    dependencies = [
        ("auditoria", "0001_initial"),
    ]

    operations = [
        migrations.RunSQL(sql=SQL_CRIAR, reverse_sql=SQL_REMOVER),
    ]
