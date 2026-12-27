# AngoApps: especificação da fase 1

Data: 27/12/2026. Estado: pendente de aprovação. Esta fase não tem código. Os factos foram pesquisados nesta data. Quando não consegui ler a fonte oficial, o documento diz isso e indica quem pode confirmar o dado.

## Âmbito da primeira versão

A primeira versão inclui o portal público, o portal do programador, o painel de administração e revisão, a app Android da loja, apps gratuitas, apps pagas com compra única e dois tipos de produto: APK Android e aplicação web.

Ficam para depois os programas para Windows, as subscrições, as compras dentro das apps, a publicidade, as actualizações parciais e os ficheiros AAB. A loja não instala apps no iPhone. Nesses aparelhos, o portal mostra apenas as aplicações web.

## Factos verificados e o que mudou

A tabela compara cada afirmação do prompt com o que as fontes dizem. Confirmado quer dizer que a fonte o diz. Diverge quer dizer que a fonte diz outra coisa. Não confirmado quer dizer que não encontrei fonte que o diga.

| Tema | O que diz o prompt | O que encontrei | Estado |
|---|---|---|---|
| Início da verificação Google | Todos os países a partir de Janeiro de 2027 | Fase inicial a 30/09/2026. Expansão mundial "em 2027". Não encontrei mês oficial. | Diverge |
| Países da fase inicial | Sete distribuidores, Angola não citada | Blogue oficial: "sete lojas", com Brasil, Indonésia, Singapura e Tailândia. A página de ajuda da consola lista só os três últimos. Angola não aparece. | Diverge |
| Nomes dos distribuidores | Google Play, Galaxy Store, Honor, Oppo, Xiaomi, Transsion e Vivo | As fontes não dão os nomes | Não confirmado |
| Conta de distribuição limitada | 50 aparelhos, sem venda ao público | Resumo da pesquisa: 20 aparelhos, sem documento de identificação. A conta completa tem taxa única de 25 dólares. | Diverge |
| Android Developer ID Status API | Estudar a API | Documentada pela Google. Recebe o nome do pacote e, se o pedido o incluir, a impressão digital do certificado. Responde REGISTERED ou NOT_REGISTERED. | Confirmado |
| Taxa normal de IVA | 14 % | Taxa geral de 14 %, artigo 19.º, n.º 1, alínea a), do Código do IVA, segundo a LookupTax | Confirmado |
| Limiar de exclusão | Menos de 25 milhões de Kz por ano | Notícia com base em esclarecimentos da AGT: igual ou inferior a 25 milhões, no ano anterior. Outra fonte cita 350 milhões para o regime geral, sem explicar a diferença. | Diverge |
| IVA em plataformas | A plataforma liquida o IVA das vendas feitas por ela | Não encontrei a regra. A EY (2023) diz que Angola não tem regime especial para marketplaces. Uma nota da CMS prevê responsabilidade solidária de intermediários registados em IVA, sem data confirmada. | Não confirmado |
| Facturação electrónica | Regimes geral e simplificado a 1 de Janeiro de 2027 | Decreto Presidencial n.º 71/25. Grandes contribuintes e fornecedores do Estado desde 2026. Regimes geral e simplificado a 1 de Janeiro de 2027. Software validado pela AGT e comunicação em tempo real. | Confirmado |
| Pagamento no GPO | Por número de telemóvel ou código QR, com Multicaixa Express | A página do GPO no site da Multicaixa, lida por excertos de pesquisa, descreve as duas formas | Confirmado |
| Adesão e integração | Adesão por banco. iFrame mais simples. API com certificação e inspecção | A FAQ do Access Bank confirma os três pontos | Confirmado |
| Âmbito do GPO | Pagamentos de apps pagas | A FAQ do Access Bank descreve o GPO sobretudo para cartões internacionais. A página da Multicaixa fala em MCX Express. | Diverge na descrição |
| Lei n.º 22/11 | Dados pessoais, fiscalizada pela APD | Lei de 17 de Junho de 2011. Texto consolidado não verificado. | Confirmado na data |
| Lei n.º 23/11 | Serviços da sociedade da informação | Lei de 20 de Junho de 2011, com o título Lei das Comunicações Electrónicas e dos Serviços da Sociedade da Informação | Confirmado. O prompt omite as comunicações electrónicas |
| Dinheiro de terceiros | Perguntar ao banco e ao BNA | A Lei n.º 40/20 e o Aviso n.º 2/22 regulam a prestação de serviços de pagamento. O Aviso n.º 1/26 restringe a adquirência de TPA a instituições autorizadas. Não li os textos integrais e não encontrei regra sobre repartição de pagamentos. | Em aberto |

