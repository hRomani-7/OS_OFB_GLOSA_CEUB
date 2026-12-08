# OS_OFB_GLOSA_CEUB — Glosa Rastreável

Projeto Integrador · Desenvolvimento de Sistemas · Engenharia de Computação · CEUB · 2026/2.

Evolução do estudo de caso **OS_OFB_CEUB_FS**: além do fluxo da OS/OFB, o sistema exige a
**não conformidade** ao devolver uma entrega, permite ao fiscal aplicar **glosa** com motivo e valor
e só autoriza o faturamento pelo **valor líquido** (valor da OS − glosas).

> O caderno é o projeto, o MVP é o produto. **Quem lê o caderno, constrói o MVP.**
> O Book está em [`docs/book/`](docs/book/README.md).

**Versão:** v1.0.0 · **Notas:** [CHANGELOG.md](CHANGELOG.md) · **Segurança:** [docs/seguranca.md](docs/seguranca.md)

## Guia de reprodução (Ficha 19 do Book)

| Passo | Comando | Resultado esperado |
|---|---|---|
| 1. Clonar | `git clone <URL_DO_REPOSITORIO>` e `cd OS_OFB_GLOSA_CEUB` | Pasta do projeto |
| 2. Ambiente | `python -m venv .venv` e ativar (`.venv\Scripts\activate` no Windows; `source .venv/bin/activate` no Linux/macOS) | Prompt com `(.venv)` |
| 3. Dependências | `pip install -r requirements.txt` (versões testadas em `requirements.lock`) | Flask, Flask-SQLAlchemy e pytest instalados |
| 4. Testes | `python -m pytest` | `205 passed` |
| 5. Executar | `cd src` e `python app.py` (Windows PowerShell: `$env:OSOFB_SEED_PASSWORD="minha-senha"; python app.py`; Linux/macOS: `OSOFB_SEED_PASSWORD=minha-senha python app.py`) | Servidor em `http://127.0.0.1:5000`; usuários criados (a senha é a definida, ou uma sorteada e mostrada **uma vez** no terminal) |
| 6. Usar | Entrar como `gestor` → **Nova OS/OFB** → emitir. Entrar como `fiscal` → abrir a OS → **Receber provisoriamente** → **Devolver** (com não conformidade) → entrar como `contratada1` → **Reapresentar** → `fiscal` aplica **glosa** → **Receber definitivamente** → `gestor` **Autoriza faturamento** | Estado final *Faturamento autorizado* com valor líquido |
| 7. Persistência | `Ctrl+C`, subir de novo com `python app.py` | As OS continuam listadas (`src/instance/os_ofb.db`) |
| 8. API e painel | Logado, abrir `/api/v1/os` e `/painel` | JSON das OS e painel que consome a API |

Usuários de demonstração: `gestor`, `fiscal`, `contratada1` (contrato 01/2026), `contratada2` (contrato 02/2026).

### Alternativa com Docker (não validada no ambiente em que o Book foi gerado)

```
docker build -t os-ofb-glosa .
docker run --rm -p 8000:8000 -v osofb-dados:/app/src/instance os-ofb-glosa
```

## Estrutura

```
src/servicos.py    regra de negócio pura (estados, perfis, glosa, valor líquido) — ADR-001
src/models.py      persistência (SQLAlchemy/SQLite)
src/web.py         rotas da interface (apenas orquestram)
src/api.py         API REST versionada /api/v1 (somente leitura)
src/seguranca.py   sessão, CSRF, bloqueio de tentativas, cabeçalhos e erros
src/seed.py        usuários e contratos de demonstração
src/templates/     telas;  src/static/  CSS e painel.js
tests/             pytest (regras, fluxo web, API e segurança por categoria OWASP)
docs/adr/          registros de decisão de arquitetura (ADR-001 a ADR-005)
docs/book/         Book do projeto (Fichas 1 a 20)
docs/evidencias/   saídas reais de testes, auditoria e segurança antes/depois
```

## Máquina de estados

`Emitida → Recebida provisoriamente → (Em correção ⇄ Recebida provisoriamente) → Recebida definitivamente → Faturamento autorizado`

| Ação | Perfil | De → Para |
|---|---|---|
| receber_provisorio | fiscal | Emitida → Recebida provisoriamente |
| devolver_para_correcao (exige não conformidade) | fiscal, gestor | Recebida provisoriamente → Em correção |
| reapresentar | contratada | Em correção → Recebida provisoriamente |
| receber_definitivo | fiscal | Recebida provisoriamente → Recebida definitivamente |
| autorizar_faturamento (líquido > 0) | gestor | Recebida definitivamente → Faturamento autorizado |
| aplicar glosa (exige não conformidade, motivo e teto) | fiscal | em *Recebida provisoriamente* ou *definitivamente* (não muda o estado) |

## Roteiro de incrementos

| Incremento | Entrega | Hipótese |
|---|---|---|
| 1 | Login por perfil, emitir e listar OS com estado persistido | H1 |
| 2 | Recebimento, não conformidade, correção, **glosa**, faturamento líquido, histórico | H2, H3 |
| 3 | `GET /api/v1/os`, painel, endurecimento OWASP, release v1.0 | H4 |

---
Base didática: CEUB · Professor Uender Amaral (estudo de caso OS_OFB_CEUB_FS).
