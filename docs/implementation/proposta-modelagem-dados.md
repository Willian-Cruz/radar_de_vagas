# Proposta de Modelagem de Dados — Radar de Vagas

**Status:** Proposta v1 (implementada na migration `62166d91d15c`). A versão 2, aprovada em 14/12/2026 (G4), está em `proposta-modelagem-dados-v2.md`; até a sua aprovação este documento continua descrevendo o modelo implementado.  
**Etapa:** 2 — Persistência e estrutura inicial do banco  
**Tarefa:** 2.1 — Análise e proposta de modelagem  
**Banco alvo:** PostgreSQL 18.6 (DEV nativo, `radar_vagas_dev`)

---

## 1. Contexto e fontes de requisitos

Esta proposta é baseada exclusivamente nos documentos aprovados do repositório:

- `docs/product/product-definition.md` (Seções 5, 6, 7, 8, 9, 11)
- `docs/implementation/implementation-baseline.md` (Seções 4.3, 6)
- `docs/implementation/implementation-roadmap.md` (Etapa 2)

Campos de interesse confirmados (product-definition.md, Seção 5):

| Categoria | Informações |
|---|---|
| Identificação | Cargo e empresa |
| Localização | Cidade, estado e região |
| Modalidade | Presencial, híbrido ou remoto |
| Senioridade | Estágio, júnior, pleno, sênior e liderança |
| Remuneração | Salário e informações relacionadas |
| Benefícios | Benefícios oferecidos |
| Competências técnicas | Hard skills |
| Competências comportamentais | Soft skills |
| Formação | Escolaridade e qualificações exigidas |
| Experiência | Tempo e tipo de experiência solicitados |
| Certificações | Certificações exigidas ou desejáveis |
| Idiomas | Idiomas e níveis de proficiência solicitados |
| Publicação | Data de publicação da oportunidade |
| Origem | Portal de emprego e link da oportunidade |

Princípios obrigatórios (product-definition.md Seções 6, 9; baseline.md Seção 6):

- Preservar os dados originais recebidos das fontes.
- Identificar a origem de cada registro.
- Registrar timestamps de coleta em UTC.
- Identificar a execução responsável pela coleta.
- Utilizar `NULL` quando apropriado; não preencher ausências artificialmente.
- Não criar estruturas antecipadamente sem necessidade funcional demonstrada.

Decisões pendentes (product-definition.md Seção 11) que NÃO são antecipadas nesta proposta:

- Critérios de deduplicação.
- Estratégia de armazenamento do histórico de alterações.
- Critérios para confirmação do encerramento de oportunidades.
- Regras de normalização de cargos e senioridade.
- Tratamento de salários, periodicidade e benefícios.
- Estratégia de identificação e classificação de hard skills e soft skills.
- Regras de normalização de localização.

---

## 2. Entidades propostas e responsabilidades

| Entidade | Responsabilidade |
|---|---|
| `fontes_coleta` | Cadastro e identificação das fontes de coleta (portais, APIs). |
| `execucoes_pipeline` | Registro de cada execução do pipeline (rastreabilidade de quem coletou, quando e com qual resultado). |
| `oportunidades` | Armazenamento das oportunidades, informações tratadas e payload original. |

A proposta contempla exatamente três tabelas.

---

## 3. Tabelas propostas

### 3.1. `fontes_coleta`

Cadastro das fontes de coleta de dados.

| Coluna | Tipo | Nulo? | Restrição | Observação |
|---|---|---|---|---|
| `id` | `SERIAL` | Não | PK | Identificador da fonte. |
| `nome` | `TEXT` | Não | `UNIQUE` | Nome da fonte (nome do portal ou da API). |
| `tipo` | `TEXT` | Não | `CHECK` | `portal` ou `api`. |
| `url` | `TEXT` | Sim | — | URL base da fonte. |
| `ativo` | `BOOLEAN` | Não | `DEFAULT TRUE` | Indica se a fonte está ativa para coleta. |
| `criado_em` | `TIMESTAMP WITH TIME ZONE` | Não | `DEFAULT NOW()` | Timestamp de criação em UTC. |
| `atualizado_em` | `TIMESTAMP WITH TIME ZONE` | Sim | — | Última atualização do cadastro. |

Justificativa: permite identificar a origem de cada oportunidade e controlar quais fontes estão ativas, conforme exigido pelo baseline (preservar identificação da fonte) e pelo product-definition (coletores independentes por fonte).

