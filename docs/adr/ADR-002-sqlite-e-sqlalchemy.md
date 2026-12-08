# ADR-002 · SQLite com SQLAlchemy (em vez de PostgreSQL)

- **Status:** aceita
- **Contexto:** o MVP precisa persistir dados entre reinicializações e ser **reproduzível por outra pessoa em minutos**, sem instalar servidor de banco. Volume esperado: dezenas de OS.
- **Decisão:** usar SQLite (arquivo `src/instance/os_ofb.db`) acessado via Flask-SQLAlchemy. O acesso ao banco fica atrás de `models.py`; a regra de negócio não conhece o banco (ADR-001).
- **Alternativa considerada:** PostgreSQL em contêiner (mais próximo de produção).
- **Por que foi descartada agora:** exigiria Docker ou instalação local para rodar os testes, ampliando o risco de a reprodução (Ficha 19) falhar; o ganho (concorrência, tipos) não é necessário no escopo do semestre.
- **Consequências:** (+) zero configuração; (+) testes usam um arquivo temporário por teste; (−) sem concorrência de escrita real; (−) sem migrações (documentado no CHANGELOG: apagar o `.db` ao mudar o esquema); (−) chaves estrangeiras não são impostas pelo SQLite por padrão, então a existência do contrato é validada na rota/serviço. **Caminho de saída:** trocar `SQLALCHEMY_DATABASE_URI` (variável `OSOFB_DATABASE_URL`) e adotar Alembic.
- **Fundamentação:** SOMMERVILLE (2018), seção 6.3.1 (camadas: a persistência é a camada mais baixa e substituível); MARTIN (2019) (persistência como detalhe).
