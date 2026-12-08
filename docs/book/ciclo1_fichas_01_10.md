# Book · Ciclo 1 — Fichas 1 a 10 (Da ideia ao projeto)

> Projeto: **Glosa Rastreável (OS_OFB_GLOSA_CEUB)** — evolução do estudo de caso OS_OFB_CEUB_FS.
> Disciplina: Desenvolvimento de Sistemas · Engenharia de Computação · CEUB · 2026/2.
> Convenção: tudo marcado com **[PREENCHER]** é evidência que só pode vir de uma pessoa real
> (colega, usuário, outra equipe) e **não foi inventada**. Veja `docs/book/PENDENCIAS.md`.

---

## Ficha 1 · Classificação rápida

| Frase | Classificação | Justificativa |
|---|---|---|
| Quero usar React. | **Tecnologia** | Nomeia uma ferramenta; não diz quem sofre nem qual é a dor. |
| Quero criar um sistema de laboratório. | **Tema** | Área ampla, sem usuário identificável nem consequência. |
| Estudantes não sabem quais equipamentos estão disponíveis. | **Problema** | Há quem sofre (estudantes), uma dor (não saber) e uma consequência implícita (perda de tempo). |
| Uma aplicação para registrar a situação dos equipamentos. | **Solução** | Descreve o que será construído, não a necessidade de alguém. |
| Quero aplicar inteligência artificial. | **Tecnologia** | Meio, não problema: "IA não é um problema" (Aula 7). |

Mensagem central aplicada ao projeto: *"React não é um projeto. O projeto nasce na necessidade de alguém."*

---

## Ficha 2 · Cartões das três ideias

> As ideias abaixo nasceram do **Banco de situações** (Ficha 10) e do estudo de caso OS_OFB.
> As perguntas dos colegas na Feira **[PREENCHER]** só podem vir da dinâmica real em sala.
> Em cada cartão deixei "perguntas-guia que antecipei" — são minhas, não dos colegas.

### Ideia 1 — Glosa rastreável em ordens de serviço (OS/OFB)
- **Título provisório:** Glosa Rastreável
- **Usuário identificável:** Fiscal Técnico de contrato de TIC (e, ao lado dele, o Gestor do contrato e a Contratada).
- **Problema observado:** o fiscal precisa descontar (glosar) parte do valor de uma entrega com não conformidade, mas a justificativa, o valor e o estado da OS ficam espalhados em planilha, e-mail e memória.
- **Consequência:** glosa sem evidência (contestada pela contratada) ou faturamento do valor cheio de entrega com defeito.
- **Como é resolvido hoje:** planilha paralela e termos escritos à mão a cada recebimento.
- **Solução imaginada:** um sistema web em que cada OS tem estado único, não conformidade obrigatória na devolução e glosa com motivo e valor, calculando o valor líquido faturável.
- **Evidência ou pessoa a consultar:** estudo de caso OS_OFB (fluxo GCTIC); fiscal de contrato real **[PREENCHER: nome/cargo de quem for consultado]**.
- **Perguntas recebidas dos colegas:** **[PREENCHER]**
- *Perguntas-guia que antecipei:* quem pode glosar? existe teto de glosa? o que acontece com a OS depois da glosa?

### Ideia 2 — Controle de empréstimo de equipamentos do laboratório
- **Título provisório:** Lab Livre
- **Usuário identificável:** técnico do laboratório e estudantes que reservam máquinas.
- **Problema observado:** estudantes não sabem quais equipamentos estão livres ou com defeito.
- **Consequência:** deslocamento inútil e disputa por máquinas.
- **Como é resolvido hoje:** pergunta direta ao técnico / lista no papel.
- **Solução imaginada:** aplicação que registre a situação de cada equipamento.
- **Evidência ou pessoa a consultar:** técnico do laboratório **[PREENCHER]**.
- **Perguntas recebidas dos colegas:** **[PREENCHER]**

### Ideia 3 — Registro de entregas de atividades em grupo
- **Título provisório:** Entrega Clara
- **Usuário identificável:** monitor de turma e estudantes de projetos em grupo.
- **Problema observado:** ninguém sabe ao certo o que cada integrante entregou e quando.
- **Consequência:** retrabalho e conflito na avaliação.
- **Como é resolvido hoje:** grupo de mensagens.
- **Solução imaginada:** quadro de entregas por integrante.
- **Evidência ou pessoa a consultar:** monitor da turma **[PREENCHER]**.
- **Perguntas recebidas dos colegas:** **[PREENCHER]**

