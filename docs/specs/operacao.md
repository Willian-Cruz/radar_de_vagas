# Especificação — Operação: ciclo da execução, logs, erros, retry e volume

**Status:** **Aprovada pelo responsável em 14/12/2026** (decisões O1 a O5, como propostas). Refere-se às decisões adicionais A2 (logs, retry e rate limit) e A3 (volume e retenção). Os números de retry e a estimativa de volume continuam a ser fixados e medidos na Etapa 7. Nada aqui foi implementado.
**Base:** `implementation-baseline.md` (seções 4.2, 6 e 8, esta em rascunho aprovado), `product-definition.md` (seção 9), ADR-0002 e `proposta-modelagem-dados-v2.md`.

---

## 1. Ciclo de vida de uma execução (Etapa 4)

Ordem proposta, em execução sequencial (um coletor por vez):

| Passo | Ação | Persistência |
|---|---|---|
| 1 | Validar o ambiente (`APP_ENV`) e abrir a conexão | — |
| 2 | Localizar ou criar a fonte em `fontes_coleta` | Transação própria |
| 3 | Criar a execução com status `em_execucao`, ambiente, versão do código e parâmetros | **Commit imediato**, em transação própria |
| 4 | Pedir os registros ao coletor | — |
| 5 | Para cada registro: validar e gravar (oportunidade nova ou observação) | Uma transação curta (savepoint) por registro |
| 6 | Atualizar contadores e finalizar a execução (`sucesso`, `parcial` ou `falha`) com `fim_em` | Transação própria |

Propriedades desejadas:

- **A execução é registrada antes da coleta.** Se o processo morrer entre os passos 3 e 6, a linha permanece `em_execucao` e a falha fica visível.
- **Isolamento por registro:** a falha ao gravar um registro desfaz só aquele registro; o erro é contado e descrito.
- **Idempotência:** repetir a mesma execução não duplica dados (`UNIQUE (oportunidade_id, execucao_id)`).
- **Execução órfã:** uma execução `em_execucao` antiga é tratada como falha por um procedimento explícito e manual, nunca automaticamente. *(Decisão O4.)*
- **Sem paralelismo** nesta fase (baseline 4.2).

Regra de gravação por registro (ADR-0002 e proposta v2, seção 6): oportunidade inexistente é inserida com sua primeira observação sem payload; oportunidade existente recebe uma observação, com o payload completo apenas quando o hash difere do da observação anterior.

---

## 2. Logs

Biblioteca padrão `logging` do Python, sem dependência nova.

| Aspecto | Proposta |
|---|---|
| Formato | Linha de texto com pares `chave=valor` (legível no terminal e fácil de filtrar) |
| Campos comuns | `execucao_id`, `fonte`, `evento` |
| Eventos mínimos | `execucao_iniciada`, `registro_rejeitado`, `registro_falhou`, `coleta_falhou`, `execucao_finalizada` |
| Contagens finais | `total_coletadas`, `total_persistidas`, `rejeitados`, `duracao_s` |
| Níveis | `INFO` para o fluxo normal, `WARNING` para rejeições, `ERROR` para falhas |

**Nunca** registrar em log: credenciais, a URL de conexão, o conteúdo de `payload_original` ou dados pessoais de recrutadores. Rejeições registram posição e código, não o conteúdo.

O formato definitivo e eventual saída em JSON ficam para depois da Etapa 6 (decisão O1).

---

## 3. Classificação de erros

| Origem | Exemplo | Tratamento | Registro na execução |
|---|---|---|---|
| Registro inválido | Falta identificador | Rejeita o registro, segue | Contagem em `observacoes`/`erro_resumo` e log `WARNING` |
| Falha ao gravar um registro | Violação de constraint | Desfaz o registro, segue | Contagem e log `ERROR` |
| Falha da coleta | Fonte indisponível, fixture ilegível | Interrompe | Status `falha`, `erro_resumo` com categoria |
| Falha de infraestrutura | Banco indisponível | Interrompe; se possível, finaliza a execução como `falha` | `erro_resumo`; se o banco não responder, apenas log |
| Erro de programação | Exceção inesperada | Interrompe, **não é engolida** | `falha` com o tipo da exceção; traceback no log |

