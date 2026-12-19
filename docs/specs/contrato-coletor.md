# Especificação — Contrato do coletor (Etapa 3)

**Status:** **Aprovada pelo responsável em 14/12/2026** (decisões C1 a C8, como propostas). Contrato e coletor sintético implementados na Etapa 3 (`app/collectors/`). Por decisão do responsável em 19/12/2026, a validação é a função `validar_registros`, em `app/collectors/contrato.py`, que o pipeline reutiliza. A persistência e o status da execução são da Etapa 4.
**Base:** `implementation-baseline.md` (seção 4.1), `implementation-roadmap.md` (Etapa 3), `product-definition.md` (seções 5, 6 e 9), `proposta-modelagem-dados-v2.md` e ADR-0002.

---

## 1. Objetivo

Definir o contrato mínimo que todo coletor deve cumprir e o comportamento do primeiro coletor, **sintético**. O contrato precisa ser pequeno, testável sem banco de dados e independente de qualquer fonte real.

Critérios de aceitação da Etapa 3 (roadmap), que esta especificação torna verificáveis:

| Critério do roadmap | Como a especificação o cobre |
|---|---|
| O coletor produz a estrutura definida pelo contrato | Seção 3 (registro) e seção 5 (resultado) |
| Os dados são identificados como sintéticos | Seção 2 (`sintetica`) e seção 7 (fixture) |
| Campos ausentes não recebem valores fictícios | Seção 3, regra de ausência |
| Erros e resultados tratados de forma testável | Seções 5 e 6 (rejeições e falhas) |

Fora do escopo desta especificação: persistência (Etapa 4), CLI (Etapa 5), fontes reais (Etapa 7), normalização (Etapa 8).

---

## 2. Identificação do coletor

Cada coletor declara, de forma imutável:

| Atributo | Tipo | Descrição |
|---|---|---|
| `nome_fonte` | texto | Nome único da fonte; corresponde a `fontes_coleta.nome`. |
| `tipo_fonte` | `portal` ou `api` | Corresponde a `fontes_coleta.tipo`. |
| `sintetica` | booleano | Corresponde a `fontes_coleta.sintetica`. Verdadeiro para o coletor sintético. |
| `versao_contrato` | inteiro | Versão do contrato que o coletor implementa (inicia em 1). |

A fonte do coletor é identificada **antes** de qualquer coleta; o pipeline (Etapa 4) cria ou localiza a linha em `fontes_coleta` a partir desses atributos.

---

## 3. Registro entregue pelo coletor (`OportunidadeColetada`)

O coletor entrega registros **brutos** e o pipeline os valida com Pydantic. O coletor **não normaliza**: cargo, localização, modalidade, senioridade e salário seguem exatamente como a fonte os informou (normalização é a Etapa 8).

| Campo | Tipo | Obrigatório | Coluna de destino | Observação |
|---|---|---|---|---|
| `fonte_id_externa` | texto, mínimo 1 caractere | **Sim** | `oportunidades.fonte_id_externa` | Identificador da vaga na fonte. Se a fonte não tiver, o coletor deriva do link recebido (seção 4). |
| `payload_original` | objeto JSON, não vazio | **Sim** | `oportunidades.payload_original` | Registro como recebido da fonte, antes de qualquer mapeamento. |
| `empresa_nome` | texto | Não | `empresa_nome` | |
| `cargo` | texto | Não | `cargo` | |
| `localizacao` | texto | Não | `localizacao` | Texto livre da fonte. |
| `modalidade` | texto | Não | `modalidade` | Texto livre da fonte. |
| `senioridade` | texto | Não | `senioridade` | Texto livre da fonte. |
| `salario` | texto | Não | `salario` | Texto como recebido; sem conversão. |
| `beneficios` | lista de textos | Não | `beneficios` | |
| `hard_skills` | lista de textos | Não | `hard_skills` | Somente se a fonte já as informa de forma estruturada. |
| `soft_skills` | lista de textos | Não | `soft_skills` | Idem. |
| `escolaridade` | texto | Não | `escolaridade` | |
| `experiencia` | texto | Não | `experiencia` | |
| `certificacoes` | lista de textos | Não | `certificacoes` | |
| `idiomas` | lista de textos | Não | `idiomas` | |
| `data_publicacao` | data | Não | `data_publicacao` | Somente se a fonte a informa. |
| `link_oportunidade` | texto | Não | `link_oportunidade` | Link da vaga no portal. |

