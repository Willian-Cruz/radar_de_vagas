# Active Task — Radar de Vagas

**Status:** Etapa 4 concluída e mesclada na `main` pelo PR nº 3 (24/12/2026), com CI aprovado; aguardando definição da próxima etapa (Etapa 5, CLI)
**Etapa:** Etapa 4 — Pipeline mínimo e persistência ponta a ponta
**Tarefa atual:** pipeline sequencial do coletor sintético ao banco DEV
**Responsável pelas decisões:** Responsável pelo projeto

---

## 1. Objetivo do plano de correção de 14/12/2026 (concluído)

Corrigir as lacunas identificadas na auditoria de 14/12/2026 antes de iniciar a Etapa 3, sem ampliar escopo e sem alterar PROD.

O plano de correção está organizado em blocos, cada um em sua própria branch. Nenhum commit, push ou operação de banco é realizado sem autorização explícita do responsável.

| Bloco | Branch | Situação |
|---|---|---|
| 0. Saneamento Git e baseline | `chore/saneamento-docs` | Documentação ajustada; baseline aprovado em 14/12/2026; commitado em `a9ba764` (junto com o Bloco 1) |
| 1. Documentação de decisões e governança | `docs/governanca-decisoes` | Documentos criados; ADRs aprovados em 14/12/2026 (G2); commitado em `a9ba764` |
| 2. Ferramental e CI | `chore/tooling-ci` | Commitado em `ab30fac`; CI executado pela primeira vez em 19/12/2026 (PR nº 1), com sucesso |
| 3. Segurança de ambiente | `feat/seguranca-ambiente` | Commitado em `9cc6512`; validado no banco de teste |
| 4. Modelo v2 | `feat/modelo-v2` | Commitado em `332a70d` (migration `5737f35a0ea1`); validado no banco de teste; migration aplicada no DEV em 14/12/2026 |
| 5. Testes de integração reais | `test/integracao-persistencia` | Commitado em `4a610cd`; 85 testes passam |
| 6. Especificações para a Etapa 3 | `docs/specs-etapa-3` | Commitado em `8d8e507`; decisões C, E e O aprovadas em 14/12/2026 |
| 7. Limpeza menor | `chore/limpeza` | Commitado em `ad627c5`; aprovações e migration no DEV registradas em `a65f0ec` |

### Decisões do responsável registradas

- Histórico por execução: tabela append-only de observações (opção B). Pendente de proposta formal e aprovação (Bloco 4).
- DEV usa PostgreSQL nativo, instalado na máquina de desenvolvimento.
- Uma branch por bloco; o responsável autoriza cada commit e push.

---

## 2. Situação atual

**Repositório:** `Willian-Cruz/radar_de_vagas` (remoto `origin`, público)  
**Branch padrão:** `main`  
**Commit de referência:** `2b533b9` — `Merge pull request #4 from Willian-Cruz/docs/registra-ci-pr-3`  
**Branch de trabalho:** nenhuma em andamento

### Estado do Git

- A `main` contém o código. O PR nº 1 (`fix/auditoria` para a `main`) foi mesclado pelo responsável em 19/12/2026, com commit de merge.
- O CI passou no PR (`315cc54` e `b521ead`) e na `main` após o merge (`896ed7a`, execução 50522528679).
- O PR nº 2 (`feat/coletor-sintetico` para a `main`) foi mesclado pelo responsável em 19/12/2026, com commit de merge (`7ba64ff`). O CI passou no PR (`386e9b1`) e na `main` após o merge (execução CI nº 6).
- O PR nº 3 (`feat/pipeline-minimo` para a `main`) foi mesclado em 24/12/2026 (19:09 UTC), com commit de merge (`e1252d0`). O CI passou no PR (execução 51649845687, commit `d3c9d3c`, job `qualidade-e-testes`) e na `main` após o merge (execução 51650185130, commit `e1252d0`).
- O PR nº 4 (`docs/registra-ci-pr-3` para a `main`, somente este arquivo) foi mesclado em 24/12/2026 (19:14 UTC), com commit de merge (`2b533b9`). O CI passou no PR (execução 51650722512, commit `0983e3d`) e na `main` após o merge (execução 51650857533, commit `2b533b9`).
- As branches dos blocos, `fix/auditoria`, `feat/coletor-sintetico`, `feat/pipeline-minimo` e `docs/registra-ci-pr-3` estavam contidas na `main`.
- **Limpeza de branches (24/12/2026, autorizada pelo responsável):** excluídas as 2 branches locais mescladas (`docs/registra-ci-pr-3` e `feat/pipeline-minimo`, com `git branch -d`) e as 12 remotas mescladas (`chore/limpeza`, `chore/saneamento-docs`, `chore/tooling-ci`, `docs/governanca-decisoes`, `docs/registra-ci-pr-3`, `docs/specs-etapa-3`, `feat/coletor-sintetico`, `feat/modelo-v2`, `feat/pipeline-minimo`, `feat/seguranca-ambiente`, `fix/auditoria` e `test/integracao-persistencia`). Antes, conferido que todas estavam contidas na `origin/main` e que não havia PR aberto. Resta apenas a `main`, no remoto e no local (`git ls-remote --heads origin`: só `main`, em `2b533b9`).

---

## 3. Bloco 0 — Saneamento Git e documentação

**Status:** Em andamento.

### Realizado

- [x] Branch `chore/saneamento-docs` criada a partir de `main`, preservando as alterações existentes.
- [x] Documentação alinhada ao PostgreSQL nativo em DEV (baseline, roadmap, README e este arquivo).
- [x] Baseline: tabela de tecnologias ajustada; acrescentada a nota de que o PostgreSQL de DEV é instalado nativamente.
- [x] Baseline: frase truncada da seção 6 completada e seções 7 a 10 redigidas como **rascunho proposto**, derivado de `AGENTS.md`, roadmap e product-definition.
- [x] Roadmap: Etapa 1 passa a prever PostgreSQL local nativo.
- [x] `active-task.md` reorganizado (numeração única, sem itens contraditórios).

### Pendente

- [x] Aprovação do responsável sobre o texto restaurado do baseline (portão G1), em 14/12/2026.
- [ ] Registro formal da aprovação da modelagem em `proposta-modelagem-dados.md` (o responsável ainda não confirmou a aprovação).
- [x] Autorização para commitar a Etapa 2 e os Blocos 0 a 2, concedida em 14/12/2026.

