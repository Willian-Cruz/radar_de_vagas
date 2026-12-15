# Decisões pendentes — Radar de Vagas

**Origem:** `docs/product/product-definition.md`, seção 11, e auditoria de 14/12/2026.
**Responsável pela decisão:** Responsável pelo projeto.
**Regra:** nenhuma implementação que dependa destas decisões deve ser iniciada antes do seu registro (product-definition, seção 11).

A coluna "Bloqueia a partir de" indica a etapa do roadmap em que a ausência da decisão passa a impedir o trabalho. As opções são apenas pontos de partida para discussão; não são decisões.

## 1. Decisões da definição do produto

| # | Decisão | Bloqueia a partir de | Opções / observações | Situação |
|---|---|---|---|---|
| D1 | Primeiro portal de emprego a integrar | Etapa 3 (a forma do contrato depende de a fonte ser API ou HTML) | Priorizar fontes com API oficial; avaliar termos de uso antes de escolher | Pendente |
| D2 | Permissões de coleta, armazenamento, transformação e divulgação por fonte | Etapa 7 | Registrar em `docs/sources/source-register.md` | Pendente |
| D3 | Critérios de deduplicação | Etapa 4 (identidade técnica dentro da fonte) e Etapa 8 (entre fontes) | Identidade técnica: ver ADR-0002. Entre fontes: manual até nova decisão | Parcial (ver ADR-0002) |
| D4 | Estratégia de armazenamento do histórico de alterações | Etapa 4 | ADR-0002 propõe observações por execução | Direção aceita no ADR-0002; detalhes no Bloco 4 |
| D5 | Critérios para confirmação do encerramento de oportunidades | Etapa 8 | Calcular a partir das observações (ex.: ausência em N execuções consecutivas) | Pendente |
| D6 | Normalização de cargos e senioridade | Etapa 8 | Regras versionadas e determinísticas, sem LLM | Pendente |
| D7 | Tratamento de salários, periodicidade e benefícios | Etapa 8 | Interpretar na camada tratada; dado bruto permanece texto | Pendente |
| D8 | Identificação e classificação de hard skills e soft skills | Etapa 8 | Dicionário de competências com sinônimos (determinístico) | Pendente |
| D9 | Normalização de localização | Etapa 8 | Tabela de referência de municípios e estados | Pendente |
| D10 | Critérios quantitativos de qualidade dos dados | Etapa 6 (definição), Etapa 8 (medição) | Definir métricas antes de medir | Pendente |
| D11 | Estratégia de agendamento automático | Após a Etapa 6 | Execução manual por CLI até lá | Pendente |
| D12 | Infraestrutura definitiva de produção | Etapa 11 (publicação em PROD) | Banco PostgreSQL independente; provedor a definir | Pendente |

## 2. Decisões adicionais identificadas na auditoria

| # | Decisão | Bloqueia a partir de | Observações | Situação |
|---|---|---|---|---|
| A1 | Tratamento de dados pessoais presentes no `payload_original` (por exemplo, nome ou e-mail de recrutador) | Etapa 7 (primeira coleta real) | Há tensão entre "preservar os dados originais" e minimização; ver `docs/data/lgpd-e-minimizacao.md` | Pendente |
| A2 | Política de logs, retry, backoff e rate limit por fonte | Etapa 4 (logs) e Etapa 7 (retry e limites) | Ver baseline, seção 8 (rascunho) | Aprovada em 14/12/2026 (`docs/specs/operacao.md`, O1 a O5); valores de retry e limites fixados por fonte na Etapa 7 |
| A3 | Estimativa de volume e política de retenção | Etapa 4 | Define se o payload é guardado em toda observação ou apenas quando muda | Aprovada em 14/12/2026 como estimativa ilustrativa (`docs/specs/operacao.md`, seção 5); medir na Etapa 7 |
| A4 | Regras de classificação nas seis áreas profissionais | Etapa 8 | O produto exige a classificação, mas não define as regras; a classificação fica fora da coleta (`docs/specs/escopo-coleta.md`, E4) | Pendente |
| A5 | Escopo de coleta: termos de busca por fonte e filtro de abrangência (Brasil; remoto para residentes no Brasil) | Etapa 3 (especificação) e Etapa 7 | Documentado em `docs/specs/escopo-coleta.md` (E1 a E4) | Aprovada em 14/12/2026 |

## 3. Decisões de especificação da Etapa 3 (aprovadas em 14/12/2026)

O responsável aprovou, em 14/12/2026, as decisões abaixo exatamente como propostas nos documentos:

| Documento | Decisões |
|---|---|
| `docs/specs/contrato-coletor.md` | C1 a C8 |
| `docs/specs/escopo-coleta.md` | E1 a E4 |
| `docs/specs/operacao.md` | O1 a O5 |

## 4. Como registrar uma decisão

1. Registrar a decisão em ADR (`docs/adr/`), com status **Aceito** somente após aprovação do responsável.
2. Atualizar a linha correspondente neste documento (situação e referência do ADR).
3. Se a decisão alterar o produto ou o baseline, atualizar também o documento de origem.
