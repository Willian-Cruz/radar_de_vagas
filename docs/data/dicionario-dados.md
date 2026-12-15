# Dicionário de dados — Radar de Vagas

**Status:** Descreve o modelo **v2 implementado** na migration `5737f35a0ea1` (banco de teste; aplicação no banco DEV pendente de autorização). Fontes: `app/db/models.py` e `proposta-modelagem-dados-v2.md`.

## Como ler

- **Origem** informa de onde vem o valor:
  - **Sistema**: gerado pelo banco ou pelo pipeline.
  - **Fonte**: copiado do que a fonte informou, **sem normalização**. A normalização é a Etapa 8 e ocorrerá na camada tratada, preservando o dado bruto.
- **Nulo?** indica se a coluna aceita `NULL`. Ausência de informação é sempre `NULL`; nenhum valor fictício é gravado.
- Todos os instantes (`TIMESTAMPTZ`) são gravados em UTC.
- "Pendente" aponta uma decisão ainda aberta (`docs/decisions/decisoes-pendentes.md`).

## Relacionamentos

```
fontes_coleta (1) ---< (N) execucoes_pipeline (1) ---< (N) observacoes_oportunidade
      |                            ^                                  ^
      |                            | primeira_execucao_id             |
      +---< (N) oportunidades -----+                                  |
                    (1) ----------------------------------------------+
```

As chaves estrangeiras que envolvem fonte e execução são **compostas**: o banco impede relacionar uma oportunidade ou observação a uma execução de outra fonte.

---

## `fontes_coleta`

Cadastro das fontes de coleta (portais e APIs), reais ou sintéticas.

| Coluna | Tipo | Nulo? | Origem | Descrição |
|---|---|---|---|---|
| `id` | inteiro (serial) | Não | Sistema | Identificador da fonte. |
| `nome` | texto | Não | Sistema | Nome único da fonte. |
| `tipo` | texto | Não | Sistema | `portal` ou `api`. |
| `url` | texto | Sim | Sistema | URL base da fonte. |
| `ativo` | booleano | Não | Sistema | Se a fonte está ativa para coleta. Padrão verdadeiro. |
| `sintetica` | booleano | Não | Sistema | Verdadeiro para fonte sintética (fixture). Padrão falso. |
| `criado_em` | timestamptz | Não | Sistema | Criação do cadastro. |
| `atualizado_em` | timestamptz | Sim | Sistema | Última alteração do cadastro; `NULL` até a primeira alteração. |

Restrições: `UNIQUE (nome)`; CHECK `tipo IN ('portal','api')`.

## `execucoes_pipeline`

Uma linha por execução do pipeline para uma fonte.

| Coluna | Tipo | Nulo? | Origem | Descrição |
|---|---|---|---|---|
| `id` | inteiro (serial) | Não | Sistema | Identificador da execução. |
| `fonte_coleta_id` | inteiro | Não | Sistema | Fonte coletada. |
| `status` | texto | Não | Sistema | `em_execucao`, `sucesso`, `falha` ou `parcial`. |
| `ambiente` | texto | Não | Sistema | `dev`, `test` ou `prod` (valor de `APP_ENV`). |
| `total_coletadas` | inteiro | Não | Sistema | Registros entregues pelo coletor. Padrão 0. |
| `total_persistidas` | inteiro | Não | Sistema | Registros gravados (oportunidade nova ou observação). Padrão 0. |
| `inicio_em` | timestamptz | Não | Sistema | Início da execução. Padrão: instante da criação. |
| `fim_em` | timestamptz | Sim | Sistema | Fim da execução; `NULL` enquanto `em_execucao`. |
| `versao_codigo` | texto | Sim | Sistema | Versão do código (por exemplo, hash do commit); `NULL` se indisponível. |
| `parametros` | JSONB | Sim | Sistema | Parâmetros da execução (termos, limite, versão do contrato). Nunca credenciais. |
| `erro_resumo` | texto | Sim | Sistema | Categoria e resumo curto do erro, sem dados dos registros. |
| `observacoes` | texto | Sim | Sistema | Notas livres da execução. |
| `criado_em` | timestamptz | Não | Sistema | Criação da linha. |

Restrições: `UNIQUE (id, fonte_coleta_id)`; FK `fonte_coleta_id → fontes_coleta(id)`; CHECKs: status, ambiente, `fim_em` não anterior a `inicio_em`, `total_persistidas <= total_coletadas`, e `status = 'em_execucao'` se e somente se `fim_em IS NULL`.

## `oportunidades`

Uma linha por vaga **identificada tecnicamente** dentro de uma fonte. Os campos descritivos refletem o que a fonte informou na primeira vez em que a vaga foi vista.