---

### 3.2. `execucoes_pipeline`

Registro de cada execução do pipeline de coleta.

| Coluna | Tipo | Nulo? | Restrição | Observação |
|---|---|---|---|---|
| `id` | `SERIAL` | Não | PK | Identificador da execução. |
| `fonte_coleta_id` | `INTEGER` | Não | `FK` → `fontes_coleta(id)` | Fonte coletada nesta execução. |
| `status` | `TEXT` | Não | `CHECK` | `sucesso`, `falha` ou `parcial`. |
| `total_coletadas` | `INTEGER` | Não | `DEFAULT 0` | Quantidade de oportunidades coletadas. |
| `total_persistidas` | `INTEGER` | Não | `DEFAULT 0` | Quantidade de oportunidades persistidas. |
| `inicio_em` | `TIMESTAMP WITH TIME ZONE` | Não | — | Início da execução (UTC). |
| `fim_em` | `TIMESTAMP WITH TIME ZONE` | Sim | — | Término da execução (UTC). |
| `observacoes` | `TEXT` | Sim | — | Erros ou notas da execução. |
| `criado_em` | `TIMESTAMP WITH TIME ZONE` | Não | `DEFAULT NOW()` | Registro de criação (UTC). |

Justificativa: rastreabilidade de execuções, conforme exigido pelo baseline (registrar execução responsável) e product-definition (registrar erros e resultados das execuções). Não armazena credenciais.

---

### 3.3. `oportunidades`

Oportunidade profissional coletada, com campos normalizados e payload original preservado.

| Coluna | Tipo | Nulo? | Restrição | Observação |
|---|---|---|---|---|
| `id` | `SERIAL` | Não | PK | Identificador da oportunidade. |
| `fonte_coleta_id` | `INTEGER` | Não | `FK` → `fontes_coleta(id)` | Fonte de origem da oportunidade. |
| `execucao_id` | `INTEGER` | Não | `FK` (parte de chave composta) → `execucoes_pipeline(id, fonte_coleta_id)` | Execução que coletou este registro. |
| `empresa_nome` | `TEXT` | Sim | — | Nome tratado da empresa. |
| `cargo` | `TEXT` | Sim | — | Cargo da oportunidade. |
| `localizacao` | `TEXT` | Sim | — | Cidade, estado e região (texto livre da fonte). |
| `modalidade` | `TEXT` | Sim | — | Modalidade de trabalho (texto livre da fonte). |
| `senioridade` | `TEXT` | Sim | — | Nível de senioridade (texto livre da fonte). |
| `salario` | `TEXT` | Sim | — | Informação salarial bruta da fonte, preservada em formato textual. |
| `beneficios` | `TEXT[]` | Sim | — | Lista de benefícios oferecidos. |
| `hard_skills` | `TEXT[]` | Sim | — | Competências técnicas exigidas. |
| `soft_skills` | `TEXT[]` | Sim | — | Competências comportamentais exigidas. |
| `escolaridade` | `TEXT` | Sim | — | Escolaridade exigida. |
| `experiencia` | `TEXT` | Sim | — | Tempo e tipo de experiência solicitados. |
| `certificacoes` | `TEXT[]` | Sim | — | Certificações exigidas ou desejáveis. |
| `idiomas` | `TEXT[]` | Sim | — | Idiomas e níveis de proficiência. |
| `data_publicacao` | `DATE` | Sim | — | Data de publicação da oportunidade. |
| `link_oportunidade` | `TEXT` | Sim | — | Link da oportunidade no portal de origem. |
| `fonte_id_externa` | `TEXT` | Sim | — | Identificador externo da oportunidade na fonte (para futura deduplicação). |
| `payload_original` | `JSONB` | Não | — | Payload estruturado recebido da fonte. Preserva o conteúdo de dados, mas não garante preservação byte a byte (espaços, formatação textual, ordem original das chaves e representação exata do JSON são normalizados pelo tipo JSONB). |
| `ciclo_vida` | `TEXT` | Não | `CHECK`, `DEFAULT 'encontrada'` | `encontrada`, `ativa`, `possivelmente_encerrada`, `encerrada`. |
| `criado_em` | `TIMESTAMP WITH TIME ZONE` | Não | `DEFAULT NOW()` | Primeira coleta deste registro (UTC). |
| `atualizado_em` | `TIMESTAMP WITH TIME ZONE` | Sim | — | Última atualização do registro (UTC). |