### Não validado

- Os arquivos alterados foram revisados apenas por diff e busca textual; não há teste automatizado para documentação.

---

## 4. Histórico da Etapa 0 — Auditoria e alinhamento

**Status:** Concluída.

A auditoria confirmou que a documentação necessária estava presente e que não havia divergências impeditivas para iniciar a preparação do ambiente DEV. Validações realizadas: identificação do repositório, branch e commit; conferência dos documentos; verificação de alterações locais e sincronização com `origin/main`; confirmação da separação DEV e PROD.

---

## 5. Etapa 1 — Preparação do ambiente DEV

**Status geral:** Concluída.

### 5.1. Dependências iniciais

**Ambiente identificado:** Python `3.11.9`, ambiente virtual `.venv`.

| Pacote | Versão | Finalidade |
|---|---|---|
| SQLAlchemy | 2.0.36 | Mapeamento objeto-relacional e acesso ao banco |
| alembic | 1.13.2 | Controle de migrations |
| pydantic | 2.9.2 | Validação e estruturação de dados |
| pytest | 8.3.3 | Testes automatizados |
| ruff | 0.8.1 | Qualidade e padronização do código |
| psycopg[binary] | 3.2.3 | Driver PostgreSQL |
| python-dotenv | 1.0.1 | Carregamento do `.env` (adoção pendente de ADR) |

Validações realizadas: criação do `requirements.txt`, instalação no `.venv`, conferência de versões, importações essenciais, `ruff --version` e `ruff check .`.

O Ruff foi executado quando ainda não havia código Python da aplicação; a validação confirma o funcionamento da ferramenta, não a qualidade do código. O dbt não foi incluído nesta etapa, conforme o baseline.

### 5.2. PostgreSQL DEV nativo (Windows)

**Status:** Configurado e validado.

- Serviço Windows: `postgresql-x64-18` (estado `Running`), PostgreSQL 18.6.
- Host `localhost`, porta `5432`.
- Banco DEV: `radar_vagas_dev` (dono `radar_vagas_dev`).
- Usuário da aplicação: `radar_vagas_dev` (não superusuário).
- Senha fornecida por variável de ambiente (`.env`, não versionado).

Arquivos: `.env.example` (valores fictícios, versionado), `.env` (não versionado, ignorado) e `README.md` (documentação do PostgreSQL nativo).

Validações executadas: serviço em `Running`; conexão como `postgres` e com as credenciais da aplicação; `SELECT current_database(), current_user`; `SELECT version()`; usuário não superusuário; privilégios `CONNECT` e `USAGE, CREATE` concedidos; `.env` ignorado pelo Git; `git diff --check` sem erros.

Nenhuma configuração de PROD foi realizada.

---

## 6. Etapa 2 — Persistência e estrutura inicial do banco

**Status geral:** Em andamento (implementada em DEV; aguardando revisão técnica do responsável).

### 6.1. Sub-tarefa 2.1 — Análise e proposta de modelagem

**Status:** Concluída; aprovação formal pendente.

- Proposta em `docs/implementation/proposta-modelagem-dados.md`, com três tabelas: `fontes_coleta`, `execucoes_pipeline`, `oportunidades`.
- Decisões incorporadas: sem tabela de histórico de coletas nesta versão (a ser reaberta no Bloco 4), sem deduplicação automática, sem tabela `empresas` (`empresa_nome TEXT`), `salario TEXT` sem conversão, sem CHECK de `modalidade` e `senioridade`, índices reduzidos ao conjunto inicial, FK composta `(execucao_id, fonte_coleta_id)`, `payload_original JSONB NOT NULL` (não preserva byte a byte).

### 6.2. Sub-tarefa 2.2 — Implementação inicial com SQLAlchemy e Alembic

**Status:** Concluída (validada em DEV).

- Estrutura `app/db/` (`base.py`, `config.py`, `models.py`, `session.py`), configuração do Alembic e migration inicial `62166d91d15c`.
- Decisões técnicas: Python 3.11, SQLAlchemy 2.x, psycopg 3, python-dotenv; URL de conexão construída só a partir de variáveis de ambiente; nenhuma credencial no código.
- Validações registradas na época: 9 testes, estrutura física conferida no PostgreSQL DEV, `alembic upgrade head`, `ruff check .`.

### 6.3. Sub-tarefa 2.2.1 — Correções de consistência SQLAlchemy, Alembic e PostgreSQL

**Status:** Concluída.

- FK e UniqueConstraint nomeadas, três índices declarados nos modelos, tipagem `datetime` e `date`, carregamento dos modelos no `alembic/env.py`.
- Migration `62166d91d15c` preservada; banco DEV não alterado.
- Validações registradas na época: 11 testes, `ruff check .`, `alembic check` sem diferenças.

### 6.4. Reverificação na auditoria de 14/12/2026

- [x] `pytest -q`: 11 testes passaram.
- [x] `ruff check .`: sem erros.
- [ ] `alembic current` e `alembic check`: não reexecutados na auditoria (dependem do banco DEV).

### 6.5. Limitações conhecidas (a tratar nos próximos blocos)

- Dois testes não verificam comportamento (`test_modelos_importaveis` e `test_indices_aprovados_validacao_fisica`); não há testes de integração com INSERT e SELECT.
- Não há distinção entre dado sintético e real no modelo.
- `execucoes_pipeline` só consegue registrar a execução no fim (sem status `em_execucao`).
- `oportunidades` não tem chave de identidade por fonte nem histórico por execução.
- ~~`APP_ENV` e trava contra PROD não existem.~~ Resolvido no Bloco 3 (ver seção 9).
- Ausência de `pyproject.toml`, CI e `naming_convention` nos metadados.

---

## 7. Bloco 1 — Documentação de decisões e governança

**Status:** Documentos produzidos. ADRs 0001 a 0004 aprovados pelo responsável em 14/12/2026 (G2); a direção do ADR-0002 está aceita e seus detalhes aguardam o G4. A aprovação da Etapa 10 (dbt) no roadmap segue pendente.

### Realizado

