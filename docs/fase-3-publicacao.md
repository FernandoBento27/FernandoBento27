# AngoApps: fase 3, publicação

Data: 27/12/2026. Estado: pronta para revisão. O critério do prompt é que um APK válido chegue ao catálogo e que sejam recusados um com certificado diferente, um com versão inferior e um ficheiro falso. Os três casos estão cobertos por testes que correm com ferramentas Android reais.

## O que foi feito

O programador cria uma app com ícone, descrição, política de privacidade, contacto, classificação etária e preço inicial. Depois envia APK. Cada envio percorre os estados da fase 1: análise automática, revisão humana, aprovação e publicação. Uma app publicada aparece no catálogo.

A análise tem dois lados. O worker `analise/` lê o APK num processo à parte, sem Django e sem base de dados. Faz os passos 1, 2, 3, 7 e 8. A aplicação faz os passos 4, 5, 6 e 9, que precisam dos dados da loja.

## Como instalar as ferramentas

Os testes de publicação e de análise precisam de quatro ferramentas. Sem elas, os testes falham com uma mensagem que diz o que falta.

No Ubuntu 24.04, instale com:

```bash
sudo apt-get install -y aapt apksigner android-sdk-platform-23 clamav
```

O pacote `apksigner` dá o comando `apksigner`, e o `android-sdk-platform-23` dá o `android.jar`. O pacote `aapt` dá o aapt v1. O pacote `clamav` dá o `clamscan`, mas não a base de assinaturas. Sem base, o `clamscan` recusa todos os ficheiros, e a análise falha fechada. Os testes criam uma base mínima para o caso de teste.

Em produção, o prompt e a fase 1 pedem o aapt2, do Android SDK build-tools. Defina os caminhos com as variáveis abaixo.

## Variáveis de configuração

| Variável | Omissão | Função |
|---|---|---|
| ANGOAPPS_ARMAZENAMENTO | `armazenamento_privado/` na raiz | Pasta dos APK e das imagens, fora do repositório |
| ANGOAPPS_LIMITE_APK_MB | 200 | Tamanho máximo de um APK |
| ANGOAPPS_FERRAMENTA_AAPT | aapt2 | Ferramenta de manifesto. Neste ambiente, usar `aapt` |
| ANGOAPPS_FERRAMENTA_APKSIGNER | apksigner | Verificação de assinatura |
| ANGOAPPS_FERRAMENTA_CLAMSCAN | clamscan | Antivírus |
| ANGOAPPS_CLAMAV_BD | vazio | Base de assinaturas do ClamAV. Vazio usa a base por omissão |
| ANGOAPPS_TEMPO_LIMITE_FERRAMENTA_S | 120 | Tempo máximo de cada ferramenta |
| ANGOAPPS_GOOGLE_API_CHAVE | vazio | Chave da Developer ID Status API. Vazia mantém o passo 9 por confirmar |
| ANGOAPPS_REDIS_URL | vazio | Obrigatória em produção, para a fila Celery |

## Como executar e testar

Com o PostgreSQL a correr e as variáveis da fase 2 definidas:

```bash
export ANGOAPPS_AMBIENTE=teste ANGOAPPS_DB_PASSWORD=... ANGOAPPS_FERRAMENTA_AAPT=aapt
python manage.py migrate
python manage.py test --noinput
```

Para o worker de análise sozinho, sem a aplicação:

```bash
python -m analise CAMINHO.apk --limite-bytes 209715200 --aapt aapt --apksigner apksigner --clamscan clamscan
```

O relatório sai em JSON na saída padrão.

## Rotas

| Rota | Quem pode | Notas |
|---|---|---|
| POST /api/publicacao/apps/ | Programador, com dois factores se tiver apps pagas | Multipart: campos da app, `icone` e até oito `capturas` |
| GET /api/publicacao/apps/ | Programador | Só as próprias apps |
| GET /api/publicacao/apps/{id}/ | Programador dono | Inclui as versões |
| POST /api/publicacao/apps/{id}/versoes/ | Programador dono | Multipart com o campo `apk`. Responde 202 com o estado actual |
| GET /api/publicacao/versoes/{id}/ | Programador dono ou revisor com dois factores | Inclui os resultados de cada passo |
| POST /api/publicacao/versoes/{id}/publicar/ | Programador dono | Só para versões aprovadas |
| GET /api/publicacao/revisao/ | Revisor, com dois factores | Versões em revisão humana, com a análise |
| POST /api/publicacao/versoes/{id}/revisao/ | Revisor, com dois factores | Corpo: `decisao` (aprovar, rejeitar, confirmar_registo) e `motivo` |
| GET /api/publicacao/catalogo/ | Qualquer pessoa | Apps com uma versão publicada |

