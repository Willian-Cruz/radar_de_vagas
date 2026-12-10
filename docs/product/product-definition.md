# Radar de Vagas — Definição do Produto

**Versão:** 0.1  
**Status:** Aprovado  
**Abrangência inicial:** Brasil  
**Finalidade:** Educacional e demonstrativa — projeto de portfólio.

---

## 1. Visão geral

O Radar de Vagas é um projeto de inteligência de mercado voltado às áreas de Dados e Inteligência Artificial.

Seu objetivo é coletar, centralizar, estruturar e analisar informações de oportunidades profissionais, permitindo identificar características e tendências do mercado de trabalho.

A proposta é transformar informações dispersas em dados organizados que ajudem profissionais a compreender as competências, qualificações e experiências demandadas pelas empresas.

O projeto será desenvolvido como um pipeline de dados funcional, testável e rastreável, demonstrando conhecimentos de Engenharia de Dados.

Não existe objetivo de monetização ou exploração comercial.

---

## 2. Problema que o projeto pretende resolver

Profissionais interessados em ingressar, realizar transição ou evoluir nas áreas de Dados e Inteligência Artificial encontram oportunidades distribuídas em diferentes portais de emprego.

Essas informações nem sempre estão organizadas de maneira que permita identificar facilmente:

- Quais cargos aparecem com maior frequência.
- Quais competências técnicas são mais solicitadas.
- Quais habilidades comportamentais são valorizadas.
- Quais níveis de senioridade são mais demandados.
- Quais qualificações e experiências são exigidas.
- Quais oportunidades apresentam informações salariais.
- Como as exigências do mercado se distribuem por localização e modalidade de trabalho.

O Radar de Vagas pretende organizar essas informações e disponibilizá-las para análises estruturadas.

---

## 3. Público-alvo

O projeto considera como público de interesse:

- Pessoas que desejam ingressar nas áreas de Dados e Inteligência Artificial.
- Profissionais em transição de carreira.
- Profissionais que desejam evoluir ou se especializar nessas áreas.
- Pessoas interessadas em compreender as exigências e tendências do mercado de trabalho.

Esse público representa o contexto de utilização dos dados. Não implica a implementação de contas, perfis ou funcionalidades personalizadas.

---

## 4. Abrangência funcional

### 4.1. Mercado geográfico

O mercado inicial será o brasileiro.

Serão consideradas:

- Vagas presenciais localizadas no Brasil.
- Vagas híbridas localizadas no Brasil.
- Vagas remotas destinadas a pessoas residentes no Brasil.

Oportunidades internacionais não fazem parte do escopo inicial.

### 4.2. Áreas profissionais

O Radar de Vagas terá como foco seis áreas:

1. Engenharia de Dados.
2. Análise de Dados.
3. Ciência de Dados.
4. Engenharia de Machine Learning.
5. Inteligência Artificial.
6. Business Intelligence (BI).

A classificação das oportunidades deverá considerar essas áreas, respeitando as regras de categorização que forem posteriormente definidas.

---

## 5. Informações de interesse

O projeto deverá buscar, quando disponibilizadas pelas fontes, informações relacionadas a:

| Categoria | Informações |
|---|---|
| Identificação | Cargo e empresa |
| Localização | Cidade, estado e região |
| Modalidade | Presencial, híbrido ou remoto |
| Senioridade | Estágio, júnior, pleno, sênior e liderança |
| Remuneração | Salário e informações relacionadas à remuneração |
| Benefícios | Benefícios oferecidos |
| Competências técnicas | Hard skills |
| Competências comportamentais | Soft skills |
| Formação | Escolaridade e qualificações exigidas |
| Experiência | Tempo e tipo de experiência solicitados |
| Certificações | Certificações exigidas ou desejáveis |
| Idiomas | Idiomas e níveis de proficiência solicitados |
| Publicação | Data de publicação da oportunidade |
| Origem | Portal de emprego e link da oportunidade |

Nem todas as fontes disponibilizam todos esses campos.

Informações ausentes deverão permanecer sem preenchimento artificial, utilizando `NULL` quando apropriado.

---

## 6. Coleta de dados

A coleta será realizada por meio de coletores independentes, desenvolvidos para cada fonte.

Diretrizes:

- Iniciar a implementação com uma única fonte.
- Avaliar as condições de uso e permissões antes de realizar coleta real.
- Utilizar fixtures sintéticas durante o desenvolvimento inicial.
- Preservar os dados originais recebidos.
- Identificar a fonte de origem.
- Registrar timestamps de coleta em UTC.
- Identificar a execução responsável pela coleta.
- Manter a possibilidade de evolução para novas fontes.

APIs oficiais poderão ser utilizadas quando disponíveis e adequadas.