Justificativa: é a entidade central. Armazena os campos de interesse previstos no product-definition (Seção 5), preserva o payload original em `JSONB` (baseline: preservar dados originais), rastreia fonte e execução, e controla o ciclo de vida (product-definition Seção 7). Campos ausentes permanecem `NULL`.

O nome da empresa é armazenado diretamente em `empresa_nome` (nome tratado), sem tabela de empresas e sem coluna `empresa_id`. O nome exatamente como recebido da fonte permanece preservado dentro de `payload_original`.

O campo `salario` permanece como `TEXT` na camada inicial, sem conversão para tipos numéricos, sem colunas de mínimo, máximo, moeda ou periodicidade, e sem padronização salarial. A interpretação, conversão e padronização são responsabilidade de etapas posteriores de tratamento.

A oportunidade mantém a associação com a execução responsável pela coleta por meio de `execucao_id`. Não há tabela de histórico de coletas, tabela de auditoria, versionamento ou deduplicação automática nesta versão.

---

## 4. Chaves primárias e estrangeiras

| Tabela | Chave primária | Chaves estrangeiras | Restrições adicionais |
|---|---|---|---|
| `fontes_coleta` | `id` | — | — |
| `execucoes_pipeline` | `id` | `fonte_coleta_id` → `fontes_coleta(id)` | `UNIQUE (id, fonte_coleta_id)` |
| `oportunidades` | `id` | `fonte_coleta_id` → `fontes_coleta(id)`<br>`(execucao_id, fonte_coleta_id)` → `execucoes_pipeline(id, fonte_coleta_id)` | — |

A restrição `UNIQUE (id, fonte_coleta_id)` em `execucoes_pipeline` permite que `oportunidades` reference a execução por meio de uma chave estrangeira composta `(execucao_id, fonte_coleta_id) → execucoes_pipeline(id, fonte_coleta_id)`. Isso garante integridade referencial: uma oportunidade não pode apontar para uma execução (`execucao_id`) cuja fonte (`fonte_coleta_id` da execução) seja diferente da fonte declarada na própria oportunidade (`fonte_coleta_id` da oportunidade).

A consistência é imposta pelo banco de dados: qualquer tentativa de inserir ou atualizar uma oportunidade com `fonte_coleta_id` divergente da `fonte_coleta_id` da execução referenciada é rejeitada pela chave estrangeira composta, sem necessidade de tabelas adicionais.

---

## 5. Relacionamentos e cardinalidades

| Relacionamento | Cardinalidade | Descrição |
|---|---|---|
| `fontes_coleta` → `execucoes_pipeline` | 1:N | Uma fonte pode ter várias execuções de pipeline. |
| `fontes_coleta` → `oportunidades` | 1:N | Uma fonte pode gerar várias oportunidades. |
| `execucoes_pipeline` → `oportunidades` | 1:N | Uma execução pode coletar várias oportunidades. |

Não há relacionamentos N:N nesta proposta inicial, conforme o princípio de não criar estruturas antecipadamente.

---

## 6. Restrições e índices considerados necessários

### 6.1. Restrições de integridade (`CHECK`)

| Tabela | Coluna | Valores permitidos | Natureza |
|---|---|---|---|
| `fontes_coleta` | `tipo` | `portal`, `api` | Confirmado (baseline: coletores independentes por fonte) |
| `execucoes_pipeline` | `status` | `sucesso`, `falha`, `parcial` | Recomendação técnica |
| `oportunidades` | `ciclo_vida` | `encontrada`, `ativa`, `possivelmente_encerrada`, `encerrada` | Confirmado (product-definition Seção 7) |

As restrições `CHECK` removidas de `modalidade` e `senioridade` refletem valores listados no product-definition, mas as regras de normalização (mapear valores brutos da fonte para esses valores) são decisão pendente. Não há CHECKs sobre esses campos nesta etapa; valores brutos são preservados como texto e tratados posteriormente.

### 6.2. Índices

| Tabela | Coluna(s) | Tipo | Justificativa |
|---|---|---|---|
| `fontes_coleta` | `nome` | Único (via `UNIQUE`) | Busca por nome da fonte e unicidade do cadastro. |
| `execucoes_pipeline` | `fonte_coleta_id` | B-tree | Junção e filtro de execuções por fonte. |
| `oportunidades` | `fonte_coleta_id` | B-tree | Filtro de oportunidades por fonte de origem. |
| `oportunidades` | `execucao_id` | B-tree | Rastrear oportunidades por execução e integridade com a execução responsável. |

