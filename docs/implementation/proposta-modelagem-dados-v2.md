# Proposta de Modelagem de Dados — v2

**Status:** **Aprovada pelo responsável em 14/12/2026 (portão G4), com as 8 decisões da seção 8 conforme recomendado.** A aplicação da migration no banco DEV exige autorização específica.
**Etapa:** 2 — Persistência (correções pós-auditoria), Bloco 4, passo 1
**Base:** `proposta-modelagem-dados.md` (v1, implementada na migration `62166d91d15c`) e ADR-0002 (direção aceita em 14/12/2026).
**Banco alvo:** PostgreSQL 18.6; migration nova encadeada em `62166d91d15c` (a migration existente não é editada).

---

## 1. Objetivo

Corrigir, antes da Etapa 4 (pipeline), as lacunas do modelo v1 identificadas na auditoria de 14/12/2026:

| Lacuna | Resposta na v2 |
|---|---|
| Não há como diferenciar dado sintético de real (princípio 7 do produto; Etapa 3 do roadmap) | Coluna `fontes_coleta.sintetica` e coluna `execucoes_pipeline.ambiente` |
| A execução só pode ser registrada ao final; falhas no meio do processo não deixam rastro | Status `em_execucao` e invariante entre status e `fim_em` |
| Faltam dados de rastreio da execução | `versao_codigo`, `parametros`, `erro_resumo` |
| Sem chave de identidade, a coleta diária reinsere todas as vagas | `UNIQUE (fonte_coleta_id, fonte_id_externa)` em `oportunidades` |
| Não há histórico por execução (produto §7 e §8; necessário para a regra de encerramento) | Nova tabela append-only `observacoes_oportunidade` |

Fora do escopo desta proposta (permanecem pendentes): deduplicação **entre fontes** (D3), critérios de encerramento (D5), normalização de cargos, salários, skills e localização (D6 a D9), classificação por área (A4).

---

## 2. Visão geral do modelo v2

```
fontes_coleta (1) ----< (N) execucoes_pipeline (1) ----< (N) observacoes_oportunidade
      |                              ^                               ^
      |                              | (primeira execução)           |
      +-------< (N) oportunidades ---+                               |
                        (1) -------------------------------------< (N)
```

Quatro tabelas. A tabela nova é `observacoes_oportunidade`. Todos os relacionamentos que envolvem fonte e execução usam chave estrangeira composta, para que o banco impeça combinar uma oportunidade de uma fonte com uma execução de outra.

---

## 3. Alterações por tabela

### 3.1. `fontes_coleta`

| Alteração | Detalhe |
|---|---|
| `+ sintetica BOOLEAN NOT NULL DEFAULT FALSE` | Indica que a fonte é uma fixture sintética. Fontes reais ficam com `FALSE`. |

A regra "dado sintético nunca entra em PROD" é aplicada pelo pipeline (Etapa 4) e coberta por teste, com base em `APP_ENV` (ADR-0004). Não é uma constraint de banco, pois exigiria cruzar ambientes.

### 3.2. `execucoes_pipeline`

| Alteração | Detalhe |
|---|---|
| `status`: CHECK passa a `('em_execucao','sucesso','falha','parcial')` | Permite registrar a execução no início. |
| `+ ambiente TEXT NOT NULL`, CHECK `('dev','test','prod')` | Ambiente em que a execução rodou (`APP_ENV`). |
| `+ versao_codigo TEXT NULL` | Identificador da versão do código (por exemplo, hash do commit). `NULL` quando indisponível. |
| `+ parametros JSONB NULL` | Parâmetros da execução (por exemplo, termos de busca). Nunca credenciais. |
| `+ erro_resumo TEXT NULL` | Resumo estruturado do erro quando o status é `falha` ou `parcial`. `observacoes` continua existindo para notas livres. |
| `inicio_em`: `DEFAULT NOW()` | A coluna continua `NOT NULL`. |
| CHECK `fim_em IS NULL OR fim_em >= inicio_em` | Coerência temporal. |
| CHECK `total_persistidas <= total_coletadas` | Não se persiste mais do que se coletou. |
| CHECK `(status = 'em_execucao') = (fim_em IS NULL)` | Execução em andamento não tem fim; execução finalizada tem. |

Semântica dos contadores: `total_coletadas` é o número de registros entregues pelo coletor; `total_persistidas` é o número de registros gravados (oportunidade nova ou observação). A diferença corresponde a registros rejeitados pela validação, que devem estar descritos em `erro_resumo` ou `observacoes`.

