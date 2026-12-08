# Agente de atendimento ao cliente com OpenAI Agents SDK

Este diretório reúne o agente de atendimento ao cliente construído com o OpenAI Agents SDK. No TP4 o agente ganhou a primeira `@function_tool`, que chama a rota `POST /classify`. No TP5 ele passou a ter uma segunda ferramenta com inputs Pydantic tipados, memória persistente entre execuções com `SQLiteSession` e duas variações de configuração que demonstram o efeito de `tool_use_behavior` e de `tool_choice` sobre o ciclo do agente.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `agent.py` | Configuração do modelo via Groq, as ferramentas `classify_customer_intent` e `buscar_predicao`, o `support_agent` e as variações `support_agent_stop_on_first_tool` e `support_agent_tool_choice` |
| `demo_agent.py` | Demonstração da conversa com memória persistente, dividida em duas execuções separadas do programa |
| `demo_tool_behavior.py` | Demonstração comparativa das quatro execuções do exercício 2 |
| `agent_sessions.db` | Banco SQLite gravado pela `SQLiteSession` com o histórico da conversa |
| `conversation_demo.txt` | Transcrição real da demonstração de memória, com as chamadas e os retornos das ferramentas |
| `tool_behavior_demo.txt` | Transcrição real das quatro execuções do exercício 2 |
| `tool_behavior_demo_erro_groq.txt` | Registro da execução em que a Groq recusou a chamada por desrespeito ao `tool_choice` |

## Configuração do modelo

O agente usa a Groq como provedora do modelo, por meio da API compatível com a OpenAI. O cliente `AsyncOpenAI` aponta para `https://api.groq.com/openai/v1` e é entregue ao SDK pelo `OpenAIChatCompletionsModel`. O tracing do SDK fica desligado com `set_tracing_disabled(True)`, porque ele tentaria enviar os registros para a plataforma da OpenAI com uma chave que não pertence a ela.

O modelo padrão é o `openai/gpt-oss-120b`. A primeira tentativa usou o `llama-3.3-70b-versatile`, mas a Groq retornou 404 porque esse modelo passou a ser oferecido apenas no plano Enterprise. O modelo pode ser trocado sem alterar o código pela variável `GROQ_MODEL`.

| Variável | Uso |
|---|---|
| `GROQ_API_KEY` | Chave da Groq, criada em console.groq.com |
| `CLASSIFY_API_TOKEN` | JWT válido de um usuário com perfil admin ou default, obtido em `POST /auth/token` |
| `GROQ_MODEL` | Opcional. Modelo da Groq, com padrão `openai/gpt-oss-120b` |
| `CLASSIFY_API_URL` | Opcional. Endereço da rota de classificação, com padrão `http://127.0.0.1:8000/classify` |
| `PREDICTIONS_API_URL` | Opcional. Endereço base das predições, com padrão `http://127.0.0.1:8000/predictions` |

A chave da Groq nunca deve ser escrita no código, já que o repositório é público. Ela é lida apenas da variável de ambiente.

## Como executar

Com a API rodando em um terminal (`uvicorn main:app --reload --port 8000`), os comandos abaixo são executados em outro terminal, dentro de `fastapi/`.

```powershell
$env:GROQ_API_KEY="sua-chave-da-groq"
$env:CLASSIFY_API_TOKEN="seu-jwt"

python demo_agent.py --parte 1 --prediction-id <uuid-de-uma-predicao-sua>
python demo_agent.py --parte 2

python demo_tool_behavior.py --prediction-id <uuid-de-uma-predicao-sua>
```

O id usado na demonstração precisa ser de uma predição criada pelo mesmo usuário do JWT, em `POST /predictions/predict`, porque a rota de consulta verifica o dono do registro.

## Exercício 1 e a nova function_tool

A ferramenta escolhida foi `buscar_predicao`, que permite ao cliente consultar uma predição já realizada. É uma tarefa natural no atendimento, já que o cliente costuma voltar para saber o que ficou registrado sobre o seu chamado.