Web scraping poderá ser considerado quando respeitar as condições de uso e permissões aplicáveis.

A frequência desejada de coleta é diária, mas a execução inicial será manual por CLI. O agendamento automático será avaliado posteriormente.

Acesso técnico a uma fonte não significa autorização automática para coletar, armazenar, transformar ou divulgar seus dados.

---

## 7. Histórico e ciclo de vida das oportunidades

O histórico do Radar começará na primeira coleta oficial realizada pelo projeto.

Não haverá importação de vagas históricas anteriores ao início da coleta.

As informações deverão permitir acompanhar a evolução das oportunidades ao longo das execuções.

O ciclo de vida inicialmente considerado contempla:

- Encontrada.
- Ativa.
- Possivelmente encerrada.
- Encerrada.

A ausência de uma oportunidade em uma única coleta não será suficiente para confirmar seu encerramento.

Os registros históricos não deverão ser excluídos automaticamente.

As regras detalhadas para identificação de duplicidades, alterações e encerramentos serão definidas posteriormente.

---

## 8. Análises pretendidas

O projeto deverá permitir analisar características e padrões do mercado de trabalho nas áreas contempladas.

Entre os temas de interesse estão:

- Distribuição de oportunidades por cargo e área profissional.
- Distribuição por senioridade.
- Competências técnicas mais solicitadas.
- Competências comportamentais mais solicitadas.
- Relação entre cargos, competências e remuneração.
- Distribuição geográfica das oportunidades.
- Distribuição por modalidade de trabalho.
- Exigências de formação e experiência.
- Frequência de certificações e idiomas exigidos.
- Evolução das oportunidades ao longo do histórico coletado.

A primeira entrega analítica utilizará consultas SQL diretamente no PostgreSQL.

O dbt será utilizado na evolução da camada analítica, respeitando a sequência definida no planejamento técnico.

Não fazem parte do escopo inicial dashboards interativos ou relatórios automatizados.

---

## 9. Princípios de qualidade e confiabilidade

O projeto deverá respeitar os seguintes princípios:

1. Preservar os dados originais.
2. Não inventar informações ausentes.
3. Utilizar `NULL` quando apropriado.
4. Manter a identificação da fonte de origem.
5. Registrar timestamps e execuções.
6. Preservar a rastreabilidade das transformações.
7. Diferenciar dados reais de dados sintéticos.
8. Evitar duplicidades conforme regras aprovadas.
9. Não considerar uma oportunidade encerrada sem evidências suficientes.
10. Registrar erros e resultados das execuções.

As regras de normalização e os critérios quantitativos de qualidade serão definidos em etapas posteriores.

---

## 10. Limites do produto

O Radar de Vagas será exclusivamente um projeto educacional e demonstrativo.

Não fazem parte do escopo atual:

- SaaS ou produto comercial.
- Monetização.
- Autenticação e contas de usuários.
- Favoritos ou acompanhamento personalizado de vagas.
- Recomendações de oportunidades por Inteligência Artificial.
- Correspondência entre candidatos e vagas.
- Trilhas de estudo personalizadas.
- Aplicativo mobile.
- Exportação de relatórios.
- Dashboard interativo.
- API pública.

Qualquer inclusão dessas funcionalidades dependerá de aprovação explícita do responsável pelo projeto.

---

## 11. Decisões pendentes

Os seguintes pontos ainda precisam de avaliação e definição:

- Primeiro portal de emprego a ser integrado.
- Permissões específicas de coleta, armazenamento, transformação e divulgação de cada fonte.
- Critérios de deduplicação.
- Estratégia de armazenamento do histórico de alterações.
- Critérios para confirmação do encerramento de oportunidades.
- Regras de normalização de cargos e senioridade.
- Tratamento de salários, periodicidade e benefícios.
- Estratégia de identificação e classificação de hard skills e soft skills.
- Regras de normalização de localização.
- Critérios quantitativos de qualidade dos dados.
- Estratégia de agendamento automático.
- Infraestrutura definitiva de produção.

Essas decisões deverão ser registradas antes de orientar implementações que dependam delas.

---

## 12. Critério de sucesso do projeto

O sucesso do Radar de Vagas será inicialmente determinado pela capacidade de:

- Coletar dados de fontes autorizadas.
- Preservar os dados originais.
- Armazenar informações de maneira estruturada.
- Processar e normalizar dados conforme regras definidas.
- Manter histórico e rastreabilidade.
- Executar testes que comprovem o funcionamento.
- Disponibilizar dados confiáveis para análises SQL.

O resultado esperado é um pipeline de dados operacional, documentado e adequado para demonstrar competências de Engenharia de Dados em um portfólio profissional.