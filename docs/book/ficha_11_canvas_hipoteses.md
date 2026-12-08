# Ficha 11 · Canvas de hipóteses

Formato: GOTHELF; SEIDEN (2022), cap. 2–4 (Canvas do Lean UX). Prioridade por **risco**: testar primeiro o que, se estiver errado, derruba o projeto.

| # | Acreditamos que… | Saberemos quando… | Risco | Inc. |
|---|---|---|:--:|:--:|
| **H1** | ter o estado de cada OS/OFB em um único lugar reduz a consulta à planilha paralela | o fiscal responde "em que etapa está esta OS?" só pela listagem, em até **1 minuto** | Alto | 1 |
| **H2** | exigir a não conformidade ao devolver a OS, e separar os perfis (gestor, fiscal, contratada), evita devolução sem evidência e ações indevidas | **toda** OS devolvida tem a não conformidade registrada, e **nenhuma** transição é executada por perfil não autorizado nos testes | Alto | 2 |
| **H3** | calcular a glosa no sistema (motivo obrigatório, teto no valor da OS, valor líquido automático) evita glosa sem evidência e faturamento do valor cheio | toda glosa tem motivo e a soma nunca passa do valor da OS; o faturamento autorizado usa **valor líquido = valor − glosas** em 100% dos testes e dos cenários de validação | Alto | 2 |
| **H4** | expor as ordens em `/api/v1/os` permite integrar painéis sem duplicar regra | uma tela (painel) consome a API **sem acessar o banco diretamente** | Baixo | 3 |

**Ordem de teste (por risco):** H1 → H3 → H2 → H4. H3 é a hipótese que **evolui** o modelo OS_OFB (a glosa estava fora do escopo do caso original).

**Pressuposto assumido (a validar na Ficha 18):** que o Fiscal Técnico de fato glosa com base em não conformidade registrada, e não de forma livre.