- [x] `docs/adr/` com README e ADR-0001 a ADR-0004 (aceitos em 14/12/2026).
- [x] `docs/decisions/decisoes-pendentes.md`: as 12 decisões do `product-definition.md` (seção 11) mais 5 decisões adicionais da auditoria, com a etapa em que passam a bloquear.
- [x] `docs/sources/source-register.md`: modelo de cadastro de fontes (nenhuma fonte avaliada).
- [x] `docs/data/lgpd-e-minimizacao.md`: diretrizes propostas para dados pessoais.
- [x] Roadmap: nova Etapa 10 (dbt, proposta), posicionada **após** a primeira entrega por SQL (Etapa 9), conforme o `product-definition.md` (seção 8); a antiga Etapa 10 (PROD) passou a Etapa 11. Etapa 9 passou a citar a primeira entrega por SQL.
- [x] README: lista de etapas alinhada ao roadmap (0 a 11) e tabela de documentos ampliada.
- [x] Exemplos de nomes de portais removidos da proposta de modelagem.

### Pendente

- [x] Aprovação dos ADRs 0001 a 0004 (G2). A lista de decisões pendentes permanece como documento de acompanhamento.
- [ ] Aprovação da nova Etapa 10 (dbt) no roadmap.

## 8. Bloco 2 — Ferramental e CI

**Status:** Em andamento (arquivos criados e verificados localmente; workflow não executado no GitHub).

### Realizado

- [x] `pyproject.toml`: configuração do Ruff (Python 3.11, regras padrão explicitadas) e do Pytest (`testpaths`, `pythonpath`, marcador `integration`). A regra de ordenação de imports não foi habilitada para não alterar o código nem a migration existentes.
- [x] Dependências separadas: `requirements.txt` (execução) e `requirements-dev.txt` (inclui o primeiro e acrescenta Pytest e Ruff), versões fixadas como antes.
- [x] `.github/workflows/ci.yml`: PostgreSQL 18 efêmero com credenciais fictícias; executa Ruff, `alembic upgrade head`, `alembic check` e Pytest.
- [x] `.gitattributes` com `* text=auto eol=lf`. O índice do repositório já usa LF; os avisos de CRLF vêm do `core.autocrlf=true` local.
- [x] README: instruções de instalação com `requirements-dev.txt`, comandos de qualidade e menção ao CI.

### Validações executadas

- `ruff check .`: sem erros.
- `pytest -q`: 11 passaram.
- `alembic upgrade head --sql` (modo offline, sem conexão): gera as três tabelas e os três índices.
- Sintaxe YAML do workflow carregada com PyYAML do Python do sistema.

### Não validado

- Execução do workflow no GitHub (exige push autorizado).
- `alembic upgrade head` e `alembic check` contra um banco real.
- Instalação limpa a partir de `requirements-dev.txt` em um ambiente virtual novo.

## 9. Bloco 3 — Segurança de ambiente

**Status:** Concluído e commitado em `9cc6512`. O banco DEV não foi tocado.

### Autorização (G3)

O responsável autorizou, em 14/12/2026, a criação do banco e do usuário de teste. Foram criados o role `radar_vagas_test` (sem superusuário, sem `CREATEDB` e sem `CREATEROLE`) e o banco `radar_vagas_test`, de sua propriedade. A senha foi gerada aleatoriamente e gravada apenas em `.env.test` (ignorado pelo Git); ela não foi exibida.

### Realizado

- [x] `app/db/config.py` reescrito conforme o ADR-0004:
  - `APP_ENV` (`dev`, `test`, `prod`) obrigatório e sem valor padrão.
  - O banco precisa corresponder ao ambiente (`radar_vagas_dev`, `radar_vagas_test`, `radar_vagas_prod`).
  - `prod` exige `APP_CONFIRMA_PROD=sim`.
  - `POSTGRES_DB`, `POSTGRES_USER` e `POSTGRES_PASSWORD` passaram a ser obrigatórios (antes havia valores padrão de DEV).
  - O carregamento do `.env` deixou de ser efeito colateral de importação: `carregar_env()` é chamado de forma explícita por `get_database_url()`; carrega `.env` (dev) ou `.env.test` (test) e nada em `prod`.
  - A URL é montada com `sqlalchemy.engine.URL`, que codifica caracteres especiais da senha.
  - As mensagens de erro não incluem credenciais.
- [x] `alembic/env.py`: usa a mesma validação e escapa `%` antes de `set_main_option`.
- [x] `tests/conftest.py`: força `APP_ENV=test` em todos os testes.
- [x] `tests/test_config_ambiente.py`: 20 testes de validação (ausente, inválido, incompatível, prod sem confirmação, variáveis obrigatórias, porta, senha com caracteres especiais, erro sem senha).
- [x] `.env.example` (com `APP_ENV=dev`), novo `.env.test.example`, `.gitignore` e README documentando os ambientes e a criação do banco de teste.
- [x] CI ajustado: `APP_ENV=test` e banco `radar_vagas_test`.

### Validações executadas

- `ruff check .`: sem erros.
- `pytest -q`: 31 passaram (11 anteriores e 20 novos).
- Guardas, via `alembic current` sem acesso ao banco: sem `APP_ENV` recusa; `prod` sem as variáveis recusa; `prod` sem `APP_CONFIRMA_PROD` recusa.
- Banco de teste: `alembic upgrade head`, `alembic check` ("No new upgrade operations detected"), `alembic downgrade -1`, `alembic upgrade head` e `alembic current` (`62166d91d15c (head)`); tabelas conferidas: `alembic_version`, `execucoes_pipeline`, `fontes_coleta`, `oportunidades`.

### Não validado

- Banco DEV: não foi consultado nem alterado. O `.env` local do responsável **não contém `APP_ENV`**; para usar o Alembic e a aplicação em DEV é preciso acrescentar a linha `APP_ENV=dev` a esse arquivo.
- O workflow de CI não foi executado no GitHub.
- Nenhum teste de integração real (INSERT e SELECT) existe ainda; é o Bloco 5.

## 10. Bloco 4 — Modelo v2

**Status:** Concluído e commitado em `332a70d`. Proposta aprovada pelo responsável em 14/12/2026 (G4). A migration foi aplicada no banco DEV em 14/12/2026 (seção 14).

### Realizado

