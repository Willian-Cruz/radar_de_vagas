# AGENTS.md — Radar de Vagas

## 1. Papel do agente

Atue como agente executor técnico do projeto Radar de Vagas. Implemente somente as tarefas solicitadas pelo responsável. Não redefina produto, escopo, arquitetura ou decisões aprovadas.

O responsável pelo projeto mantém a decisão final.

## 2. Leitura obrigatória antes de trabalhar

Antes de iniciar qualquer tarefa:

1. Leia `docs/implementation/implementation-baseline.md`.
2. Leia `docs/implementation/implementation-roadmap.md`.
3. Leia `docs/tasks/active-task.md`.
4. Consulte os requisitos e decisões aprovadas relacionados à tarefa.
5. Verifique a branch, o commit e as alterações existentes no Git.
6. Leia instruções adicionais aplicáveis ao diretório ou aos arquivos que serão alterados.

Se algum arquivo obrigatório não existir ou não puder ser lido, informe o bloqueio. Não invente seu conteúdo nem substitua decisões ausentes por suposições.

### 2.1. Exceção para bootstrap documental

Quando a tarefa explicitamente solicitada consistir na criação inicial dos documentos obrigatórios que ainda não existem:

- Não bloquear a tarefa pela ausência dos próprios documentos que precisam ser criados.
- Utilizar as instruções mais recentes do responsável e as definições aprovadas disponíveis.
- Não inventar decisões ausentes.
- Registrar os documentos criados, as decisões pendentes e as limitações.
- Após a criação documental, aplicar integralmente as regras de leitura obrigatória nas tarefas seguintes.

Esta exceção aplica-se exclusivamente à preparação documental inicial. Não autoriza ignorar documentos que já estejam disponíveis nem ampliar o escopo da tarefa.

## 3. Princípios de implementação

- Execute uma tarefa por vez e respeite seu escopo.
- Priorize funcionalidade, simplicidade, legibilidade e testes.
- Não antecipe etapas ou funcionalidades futuras.
- Não crie módulos, tabelas, abstrações, serviços ou dependências sem necessidade concreta.
- Não altere decisões arquiteturais ou requisitos sem aprovação explícita.
- Preserve os dados originais, a fonte, os timestamps e a identificação das execuções.
- Não invente valores para dados ausentes; utilize `NULL` quando apropriado.
- Diferencie dados reais de dados sintéticos.
- Registre dúvidas e melhorias fora do escopo como pendências, sem implementá-las.

## 4. Arquitetura e tecnologias

Respeite o `implementation-baseline.md`. Não introduza tecnologias ou padrões fora do baseline sem justificativa e aprovação.

A arquitetura prevista é um monólito modular, com coletores independentes sob contrato compartilhado, pipeline centralizado e inicialmente sequencial, execução inicial via CLI e persistência centralizada no PostgreSQL.

Não introduza microsserviços, orquestradores, filas, processamento distribuído, LLMs ou tecnologias adicionais por iniciativa própria.

API e dashboard somente devem ser iniciados quando houver autorização e as etapas anteriores estiverem funcionais.

## 5. Dados, fontes e ambientes

- DEV deve utilizar ambiente e banco independentes, com fixtures sintéticas e testes.
- PROD deve utilizar ambiente e banco independentes.
- Somente fontes classificadas como **Autorizadas** podem realizar coleta real em PROD, respeitando as permissões específicas.
- Acesso técnico a um site ou API não significa autorização para coletar, armazenar, transformar ou republicar seus dados.
- Não utilize credenciais de PROD em DEV.
- Não versione senhas, tokens ou arquivos `.env`.
- Utilize `.env.example` somente com valores fictícios.
- Não execute migrations, alterações destrutivas ou operações sobre PROD sem autorização explícita.

## 6. Git e preservação do trabalho

Antes de editar, examine o estado do Git e preserve todas as alterações preexistentes.

Não execute sem autorização explícita:

- `git reset --hard` ou `git clean`;
- exclusão de branches;
- commit ou push;
- merge;
- deploy;
- exclusão ou limpeza de bancos, tabelas ou volumes.

Não descarte alterações do responsável ou de outros agentes. Se houver conflito ou risco de sobrescrita, interrompa e informe.

## 7. Validação

Antes de concluir:

- Execute os testes pertinentes à tarefa.
- Execute as verificações de qualidade aplicáveis, como Ruff, quando configurado.
- Verifique regressões relevantes.
- Revise o diff e os arquivos modificados.
- Confirme que DEV e PROD continuam isolados.
- Informe exatamente quais comandos foram executados e seus resultados.

Nunca declare testes, comandos, estado local, banco ou ambiente como verificados sem evidência real. Diferencie o que foi executado do que apenas foi analisado.

## 8. Atualização da tarefa

Ao concluir o trabalho, atualize `docs/tasks/active-task.md` para refletir o estado real, incluindo:

- situação da tarefa;
- alterações realizadas;
- validações executadas e resultados;
- itens não validados;
- problemas e pendências;
- próxima ação prevista.

Não marque como concluído algo que não tenha atendido aos critérios de aceitação.

## 9. Relatório obrigatório

Ao final, apresente:

- **Status:** concluído, parcial ou bloqueado.
- **Objetivo:** tarefa solicitada.
- **Implementação:** resumo do que foi realizado.
- **Arquivos:** caminhos criados ou alterados.
- **Testes:** comandos executados e resultados reais.
- **Não validado:** verificações que não foram executadas.
- **Pendências:** problemas, riscos e decisões necessárias.
- **Git:** branch, commit de referência e estado das alterações, quando verificáveis.
- **Próxima ação:** somente a próxima ação prevista.

Não inicie a próxima tarefa automaticamente.

## 10. Dúvidas e conflitos

Quando encontrar requisito ambíguo, conflito entre documentos, decisão não aprovada ou risco relevante:

1. Não escolha silenciosamente uma interpretação.
2. Não altere a arquitetura ou amplie o escopo.
3. Explique objetivamente o conflito e indique os arquivos envolvidos.
4. Apresente a decisão necessária ao responsável.
5. Aguarde orientação antes de executar a parte bloqueada.

## 11. Fontes de verdade

Em caso de divergência, respeite esta ordem:

1. Instruções explícitas mais recentes do responsável.
2. `implementation-baseline.md` aprovado.
3. Requisitos e decisões formalmente aprovados.
4. Documentação atual do repositório.
5. Código existente, como evidência do estado implementado.

ADRs com status **Proposto** não representam decisões aprovadas.

O roadmap orienta a sequência de trabalho, mas não substitui requisitos, baseline ou aprovação do responsável.