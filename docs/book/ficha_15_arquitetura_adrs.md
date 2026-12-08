# Ficha 15 · Arquitetura e ADRs

Fundamentação: SOMMERVILLE (2018), seção 6.3.1 (arquitetura em camadas); MARTIN (2019) (persistência como detalhe); KUNCE; GOBY (2022) (registros de decisão de arquitetura).

![Camadas](img/camadas.png)

| Camada | Arquivo | Responsabilidade | Pode depender de |
|---|---|---|---|
| Apresentação | `templates/`, `static/painel.js` | telas e painel | API/rotas |
| Orquestração | `web.py`, `api.py` | ler requisição, chamar regra, gravar, responder | `servicos`, `models`, `seguranca` |
| Transversal | `seguranca.py` | sessão, CSRF, perfis, cabeçalhos, erros, logs | `models` |
| **Regra de negócio** | `servicos.py` | estados, perfis, glosa, líquido, validação | **nada** (pura) |
| Persistência | `models.py`, SQLite | tabelas e relações | SQLAlchemy |

Regra de dependência: `servicos.py` não importa Flask nem `models` (verificável: o arquivo só importa `decimal`). Por isso `test_servicos*.py` roda sem servidor e sem banco.

## Registro de decisões

| ADR | Decisão | Alternativa descartada | Consequência principal |
|---|---|---|---|
| [001](../adr/ADR-001-regra-fora-da-rota.md) | Regra em `servicos.py`, fora da rota | Validar dentro das rotas | Testes rápidos; disciplina para não "vazar" regra |
| [002](../adr/ADR-002-sqlite-e-sqlalchemy.md) | SQLite + SQLAlchemy | PostgreSQL em contêiner | Reprodução simples; sem migrações |
| [003](../adr/ADR-003-autenticacao-por-sessao.md) | Sessão assinada + senha em hash | JWT | Revogação imediata; API só para o mesmo site |
| [004](../adr/ADR-004-glosa-entidade-propria-e-centavos.md) | Glosa como tabela; dinheiro em centavos | Campo único; Float/Decimal | Histórico e soma exata |
| [005](../adr/ADR-005-api-versionada-somente-leitura.md) | `/api/v1` somente leitura | API completa já na v1.0 | Menor superfície de ataque |

**API versionada:** prefixo `/api/v1`, campo `versao` na resposta e erros JSON padronizados; mudanças incompatíveis iriam para `/api/v2`.
