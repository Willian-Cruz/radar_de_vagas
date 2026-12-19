# Cadastro de fontes — Radar de Vagas

**Status:** Modelo inicial. **Nenhuma fonte foi avaliada ou autorizada.**
**Responsável pela classificação:** Responsável pelo projeto.

## 1. Regras

- Somente fontes classificadas como **Autorizada** podem realizar coleta real em PROD, respeitando as permissões específicas (`AGENTS.md`, seção 5).
- Acesso técnico a um site ou API não significa autorização para coletar, armazenar, transformar ou divulgar seus dados.
- Cada uso (coleta, armazenamento, transformação, divulgação) é avaliado separadamente.
- Fontes sintéticas usadas em DEV e testes são registradas à parte e nunca se misturam com fontes reais.

## 2. Classificação (proposta)

| Classificação | Significado |
|---|---|
| Autorizada | Condições verificadas e aprovadas pelo responsável para os usos listados. |
| Em avaliação | Documentação e termos em análise; sem coleta real. |
| Não autorizada | Uso não permitido ou não aprovado; sem coleta. |

## 3. Roteiro de avaliação de uma fonte

Preencher antes de classificar:

1. A fonte oferece API oficial? Quais são os termos de uso da API?
2. Os termos de uso do site permitem acesso automatizado? O `robots.txt` foi consultado?
3. Existem limites de requisição, necessidade de chave ou cadastro?
4. Os dados podem ser armazenados? Por quanto tempo?
5. Os dados podem ser transformados e analisados?
6. Os dados, ou agregados deles, podem ser divulgados no portfólio?
7. Os registros contêm dados pessoais (nome ou contato de recrutadores)? Ver `docs/data/lgpd-e-minimizacao.md`.
8. Quais campos da definição do produto a fonte fornece (seção 5 do `product-definition.md`)?
9. Riscos identificados e mitigação.

## 4. Fontes reais

| Fonte | Tipo (portal ou API) | Classificação | Coleta | Armazenamento | Transformação | Divulgação | Evidência (link e data da leitura dos termos) | Aprovado por e data |
|---|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | — | — |

## 5. Fontes sintéticas

| Fonte | Finalidade | Ambientes permitidos |
|---|---|---|
| (a definir na Etapa 3) | Fixture sintética para o primeiro coletor | DEV e testes |
