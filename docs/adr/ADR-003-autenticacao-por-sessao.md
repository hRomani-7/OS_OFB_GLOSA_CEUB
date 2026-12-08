# ADR-003 · Autenticação por sessão assinada com senha em hash (em vez de JWT)

- **Status:** aceita
- **Contexto:** o acesso por perfil (gestor, fiscal, contratada) precisa de identidade confiável tanto na interface quanto na API. A API é consumida por uma página do mesmo sistema.
- **Decisão:** login com sessão em cookie assinado do Flask (`HttpOnly`, `SameSite=Lax`, `Secure` configurável), senha guardada com hash `scrypt` (Werkzeug), token CSRF por sessão, bloqueio após 5 falhas e mensagem de erro genérica. O perfil é lido do banco a cada requisição (não do cookie).
- **Alternativa considerada:** tokens JWT para a API.
- **Por que foi descartada:** a API só é consumida pelo mesmo site; JWT traria gestão de expiração/revogação e armazenamento do token no navegador sem benefício aqui. Ler o perfil do banco a cada requisição permite revogar acesso na hora.
- **Consequências:** (+) menos peças móveis e menos superfície de ataque; (+) revogação imediata; (−) a API não serve clientes externos sem sessão (aceito no escopo: ver ADR-005); (−) o bloqueio de tentativas fica em memória, por processo.
- **Fundamentação:** OWASP Top 10:2025 (A07 Authentication Failures; A04 Cryptographic Failures; A01 Broken Access Control); SOMMERVILLE (2018), cap. 8 (verificação e testes).
