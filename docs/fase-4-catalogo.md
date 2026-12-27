# AngoApps: fase 4, catálogo

## O que foi feito

O portal público já mostra as apps publicadas. Qualquer visitante vê a página inicial, pesquisa e abre a página de cada app, sem conta.

- Página inicial com pesquisa, categorias e apps recentes.
- Pesquisa por nome da app, nome do programador e categoria, com doze resultados por página. O HTMX troca só a lista de resultados e actualiza o endereço. Sem JavaScript, a pesquisa funciona como formulário normal.
- Página de cada app com preço, tamanho do download, versão mínima do Android, versão, classificação etária, permissões (as sensíveis assinaladas), capturas de ecrã, descrição, contactos, média das avaliações e respostas do programador.
- Avaliações: só quem instalou a app a pode avaliar. Cada utilizador avalia cada app uma vez. O programador responde uma única vez a cada avaliação.
- Denúncias: cada utilizador denuncia cada app uma vez, com um motivo escolhido de uma lista.
- Categorias: o administrador cria categorias pela API. Qualquer visitante lista as categorias activas.
- Ícones e capturas de ecrã passam para uma pasta pública. Os APK continuam na pasta privada.

Correcções à fase 3, feitas nesta fase:

- A flag `tem_apps_pagas` nunca era activada. Agora criar uma app com preço acima de zero exige dois factores confirmados e verificados nesta sessão, e activa a flag. A activação fica na auditoria.
- A API do catálogo deixa de mostrar apps que tenham uma versão suspensa.
- A categoria passa a ser obrigatória ao criar uma app.

## Como reconstruir o CSS

O CSS compilado e o HTMX ficam no repositório, em `catalogo/static/catalogo/`. Não é preciso Node para executar a aplicação. Para alterar o estilo, é preciso Node 22 e npm:

```
cd frontend
npm install
npm run construir
```

As versões ficam fixas no `package.json`: Tailwind CSS 3.4.19 e HTMX 2.0.11. As cores ficam em `frontend/tailwind.config.js`.

## Como executar e testar

Os testes do catálogo não precisam das ferramentas Android. A suíte completa precisa delas, como na fase 3.

```
ANGOAPPS_AMBIENTE=teste ANGOAPPS_DB_PASSWORD=... ANGOAPPS_FERRAMENTA_AAPT=aapt python manage.py test --noinput
ANGOAPPS_DB_PASSWORD=... python manage.py runserver
```

O portal fica em `http://127.0.0.1:8000/`. Com `runserver`, o Django mostra a sua própria página de erro 404. A página de erro da aplicação só aparece com `DEBUG` desligado, como em produção.

## Rotas

| Rota | Quem pode | Descrição |
| --- | --- | --- |
| `/` | Qualquer visitante | Página inicial |
| `/pesquisa/` | Qualquer visitante | Pesquisa, com os parâmetros `q`, `categoria` e `pagina` |
| `/apps/<id>/` | Qualquer visitante | Página de uma app publicada |
| `/imagens/<chave>` | Qualquer visitante | Ícones e capturas de ecrã em WebP |
| `/api/catalogo/apps/<id>/avaliacoes/` | GET, qualquer visitante. POST, quem instalou a app | Lista com média, ou avaliação nova |
| `/api/catalogo/avaliacoes/<id>/resposta/` | Programador da app | Resposta única à avaliação |
| `/api/catalogo/apps/<id>/denuncias/` | Utilizador com sessão | Denúncia com motivo da lista |
| `/api/publicacao/categorias/` | GET, qualquer visitante. POST, administrador com dois factores | Lista e criação de categorias |

## Desempenho e acessibilidade

A primeira visita à página inicial descarrega 71 040 bytes, medidos num navegador Chromium numa janela de 360 píxeis. São 8 065 bytes de HTML, 10 793 bytes de CSS e 52 182 bytes de HTMX, sem compressão. O limite é de 300 KB, ou seja, 307 200 bytes. Oito das doze imagens da página ficam por descarregar até o visitante chegar a elas, porque têm carregamento tardio.

A página não tem deslocamento horizontal a 360 píxeis. Esta medição foi feita só com Chromium numa janela de 360 píxeis. Não foi testada em aparelhos reais de gama baixa nem com leitores de ecrã.

O teste de contraste lê as cores de `frontend/tailwind.config.js` e calcula o contraste pela fórmula do WCAG 2.x. Os pares de texto testados ficam todos acima de 4,5:1. O mínimo medido é 6,15:1, no par de erro sobre fundo.

## Resultados da verificação

A suíte completa tem 177 testes, e todos passam. Por área: fase 2 (contas, auditoria e marca), 63; análise de APK, 21; publicação, 37; publicação desta fase (categorias e apps pagas), 9; catálogo, 47.

O `ruff` com as regras F, E9 e B não encontra erros. `makemigrations --check` não detecta alterações, e `manage.py check` não encontra problemas.

No navegador, a base de desenvolvimento tinha 13 apps publicadas, uma app suspensa e uma em rascunho. A pesquisa com HTMX mostrou as nove apps que correspondiam ao termo, e o endereço actualizou-se. A primeira página tinha 12 apps e a segunda, 1. A app suspensa e o rascunho não apareceram. A página de uma app mostrou a permissão sensível, a avaliação e a resposta do programador. Os dados de demonstração foram removidos no fim.

## O que falta

- Páginas de entrada e de registo no portal. Até lá, as avaliações e as denúncias só se fazem pela API, com sessão já criada.
- Registo de instalações. Só o serviço `registar_instalacao` cria esses registos, e a app Android da fase 5 vai chamá-lo. Até lá, nenhum utilizador real pode avaliar uma app.
- Portal do programador em HTML. A API existe, mas não há páginas para criar ou editar apps.
- Ecrã de denúncias para o revisor e o administrador. As denúncias são guardadas, mas ainda não há forma de as ver nem de decidir sobre elas.
- Edição e desactivação de categorias. Só há criação e listagem.
- Limites de pedidos para avaliações e denúncias. O prompt pede limites no login, no pagamento e na submissão.
- Paginação das avaliações. A página mostra no máximo 50 avaliações por app.
- Verificação de identidade do programador. A página mostra que o pacote está registado na Google, e não a identidade do programador. Os documentos de verificação, BI ou documento da empresa, NIF e IBAN, continuam por fazer, como na fase 3.
- Cabeçalhos de segurança, como a política de conteúdo (CSP). Ficam para a fase 7.
- Entrega da pasta pública pelo Nginx. Nesta fase, a própria aplicação entrega os ficheiros. A fase 7 deve pôr o Nginx a fazê-lo.
- Rascunhos dos termos de uso, do contrato do programador, da política de privacidade, da política de reembolso e das regras de conteúdo. A fase 1 prevê estes rascunhos, e ainda não existem no repositório.
- Aparelhos reais de gama baixa e leitores de ecrã.
