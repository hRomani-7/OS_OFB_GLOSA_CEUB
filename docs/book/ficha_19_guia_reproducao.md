# Ficha 19 · Guia de reprodução

Fundamentação: SOMMERVILLE (2018), seção 7.3.2 (ambientes e implantação). O guia completo e atualizado está no `README.md` da raiz; abaixo, o resumo e o registro da verificação.

## Passo a passo
1. `git clone <URL_DO_REPOSITORIO>` e `cd OS_OFB_GLOSA_CEUB`
2. `python -m venv .venv` e ativar (`.venv\Scripts\activate` no Windows)
3. `pip install -r requirements.txt` (versões testadas: `requirements.lock`)
4. `python -m pytest` → **`205 passed`**
5. `cd src` e `python app.py` (defina antes `OSOFB_SEED_PASSWORD`; no PowerShell: `$env:OSOFB_SEED_PASSWORD="minha-senha"`)
6. Abrir `http://127.0.0.1:5000`, entrar como `gestor`/`fiscal`/`contratada1` e percorrer o fluxo do README
7. `Ctrl+C`, subir de novo: os dados continuam (`src/instance/os_ofb.db`)

## Verificação feita (clone limpo, Linux, Python 3.13)
Registro em `docs/evidencias/reproducao_clone_limpo.txt`: clone do repositório em pasta nova, venv novo, `pip install -r requirements.txt`, `pytest` e subida do servidor com `curl` em `/login`. Resultado transcrito no arquivo.
**Não verificado:** Windows (seu ambiente) e Docker (sem daemon no ambiente de geração).

## Teste por outra equipe (o que a rubrica pede para nota máxima)
| Item | Valor |
|---|---|
| Equipe/pessoa que reproduziu | **[PREENCHER]** |
| Sistema operacional e Python | **[PREENCHER]** |
| Seguiu só o Book/README? | **[PREENCHER]** |
| Passos em que travou | **[PREENCHER]** |
| Tempo até ver o sistema rodando | **[PREENCHER]** |
| Correções feitas no guia depois do teste | **[PREENCHER]** |

## Erros comuns
| Sintoma | Causa | Solução |
|---|---|---|
| `ModuleNotFoundError: flask` | venv não ativado | ativar o venv e repetir o passo 3 |
| `ModuleNotFoundError: app` ao rodar `pytest` | rodando de dentro de `src/` | rodar `python -m pytest` na **raiz** |
| Login recusado | senha de outra execução | apagar `src/instance/os_ofb.db` e subir de novo com `OSOFB_SEED_PASSWORD` |
| `no such column` após atualizar | esquema antigo (sem migrações) | apagar `src/instance/os_ofb.db` |
| `429` no login | 5 falhas seguidas | aguardar 5 minutos ou reiniciar o servidor |
