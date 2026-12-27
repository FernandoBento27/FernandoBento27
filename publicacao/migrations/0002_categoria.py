import django.db.models.deletion
from django.db import migrations, models


class Migration(migrations.Migration):
    """Acrescenta categorias às apps e muda os textos de ajuda dos ficheiros para a pasta pública.

    A coluna categoria é obrigatória e não tem valor por omissão. Esta migração só corre em tabelas
    de apps vazias. Em ambiente com apps, a base de dados recusa-a, e as apps têm de ser tratadas antes.
    """

    dependencies = [
        ("publicacao", "0001_initial"),
    ]

    operations = [
        migrations.CreateModel(
            name="Categoria",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nome", models.CharField(max_length=60, unique=True)),
                ("slug", models.SlugField(max_length=60, unique=True)),
                ("ativa", models.BooleanField(default=True)),
                ("criado_em", models.DateTimeField(auto_now_add=True)),
            ],
            options={
                "verbose_name": "categoria",
                "verbose_name_plural": "categorias",
                "ordering": ["nome"],
            },
        ),
        migrations.AddField(
            model_name="app",
            name="categoria",
            field=models.ForeignKey(
                on_delete=django.db.models.deletion.PROTECT,
                related_name="apps",
                to="publicacao.categoria",
            ),
        ),
        migrations.AlterField(
            model_name="app",
            name="icone",
            field=models.CharField(max_length=255, help_text="Chave no armazenamento público, em WebP."),
        ),
        migrations.AlterField(
            model_name="capturaecra",
            name="ficheiro",
            field=models.CharField(max_length=255, help_text="Chave no armazenamento público, em WebP."),
        ),
    ]