- [x] `docs/implementation/proposta-modelagem-dados-v2.md` aprovada (v1 e ADR-0002 apontam para ela).
- [x] `app/db/base.py`: `naming_convention` (`pk`, `uq`, `fk`, `ix`); constraints CHECK e FKs compostas seguem com nomes explícitos.
- [x] `app/db/models.py`: quatro modelos (novo `ObservacaoOportunidade`); `sintetica`; `ambiente`, `versao_codigo`, `parametros`, `erro_resumo`, `status` com `em_execucao` e CHECKs de coerência; `primeira_execucao_id`; `fonte_id_externa` obrigatório; `UNIQUE` de identidade e `UNIQUE (id, fonte_coleta_id)`; `onupdate=func.now()` em `atualizado_em`; `server_default` com `func.now()` no lugar do texto `"now()"`.
- [x] Migration `5737f35a0ea1` (encadeada em `62166d91d15c`, que não foi alterada), com `downgrade`.
- [x] `tests/test_persistencia.py` ajustado ao novo conjunto de tabelas, colunas, constraints e índices.

### Validações executadas (banco de teste `radar_vagas_test`)

- `ruff check .`: sem erros. `pytest -q`: 31 passaram.
- Contagem de linhas antes de aplicar: `execucoes_pipeline` 0 e `oportunidades` 0 (pré-condição atendida).
- `alembic upgrade head`, `alembic check` ("No new upgrade operations detected"), `alembic downgrade -1` (volta às três tabelas e à revisão `62166d91d15c`), `alembic upgrade head` e `alembic current` (`5737f35a0ea1 (head)`).
- Estrutura física conferida em `pg_constraint` e `pg_indexes`: 4 tabelas, PKs, FKs compostas, UNIQUEs, CHECKs e índices esperados.
- Teste de comportamento em transação com rollback (script no diretório temporário da sessão, banco restaurado a 0 linhas): observação válida aceita; observação duplicada na mesma execução, execução de outra fonte, hash inválido, identidade duplicada, `fonte_id_externa` nulo, oportunidade apontando para execução de outra fonte, `em_execucao` com `fim_em`, `total_persistidas > total_coletadas` e ambiente inválido foram rejeitados.

### Observações

- No PostgreSQL 18 a constraint NOT NULL da coluna renomeada ainda se chama `oportunidades_execucao_id_not_null` (nome interno, sem efeito funcional).
- `alembic.ini` possui hook pós-geração que chama `black`, não instalado; a revisão é criada mesmo assim, com aviso de falha.

### Não validado

- Aplicação da migration no banco DEV (exige autorização específica; contagem de linhas deve ser conferida antes).
- Execução do workflow de CI no GitHub.
- Testes de integração automatizados: implementados no Bloco 5 (seção 11). As verificações de comportamento acima foram feitas por script SQL manual.

### Pendente

- [x] Revisão e autorização de commit (`332a70d`).
- [x] Autorização para aplicar a migration no DEV (14/12/2026; aplicada, ver seção 14).

## 11. Bloco 5 — Testes de integração reais

**Status:** Concluído e commitado em `4a610cd`.

### Realizado

- [x] `tests/integration/` com `conftest.py` (engine de sessão que recusa qualquer banco diferente de `radar_vagas_test`, executa `alembic upgrade head` uma vez e fornece uma sessão em transação externa com rollback por teste, usando savepoints), `helpers.py` (fábricas de dados sintéticos e o gerenciador `violacao`, que confere o nome da constraint ou da coluna violada) e três módulos de teste.
- [x] 56 testes de integração, marcados com `integration`:
  - ambiente: conexão no banco de teste, usuário sem superusuário, schema na revisão mais recente, quatro tabelas e tabelas vazias ao início;
  - fontes e execuções: valores padrão, `sintetica`, `onupdate`, status, ambiente, coerência temporal, contadores, invariante `status`/`fim_em`, FKs e exclusão protegida;
  - oportunidades e observações: campos ausentes como `NULL`, arrays e JSONB, `ciclo_vida`, identidade técnica, FK composta para a execução e para a fonte, hash inválido, observação única por execução, exclusão protegida e a regra documentada de reconstrução do payload.
- [x] Removidos os dois testes que não verificavam comportamento (`test_modelos_importaveis` e `test_indices_aprovados_validacao_fisica`) e os imports que ficaram sem uso.
- [x] README descreve a separação entre testes unitários e de integração.

### Validações executadas

- `ruff check .`: sem erros.
- `pytest -q`: 85 passaram (29 unitários e 56 de integração).
- `pytest -m integration`: 56 passaram; `pytest -m "not integration"`: 29 passaram.
- Contagem de linhas nas quatro tabelas do banco de teste após as execuções: 0, 0, 0 e 0.
- Guarda: com `POSTGRES_DB=radar_vagas_dev` e `APP_ENV=test`, os testes de integração falham no setup (a configuração recusa o banco).
- Teste de mutação: trocar o nome esperado de uma constraint em uma cópia temporária do teste faz o teste falhar (a cópia foi removida).

### Não validado

- Execução no CI do GitHub (o workflow roda `alembic upgrade head`, `alembic check` e `pytest -q` com um PostgreSQL efêmero e as variáveis de teste).
- Banco DEV: não utilizado nos testes.
- Concorrência e carga: fora do escopo.

### Pendente

- [x] Revisão e autorização de commit (`4a610cd`).

## 12. Bloco 6 — Especificações para a Etapa 3

**Status:** Commitado em `8d8e507`. Nenhum código foi criado. As decisões abaixo aguardam aprovação.

### Realizado

- [x] `docs/specs/contrato-coletor.md`: identificação do coletor, registro `OportunidadeColetada` com mapeamento para as colunas, regras de ausência e identidade, resultado e códigos de rejeição, erros, coletor sintético com a lista de casos da fixture e organização proposta do código. Decisões C1 a C8.
- [x] `docs/specs/escopo-coleta.md`: abrangência geográfica, áreas, termos de busca candidatos, parâmetros por execução e casos de fronteira. Decisões E1 a E4.
- [x] `docs/specs/operacao.md`: ciclo da execução, logs, classificação de erros, retry e rate limit (fontes reais), estimativa de volume com hipóteses explícitas e segurança operacional. Decisões O1 a O5.
- [x] `docs/data/dicionario-dados.md`: dicionário das quatro tabelas, índices e glossário.
- [x] README e `decisoes-pendentes.md` apontam para os novos documentos; A2, A3 e A5 passam a referenciar as propostas.

### Validações executadas

- Dicionário conferido por script contra `Base.metadata`: todas as colunas (8, 13, 23 e 7) presentes, sem colunas a mais, nulidade coincidente e todos os índices citados.
- `ruff check .` e `pytest -q` (85 passaram) reexecutados após as alterações.

### Não validado