Regras:

1. **Ausência:** campo não informado pela fonte é `NULL`. Nunca recebe valor fictício, padrão ou inferido.
2. **Texto vazio:** texto vazio ou só com espaços é tratado como ausente (`NULL`). *(Decisão C3 abaixo.)*
3. **Campos desconhecidos:** o registro validado não aceita campos além dos listados (`extra="forbid"`); o conteúdo adicional da fonte permanece em `payload_original`.
4. **Sem inferência de skills:** `hard_skills` e `soft_skills` só são preenchidos se a fonte os fornece estruturados. A identificação a partir da descrição é a decisão D8 (Etapa 8).
5. **Campos do sistema não pertencem ao contrato:** `fonte_coleta_id`, execução, `observado_em`, `payload_hash` e `ciclo_vida` são definidos pelo pipeline.

---

## 4. Identidade da vaga

`fonte_id_externa` é obrigatório (decisão do modelo v2). Para fontes sem identificador próprio, o coletor deriva o valor do link recebido:

- Usa-se o link **como recebido**, sem reescrever domínio ou parâmetros além de remover espaços nas pontas. Qualquer canonização adicional (por exemplo, descartar parâmetros de rastreamento) só pode ser definida por fonte, na avaliação da fonte (Etapa 7), e registrada no cadastro de fontes.
- Registro sem identificador **e** sem link é **rejeitado** (seção 6), nunca recebe identificador inventado.
- Dentro de uma mesma execução, um identificador repetido é rejeitado como `duplicado_na_execucao` (o banco só admite uma observação por vaga e execução).

---

## 5. Interface do coletor e resultado

Interface (descrição; o código é o protocolo `Coletor`, em `app/collectors/contrato.py`):

```
Coletor
  nome_fonte, tipo_fonte, sintetica, versao_contrato   (seção 2)
  coletar(parametros) -> iterável de registros brutos
```

- `parametros` é um objeto simples vindo da execução (por exemplo, limite de registros). É gravado em `execucoes_pipeline.parametros`; **nunca** contém credenciais.
- O coletor entrega registros como dicionários compatíveis com a seção 3; a validação é do pipeline, de modo que as regras ficam em um só lugar.
- O coletor **não** acessa o banco, não grava arquivos além de logs e não conhece a execução.

Resultado da validação (`ResultadoColeta`), produzido pelo pipeline:

| Campo | Descrição |
|---|---|
| `total_recebidos` | Registros entregues pelo coletor. Corresponde a `total_coletadas`. |
| `validos` | Registros aprovados na validação. |
| `rejeitados` | Lista de rejeições: posição do registro e código do motivo. |

Códigos de motivo de rejeição (conjunto fechado):

| Código | Situação |
|---|---|
| `registro_invalido` | O item não é um objeto JSON. |
| `identificador_ausente` | Sem `fonte_id_externa` e sem link para derivá-lo. |
| `payload_vazio` | `payload_original` ausente ou vazio. |
| `campo_invalido` | Tipo incorreto (por exemplo, `beneficios` que não é lista; data inválida). |
| `duplicado_na_execucao` | Identificador já visto nesta execução. |

A rejeição registra **posição e código**, não o conteúdo do registro, para não vazar dados pessoais em logs (ver `docs/data/lgpd-e-minimizacao.md`).

---

## 6. Erros: rejeição de registro versus falha da coleta

| Tipo | Quando | Efeito |
|---|---|---|
| Rejeição de registro | Um registro não passa na validação | Os demais seguem; a rejeição é contada e descrita; status final `parcial`, se houver algum registro válido. |
| Falha da coleta (`ErroColeta`) | O coletor não consegue coletar (fonte indisponível, resposta inválida, fixture ausente ou ilegível) | A coleta é interrompida; o erro **não é engolido**; status final `falha`, com `erro_resumo`. |

