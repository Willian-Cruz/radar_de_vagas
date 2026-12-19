# ADR-0002 — Histórico por execução: identidade técnica e observações

**Status:** Aceito (direção aprovada pelo responsável em 14/12/2026; detalhes do modelo v2 aprovados na mesma data, portão G4)
**Data:** 14/12/2026
**Decisor:** Responsável pelo projeto

## Contexto

O `product-definition.md` (seções 7 e 8) exige acompanhar a evolução das oportunidades ao longo das execuções e determina que a ausência em uma única coleta não confirma o encerramento de uma vaga.

O modelo atual (`proposta-modelagem-dados.md`, seção 8.3) associa cada oportunidade a uma única execução (`execucao_id`), não possui chave de identidade por fonte e não possui tabela de histórico de coletas. Com coleta diária, cada execução inseriria novamente todas as vagas, e o campo `ciclo_vida` não teria base para funcionar.

## Decisão

Adotar a **opção B** escolhida pelo responsável:

1. **Identidade técnica** da oportunidade dentro de uma mesma fonte: `UNIQUE (fonte_coleta_id, fonte_id_externa)` (parcial, quando `fonte_id_externa` não é nulo).
2. **Tabela append-only de observações** (`observacoes_oportunidade`): uma linha por oportunidade vista em cada execução, com `payload_hash` e `observado_em`.
3. `oportunidades.execucao_id` passa a representar a **primeira** execução em que a oportunidade foi vista; `payload_original` representa o primeiro payload recebido.

Esta decisão **substitui** a decisão anterior de não criar tabela de histórico de coletas.

### Pontos confirmados no modelo v2 (portão G4)

- O payload completo é armazenado na observação apenas quando o hash muda.
- `fonte_id_externa` passou a `NOT NULL`, portanto o `UNIQUE` do item 1 não é parcial.
- O detalhamento do modelo está em `docs/implementation/proposta-modelagem-dados-v2.md`.
- A deduplicação **entre fontes** continua sem automação e fora desta decisão.

## Alternativas consideradas

- **Opção A:** upsert com colunas de primeira e última execução, sem tabela nova. Mais simples, mas não preserva a presença por execução, necessária para a regra de encerramento e para a análise de evolução.
- **Manter o modelo atual:** adia o problema; a coleta diária geraria duplicidades.

## Consequências

- Exige uma nova migration (a migration `62166d91d15c` não é editada).
- Os critérios de encerramento de oportunidades (decisão pendente) poderão ser calculados a partir das observações.
- O pipeline (Etapa 4) deverá implementar a regra de gravação: nova oportunidade, observação repetida ou oportunidade alterada.

## Documentos relacionados

- `docs/product/product-definition.md`, seções 7, 8 e 11
- `docs/implementation/proposta-modelagem-dados.md`, seções 8.3 e 9
- `docs/implementation/proposta-modelagem-dados-v2.md`
- `docs/decisions/decisoes-pendentes.md`