`erro_resumo` contém categoria e mensagem curta, sem dados do registro. Mapeamento de status: ver `contrato-coletor.md`, seção 6.

---

## 4. Retry, backoff e rate limit (fontes reais, Etapa 7)

Não se aplica ao coletor sintético. Proposta para a avaliação de fontes reais, **sujeita à documentação de cada fonte**, que prevalece:

| Item | Proposta |
|---|---|
| O que repetir | Somente falhas transitórias: timeout, erro de conexão, HTTP 429 e 5xx |
| Número de tentativas | No máximo 3 por requisição |
| Espera entre tentativas | Exponencial com variação aleatória; respeitar `Retry-After` quando existir |
| O que não repetir | Respostas 4xx (exceto 429), erros de autenticação e respostas inválidas |
| Timeout | Definido por requisição, nunca ilimitado |
| Rate limit | O limite documentado da fonte, registrado no cadastro de fontes; na ausência de informação, o ritmo mais conservador entre os sugeridos pela fonte e o definido pelo responsável |
| Parada | Se os limites forem excedidos repetidamente, a coleta é interrompida com `limite_excedido` |

Os números exatos (tentativas, esperas, ritmo) são parâmetros a fixar na Etapa 7, por fonte (decisão O2).

---

## 5. Estimativa de volume e retenção (A3)

**Atenção:** os números abaixo são **hipóteses ilustrativas**, não medições. Devem ser substituídos pelos valores observados na primeira coleta real.

Hipóteses: uma execução por dia; tamanho médio do payload de 8 KB; cada observação sem payload ocupa cerca de 250 bytes (linha mais índices); 5% das vagas ativas são novas por dia; 2% mudam de conteúdo por dia; 30 dias.

| Vagas ativas por execução | Observações por mês | Payload só na mudança (proposta v2) | Payload em toda observação |
|---|---|---|---|
| 1.000 | 30.000 | ≈ 24 MB | ≈ 252 MB |
| 5.000 | 150.000 | ≈ 122 MB | ≈ 1,26 GB |
| 20.000 | 600.000 | ≈ 486 MB | ≈ 5,04 GB |

Cálculo para a coluna do meio: observações × 250 B + novas vagas × 8 KB + mudanças × 8 KB. Para a última coluna: observações × 8 KB + novas vagas × 8 KB.

Leitura: guardar o payload só quando muda reduz o crescimento em cerca de dez vezes nas hipóteses acima, o que sustenta a decisão 3 da proposta v2. A compressão automática do JSONB (TOAST) tende a reduzir ainda mais os valores reais.

Retenção:

- O produto determina que registros históricos **não são excluídos automaticamente**. Não há política de expurgo nesta fase.
- Backup e recuperação são definidos na preparação de PROD (Etapa 11).
- A revisão da estimativa com dados reais é uma tarefa da Etapa 7.

---

## 6. Segurança operacional

- Credenciais apenas em variáveis de ambiente (ADR-0003 e ADR-0004).
- `parametros` e `erro_resumo` nunca recebem credenciais nem dados pessoais.
- Dados sintéticos nunca entram em PROD: o pipeline recusa executar uma fonte `sintetica` com `APP_ENV=prod`, coberto por teste (proposta v2, seção 3.1).
- O pipeline não executa DDL nem migrations; migrations são um passo separado e autorizado.

---

## 7. Decisões a aprovar

| # | Decisão | Proposta |
|---|---|---|
| O1 | Formato de log `chave=valor` com `logging` padrão; JSON só depois da Etapa 6 | Sim |
| O2 | Valores de retry, backoff, timeout e rate limit fixados por fonte na Etapa 7 | Sim |
| O3 | A execução é registrada com commit imediato, antes da coleta | Sim |
| O4 | Execução órfã (`em_execucao` antiga) é tratada por procedimento manual explícito | Sim |
| O5 | Os números da seção 5 permanecem ilustrativos até a primeira coleta real | Sim |