### 3.3. `oportunidades`

| Alteração | Detalhe |
|---|---|
| `execucao_id` → **`primeira_execucao_id`** (renomeada) | Execução em que a oportunidade foi vista pela primeira vez. O nome atual induz a erro quando uma vaga é vista em muitas execuções. A FK composta e o índice são renomeados junto. |
| `fonte_id_externa`: passa a `NOT NULL` | Identificador da vaga na fonte; é a chave de identidade técnica. Se a fonte não oferecer identificador, o coletor deriva um a partir do link canônico (ver seção 6). |
| `+ UNIQUE (fonte_coleta_id, fonte_id_externa)` | Identidade técnica **dentro da mesma fonte**. |
| `+ UNIQUE (id, fonte_coleta_id)` | Necessária para a FK composta de `observacoes_oportunidade`. |
| `payload_original` | Permanece `JSONB NOT NULL` e passa a representar o **primeiro** payload recebido. Não é sobrescrito. |
| `ciclo_vida`, `atualizado_em` | Sem mudança estrutural. `atualizado_em` é preenchido pelo modelo ORM (`onupdate`) quando campos tratados mudam. |

A coluna `payload_hash` prevista no plano original **não** é criada em `oportunidades`: o hash do último payload visto é obtido da observação mais recente, o que evita dado duplicado e risco de divergência.

### 3.4. `observacoes_oportunidade` (nova)

Registro append-only de cada vez que uma oportunidade é vista em uma execução.

| Coluna | Tipo | Nulo? | Restrição | Observação |
|---|---|---|---|---|
| `id` | `SERIAL` | Não | PK | |
| `oportunidade_id` | `INTEGER` | Não | FK composta | Oportunidade observada. |
| `execucao_id` | `INTEGER` | Não | FK composta | Execução que a observou. |
| `fonte_coleta_id` | `INTEGER` | Não | FK composta | Fonte; deve ser a mesma da oportunidade e da execução. |
| `observado_em` | `TIMESTAMPTZ` | Não | `DEFAULT NOW()` | Momento da observação, em UTC. |
| `payload_hash` | `TEXT` | Não | CHECK `~ '^[0-9a-f]{64}$'` | SHA-256 em hexadecimal do payload recebido (ver seção 5). |
| `payload_original` | `JSONB` | Sim | — | Payload completo, gravado **somente quando o hash difere do da observação anterior** da mesma oportunidade. |

Restrições:

- `FOREIGN KEY (oportunidade_id, fonte_coleta_id) → oportunidades (id, fonte_coleta_id)`.
- `FOREIGN KEY (execucao_id, fonte_coleta_id) → execucoes_pipeline (id, fonte_coleta_id)`.
- `UNIQUE (oportunidade_id, execucao_id)`: uma oportunidade é observada no máximo uma vez por execução, o que torna a repetição de uma mesma execução idempotente.
- Exclusão: `ON DELETE RESTRICT` (padrão), em linha com "registros históricos não serão excluídos automaticamente".

Índices: o `UNIQUE (oportunidade_id, execucao_id)` já cobre consultas por oportunidade. Acrescenta-se `ix_observacoes_oportunidade_execucao_id` em `execucao_id` (consultas por execução). Nenhum outro índice é proposto.

Imutabilidade: as observações não são atualizadas nem excluídas pela aplicação. A proposta **não** usa trigger para forçar isso, para manter o modelo simples; a regra fica documentada e coberta por teste de integração.

---

## 4. Como reconstruir o histórico

- **Presença por execução:** uma linha em `observacoes_oportunidade` por (oportunidade, execução). A ausência de linha em uma execução bem-sucedida significa "não vista" naquela execução. Base para a regra de encerramento (D5, ainda pendente).
- **Payload em um momento *t*:** o `payload_original` da observação mais recente com `observado_em <= t` e `payload_original IS NOT NULL`; se não houver, o `payload_original` da própria oportunidade (primeiro payload).
- **Primeira e última vez vista:** `MIN` e `MAX` de `observado_em` por oportunidade.

A **primeira** observação de uma oportunidade grava `payload_hash` e deixa `payload_original` como `NULL`, pois o conteúdo é idêntico ao `payload_original` da oportunidade. Isso evita guardar o primeiro payload duas vezes.

---

## 5. Hash do payload

