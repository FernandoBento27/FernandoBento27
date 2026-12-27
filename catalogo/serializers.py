from rest_framework import serializers

from catalogo.models import MOTIVOS_DENUNCIA
from catalogo.servicos import ESTRELAS_MAXIMAS, ESTRELAS_MINIMAS


class AvaliacaoCriarSerializer(serializers.Serializer):
    estrelas = serializers.IntegerField(
        min_value=ESTRELAS_MINIMAS,
        max_value=ESTRELAS_MAXIMAS,
        error_messages={
            "min_value": "Escolha de 1 a 5 estrelas.",
            "max_value": "Escolha de 1 a 5 estrelas.",
            "required": "Escolha de 1 a 5 estrelas.",
        },
    )
    texto = serializers.CharField(max_length=1000, required=False, allow_blank=True, default="")


class RespostaCriarSerializer(serializers.Serializer):
    texto = serializers.CharField(max_length=1000)


class DenunciaCriarSerializer(serializers.Serializer):
    motivo = serializers.ChoiceField(
        choices=[valor for valor, _ in MOTIVOS_DENUNCIA],
        error_messages={"invalid_choice": "Escolha um motivo da lista."},
    )
    detalhe = serializers.CharField(max_length=1000, required=False, allow_blank=True, default="")