Dois factos alteram o desenho antes de alterarem o código. A verificação da Google decide se o tipo APK pode ser distribuído ao público em Angola, e o passo 9 da análise existe por causa dela. A facturação electrónica obriga o módulo de facturação a usar software validado pela AGT, por isso esse módulo tem requisitos próprios.

A regra de IVA sobre vendas feitas através de uma plataforma continua por confirmar. Se a loja tiver de liquidar IVA sobre o preço das vendas dos programadores, o livro de movimentos muda.

### Fontes

- Blogue oficial Android sobre a verificação de programadores: https://android-developers.googleblog.com/2026/06/android-developer-verification.html (resumo da pesquisa; o domínio não respondeu ao acesso directo)
- Ajuda da consola Android: https://support.google.com/android-developer-console/answer/16561738?hl=en (idem)
- Documentação da API de estado do registo: https://developer.android.com/developer-verification/guides/check-registration-status (resumo da pesquisa)
- Diário Económico, 08/12/2026, sobre a facturação electrónica: https://www.diarioeconomico.co.mz/2026/12/08/mundo/angola/angola-facturacao-electronica-torna-se-obrigatoria-para-todas-as-empresas-a-partir-de-janeiro/
- Nota da PLMJ sobre a facturação electrónica: https://www.plmj.com/xms/files/03_Novidades_legislativas/2026/NI_Facturacao_Electronica_Angola.pdf
- LookupTax, correcção sobre a facturação electrónica: https://www.lookuptax.com/tax-changes/angola/einvoicing-phase-2-2027-correction
- LookupTax, guia de IVA de Angola: https://www.lookuptax.com/docs/pt/guia-fiscal/iva-angola (apareceu nos resultados; não foi aberto)
- Afrotools, guia de declaração de IVA de 2026, que cita o artigo 60.º: https://afrotools.com/blog/angola-vat-filing-guide-2026/
- EY, guia de IVA de 2023: https://www.ey.com/content/dam/ey-unified-site/ey-com/en-am/documents/ey-vat-gst-and-sales-tax-guide-07-mar-2023.pdf
- CMS, alterações ao Código do IVA: https://cms.law/en/prt/publication/angola-changes-to-the-value-added-tax-code
- Access Bank Angola, perguntas frequentes sobre o GPO: https://angola.accessbankplc.com/access/media/documentos/Perguntas-Frequentes.pdf
- Multicaixa, Gateway de Pagamentos Online: https://multicaixa.ao/pt/oferta/canais/comerciantes/gateway-de-pagamentos-online/
- Lei n.º 22/11: https://lex.ao/docs/assembleia-nacional/2011/lei-n-o-22-11-de-17-de-junho/
- Lei n.º 23/11: https://lex.ao/docs/assembleia-nacional/2011/lei-n-o-23-11-de-20-de-junho/
- Lei n.º 40/20: https://lex.ao/docs/assembleia-nacional/2020/lei-n-o-40-20-de-16-de-dezembro/
- Aviso n.º 2/22 do BNA: https://lex.ao/docs/banco-nacional-de-angola/2022/aviso-n-o-2-22-de-02-de-fevereiro/
- Aviso n.º 1/26 do BNA: https://lex.ao/docs/banco-nacional-de-angola/2026/aviso-n-o-1-26-de-28-de-janeiro/

## Requisitos funcionais

Cada requisito pode ser testado. A numeração segue os perfis e os módulos.

### Visitante e utilizador

