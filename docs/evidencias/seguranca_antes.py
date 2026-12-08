import sys, pathlib
sys.path.insert(0, "os/OS_OFB_CEUB_FS_i/src")
import app as original
c = original.app.test_client()
print("A01 GET /os sem login ........ HTTP", c.get("/os").status_code, "(sem autenticação)")
r = c.post("/os/nova", data={"objeto": "<script>alert(1)</script>", "valor": "10", "contrato_id": 1})
print("A01/A08 POST sem login/CSRF .... HTTP", r.status_code, "(aceita: sem autenticação e sem token CSRF)")
h = c.get("/os").headers
for k in ("Content-Security-Policy", "X-Content-Type-Options", "X-Frame-Options", "Referrer-Policy", "Cache-Control"):
    print(f"A02 cabeçalho {k:<26}:", h.get(k, "AUSENTE"))
print("A02 SECRET_KEY ................", repr(original.app.config["SECRET_KEY"]), "(fixa no código)")
src = pathlib.Path("os/OS_OFB_CEUB_FS_i/src/app.py").read_text()
print("A02 debug no __main__ .........", "debug=True" in src)
r = c.post("/os/nova", data={"objeto": "x", "valor": "10", "contrato_id": 999})
print("A10 contrato inexistente ......  HTTP", r.status_code, "(sem validação de existência do contrato)")
r = c.post("/os/nova", data={"objeto": "x", "valor": "1e400", "contrato_id": 1})
print("A10 valor '1e400' .............  HTTP", r.status_code)
import models
print("A04 usuários/senhas ...........", "tabela Usuario inexistente" if not hasattr(models, "Usuario") else "existe")
print("A09 trilha de auditoria .......", "inexistente" if not hasattr(models, "Evento") else "existe")
