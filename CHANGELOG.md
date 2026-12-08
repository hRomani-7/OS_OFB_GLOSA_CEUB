# Notas de versão

## v1.0.0 — Release do Projeto Integrador (Incremento 3)

**Glosa Rastreável**: evolução do OS_OFB_CEUB_FS com não conformidade, glosa e faturamento pelo valor líquido.

### Novo
- `GET /api/v1/os` e `GET /api/v1/os/<id>` (JSON, somente leitura, com escopo por contrato) — US11.
- Painel `/painel` que consome a API via `fetch`, sem acesso direto ao banco — US12.
- Endurecimento OWASP Top 10:2025: CSP e demais cabeçalhos, CSRF, bloqueio de força bruta, erros sem vazamento, logs de segurança — US13 (evidência em `docs/seguranca.md`).
- `Dockerfile` (não validado no ambiente de geração: não havia daemon Docker) e `requirements.lock`.

### Incremento 2 (já incluído)
- Máquina de estados completa, devolução com **não conformidade obrigatória**, correção pela contratada.
- **Glosa** com motivo, valor, teto no valor da OS e exigência de não conformidade registrada; **valor líquido** e faturamento só se líquido > 0.
- Histórico de eventos por OS (auditoria).

### Incremento 1 (já incluído)
- Login por perfil (gestor, fiscal, contratada), emitir e listar OS vinculada a contrato, escopo por contrato, estado persistido em SQLite.

### Limites conhecidos
- Sem migrações de banco: ao atualizar de versões anteriores, apague `src/instance/os_ofb.db`.
- Bloqueio de login mantido em memória (vale por processo; com vários processos precisaria de armazenamento compartilhado).
- Sem HTTPS embutido: em produção, publicar atrás de proxy TLS e definir `OSOFB_COOKIE_SECURE=1`.
- Sem cadastro de usuários pela interface (usuários de demonstração via `seed`).