- Os números da estimativa de volume são hipóteses, não medições.
- Os termos de busca e os limites de retry são propostas sem validação em fonte real.

### Pendente

- [x] Aprovação das decisões C1 a C8, E1 a E4 e O1 a O5 (14/12/2026, como propostas).
- [x] Autorização de commit (`8d8e507`).

## 13. Bloco 7 — Limpeza menor

**Status:** Implementado e validado; aguardando revisão e commit.

### Realizado

- [x] `alembic.ini`: removido o hook `black` de `post_write_hooks`. O `black` não é dependência do projeto (a qualidade é verificada pelo Ruff) e fazia o `alembic revision` terminar com erro depois de criar o arquivo. O comentário do hook, que estava com a codificação corrompida, foi substituído por um texto em UTF-8.
- [x] README: `python-dotenv` incluído na tabela de tecnologias (ADR-0003).
- [x] Esta tarefa: ajustada a descrição de um commit, que citava uma tecnologia descartada.

### Já resolvido em blocos anteriores (conferido)

- Valor fictício de senha em `.env.example` (corrigido no Bloco 2), cópia do `.env` com `Copy-Item` no README, caminho `.kilocode/rules/` (existe e está correto) e ausência, nos documentos, de menções à tecnologia de contêineres descartada.

### Validações executadas

- `ruff check .`: sem erros.
- `alembic heads`: `5737f35a0ea1`. Com `APP_ENV=test`: `alembic current` em `5737f35a0ea1 (head)` e `alembic check` sem diferenças.
- `pytest -q`: 85 passaram.
- `git diff --check`: sem problemas.
- Busca pela tecnologia de contêineres descartada em `md`, `yml`, `toml`, `txt`, `ini` e `example`: nenhuma ocorrência.

### Não validado

- Geração de uma nova migration com `alembic revision` após a mudança do hook (não executada, para não criar arquivo desnecessário).

### Avisos para o responsável (sem ação tomada)

- **Worktree órfão do Kilo:** `C:/Users/Cliente/.local/share/kilo/worktree-pool/radar-de-vagas-29036b9ebf39/strong-borogovia` (`2110df7`, HEAD destacado), fora deste repositório de trabalho. Não foi removido.
- **Baseline:** o `implementation-baseline.md` não lista o `python-dotenv` na tabela de tecnologias. O ADR-0003 foi aceito, mas incluir a linha altera uma fonte de verdade e depende da sua decisão.
- ~~**Branches vazias:** `chore/saneamento-docs` e `docs/governanca-decisoes` seguem existindo; a exclusão depende de autorização.~~ Resolvido em 24/12/2026: ambas foram excluídas do remoto (ver seção 2).

### Pendente

- [ ] Revisão e autorização de commit.

## 14. Aplicação da migration `5737f35a0ea1` no banco DEV

**Status:** Concluída em 14/12/2026, com autorização explícita do responsável.

### Antes

- Banco `radar_vagas_dev`, revisão `62166d91d15c`, três tabelas (`fontes_coleta`, `execucoes_pipeline` e `oportunidades`) com **0 linhas** cada.

### Executado (com `APP_ENV=dev` definido apenas na sessão do comando)

- `alembic upgrade head`: `62166d91d15c` → `5737f35a0ea1`, sem erros.
- `alembic current`: `5737f35a0ea1 (head)`. `alembic check`: sem diferenças.

### Depois

- Quatro tabelas de negócio mais `alembic_version`; `observacoes_oportunidade` criada e vazia; colunas novas presentes (`sintetica`, `ambiente`, `versao_codigo`, `parametros`, `erro_resumo`, `primeira_execucao_id`, `payload_hash`); constraints no banco: 8 CHECK, 5 FK, 5 PK e 5 UNIQUE; todas as tabelas com 0 linhas.
- `pytest -q` (banco de teste): 85 passaram. PROD não foi tocado.

### Pendência do responsável

- O `.env` local **não contém `APP_ENV`** e não foi alterado. Para usar o Alembic e a aplicação em DEV é preciso acrescentar a linha `APP_ENV=dev` a esse arquivo; sem ela a configuração recusa a execução.
- Não foi testado o `downgrade` no DEV (validado apenas no banco de teste).

## 15. Auditoria de 19/12/2026 e correções

**Status:** Concluído. Plano aprovado pelo responsável em 19/12/2026; implementado na branch `fix/auditoria` e mesclado na `main` pelo PR nº 1 (`896ed7a`).

### Alterações

- [x] `tests/test_persistencia.py`: importa `app.db.models`. Rodado sozinho, falhava em 8 de 9 testes desde `4a610cd`.
- [x] `tests/test_persistencia.py`: o teste de engine usa valores fictícios e não depende de `.env.test`.
- [x] `app/db/config.py`: um arquivo `.env` que declare `APP_ENV=prod` é recusado (ADR-0003).
- [x] `alembic/env.py`: `disable_existing_loggers=False`.
- [x] `app/db/models.py`: `fontes_coleta.ativo` declara `server_default`, como já existia no banco. Sem migration nova.
- [x] `.github/workflows/ci.yml`: o usuário de teste é criado sem superusuário.
- [x] Testes novos: recusa de PROD por arquivo, carga do `.env` de DEV, modelos sem divergência do banco (inclui valores padrão) e loggers preservados.
- [x] Documentos desatualizados: README, dicionário de dados, ADR-0002, índice de ADRs, proposta v1 e rótulo do baseline.

### Validações executadas

- Antes das correções, em `chore/limpeza`: `pytest -q` 85 passaram; `pytest tests/test_persistencia.py` 8 falharam e 1 passou.
- Os testes de recusa de PROD, divergência de modelos e loggers falharam antes das correções correspondentes.
- Depois: `ruff check .` sem erros; `alembic check` (banco de teste) sem diferenças; `pytest -q` 89 passaram.
- Cada arquivo de teste passa isoladamente.
- Cópia dos arquivos rastreados, sem `.env`: `pytest -m "not integration"` 31 passaram.
- O workflow é um YAML válido.
- CI no GitHub (execução 50521709071, commit `315cc54`): todas as etapas com sucesso, incluindo criação do usuário de teste sem superusuário, Ruff, migrations, `alembic check` e testes.
- CI na `main` após o merge (execução 50522528679, commit `896ed7a`): todas as etapas com sucesso.

### Não validado

