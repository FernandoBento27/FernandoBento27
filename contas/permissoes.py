from django_otp.plugins.otp_totp.models import TOTPDevice
from rest_framework.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission

from contas.perfis import CAPACIDADES, exige_dois_factores, perfis_de, tem_capacidade


def pode(capacidade):
    """Devolve uma classe de permissão DRF para a capacidade indicada."""
    if capacidade not in CAPACIDADES:
        raise KeyError(f"Capacidade desconhecida: {capacidade!r}.")

    class PodeCapacidade(BasePermission):
        def has_permission(self, request, view):
            return tem_capacidade(perfis_de(request.user), capacidade)

    PodeCapacidade.__name__ = f"Pode_{capacidade}"
    return PodeCapacidade


def sessao_verificada(utilizador):
    verificar = getattr(utilizador, "is_verified", None)
    return bool(verificar and verificar())


class DoisFactoresNecessarios(BasePermission):
    """Exige dois factores configurados e confirmados nesta sessão, quando o perfil o pede."""

    def has_permission(self, request, view):
        utilizador = request.user
        if not exige_dois_factores(utilizador):
            return True
        if not TOTPDevice.objects.filter(user=utilizador, confirmed=True).exists():
            raise PermissionDenied(
                detail="Active a autenticação de dois factores para usar esta área.",
                code="dois_factores_nao_configurados",
            )
        if not sessao_verificada(utilizador):
            raise PermissionDenied(
                detail="Introduza o código de dois factores para continuar.",
                code="dois_factores_por_verificar",
            )
        return True
