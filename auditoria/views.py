from rest_framework.response import Response
from rest_framework.views import APIView

from auditoria.models import RegistoAuditoria
from auditoria.serializers import RegistoAuditoriaSerializer
from contas.permissoes import DoisFactoresNecessarios, pode

LIMITE_LISTAGEM = 200


class AuditoriaView(APIView):
    permission_classes = [pode("ver_auditoria"), DoisFactoresNecessarios]

    def get(self, request):
        registos = RegistoAuditoria.objects.all()
        accao = request.query_params.get("accao")
        if accao:
            registos = registos.filter(accao=accao)
        serializer = RegistoAuditoriaSerializer(registos[:LIMITE_LISTAGEM], many=True)
        return Response(serializer.data)
