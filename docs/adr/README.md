# Registro de decisões de arquitetura (ADR)

Este diretório registra decisões técnicas relevantes do Radar de Vagas.

Conforme o `AGENTS.md`, um ADR com status **Proposto** **não** representa decisão aprovada. Somente o responsável pelo projeto pode alterar o status para **Aceito**.

## Status possíveis

| Status | Significado |
|---|---|
| Proposto | Redigido, aguardando decisão do responsável. |
| Aceito | Aprovado pelo responsável; passa a orientar a implementação. |
| Rejeitado | Avaliado e não adotado. |
| Substituído | Trocado por outro ADR (indicar qual). |

## Modelo

```markdown
# ADR-NNNN — Título

**Status:** Proposto
**Data:** DD/MM/AAAA
**Decisor:** Responsável pelo projeto

## Contexto
## Decisão
## Alternativas consideradas
## Consequências
## Documentos relacionados
```

## Índice

| ADR | Título | Status |
|---|---|---|
| [ADR-0001](0001-postgresql-nativo-em-dev.md) | PostgreSQL nativo no ambiente DEV | Aceito |
| [ADR-0002](0002-historico-por-execucao.md) | Histórico por execução: identidade técnica e observações | Aceito (direção; detalhes em G4) |
| [ADR-0003](0003-python-dotenv.md) | Adoção do `python-dotenv` | Aceito |
| [ADR-0004](0004-app-env-e-trava-de-prod.md) | `APP_ENV` obrigatório e trava de PROD | Aceito |
