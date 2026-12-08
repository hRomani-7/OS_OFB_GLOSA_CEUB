# Ficha 16 · Registro de incremento e decisão go/no-go

Fundamentação: PRESSMAN; MAXIM (2021), cap. 4 (4.5 avaliação, 4.6 go/no-go, 4.7 evolução); SOMMERVILLE (2018), 2.1.2.
Os hashes abaixo são commits reais do repositório (`git log --oneline`). **As datas de entrega do calendário (10/11, 24/11, 08/12) não correspondem às datas dos commits** — este repositório foi construído em 07 e 08/12/2026; o histórico não foi alterado para parecer outro.

## Incremento 1 — commit `2f24718`
- **Entrega:** login por perfil; emitir e listar OS vinculada a contrato; estado persistido.
- **Hipótese:** H1. **Evidência técnica:** 39 testes verdes na época; `test_ordem_persiste_apos_reiniciar`; bug real encontrado pelo teste (`valor "1e400"` estourava `quantize`) e corrigido antes do commit.
- **Evidência com usuário (H1):** o fiscal responde "em que etapa está esta OS?" em até 1 minuto — **[PREENCHER: resultado de 2 a 3 pessoas, Ficha 18]**.
- **Decisão:** **GO técnico**; **GO condicionado** à confirmação de H1 com usuários (critério original: ≥ 2 de 3).
- **O que mudou no plano:** valores passaram a centavos (ADR-004) e foi acrescentada a trilha de eventos.

## Incremento 2 — commit `ccbebc9`
- **Entrega:** recebimento, não conformidade obrigatória, devolução/correção, **glosa**, faturamento pelo valor líquido, histórico.
- **Hipóteses:** H2, H3. **Evidência:** 170 testes verdes; a varredura de 90 combinações estado × ação × perfil só aceita as 5 transições válidas; **teste de mutação manual**: desligar a checagem de não conformidade → 2 testes falham; desligar o teto da glosa → 2 falham; desligar a checagem de perfil → 12 falham (`docs/evidencias/demo_fluxo.txt` mostra os recusos ao vivo: 422, 422, 403).
- **Decisão:** **GO** (critério: nenhuma transição indevida passa e nenhuma glosa sem NC/motivo é aceita — atendido).

## Incremento 3 — commit `be88667`
- **Entrega:** `GET /api/v1/os`, painel que consome a API, OWASP, Docker, lockfile, CHANGELOG.
- **Hipótese:** H4. **Evidência:** 205 testes verdes; `test_painel_consome_api_sem_script_inline`; `pip-audit` sem vulnerabilidades; antes × depois em `docs/seguranca.md`; prints em `docs/evidencias/img/`.
- **Decisão:** **GO para o Demo Day** condicionado ao teste de reprodução por outra equipe (Ficha 19: **[PREENCHER]**).

## Evidência visual (execução real, capturada com navegador automatizado)

| Tela | Arquivo |
|---|---|
| Login | `docs/evidencias/img/01_login.png` |
| Lista com a OS emitida | `docs/evidencias/img/02_lista_emitida.png` |
| Detalhe com glosa aplicada | `docs/evidencias/img/03_detalhe_glosa.png` |
| Faturamento autorizado pelo valor líquido (R$ 1.200,00 de R$ 1.500,00) | `docs/evidencias/img/04_faturamento_liquido.png` |
| Painel consumindo a API | `docs/evidencias/img/05_painel_api.png` |

![Faturamento líquido](../evidencias/img/04_faturamento_liquido.png)
![Painel](../evidencias/img/05_painel_api.png)