São mantidos somente os índices necessários para relacionamentos e consultas básicas da estrutura inicial. Não são criados índices especulativos nem índices para deduplicação. O índice GIN em `payload_original` não é mantido porque não há necessidade concreta já identificada de consultar campos dentro do JSON original nesta etapa.

Não são propostos índices únicos em `link_oportunidade` ou `fonte_id_externa` porque os critérios de deduplicação são decisão pendente. Não são criados índices para deduplicação.

---

## 7. Tratamento de campos opcionais e `NULL`

Todos os campos descritivos da oportunidade (`cargo`, `localizacao`, `modalidade`, `senioridade`, `salario`, `beneficios`, `hard_skills`, `soft_skills`, `escolaridade`, `experiencia`, `certificacoes`, `idiomas`, `data_publicacao`, `link_oportunidade`, `fonte_id_externa`, `empresa_nome`) são **nullable**.

Razão: o product-definition (Seção 5) afirma que "Nem todas as fontes disponibilizam todos esses campos" e a Seção 9 (princípio 3) determina "Utilizar `NULL` quando apropriado". Nenhum valor fictício é preenchido para ausências.

Campos obrigatórios (`NOT NULL`): `id`, `fonte_coleta_id`, `execucao_id`, `payload_original`, `ciclo_vida`, `criado_em` (e equivalentes nas outras tabelas). O `payload_original` é obrigatório para garantir a preservação dos dados originais, mesmo quando campos normalizados estejam ausentes.

---

## 8. Estratégia para preservar payload original e rastreabilidade

### 8.1. Payload original

A coluna `payload_original` (`JSONB`, não nulo) na tabela `oportunidades` armazena o payload estruturado recebido da fonte. Isso permite:

- Reprocessar dados se as regras de normalização mudarem.
- Auditar o que exatamente foi recebido de cada fonte.
- Preservar campos que ainda não foram mapeados para colunas normalizadas.
- Preservar o nome da empresa exatamente como recebido da fonte.

O tipo `JSONB` preserva o conteúdo estruturado de dados, mas não garante preservação byte a byte do conteúdo original: espaços e formatação textual, a ordem original das chaves e a representação textual exata do JSON são normalizados pelo próprio tipo JSONB. Isso é uma característica do tipo e não é compensada com armazenamento adicional em texto ou outro formato; a coluna permanece como `JSONB NOT NULL`.

### 8.2. Rastreabilidade de origem e execução

Cada oportunidade referencia:

- `fonte_coleta_id`: qual fonte a originou.
- `execucao_id`: qual execução do pipeline a coletou.
- `criado_em`: quando foi coletada pela primeira vez (UTC).

Cada execução referencia:

- `fonte_coleta_id`: qual fonte foi coletada.
- `inicio_em` / `fim_em`: período da execução (UTC).
- `status`: resultado da execução.

Isso atende ao baseline (Seção 6): preservar dados originais, identificar origem, registrar timestamps em UTC e identificar a execução responsável.

### 8.3. Histórico, ciclo de vida e duplicidades

A coluna `ciclo_vida` controla o estágio da oportunidade (`encontrada`, `ativa`, `possivelmente_encerrada`, `encerrada`), conforme product-definition Seção 7.

**Não é proposto** nesta versão:

- Tabela `coletas_oportunidades` ou qualquer tabela de histórico de coletas.
- Tabela de auditoria/histórico de alterações (SCD), pois a "Estratégia de armazenamento do histórico de alterações" é decisão pendente.
- Lógica de deduplicação automática, pois os "Critérios de deduplicação" são decisão pendente. As duplicidades serão identificadas e tratadas manualmente pelo responsável.
- Lógica automática de encerramento de vagas, pois os "Critérios para confirmação do encerramento" são decisão pendente.

O modelo mantém a associação da oportunidade com a execução responsável pela coleta por meio de `execucao_id`. Os registros históricos não serão excluídos automaticamente (product-definition Seção 7).

A semelhança entre salário, descrição, cargo ou demais informações não será suficiente para identificar automaticamente uma duplicidade.

---

## 9. Pontos que dependem de decisão do responsável

