# ADR-0004 — `APP_ENV` obrigatório e trava de PROD

**Status:** Aceito (aprovado pelo responsável em 14/12/2026)
**Data:** 14/12/2026
**Decisor:** Responsável pelo projeto

## Contexto

O baseline (seção 5) proíbe compartilhar bancos entre DEV e PROD e executar migrations ou operações destrutivas em PROD sem autorização. Hoje o isolamento é apenas por convenção: `app/db/config.py` assume por padrão o banco e o usuário de DEV, e o `alembic/env.py` executa migrations contra o banco que as variáveis de ambiente indicarem. O roadmap (Etapa 5) exige que a execução não selecione PROD por engano.

## Decisão

Introduzir a variável `APP_ENV`, com valores `dev`, `test` e `prod`:

- **Obrigatória e sem valor padrão.** Se ausente ou inválida, a aplicação recusa iniciar.
- A construção da URL do banco verifica que o nome do banco corresponde ao ambiente (`radar_vagas_dev` para `dev`, `radar_vagas_test` para `test`).
- Para `prod`, a aplicação exige a confirmação explícita `APP_CONFIRMA_PROD=sim` e nunca executa migrations sem ela. O banco de PROD deve se chamar `radar_vagas_prod` (nome convencionado; a infraestrutura de PROD segue pendente).
- Cada ambiente carrega seu arquivo: `.env` (dev) e `.env.test` (test). Variáveis já definidas no processo têm precedência. `prod` não carrega arquivo.
- O `alembic/env.py` utiliza a mesma validação.

## Alternativas consideradas

- Manter o isolamento por convenção e atenção do operador: simples, mas depende de disciplina humana para evitar o pior erro operacional.

## Consequências

- `.env.example` e README passam a documentar `APP_ENV`.
- Testes de integração rodam com `APP_ENV=test` e banco próprio.
- Implementação prevista no Bloco 3; a criação do banco de teste depende de autorização do responsável.

## Documentos relacionados

- `docs/implementation/implementation-baseline.md`, seção 5
- `docs/implementation/implementation-roadmap.md`, Etapa 5
- `AGENTS.md`, seção 5