O hash é calculado pela aplicação antes de gravar: SHA-256 do JSON canônico do payload recebido (chaves ordenadas, sem espaços supérfluos, UTF-8). Como o `JSONB` normaliza o documento, o hash precisa ser calculado sobre o dado recebido, e não relido do banco. A função fica no pipeline (Etapa 4) e terá testes próprios.

---

## 6. Regra de gravação esperada na Etapa 4 (informativa)

Para cada registro entregue pelo coletor, dentro da execução em andamento:

1. Valida o registro (campos mínimos e `fonte_id_externa`). Inválido: conta como rejeitado.
2. Busca a oportunidade por `(fonte_coleta_id, fonte_id_externa)`.
3. **Não existe:** insere a oportunidade (`primeira_execucao_id` = execução atual) e a primeira observação (`payload_original` nulo).
4. **Existe:** compara o hash com o da observação mais recente. Insere a observação; inclui o payload completo só se o hash mudou. Atualiza os campos tratados e `atualizado_em` se a mudança for relevante.
5. Repetir a mesma execução não duplica nada (`UNIQUE (oportunidade_id, execucao_id)`).

Se a fonte não oferecer identificador estável, o coletor deriva `fonte_id_externa` do link canônico da vaga. Isso não inventa dado: o valor vem do registro recebido. Registro sem identificador e sem link é rejeitado e contabilizado.

---

## 7. Plano de migration (somente após aprovação)

Nova revisão encadeada em `62166d91d15c`, escrita à mão e conferida com `alembic check`:

1. Adicionar `fontes_coleta.sintetica`.
2. Recriar o CHECK de `status` e adicionar as colunas e CHECKs de `execucoes_pipeline`.
3. Em `oportunidades`: renomear `execucao_id`, a FK composta e o índice; tornar `fonte_id_externa` `NOT NULL`; criar os dois `UNIQUE`.
4. Criar `observacoes_oportunidade`, suas constraints e índice.
5. `downgrade` reverte na ordem inversa.

**Pré-condição:** as colunas `NOT NULL` novas (`ambiente`, `fonte_id_externa`) exigem tabelas vazias. Hoje não há coletor nem dados, mas a contagem de linhas será verificada antes de qualquer aplicação. A migration é aplicada primeiro no banco de teste (`radar_vagas_test`), com `upgrade`, `check`, `downgrade -1` e `upgrade` novamente. A aplicação no DEV exige autorização específica do responsável.

Também são adicionados `naming_convention` em `Base.metadata` e o `onupdate` em `atualizado_em` nos modelos. Os testes de metadados atuais (`tests/test_persistencia.py`) são ajustados para o novo conjunto de constraints; os testes de integração completos pertencem ao Bloco 5.

---

## 8. Decisões que o responsável precisa confirmar (G4)

| # | Decisão | Recomendação | Alternativa |
|---|---|---|---|
| 1 | Renomear `execucao_id` para `primeira_execucao_id` | Sim: custo baixo agora (tabela vazia, sem código dependente) e evita ambiguidade permanente. | Manter o nome e apenas documentar. |
| 2 | `fonte_id_externa NOT NULL` | Sim: sem identidade técnica a coleta diária duplica vagas. | Manter nulo; vagas sem identificador seriam reinseridas a cada execução. |
| 3 | Payload na observação somente quando o hash muda; primeira observação sem payload | Sim: limita o volume (estimativa de volume, A3, ainda pendente). | Gravar o payload em toda observação (mais simples, mais espaço). |
| 4 | Não criar `payload_hash` em `oportunidades` | Sim: o hash vive nas observações. | Coluna redundante com o hash mais recente. |
| 5 | `ambiente NOT NULL` em `execucoes_pipeline` | Sim: toda execução ocorre em algum ambiente. | Coluna nula para execuções legadas (não existem). |
| 6 | Imutabilidade das observações por convenção e teste, sem trigger | Sim: mantém o modelo simples. | Trigger que bloqueia `UPDATE` e `DELETE`. |
| 7 | Invariante `status`/`fim_em` e CHECKs de coerência dos contadores | Sim. | Validar somente na aplicação. |
| 8 | Deduplicação entre fontes continua manual e fora desta versão | Sim: decisão D3 permanece pendente. | — |

Após a aprovação, o código e a migration são implementados na branch `feat/modelo-v2` e aplicados primeiro no banco de teste (`radar_vagas_test`). A coluna `Recomendação` passou a ser a decisão tomada.