| Ponto | Por que depende de decisão | Impacto na modelagem |
|---|---|---|
| Critérios de deduplicação | product-definition Seção 11 | Pode exigir `UNIQUE` em `fonte_id_externa` + `fonte_coleta_id`, ou tabela de deduplicação separada. Não será implementado automaticamente nesta versão. |
| Estratégia de histórico de alterações | product-definition Seção 11 | Pode exigir tabela de auditoria ou versionamento de oportunidades. |
| Critérios de encerramento de vagas | product-definition Seção 11 | Pode exigir colunas ou lógica adicional no `ciclo_vida`. |
| Regras de normalização de cargos/senioridade | product-definition Seção 11 | Pode afetar se as restrições `CHECK` em `modalidade`/`senioridade` são aplicadas. |
| Tratamento de salários e benefícios | product-definition Seção 11 | `salario` permanece como `TEXT` nesta versão; conversão e padronização são de etapas posteriores. |
| Classificação de hard/soft skills | product-definition Seção 11 | Pode exigir tabelas normalizadas de skills em vez de `TEXT[]`. |
| Primeiro portal a integrar | product-definition Seção 11 | Define a primeira linha em `fontes_coleta`, mas não altera o modelo. |

---

## 10. Justificativa objetiva por tabela

| Tabela | Por que é necessária |
|---|---|
| `fontes_coleta` | Obrigatório para identificar a origem de cada registro (baseline e product-definition). Suporta coletores independentes. |
| `execucoes_pipeline` | Obrigatório para rastrear quem coletou, quando e com qual resultado (baseline e product-definition). |
| `oportunidades` | Entidade central do projeto; armazena os campos de interesse, preserva payload original e controla ciclo de vida. |

Total de tabelas: três.

---

## 11. Resumo do modelo (texto)

```
fontes_coleta (1) ----< (N) execucoes_pipeline (1) ----< (N) oportunidades
        |                                                   ^
        |                                                   |
        | (1) ----< (N)                                     |
        v                                                   |
fontes_coleta ----------------------------------------------+
        (1) ----< (N)

oportunidades -> fonte_coleta_id (N:1 fontes_coleta)
oportunidades -> execucao_id (N:1 execucoes_pipeline)
oportunidades possui payload_original (JSONB) e ciclo_vida
```

---

## 12. Requisitos confirmados vs recomendações técnicas

### Confirmados (baseados em documentos aprovados)

- Estrutura das 3 tabelas com as colunas listadas (`fontes_coleta`, `execucoes_pipeline`, `oportunidades`).
- Tipos PostgreSQL (`SERIAL`, `TEXT`, `TEXT[]`, `JSONB`, `DATE`, `TIMESTAMP WITH TIME ZONE`).
- Chaves estrangeiras entre as 3 tabelas.
- `payload_original` como `JSONB` não nulo.
- `NULL` para campos ausentes; nenhum valor fictício.
- `ciclo_vida` com os 4 valores do product-definition.
- `criado_em` em UTC em todas as tabelas.
- `empresa_nome` (`TEXT`, nullable) em `oportunidades`, sem tabela `empresas` e sem `empresa_id`.
- `salario` como `TEXT` na camada inicial, sem conversão ou padronização.
- Associação da oportunidade com a execução responsável por `execucao_id`.
- Não há tabela de histórico de coletas, auditoria, versionamento ou deduplicação automática.

### Recomendações técnicas (a validar com o responsável)

- Restrições `CHECK` em `tipo`, `status` e `ciclo_vida` (`modalidade` e `senioridade` removidas nesta etapa; aguardam regras de normalização).
- Índices listados na Seção 6.2.
- Uso de `TEXT[]` para listas (benefícios, skills, idiomas, certificações).

### Decisões aplicadas nesta revisão

- Não criação da tabela `empresas`.
- Remoção de `empresa_id` e `empresa_nome_original` de `oportunidades`.
- Criação de `empresa_nome TEXT` nullable em `oportunidades`.
- Preservação do nome original da empresa dentro de `payload_original`.
- Manutenção de `salario TEXT` sem conversão.
- Não criação de tabela `coletas_oportunidades`.
- Não implementação de deduplicação automática.
- Quantidade total de tabelas: três.

---

**Próxima ação:** aguardar revisão e aprovação desta modelagem pelo responsável antes de iniciar a implementação (SQLAlchemy, Alembic, migrations e DDL no banco DEV). Nenhuma tabela será criada antes da aprovação.
