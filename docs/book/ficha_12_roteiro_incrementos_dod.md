# Ficha 12 · Roteiro de incrementos e Definição de Pronto (DoD)

Fundamentação: COHN (2011), cap. 13–14 (backlog e iterações); PRESSMAN; MAXIM (2021), cap. 4 (4.5–4.7: avaliação, go/no-go, evolução); SOMMERVILLE (2018), 2.1.2 e 2.3.2 (desenvolvimento e entrega incrementais).

| Incremento | Entrega | Hipótese | Go / no-go (critério de decisão) |
|---|---|:--:|---|
| **1** · 10/11 | Login por perfil; emitir e listar OS/OFB vinculada a contrato, estado persistido | H1 | **Go** se a suíte estiver verde, a OS persistir após reinício **e** H1 for confirmada por ao menos 2 de 3 usuários (Ficha 18). |
| **2** · 24/11 | Recebimento provisório/definitivo, não conformidade obrigatória, devolução e correção, **glosa**, faturamento pelo valor líquido, acesso por perfil, histórico | H2, H3 | **Go** se **nenhuma** transição indevida passar nos testes e **nenhuma** glosa sem não conformidade/motivo for aceita. |
| **3** · 08/12 | `GET /api/v1/os` em JSON, painel consumindo a API, endurecimento OWASP, release v1.0 | H4 | **Go para o Demo Day** se a reprodução por outra equipe tiver sucesso (Ficha 19). |

## Máquina de estados (resumo; modelo completo na Ficha 14)

`Emitida → Recebida provisoriamente → (Em correção ⇄ Recebida provisoriamente) → Recebida definitivamente → Faturamento autorizado`

## Definição de Pronto (DoD) da equipe

Partindo do modelo da Aula 10, ampliada para 7 itens:

1. Critérios de aceitação da história atendidos **e demonstráveis** (Ficha 13).
2. Regra de negócio **fora da rota** (`servicos.py`) e coberta por teste `pytest` verde.
3. Dado **persiste** após reiniciar a aplicação.
4. Commit com mensagem legível e README atualizado.
5. Ficha correspondente do Book atualizada **com a evidência** (saída do teste, hash do commit ou link).
6. Regra de acesso por perfil verificada por teste (nenhuma ação sem autorização).
7. Outra pessoa consegue executar seguindo **apenas** o Book (Ficha 19).
