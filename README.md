# TP5 - Projeto de Bloco: Análise e Segurança de Agentes de IA

## Objetivo
TP5 do Projeto de Bloco de Análise e Segurança de Agentes de IA, continuação do
[TP4](https://github.com/analise-seguranca-agentes-ia/ana_victor_yohann_PB_TP4).
Este TP amadurece o agente de atendimento ao cliente e aprofunda o pentest adversarial,
nas seguintes frentes:

- **Agente de atendimento evoluído** memória persistente com `SQLiteSession` (o histórico
  sobrevive ao encerrar e reiniciar o programa), uma **segunda `@function_tool`** com inputs
  **Pydantic** tipados (buscar uma predição já realizada via `GET /predictions/{id}`) e o
  controle do ciclo de raciocínio com `tool_use_behavior` (`stop_on_first_tool`) e `tool_choice`,
  comparando com o comportamento padrão;
- **Ataques de injeção** SQL injection com **SQLmap** e **XSS refletido** com o Burp Suite
  Intruder contra a API do grupo adversário, documentados com comando/payload, output e resposta
  HTTP;
- **Ataques avançados** descoberta de parâmetros ocultos com **Arjun** (mass assignment) e
  tentativas de **evasão de WAF** / rate limiting (encoding de URL, fragmentação de payloads e
  variações de case);
- **Relatório técnico de pentest** relatório completo em `pentest/relatorio-final.md` (sumário
  executivo, metodologia, vulnerabilidades encontradas com PoC e CVSS, vulnerabilidades não
  encontradas, conclusão e lições aprendidas);
- **Análise defensiva** leitura do relatório que a equipe adversária produziu sobre a nossa API,
  com a causa raiz de cada vulnerabilidade no código e a correção técnica específica, em
  `pentest/analise-relatorio-adversario.md`.

O objetivo é defender o sistema de atendimento ao cliente de ponta a ponta — com demonstração
técnica do agente — e, ao mesmo tempo, exercitar a segurança ofensiva atacando a API de um grupo
adversário e documentando cada teste com evidências.

## Equipe
- Ana Beatriz Rangel Mattos
- Victor Henrique Watanabe
- Yohann Matheus Gusso Guedes

## Dataset
**Customer Support Ticket Dataset**, disponível no Kaggle:
https://www.kaggle.com/datasets/suraj520/customer-support-ticket-dataset/data

O arquivo já está versionado neste repositório em `data/customer_support_tickets.csv`.
A fonte, as principais características, o dicionário de dados (significado de
cada coluna) e o motivo da escolha do dataset estão documentados no início do
notebook [eda/eda_tp3.ipynb](eda/eda_tp3.ipynb).

## Estrutura de pastas
```
ana_victor_yohann_PB_TP5/
├── .github/
│   └── workflows/
│       └── pytest.yml           # CI: executa a suíte de testes a cada push e pull request
├── data/                        # dataset original
│   └── customer_support_tickets.csv
├── eda/
│   ├── eda_tp3.ipynb            # EDA completo (TP1 a TP4), regressão linear, pergunta de classificação e classificador de intenções
│   └── requirements.txt
├── fastapi/
│   ├── main.py                  # ponto de entrada + metadados do Swagger + middlewares (headers, CORS, SlowAPI)
│   ├── database.py              # engine e sessão SQLModel
│   ├── sqlite_database.py       # criação e população inicial do banco (sqlite3)
│   ├── database.db              # banco SQLite com usuários e predictions de exemplo
│   ├── limiter.py               # instância do rate limiter (SlowAPI)
│   ├── classifier.py            # carrega o modelo treinado uma única vez e faz a classificação
│   ├── agent.py                 # agente OpenAI Agents SDK: 2 @function_tool, tool_use_behavior e tool_choice
│   ├── demo_agent.py            # demonstração da conversa com memória persistente (SQLiteSession) entre execuções
│   ├── agent_sessions.db        # histórico das sessões do agente (SQLiteSession), persistido em disco
│   ├── AGENT_README.md          # como configurar e rodar o agente (env vars, tools, SQLiteSession, tool_use_behavior e tool_choice)
│   ├── conversation_demo.txt    # transcrição da conversa de demonstração
│   ├── modelo/
│   │   └── classificador_intencoes.joblib  # pipeline CountVectorizer + regressão logística (seção 4 do notebook)
│   ├── requirements.txt
│   ├── models/                  # tabelas SQLModel e modelos Pydantic (extra='forbid')
│   ├── routes/                  # endpoints (auth, classify, docs, health, prediction, user) e respostas documentadas
│   └── security/                # JWT + OAuth2PasswordBearer e RBAC
├── tests/
│   ├── conftest.py              # banco temporário e fixtures de autenticação
│   ├── test_security.py         # testes dos controles de segurança
│   └── test_classify.py         # testes do POST /classify
├── zap/
│   ├── zap_plan.yaml            # plano de automação do scan passivo
│   ├── zap_report_tp3.html      # relatório da auditoria final do TP3 (+ .json)
│   ├── scan_passivo_zap_tp3.md  # documentação da auditoria final do TP3
│   ├── zap_report_inicial.html  # histórico do TP2: scan antes das correções (+ .json)
│   ├── zap_report.html          # histórico do TP2: scan após as correções (+ .json)
│   └── scan_passivo_zap.md      # histórico do TP2: análise dos findings Medium
├── others/
│   ├── dfd.png                  # DFD com trust boundaries e tríade CIA
│   ├── dfd-cia.md               # descrição do DFD e análise CIA
│   └── planejamento.md          # algoritmo candidato, CountVectorizer e URL pública da API
├── pentest/
│   ├── relatorio-final.md       # relatório técnico do pentest adversarial (injeção, ataques avançados, CVSS, mitigações)
│   └── analise-relatorio-adversario.md  # análise do relatório da equipe adversária: causa raiz no código e correção técnica
└── README.md
```

## Pré-requisitos
- Python 3.12 ou superior (versão usada no CI; algumas dependências fixadas em `fastapi/requirements.txt` não instalam em versões anteriores)
- `pip`
- [Docker](https://www.docker.com/) (apenas para reproduzir o scan do OWASP ZAP)

Opcionalmente, crie um ambiente virtual antes de instalar as dependências:

```bash
python -m venv .venv
.venv\Scripts\activate      # Windows
source .venv/bin/activate   # Linux/macOS
```

## EDA - Instruções

### Dependências

Para instalar as dependências do notebook, execute:

```bash
cd eda
pip install -r requirements.txt
```

### Pacotes Utilizados

- pandas: Leitura e manipulação do dataset;
- numpy: Operações numéricas;
- matplotlib: Geração dos gráficos;
- seaborn: Visualizações estatísticas;
- scipy: Testes de hipótese (t-test / Mann-Whitney);
- scikit-learn: Regressão linear, validação cruzada e teste preliminar de classificação;
- jupyter: Execução do notebook.

### Etapas do EDA

O notebook começa pela documentação do dataset (fonte, características,
dicionário de dados e motivo da escolha) e segue as etapas do enunciado:

1. Compreensão do problema e do dataset
2. Inspeção inicial
3. Verificação da qualidade dos dados
4. Limpeza e preparação dos dados
5. Análise univariada
6. Análise multivariada, incluindo as hipóteses e os testes formais
   (Mann-Whitney / t-test de Welch)
7. Identificação de outliers e anomalias
8. Documentação do EDA e conclusões
9. Regressão linear (seção 2), com R², RMSE, validação cruzada, residual plot,
   QQ plot e a justificativa de por que a regressão não representa o problema
10. Pergunta de classificação (seção 3), com a distribuição das classes do
    `Ticket Type` e um teste preliminar de separabilidade do texto
11. Classificador de intenções (seção 4), com o pipeline `CountVectorizer` e
    regressão logística, comparação com a linha de base, matriz de confusão,
    precisão, recall e F1 por classe, curva ROC com AUC e persistência do modelo
    em `fastapi/modelo/classificador_intencoes.joblib`. Ao executar a seção 4,
    o notebook gera o arquivo do modelo usado pela API

O notebook já está versionado com as saídas, então dá para ler os resultados
sem executá-lo.


### Execução

Inicie o Jupyter com:

```bash
cd eda
jupyter notebook eda_tp3.ipynb
```

Ou, se preferir, abra o arquivo `eda/eda_tp3.ipynb` diretamente no VS Code (com as
extensões *Python* e *Jupyter* instaladas) e execute as células por lá.

Em ambos os casos o notebook roda a partir do diretório `eda/`, o que é
necessário porque ele lê o dataset pelo caminho relativo
`../data/customer_support_tickets.csv`.

## FastAPI - Instruções

### Dependências

Para instalar as dependências necessárias, execute:

```bash
cd fastapi
pip install -r requirements.txt
```

### Pacotes Utilizados

- fastapi[standard]: Framework web;
- uvicorn: Servidor para execução da API;
- pydantic: Validação e tipagem de dados;
- sqlmodel: ORM para modelos e consultas ao banco SQLite;
- pyjwt: Geração e verificação de tokens;
- pwdlib[argon2]: Hashing de senhas;
- slowapi: Rate limiting;
- email-validator: Validação de e-mails nos modelos.

### Banco de dados (SQLite)

O banco `fastapi/database.db` possui duas tabelas:

| Tabela | Descrição |
|---|---|
| `user` | Usuários da API (id, username, roles, e-mail, nome e hash da senha) |
| `prediction` | Predições de intenção, cada uma com um `owner_id` (FK para `user.user_id`) que identifica seu proprietário |

A criação e a população inicial são feitas pelo script
[fastapi/sqlite_database.py](fastapi/sqlite_database.py), utilizando `sqlite3`.
O seed cria dois usuários (`johndoe` e `janedoe`) e uma prediction para cada um,
o que permite demonstrar o controle de acesso por ownership.

O banco é criado e populado **automaticamente** ao iniciar a API, pois o
`database.py` chama `init_and_seed_db()` na inicialização. O caminho do banco é
resolvido a partir da pasta do código, então ele sempre é criado em
`fastapi/database.db`, independentemente do diretório de onde a API ou os testes
são executados. Para criá-lo manualmente, execute:

```bash
cd fastapi
python -c "from sqlite_database import init_and_seed_db; init_and_seed_db()"
```

O seed só insere dados se a tabela `user` estiver vazia, então executar o script
mais de uma vez não duplica registros. Para recriar o banco do zero, apague o
arquivo `fastapi/database.db` e execute o comando acima novamente.

O `sqlite3` é usado apenas na criação/população inicial. Todas as consultas
realizadas pela API utilizam **SQLModel**, sem SQL raw.

### Execução

A partir do diretório `fastapi/`, inicie o servidor com um dos dois comandos:

```bash
python main.py
```

ou

```bash
uvicorn main:app --reload
```

Também é possível iniciar a partir da raiz do projeto:

```bash
python fastapi/main.py
```

ou

```bash
uvicorn main:app --app-dir fastapi --reload
```

A pasta da aplicação se chama `fastapi`, o mesmo nome da biblioteca, então ela
não pode virar um pacote Python (um `fastapi/__init__.py` esconderia o framework).
Por isso o `main.py` adiciona a própria pasta ao `sys.path`, o que faz os imports
internos funcionarem independentemente do diretório de onde a API é executada.

No Linux/macOS, use `python3` caso `python` não esteja disponível.

- **API URL:** `http://127.0.0.1:8000`
- **Documentação Swagger:** `http://127.0.0.1:8000/docs`

O Swagger descreve cada rota (resumo, descrição, parâmetros, exemplos e todas as
respostas de erro possíveis) e explica como obter e usar o token JWT.

### Rotas

| Método | Rota | Protegida | Descrição |
|---|---|---|---|
| `GET` | `/health` | Não | Verifica se a API está ativa |
| `POST` | `/auth/token` | Não | Autentica o usuário (form-urlencoded) e retorna o token JWT. Limitada a **10 requisições/minuto** por cliente |
| `POST` | `/auth/register` | Não | Cadastra um novo usuário com `{"username", "password"}` |
| `GET` | `/users` | Sim (admin) | Lista os usuários cadastrados |
| `POST` | `/predictions/predict` | Sim (Bearer) | Recebe `{"text": "..."}`, salva a prediction com o usuário autenticado como proprietário e retorna `201` |
| `GET` | `/predictions` | Sim (Bearer) | Lista apenas as predictions do usuário autenticado |
| `POST` | `/classify` | Sim (Bearer) | Recebe `{"text": "..."}` (entre 1 e 2000 caracteres), passa o texto pelo classificador treinado e retorna `intent`, `probability` e `probabilities` (uma por classe). Limitada a **30 requisições/minuto** por cliente |
| `GET` | `/predictions/{id}` | Sim (Bearer) | Retorna a prediction pelo ID somente se ela pertencer ao usuário autenticado (`403` caso pertença a outro usuário, `404` caso não exista). É o endpoint consumido pela segunda ferramenta do agente |

Nas rotas protegidas, o token só é aceito se tiver assinatura válida, as claims
`sub` e `exp` e se o `sub` corresponder a um usuário cadastrado no banco. Depois
disso, o RBAC confere se a role do usuário tem permissão para a rota.

### Controles de segurança

| Controle | Implementação |
|---|---|
| Autenticação | JWT HS256 com expiração de 30 minutos e senhas em hash Argon2 ([security/auth.py](fastapi/security/auth.py)) |
| Autorização | RBAC por role ([security/rbac.py](fastapi/security/rbac.py)) e controle por ownership contra BOLA ([routes/prediction.py](fastapi/routes/prediction.py)) |
| Validação de entrada | Modelos Pydantic com `extra='forbid'` ([models/](fastapi/models/)) |
| Banco de dados | Consultas com SQLModel, sem SQL raw |
| Headers HTTP | HSTS, X-Frame-Options, X-Content-Type-Options e Content-Security-Policy via middleware ([main.py](fastapi/main.py)) |
| CORS | Allowlist explícita de origens: `http://localhost:3000` e `http://localhost:8080` ([main.py](fastapi/main.py)) |
| Rate limiting | SlowAPI com 10 requisições/minuto por cliente em `/auth/token` ([routes/auth.py](fastapi/routes/auth.py)) e 30 requisições/minuto em `/classify` ([routes/classify.py](fastapi/routes/classify.py)) |
| Entrada do modelo | Texto do `/classify` limitado a 2000 caracteres, contra negação de serviço por textos enormes ([models/classify.py](fastapi/models/classify.py)) |
| Documentação | Swagger servido com versão fixa, SRI e sem script inline, compatível com o CSP ([routes/docs.py](fastapi/routes/docs.py)) |

#### Autenticação

Para testar as rotas protegidas, autentique-se via `/auth/token` ou use o botão `Authorize` no Swagger com um dos seguintes usuários:

##### Usuário admin:

Username: `johndoe`
Password: `johndoe123`

##### Usuário normal

Username: `janedoe`
Password: `janedoe123`

## Testes - Instruções

### Dependências

O `pytest` já está incluído no `fastapi/requirements.txt`. Caso ainda não tenha
instalado as dependências da API, execute:

```bash
cd fastapi
pip install -r requirements.txt
```

### Execução

A partir da **raiz do projeto**, execute:

```bash
python -m pytest tests -v
```

O arquivo [tests/conftest.py](tests/conftest.py) adiciona o diretório `fastapi/`
ao `sys.path` e direciona a aplicação para um **banco temporário**, criado e
populado com o mesmo seed (`johndoe` e `janedoe`) a cada execução e removido ao
final. Assim, os testes sempre partem do mesmo estado e não alteram o
`fastapi/database.db` versionado.

Os tokens JWT são gerados uma única vez por execução, para não consumir o
limite de 10 requisições/minuto do `/auth/token`.

### Cenários cobertos

Os testes estão em [tests/test_security.py](tests/test_security.py):

| Teste | Cenário | Resultado esperado |
|---|---|---|
| `test_access_without_token` | Acesso a `GET /predictions` sem token JWT | `401 Unauthorized` |
| `test_reject_token_for_unknown_user` | Token com assinatura válida, mas com `sub` de um usuário que não existe no banco | `401 Unauthorized` |
| `test_reject_token_without_exp` | Token de um usuário válido, mas sem a claim `exp` | `401 Unauthorized` |
| `test_access_other_user_resource_bola` | `johndoe` cria uma prediction e `janedoe` tenta acessá-la pelo ID (BOLA) | `403 Forbidden` |
| `test_reject_extra_fields_in_request_body` | Envio do campo extra `role` no body de `POST /predictions/predict` | `422 Unprocessable Entity` com erro do tipo `extra_forbidden` no campo `role` |
| `test_rate_limit_on_auth_token` | 11 tentativas de login com senha errada em sequência (simulação de brute force) | `401` nas 10 primeiras e `429 Too Many Requests` na 11ª |

Os testes do endpoint de classificação estão em [tests/test_classify.py](tests/test_classify.py).

| Teste | Cenário | Resultado esperado |
|---|---|---|
| `test_classify_without_token` | `POST /classify` sem token JWT | `401 Unauthorized` |
| `test_classify_with_invalid_token` | `POST /classify` com um token malformado | `401 Unauthorized` |
| `test_classify_returns_intent_and_probability` | Texto válido enviado pelo usuário normal e pelo admin | `200 OK`, com `intent` entre as cinco classes do modelo, `probability` entre 0 e 1 e igual à maior das `probabilities`, que somam 1 |
| `test_classify_rejects_extra_fields` | Envio do campo extra `intent` no body | `422 Unprocessable Entity` com erro do tipo `extra_forbidden` |
| `test_classify_rejects_invalid_text` | Texto vazio, só com espaços ou com mais de 2000 caracteres | `422 Unprocessable Entity` |
| `test_classify_rate_limit` | 31 chamadas seguidas ao `/classify` | `200` nas 30 primeiras e `429 Too Many Requests` na 31ª |

## Integração contínua (GitHub Actions)

O workflow [.github/workflows/pytest.yml](.github/workflows/pytest.yml) executa a
suíte de testes a cada `push` e `pull request` para a branch `main`. Ele faz o
checkout do repositório, configura o Python 3.12, instala as dependências de
`fastapi/requirements.txt` e roda `pytest tests -v`. Se algum teste falhar, a
execução é marcada como falha na aba **Actions** do GitHub.

## OWASP ZAP - Auditoria passiva

A API foi auditada com um scan **passivo** do OWASP ZAP 2.17.0, executado via
Docker com o plano de automação [zap/zap_plan.yaml](zap/zap_plan.yaml). O plano
importa o `/openapi.json`, requisita a página `/docs` e as rotas protegidas
(incluindo `/users`, exclusiva de admin) e exporta os relatórios, sem nenhum job
de scan ativo.

Para reproduzir (Git Bash, a partir da raiz do projeto), suba a API aceitando
conexões do container:

```bash
uvicorn main:app --app-dir fastapi --host 0.0.0.0 --port 8000
```

Em outro terminal, gere um token e execute o ZAP. O token é enviado em todas as
requisições, para que o ZAP também analise as respostas das rotas protegidas. A
variável `MSYS_NO_PATHCONV=1` impede que o Git Bash converta o caminho do plano
para um caminho do Windows:

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/auth/token -d "username=janedoe&password=janedoe123" | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

MSYS_NO_PATHCONV=1 docker run --rm \
  -e ZAP_AUTH_HEADER_VALUE="Bearer $TOKEN" \
  -e ZAP_AUTH_HEADER_SITE="host.docker.internal" \
  -v "$(pwd -W)/zap:/zap/wrk:rw" \
  ghcr.io/zaproxy/zaproxy:stable zap.sh -cmd -autorun /zap/wrk/zap_plan.yaml
```

Os relatórios são gerados em `zap/zap_report_tp3.html` e `zap/zap_report_tp3.json`.
O scan cria registros de exemplo no banco, então pare a API e restaure-o depois com
`git restore fastapi/database.db`.

**A auditoria passiva não tem nenhum finding Medium ou High**, apenas dois findings
Informational. Os dois findings Medium encontrados no TP2 (CSP ausente e SRI
ausente no Swagger) continuam corrigidos, e os trechos do código onde foram
corrigidos estão marcados com comentários `Correção ZAP`. A documentação completa
(finding, severidade, risco, correção, onde está no código e evidência) está em
[zap/scan_passivo_zap_tp3.md](zap/scan_passivo_zap_tp3.md). Os relatórios e a
análise do TP2 foram mantidos na pasta `zap/` como histórico.

## Planejamento e URL pública

O arquivo [others/planejamento.md](others/planejamento.md) registra o planejamento
da fase preditiva. Ele define a regressão logística como algoritmo candidato,
justifica a representação do texto com `CountVectorizer`, documenta o risco
encontrado no teste preliminar (o texto da descrição não separou as classes) e
informa a URL pública da API, gerada com Cloudflare Tunnel, que é o alvo
autorizado para o pentest dos TP4 e TP5.

## Agente autônomo (OpenAI Agents SDK)

O agente de atendimento ao cliente está em [fastapi/agent.py](fastapi/agent.py): um `Agent`
(OpenAI Agents SDK) com system prompt de atendimento que, no TP5, ganhou memória persistente,
uma segunda ferramenta e o controle explícito do ciclo de uso de ferramentas.

### Memória persistente (`SQLiteSession`)

O agente usa uma `SQLiteSession` apontando para um arquivo em disco (`fastapi/agent_sessions.db`),
em vez de manter o histórico apenas na memória do processo. Cada conversa recebe um
`session_id`, e o SDK grava automaticamente as mensagens e as chamadas de ferramenta nessa
sessão. Como o histórico fica em arquivo, ele **sobrevive ao encerrar e reiniciar o programa**:
ao rodar a demonstração uma segunda vez com o mesmo `session_id`, o agente continua a conversa
de onde parou, lembrando do contexto anterior sem recebê-lo novamente na mensagem.

O script [fastapi/demo_agent.py](fastapi/demo_agent.py) demonstra esse comportamento: a primeira
execução classifica um ticket e encerra; a segunda execução, iniciada em um novo processo, faz
uma pergunta de acompanhamento e o agente responde usando o histórico recuperado da
`SQLiteSession`. A transcrição é gravada em [fastapi/conversation_demo.txt](fastapi/conversation_demo.txt).

### Ferramentas (`@function_tool`)

O agente expõe duas ferramentas, ambas chamando a API FastAPI local via `requests`/`httpx` e com
inputs definidos por modelos **Pydantic** tipados:

| Ferramenta | Endpoint | Descrição |
|---|---|---|
| `classify_customer_intent` | `POST /classify` | Classifica o texto de um ticket de atendimento (ferramenta herdada do TP4) |
| `get_customer_prediction` | `GET /predictions/{id}` | Busca uma predição já realizada pelo seu ID, respeitando o controle de ownership da API (segunda ferramenta, adicionada no TP5) |

A segunda ferramenta recebe um modelo Pydantic com o ID da predição (campo tipado e validado),
monta a requisição autenticada com o JWT e devolve ao agente o resultado da API ou um erro
tratado (401, 403, 404, 422, 429). O system prompt instrui o agente a chamar essa ferramenta
quando o cliente pedir o status ou os detalhes de uma predição anterior, garantindo que ela
entre no ciclo de raciocínio.

### `tool_use_behavior` e `tool_choice`

O TP5 documenta a diferença de comportamento do agente com e sem cada configuração:

- **`tool_use_behavior`** — com `stop_on_first_tool`, o agente **encerra o ciclo automaticamente**
  logo após a primeira execução da ferramenta, devolvendo o resultado bruto da ferramenta sem uma
  nova passagem pelo modelo. No comportamento padrão (`run_llm_again`), o resultado da ferramenta
  volta ao modelo, que redige uma resposta final em linguagem natural. A demonstração roda os dois
  modos sobre o mesmo pedido de classificação para evidenciar a diferença.
- **`tool_choice`** — com `tool_choice` forçando uma ferramenta específica (ex.: `"classify_customer_intent"`),
  o agente é **obrigado a usá-la** na próxima etapa, em vez de decidir por conta própria. No padrão
  (`auto`), o agente escolhe se e qual ferramenta chamar a partir do contexto. A demonstração
  compara uma mensagem que normalmente não dispararia a ferramenta com e sem o `tool_choice` forçado.

### Execução

As variáveis de ambiente necessárias (`OPENAI_API_KEY`, `CLASSIFY_API_URL`, `CLASSIFY_API_TOKEN`),
a configuração da `SQLiteSession` e as instruções para reproduzir as demonstrações de
`tool_use_behavior` e `tool_choice` estão em [fastapi/AGENT_README.md](fastapi/AGENT_README.md).
O agente trata o resultado do classificador como uma previsão experimental (desempenho próximo ao
acaso) que precisa de validação humana, e nunca solicita senhas, códigos ou número de cartão.

## Pentest adversarial

A pasta [pentest/](pentest/) reúne a documentação e as evidências do pentest adversarial do TP5,
em que este grupo ataca a API pública do grupo adversário escolhido no TP4. Todos os testes foram
realizados **somente na API do colega, com autorização prévia por escrito**.

O relatório técnico completo está em [pentest/relatorio-final.md](pentest/relatorio-final.md), com
as seções obrigatórias:

1. **Sumário executivo** — o que foi testado, período e resultado geral.
2. **Metodologia** — fases de recon, exploração, pós-exploração e documentação.
3. **Vulnerabilidades encontradas** — para cada uma: nome, descrição, endpoint afetado, PoC (curl
   ou captura do Burp), **CVSS score e vetor**, impacto e recomendação de mitigação **específica**.
4. **Vulnerabilidades testadas e não encontradas** — confirmando a cobertura metodológica.
5. **Conclusão e postura geral de segurança** da API avaliada.
6. **Lições aprendidas** — conectando os achados aos conceitos da disciplina e ao que o grupo faria
   diferente no desenvolvimento para prevenir as vulnerabilidades encontradas.

### Ataques de injeção

- **SQL injection (SQLmap)** — SQLmap executado no endpoint mais promissor identificado no TP4
  (parâmetros que chegam ao banco SQLite), com pelo menos as flags `--dbs`, `--level=2` e
  `--risk=2`. O relatório traz o **comando completo**, o **output** e o **veredito** (vulnerável,
  não vulnerável ou inconclusivo, com justificativa).
- **XSS refletido (Burp Suite Intruder)** — injeção de payloads como `<script>alert(1)</script>` e
  `"><img src=x onerror=alert(1)>` nos parâmetros de entrada da API, verificando se algum reflete o
  conteúdo sem sanitização. O relatório traz o **payload**, o **endpoint** e a **resposta HTTP**.

### Ataques avançados

- **Mass assignment (Arjun)** — descoberta de parâmetros ocultos com o Arjun e envio de campos
  extras no body (ex.: `role`, `is_admin`, `price`, `discount`), documentando se algum foi
  processado pela API.
- **WAF evasion / rate limiting** — técnicas de evasão (encoding de URL, fragmentação de payloads e
  variações de case), documentando o que foi bloqueado e o que passou.

## Análise do relatório da equipe adversária

O arquivo [pentest/analise-relatorio-adversario.md](pentest/analise-relatorio-adversario.md) analisa
o relatório que a equipe adversária produziu sobre a **nossa** API. Para cada vulnerabilidade reportada, o
documento lista o achado, identifica a **causa raiz no código** (por que a vulnerabilidade existe)
e propõe a **correção técnica específica** — a linha de código ou a lógica que precisaria mudar,
em vez de uma recomendação genérica.

## DFD e Tríade CIA

O DFD da API, com entradas, saídas, trust boundaries e a classificação CIA de cada componente
indicada no próprio diagrama, está em [others/dfd.png](others/dfd.png).

A descrição dos componentes, dos fluxos, das trust boundaries, a justificativa
da classificação CIA, as fragilidades e os controles implementados estão em
[others/dfd-cia.md](others/dfd-cia.md).