---

## Ficha 3 · Entrevista cruzada (Ideia 1)

> **Atenção:** a entrevista real entre colegas **[PREENCHER]**. O que segue é uma **pré-entrevista
> documental**, montada a partir do estudo de caso do professor, para que o roteiro tenha onde
> ancorar. Cada resposta abaixo é uma **suposição a validar**, não um depoimento.

| Pergunta | Resposta-base (fonte: estudo de caso OS_OFB / fluxo GCTIC) |
|---|---|
| Quem é o usuário? | Fiscal Técnico do contrato; também Gestor e Contratada. |
| O que ele tenta fazer? | Receber a entrega, lavrar o termo (provisório/definitivo) e, se preciso, glosar. |
| O que dificulta a atividade? | Estado da OS fora do sistema (planilha); não conformidade sem registro formal. |
| Como ele resolve isso hoje? | Planilha paralela e consulta manual. |
| Qual é a consequência do problema? | Glosa sem evidência, contestação, faturamento indevido. |
| Qual seria a menor melhoria útil? | Ver o estado de cada OS numa lista única. |
| Como saberemos que a solução ajudou? | Fiscal responde "em que etapa está esta OS?" só pela listagem, em até 1 minuto. |

**Síntese pós-entrevista**
- *Uma dúvida descoberta:* a glosa é sempre um valor, ou também pode ser percentual do contrato? (**decisão provisória:** valor em R$, por OS.)
- *Uma suposição que precisa ser validada:* o fiscal só glosa depois de registrar a não conformidade. (virou a regra R-GLOSA-1, Ficha 13.)
- *Enunciado revisado do problema:* **O Fiscal Técnico de contrato de TIC precisa registrar não conformidade e glosa com evidência, e saber o valor líquido faturável, porque hoje o estado da OS e a justificativa do desconto ficam em planilhas e e-mails, o que gera glosa contestável ou pagamento do valor cheio.**

---

## Ficha 4 · Matriz de decisão

Escala: 2 = atende claramente · 1 = parcialmente · 0 = ainda não atende.

| Critério | Ideia 1 Glosa Rastreável | Ideia 2 Lab Livre | Ideia 3 Entrega Clara | Observação |
|---|:--:|:--:|:--:|---|
| Problema claro | 2 | 2 | 1 | Ideia 3 ainda não distingue quem sofre. |
| Usuário acessível | 1 | 2 | 2 | Ideia 1: usuário vem do estudo de caso; acesso real **[PREENCHER]**. |
| Relevância | 2 | 1 | 1 | Glosa indevida gera prejuízo financeiro perceptível. |
| Viabilidade técnica | 2 | 2 | 2 | Flask, SQLite e pytest vistos no Ciclo 1. |
| Escopo mínimo | 2 | 2 | 2 | Fluxo pequeno de ponta a ponta cabe em todas. |
| Testabilidade | 2 | 1 | 1 | Ideia 1 tem regra de negócio (estados, perfis, glosa) testável. |
| Aderência à disciplina | 2 | 2 | 1 | Ideia 1 reaproveita o estudo de caso e o evolui. |
| Evolução em 3 iterações | 2 | 1 | 1 | Ideia 1: emitir/listar → fluxo e glosa → API/painel/release. |
| **TOTAL** | **15** | **13** | **11** | |

**Frase de decisão:** Escolhemos o projeto **Glosa Rastreável** porque atende ao usuário **Fiscal Técnico de contrato de TIC**, resolve **a glosa e o faturamento sem evidência rastreável** e permite entregar inicialmente **emitir e listar OS/OFB vinculada a contrato, com login por perfil e estado persistido**.

> A soma orienta, não decide sozinha: a Ideia 1 vence por testabilidade e evolução em incrementos,
> e o ponto fraco (usuário acessível = 1) está registrado como risco R1 na Ficha 8.

---

## Ficha 5 · Pitch e semáforo

**Pitch v1 (como saiu no primeiro rascunho — descreve tecnologia):**
"Vou fazer um sistema em Flask com SQLite para controlar ordens de serviço e calcular glosas."
→ *Semáforo previsto: ROSA (descreve tecnologia, não demonstra o problema).*

