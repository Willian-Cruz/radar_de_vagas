# Implementation Roadmap — Radar de Vagas

**Status:** Planejamento inicial  
**Projeto:** Radar de Vagas  
**Finalidade:** orientar a implementação incremental do MVP.

---

## 1. Objetivo

Estabelecer a sequência de implementação do Radar de Vagas, organizando o desenvolvimento em etapas pequenas, verificáveis e independentes.

O objetivo é construir um pipeline funcional, testável e rastreável, evitando antecipação de funcionalidades e complexidade desnecessária.

Este documento é um plano de execução. Não substitui requisitos aprovados, decisões arquiteturais ou o implementation baseline.

---

## 2. Regras de execução

1. Trabalhar em uma tarefa por vez.
2. Não iniciar a etapa seguinte antes de atender aos critérios da etapa atual ou registrar formalmente suas pendências.
3. Consultar o baseline, a tarefa ativa e os documentos relevantes antes de implementar.
4. Verificar branch, commit e alterações pendentes do Git.
5. Preservar alterações existentes.
6. Não inventar requisitos ou decisões técnicas.
7. Não ampliar o escopo sem aprovação.
8. Executar testes pertinentes e registrar resultados reais.
9. Atualizar `active-task.md` ao concluir cada tarefa.
10. Não executar commit, push, merge, deploy ou operações destrutivas sem autorização explícita.

---

## 3. Etapas de implementação

### Etapa 0 — Auditoria e alinhamento do projeto

**Objetivo:** confirmar a situação real do repositório e alinhar a implementação às decisões aprovadas.

**Atividades:**
- Identificar repositório, branch e commit atuais.
- Verificar alterações locais e arquivos não rastreados.
- Ler o baseline, a tarefa ativa, os requisitos e as decisões arquiteturais relevantes.
- Identificar documentos ausentes, divergências e decisões pendentes.
- Confirmar a separação entre DEV e PROD.

**Critérios de aceitação:**
- Estado do Git registrado.
- Documentos de referência identificados.
- Conflitos e pendências relevantes apresentados ao responsável.
- Próxima tarefa definida sem presumir decisões ausentes.

**Não fazer:** reorganizar diretórios, refatorar ou implementar funcionalidades durante a auditoria, salvo correção mínima expressamente autorizada.

### Etapa 1 — Preparação do ambiente DEV

**Objetivo:** preparar um ambiente local reproduzível e isolado para desenvolvimento e testes.

**Atividades:**
- Conferir a versão de Python e as ferramentas previstas no baseline.
- Configurar dependências do projeto.
- Configurar PostgreSQL local nativo.
- Preparar variáveis de ambiente e `.env.example` com valores fictícios.
- Validar que a aplicação aponta exclusivamente para o banco DEV.
- Documentar os comandos essenciais de preparação e execução.

**Critérios de aceitação:**
- Ambiente DEV pode ser preparado seguindo instruções documentadas.
- PostgreSQL DEV inicia e aceita conexão.
- Credenciais e configurações de PROD não são utilizadas.
- Testes básicos do ambiente passam.

**Não fazer:** configurar infraestrutura de PROD, publicar serviços ou adicionar tecnologias não previstas.

### Etapa 2 — Persistência e estrutura inicial do banco

**Objetivo:** implementar somente a estrutura de persistência necessária ao primeiro fluxo funcional.

**Atividades:**
- Definir ou confirmar os modelos de dados com base nos requisitos aprovados.
- Configurar SQLAlchemy.
- Configurar Alembic.
- Criar migrations iniciais.
- Implementar acesso ao banco e configurações por ambiente.
- Testar criação e consulta das estruturas em DEV.

**Critérios de aceitação:**
- Modelos correspondem às decisões aprovadas.
- Migrations podem ser aplicadas em um banco DEV isolado.
- Testes verificam as operações essenciais.
- Dados ausentes permanecem `NULL` quando aplicável.

**Atenção:** nomes, colunas, relacionamentos, constraints e estratégia de armazenamento devem vir dos documentos aprovados. Não criar tabelas apenas por antecipação.

### Etapa 3 — Contrato comum dos coletores e primeiro coletor sintético

**Objetivo:** estabelecer o contrato mínimo dos coletores independentes e demonstrá-lo com dados sintéticos.

**Atividades:**
- Consultar os requisitos e o baseline para definir o contrato do coletor.
- Criar um único coletor inicial baseado em fixture sintética.
- Preservar o payload original e os metadados exigidos, como fonte, timestamps e identificação da execução.
- Validar os campos mínimos exigidos pelos requisitos.
- Criar testes unitários para o contrato e o coletor.

**Critérios de aceitação:**
- O coletor produz a estrutura definida pelo contrato aprovado.
- Os dados são identificados claramente como sintéticos.
- Campos ausentes não recebem valores fictícios.
- Erros e resultados são tratados de forma testável.

**Não fazer:** integrar portais reais, criar vários coletores ou implementar scraping genérico nesta etapa.

### Etapa 4 — Pipeline mínimo e persistência ponta a ponta

