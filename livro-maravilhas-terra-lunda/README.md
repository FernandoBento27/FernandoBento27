# As Maravilhas da Terra Lunda: contos, lendas e fábulas do povo Cokwe

Projecto editorial de um livro infantil para colorir, em português e Cokwe, para crianças dos 5 aos 10 anos. Formato A5 vertical, 50 páginas.

Estado: as etapas 1 a 7 foram executadas. A revisão humana (falante Cokwe, investigador, revisor editorial e ilustrador) está pendente, e nenhuma palavra em Cokwe está validada. Ver o relatório de controlo de qualidade antes de qualquer impressão para venda.

## Onde está cada coisa

- 01-planeamento/01-plano-producao.md: plano de produção e fundamentação cultural, com fontes e estado de cada afirmação.
- 01-planeamento/02-ficha-tecnica-editorial.md: ficha técnica, categorias das histórias e pendências.
- 02-textos/01-historias.md: as 20 histórias, com mensagem, pergunta e campo Cokwe. Texto editável.
- 02-textos/02-glossario-portugues-cokwe.md: glossário português–Cokwe, por validar.
- 03-ilustracoes/png/: 20 ilustrações para colorir e 4 imagens de actividades (1 bit, 1748 × 2480 px). O script gerar_ilustracoes.py recria-as.
- 04-capa/: capa frontal, contracapa e o script gerar_capa.py.
- 05-paginacao/construir_livro.py: monta o PDF A5 e o DOCX a partir dos textos e das imagens.
- 06-exportacao/AS-MARAVILHAS-DA-TERRA-LUNDA_miolo-A5.pdf: miolo com 50 páginas, fontes incorporadas.
- 06-exportacao/AS-MARAVILHAS-DA-TERRA-LUNDA_editavel.docx: versão editável com as mesmas 50 páginas.
- 07-producao/01-guia-impressao-acabamento.md: guia de papel, cortes, cor e acabamento. Inclui a decisão sobre o número de páginas.
- 07-producao/controlo_qualidade.py e relatorio-controlo-qualidade.md: verificações automáticas e resultado.

## Refazer os ficheiros

Executar, por esta ordem, a partir da pasta do projecto:

    python3 03-ilustracoes/gerar_ilustracoes.py
    python3 04-capa/gerar_capa.py
    python3 05-paginacao/construir_livro.py
    python3 07-producao/controlo_qualidade.py

Requer Python 3, Pillow, reportlab, python-docx e as fontes DejaVu.
