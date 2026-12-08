"""Demonstração em processo do fluxo completo (Ficha 16): imprime estados, glosa, líquido e JSON da API."""
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from app import create_app  # noqa: E402
import seed  # noqa: E402

SENHA = "senha-de-demonstracao"
app = create_app({"SQLALCHEMY_DATABASE_URI": f"sqlite:///{tempfile.mkdtemp()}/demo.db", "SECRET_KEY": "k" * 32,
                  "HASH_METHOD": "pbkdf2:sha256:1000"})
with app.app_context():
    seed.semear(SENHA)


def cliente(login):
    c = app.test_client()
    c.get("/login")
    with c.session_transaction() as s:
        t = s["csrf"]
    c.post("/login", data={"login": login, "senha": SENHA, "csrf_token": t})
    return c


def post(c, url, **dados):
    with c.session_transaction() as s:
        dados["csrf_token"] = s["csrf"]
    r = c.post(url, data=dados)
    print(f"  POST {url:<42} -> HTTP {r.status_code}")
    return r


gestor, fiscal, contratada = cliente("gestor"), cliente("fiscal"), cliente("contratada1")
print("1) Gestor emite a OS");                      post(gestor, "/os/nova", objeto="Relatório técnico de segurança", valor="1500,00", contrato_id=1)
print("2) Fiscal recebe provisoriamente");          post(fiscal, "/os/1/acao/receber_provisorio")
print("3) Glosa SEM não conformidade (deve falhar)"); post(fiscal, "/os/1/glosa", valor="100,00", motivo="Tentativa de glosa sem evidência")
print("4) Devolução SEM não conformidade (deve falhar)"); post(fiscal, "/os/1/acao/devolver_para_correcao", nao_conformidade="")
print("5) Fiscal devolve COM não conformidade");    post(fiscal, "/os/1/acao/devolver_para_correcao", nao_conformidade="Relatório sem a seção de testes exigida no termo.")
print("6) Contratada reapresenta");                 post(contratada, "/os/1/acao/reapresentar")
print("7) Fiscal aplica glosa de R$ 300,00");      post(fiscal, "/os/1/glosa", valor="300,00", motivo="Seção de testes entregue incompleta após correção.")
print("8) Glosa acima do valor (deve falhar)");    post(fiscal, "/os/1/glosa", valor="1300,00", motivo="Glosa maior que o saldo da OS.")
print("9) Fiscal recebe definitivamente");         post(fiscal, "/os/1/acao/receber_definitivo")
print("10) Fiscal tenta faturar (deve falhar)");   post(fiscal, "/os/1/acao/autorizar_faturamento")
print("11) Gestor autoriza o faturamento");        post(gestor, "/os/1/acao/autorizar_faturamento")
print("\nGET /api/v1/os/1 (como fiscal):")
print(json.dumps(fiscal.get("/api/v1/os/1").get_json(), indent=2, ensure_ascii=False))
