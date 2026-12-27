from celery import shared_task


@shared_task(name="publicacao.analisar_versao")
def analisar_versao(versao_id):
    from publicacao.analise import executar_analise

    executar_analise(versao_id)
