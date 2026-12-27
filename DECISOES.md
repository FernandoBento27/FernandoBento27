# Decisões técnicas

Cada decisão indica o motivo. Quando a escolha vem do prompt, o motivo diz isso.

## Django, DRF, HTMX e Tailwind para os portais

Motivo: escolha indicada no prompt, sem impedimento técnico encontrado. Os portais em HTMX carregam pouco JavaScript, o que ajuda em ligações lentas.

## Monólito modular em vez de microserviços

Motivo: o volume inicial é baixo, e um só projecto simplifica a auditoria das permissões. Só a análise de APK sai do projecto principal, por segurança.

## Valores em cêntimos inteiros e taxas em pontos base

Motivo: evitar erros de arredondamento com vírgula flutuante. Os cêntimos vêm do prompt. Os pontos base são escolha deste projecto.

## Livro de partidas dobradas sem edição nem remoção

Motivo: indicado no prompt. Uma correcção é um lançamento inverso, e assim o histórico fica completo.

## Análise de APK num worker sem rede interna e sem acesso à base de dados

Motivo: o prompt exige isolamento e proíbe executar o APK no servidor principal. O ClamAV recebe assinaturas por um espelho interno, porque precisa de assinaturas actualizadas e o worker não tem ligação directa à internet.

## APK em espaço privado e entrega por ligação assinada

Motivo: um APK só deve sair da loja depois de aprovado. Um endereço público permanente permitiria descarregar versões ainda não revistas.

## Verificação de registo com a Android Developer ID Status API

Motivo: a API existe e responde REGISTERED ou NOT_REGISTERED. Desde a resposta à pergunta 5 da fase 1, só se publicam APK de pacotes registados. Não confirmei se a loja pode usar a API sem condições adicionais. Se não puder, a verificação passa a ser manual: o revisor confirma a prova de registo antes de a versão avançar.

## BankTransferProvider antes do GpoProvider

Motivo: indicado no prompt. O GPO exige contrato e documentação do banco, que ainda não existem. A transferência com confirmação manual funciona sem eles.

## Licenças com Ed25519 e validade de 30 dias

Motivo: indicado no prompt. A chave privada fica num gestor de segredos, e a app recebe apenas a chave pública.

## Facturação num módulo separado

Motivo: indicado no prompt. A facturação electrónica de 1 de Janeiro de 2027 exige software validado pela AGT. Com um módulo próprio, a validação pode ser feita ou refeita sem mexer no resto da loja.

## IVA sobre a comissão configurável

Motivo: o prompt deixa a decisão ao contabilista. Até haver parecer, o valor fica em configuração e não no código.

## Uma conta tem um só perfil efectivo

Motivo: escolha deste projecto. Um programador não pode ter papel interno, para que quem revê uma app não seja também quem a publica. Uma conta interna também não compra, pela mesma razão de separação de funções. As regras estão em `contas/perfis.py` e os testes em `contas/tests/testes_perfis.py`.

## Dois factores para a equipa interna e para programadores com apps pagas

Motivo: escolha deste projecto. Estas contas aprovam apps, pagam programadores ou gerem utilizadores, e um acesso indevido causa prejuízo maior. O segundo factor é TOTP, com a biblioteca django-otp, porque é um padrão aberto aceite pelas aplicações de autenticação comuns.

## Auditoria só de acréscimo, com bloqueio na base de dados

Motivo: um registo de auditoria só prova alguma coisa se não puder ser alterado. Uma regra no Django não impede SQL directo, por isso a migração `0002_bloquear_alteracoes` cria um gatilho no PostgreSQL que recusa UPDATE e DELETE. O gatilho não impede TRUNCATE. A fase 7 decide se a conta da aplicação fica sem esse privilégio.

## Actor da auditoria guardado como número e email, sem chave externa

Motivo: um registo tem de sobreviver ao apagamento da conta que o gerou. Por isso o actor é guardado como texto e número, sem ligação a outra tabela.

## Limites de tentativas na cache do Django

Motivo: evita uma tabela extra e funciona com Redis em produção, que é partilhado entre processos. Em desenvolvimento a cache é local ao processo, por isso o limite só vale para um processo. A fase 7 confirma que produção usa Redis.

## Palavra-passe com pelo menos 10 caracteres e validadores do Django

Motivo: escolha deste projecto. Os validadores padrão do Django recusam palavras-passe comuns e palavras-passe iguais ao email.

## Primeiro administrador por comando, sem convite pela API

Motivo: não existe painel de administração nem envio de emails ainda. Um comando de linha de comandos evita uma conta de administrador criada por um pedido público. A palavra-passe vem de `ANGOAPPS_SENHA_ADMIN` ou é pedida no terminal, para não ficar no histórico do shell.

## Registo revela se um email já existe

Motivo: escolha de simplicidade, com um custo conhecido. Quem tenta registar um email consegue saber se a conta existe. O limite de 10 registos por hora e por endereço reduz essa pesquisa, mas não a impede. A alternativa é confirmar por email, o que depende do envio de emails, ainda por fazer.

