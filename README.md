# 🎯 Radar de Vagas

**Pipeline de dados para análise do mercado de trabalho nas áreas de Dados e Inteligência Artificial no Brasil.**

O Radar de Vagas é um projeto educacional e demonstrativo de Engenharia de Dados que tem como objetivo coletar, armazenar, processar e analisar oportunidades profissionais.

A proposta é transformar informações disponíveis em portais de emprego em dados estruturados, permitindo identificar competências, qualificações e características demandadas pelo mercado de trabalho.

> 🚧 **Status:** Em desenvolvimento — persistência, contrato dos coletores e coletor sintético implementados (etapas 0 a 3). Pipeline mínimo e runner (`python -m app.executar`) implementados e validados em DEV (etapa 4, em revisão). A CLI ainda não foi implementada.

---

## 🎯 Objetivos

Construir um pipeline de dados funcional, testável e rastreável, capaz de:

- Coletar oportunidades profissionais de fontes autorizadas.
- Preservar os dados originais e suas informações de origem.
- Armazenar os dados em um banco PostgreSQL.
- Processar e normalizar informações das oportunidades.
- Manter histórico e rastreabilidade das coletas.
- Disponibilizar dados estruturados para análises SQL.

---

## 🔎 Áreas contempladas

O projeto terá como foco seis áreas profissionais:

- Engenharia de Dados.
- Análise de Dados.
- Ciência de Dados.
- Engenharia de Machine Learning.
- Inteligência Artificial.
- Business Intelligence (BI).

A abrangência geográfica inicial será o mercado brasileiro.

---

## 📊 Informações de interesse

Sempre que disponibilizadas pelas fontes, serão consideradas informações como:

- Cargo e empresa.
- Cidade, estado e região.
- Modalidade de trabalho.
- Senioridade.
- Salário e benefícios.
- Hard skills e soft skills.
- Escolaridade e experiência.
- Certificações e idiomas.
- Data de publicação.
- Portal de origem e link da oportunidade.

Informações ausentes não serão inventadas. Valores inexistentes serão representados por `NULL` quando apropriado.

---

## 🏗️ Arquitetura e tecnologias

A arquitetura inicial seguirá o modelo de monólito modular, com coletores independentes, pipeline centralizado e execução inicialmente sequencial.

### Stack tecnológica

| Tecnologia | Aplicação |
|---|---|
| Python | Desenvolvimento do pipeline |
| PostgreSQL | Armazenamento dos dados |
| SQLAlchemy | Persistência e acesso ao banco |
| Alembic | Controle de migrations |
| Pydantic | Validação de dados |
| python-dotenv | Carga dos arquivos `.env` de DEV e de teste (ADR-0003) |
| dbt | Transformações e camada analítica |
| Pytest | Testes automatizados |
| Ruff | Qualidade e padronização do código |
| GitHub | Versionamento e documentação |

A implementação será incremental, respeitando as etapas e decisões documentadas.

---

## 🔄 Estratégia de desenvolvimento

O projeto contará com dois ambientes independentes:

**DEV**
- Ambiente local.
- Banco de dados independente.
- Fixtures e dados sintéticos.
- Desenvolvimento e testes.

**PROD**
- Ambiente online.
- Banco de dados independente.
- Fontes reais somente quando autorizadas.
- Configurações e credenciais isoladas.

A coleta real dependerá da avaliação das permissões de cada fonte.

---

## 🐘 Banco de dados DEV (PostgreSQL nativo)

O ambiente DEV utiliza o PostgreSQL instalado nativamente no Windows, isolado de qualquer configuração de PROD.
### 1. Pré-requisitos

- Python 3.11 (ou superior) instalado.
- PostgreSQL 18 instalado e em execução no Windows (serviço `postgresql-x64-18`).
- Arquivo `.env` com as variáveis de ambiente (copie de `.env.example` e ajuste se necessário).

### 2. Verificação do serviço PostgreSQL no Windows

Confirme que o serviço está em execução:

```powershell
Get-Service postgresql-x64-18 | Select-Object Name, Status, DisplayName
```

O status esperado é `Running`. Caso contrário, inicie o serviço:

```powershell
Start-Service postgresql-x64-18
```

### 3. Criação do usuário e banco DEV

Crie (caso ainda não existam) o usuário e o banco exclusivos do Radar no PostgreSQL DEV, conectando como administrador local:

```powershell
psql -h localhost -p 5432 -U postgres -d postgres -c "CREATE ROLE radar_vagas_dev LOGIN PASSWORD '<senha>';"
psql -h localhost -p 5432 -U postgres -d postgres -c "CREATE DATABASE radar_vagas_dev OWNER radar_vagas_dev;"
```

