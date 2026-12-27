from auditoria.models import RegistoAuditoria


def registar(accao, actor=None, objecto="", dados=None, origem=""):
    autenticado = actor is not None and actor.is_authenticated
    return RegistoAuditoria.objects.create(
        accao=accao,
        actor_id=actor.pk if autenticado else None,
        actor_email=actor.email if autenticado else "",
        objecto=objecto,
        dados=dados or {},
        origem=origem,
    )
