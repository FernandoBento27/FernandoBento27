from django.conf import settings
from django.db import models

from publicacao.estados import Estado


class TipoApp(models.TextChoices):
    APK = "apk", "APK Android"


CLASSIFICACOES_ETARIAS = [(0, "Para todos"), (6, "Maiores de 6"), (10, "Maiores de 10"),
                          (12, "Maiores de 12"), (16, "Maiores de 16"), (18, "Maiores de 18")]


class RegistoGoogle(models.TextChoices):
    PENDENTE = "pendente", "Por verificar"
    REGISTADO = "registado", "Registado na Google"
    NAO_REGISTADO = "nao_registado", "Não registado na Google"
    POR_CONFIRMAR = "por_confirmar", "A confirmar pelo revisor"
    CONFIRMADO_PELO_REVISOR = "confirmado_pelo_revisor", "Confirmado pelo revisor"


class Categoria(models.Model):
    """Categoria do catálogo. Só o administrador cria ou desactiva categorias."""

    nome = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=60, unique=True)
    ativa = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "categoria"
        verbose_name_plural = "categorias"

    def __str__(self):
        return self.nome


class App(models.Model):
    programador = models.ForeignKey("contas.PerfilProgramador", on_delete=models.PROTECT, related_name="apps")
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="apps")
    tipo = models.CharField(max_length=10, choices=TipoApp.choices, default=TipoApp.APK)
    nome = models.CharField(max_length=80)
    descricao = models.TextField(max_length=4000)
    politica_privacidade = models.URLField(max_length=300)
    contacto_apoio = models.EmailField(max_length=254)
    classificacao_etaria = models.PositiveSmallIntegerField(choices=CLASSIFICACOES_ETARIAS)
    icone = models.CharField(max_length=255, help_text="Chave no armazenamento público, em WebP.")
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em", "-id"]
        verbose_name = "app"
        verbose_name_plural = "apps"

    def __str__(self):
        return self.nome


class CapturaEcra(models.Model):
    app = models.ForeignKey(App, on_delete=models.CASCADE, related_name="capturas")
    ficheiro = models.CharField(max_length=255, help_text="Chave no armazenamento público, em WebP.")
    ordem = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ["ordem", "id"]
        constraints = [models.UniqueConstraint(fields=["app", "ordem"], name="captura_ordem_unica")]


class Preco(models.Model):
    app = models.ForeignKey(App, on_delete=models.CASCADE, related_name="precos")
    valor_cent = models.PositiveIntegerField(help_text="Valor em cêntimos de kwanza. Zero é gratuita.")
    valido_de = models.DateField()
    valido_ate = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-valido_de", "-id"]


class VersaoApp(models.Model):
    app = models.ForeignKey(App, on_delete=models.PROTECT, related_name="versoes")
    estado = models.CharField(max_length=24, choices=Estado.choices, default=Estado.RASCUNHO)
    numero_versao = models.CharField(max_length=40, blank=True)
    version_code = models.PositiveBigIntegerField(null=True, blank=True)
    nome_pacote = models.CharField(max_length=190, blank=True)
    sdk_minimo = models.PositiveSmallIntegerField(null=True, blank=True)
    sha256 = models.CharField(max_length=64, blank=True)
    certificado_sha256 = models.CharField(max_length=64, blank=True)
    permissoes = models.JSONField(default=list, blank=True)
    tamanho = models.PositiveBigIntegerField(null=True, blank=True)
    caminho = models.CharField(max_length=255, blank=True, help_text="Chave no armazenamento privado.")
    registo_google = models.CharField(
        max_length=32, choices=RegistoGoogle.choices, default=RegistoGoogle.PENDENTE
    )
    motivo_rejeicao = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    submetida_em = models.DateTimeField(null=True, blank=True)
    publicada_em = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-criado_em", "-id"]


class ResultadoAnalise(models.Model):
    """Resultado de um passo da análise. O número do passo segue a numeração da fase 1.

    O passo 0 regista uma falha de execução do worker, por exemplo um tempo limite.
    """

    versao = models.ForeignKey(VersaoApp, on_delete=models.CASCADE, related_name="resultados")
    passo = models.PositiveSmallIntegerField()
    verificacao = models.CharField(max_length=40)
    resultado = models.CharField(max_length=20)
    detalhe = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["passo", "id"]


class Revisao(models.Model):
    class Decisao(models.TextChoices):
        APROVADA = "aprovada", "Aprovada"
        REJEITADA = "rejeitada", "Rejeitada"
        REGISTO_CONFIRMADO = "registo_confirmado", "Registo na Google confirmado"

    versao = models.ForeignKey(VersaoApp, on_delete=models.CASCADE, related_name="revisoes")
    revisor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="revisoes")
    decisao = models.CharField(max_length=20, choices=Decisao.choices)
    motivo = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-criado_em", "-id"]
