from rest_framework import serializers

from publicacao.models import CLASSIFICACOES_ETARIAS


class AppCriarSerializer(serializers.Serializer):
    nome = serializers.CharField(max_length=80)
    descricao = serializers.CharField(max_length=4000)
    politica_privacidade = serializers.URLField(max_length=300)
    contacto_apoio = serializers.EmailField(max_length=254)
    classificacao_etaria = serializers.ChoiceField(choices=[valor for valor, _ in CLASSIFICACOES_ETARIAS])
    preco_cent = serializers.IntegerField(min_value=0, required=False, default=0)
    icone = serializers.FileField()


class RevisaoSerializer(serializers.Serializer):
    ACOES = ("aprovar", "rejeitar", "confirmar_registo")

    decisao = serializers.ChoiceField(choices=ACOES)
    motivo = serializers.CharField(max_length=2000, required=False, allow_blank=True, default="")