Categorias de `ErroColeta` previstas: `fonte_indisponivel`, `resposta_invalida`, `limite_excedido`, `autenticacao` e `fixture_invalida`. As três primeiras só se aplicam a fontes reais (Etapa 7).

Mapeamento proposto para o status da execução (decisão C5):

| Situação | Status |
|---|---|
| Nenhuma rejeição e nenhum erro | `sucesso` |
| Ao menos um registro válido e ao menos uma rejeição | `parcial` |
| `ErroColeta`, ou nenhum registro válido entre registros recebidos | `falha` |
| Coleta vazia (a fonte retornou zero registros sem erro) | `sucesso`, com `total_coletadas = 0` |

---

## 7. Coletor sintético

Único coletor da Etapa 3 (baseline 4.1: "Não implementar múltiplos coletores antes da validação do primeiro fluxo sintético").

| Atributo | Valor proposto |
|---|---|
| `nome_fonte` | `sintetico-fixture-v1` |
| `tipo_fonte` | `api` |
| `sintetica` | verdadeiro |
| Entrada | Arquivo JSON versionado no repositório. Nenhum acesso à rede. |

Marcação inequívoca de dado sintético, além de `sintetica = verdadeiro`:

- Empresas chamadas `Empresa Sintética N`.
- Links no domínio reservado `exemplo.invalid`.
- Identificadores com prefixo `sint-`.
- `payload_original` contendo `"_sintetico": true`.

Casos que a fixture precisa conter, cada um com um teste correspondente:

| Caso | Resultado esperado |
|---|---|
| Registro completo (todos os campos) | Válido, todos os campos preenchidos |
| Registro mínimo (apenas identificador e payload) | Válido; demais campos `NULL` |
| Campos de texto vazios ou só com espaços | Válido; campos tratados como `NULL` |
| Listas vazias | Válido; lista vazia preservada (não vira `NULL`) |
| Registro sem identificador, mas com link | Válido; identificador derivado do link |
| Registro sem identificador e sem link | Rejeitado: `identificador_ausente` |
| Payload vazio | Rejeitado: `payload_vazio` |
| Tipo incorreto em um campo | Rejeitado: `campo_invalido` |
| Identificador repetido na mesma execução | Segundo registro rejeitado: `duplicado_na_execucao` |
| Item que não é objeto | Rejeitado: `registro_invalido` |
| Fixture ausente ou JSON malformado | `ErroColeta` (`fixture_invalida`) |
| Texto com acentos e caracteres especiais | Preservado sem alteração |

---

## 8. Organização proposta do código (Etapa 3)

```
app/collectors/
    __init__.py
    contrato.py            # OportunidadeColetada, ResultadoColeta, ErroColeta, Protocolo
    sintetico.py           # coletor sintético
    fixtures/
        sintetico_v1.json  # dados sintéticos versionados
tests/
    unit/collectors/       # contrato e coletor, sem banco
```

Os testes do contrato e do coletor não usam banco de dados (marcador `integration` não se aplica).

---

## 9. Decisões a aprovar antes da Etapa 3

| # | Decisão | Proposta |
|---|---|---|
| C1 | O coletor entrega dicionários brutos e o pipeline valida com Pydantic | Sim |
| C2 | Contrato sem campo de data de coleta; o instante da observação é `observado_em`, definido no banco/pipeline em UTC | Sim |
| C3 | Texto vazio ou só com espaços vira `NULL` | Sim |
| C4 | Derivar `fonte_id_externa` do link como recebido, sem canonização | Sim (canonização por fonte, na Etapa 7) |
| C5 | Mapeamento das situações para `sucesso`, `parcial` e `falha` (seção 6) | Como na tabela |
| C6 | Fixture em `app/collectors/fixtures/` (dado de dentro do pacote) e não em `tests/` | Sim, pois o coletor sintético é código da aplicação |
| C7 | Nome da fonte sintética: `sintetico-fixture-v1` | Sim |
| C8 | Registrar `versao_contrato` em `execucoes_pipeline.parametros` | Sim |
