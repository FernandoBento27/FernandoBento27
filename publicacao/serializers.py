from rest_framework import serializers

from publicacao.models import CLASSIFICACOES_ETARIAS, Categoria


class AppCriarSerializer(serializers.Serializer):
    nome = serializers.CharField(max_length=80)
    categoria = serializers.PrimaryKeyRelatedField(
        queryset=Categoria.objects.filter(ativa=True),
        error_messages={
            "required": "Escolha uma categoria da lista.",
            "does_not_exist": "Escolha uma categoria da lista.",
            "incorrect_type": "Escolha uma categoria da lista.",
        },
    )
    descricao = serializers.CharField(max_length=4000)
    politica_privacidade = serializers.URLField(max_length=300)
    contacto_apoio = serializers.EmailField(max_length=254)
    classificacao_etaria = serializers.ChoiceField(choices=[valor for valor, _ in CLASSIFICACOES_ETARIAS])
    preco_cent = serializers.IntegerField(min_value=0, required=False, default=0)
    icone = serializers.FileField()


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ["id", "nome", "slug", "ativa"]


class CategoriaCriarSerializer(serializers.Serializer):
    nome = serializers.CharField(max_length=60)
    slug = serializers.SlugField(max_length=60)
    ativa = serializers.BooleanField(required=False, default=True)


class RevisaoSerializer(serializers.Serializer):
    ACOES = ("aprovar", "rejeitar", "confirmar_registo")

    decisao = serializers.ChoiceField(choices=ACOES)
    motivo = serializers.CharField(max_length=2000, required=False, allow_blank=True, default="")