Quem não é dono de uma app recebe 404, para não revelar que ela existe.

## Análise e os passos da fase 1

| Passo | Verificação | Onde corre | Estado |
|---|---|---|---|
| 1 | Tipo de ficheiro, ZIP válido com AndroidManifest.xml, limite de tamanho | Worker | Feito |
| 2 | Assinatura com apksigner, metadados com aapt | Worker | Feito. Com aapt2 não testado aqui |
| 3 | SHA-256 do ficheiro e impressão digital do certificado | Worker | Feito |
| 4 | Mesmo certificado das versões aceites | Aplicação | Feito. Rotação de chave recusada |
| 5 | Nome de pacote sem conflito com outra app | Aplicação | Feito |
| 6 | versionCode superior ao das versões aceites | Aplicação | Feito |
| 7 | Antivírus com ClamAV | Worker | Feito com base de teste |
| 7 | Análise estática com MobSF | Worker | Não feito: registado como não executado |
| 8 | Permissões sensíveis assinaladas ao revisor | Worker | Feito |
| 9 | Registo na Google | Aplicação | Por confirmar: o revisor confirma a prova |

A análise para no primeiro passo que falha. A versão fica rejeitada, com o motivo gravado. Uma falha de execução do worker, como um tempo limite, regista-se como passo 0 e também rejeita a versão.

## Resultados da verificação

Último resultado de `python manage.py test`: 121 testes, todos a passar. Destes, 63 são de contas, auditoria e marca (fase 2), 21 são do worker de análise e 37 são de publicação.

Os APK dos testes são construídos em tempo de execução com aapt, keytool e apksigner. Nenhum binário fica no repositório. Os casos de aceitação correm o worker num processo real, sem simulação. O antivírus corre com uma base de teste, e um APK infectado é detectado por essa base.

O `ruff` com as regras F, E9 e B não encontra erros. Com `ANGOAPPS_AMBIENTE=producao`, a configuração recusa arrancar sem `ANGOAPPS_REDIS_URL`.

## O que falta

- Portal do programador em HTML com HTMX. Nesta fase existe só a API. A interface vem depois, com a fase 4.
- Integração com MobSF. Hoje o passo 7 regista que a análise estática não correu, e o revisor vê isso.
- Consulta à Android Developer ID Status API. O endereço e o formato do pedido não foram lidos na documentação oficial. Enquanto isso, o registo fica por confirmar pelo revisor.
- Rotação de chave validada tecnicamente. Hoje um APK com certificado novo é recusado.
- Base de assinaturas do ClamAV em produção. Aqui não foi possível descarregá-la.
- aapt2 testado. Os testes correm com o aapt v1.
- Isolamento do worker num contentor sem rede interna e sem acesso à base de dados. Fica para a fase 7.
- Armazenamento compatível com S3 e ligações de download assinadas. A app Android (fase 5) e a fase 7 tratam disto.
- Categorias, pesquisa e paginação do catálogo. Fase 4.
- Edição dos dados da app depois da criação. Fase 4.
- Suspensão e reposição de apps pela administração e pelas denúncias. Os estados existem na tabela, mas não há rotas. Fase 6.
- Preço com datas de validade. Só existe o preço inicial, e a alteração de preço fica para a fase 6.
- Apps web. O tipo existe, mas não há fluxo para elas.
- Documentos de verificação do programador (BI, NIF e documento da empresa). A fase 2 indicou a fase 3 para eles, e esta fase não os inclui.
- Forma de marcar uma conta como programadora de apps pagas. O campo `tem_apps_pagas` existe, mas não há rota nem comando para o alterar.
- Prazo de conservação dos APK recusados e dos emails das tentativas de login. A decidir antes da produção.
- Requisitos exactos do ícone e das capturas, e a escala da classificação etária. Ambos por confirmar.
- Concorrência entre submissões simultâneas da mesma app. Não está testada.
