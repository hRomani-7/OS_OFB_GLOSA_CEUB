# Segurança — OWASP Top 10:2025 (antes × depois)

Fonte da lista: OWASP Foundation, *OWASP Top 10:2025* (https://top10.owasp.org/2025/, consultado em 07/12/2026).
**Antes** = esqueleto OS_OFB do professor, executado de verdade (`docs/evidencias/seguranca_antes.txt`, gerado por `seguranca_antes.py`).
**Depois** = esta versão v1.0 (`docs/evidencias/seguranca_depois.txt`, gerado por `scripts/evidencia_seguranca_depois.py`, e os testes `tests/test_seguranca.py`).

| Categoria | Antes (esqueleto) | Depois (v1.0) | Evidência |
|---|---|---|---|
| **A01** Broken Access Control | `/os` e `POST /os/nova` abertos a qualquer um (HTTP 200/302 sem login) | login obrigatório, perfis por ação, escopo por contrato; OS de outro contrato responde 404 | `test_a01_*`, `test_api_respeita_escopo_do_contrato` |
| **A02** Security Misconfiguration | `SECRET_KEY="troque-em-producao"` no código; `debug=True`; nenhum cabeçalho de segurança | chave do ambiente ou gerada fora do Git; debug só com `OSOFB_DEBUG=1`; CSP, nosniff, X-Frame-Options, Referrer-Policy, no-store; cookie HttpOnly + SameSite | `test_a02_*` |
| **A03** Software Supply Chain Failures | dependências com `>=` sem trava | `requirements.lock` com versões testadas; `pip-audit`: nenhuma vulnerabilidade conhecida (07/12/2026) | `test_a03_*`, `docs/evidencias/pip_audit.txt` |
| **A04** Cryptographic Failures | sem usuários nem senhas | senha em hash `scrypt`; nunca em texto puro; segredo fora do Git | `test_a04_*` |
| **A05** Injection | ORM (já parametrizava); valor `1e400` virava `inf` e era gravado | ORM + validação de entrada; payloads SQL/XSS tratados como texto; Jinja com autoescape; `painel.js` só com `textContent` | `test_a05_*` |
| **A06** Insecure Design | qualquer ação a qualquer momento, sem regras | máquina de estados + perfis + R-NC/R-GLOSA/R-FATURA validadas por varredura estado × ação × perfil | `test_nenhuma_transicao_indevida_passa` (90 combinações: 5 estados × 6 ações × 3 perfis), `test_a06_*` |
| **A07** Authentication Failures | inexistente | mensagem genérica, hash fictício para login inexistente (sem enumeração), bloqueio após 5 falhas, sessão renovada no login, logout | `test_a07_*`, `test_bloqueio_apos_5_falhas` |
| **A08** Software or Data Integrity Failures | `POST` aceito sem token (HTTP 302) | token CSRF obrigatório em todo `POST` (HTTP 400 sem token) | `test_a08_*` |
| **A09** Security Logging & Alerting Failures | sem trilha | tabela `Evento` (quem/o quê/quando) + log de `login_falhou`, `login_bloqueado`, `acesso_negado` | `test_a09_*`, `test_historico_registra_quem_fez_o_que` |
| **A10** Mishandling of Exceptional Conditions | contrato inexistente e `1e400` aceitos; em `debug=True` o depurador exibiria o rastreio | validação antes de gravar; erro inesperado devolve mensagem genérica (HTML ou JSON) e o rastreio só vai ao log do servidor | `test_a10_*` |

## O que **não** foi feito (limites declarados)
- **HTTPS** não é embutido: em produção, usar proxy TLS e `OSOFB_COOKIE_SECURE=1`.
- **Bloqueio de login em memória**: vale por processo (com vários processos seria preciso armazenamento compartilhado).
- Sem **cadastro/troca de senha** pela interface e sem **autenticação de API por token** (ADR-003 e ADR-005).
- Não foi feito teste de penetração manual nem varredura dinâmica (ZAP); a evidência é de testes automatizados e das execuções acima.