- Banco DEV: não foi alterado. Antes das correções foi consultado somente para leitura (revisão `5737f35a0ea1`, 0 linhas).

### Pendências (decisão do responsável)

- O `.env` local não contém `APP_ENV` e tem BOM: a linha `APP_ENV=dev` não deve ser a primeira do arquivo.
- O banco aceita contadores negativos em `execucoes_pipeline`; o índice `ix_oportunidades_fonte_coleta_id` é redundante. Exigem migration.
- Os usuários de DEV e de teste conseguem conectar no banco um do outro.
- A decisão D4 em `decisoes-pendentes.md` ainda cita o Bloco 4 como pendente de detalhes.
- O teste de histórico reconstrói o payload por `execucao_id`; a proposta v2 define por `observado_em`.
- ~~Apagar as branches auxiliares, já contidas na `main`~~ (resolvido em 24/12/2026, ver seção 2). Permanece pendente remover o worktree antigo do Kilo (fora deste repositório; não foi tocado).

## 16. Etapa 3 — Contrato do coletor e coletor sintético

**Status:** Concluída em 19/12/2026 e mesclada na `main` pelo PR nº 2 (`7ba64ff`).

### Decisão do responsável

- A validação dos registros fica em `app/collectors/contrato.py`, como função pura e sem banco (`validar_registros`). O coletor não a chama; o pipeline (Etapa 4) a reutiliza. O status `sucesso`, `parcial` e `falha` (C5) fica para a Etapa 4.

### Alterações

- [x] `app/collectors/__init__.py`.
- [x] `app/collectors/contrato.py`: `OportunidadeColetada`, `validar_registros`, `ResultadoColeta`, `Rejeicao`, `MotivoRejeicao`, `ErroColeta`, protocolo `Coletor` e derivação do identificador pelo link.
- [x] `app/collectors/sintetico.py`: `ColetorSintetico` (`sintetico-fixture-v1`, `api`, sintético, versão 1 do contrato).
- [x] `app/collectors/fixtures/sintetico_v1.json`: 11 itens sintéticos.
- [x] `tests/unit/`: testes do contrato e do coletor, sem banco.
- [x] README e `docs/specs/contrato-coletor.md` atualizados para registrar a implementação.

### Escolhas de implementação em pontos que a especificação não detalha (para revisão)

- Cada item da fixture é o registro "como recebido" e vai inteiro para `payload_original`; os campos do contrato são copiados dele. Campos extras ficam só no payload.
- A posição da rejeição começa em 0. Cada registro recebe um só motivo, nesta ordem: `registro_invalido`, `payload_vazio`, `identificador_ausente`, `campo_invalido`, `duplicado_na_execucao`.
- Só um registro aceito ocupa o identificador: se o primeiro for rejeitado, uma repetição válida é aceita.
- Campo fora do contrato é `campo_invalido`. `data_publicacao` aceita data ou texto `AAAA-MM-DD`; números não são lidos como datas.

### Validações executadas

- Antes das alterações: `ruff check .` sem erros; `pytest -q` 89 passaram.
- Depois: `ruff check .` sem erros; `pytest -q` 142 passaram (89 anteriores e 53 novos).
- `pytest -q tests/unit` (53 passaram); cada arquivo novo passa isoladamente.
- Os 12 casos da seção 7 da especificação têm teste em `tests/unit/collectors/test_coletor_sintetico.py`.
- CI no GitHub (execução CI nº 4, PR nº 2, commit `bbb72e0`): concluído com sucesso.
- CI do último commit do PR (execução CI nº 5, `386e9b1`) e da `main` após o merge (execução CI nº 6, `7ba64ff`): concluídos com sucesso.

### Não validado

- Persistência dos registros no PostgreSQL: fora do escopo (Etapa 4).

### Pendências

- Itens vazios dentro de listas (por exemplo, `["", "  "]`) são preservados; a regra C3 não diz se vale para itens de lista.
- Um payload com `NaN` ou o caractere `\u0000` passa na validação, mas o `JSONB` do PostgreSQL recusa; tratar na Etapa 4.
- O coletor sintético não aplica nenhum parâmetro, inclusive `limite`.
- Permanecem as pendências da seção 15.

## 17. Próxima ação

### Etapa 4 — Pipeline mínimo e persistência ponta a ponta

**Status:** Concluída em 24/12/2026 e mesclada na `main` pelo PR nº 3 (`e1252d0`). Validada no banco de teste, no DEV e no CI do GitHub (ver "Validação de 24/12/2026" e "Resultado do CI"). Marco operacional atendido por `python -m app.executar`; a CLI completa é a Etapa 5. Limitações conhecidas em "Não validado" e "Pendências".

- Criado `app/pipeline.py` com registro da fonte, execução antes da coleta, validação do contrato, gravação por savepoint, histórico por observação, hash SHA-256, contadores, status final e logs `chave=valor`.
- O pipeline obtém `APP_ENV` pela configuração existente e recusa coletor sintético em PROD. Não executa migrations.
- Criados testes de integração em `tests/integration/test_pipeline.py` para persistência da fixture, histórico sem duplicação, bloqueio em PROD e falha da coleta.
- Fonte real desejada para avaliação futura: Gupy. O responsável informou que, por enquanto, o uso pretendido é apenas para testes. Nenhum acesso ao Gupy ou coleta real foi feito; o cadastro de fontes continua sem autorização.

**Validações desta sessão:**

- `python -m ruff check app tests`: não executado; `python` não está disponível no PATH.
- `./.venv/bin/python -m ruff check app tests`: não executado; Ruff ausente na `.venv`.
- `./.venv/bin/python -m pytest -q tests/integration/test_pipeline.py`: não executado; Pytest ausente na `.venv`.
- `python3 -m py_compile app/pipeline.py tests/integration/test_pipeline.py`: passou.
- `git diff --check`: passou.
- PostgreSQL DEV não consultado nem alterado.

**Pendências:** preparar ambiente com dependências fixadas, executar Ruff e testes no banco isolado de teste, corrigir achados, revisar integração e só então avaliar uma execução em DEV. A criação de branch foi tentada, mas o Git não permitiu escrita em `.git`; alterações permanecem na `main`, sem commit.

### Validação de 24/12/2026 (branch `feat/pipeline-minimo`, mesclada no PR nº 3)

**Ambiente (máquina agora é Linux, PostgreSQL 18.7 local):**