O input é o modelo Pydantic `BuscarPredicaoInput`, com o campo `prediction_id` tipado como `uuid.UUID` e configurado com `extra="forbid"`, seguindo o mesmo padrão de validação adotado nas rotas da API. O SDK transforma esse modelo no JSON Schema da ferramenta, com `additionalProperties` falso e o formato UUID declarado, então o próprio modelo de linguagem recebe a restrição do tipo antes de chamar a ferramenta.

A ferramenta chama a rota `GET /predictions/{id}` da API local com a biblioteca `requests`, enviando o JWT no cabeçalho `Authorization`. As respostas de erro da API viram mensagens que o agente consegue explicar ao cliente. O 401 indica token ausente ou expirado, o 403 indica que a predição pertence a outro usuário, o 404 indica id inexistente, o 422 indica id inválido e o 429 indica limite de requisições excedido. Nos testes, a ferramenta devolveu a predição para o dono do registro, devolveu 403 quando o token era de outro usuário e devolveu 404 para um id que não existe, o que confirma que a verificação de ownership da API continua valendo quando o acesso parte do agente.

As instruções do agente ganharam um parágrafo dizendo quando usar a nova ferramenta, que ela exige o id e que o agente não pode inventar dados da predição quando a ferramenta retorna erro.

## Memória persistente com SQLiteSession

No TP4 o histórico da conversa era montado manualmente com `result.to_input_list()` e se perdia ao final do processo. No TP5 o `demo_agent.py` passou a usar `SQLiteSession("cliente-demo", "agent_sessions.db")`. A sessão é passada ao `Runner.run` pelo parâmetro `session`, e o SDK passa a buscar o histórico antes de cada turno e a gravar os novos itens depois dele, sem nenhuma manipulação manual de mensagens.

O caminho do arquivo é o que torna a memória persistente. Sem ele a `SQLiteSession` trabalha em memória e o histórico desaparece quando o programa termina.

A demonstração é dividida em duas execuções independentes do programa. Na parte 1 a sessão é limpa, o cliente relata uma cobrança duplicada, o agente chama `classify_customer_intent`, e em seguida o cliente pede a consulta de uma predição, o que leva o agente a chamar `buscar_predicao`. Na parte 2, em um processo novo, a sessão é aberta com o mesmo id e o mesmo arquivo. O programa recuperou 10 itens gravados antes do primeiro turno, entre mensagens, chamadas de ferramenta e retornos. O cliente pergunta qual foi a classificação do problema relatado antes e qual era a predição consultada, e o agente responde as duas perguntas corretamente sem chamar nenhuma ferramenta, usando apenas o histórico recuperado do `agent_sessions.db`. A transcrição completa das duas partes está em `conversation_demo.txt`.

## Exercício 2 com tool_use_behavior e tool_choice

As duas configurações foram criadas com `support_agent.clone()`, o que mantém as mesmas ferramentas e as mesmas instruções e isola a diferença de comportamento.

| Agente | Configuração |
|---|---|
| `support_agent` | Padrão, com `tool_use_behavior="run_llm_again"` e sem `tool_choice` |
| `support_agent_stop_on_first_tool` | `tool_use_behavior="stop_on_first_tool"` |
| `support_agent_tool_choice` | `ModelSettings(tool_choice="buscar_predicao", parallel_tool_calls=False)` |

O `demo_tool_behavior.py` roda quatro execuções, cada uma sem histórico, para que uma não influencie a outra. Os resultados abaixo são da execução registrada em `tool_behavior_demo.txt`.

| Execução | Configuração | Ferramentas chamadas | Respostas do modelo | final_output veio da ferramenta |
|---|---|---|---|---|
| A1 | Padrão | `classify_customer_intent` | 2 | não |
| A2 | `stop_on_first_tool` | `classify_customer_intent` | 1 | sim |
| B1 | Sem `tool_choice` | `classify_customer_intent` e `buscar_predicao` | 3 | não |
| B2 | `tool_choice="buscar_predicao"` | `buscar_predicao` | 2 | não |

### Diferença entre o comportamento padrão e o stop_on_first_tool