Conceda somente os privilégios necessários (não superusuário):

```powershell
psql -h localhost -p 5432 -U postgres -d radar_vagas_dev -c "GRANT CONNECT ON DATABASE radar_vagas_dev TO radar_vagas_dev;"
psql -h localhost -p 5432 -U postgres -d radar_vagas_dev -c "GRANT USAGE, CREATE ON SCHEMA public TO radar_vagas_dev;"
```

> Substitua `<senha>` por uma senha segura. Não utilize o usuário administrativo `postgres` na conexão da aplicação.

### 4. Configuração do `.env`

Copie o modelo e preencha com as credenciais do ambiente DEV:

```powershell
Copy-Item .env.example .env
```

O arquivo `.env.example` contém valores inteiramente fictícios e é versionado e inclui `APP_ENV=dev`; se o seu `.env` for anterior a essa variável, acrescente a linha `APP_ENV=dev`. O arquivo `.env` real não é versionado (consta no `.gitignore`). Não exiba senhas em logs nem as registre no Git.

### 5. Instalação das dependências

`requirements.txt` contém as dependências de execução e `requirements-dev.txt` acrescenta as ferramentas de desenvolvimento (Pytest e Ruff). Para desenvolver, instale as de desenvolvimento no ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

Verificações de qualidade e testes:

```powershell
ruff check .
pytest -q
```

Os testes se dividem em unitários (sem banco) e de integração (`tests/integration`, marcador `integration`), que usam o banco `radar_vagas_test`: o Pytest força `APP_ENV=test`, leva o schema ao `head` do Alembic e executa cada teste em uma transação com rollback. Para rodar só um grupo: `pytest -m integration` ou `pytest -m "not integration"`. Os testes de integração exigem o banco de teste criado (seção 8).

A configuração do Ruff e do Pytest está em `pyproject.toml`. O workflow `.github/workflows/ci.yml` executa Ruff, `alembic upgrade head`, `alembic check` e Pytest em um PostgreSQL efêmero a cada push na `main` e a cada pull request.

### 6. Teste de conexão

Valide a conexão utilizando as credenciais da aplicação:

```powershell
psql -h localhost -p 5432 -U radar_vagas_dev -d radar_vagas_dev -c "SELECT current_database(), current_user;"
```

Ou com Python e `psycopg`:

```python
import psycopg
import os

conn = psycopg.connect(
    host=os.getenv("POSTGRES_HOST", "localhost"),
    port=int(os.getenv("POSTGRES_PORT", "5432")),
    dbname=os.getenv("POSTGRES_DB"),
    user=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
)
print(conn)
conn.close()
```

### 7. Iniciar e parar o serviço PostgreSQL

Estes comandos são apenas instrução documentada para gerenciamento do serviço no Windows:

```powershell
Start-Service postgresql-x64-18
Stop-Service postgresql-x64-18
```

Não execute operações destrutivas (exclusão de bancos, usuários ou volumes) sem autorização.

### 8. Ambientes (`APP_ENV`) e banco de teste

A variável `APP_ENV` é **obrigatória e não tem valor padrão**. Valores aceitos: `dev`, `test` e `prod`. Se estiver ausente ou inválida, a aplicação e o Alembic recusam iniciar.

| `APP_ENV` | Banco exigido | Arquivo carregado | Observações |
|---|---|---|---|
| `dev` | `radar_vagas_dev` | `.env` | O `.env` deve conter `APP_ENV=dev` (veja `.env.example`). |
| `test` | `radar_vagas_test` | `.env.test` | Usado pelo Pytest, que força `APP_ENV=test`. |
| `prod` | `radar_vagas_prod` | nenhum | As variáveis vêm do servidor; exige `APP_CONFIRMA_PROD=sim`. |

Se o banco informado não corresponder ao ambiente (por exemplo, `radar_vagas_dev` com `APP_ENV=test`), a conexão é recusada. Variáveis já definidas no processo têm precedência sobre os arquivos. Um arquivo `.env` que declare `APP_ENV=prod` é recusado.

Para criar o banco de teste (independente de DEV), conecte como administrador local:

```powershell
psql -h localhost -p 5432 -U postgres -d postgres -c "CREATE ROLE radar_vagas_test LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE PASSWORD '<senha>';"
psql -h localhost -p 5432 -U postgres -d postgres -c "CREATE DATABASE radar_vagas_test OWNER radar_vagas_test;"
psql -h localhost -p 5432 -U postgres -d radar_vagas_test -c "GRANT CONNECT ON DATABASE radar_vagas_test TO radar_vagas_test; GRANT USAGE, CREATE ON SCHEMA public TO radar_vagas_test;"
Copy-Item .env.test.example .env.test
```

