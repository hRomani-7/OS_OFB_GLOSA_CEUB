# Ficha 17 · Plano e evidências de teste

Fundamentação: SOMMERVILLE (2018), seção 8.2, p. 218 (desenvolvimento dirigido por testes); PRESSMAN; MAXIM (2021), cap. 19.

**Estratégia:** (1) regras puras testadas sem servidor (unitário); (2) fluxo pela interface com o cliente de teste do Flask e um banco SQLite temporário por teste (integração); (3) API; (4) segurança por categoria OWASP. Comando: `python -m pytest`. Saída completa: `docs/evidencias/pytest_verbose.txt`.

**Resultado:** `205 passed`.

| Arquivo | Testes |
|---|---:|
| `tests/test_api.py` | 9 |
| `tests/test_seguranca.py` | 26 |
| `tests/test_servicos.py` | 27 |
| `tests/test_servicos_inc2.py` | 117 |
| `tests/test_web_inc1.py` | 12 |
| `tests/test_web_inc2.py` | 14 |

## Rastreabilidade história → teste

| História | Regras | Testes principais |
|---|---|---|
| US01 Login | R-PERFIL | `test_login_correto_entra`, `test_login_errado_mensagem_generica`, `test_bloqueio_apos_5_falhas`, `test_a07_*` |
| US02 Emitir | R-EMISSAO, R-PERFIL | `test_emissao_invalida`, `test_gestor_emite_ordem_no_estado_emitida`, `test_fiscal_e_contratada_nao_emitem` |
| US03 Listar | R-ESCOPO | `test_lista_mostra_ordens`, `test_ordem_persiste_apos_reiniciar`, `test_contratada_so_ve_o_proprio_contrato` |
| US04/US07 Receber | R-TRANSICAO | `test_fluxo_feliz_completo`, `test_fiscal_recebe_provisoria_e_definitivamente`, `test_transicao_fora_da_maquina_409` |
| US05/US06 Devolver e reapresentar | R-NC | `test_devolver_exige_nao_conformidade`, `test_devolver_registra_nc_e_contratada_reapresenta` |
| US08 Glosa | R-GLOSA-1/2/3 | `test_glosa_exige_nao_conformidade_registrada`, `test_glosa_nao_supera_valor_da_ordem`, `test_glosa_so_do_fiscal`, `test_glosa_so_em_recebida` |
| US09 Faturamento | R-LIQUIDO, R-FATURA | `test_valor_liquido`, `test_faturamento_pelo_valor_liquido`, `test_glosa_total_impede_faturamento` |
| US10 Histórico | — | `test_historico_registra_quem_fez_o_que` |
| US11/US12 API e painel | — | `tests/test_api.py` (9 testes) |
| US13 Segurança | OWASP | `tests/test_seguranca.py` (A01 a A10) |

## Qualidade dos próprios testes
Teste de mutação **manual** (3 mutantes, ver Ficha 16): todos foram detectados. Não foi medida cobertura de linhas (`pytest-cov`) — limite declarado.

## Falha real encontrada e corrigida por teste
`test_para_centavos_invalido[1e400]` falhou com `decimal.InvalidOperation` (o valor derrubava `quantize` e viraria erro 500). Correção: limite máximo de valor em `servicos.py`. No esqueleto original, o mesmo valor era gravado como `inf` (`docs/evidencias/seguranca_antes.txt`).