- **Feedback Verde (o que está claro):** **[PREENCHER — feedback real do colega]**
- **Feedback Amarelo (o que precisa ser recortado):** **[PREENCHER]**
- **Feedback Rosa (onde ainda se descreve tecnologia):** **[PREENCHER]** (autoavaliação: "Flask com SQLite" no v1.)

**Pitch v2 (reescrito a partir da Ficha 3):**
"Para o **Fiscal Técnico de contrato de TIC**, que enfrenta **glosa contestável e faturamento sem evidência porque o estado da OS fica em planilhas**, propomos **um sistema web de ordens de serviço com não conformidade obrigatória, glosa com motivo e valor líquido calculado**. Na primeira iteração, entregaremos **emitir e listar OS/OFB vinculada a contrato, com login por perfil e estado persistido**. Saberemos que funciona quando **o fiscal responder 'em que etapa está esta OS?' só pela listagem, em até 1 minuto**."

---

## Ficha 6 · Escopo mínimo

| Funcionalidade | Classe | Justificativa |
|---|:--:|---|
| Login por perfil (gestor, fiscal, contratada) | E | Sem saber quem é o usuário não há regra de acesso por perfil. |
| Emitir OS/OFB vinculada a contrato | E | Sem a ordem não há problema para resolver. |
| Listar OS/OFB com o estado | E | É a resposta direta a H1 (estado em um único lugar). |
| Recebimento, não conformidade e correção | I | Agrega o núcleo do fluxo, mas depende da Iteração 1 (Incremento 2). |
| Glosa com motivo e valor líquido faturável | I | **Evolução própria** do projeto; depende do fluxo de recebimento (Incremento 2). |
| API `GET /api/v1/os` e painel que a consome | I | Integra painéis sem duplicar regra (Incremento 3). |
| Notificações automáticas por e-mail | D | Depende de integração adicional. |
| Integração com ERP/SEI do órgão | F | Fora do alcance do semestre; registrado e descartado agora. |

**Fluxo completo da Iteração 1**
- **Ação do usuário:** o Gestor entra e emite uma OS/OFB; o Fiscal entra e consulta a lista.
- **Tela ou rota:** `/login`, `/os/nova`, `/os`.
- **Regra principal:** a ordem nasce válida (objeto, valor > 0, contrato) e no estado *Emitida*; só o Gestor emite.
- **Dado gravado ou consultado:** tabelas `usuario`, `contrato`, `ordem` (SQLite).
- **Resposta apresentada:** a ordem aparece na lista com estado *Emitida*, inclusive após reiniciar o servidor.
- **Critério de demonstração:** emitir uma OS, reiniciar, e ela continua listada.

---

## Ficha 7 · Leitura orientada e decisão

- **Autor:** Ian Sommerville
- **Obra:** *Engenharia de software*
- **Edição e ano:** 10. ed., Pearson Education do Brasil, 2018 (indicada na Aula 10)
- **Capítulo ou seção:** 6.3.1 (arquitetura em camadas, conforme a Aula 10) **[CONFERIR a página na edição que você usa]**
- **Conceito identificado:** separar o sistema em camadas com responsabilidades distintas (apresentação, regra de negócio, dados), de modo que cada camada possa mudar sem derrubar as outras.
- **Conceito com minhas palavras:** a rota HTTP só recebe e responde; quem decide se uma transição de estado ou uma glosa é válida é um módulo à parte, sem Flask e sem banco, que dá para testar sozinho.
- **Decisão relacionada:** ADR-001 — regra de negócio em `servicos.py`, fora das rotas.
- **Alternativa considerada:** colocar as validações dentro das rotas Flask.
- **Dúvida a investigar:** até onde a camada de serviço deve conhecer o banco (resolvida na ADR-004 sobre persistência da glosa).

**Frase de ligação:** Com base em **Sommerville (2018), seção 6.3.1**, decidimos **manter a regra de negócio em `servicos.py`, pura** porque **assim a máquina de estados e a glosa são testáveis sem navegador nem banco**. A alternativa **regra dentro das rotas** foi inicialmente descartada porque **cada rota duplicaria a validação e os testes dependeriam do servidor**.

---

## Ficha 8 · Proposta de projeto em uma página

