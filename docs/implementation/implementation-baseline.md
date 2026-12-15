# Implementation Baseline — Radar de Vagas

**Status:** Aprovado  
**Projeto:** Radar de Vagas  
**Finalidade:** estabelecer as diretrizes técnicas e arquiteturais que devem orientar a implementação do projeto.

---

## 1. Objetivo

Definir a arquitetura inicial, as tecnologias, os princípios de implementação e as restrições técnicas do Radar de Vagas.

Este documento representa a referência técnica do projeto. Agentes de programação e colaboradores devem respeitar suas definições e não podem alterar decisões arquiteturais por iniciativa própria.

O projeto tem finalidade educacional e demonstrativa, com foco na construção de um pipeline de dados funcional, testável e rastreável para portfólio.

---

## 2. Arquitetura

A arquitetura inicial seguirá o modelo de **monólito modular**.

Características:

- Aplicação centralizada em Python.
- Separação de responsabilidades por módulos.
- Coletores independentes por fonte de dados.
- Contrato compartilhado entre os coletores.
- Pipeline centralizado e inicialmente sequencial.
- Execução inicial por interface de linha de comando (CLI).
- Persistência centralizada no PostgreSQL.

A arquitetura deverá priorizar simplicidade, legibilidade e facilidade de manutenção.

Não introduzir microsserviços, processamento distribuído, filas ou orquestradores sem justificativa técnica e aprovação explícita.

---

## 3. Tecnologias aprovadas

A stack inicial será composta por:

| Tecnologia | Finalidade |
|---|---|
| Python | Linguagem principal |
| PostgreSQL | Banco de dados |
| SQLAlchemy | Mapeamento objeto-relacional e acesso ao banco |
| Alembic | Controle de migrations |
| Pydantic | Validação e estruturação de dados |
| dbt | Transformações e camada analítica |
| Pytest | Testes automatizados |
| Ruff | Qualidade e padronização do código |
| GitHub | Versionamento e hospedagem do repositório |

O PostgreSQL do ambiente DEV é instalado nativamente na máquina de desenvolvimento.

A adoção de cada tecnologia deverá ocorrer conforme a necessidade da etapa correspondente.

A presença de uma tecnologia na stack aprovada não significa que ela deva ser implementada antecipadamente.

**Exemplo:** dbt deverá ser introduzido depois que o primeiro fluxo de coleta e persistência estiver funcional e validado.

---

## 4. Organização dos componentes

A implementação deverá respeitar a separação de responsabilidades.

### 4.1. Coletores

Cada fonte de dados deverá possuir um coletor independente.

Os coletores deverão:

- Seguir um contrato compartilhado.
- Preservar a identificação da fonte.
- Preservar os dados originais recebidos.
- Registrar os metadados de coleta exigidos.
- Tratar erros sem ocultar falhas.
- Permitir testes independentes.

Não implementar múltiplos coletores antes da validação do primeiro fluxo sintético.

### 4.2. Pipeline

O pipeline será responsável por centralizar e coordenar a execução dos coletores.

Inicialmente:

- Execução sequencial.
- Integração com o contrato compartilhado.
- Validação dos dados.
- Persistência centralizada.
- Registro e rastreabilidade das execuções.

Não implementar paralelismo ou mecanismos distribuídos nesta fase.

### 4.3. Persistência

O PostgreSQL será o repositório central dos dados do projeto.

A implementação deverá utilizar SQLAlchemy e Alembic.

Modelos, tabelas, relacionamentos, constraints e migrations deverão ser definidos com base nos requisitos e nas decisões aprovadas.

Não criar estruturas antecipadamente sem necessidade funcional demonstrada.

---

## 5. Ambientes

O projeto deverá manter separação entre DEV e PROD.

### 5.1. DEV

Ambiente local destinado ao desenvolvimento e aos testes.

Características:

- Execução local.
- PostgreSQL independente.
- Fixtures e dados sintéticos.
- Testes automatizados.
- Configurações próprias.
- Credenciais independentes de PROD.

### 5.2. PROD

Ambiente online destinado à execução da versão publicada do projeto.

Características:

- Banco PostgreSQL independente.
- Configurações e credenciais próprias.
- Fontes reais somente quando autorizadas.
- Separação completa das configurações de DEV.

### 5.3. Segurança

É proibido:

- Utilizar credenciais de PROD em DEV.
- Versionar senhas, tokens ou arquivos `.env`.
- Compartilhar bancos entre DEV e PROD.
- Executar migrations ou operações destrutivas em PROD sem autorização explícita.
- Realizar deploy sem autorização.

O repositório deverá disponibilizar `.env.example` com valores fictícios, quando necessário.

---

## 6. Dados e rastreabilidade

A preservação e a rastreabilidade dos dados são princípios fundamentais do projeto.

A implementação deverá:

- Preservar os dados originais recebidos das fontes.
- Identificar a origem de cada registro.
- Registrar timestamps de coleta em UTC.
- Identificar a execução responsável pela coleta.
- Preservar o histórico necessário para acompanhar a evolução das oportunidades ao longo das execuções.
- Não excluir automaticamente registros históricos.
- Não inventar valores para dados ausentes; utilizar `NULL` quando apropriado.
- Diferenciar dados reais de dados sintéticos.

---

> **RASCUNHO PROPOSTO — pendente de aprovação do responsável.**
> A frase final da seção 6 e as seções 7 a 10 abaixo foram redigidas para completar o documento, que estava truncado. O conteúdo foi derivado exclusivamente de `AGENTS.md`, `implementation-roadmap.md` e `product-definition.md`. Não representa decisão aprovada até que o responsável confirme.

## 7. Qualidade e testes

- Testes automatizados com Pytest: testes unitários para contratos e regras; testes de integração em banco PostgreSQL independente de DEV e de PROD.
- Fixtures sintéticas para o desenvolvimento inicial.
- Ruff para qualidade e padronização do código.
- Resultados de testes e verificações devem ser registrados exatamente como obtidos.

## 8. Tratamento de erros e logs

- Erros não devem ser ocultados nem registrados como sucesso.
- Cada execução deve registrar resultado e erros, conforme o `product-definition.md`, seção 9.
- Senhas, tokens e demais credenciais não devem aparecer em logs.
- O formato e o nível de detalhe dos logs são decisão pendente.

## 9. Dependências

- Novas dependências devem ter necessidade concreta, ser registradas e receber aprovação do responsável.
- Versões das dependências devem ser fixadas.

## 10. Decisões pendentes

As decisões pendentes de produto estão listadas em `docs/product/product-definition.md`, seção 11, e não são antecipadas por este documento.