| Coluna | Tipo | Nulo? | Origem | Descrição |
|---|---|---|---|---|
| `id` | inteiro (serial) | Não | Sistema | Identificador da oportunidade. |
| `fonte_coleta_id` | inteiro | Não | Sistema | Fonte de origem. |
| `primeira_execucao_id` | inteiro | Não | Sistema | Execução em que a vaga foi vista pela primeira vez. |
| `fonte_id_externa` | texto | Não | Fonte | Identificador da vaga na fonte (ou derivado do link recebido). Chave de identidade técnica. |
| `empresa_nome` | texto | Sim | Fonte | Nome da empresa. |
| `cargo` | texto | Sim | Fonte | Cargo. |
| `localizacao` | texto | Sim | Fonte | Cidade, estado e região em texto livre. Normalização pendente (D9). |
| `modalidade` | texto | Sim | Fonte | Presencial, híbrido ou remoto, como a fonte informou. Normalização pendente (D6). |
| `senioridade` | texto | Sim | Fonte | Nível, como a fonte informou. Normalização pendente (D6). |
| `salario` | texto | Sim | Fonte | Informação salarial em texto, sem conversão. Tratamento pendente (D7). |
| `beneficios` | lista de texto | Sim | Fonte | Benefícios informados. |
| `hard_skills` | lista de texto | Sim | Fonte | Competências técnicas, somente se a fonte as informa estruturadas. Identificação pendente (D8). |
| `soft_skills` | lista de texto | Sim | Fonte | Competências comportamentais, nas mesmas condições. |
| `escolaridade` | texto | Sim | Fonte | Escolaridade exigida. |
| `experiencia` | texto | Sim | Fonte | Tempo e tipo de experiência. |
| `certificacoes` | lista de texto | Sim | Fonte | Certificações exigidas ou desejáveis. |
| `idiomas` | lista de texto | Sim | Fonte | Idiomas e níveis. |
| `data_publicacao` | data | Sim | Fonte | Data de publicação informada pela fonte. |
| `link_oportunidade` | texto | Sim | Fonte | Link da vaga no portal de origem. |
| `payload_original` | JSONB | Não | Fonte | **Primeiro** registro recebido da fonte. Nunca sobrescrito. O JSONB preserva o conteúdo, não a formatação nem a ordem das chaves. |
| `ciclo_vida` | texto | Não | Sistema | `encontrada`, `ativa`, `possivelmente_encerrada` ou `encerrada`. Padrão `encontrada`. Regras de transição pendentes (D5). |
| `criado_em` | timestamptz | Não | Sistema | Primeira vez em que a vaga foi gravada. |
| `atualizado_em` | timestamptz | Sim | Sistema | Última alteração da linha; `NULL` até a primeira alteração. |

Restrições: `UNIQUE (fonte_coleta_id, fonte_id_externa)`; `UNIQUE (id, fonte_coleta_id)`; FK `fonte_coleta_id → fontes_coleta(id)`; FK composta `(primeira_execucao_id, fonte_coleta_id) → execucoes_pipeline(id, fonte_coleta_id)`; CHECK de `ciclo_vida`.

## `observacoes_oportunidade`

Histórico **append-only**: uma linha cada vez que uma oportunidade é vista em uma execução. A ausência de linha em uma execução bem-sucedida significa "não vista" naquela execução.

| Coluna | Tipo | Nulo? | Origem | Descrição |
|---|---|---|---|---|
| `id` | inteiro (serial) | Não | Sistema | Identificador da observação. |
| `oportunidade_id` | inteiro | Não | Sistema | Oportunidade observada. |
| `execucao_id` | inteiro | Não | Sistema | Execução que a observou. |
| `fonte_coleta_id` | inteiro | Não | Sistema | Fonte; igual à da oportunidade e da execução. |
| `observado_em` | timestamptz | Não | Sistema | Instante da observação. Padrão: instante da gravação. |
| `payload_hash` | texto | Não | Sistema | SHA-256 em hexadecimal minúsculo (64 caracteres) do JSON canônico do payload recebido. |
| `payload_original` | JSONB | Sim | Fonte | Payload completo, somente quando o hash difere do da observação anterior. A primeira observação o deixa `NULL`, pois o conteúdo está em `oportunidades.payload_original`. |

Restrições: `UNIQUE (oportunidade_id, execucao_id)`; FKs compostas `(oportunidade_id, fonte_coleta_id) → oportunidades(id, fonte_coleta_id)` e `(execucao_id, fonte_coleta_id) → execucoes_pipeline(id, fonte_coleta_id)`; CHECK do formato do hash. Exclusão de oportunidade ou execução com observações é bloqueada pelas FKs.

---

## Índices

| Índice | Tabela | Coluna(s) | Uso |
|---|---|---|---|
| `ix_execucoes_pipeline_fonte_coleta_id` | `execucoes_pipeline` | `fonte_coleta_id` | Execuções por fonte |
| `ix_oportunidades_fonte_coleta_id` | `oportunidades` | `fonte_coleta_id` | Oportunidades por fonte |
| `ix_oportunidades_primeira_execucao_id` | `oportunidades` | `primeira_execucao_id` | Oportunidades por execução de origem |
| `ix_observacoes_oportunidade_execucao_id` | `observacoes_oportunidade` | `execucao_id` | Observações por execução |

Os `UNIQUE` acima também criam índices (por exemplo, a busca por identidade técnica e por observação de uma oportunidade).

## Glossário

| Termo | Significado |
|---|---|
| Dado bruto | Valor exatamente como a fonte informou, sem normalização. |
| Dado sintético | Dado criado para desenvolvimento e testes; vem de fonte com `sintetica = verdadeiro` e nunca entra em PROD. |
| Identidade técnica | Par `(fonte, identificador na fonte)` que reconhece a mesma vaga entre execuções da mesma fonte. Não é deduplicação entre fontes (D3, pendente). |
| Observação | Registro de que uma vaga foi vista em uma execução. |
| Execução | Uma rodada do pipeline para uma fonte. |
