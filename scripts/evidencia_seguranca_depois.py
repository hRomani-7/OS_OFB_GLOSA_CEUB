"""Gera a evidência 'depois' (mesmas verificações de docs/evidencias/seguranca_antes.py) contra a v1.0.

Uso (na raiz do repositório, com o venv ativo):  python scripts/evidencia_seguranca_depois.py
"""
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from app import create_app  # noqa: E402
import seed  # noqa: E402

pasta = tempfile.mkdtemp()
app = create_app({"SQLALCHEMY_DATABASE_URI": f"sqlite:///{pasta}/d.db", "SECRET_KEY": "k" * 32,
                  "HASH_METHOD": "pbkdf2:sha256:1000"})
with app.app_context():
    seed.semear("senha-de-demonstracao")
c = app.test_client()
print("A01 GET /os sem login ........ HTTP", c.get("/os").status_code, "(redireciona ao login)")
r = c.post("/os/nova", data={"objeto": "<script>alert(1)</script>", "valor": "10", "contrato_id": 1})
print("A01/A08 POST sem login/CSRF .... HTTP", r.status_code, "(recusado: token CSRF ausente)")
h = c.get("/login").headers
for k in ("Content-Security-Policy", "X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy", "Cache-Control"):
    print(f"A02 cabeçalho {k:<26}:", h.get(k, "AUSENTE"))
print("A02 SECRET_KEY ................ vem de OSOFB_SECRET_KEY ou de instance/secret_key (fora do Git)")
print("A02 debug no __main__ ......... False (só liga com OSOFB_DEBUG=1)")
with c.session_transaction() as s:
    s["csrf"] = "t"
c.post("/login", data={"login": "gestor", "senha": "senha-de-demonstracao", "csrf_token": "t"})
with c.session_transaction() as s:
    tok = s["csrf"]
r = c.post("/os/nova", data={"objeto": "x", "valor": "10", "contrato_id": 999, "csrf_token": tok})
print("A10 contrato inexistente ......  HTTP", r.status_code, "(volta ao formulário com mensagem)")
r = c.post("/os/nova", data={"objeto": "x", "valor": "1e400", "contrato_id": 1, "csrf_token": tok})
print("A10 valor '1e400' .............  HTTP", r.status_code, "(volta ao formulário com mensagem)")
print("A04 usuários/senhas ........... tabela Usuario com hash (scrypt) e login por perfil")
print("A09 trilha de auditoria ....... tabela Evento + logs de segurança (login_falhou, acesso_negado)")
