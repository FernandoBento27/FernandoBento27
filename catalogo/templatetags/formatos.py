"""Formatos portugueses: kwanzas com vírgula decimal, tamanhos de ficheiro e versões do Android."""

from django import template

register = template.Library()

ESPACO = "\u00a0"

# Níveis de API do Android, pela tabela de versões da documentação oficial do Android.
ANDROID_POR_API = {
    21: "5.0", 22: "5.1", 23: "6.0", 24: "7.0", 25: "7.1", 26: "8.0", 27: "8.1", 28: "9",
    29: "10", 30: "11", 31: "12", 32: "12L", 33: "13", 34: "14", 35: "15", 36: "16",
}


def _milhares(numero):
    return f"{numero:,}".replace(",", ESPACO)


@register.filter
def kwanzas(centimos):
    """Converte cêntimos em texto: 500000 vira '5 000,00 Kz'."""
    kz, cent = divmod(int(centimos), 100)
    return f"{_milhares(kz)},{cent:02d}{ESPACO}Kz"


@register.filter
def tamanho_ficheiro(bytes_):
    if bytes_ is None:
        return ""
    if bytes_ < 1024 * 1024:
        return f"{max(1, round(bytes_ / 1024))}{ESPACO}KB"
    return f"{bytes_ / (1024 * 1024):.1f}".replace(".", ",") + f"{ESPACO}MB"


@register.filter
def android_minimo(sdk):
    if sdk is None:
        return "Não indicado"
    nome = ANDROID_POR_API.get(sdk)
    if nome is None:
        return f"API {sdk} ou superior"
    return f"Android {nome} (API {sdk}) ou superior"