- RF-01: pesquisa por nome, categoria e programador, sem conta.
- RF-02: página de cada app com preço, tamanho do download, versão mínima do Android, permissões, programador verificado, capturas de ecrã e avaliações.
- RF-03: registo com email e palavra-passe. O telefone é opcional.
- RF-04: compra de apps pagas e instalação de apps gratuitas.
- RF-05: o tamanho do download aparece antes de qualquer transferência.
- RF-06: só quem instalou a app a pode avaliar. Cada utilizador avalia cada app uma vez.
- RF-07: pedido de reembolso até 48 horas após a compra.
- RF-08: denúncia de uma app, com motivo escolhido de uma lista.
- RF-09: exportação e apagamento da conta. Ficam apenas os registos que a lei fiscal obrigue a manter.

### Programador

- RF-10: perfil individual ou de empresa, com NIF.
- RF-11: submissão de app com APK ou aplicação web, ícone, capturas, descrição, categoria, classificação etária, política de privacidade, contacto de apoio e preço.
- RF-12: submissão de nova versão. Cada versão percorre os estados da secção de publicação.
- RF-13: consulta do resultado de cada análise e do motivo de cada rejeição.
- RF-14: uma única resposta a cada avaliação.
- RF-15: consulta de vendas, reembolsos, saldo pendente e saldo disponível. Não vê dados de outros programadores.
- RF-16: apps pagas exigem BI ou documento da empresa, NIF e IBAN em nome do titular.
- RF-17: a mudança de IBAN exige nova autenticação, aviso por email e espera de 72 horas.
- RF-18: autenticação de dois factores para programadores com apps pagas.

### Revisor

- RF-19: aprova ou rejeita versões. A rejeição tem sempre motivo escrito.
- RF-20: as permissões sensíveis aparecem assinaladas: SMS, chamadas, acessibilidade, administração do aparelho e instalação de pacotes.
- RF-21: não tem acesso a dados bancários.

### Gestor financeiro

- RF-22: confirma pagamentos por transferência, trata reembolsos e os pagamentos aos programadores.
- RF-23: não pode aprovar apps.

### Administrador

- RF-24: gere utilizadores, perfis, categorias, comissão por programador e por data, e configurações.
- RF-25: cada alteração de permissões, comissão e configuração fica no registo de auditoria.

### App Android da loja

- RF-26: o catálogo já consultado mostra-se sem ligação.
- RF-27: os downloads interrompidos retomam com pedidos HTTP Range.
- RF-28: opção "descarregar só por Wi-Fi", activa por defeito para actualizações.
- RF-29: antes de instalar, compara o SHA-256 e o certificado com os dados do servidor.
- RF-30: pede a permissão de instalar apps desta fonte e explica porquê antes de abrir as definições.
- RF-31: apaga o APK depois da instalação.
- RF-32: avisa de actualizações. Actualiza sem nova confirmação só onde o Android o permitir.
- RF-33: actualiza-se a si própria com as mesmas verificações.
- RF-34: confirma a licença no aparelho e aceita o token sem ligação até ele expirar.

### Pagamentos e licenças

- RF-35: interface PaymentProvider com criar pagamento, consultar estado, validar notificação e reembolsar.
- RF-36: implementações pela ordem SimulatedProvider, BankTransferProvider e GpoProvider. O SimulatedProvider fica bloqueado em produção. O GpoProvider fica por implementar até haver contrato e documentação do banco.
- RF-37: o preço é calculado no servidor.
- RF-38: a licença só é criada com pagamento confirmado.
- RF-39: cada notificação é validada, confirmada junto do fornecedor e processada uma única vez.
- RF-40: um processo periódico compara os pagamentos pendentes com o estado no fornecedor.
- RF-41: a licença é um token assinado com Ed25519, com app, conta, aparelho e validade de 30 dias. Cada compra vale até 5 aparelhos.
- RF-42: para aplicações web, uma API de validação com chave própria por app.

## Requisitos não funcionais

