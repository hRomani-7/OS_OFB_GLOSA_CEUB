# ADR-004 · Glosa como entidade própria e valores em centavos

- **Status:** aceita
- **Contexto:** a glosa é a **evolução** do modelo OS_OFB (H3). Uma OS pode ter mais de uma glosa, cada uma com motivo, valor, autor e data; o valor líquido precisa ser exato.
- **Decisão:** (1) tabela `Glosa` ligada à `Ordem` (1–N), em vez de um campo `valor_glosa` na ordem; (2) todos os valores monetários como **inteiros em centavos**, convertidos de/para texto em `servicos.py`; (3) valor líquido calculado (propriedade), nunca armazenado; (4) toda glosa gera também um `Evento` de auditoria.
- **Alternativas consideradas:** campo único `valor_glosa` + `motivo_glosa` na ordem; `Float`/`Decimal` no banco.
- **Por que foram descartadas:** o campo único perde histórico e impede mais de uma glosa; `Float` gera erro de arredondamento em dinheiro e `Decimal` no SQLite emite alertas e é convertido para ponto flutuante.
- **Consequências:** (+) histórico e motivo por glosa; (+) soma exata e testável (R-GLOSA-2, R-LIQUIDO); (+) valor líquido não pode ficar inconsistente, pois é derivado; (−) mais uma tabela e um join; (−) a interface precisa formatar centavos (`brl`).
- **Fundamentação:** COHN (2011), cap. 13–14 (critérios de aceitação mensuráveis); SOMMERVILLE (2018), seção 5.4.2 (modelagem de estados e dados).