**Objetivo:** executar o primeiro fluxo completo, da coleta sintética ao armazenamento em DEV.

**Atividades:**
- Integrar o coletor ao pipeline centralizado e sequencial.
- Registrar a execução conforme o modelo aprovado.
- Aplicar as validações previstas.
- Persistir os dados originais e, somente se já estiver definido e necessário, os dados normalizados.
- Tratar falhas sem ocultar erros ou registrar sucesso indevido.
- Criar testes de integração usando banco DEV isolado.

**Critérios de aceitação:**
- Uma execução percorre o fluxo previsto.
- Dados sintéticos chegam ao PostgreSQL DEV.
- A execução e seus resultados podem ser rastreados.
- Falhas são registradas de forma coerente.
- Testes comprovam o comportamento esperado.

**Marco operacional principal:** executar um comando documentado e coletar dados sintéticos, processá-los e armazená-los corretamente no PostgreSQL DEV.

### Etapa 5 — Interface de linha de comando (CLI)

**Objetivo:** disponibilizar uma forma simples e documentada de executar o pipeline.

**Atividades:**
- Implementar somente os comandos necessários à execução inicial.
- Permitir selecionar o fluxo ou coletor conforme os requisitos aprovados.
- Exibir resultado, status e erros de forma objetiva.
- Garantir que a configuração do ambiente seja explícita e segura.

**Critérios de aceitação:**
- O pipeline pode ser iniciado pela CLI.
- O comando e seus parâmetros estão documentados.
- A execução não seleciona PROD por engano.
- Testes cobrem os comportamentos essenciais.

### Etapa 6 — Qualidade, rastreabilidade e documentação do MVP

**Objetivo:** consolidar a confiabilidade do fluxo implementado antes de ampliar as integrações.

**Atividades:**
- Executar testes unitários e de integração essenciais.
- Executar Ruff e demais verificações previstas no baseline.
- Revisar logs, tratamento de erros e rastreabilidade.
- Atualizar README e documentação técnica com o comportamento realmente implementado.
- Registrar limitações, pendências e decisões ainda abertas.

**Critérios de aceitação:**
- Validações essenciais passam, ou falhas estão documentadas e justificadas.
- Documentação corresponde ao código existente.
- Não há afirmações de funcionalidades futuras como se estivessem prontas.
- `active-task.md` registra o estado real e a próxima ação.

### Etapa 7 — Avaliação e autorização de fontes reais

**Objetivo:** habilitar integrações reais somente após avaliar permissões e condições técnicas de cada fonte.

**Atividades:**
- Revisar a classificação e as permissões documentadas de cada fonte.
- Avaliar separadamente coleta, armazenamento, transformação e eventual divulgação.
- Implementar um coletor por vez, seguindo o contrato comum.
- Criar testes com fixtures sintéticas para os comportamentos relevantes.
- Executar coleta real somente quando houver autorização suficiente e aprovação do responsável.

**Critérios de aceitação:**
- A fonte está classificada como Autorizada para o uso pretendido.
- Limites, condições e riscos estão documentados.
- O coletor respeita o contrato comum e preserva a origem dos dados.
- A integração foi validada sem comprometer outras fontes.

**Não fazer:** presumir que acesso técnico a um site ou API representa autorização de uso.

### Etapa 8 — Normalização e qualidade dos dados

**Objetivo:** implementar as transformações necessárias para disponibilizar dados consistentes para análise.

**Atividades:**
- Implementar as regras aprovadas de normalização de cargos, senioridade, localização, modalidade e salários.
- Implementar deduplicação conforme regra aprovada.
- Tratar competências, escolaridade e experiência conforme os requisitos e a abordagem definida.
- Preservar vínculo com os dados originais e a execução de origem.
- Criar testes para regras, casos-limite e informações ausentes.

**Critérios de aceitação:**
- Cada transformação possui regra documentada e testes.
- Dados originais permanecem rastreáveis.
- Valores não são inferidos sem regra aprovada.
- Métricas de qualidade são calculadas conforme definições aprovadas, sem criar metas novas.

### Etapa 9 — Camada analítica e entrega do MVP

**Objetivo:** disponibilizar os dados tratados para as análises previstas no escopo aprovado.

**Atividades:**
- Implementar a camada analítica prevista no baseline e nos requisitos.
- Realizar a primeira entrega por consultas SQL diretamente no PostgreSQL, conforme o `product-definition.md` (seção 8).
- Construir consultas ou modelos necessários às análises do MVP.
- Validar filtros e indicadores com dados de teste.
- Documentar limitações, atualização dos dados e significado dos indicadores.

**Critérios de aceitação:**
- As análises correspondem aos requisitos aprovados.
- Indicadores têm definições claras e resultados verificáveis.
- Dados e métricas podem ser rastreados até a origem.

**Observação:** dashboard, API ou publicação online só devem ser iniciados se estiverem autorizados no escopo e se as etapas anteriores fornecerem uma base funcional. Não antecipar essas entregas.

