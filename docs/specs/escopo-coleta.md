# Especificação — Escopo de coleta

**Status:** **Aprovada pelo responsável em 14/12/2026** (decisões E1 a E4, como propostas). Resolve a decisão adicional A5; a classificação em áreas (A4) permanece para a Etapa 8.
**Base:** `product-definition.md` (seções 4, 5, 6 e 7).

---

## 1. Objetivo

Registrar, em um só lugar, **o que o projeto procura** e **o que descarta**, para que cada coletor e a futura avaliação de fontes partam das mesmas regras. Este documento não escolhe fontes (D1) nem define normalização (D6 a D9).

---

## 2. Abrangência geográfica

Fonte: `product-definition.md`, seção 4.1.

| Tipo de vaga | Entra no escopo? | Observação |
|---|---|---|
| Presencial localizada no Brasil | Sim | |
| Híbrida localizada no Brasil | Sim | |
| Remota destinada a pessoas residentes no Brasil | Sim | Vaga remota aberta a qualquer país, sem restrição a residentes no Brasil, é avaliada caso a caso (ver seção 6). |
| Presencial ou híbrida fora do Brasil | **Não** | |
| Remota exclusiva para residentes de outro país | **Não** | |

O coletor **não decide** se uma vaga está no escopo: ele entrega o que a fonte retorna, e o filtro geográfico é aplicado por parâmetros da consulta à fonte, quando a fonte permite. Vagas fora do escopo que cheguem ao banco serão tratadas na camada tratada (Etapa 8), sem exclusão do dado bruto.

---

## 3. Áreas profissionais

Fonte: `product-definition.md`, seção 4.2.

1. Engenharia de Dados.
2. Análise de Dados.
3. Ciência de Dados.
4. Engenharia de Machine Learning.
5. Inteligência Artificial.
6. Business Intelligence (BI).

A **classificação** de uma vaga em uma dessas áreas é a decisão A4 (Etapa 8) e **não** ocorre na coleta. Nesta fase as áreas servem apenas para orientar os termos de busca (seção 4). Uma vaga pode corresponder a mais de uma área; o modelo atual não possui coluna de área, e isso permanece como está.

---

## 4. Termos de busca (candidatos)

Lista inicial **para aprovação**, a ser ajustada por fonte. Não substitui as regras de classificação (A4).

| Área | Termos candidatos |
|---|---|
| Engenharia de Dados | engenheiro de dados, data engineer, analytics engineer |
| Análise de Dados | analista de dados, data analyst |
| Ciência de Dados | cientista de dados, data scientist |
| Engenharia de Machine Learning | engenheiro de machine learning, ml engineer, mlops |
| Inteligência Artificial | engenheiro de inteligência artificial, ai engineer, especialista em ia |
| Business Intelligence | analista de bi, business intelligence, desenvolvedor bi |

Diretrizes:

- Termos em português e em inglês, pois os anúncios brasileiros misturam os dois idiomas.
- Os termos efetivamente usados em cada execução são registrados em `execucoes_pipeline.parametros`, para que a coleta seja reproduzível e auditável.
- Termos muito genéricos (por exemplo, "dados", "analista") não são usados sozinhos, pois trazem muito ruído.

---

## 5. Filtros e parâmetros por execução

| Parâmetro | Descrição | Registro |
|---|---|---|
| `termos` | Lista de termos de busca usados | `parametros` |
| `limite` | Quantidade máxima de registros solicitada | `parametros` |
| `versao_contrato` | Versão do contrato do coletor | `parametros` |
| Filtros da fonte (local, modalidade, data) | Somente quando a fonte oferece o filtro | `parametros` |

Nenhum parâmetro pode conter credenciais, tokens ou dados pessoais.

---

## 6. Casos de fronteira (a decidir)

| Situação | Proposta | Decisão |
|---|---|---|
| Vaga remota sem indicação de países permitidos | Coletar e deixar a avaliação para a camada tratada | Aprovado |
| Vaga de estágio | Coletar (senioridade "estágio" consta no produto) | Aprovado |
| Vaga de liderança em dados (por exemplo, coordenação) | Coletar (senioridade "liderança" consta no produto) | Aprovado |
| Vaga que apenas cita dados (por exemplo, "conhecimento em Excel") | Não é objetivo do projeto; o filtro por termos já a reduz | Aprovado |

---

## 7. Histórico

Conforme o produto (seção 7), o histórico começa na primeira coleta oficial. Não há importação de vagas anteriores à primeira coleta.

---

## 8. Decisões a aprovar

| # | Decisão |
|---|---|
| E1 | Aprovar a lista de termos candidatos da seção 4 como ponto de partida |
| E2 | O filtro geográfico é aplicado pela consulta à fonte e a avaliação final é da camada tratada |
| E3 | Resolver os casos de fronteira da seção 6 |
| E4 | A classificação em áreas permanece fora da coleta (A4, Etapa 8) |