- **Nome provisório:** Glosa Rastreável (`OS_OFB_GLOSA_CEUB`)
- **Aluno ou integrantes:** **[PREENCHER: nome(s) e matrícula(s)]**
- **Usuário principal:** Fiscal Técnico de contrato de TIC (secundários: Gestor do contrato e Contratada).
- **Problema observado:** o estado das OS/OFB e a justificativa de glosas ficam em planilhas, e-mails e memória.
- **Como o problema é enfrentado atualmente:** planilha paralela e termos manuais a cada recebimento.
- **Consequência do problema:** glosa contestável, falta de evidência e risco de faturar o valor cheio de entrega não conforme.
- **Proposta de solução:** sistema web que mantém o estado de cada OS, exige a não conformidade ao devolver, permite glosa com motivo e valor, e só autoriza faturamento pelo valor líquido.
- **Escopo mínimo:** emitir e listar OS vinculada a contrato com login por perfil e estado persistido (Iteração 1); fluxo de recebimento e glosa (2); API e painel (3).
- **Fluxo da Iteração 1:** Gestor emite → sistema valida e grava → lista mostra *Emitida* → persiste após reinício.
- **Funcionalidades fora do escopo inicial:** notificações por e-mail (D); integração com ERP/SEI (F); aplicativo móvel e anexos (F).
- **Tecnologias inicialmente consideradas:** Python, Flask, Flask-SQLAlchemy, SQLite, pytest (referência da Aula 7 e do OS_OFB).
- **Risco principal:** R1 — o usuário real (fiscal) não ser acessível a tempo; mitigação: validar com colegas e professor em papel de fiscal e registrar o limite na Ficha 18.
- **Como a solução será validada:** teste de usabilidade com 2 a 3 pessoas (Ficha 18) e suíte pytest verde.
- **Referência bibliográfica inicial:** SOMMERVILLE (2018); COHN (2011); GOTHELF & SEIDEN (2022); PRESSMAN & MAXIM (2021); MARTIN (2019).
- **Link do repositório:** **[PREENCHER: URL do GitHub após o push]**

---

## Ficha 9 · Laboratório do repositório

Execução real dos comandos do caderno (adaptados de Windows para o shell Linux usado para gerar este Book):

```
mkdir OS_OFB_GLOSA_CEUB && cd OS_OFB_GLOSA_CEUB
mkdir -p docs/adr docs/book src tests
git init && git branch -M main
git add . && git commit -m "docs: proposta inicial ..."
git log --oneline
```

- [x] As pastas `docs`, `src` e `tests` aparecem na listagem.
- [x] `git status` listou os arquivos como novos.
- [x] `git commit` respondeu com a quantidade de arquivos alterados.
- [x] `git log --oneline` mostrou os commits (veja o histórico real do repositório).
- [ ] `git push` terminou sem erro — **[PREENCHER: você faz o push na sua conta]**

**Registros do laboratório**
- **URL do repositório:** **[PREENCHER]**
- **Código do primeiro commit (git log):** veja `git log --oneline --reverse | head -1`
- **Nome da branch:** `main`
- **Colega que validou o link:** **[PREENCHER]**

**Erros encontrados e solução aplicada**

| Mensagem do Git | Causa | Solução |
|---|---|---|
| `nothing to commit` | Pasta vazia ou nenhum arquivo adicionado. | Criar o README.md, rodar `git add .` e conferir com `git status`. |
| `src refspec main does not match any` | Ainda não existe commit, então a branch `main` não existe. | Fazer o commit, conferir com `git log` e repetir o push. |
| `remote origin already exists` | A pasta veio de um clone. | `git remote -v` e depois `git remote set-url origin URL`. |

---

## Ficha 10 · Checklist de entrega (Ciclo 1)

- [x] Problema e usuário identificados (Fichas 3 e 8).
- [x] Matriz de decisão preenchida (Ficha 4).
- [x] Escolha justificada por extenso (Ficha 4).
- [ ] Pitch revisado **após o feedback** — v2 escrito; feedback real **[PREENCHER]** (Ficha 5).
- [x] Escopo mínimo classificado em E, I, D e F (Ficha 6).
- [x] Fluxo ponta a ponta definido (Ficha 6).
- [x] Ficha de leitura concluída (Ficha 7).
- [x] ADR-001 criado (`docs/adr/ADR-001-regra-fora-da-rota.md`).
- [x] README preenchido.
- [x] Primeiro commit publicado (local; o push é seu).
- [ ] Link do repositório testado por um colega **[PREENCHER]**.
- [x] Proposta de uma página finalizada (Ficha 8).
