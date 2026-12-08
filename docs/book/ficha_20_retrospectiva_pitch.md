# Ficha 20 · Retrospectiva e pitch final

Fundamentação: os quatro autores da Aula 10 — GOTHELF; SEIDEN (2022) (hipóteses), COHN (2011) (histórias e iterações), SOMMERVILLE (2018) (incrementos e testes), PRESSMAN; MAXIM (2021) (go/no-go).

## Retrospectiva (rascunho a ajustar com a **sua** experiência)
| O que funcionou | O que não funcionou | O que mudaríamos |
|---|---|---|
| Regra pura em `servicos.py`: testes rápidos e a varredura de 90 combinações deu confiança na máquina de estados. | Não houve usuário real nos Incrementos 1 e 2; H1 a H4 ainda dependem da Ficha 18. | Marcar a validação com usuário **antes** de codar o incremento, não depois. |
| Valores em centavos evitaram erro de arredondamento. | Sem migrações de banco: mudar o esquema obriga a apagar o `.db`. | Adotar Alembic na v1.1. |
| Teste de mutação manual mostrou que os testes pegam regra quebrada. | O bloqueio de login é por processo (memória). | Mover o contador para armazenamento compartilhado. |
| Evidência "antes × depois" no esqueleto original deixou a segurança verificável. | Docker não foi validado. | Rodar `docker build` num ambiente com Docker e registrar. |

**[PREENCHER: 2 ou 3 linhas pessoais — o que VOCÊ aprendeu e o que foi mais difícil.]**

## Decisões go/no-go que mudaram o rumo
- Inc. 1: valores deixaram de ser `Float` e passaram a centavos (ADR-004), após o teste `1e400`.
- Inc. 2: glosa passou a exigir **não conformidade registrada** (R-GLOSA-1), tornando a H2 e a H3 interdependentes.
- Inc. 3: API ficou **somente leitura** (ADR-005) para reduzir a superfície de ataque.

## Pitch final (45 segundos)
"Para o **Fiscal Técnico de contrato de TIC**, que enfrenta **glosa contestável e faturamento sem evidência**, entregamos o **Glosa Rastreável**: um sistema que exige a **não conformidade** ao devolver uma entrega, deixa o fiscal **aplicar glosa com motivo e valor** e só autoriza o faturamento pelo **valor líquido**. Em três incrementos saímos de *emitir e listar* para o *fluxo completo com glosa* e uma *API versionada com painel*, com **205 testes verdes**, riscos **OWASP** tratados com evidência antes e depois e **release v1.0**. Sabemos que funciona porque o fluxo roda de ponta a ponta, os dados persistem e nenhuma transição indevida passa nos testes; **falta** confirmar com usuários reais (Ficha 18)."

## Roteiro da defesa (15 a 20 min)
1. **Problema e usuário** (2 min): Fichas 3, 4, 8.
2. **A jornada** (3 min): H1 a H4, os 3 incrementos e as 3 decisões acima (Fichas 11, 12, 16).
3. **Demonstração ao vivo** (6 min): `python app.py` → gestor emite → fiscal recebe, devolve (tente sem NC: recusa) → contratada reapresenta → glosa (tente acima do valor: recusa) → definitivo → gestor fatura (R$ 1.200,00) → `/painel`. Mostre `python -m pytest` verde.
4. **Reprodução** (2 min): README e Ficha 19.
5. **Arguição individual** (cada integrante): veja `docs/book/COMO_EXPLICAR.md`.