A1 e A2 recebem a mesma mensagem, um cliente pedindo a classificação de um ticket sobre quedas de internet. No comportamento padrão o ciclo tem duas idas ao modelo. Na primeira o modelo decide chamar `classify_customer_intent`, e depois que a ferramenta responde o resultado volta para o modelo, que escreve uma resposta em linguagem natural, com a intenção prevista e o aviso de que o classificador tem baixa precisão.

Com `stop_on_first_tool` o ciclo termina assim que a primeira ferramenta responde. Houve uma única ida ao modelo, e o `final_output` foi exatamente o JSON devolvido pela API, com `intent`, `probability` e `probabilities`. A resposta fica mais rápida e consome menos tokens, mas perde a camada de interpretação do agente. O cliente recebeu os números de probabilidade sem o aviso de que eles não representam confiança real, coisa que as instruções do agente proíbem e que só é aplicada quando o modelo volta a escrever a resposta. Essa configuração faz sentido quando quem consome a saída é outro sistema, e não quando a resposta vai direto para o cliente.

### Diferença entre deixar o modelo escolher e forçar com tool_choice

B1 e B2 recebem a mesma mensagem, um cliente relatando um pedido danificado e citando o id de uma predição anterior apenas como referência. Sem `tool_choice` o modelo escolheu sozinho chamar as duas ferramentas, classificando o problema novo e consultando a predição citada, o que exigiu três idas ao modelo.

Com `tool_choice="buscar_predicao"` o modelo foi obrigado a usar essa ferramenta na primeira ação e não chamou `classify_customer_intent`, mesmo sendo a ferramenta adequada para um problema novo. Depois da chamada o SDK aplica o `reset_tool_choice`, que vale `True` por padrão e devolve o `tool_choice` para automático. Isso impede que o agente fique preso chamando a mesma ferramenta indefinidamente, e por isso a segunda ida ao modelo produziu a resposta final em texto.

### Comportamento do tool_choice na Groq

Na primeira tentativa do B2, o agente forçado tinha apenas o `tool_choice` configurado. O modelo tentou chamar `classify_customer_intent` e a Groq recusou a requisição com erro 400, informando que a ferramenta chamada não correspondia ao `tool_choice` exigido. O registro está em `tool_behavior_demo_erro_groq.txt`. Isso mostra que, na Groq, o `tool_choice` não restringe a geração do modelo, e sim valida a resposta no servidor depois que ela é produzida. Quando o modelo desobedece, a execução inteira falha em vez de ser corrigida.

Para alinhar o modelo à exigência, o agente forçado recebeu `parallel_tool_calls=False`, que impede chamadas simultâneas, e um parágrafo extra nas instruções dizendo que a primeira ação deve ser apenas `buscar_predicao`. Com isso o B2 passou a funcionar. A lição prática é que, nesse provedor, o `tool_choice` funciona como uma garantia de que a ferramenta errada nunca será executada, mas precisa estar coerente com as instruções para não gerar falhas.

## Contrato das rotas usadas pelas ferramentas

| Ferramenta | Rota | Corpo ou parâmetro | Resposta |
|---|---|---|---|
| `classify_customer_intent` | `POST /classify` | `{"text": "..."}` com 1 a 2000 caracteres | `intent`, `probability` e `probabilities` |
| `buscar_predicao` | `GET /predictions/{id}` | `id` no formato UUID | `prediction_id`, `text` e `intention` |

As duas rotas exigem `Authorization: Bearer <JWT>` de um usuário com perfil admin ou default.

## Limitações conhecidas

O classificador da rota `/classify` tem desempenho próximo ao acaso, com acurácia em torno de 20% e ROC AUC em torno de 0,5, e a probabilidade retornada não deve ser lida como confiança real. Por isso as instruções exigem que o agente apresente a intenção como uma previsão experimental sujeita a validação humana.

A rota `POST /predictions/predict` ainda sorteia a intenção gravada em cada predição. A ferramenta `buscar_predicao` devolve fielmente o que está no banco, então a intenção consultada pode não ter relação com o texto, como aparece nas demonstrações. O agente percebeu essa inconsistência e avisou o cliente de que o registro precisava de revisão humana.