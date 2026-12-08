# Ficha 13 · Histórias e critérios de aceitação

Formato: COHN (2011), cap. 13–14 (histórias de usuário); critérios no formato *Dado / Quando / Então*. Estimativa em **pontos de história** (escala 1–2–3–5), relativa: US02 = 3 é a referência. Estimativas são da equipe e servem para planejar, não para prometer prazo.

## Regras de negócio nomeadas (rastreáveis até os testes)

| Regra | Enunciado |
|---|---|
| R-EMISSAO | A OS nasce válida: objeto obrigatório, valor > 0, vinculada a um contrato; estado inicial *Emitida*. |
| R-PERFIL | Cada ação tem perfis autorizados; perfil não autorizado é recusado. |
| R-TRANSICAO | Só existem as transições da máquina de estados; qualquer outra é recusada. |
| R-NC | Devolver para correção exige **não conformidade** descrita (mínimo de 10 caracteres). |
| R-GLOSA-1 | Só se glosa OS que **já tenha não conformidade registrada**. |
| R-GLOSA-2 | Glosa exige motivo (mínimo de 10 caracteres), valor > 0, e a soma das glosas **não pode superar** o valor da OS. |
| R-GLOSA-3 | Glosa só em OS *Recebida provisoriamente* ou *Recebida definitivamente*, e só pelo **fiscal**. |
| R-LIQUIDO | Valor líquido = valor da OS − soma das glosas. |
| R-FATURA | Faturamento só autorizado a partir de *Recebida definitivamente*, pelo **gestor**, com valor líquido > 0. |
| R-ESCOPO | Contratada só enxerga as OS do **seu** contrato. |

## Backlog priorizado

| ID | História | Inc. | Pts | Hip. |
|---|---|:--:|:--:|:--:|
| US01 | Como **usuário do contrato**, quero entrar com login e senha, para que o sistema saiba o meu perfil. | 1 | 3 | H1/H2 |
| US02 | Como **Gestor**, quero emitir uma OS/OFB vinculada a um contrato, para registrar a demanda com estado inicial. | 1 | 3 | H1 |
| US03 | Como **Fiscal**, quero ver o estado de cada OS em uma lista, para saber a etapa sem consultar a planilha. | 1 | 2 | H1 |
| US04 | Como **Fiscal**, quero receber a OS provisoriamente, para iniciar a conferência da entrega. | 2 | 2 | H2 |
| US05 | Como **Fiscal**, quero devolver a OS para correção descrevendo a não conformidade, para ter evidência do defeito. | 2 | 3 | H2 |
| US06 | Como **Contratada**, quero reapresentar a OS corrigida, para voltar à conferência. | 2 | 1 | H2 |
| US07 | Como **Fiscal**, quero receber a OS definitivamente, para encerrar a conferência. | 2 | 1 | H2 |
| US08 | Como **Fiscal**, quero aplicar glosa com motivo e valor, para descontar a parte não conforme com evidência. | 2 | 5 | H3 |
| US09 | Como **Gestor**, quero autorizar o faturamento pelo valor líquido, para pagar só o que foi aceito. | 2 | 3 | H3 |
| US10 | Como **usuário do contrato**, quero ver o histórico de eventos da OS, para saber quem fez o quê e quando. | 2 | 2 | H2 |
| US11 | Como **integrador de painéis**, quero `GET /api/v1/os` em JSON, para consumir as ordens sem acessar o banco. | 3 | 3 | H4 |
| US12 | Como **Fiscal**, quero um painel que consuma a API, para acompanhar as OS num só lugar. | 3 | 3 | H4 |
| US13 | Como **equipe**, queremos tratar os riscos OWASP e publicar a v1.0, para entregar um produto seguro e reproduzível. | 3 | 5 | — |

Total: **36 pontos**. Capacidade assumida: Inc. 1 ≈ 8, Inc. 2 ≈ 17, Inc. 3 ≈ 11 (o Inc. 2 é o mais pesado de propósito, porque concentra as hipóteses de maior risco).

