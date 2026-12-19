# ADR-0003 — Adoção do `python-dotenv`

**Status:** Aceito (aprovado pelo responsável em 14/12/2026)
**Data:** 14/12/2026
**Decisor:** Responsável pelo projeto

## Contexto

A dependência `python-dotenv==1.0.1` foi adicionada ao `requirements.txt` e é usada em `app/db/config.py` para carregar o arquivo `.env`. Ela não consta na tabela de tecnologias aprovadas do baseline, e o `AGENTS.md` exige necessidade concreta e aprovação para novas dependências.

## Decisão

Aprovar `python-dotenv` (versão fixada) exclusivamente para carregar variáveis de ambiente do arquivo `.env` em DEV e TEST.

## Alternativas consideradas

- Ler apenas variáveis já exportadas no ambiente, sem biblioteca. Exige configurar as variáveis manualmente a cada sessão no Windows.

## Consequências

- Em PROD, as variáveis devem vir do ambiente do servidor ou da plataforma; o arquivo `.env` não é usado.
- O carregamento deve ocorrer em ponto explícito da aplicação, e não como efeito colateral de importação (ajuste previsto no Bloco 3).

## Documentos relacionados

- `AGENTS.md`, seções 3 e 5
- `requirements.txt`, `app/db/config.py`