### Etapa 10 — Evolução da camada analítica com dbt (proposta)

> **Proposta pendente de aprovação do responsável.** Etapa acrescentada porque o `product-definition.md` (seção 8) prevê o dbt na evolução da camada analítica, mas nenhuma etapa o entregava. Posicionada após a primeira entrega por SQL, conforme a mesma seção.

**Objetivo:** introduzir o dbt somente depois que coleta, persistência, normalização e a primeira entrega analítica por SQL estiverem validadas.

**Atividades:**
- Avaliar a compatibilidade da versão do dbt com o Python e o PostgreSQL do projeto antes de adotá-lo.
- Configurar o projeto dbt com perfis separados para DEV e PROD, sem credenciais versionadas.
- Criar modelos de staging sobre as tabelas existentes, sem alterar as tabelas de ingestão.
- Criar testes dbt (unicidade, não nulo, valores aceitos) para os modelos.
- Documentar a linhagem até as tabelas de origem.

**Critérios de aceitação:**
- O dbt executa em DEV e os testes dos modelos passam.
- Resultados são rastreáveis até a origem.
- As consultas SQL da Etapa 9 continuam válidas ou foram migradas com resultados equivalentes.

**Não fazer:** executar o dbt em PROD, criar dashboards ou ampliar o escopo analítico aprovado.

### Etapa 11 — Preparação e publicação em PROD

**Objetivo:** preparar uma implantação controlada, mantendo o isolamento entre DEV e PROD.

**Atividades:**
- Definir e documentar a infraestrutura de PROD dentro das decisões aprovadas.
- Configurar segredos fora do repositório.
- Configurar banco PROD independente.
- Revisar migrations, backups, permissões, logs e procedimento de recuperação.
- Confirmar autorização das fontes habilitadas em PROD.
- Executar checklist de publicação e obter aprovação explícita antes de qualquer deploy.

**Critérios de aceitação:**
- Configurações e credenciais de PROD estão isoladas.
- Procedimentos de operação e recuperação estão documentados.
- Migrações e publicação foram revisadas e autorizadas.
- Nenhuma operação em PROD foi realizada sem autorização.

---

## 4. Critérios para avançar entre etapas

Uma etapa só pode ser considerada concluída quando:

1. O objetivo definido foi atendido.
2. Os critérios de aceitação foram verificados.
3. Os testes e comandos executados foram registrados com seus resultados reais.
4. Os arquivos alterados foram listados.
5. Riscos, limitações e itens não validados foram registrados.
6. `active-task.md` foi atualizado com o estado real e a próxima ação.

Se houver bloqueio, registrar o motivo e aguardar a decisão necessária. Não contornar o bloqueio inventando requisitos ou alterando a arquitetura.

---

## 5. Relatório obrigatório dos agentes

Ao concluir uma tarefa, Kilo, Codex ou outro agente deve informar:

- **Status:** concluído, parcial ou bloqueado.
- **Objetivo:** o que foi solicitado.
- **Implementação:** o que foi realizado.
- **Arquivos:** caminhos criados ou alterados.
- **Testes:** comandos executados e resultados reais.
- **Não validado:** verificações que não foram executadas.
- **Pendências:** problemas, riscos e decisões necessárias.
- **Git:** branch, commit de referência e estado das alterações.
- **Próxima ação:** próxima tarefa prevista, sem iniciá-la automaticamente.

---

## 6. Fora do escopo até aprovação explícita

Não implementar por iniciativa própria:

- Autenticação e contas de usuário.
- Favoritos ou funcionalidades pessoais.
- Recomendações por IA ou correspondência entre candidatos e vagas.
- Trilhas de estudo personalizadas.
- Aplicativo mobile.
- Exportação de relatórios.
- Microsserviços, filas, orquestradores ou processamento distribuído.
- LLMs ou serviços de IA no pipeline.
- API ou dashboard antes da autorização e da conclusão das etapas anteriores.
- Novas fontes, tecnologias, tabelas ou serviços sem necessidade demonstrada e aprovação.

Itens excluídos ou adiados dos requisitos funcionais continuam fora do escopo, mesmo que um agente os considere úteis.

---

## 7. Como lidar com dúvidas

Quando faltar informação, o agente deverá:

1. Procurar primeiro nos documentos e no código disponíveis.
2. Informar o que encontrou, citando caminhos e trechos relevantes.
3. Separar fato verificado, inferência e recomendação.
4. Apresentar a dúvida objetiva quando a resposta depender de decisão do responsável.
5. Não escolher silenciosamente uma alternativa que altere arquitetura, escopo, modelo de dados, permissões ou comportamento de negócio.

O agente não deve afirmar que leu arquivos, acessou ambientes, executou comandos ou validou resultados sem ter feito isso.

---

## 8. Princípio de encerramento

O sucesso do projeto será medido primeiro por um pipeline funcional, testável e rastreável — não pela quantidade de tecnologias, diretórios ou funcionalidades.

**Implementar o necessário, validar o resultado, documentar o estado real e só então avançar.**