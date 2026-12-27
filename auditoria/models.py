from django.db import models


class RegistoAuditoria(models.Model):
    """Registo de acções. Só se acrescenta: a base de dados recusa UPDATE e DELETE.

    O actor fica guardado como número e email, sem chave externa, para que um
    registo sobreviva ao apagamento da conta que o gerou.
    """

    criado_em = models.DateTimeField(auto_now_add=True, db_index=True)
    accao = models.CharField(max_length=60, db_index=True)
    actor_id = models.BigIntegerField(null=True, blank=True)
    actor_email = models.EmailField(blank=True)
    objecto = models.CharField(max_length=120, blank=True)
    dados = models.JSONField(default=dict, blank=True)
    origem = models.CharField(max_length=45, blank=True)

    class Meta:
        verbose_name = "registo de auditoria"
        verbose_name_plural = "registos de auditoria"
        ordering = ["-criado_em", "-id"]

    def __str__(self):
        return f"{self.criado_em:%d/%m/%Y %H:%M} {self.accao}"

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise RuntimeError("RegistoAuditoria é só de acréscimo: não pode ser alterado.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise RuntimeError("RegistoAuditoria é só de acréscimo: não pode ser apagado.")
