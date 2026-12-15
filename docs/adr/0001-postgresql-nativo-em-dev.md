# ADR-0001 — PostgreSQL nativo no ambiente DEV

**Status:** Aceito (aprovado pelo responsável em 14/12/2026)
**Data:** 14/12/2026
**Decisor:** Responsável pelo projeto

## Contexto

O baseline exige um ambiente DEV local, com banco PostgreSQL independente de PROD, credenciais próprias e fixtures sintéticas. O ambiente DEV do projeto foi configurado em 11/12/2026 com o PostgreSQL 18.6 instalado diretamente no Windows (serviço `postgresql-x64-18`).

## Decisão

O ambiente DEV utiliza o PostgreSQL instalado nativamente na máquina de desenvolvimento.

- Banco `radar_vagas_dev`, de propriedade do usuário `radar_vagas_dev`.
- A aplicação nunca usa o usuário administrativo `postgres`.
- Credenciais fornecidas por variáveis de ambiente (`.env` não versionado; `.env.example` com valores fictícios).
- Nenhuma credencial ou configuração de PROD é utilizada em DEV.

## Alternativas consideradas

Não houve outra alternativa mantida no projeto. O baseline não exige um mecanismo específico de provisionamento do PostgreSQL local.

## Consequências

- A preparação do DEV depende das instruções do `README.md`; as instruções atuais são específicas do Windows.
- Para demonstrar reprodutibilidade, o pipeline de CI (Bloco 2 do plano de correção) usará um serviço PostgreSQL próprio, independente da máquina local.
- Um banco de teste separado (`radar_vagas_test`) será necessário para testes de integração (Bloco 3, sujeito a autorização).

## Documentos relacionados

- `docs/implementation/implementation-baseline.md`, seções 3 e 5
- `docs/implementation/implementation-roadmap.md`, Etapa 1
- `README.md`, seção "Banco de dados DEV (PostgreSQL nativo)"