## Emails de tentativas falhadas na auditoria

Motivo: permitem detectar ataques a uma conta. São dados pessoais, e o prazo de conservação ainda não está definido. Falta decidir esse prazo antes da produção, com o parecer da APD ou do advogado (pergunta 4 da fase 1).

## IBAN validado só pelo formato

Motivo: o formato angolano é AO seguido de 23 dígitos, com 25 caracteres no total. A validação não verifica o dígito de controlo, porque o algoritmo ainda não foi confirmado com o banco. Até essa confirmação, um IBAN com formato certo e dígitos errados passa.

## Worker de análise separado, verificações da loja na aplicação

Motivo: o prompt exige que a análise nunca execute o APK no servidor principal. O worker (`analise/`) corre num processo à parte, com ambiente mínimo, e não importa o Django. Lê o ficheiro com as ferramentas e devolve um relatório em JSON. A aplicação grava o relatório e aplica os passos 4, 5, 6 e 9, que precisam de dados da loja. O isolamento de rede e de base de dados fica para a fase 7, num contentor próprio. Nesta fase não está verificado.

## Falha fechada nas verificações técnicas

Motivo: o prompt diz que a falha de qualquer passo rejeita a versão. Se uma ferramenta estiver em falta, se o ClamAV não tiver base de assinaturas ou se a análise exceder o tempo limite, a versão é rejeitada. Nenhum APK passa por falta de verificação.

## MobSF registado como não executado

Motivo: a integração com o MobSF não está implementada. A versão segue para revisão com o registo explícito de que a análise estática não correu. A alternativa é bloquear toda a versão até a integração existir. Escolha minha, a confirmar.

## Registo na Google por confirmar sem consulta

Motivo: a resposta à pergunta 5 da fase 1 torna o registo condição de publicação. A Android Developer ID Status API não está ligada, porque o endereço e o formato do pedido não foram lidos na documentação oficial, e este ambiente não consegue abrir essas páginas. Sem consulta, o passo 9 fica por confirmar. O revisor confirma a prova de registo, e a aprovação fica bloqueada até essa confirmação.

## Rotação de chave recusada

Motivo: a fase 1 previa validar a rotação de chave nesta fase. Não a validei. Um APK com certificado diferente é recusado, sem excepção. Para aceitar rotação falta testar a linhagem de certificados (SigningCertificateLineage) com um APK rodado.

## Versões aceites contam para o versionCode e para o pacote

Motivo: o passo 6 fala em versão publicada. Comparo com todas as versões que passaram a análise e não foram rejeitadas, incluindo as que estão em revisão. Assim, duas versões com o mesmo código não avançam em paralelo. Interpretação minha, a confirmar.

## Nome de pacote reservado só depois da análise

Motivo: uma versão rejeitada não deve reservar o nome de pacote. Depois de aceite, o pacote fica ligado a essa app, e outra app da loja com o mesmo nome de pacote é recusada, mesmo que seja do mesmo programador.

## aapt2 como ferramenta por omissão, aapt v1 nos testes deste ambiente

Motivo: o prompt e a fase 1 pedem aapt2. Neste ambiente não há aapt2: não existe pacote oficial no Ubuntu, o Maven Central não o publica, e o maven.google.com redireciona para dl.google.com, que o proxy recusa. Os testes correm com o aapt v1 do Ubuntu (`ANGOAPPS_FERRAMENTA_AAPT=aapt`). A saída de `dump badging` tem o mesmo formato nas duas versões, mas o aapt2 não foi testado aqui.

## Base de assinaturas do ClamAV criada para o teste

Motivo: o ClamAV 1.5.5 foi instalado pelo Ubuntu, mas não tem base de assinaturas. O proxy recusa database.clamav.net, por isso o freshclam não descarrega a base. Os testes criam uma base .hdb mínima com a soma MD5 de um APK de teste. Em produção, a base vem do freshclam com acesso a um espelho interno, a definir na fase 7.

## Armazenamento privado local

Motivo: o prompt pede armazenamento compatível com S3 e ligações assinadas. Nesta fase o armazenamento é uma pasta privada, com nomes aleatórios, fora do repositório. As ligações assinadas entram com a app Android (fase 5). A troca por S3 fica para a fase 7.

## Ficheiros recusados ficam guardados

Motivo: a fase 1 não define prazo de conservação. Os APK recusados ficam no armazenamento privado. Falta decidir o prazo antes da produção.

## Classificação etária provisória

Motivo: a fase 1 pede a classificação etária, mas não define a escala. Usei 0, 6, 10, 12, 16 e 18. Escala a confirmar antes da publicação.

## Ícone e capturas com validação mínima

Motivo: o prompt não define dimensões. A validação aceita PNG, JPEG e WebP, até 4096 pixels de lado, e grava tudo em WebP. Os requisitos exactos ficam por definir.

## Fila imediata fora de produção

