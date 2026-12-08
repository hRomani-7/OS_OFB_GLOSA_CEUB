# ADR-005 · API `/api/v1` somente leitura, mesmas regras de escopo da interface

- **Status:** aceita
- **Contexto:** H4 pede que painéis consumam as ordens sem duplicar regra nem acessar o banco.
- **Decisão:** blueprint `api.py` com `GET /api/v1/os` (filtro `?estado=`) e `GET /api/v1/os/<id>`, respostas JSON com campo `versao`, erros em JSON (`401`, `404`, `400`, `405`), mesmo escopo por contrato da interface (`ordens_visiveis`). Mudanças de estado **continuam só pela interface** (que passa por `servicos.transicionar`). CSP restritiva (`default-src 'self'`) e `painel.js` externo que usa apenas `textContent`.
- **Alternativa considerada:** API completa (POST/PUT) já na v1.0.
- **Por que foi descartada:** ampliaria a superfície de ataque e o escopo; a hipótese H4 só exige consumo de leitura. O prefixo `/v1` deixa espaço para evolução sem quebrar clientes.
- **Consequências:** (+) pequena e testável; (+) regra de acesso única; (−) integradores externos precisariam de autenticação por token (ficou **fora do escopo**, registrado como F no backlog); (−) a API depende da sessão do navegador.
- **Fundamentação:** FERREIRA (2021), interface de programação de aplicações (API) e web services; MARTIN (2019); OWASP Top 10:2025 (A01, A02, A05).
