# Active Task — Radar de Vagas

**Status:** Pendente de execução  
**Etapa:** Etapa 0 — Auditoria e alinhamento do projeto  
**Responsável pelas decisões:** Responsável pelo projeto

---

## 1. Objetivo da tarefa

Realizar a auditoria inicial do repositório e confirmar que a implementação poderá começar alinhada à documentação aprovada e ao estado real do Git.

A auditoria deverá:

- Identificar repositório, branch e commit atuais.
- Verificar alterações locais e arquivos não rastreados.
- Conferir os documentos de referência.
- Identificar divergências, ausências e decisões pendentes relevantes.
- Confirmar a separação entre DEV e PROD.
- Registrar a próxima tarefa sem antecipar sua execução.

---

## 2. Situação atual

A documentação inicial do projeto foi publicada no repositório GitHub, na branch `main`.

Os seguintes arquivos foram identificados na árvore do commit de referência:

| Documento | Situação |
|---|---|
| `AGENTS.md` | Versionado |
| `.kilocode/rules/00-radar-de-vagas.md` | Versionado |
| `README.md` | Versionado |
| `docs/product/product-definition.md` | Versionado |
| `docs/implementation/implementation-baseline.md` | Versionado |
| `docs/implementation/implementation-roadmap.md` | Versionado |
| `docs/tasks/active-task.md` | Versionado |
| `.gitignore` | Versionado |

**Repositório:** `Willian-Cruz/radar_de_vagas`  
**Branch de referência:** `main`  
**Commit de referência:** `e178590` — `docs: add documentação inicial do projeto`

A confirmação acima representa o estado remoto consultado no GitHub. O estado local ainda precisa ser verificado.

---

## 3. Escopo

Esta tarefa contempla exclusivamente a auditoria e o alinhamento inicial do projeto.

Inclui:

- Conferir o estado local do Git.
- Revisar os documentos obrigatórios e suas referências.
- Identificar conflitos, ausências e decisões pendentes.
- Confirmar as regras de isolamento entre DEV e PROD.
- Registrar os resultados e a próxima ação.

Não inclui:

- Implementação de funcionalidades.
- Configuração do ambiente DEV.
- Criação ou alteração de banco de dados.
- Integração com fontes de vagas.
- Execução de migrations.
- Publicação em PROD.
- Alterações de arquitetura ou escopo sem aprovação.

---

## 4. Validações realizadas e necessárias

### Já realizadas — estado remoto

- [x] Conferência da existência dos arquivos na branch `main` do GitHub.
- [x] Conferência da estrutura de diretórios publicada.
- [x] Leitura dos documentos principais de instrução, baseline, roadmap e tarefa ativa.
- [x] Identificação do commit remoto de referência (`e178590`).

### Ainda não realizadas

- [ ] Verificar branch, commit e alterações pendentes no repositório local.
- [ ] Verificar arquivos locais não rastreados.
- [ ] Conferir se o conteúdo local corresponde ao estado remoto esperado.
- [ ] Concluir a auditoria de consistência dos documentos e registrar eventuais divergências.
- [ ] Confirmar a separação entre DEV e PROD no estado local do projeto.

Nenhuma validação não executada deve ser considerada concluída.

---

## 5. Pendências

- [ ] Conferir o estado local do Git e preservar alterações existentes.
- [ ] Concluir a auditoria dos documentos e das decisões aprovadas.
- [ ] Registrar divergências, riscos e decisões pendentes, se houver.
- [ ] Confirmar o isolamento entre DEV e PROD.
- [ ] Registrar o resultado da Etapa 0.

---

## 6. Próxima ação

Executar a Etapa 0 — Auditoria e alinhamento do projeto, seguindo o `docs/implementation/implementation-roadmap.md`.

Não iniciar a Etapa 1 até que os critérios de aceitação da Etapa 0 tenham sido verificados ou suas pendências estejam explicitamente registradas.

---

## 7. Histórico de atualização

| Data | Atualização |
|---|---|
| 10/12/2026 | Documentação inicial publicada na branch `main`; commit remoto `e178590` identificado. |
| 10/12/2026 | Registro da tarefa atualizado para refletir a publicação documental e a Etapa 0 pendente. |