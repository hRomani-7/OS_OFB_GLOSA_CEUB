# ADR-001 · Regra de negócio fora da rota (`servicos.py`)

- **Status:** aceita
- **Data:** início do projeto (Ficha 7)
- **Contexto:** o sistema tem regras que decidem se uma ação é válida (emitir OS, transição de estado, glosa). Se elas viverem dentro das rotas Flask, só podem ser testadas subindo o servidor, e cada rota repete a validação.
- **Decisão:** toda regra de negócio fica em `src/servicos.py`, em funções **puras** (sem Flask, sem banco). As rotas apenas orquestram: leem a requisição, chamam `servicos`, gravam via `models` e respondem.
- **Alternativa considerada:** validações dentro das rotas (mais rápido de escrever no começo).
- **Por que a alternativa foi descartada:** duplicação entre rotas web e API; testes lentos e acoplados ao servidor; difícil provar que "nenhuma transição indevida passa".
- **Consequências:** (+) a máquina de estados e a glosa são testadas com pytest em milissegundos; (+) a API e a interface web reutilizam a mesma regra; (−) é preciso disciplina para não "vazar" regra para a rota; (−) um arquivo a mais para manter.
- **Fundamentação:** SOMMERVILLE (2018), seção 6.3.1 (arquitetura em camadas); MARTIN (2019), persistência como detalhe; KUNCE; GOBY (2022), registros de decisão de arquitetura.
