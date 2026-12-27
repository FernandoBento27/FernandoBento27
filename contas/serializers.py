from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as ErroDjango
from rest_framework import serializers

from contas.models import PerfilProgramador, Utilizador, validar_iban_angolano
from contas.perfis import PAPEIS_INTERNOS


class RegistoSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    palavra_passe = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)
    telefone = serializers.CharField(max_length=20, required=False, allow_blank=True, default="")

    def validate_email(self, valor):
        valor = valor.strip().lower()
        if Utilizador.objects.filter(email=valor).exists():
            raise serializers.ValidationError("Já existe uma conta com este email.")
        return valor

    def validate(self, dados):
        candidato = Utilizador(email=dados["email"])
        try:
            validate_password(dados["palavra_passe"], candidato)
        except ErroDjango as erro:
            raise serializers.ValidationError({"palavra_passe": list(erro.messages)})
        return dados

    def create(self, dados):
        return Utilizador.objects.create_user(
            dados["email"], dados["palavra_passe"], telefone=dados.get("telefone", "")
        )


class EntrarSerializer(serializers.Serializer):
    email = serializers.EmailField(max_length=254)
    palavra_passe = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)


class CodigoSerializer(serializers.Serializer):
    codigo = serializers.CharField(min_length=6, max_length=8)


class PapelSerializer(serializers.Serializer):
    papel_interno = serializers.ChoiceField(choices=["", *PAPEIS_INTERNOS], allow_blank=True)


class UtilizadorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Utilizador
        fields = ("id", "email", "telefone", "papel_interno", "is_active", "criado_em")
        read_only_fields = fields


class PerfilProgramadorCriarSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerfilProgramador
        fields = ("tipo", "nome", "nif", "iban")
        extra_kwargs = {"iban": {"required": False, "allow_blank": True}}

    def validate_iban(self, valor):
        valor = valor.replace(" ", "").upper()
        if valor:
            try:
                validar_iban_angolano(valor)
            except ErroDjango as erro:
                raise serializers.ValidationError(list(erro.messages))
        return valor


class PerfilProgramadorSerializer(serializers.ModelSerializer):
    class Meta:
        model = PerfilProgramador
        fields = ("id", "tipo", "nome", "nif", "tem_apps_pagas", "criado_em")
        read_only_fields = fields


class PerfilProgramadorBancarioSerializer(PerfilProgramadorSerializer):
    class Meta(PerfilProgramadorSerializer.Meta):
        fields = PerfilProgramadorSerializer.Meta.fields + ("iban",)
        read_only_fields = fields