Ajuste a senha em `.env.test` (não versionado). Para aplicar as migrations no banco de teste:

```powershell
$env:APP_ENV = "test"
alembic upgrade head
alembic check
```

---

## ▶️ Executar o pipeline (runner mínimo)

Com o ambiente virtual ativo, o `.env` de DEV preenchido e as migrations aplicadas no banco DEV (`alembic upgrade head` com `APP_ENV=dev`), o comando abaixo coleta a fixture **sintética** e grava no PostgreSQL do ambiente indicado por `APP_ENV`:

```bash
APP_ENV=dev python -m app.executar
```

No PowerShell: `$env:APP_ENV = "dev"; python -m app.executar`.

- Imprime uma linha final com `execucao_id`, `status`, `ambiente` e os totais coletados e persistidos; os logs (`chave=valor`) vão para a saída de erro.
- Código de saída `0` para `sucesso` e `parcial`; `1` para `falha`, configuração inválida ou execução recusada.
- A fixture tem 11 itens, dos quais 5 são rejeitados de propósito pela validação; por isso o status esperado é `parcial` (11 coletadas, 6 persistidas).
- Cada execução cria um registro em `execucoes_pipeline`; as oportunidades já existentes não são duplicadas (ganham uma nova observação).
- O coletor sintético é recusado em PROD. Não migra o banco: o schema precisa estar no `head`.
- Este runner não é a CLI da Etapa 5: não escolhe coletor nem parâmetros.

---

## 📁 Documentação

Os documentos de referência do projeto estão organizados em `docs/`.

| Documento | Descrição |
|---|---|
| [Definição do produto](docs/product/product-definition.md) | Objetivos, escopo e funcionalidades do Radar de Vagas |
| [Baseline de implementação](docs/implementation/implementation-baseline.md) | Arquitetura, tecnologias e diretrizes técnicas |
| [Roadmap de implementação](docs/implementation/implementation-roadmap.md) | Etapas planejadas para desenvolvimento |
| [Tarefa ativa](docs/tasks/active-task.md) | Controle da tarefa atual e próximas ações |
| [Decisões de arquitetura (ADR)](docs/adr/README.md) | Registro das decisões técnicas e seu status |
| [Decisões pendentes](docs/decisions/decisoes-pendentes.md) | Decisões em aberto, com a etapa em que passam a bloquear |
| [Cadastro de fontes](docs/sources/source-register.md) | Classificação e permissões de cada fonte de dados |
| [Dados pessoais e minimização](docs/data/lgpd-e-minimizacao.md) | Diretrizes propostas para dados pessoais nos anúncios |
| [Dicionário de dados](docs/data/dicionario-dados.md) | Tabelas e colunas do modelo v2 |
| [Contrato do coletor](docs/specs/contrato-coletor.md) | Contrato e coletor sintético, aprovados e implementados (Etapa 3) |
| [Escopo de coleta](docs/specs/escopo-coleta.md) | Abrangência, áreas e termos de busca aprovados |
| [Operação](docs/specs/operacao.md) | Ciclo da execução, logs, erros, retry e estimativa de volume |

As instruções para agentes de programação estão disponíveis em `AGENTS.md` e `.kilocode/rules/`.

---

## 🗺️ Roadmap

O desenvolvimento está organizado nas seguintes etapas:

0. Auditoria e alinhamento do projeto.
1. Preparação do ambiente DEV.
2. Persistência e estrutura inicial do banco.
3. Contrato comum e primeiro coletor sintético.
4. Pipeline mínimo ponta a ponta.
5. Interface de linha de comando (CLI).
6. Qualidade, rastreabilidade e documentação do MVP.
7. Avaliação e autorização de fontes reais.
8. Normalização e qualidade dos dados.
9. Camada analítica e entrega do MVP.
10. Evolução da camada analítica com dbt (proposta).
11. Preparação e publicação em PROD.

Consulte o [roadmap de implementação](docs/implementation/implementation-roadmap.md) para conhecer os objetivos e critérios de aceitação de cada etapa.

---

## 🎓 Finalidade

Este projeto tem finalidade exclusivamente educacional e demonstrativa.

Seu desenvolvimento busca aplicar e demonstrar conhecimentos de Engenharia de Dados, incluindo coleta, persistência, processamento, qualidade, rastreabilidade e análise de dados.

---

## 📌 Observações

- O projeto não possui finalidade comercial.
- A utilização de fontes reais depende das permissões aplicáveis.
- Dados sintéticos serão utilizados durante o desenvolvimento inicial.
- Funcionalidades fora do escopo aprovado não serão implementadas sem autorização.

---

**Radar de Vagas** — transformando oportunidades profissionais em dados para compreender o mercado de trabalho.