Motivo: em desenvolvimento e em teste, a tarefa Celery corre de forma imediata, sem Redis. Em produção, a aplicação exige ANGOAPPS_REDIS_URL e um worker Celery ligado a essa fila.

## Visibilidade no catálogo

Motivo: uma app aparece no catálogo quando tem uma versão publicada e nenhuma versão suspensa. A suspensão de uma versão retira a app inteira, porque a versão anterior pode conter o mesmo problema. A regra fica em `publicacao/consultas.py`. A API do catálogo da fase 3 olhava só para a versão publicada, e por isso mostrava apps com outra versão suspensa. Corrigido nesta fase.

## "Programador verificado" lido como registo na Google

Motivo: o RF-02 pede a indicação de programador verificado, mas a verificação de identidade com BI ou documento da empresa ainda não existe. A página mostra "Pacote registado na Google" quando o registo está confirmado. Quando a verificação de identidade existir, a página mostra as duas coisas. Esta leitura é minha e tem de ser confirmada.

## Instalação registada só pelo serviço

Motivo: o RF-06 exige que só quem instalou avalie. A app Android (fase 5) é quem cria o registo de instalação. Até lá, o serviço `registar_instalacao` é o único caminho, e os testes usam-no. Por isso, nenhum utilizador real pode avaliar uma app antes da fase 5.

## Motivos de denúncia provisórios

Motivo: o RF-08 pede um motivo escolhido de uma lista, mas a fase 1 não define a lista. Usei seis motivos: malware, descrição enganosa, conteúdo ilegal ou ofensivo, recolha de dados sem aviso, violação de direitos de autor ou de marca, e outro. A lista fica a confirmar.

## Avaliações sem identidade do autor

Motivo: a lista pública de avaliações mostra estrelas, texto e data. Não mostra quem avaliou, porque o catálogo recolhe só os dados necessários. Falta decidir se o programador vê o autor de cada avaliação.

## Denúncias e avaliações fora da auditoria

Motivo: avaliações e denúncias são conteúdo de utilizadores, não alterações de configuração. Registá-las na auditoria encheria o registo sem ganho para a revisão. A auditoria regista a criação de categorias e a activação das apps pagas.

## Ícones e capturas em pasta pública

Motivo: ícones e capturas são mostrados a qualquer visitante, e os APK não podem ser. Os ícones e as capturas ficam em `ANGOAPPS_ARMAZENAMENTO_PUBLICO`. Os APK continuam em `ANGOAPPS_ARMAZENAMENTO`. Nesta fase a própria aplicação entrega a pasta pública. A fase 7 deve pôr o Nginx a entregá-la.

## Migração 0002 exige tabela de apps vazia

Motivo: a categoria é obrigatória em cada app e não tem valor por omissão. A base de desenvolvimento não tinha apps, e não existe base de produção. Se houver apps antes de a migração correr, a base recusa-a, e as apps precisam de categoria antes.

## Orçamento de 300 KB medido sem compressão

Motivo: o prompt fixa 300 KB na primeira visita à página inicial. Meço o HTML, o CSS e o JavaScript em bytes sem compressão, que é o pior caso. As imagens ficam fora da conta porque têm carregamento tardio. Medido num navegador: 71 040 bytes, contra 307 200 bytes de limite (300 KB em KiB).

## Tailwind e HTMX fixados e reconstruídos com npm

Motivo: o portal precisa de CSS e de HTMX. Fixei o Tailwind CSS 3.4.19 e o HTMX 2.0.11, e os ficheiros gerados ficam no repositório. O Node só é necessário para reconstruir o CSS, com `npm run construir` em `frontend/`. Escolhi o Tailwind 3 porque a configuração num ficheiro é o formato mais estável.

## Paleta com teste de contraste

Motivo: o prompt pede contraste WCAG AA. Um teste lê as cores de `frontend/tailwind.config.js` e calcula o contraste pela fórmula do WCAG 2.x. Um par de texto abaixo de 4,5:1 faz o teste falhar.

## Níveis de API do Android escritos à mão

Motivo: a página mostra a versão mínima do Android a partir do número de API. A tabela dos níveis 21 a 36 foi escrita à mão, a partir das versões do Android que conheço. Não a confirmei online, porque o domínio da documentação do Android não está na lista de acesso do proxy. Confirmar antes da publicação.

## Correcção à fase 3: apps pagas e dois factores

Motivo: a flag `tem_apps_pagas` dizia que passava a verdadeiro na fase 3, mas nenhum código a activava. A exigência de dois factores para programadores de apps pagas (RF-18) não se aplicava. Agora criar uma app com preço acima de zero exige dois factores confirmados e verificados nesta sessão, e activa a flag. A exigência não se desfaz depois.

## Escrita no catálogo pela API nesta fase

Motivo: o portal ainda não tem páginas de entrada nem de registo. Avaliações e denúncias são feitas pela API, com sessão já criada. As páginas de entrada ficam para uma fase posterior, e até lá o utilizador não as tem no portal.
