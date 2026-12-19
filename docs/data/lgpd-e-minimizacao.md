# Dados pessoais e minimização — Radar de Vagas

**Status:** Proposta de diretrizes, pendente de aprovação do responsável. Não constitui parecer jurídico.

## 1. Contexto

O projeto coleta anúncios de vagas, que normalmente descrevem empresas e funções. Alguns anúncios podem conter dados pessoais de terceiros, como nome, e-mail ou telefone de recrutadores, ou links para perfis individuais. O projeto também preserva o payload original recebido da fonte (`payload_original`), o que poderia reter esses dados.

A Lei Geral de Proteção de Dados (LGPD) se aplica a dados pessoais de pessoas naturais, mesmo em projetos sem finalidade comercial. A análise jurídica específica da fonte e do uso cabe ao responsável.

## 2. Tensão a decidir (A1)

Os princípios do projeto pedem "preservar os dados originais" e, ao mesmo tempo, o tratamento deve se limitar ao necessário para a finalidade (minimização). Opções para decisão:

1. Preservar o payload integralmente e restringir o acesso ao banco.
2. Remover campos de contato pessoal antes de persistir, documentando a regra e mantendo o restante do payload.
3. Decidir por fonte, conforme a avaliação registrada em `docs/sources/source-register.md`.

Esta decisão ainda não foi tomada e deve ocorrer antes da primeira coleta real (Etapa 7).

## 3. Diretrizes propostas

- Em DEV e testes, usar apenas dados sintéticos; não importar dados reais para ambientes de desenvolvimento.
- Não persistir dados pessoais além do necessário para a finalidade educacional.
- Não criar colunas para dados pessoais de recrutadores.
- Não divulgar dados individuais de vagas no portfólio sem verificar a permissão de divulgação da fonte; preferir resultados agregados ou o conjunto sintético.
- Registrar, para cada fonte, se os registros contêm dados pessoais.
- Não registrar conteúdo do payload em logs.

## 4. Documentos relacionados

- `docs/sources/source-register.md`
- `docs/decisions/decisoes-pendentes.md` (A1)
- `docs/implementation/implementation-baseline.md`, seções 6 e 8
