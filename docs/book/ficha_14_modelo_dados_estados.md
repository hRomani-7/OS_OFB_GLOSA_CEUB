# Ficha 14 · Modelo de dados e máquina de estados

Fundamentação: SOMMERVILLE (2018), seção 5.4.2, p. 137–138, Fig. 5.16 (modelagem de comportamento por estados).

## Máquina de estados da OS/OFB

![Máquina de estados](img/estados.png)

| Estado atual | Ação | Perfil | Novo estado | Regra extra |
|---|---|---|---|---|
| Emitida | receber_provisorio | fiscal | Recebida provisoriamente | — |
| Recebida provisoriamente | devolver_para_correcao | fiscal, gestor | Em correção | **R-NC**: não conformidade ≥ 10 caracteres |
| Em correção | reapresentar | contratada | Recebida provisoriamente | — |
| Recebida provisoriamente | receber_definitivo | fiscal | Recebida definitivamente | — |
| Recebida definitivamente | autorizar_faturamento | gestor | Faturamento autorizado | **R-FATURA**: valor líquido > 0 |

A **glosa** não muda o estado: é um registro adicional (entidade `Glosa`) permitido em *Recebida provisoriamente* e *Recebida definitivamente*, pelo fiscal, desde que a OS tenha não conformidade registrada.
Qualquer combinação fora da tabela é recusada (`TransicaoInvalidaError` → HTTP 409; perfil errado → `PerfilNaoAutorizadoError` → HTTP 403). A varredura de todas as 90 combinações (5 estados × 6 ações × 3 perfis) está em `tests/test_servicos_inc2.py::test_nenhuma_transicao_indevida_passa`.

## Modelo de dados

![Modelo entidade-relacionamento](img/er.png)

Decisões de modelagem:
- Dinheiro em **centavos inteiros** (ADR-004).
- `Ordem.nao_conformidade` guarda a **última** não conformidade; o histórico completo está em `Evento.observacao`.
- `Usuario.contrato_id` só é preenchido para a contratada (R-ESCOPO).
- O valor líquido **não é armazenado**: é calculado (`valor − Σ glosas`), para nunca ficar inconsistente.
- O SQLite não impõe chaves estrangeiras por padrão; a existência do contrato é validada no código (ADR-002).