- RNF-01: o portal funciona num ecrã de 360 píxeis e em telemóveis de gama baixa.
- RNF-02: contraste mínimo WCAG AA.
- RNF-03: imagens em WebP com carregamento tardio. A página inicial pesa no máximo 300 KB na primeira visita.
- RNF-04: as mensagens de erro dizem o que aconteceu e o que fazer a seguir.
- RNF-05: valores guardados em cêntimos e mostrados como "5 000,00 Kz". Fuso horário Africa/Luanda. Datas no formato dia/mês/ano.
- RNF-06: limites de pedidos no login, no pagamento e na submissão de apps.
- RNF-07: segredos fora do repositório.
- RNF-08: cópias de segurança diárias e cifradas, com restauro testado antes da produção.
- RNF-09: HTTPS no Nginx.
- RNF-10: testes automáticos para pagamentos, permissões, assinaturas e licenças. Sem eles, a fase não fica concluída.
- RNF-11: a interface está em português de Angola.

## Perfis e permissões

- Visitante: navega e pesquisa sem conta.
- Utilizador: compra, instala, avalia, pede reembolso e denuncia.
- Programador: publica, define preços, consulta vendas e saldo. Só vê os seus dados.
- Revisor: aprova ou rejeita versões. Não tem acesso a dados bancários.
- Gestor financeiro: trata de reembolsos e pagamentos aos programadores. Não aprova apps.
- Administrador: gere utilizadores, categorias, comissão e configurações.

A equipa interna e os programadores com apps pagas usam autenticação de dois factores. Os testes de permissões cobrem todos os perfis e verificam que um programador não lê vendas, ficheiros ou documentos de outro.

## Modelo de dados

O modelo tem as 21 entidades pedidas no prompt e três acrescentadas. LinhaLancamento existe porque um lançamento de partidas dobradas tem pelo menos duas linhas. ConfiguracaoComissao guarda o histórico de comissões por programador e data. Encomenda guarda as taxas em vigor no momento da venda.

Convenções: valores monetários em inteiros, em cêntimos. Taxas em pontos base, em que 1 500 significa 15,00 %. Identificadores UUID. A base de dados guarda datas em UTC, e a apresentação usa Africa/Luanda. Lançamentos e registos de auditoria não são editados nem apagados.

### Contas e perfis

- Utilizador: email, palavra-passe em hash, telefone opcional, papéis, estado da conta e dados de dois factores.
- PerfilProgramador: tipo (individual ou empresa), nome, NIF, morada, estado de verificação e IBAN verificado.
- DocumentoVerificacao: tipo (BI ou documento da empresa), ficheiro cifrado no armazenamento privado, revisor, datas e estado.
- Aparelho: identificador anónimo, modelo, versão do Android e última actividade.
- RegistoAuditoria: quem, o quê, quando, objecto, endereço de origem e resultado. Só se acrescenta.

### Catálogo e publicação

- Categoria: nome, ordem e estado.
- App: tipo (APK ou aplicação web), nome do pacote ou endereço da aplicação, programador, categoria, descrição, política de privacidade, contacto de apoio, classificação etária e estado de registo na Google.
- VersaoApp: número de versão, versionCode, SDK mínimo, SHA-256 do ficheiro, impressão digital do certificado, permissões, tamanho, estado e caminho no armazenamento privado.
- ResultadoAnalise: versão, verificação, resultado, detalhe técnico e data.
- Revisao: versão, revisor, decisão, motivo escrito e data.
- CapturaEcra: app, ficheiro WebP e ordem.
- Preco: app, valor em cêntimos, válido de e válido até.
- Avaliacao: app, utilizador, classificação, texto, resposta única do programador e estado de moderação.
- Denuncia: app, utilizador, motivo, texto, estado e decisão.

### Compra e pagamento

- Encomenda: utilizador, app, valor sem IVA, IVA, comissão, total, taxas em vigor (IVA, comissão e taxa do gateway) e estado.
- Pagamento: encomenda, fornecedor, referência do fornecedor, valor, estado e datas de criação e confirmação.
- NotificacaoPagamento: fornecedor, identificador do evento, conteúdo recebido, chave de idempotência e estado de processamento.
- Reembolso: encomenda, pedido, motivo, estado e prazo de 48 horas.

### Licenças