- `.venv` recriada com Python 3.11.18 (uv instalado via PyPI em venv descartável; `uv python install 3.11`). O Python 3.14 da `.venv` anterior não instalava as versões fixadas (`pydantic-core==2.23.4`). `requirements*.txt` não foram alterados.
- Criados, com autorização do plano aprovado: roles `radar_vagas_dev` e `radar_vagas_test` (sem superusuário, `CREATEDB` ou `CREATEROLE`) e os bancos de mesmo nome, de propriedade de cada role. Senhas aleatórias gravadas só em `.env` (`APP_ENV=dev`) e `.env.test`, ignorados pelo Git. O banco `dw_roles` (outro projeto) não foi tocado. PROD não foi tocado.

**Correção encontrada pelos testes:**

- `app/pipeline.py`: a primeira observação gravava `payload_original=None`, que o SQLAlchemy persiste como JSON `null` em `JSONB`, e não como `NULL` de SQL (contra `docs/data/dicionario-dados.md` e a proposta v2). Corrigido com `sqlalchemy.null()`. Sem alteração de modelo ou migration.
- `tests/integration/test_pipeline.py`: a expectativa de 6 observações com payload estava errada para payload idêntico (o correto é 0, por regra documentada); marcado com `integration`; acrescentados testes de payload alterado (grava o payload na observação) e de `\u0000` (o registro falha sozinho, status `parcial`).

**Validações executadas e resultados:**

- `ruff check .`: sem erros.
- `pytest -q`: 148 passaram (84 sem integração, 64 com integração). O banco de teste terminou com 0 linhas nas quatro tabelas.
- `APP_ENV=test alembic current`: `5737f35a0ea1 (head)`; `alembic check`: sem diferenças.
- DEV: `APP_ENV=dev alembic upgrade head` (de vazio até `5737f35a0ea1`); `alembic check` sem diferenças.
- DEV: `ColetorSintetico` executado duas vezes por script descartável (fora do repositório). Conferido por SQL: 1 fonte (`sintetica=true`); 2 execuções `parcial`, `ambiente=dev`, 11 coletadas, 6 persistidas, 5 rejeições (uma por motivo), `fim_em` preenchido; 6 oportunidades; 12 observações, todas com `payload_original` `NULL` (payload idêntico) e nenhuma com JSON `null`. Os dados sintéticos permanecem no DEV.

**Não validado (na época; atualizado abaixo):**

- CI no GitHub para esta branch (resolvido: ver "Resultado do CI").
- Falha do `commit` final do pipeline (a execução ficaria em `em_execucao`) e sessão abortada por erro de banco fora do savepoint: não testados nem corrigidos.
- `downgrade` no DEV.
- Execução por comando documentado (resolvido: runner mínimo, abaixo).

**Pendências / decisões do responsável:**

- ~~O roadmap cita um "comando documentado" como marco da Etapa 4.~~ Resolvido: o responsável optou por criar o runner mínimo (abaixo).
- Alternativa estrutural: `JSONB(none_as_null=True)` no modelo evitaria o mesmo erro em futuros escritores; exige decisão por mudar o modelo.
- O README ainda descreve o PostgreSQL no Windows.
- Os usuários de DEV e de teste ainda conseguem conectar no banco um do outro (pendência da seção 15).

### Runner mínimo (24/12/2026, decisão do responsável)

O responsável decidiu criar um runner mínimo agora, para cumprir o marco "comando documentado" da Etapa 4. A CLI (Etapa 5) segue não implementada.

- `app/executar.py`: `main()` executa o `ColetorSintetico` no banco do ambiente de `APP_ENV`, imprime `execucao_id`, `status`, `ambiente` e totais, e retorna `0` (`sucesso`/`parcial`) ou `1` (`falha`, configuração inválida, execução recusada). Comando: `python -m app.executar`. Sem escolha de coletor nem parâmetros.
- `tests/integration/test_executar.py` (3 testes: execução, recusa em PROD, falha da coleta) e `tests/test_executar.py` (1 teste de configuração inválida, sem banco).
- `README.md`: seção "Executar o pipeline (runner mínimo)" e linha de status.

**Validações executadas e resultados:**

- `ruff check .`: sem erros. `pytest -q`: 152 passaram. Banco de teste com 0 linhas nas quatro tabelas ao final.
- `APP_ENV=dev python -m app.executar`: saída `execucao_id=4 status=parcial ambiente=dev total_coletadas=11 total_persistidas=6`, código de saída 0. DEV depois: 4 execuções, 6 oportunidades, 24 observações, nenhuma com payload (payload idêntico).
- `APP_ENV=prod python -m app.executar`: recusado com `configuracao_invalida` (variáveis de PROD inexistentes) e código 1. A recusa do coletor sintético em PROD está coberta por teste; nenhum acesso a PROD foi feito.

**Incidente registrado:** a primeira versão de `tests/test_executar.py` chamava `main()` sem substituir a criação do engine; sem `APP_ENV`, a configuração carregou o `.env` de DEV e **executou o pipeline no banco DEV** (execução nº 3). O teste foi corrigido para não acessar banco. Efeito: uma execução sintética a mais no DEV (dados sintéticos; nada foi apagado). O DEV tem, portanto, 4 execuções, e não as 2 da validação anterior.

### Resultado do CI (verificado em 24/12/2026 pelo GitHub)

| Execução | Evento | Commit | Resultado |
|---|---|---|---|
| 51649845687 (job `qualidade-e-testes`) | `pull_request` (PR nº 3) | `d3c9d3c` | sucesso |
| 51650185130 | `push` na `main` após o merge | `e1252d0` | sucesso |

O workflow executa Ruff, `alembic upgrade head`, `alembic check` e Pytest em um PostgreSQL 18 efêmero, com o usuário de teste sem superusuário. Foi a primeira execução do CI com o pipeline e o runner, e confirma que ambos funcionam fora da máquina de desenvolvimento. Os detalhes dos passos individuais não foram lidos; o resultado consultado é o status da execução e do job.

**Não validado (situação atual):**

- Falha do `commit` final do pipeline (a execução ficaria em `em_execucao`) e sessão abortada por erro de banco fora do savepoint: não testados nem corrigidos.
- `downgrade` no DEV.
- Execução do pipeline em PROD: não realizada nem prevista nesta etapa.

**Pendências / decisões do responsável:**

