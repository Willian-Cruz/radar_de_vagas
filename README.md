# 🎯 Radar de Vagas

**Pipeline de dados para análise do mercado de trabalho nas áreas de Dados e Inteligência Artificial no Brasil.**

O Radar de Vagas é um projeto educacional e demonstrativo de Engenharia de Dados que tem como objetivo coletar, armazenar, processar e analisar oportunidades profissionais.

A proposta é transformar informações disponíveis em portais de emprego em dados estruturados, permitindo identificar competências, qualificações e características demandadas pelo mercado de trabalho.

> 🚧 **Status:** Em desenvolvimento — estruturação inicial do projeto.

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
| dbt | Transformações e camada analítica |
| Pytest | Testes automatizados |
| Ruff | Qualidade e padronização do código |
| Docker Compose | Ambiente de desenvolvimento |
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

## 📁 Documentação

Os documentos de referência do projeto estão organizados em `docs/`.

| Documento | Descrição |
|---|---|
| [Definição do produto](docs/product/product-definition.md) | Objetivos, escopo e funcionalidades do Radar de Vagas |
| [Baseline de implementação](docs/implementation/implementation-baseline.md) | Arquitetura, tecnologias e diretrizes técnicas |
| [Roadmap de implementação](docs/implementation/implementation-roadmap.md) | Etapas planejadas para desenvolvimento |
| [Tarefa ativa](docs/tasks/active-task.md) | Controle da tarefa atual e próximas ações |

As instruções para agentes de programação estão disponíveis em `AGENTS.md` e `.kilocode/rules/`.

---

## 🗺️ Roadmap

O desenvolvimento está organizado nas seguintes etapas:

1. Auditoria e alinhamento do projeto.
2. Preparação do ambiente DEV.
3. Persistência e estrutura inicial do banco.
4. Contrato comum e primeiro coletor sintético.
5. Pipeline mínimo ponta a ponta.
6. Interface de linha de comando (CLI).
7. Qualidade, rastreabilidade e documentação.
8. Avaliação e autorização de fontes reais.
9. Normalização e qualidade dos dados.
10. Camada analítica e entrega do MVP.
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