- Licenca: utilizador, app, encomenda de origem, estado, data de emissão e data de revogação.
- AparelhoLicenciado: licença, aparelho e data de activação. Garante o limite de 5 aparelhos.

### Contabilidade

- ContaLivro: código, nome, tipo (activo, passivo, receita ou despesa) e moeda KZ.
- Lancamento: data, descrição, origem (encomenda, reembolso ou pagamento) e, se for uma correcção, o lançamento que reverte. Só se acrescenta.
- LinhaLancamento: lançamento, conta, débito ou crédito em cêntimos.
- ConfiguracaoComissao: programador ou padrão da loja, taxa em pontos base, válida de e válida até.
- PagamentoProgramador: programador, período semanal, valor pago, IBAN, estado e referência bancária.

## Arquitectura

O servidor é um projecto Django com Celery para as tarefas assíncronas. Os portais usam templates com HTMX e Tailwind, e a API usa DRF. O diagrama mostra os componentes e as fronteiras de rede.

```mermaid
flowchart LR
  subgraph Clientes
    NAV["Navegador: visitante, utilizador, programador, revisor"]
    APP["App Android da loja"]
  end
  NGX["Nginx com HTTPS"]
  subgraph Servidor["Servidor principal"]
    DJ["Django, DRF e portais HTMX"]
    CEL["Celery: tarefas normais e pagamentos"]
    PG[("PostgreSQL")]
    RED[("Redis de tarefas")]
  end
  subgraph Analise["Rede isolada de análise"]
    WRK["Worker de análise"]
    CLAM["ClamAV com espelho interno de assinaturas"]
    MOBSF["MobSF, análise estática"]
    AAPT["apksigner e aapt2"]
    REDA[("Redis da análise")]
  end
  S3PRIV[("Armazenamento privado: APK, documentos cifrados e resultados")]
  S3PUB[("Armazenamento público: ícones e capturas WebP")]
  PP["PaymentProvider"]
  SIM["SimulatedProvider, só fora de produção"]
  BT["BankTransferProvider"]
  GPO["GpoProvider, por implementar"]

  NAV --> NGX
  APP --> NGX
  NGX --> DJ
  DJ --> PG
  DJ --> RED
  RED --> CEL
  CEL --> PG
  DJ --> S3PRIV
  DJ --> S3PUB
  DJ --> REDA
  REDA --> WRK
  WRK --> CLAM
  WRK --> MOBSF
  WRK --> AAPT
  WRK -->|"resultado no armazenamento privado"| S3PRIV
  CEL --> PP
  PP --> SIM
  PP --> BT
  PP --> GPO
```

O worker de análise tem três limites. Não acede à base de dados. Não acede à rede interna. As assinaturas do ClamAV chegam por um espelho interno, por isso o worker não precisa de ligação directa à internet. Recebe o APK por uma ligação assinada de curta duração e escreve o resultado no armazenamento privado. Nunca executa o APK.

O Redis tem duas instâncias, uma para tarefas normais e outra para a fila de análise. Uma fila cheia de análises não atrasa, assim, os pagamentos.

O armazenamento tem dois espaços. O público guarda ícones e capturas. O privado guarda APK submetidos, documentos cifrados e resultados de análise. Um APK só sai do espaço privado depois de aprovado, e sai por ligação assinada.

Os processos periódicos, como a conciliação de pagamentos, a libertação de saldos ao fim de 7 dias e os pagamentos semanais, correm com Celery Beat. A produção usa Docker Compose, Nginx com HTTPS e cópias de segurança diárias cifradas.

### Estados de uma versão

```mermaid
stateDiagram-v2
  [*] --> Rascunho
  Rascunho --> AnaliseAutomatica: submeter
  AnaliseAutomatica --> Rejeitada: falha numa verificação
  AnaliseAutomatica --> RevisaoHumana: todas as verificações passam
  RevisaoHumana --> Rejeitada: revisor rejeita, com motivo escrito
  RevisaoHumana --> Aprovada: revisor aprova
  Aprovada --> Publicada: publicar
  Publicada --> Suspensa: denúncia confirmada ou decisão da administração
  Suspensa --> Publicada: decisão de reposição
  Rejeitada --> [*]
```

