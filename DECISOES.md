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
