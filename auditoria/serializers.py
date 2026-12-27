from rest_framework import serializers

from auditoria.models import RegistoAuditoria


class RegistoAuditoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = RegistoAuditoria
        fields = ("id", "criado_em", "accao", "actor_id", "actor_email", "objecto", "dados", "origem")
        read_only_fields = fields