Uma rejeição fecha a versão. O programador submete outra versão, com versionCode superior ao último publicado.

## Fluxos principais

### Publicação de uma versão

A análise automática corre por esta ordem. A falha em qualquer passo rejeita a versão, com o motivo registado. O passo 9 é obrigatório desde a resposta à pergunta 5: um pacote que não esteja registado na Google rejeita a versão.

1. Confirmar o tipo real do ficheiro e o limite de 200 MB, configurável. Falha: rejeição automática.
2. Validar a assinatura com apksigner. Extrair nome do pacote, versão, SDK e permissões com aapt2. Falha: rejeição automática.
3. Calcular o SHA-256 do ficheiro e guardar a impressão digital do certificado.
4. Recusar actualizações assinadas com outro certificado, salvo rotação de chave válida. A regra de rotação precisa de validação técnica na fase 3.
5. Recusar um nome de pacote que já pertença a outro programador.
6. Recusar um versionCode igual ou inferior ao publicado.
7. Procurar malware com ClamAV e fazer análise estática com MobSF. O VirusTotal fica desligado até haver plano comercial confirmado.
8. Assinalar ao revisor as permissões sensíveis.
9. Consultar a Android Developer ID Status API com o nome do pacote e a impressão digital. Se a resposta for REGISTERED, o estado fica verificado. Se for NOT_REGISTERED, a versão é rejeitada, com o motivo registado. O programador submete nova versão depois de o registo estar activo.

Não confirmei se a loja pode usar a API sem condições adicionais. Se não puder, a verificação passa a ser manual: o revisor confirma a prova de registo, e a versão só avança com essa confirmação.

### Compra e licença

1. O utilizador pede a compra. O servidor calcula o preço, grava as taxas em vigor e cria a encomenda.
2. O PaymentProvider cria o pagamento junto do fornecedor. Na transferência, o utilizador envia o comprovativo.
3. Cada notificação do fornecedor é validada, confirmada junto do fornecedor e processada uma única vez, com chave de idempotência.
4. Com o pagamento confirmado, criam-se a licença e os lançamentos.
5. Um processo periódico compara os pagamentos pendentes com o fornecedor.

Na transferência, o gestor financeiro confirma só depois de ver o valor na conta.

### Actualização na app Android

1. A app consulta o catálogo e compara as versões instaladas com as publicadas.
2. Antes de descarregar, mostra o tamanho. Nas actualizações, espera por Wi-Fi se a opção estiver activa.
3. O download retoma com HTTP Range se foi interrompido.
4. Antes de instalar, compara o SHA-256 e o certificado com os dados do servidor. Se algum não coincidir, apaga o ficheiro e não instala.
5. Entrega o APK ao PackageInstaller e apaga o ficheiro depois da instalação.

## Pagamentos, comissão e saldo

A comissão inicial é de 15 % sobre o valor sem IVA. Fica configurável por programador e por data, e cada venda guarda as taxas em vigor no momento. A taxa do gateway sai da comissão da loja.

O valor sem IVA arredonda-se ao cêntimo. A comissão arredonda-se ao cêntimo mais próximo, com meio cêntimo para cima. O IVA é a diferença entre o preço e o valor sem IVA, para que a soma feche.

Exemplo de teste, para uma app de 5 000,00 Kz com IVA de 14 % incluído:

| Parcela | Cálculo em cêntimos | Valor |
|---|---|---|
| Preço pago | 500 000 | 5 000,00 Kz |
| Valor sem IVA | 500 000 dividido por 1,14, arredondado: 438 596 | 4 385,96 Kz |
| IVA | 500 000 menos 438 596: 61 404 | 614,04 Kz |
| Comissão da loja | 15 % de 438 596 é 65 789,4, arredondado: 65 789 | 657,89 Kz |
| Saldo do programador | 438 596 menos 65 789: 372 807 | 3 728,07 Kz |

As três últimas parcelas somam 5 000,00 Kz. O exemplo não inclui a taxa do gateway, porque não encontrei a tabela de taxas do GPO. A fase 6 acrescenta esse caso quando houver o valor.