## Critérios de aceitação

**US01 — Login**
- *Dado* um usuário cadastrado, *quando* informa login e senha corretos, *então* entra e vê a lista de OS.
- *Dado* uma senha errada, *quando* tenta entrar, *então* recebe a mensagem genérica "Login ou senha inválidos" (sem dizer qual dos dois errou).
- *Dado* 5 tentativas erradas seguidas, *quando* tenta de novo, *então* fica bloqueado por alguns minutos.

**US02 — Emitir OS**
- *Dado* o Gestor logado, *quando* informa objeto, valor > 0 e contrato, *então* a OS é gravada no estado *Emitida*.
- *Dado* objeto vazio, valor ≤ 0 ou contrato ausente, *então* a OS **não** é gravada e a mensagem de erro aparece (R-EMISSAO).
- *Dado* um Fiscal ou uma Contratada, *quando* tenta emitir, *então* é recusado (R-PERFIL).

**US03 — Listar**
- *Dado* OS gravadas, *quando* o Fiscal abre `/os`, *então* vê id, objeto, valor, estado e contrato de cada uma.
- *Dado* a aplicação reiniciada, *então* as mesmas OS continuam listadas.
- *Dado* uma Contratada, *então* vê apenas as OS do seu contrato (R-ESCOPO).

**US04/US07 — Receber**
- *Dado* uma OS *Emitida*, *quando* o Fiscal recebe provisoriamente, *então* o estado passa a *Recebida provisoriamente*.
- *Dado* uma OS *Recebida provisoriamente*, *quando* o Fiscal recebe definitivamente, *então* vai a *Recebida definitivamente*.
- *Dado* qualquer outro estado de origem ou outro perfil, *então* é recusado (R-TRANSICAO, R-PERFIL).

**US05/US06 — Devolver e reapresentar**
- *Dado* uma OS *Recebida provisoriamente*, *quando* o Fiscal devolve **com** não conformidade (≥ 10 caracteres), *então* o estado vai a *Em correção* e a não conformidade fica registrada.
- *Dado* a devolução **sem** não conformidade, *então* é recusada (R-NC).
- *Dado* uma OS *Em correção*, *quando* a Contratada reapresenta, *então* volta a *Recebida provisoriamente*.

**US08 — Glosa**
- *Dado* uma OS com não conformidade e *Recebida provisoriamente*, *quando* o Fiscal informa motivo e valor dentro do limite, *então* a glosa é registrada e o valor líquido é recalculado.
- *Dado* uma OS **sem** não conformidade, *então* a glosa é recusada (R-GLOSA-1).
- *Dado* valor ≤ 0, motivo curto ou soma de glosas acima do valor da OS, *então* é recusada (R-GLOSA-2).

**US09 — Faturamento**
- *Dado* uma OS *Recebida definitivamente* com glosas, *quando* o Gestor autoriza, *então* o estado vai a *Faturamento autorizado* e o valor a faturar é o líquido (R-LIQUIDO, R-FATURA).
- *Dado* uma OS fora de *Recebida definitivamente*, *então* a autorização é recusada.

**US10 — Histórico**
- *Dado* qualquer transição ou glosa, *então* fica um evento com ação, estados, autor e data, visível no detalhe da OS.

**US11/US12 — API e painel**
- *Dado* um usuário autenticado, *quando* chama `GET /api/v1/os`, *então* recebe JSON com as OS (e só as permitidas ao seu perfil).
- *Dado* um chamador não autenticado, *então* recebe `401` em JSON.
- *Dado* o painel `/painel`, *então* os dados vêm da API via `fetch`, sem consulta direta ao banco.

**US13 — Segurança e release**
- *Dado* um `POST` sem token CSRF, *então* é recusado com `400`.
- *Dado* entrada com HTML/SQL malicioso, *então* é escapada/parametrizada (nada executa).
- *Dado* o repositório limpo, *quando* se segue o guia da Ficha 19, *então* testes passam e o sistema sobe; a tag `v1.0.0` marca a release.