- `JSONB(none_as_null=True)` no modelo (alternativa estrutural já descrita acima).
- O README ainda descreve o PostgreSQL no Windows.
- O DEV contém 4 execuções sintéticas (uma delas por incidente de teste, já registrado) e as pendências da seção 15.
- ~~A branch local `feat/pipeline-minimo` está mesclada e pode ser excluída.~~ Resolvido em 24/12/2026: branches locais e remotas mescladas excluídas (ver seção 2).

**Próxima ação:** o responsável definir a Etapa 5 (interface de linha de comando), que substituirá o runner mínimo. Não iniciada.

---

## 18. Histórico de atualização

| Data | Atualização |
|---|---|
| 10/12/2026 | Documentação inicial publicada na branch `main`; commit remoto `e178590` identificado. |
| 10/12/2026 | Etapa 0 — Auditoria e alinhamento — concluída. |
| 10/12/2026 | Etapa 1 iniciada; dependências iniciais instaladas e validadas no `.venv`. |
| 11/12/2026 | PostgreSQL nativo (18.6) adotado como estratégia DEV; banco e usuário `radar_vagas_dev` criados; conexão validada; `.env.example` e `README.md` atualizados. Etapa 1 concluída. |
| 11/12/2026 | Início da Etapa 2. Tarefa 2.1 concluída; proposta documentada, aguardando aprovação. |
| 14/12/2026 | Revisão e ajustes finais da proposta de modelagem (3 tabelas, FK composta, índices, `empresa_nome`, `salario TEXT`). |
| 14/12/2026 | Implementação 2.2 (SQLAlchemy, Alembic, migration `62166d91d15c` aplicada em DEV) e correções 2.2.1 (11 testes, ruff e alembic check aprovados). |
| 14/12/2026 | Auditoria do projeto: lacunas de planejamento, modelo, testes e ambiente identificadas; plano de correção em 8 blocos aprovado pelo responsável. |
| 14/12/2026 | Bloco 0 iniciado na branch `chore/saneamento-docs`: documentação alinhada ao PostgreSQL nativo, baseline completado em rascunho proposto, `active-task.md` reorganizado. |
| 14/12/2026 | Baseline aprovado pelo responsável. Bloco 1 iniciado na branch `docs/governanca-decisoes`: ADRs 0001 a 0004 (Proposto), decisões pendentes, cadastro de fontes, diretrizes de dados pessoais, nova Etapa 10 (dbt) no roadmap e README alinhado. |
| 14/12/2026 | ADRs 0001 a 0004 aprovados. Bloco 2 iniciado na branch `chore/tooling-ci`: `pyproject.toml`, requirements separados, workflow de CI e `.gitattributes`. |
| 14/12/2026 | Commits autorizados e realizados na branch `chore/tooling-ci`: `e68fa98`, `a9ba764` e `ab30fac`. Sem push. |
| 14/12/2026 | Bloco 3 na branch `feat/seguranca-ambiente`: `APP_ENV` obrigatório e trava de PROD (ADR-0004), banco `radar_vagas_test` criado com autorização (G3), 31 testes e alembic validados no banco de teste. DEV não alterado. |
| 14/12/2026 | Bloco 3 commitado (`9cc6512`). Bloco 4 iniciado na branch `feat/modelo-v2`: proposta do modelo v2 redigida em `proposta-modelagem-dados-v2.md`, aguardando o G4. |
| 14/12/2026 | Proposta do modelo v2 aprovada (G4). Modelos e migration `5737f35a0ea1` implementados e validados no banco de teste (upgrade, check, downgrade, upgrade e teste de comportamento com rollback). DEV não alterado. |
| 14/12/2026 | Bloco 4 commitado (`332a70d`). Bloco 5 na branch `test/integracao-persistencia`: 56 testes de integração no banco de teste, remoção de 2 testes vazios; 85 testes passam. |
| 14/12/2026 | Bloco 5 commitado (`4a610cd`). Bloco 6 na branch `docs/specs-etapa-3`: contrato do coletor, escopo de coleta, operação e dicionário de dados redigidos. |
| 14/12/2026 | Bloco 6 commitado (`8d8e507`). Bloco 7 na branch `chore/limpeza`: hook `black` removido do `alembic.ini`, `python-dotenv` no README; 85 testes passam. |
| 14/12/2026 | Bloco 7 commitado (`ad627c5`). Decisões C1 a C8, E1 a E4 e O1 a O5 aprovadas pelo responsável. Migration `5737f35a0ea1` aplicada no banco DEV (tabelas vazias antes e depois). |
| 19/12/2026 | Auditoria geral de todas as branches e correções na branch `fix/auditoria` (seção 15): 89 testes passam. PR nº 1 aberto e CI aprovado em `315cc54`. |
| 19/12/2026 | PR nº 1 mesclado na `main` pelo responsável (`896ed7a`); CI da `main` aprovado. |
| 19/12/2026 | Etapa 3 na branch `feat/coletor-sintetico`: contrato dos coletores, validação em `contrato.py` (aprovada pelo responsável) e coletor sintético; 142 testes passam. Commit autorizado pelo responsável; sem push. |
| 19/12/2026 | PR nº 2 (`feat/coletor-sintetico` para a `main`) aberto pelo responsável; CI aprovado em `bbb72e0`. |
| 19/12/2026 | PR nº 2 mesclado na `main` pelo responsável (`7ba64ff`); CI da `main` aprovado. |
| 24/12/2026 | Etapa 4 na branch `feat/pipeline-minimo`: ambiente Linux preparado (Python 3.11, bancos DEV e teste); correção do `payload_original` nulo; 148 testes passam; pipeline sintético executado no DEV. Sem commit. |
| 24/12/2026 | Runner mínimo (`python -m app.executar`) criado por decisão do responsável; 152 testes passam. Commit `d3c9d3c`; PR nº 3 aberto. |
| 24/12/2026 | PR nº 3 mesclado na `main` pelo responsável (`e1252d0`); CI aprovado no PR (execução 51649845687) e na `main` (execução 51650185130). Etapa 4 concluída. |
| 24/12/2026 | PR nº 4 (registro do CI do PR nº 3) mesclado na `main` pelo responsável (`2b533b9`); CI aprovado no PR (execução 51650722512) e na `main` (execução 51650857533). |
| 24/12/2026 | Limpeza de branches autorizada pelo responsável: 2 locais e 12 remotas mescladas excluídas; resta apenas a `main`. Sem nova branch; alteração deste arquivo feita na `main`, sem commit. |