O IVA do exemplo, 614,04 Kz, é a diferença entre o preço e o valor sem IVA. Calculado directamente a 14 % do valor sem IVA, dá 614,03 Kz. A diferença de um cêntimo depende da regra de arredondamento que a lei fiscal aplica, e o contabilista tem de a confirmar.

Caso de teste com IVA zero: a comissão é 750,00 Kz e o programador recebe 4 250,00 Kz.

Cada venda fica pendente durante 7 dias e depois passa a disponível. Os pagamentos aos programadores são semanais, a partir de 10 000,00 Kz, por transferência para o IBAN verificado. A mudança de IBAN exige nova autenticação, aviso por email e 72 horas de espera.

O utilizador pode pedir reembolso até 48 horas após a compra. O reembolso revoga a licença e cria lançamentos inversos. O prompt não trata o caso em que o programador já recebeu o valor. Proponho que o saldo fique negativo e seja descontado no pagamento seguinte, sujeito a parecer do contabilista.

O IVA sobre a comissão fica configurável até haver parecer do contabilista.

## Licenças

- O servidor assina o token com Ed25519. A chave privada fica num gestor de segredos, fora do repositório. A app inclui apenas a chave pública.
- O token contém app, conta, aparelho e validade de 30 dias.
- A verificação funciona sem ligação até o token expirar. Uma licença revogada por reembolso só deixa de funcionar no aparelho quando o token expirar ou quando o aparelho renovar. Esta limitação fica documentada e aceite.
- Para aplicações web, a API de validação usa uma chave própria por app. O servidor guarda a chave em hash, e o programador pode rodá-la.
- A documentação diz de forma directa que nenhuma protecção impede toda a cópia ilegal.
- A biblioteca Kotlin de verificação e o exemplo ficam para a fase 6.

## Segurança, privacidade e lei

- Os documentos de identificação ficam cifrados, num espaço privado separado. Cada acesso a documentos e a dados bancários gera um registo. A chave de cifra não fica no mesmo armazenamento.
- A Lei n.º 22/11 regula o tratamento de dados pessoais, e a Agência de Protecção de Dados fiscaliza o seu cumprimento. Os deveres concretos, como notificação, consentimento e transferências para fora de Angola, não foram verificados no texto consolidado. Essa verificação faz parte da pergunta 4.
- A Lei n.º 23/11 regula as comunicações electrónicas e os serviços da sociedade da informação. Os deveres de identificação do prestador e de informação ao utilizador ainda não foram verificados.
- Os termos de uso, o contrato do programador, a política de privacidade, a política de reembolso e as regras de conteúdo ficam como rascunhos, marcados para revisão por advogado angolano.
- Os limites de pedidos aplicam-se ao login, ao pagamento e à submissão de apps.

## Riscos

| Risco | Efeito | Resposta prevista |
|---|---|---|
| A Google inclui Angola em 2027 e a loja ou os programadores não estão registados | APK não instalam em aparelhos certificados | Registo do pacote na Google como condição de publicação, decidido na pergunta 5. Verificação automática na submissão. Ensaio mensal do estado dos programadores. Aplicações web como alternativa. |
| A loja recebe fundos de terceiros sem a licença exigida | Operação ilegal ou obrigada a parar | Parecer do BNA e do banco antes de programar a liquidação. Até lá, só pagamento por transferência com confirmação manual. |
| A plataforma tem de liquidar IVA sobre o preço das vendas | O livro de movimentos e o preço mudam | Lançamentos de IVA separados e configuráveis. Parecer do contabilista. |
| A taxa do GPO é alta, ou o canal não cobre MCX Express para esta loja | O preço mínimo das apps pagas sobe, ou os pagamentos falham | Pedir por escrito a tabela de taxas e as condições antes de publicar preços. |
| Um APK aprovado é substituído por uma versão maliciosa | Dano aos utilizadores | Cada versão passa pela análise. O certificado tem de coincidir. Denúncias e suspensão imediata. |
| Reembolso depois de o programador receber o valor | Saldo negativo | Os 7 dias de saldo pendente limitam o caso. O resto desconta-se no pagamento seguinte. |
| Licença usada sem ligação depois de reembolso | Uso até 30 dias | Validade curta e revalidação. Limitação documentada e aceite. |
| Dados pessoais guardados fora de Angola | Incumprimento da Lei n.º 22/11 | A resposta à pergunta 4 é necessária antes da escolha do fornecedor de armazenamento. |
| Actualização sem confirmação não funciona em todos os aparelhos | Experiência desigual entre aparelhos | Testes em aparelhos reais e documentação do que cada versão do Android permite. |

