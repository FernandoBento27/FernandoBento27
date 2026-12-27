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
