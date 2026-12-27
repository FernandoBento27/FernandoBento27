# AngoApps: fase 2, base do projecto

Data: 27/12/2026. Estado: pronta para revisão.

O critério de conclusão do prompt é que os testes de permissões passem para todos os perfis. Os testes passam: 63 testes, sem falhas.

## O que foi feito

O projecto Django usa PostgreSQL, Django REST Framework e django-otp. A configuração lê segredos de variáveis de ambiente, e a identidade da marca fica em `marca.toml`.

Uma conta tem email como identificador, um papel interno opcional e, se for programador, um perfil de programador. Um programador não pode ter papel interno, para que quem revê não reveja as próprias apps.

Os seis perfis e as dezanove capacidades estão numa só tabela, em `contas/perfis.py`. A especificação que os testes verificam está em `contas/tests/testes_perfis.py`.

Os dois factores usam TOTP. São obrigatórios para toda a equipa interna e para programadores com apps pagas. Uma sessão só passa às áreas protegidas depois de o código ser verificado.

O login, o registo e a verificação de códigos têm limites de tentativas. O registo de auditoria só aceita acréscimos, e a base de dados recusa alterações e apagamentos mesmo que alguém use SQL directamente.

O comando `criar_administrador` cria a primeira conta interna, porque o painel de administração ainda não existe.

## Como executar

Requer PostgreSQL com um utilizador que possa criar bases de dados, porque os testes criam a sua própria base.

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt

export ANGOAPPS_DB_PASSWORD=...        # definir no ambiente, nunca no repositório
python manage.py migrate
python manage.py criar_administrador --email admin@exemplo.ao
python manage.py runserver
```

O comando `criar_administrador` lê a palavra-passe da variável `ANGOAPPS_SENHA_ADMIN`, ou pede-a no terminal.

Os testes correm com:

```bash
ANGOAPPS_AMBIENTE=teste python manage.py test
```

As variáveis de configuração estão descritas no cabeçalho de `angoapps/settings.py`.

## Rotas da API

| Rota | Quem pode | Notas |
|---|---|---|
| POST /api/contas/registar/ | Visitante | Limite de 10 pedidos por hora e por endereço IP |
| POST /api/contas/entrar/ | Visitante | Limite de 5 falhas por email e de 30 por IP em 15 minutos |
| POST /api/contas/sair/ | Qualquer conta com sessão | |
| GET /api/contas/eu/ | Qualquer conta com sessão | Mostra perfil e estado dos dois factores |
| POST /api/contas/2fa/configurar/ | Qualquer conta com sessão | Devolve o segredo e o endereço otpauth |
| POST /api/contas/2fa/confirmar/ | Qualquer conta com sessão | Activa os dois factores e verifica a sessão |
| POST /api/contas/2fa/verificar/ | Conta com dois factores activos | 5 erros em 15 minutos bloqueiam |
| POST /api/contas/programador/ | Utilizador sem perfil de programador | Cria o perfil |
| GET /api/contas/programador/ | Programador | Devolve só o próprio perfil, com IBAN. Com apps pagas, exige dois factores |
| GET /api/contas/programadores/{id}/ | Revisor, gestor financeiro, administrador | IBAN só para o gestor financeiro, e cada leitura de dados bancários fica registada |
| GET /api/contas/utilizadores/ | Administrador, com dois factores | |
| PATCH /api/contas/utilizadores/{id}/papel/ | Administrador, com dois factores | Não retira o próprio papel de administrador |
| GET /api/auditoria/ | Administrador, com dois factores | Aceita o filtro `?accao=`. Devolve até 200 registos |

As respostas de erro dos dois factores trazem uma mensagem em `detail`. Para distinguir os casos, o cliente lê essa mensagem.

## Perfis

O visitante vê o catálogo. O utilizador compra, pede reembolso, denuncia, avalia e cria um perfil de programador. O programador faz o que o utilizador faz, e ainda vê o próprio perfil, gere as próprias apps e vê os próprios dados bancários. O revisor revê versões e vê perfis de programadores sem dados bancários. O gestor financeiro confirma transferências, trata reembolsos, paga programadores e vê dados bancários. O administrador gere utilizadores, categorias, comissões, configurações e a auditoria.

Algumas capacidades, como comprar, reembolsar ou gerir apps, já estão na matriz e nos testes, mas ainda não têm rotas. Chegam nas fases 3, 4 e 6.

## Resultados da verificação

Os 63 testes passam com `ANGOAPPS_AMBIENTE=teste python manage.py test`.

O `ruff` com as regras F, E9 e B não encontra erros.

Um fluxo real por HTTP, num servidor de desenvolvimento, confirmou o registo, a entrada e a configuração dos dois factores. Um pedido autenticado sem token CSRF foi recusado, e o mesmo pedido com o token passou.

`manage.py check --deploy` com `ANGOAPPS_AMBIENTE=producao` aponta três avisos, todos sobre HTTPS: redirecção de HTTP para HTTPS, inclusão de subdomínios no HSTS e pré-carregamento do HSTS. A redirecção fica no Nginx, na fase 7. O HSTS de subdomínios e o pré-carregamento não se activam antes de o HTTPS estar testado em produção.

Durante a verificação, um teste falhou: uma conta com a palavra-passe certa foi bloqueada depois de quatro falhas, uma entrada certa e mais quatro falhas. O limite por IP usava o mesmo valor do limite por email (5) e não era limpo com a entrada certa. O limite por email continua em 5 e a entrada certa limpa-o. O limite por IP subiu para 30, porque vários utilizadores podem partilhar o mesmo endereço.

## Decisões

As decisões desta fase, com o motivo de cada uma, estão em `DECISOES.md`.

## O que falta

Ficam por fazer nesta fase:

- Alterar o IBAN, com dois factores, aviso por email e espera de 72 horas (RF-17). Entra com os pagamentos, na fase 6.
- Verificar o IBAN e cifrá-lo em repouso. Depende da confirmação do formato e do processo com o banco, na fase 6.
- Documentos de verificação (BI, documento da empresa e NIF) cifrados, com acesso registado. Entram na fase 3, antes de qualquer app paga.
- Exportar e apagar a conta (RF-09). Não existe ainda. O perfil de programador usa `PROTECT`, por isso o apagamento precisa de regras próprias.
- Recuperação de palavra-passe. Não existe, e falta decidir antes da produção.
- Envio de emails. Não há backend de email, por isso os avisos de mudança de IBAN e a recuperação de palavra-passe ainda não podem ser enviados.
- Portais HTML com HTMX e Tailwind. Só existe a API em JSON.
- Imagem do código QR dos dois factores. A API devolve o endereço otpauth, e o QR será desenhado no portal.
- Celery e a fila de análise. Entram na fase 3.
- Paginação das listas. Os utilizadores e a auditoria têm apenas um limite fixo.
- Endereço IP real atrás do Nginx. Hoje o registo usa `REMOTE_ADDR`, que será o endereço do Nginx em produção. A fase 7 tem de definir os proxies de confiança.
- O gatilho da auditoria não impede `TRUNCATE` por quem tenha privilégios de superutilizador na base de dados. A fase 7 decide se a conta da aplicação fica sem esse privilégio.