## Dados em falta

Estes dados não estão nas fontes que consegui ler. Ao lado de cada um, indico quem o pode fornecer.

- Lista oficial e datas da expansão de 2027, e se Angola entra. Fonte: Google. A página oficial não abriu a partir deste ambiente.
- Limite de aparelhos das contas limitadas: 50 no prompt, 20 no resumo da pesquisa. Fonte: Google.
- Nomes dos sete distribuidores da primeira fase. Fonte: Google.
- Custo da conta de distribuição completa, 25 dólares segundo o resumo da pesquisa. Fonte: Google.
- Taxas do GPO para MCX Express e condições de adesão. Fonte: banco adquirente e EMIS.
- Regra de IVA para plataformas e limiar de exclusão: menos de 25 milhões ou igual ou inferior. Uma fonte cita a Lei n.º 14/25 como alteração das regras do regime, e as fontes divergem. Fonte: contabilista e AGT.
- Texto consolidado das Leis n.º 22/11 e n.º 23/11. Fonte: Diário da República ou advogado angolano.
- Enquadramento de fundos de terceiros pela Lei n.º 40/20 e pelo Aviso n.º 2/22. Fonte: BNA e advogado.
- Regras de actualização sem confirmação no Android, por versão. Fonte: documentação oficial do Android, a verificar na fase 5.

## Perguntas em aberto

São as cinco perguntas que mudam a arquitectura, a lei aplicável ou o dinheiro. A quinta foi respondida. Cada uma indica quem responde.

1. Pode o banco repartir o pagamento na origem entre o programador e a loja, ou a loja precisa de licença para receber fundos de terceiros? A resposta muda o fluxo de dinheiro, o livro de movimentos e o momento em que a loja paga. Responde o banco parceiro e o BNA, com base na Lei n.º 40/20 e no Aviso n.º 2/22.
2. Que entidade explora a loja, com que NIF e em que regime de IVA? A loja liquida IVA sobre o preço das vendas ou só sobre a comissão? A resposta muda os lançamentos de IVA, a obrigação de facturação e a escolha do banco. Responde o contabilista e, sobre o regime, a AGT.
3. Que banco adere ao GPO, por iFrame ou por API, e qual é a taxa para pagamentos por MCX Express? A resposta muda a integração, o preço mínimo das apps pagas e a ordem de implementação. Responde o banco e a EMIS.
4. Podem os documentos de identificação e os dados pessoais ficar em armazenamento fora de Angola? A resposta muda o fornecedor de armazenamento e a arquitectura. Responde a APD e um advogado angolano.
5. Respondida em 27/12/2026: sim. A loja só publica APK de pacotes registados na Google. O passo 9 da análise passa a ser condição de publicação, e o tipo APK fica sujeito a bloqueio em Angola se a Google a incluir em 2027, data que ainda não está publicada.

## Como rever esta fase

- Ler o documento e confirmar a tabela de factos contra as fontes listadas.
- Conferir o exemplo de cálculo: 500 000 dividido por 1,14 dá 438 596 cêntimos. O IVA é 61 404, a comissão é 65 789 e o saldo é 372 807. A soma dá 500 000.
- Nesta fase não há código nem testes. Os testes de permissões começam na fase 2, os de publicação na fase 3 e os de pagamentos e licenças na fase 6.
- A fase 2 começa depois da aprovação deste documento.

## Decisões técnicas

As decisões, com o motivo de cada uma, estão em `DECISOES.md`, na raiz do repositório.
