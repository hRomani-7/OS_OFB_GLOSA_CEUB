# Como explicar cada decisão na arguição (cite autor e obra)

| Pergunta provável | Resposta curta | Onde está |
|---|---|---|
| Por que a regra fica em `servicos.py`? | Para testar sem servidor e reutilizar na API; arquitetura em camadas (Sommerville, 2018, 6.3.1). | ADR-001, Ficha 7 |
| Como garantem que nenhuma transição indevida passa? | Tabela `TRANSICOES` + teste que varre as 90 combinações estado × ação × perfil. | Ficha 14, `test_nenhuma_transicao_indevida_passa` |
| Por que centavos e não float? | Erro de arredondamento em dinheiro; soma exata. | ADR-004 |
| Por que a glosa exige não conformidade? | Para a glosa ter evidência (H2/H3); regra R-GLOSA-1. | Fichas 11 e 13 |
| Como sabem que os testes prestam? | Quebrei 3 regras de propósito e os testes falharam (2, 2 e 12). | Ficha 16 |
| Por que SQLite? | Reprodução em minutos; troca possível por variável de ambiente. | ADR-002 |
| Por que sessão e não JWT? | API só do mesmo site; revogação imediata. | ADR-003 |
| O que é H3 e como mediram? | Glosa calculada pelo sistema; líquido = valor − glosas em 100% dos testes. | Fichas 11 e 17 |
| O que falta? | Validação com usuário real, teste por outra equipe, Docker, HTTPS, migrações. | Fichas 18, 19, 20 |
| Segurança: o que mudou? | Tabela antes × depois, 10 categorias OWASP 2025. | `docs/seguranca.md` |

Dica: rode `python scripts/demo_fluxo.py` e leia a saída; ela conta a história do sistema em 11 passos.
Autores a saber citar: SOMMERVILLE (2018) arquitetura/estados/testes · COHN (2011) histórias e incrementos · GOTHELF & SEIDEN (2022) hipóteses · PRESSMAN & MAXIM (2021) go/no-go · MARTIN (2019) persistência como detalhe · OWASP Top 10:2025.
**Confira as páginas e seções citadas no seu exemplar dos livros antes da defesa**: elas vieram dos slides da Aula 10.
