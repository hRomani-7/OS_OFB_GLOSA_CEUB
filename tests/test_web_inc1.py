"""Incremento 1 — login, emitir e listar com persistência (US01, US02, US03)."""
from conftest import SENHA, logar, post, token
from models import Ordem, db


# ---------- US01 login ----------
def test_login_correto_entra(client):
    r = logar(client, "fiscal")
    assert r.status_code == 302 and r.headers["Location"].endswith("/os")


def test_login_errado_mensagem_generica(client):
    r = logar(client, "fiscal", "senha-errada")
    assert r.status_code == 401
    assert "Login ou senha inválidos" in r.get_data(as_text=True)


def test_login_inexistente_mesma_mensagem(client):
    r = logar(client, "ninguem", "qualquer")
    assert r.status_code == 401
    assert "Login ou senha inválidos" in r.get_data(as_text=True)


def test_bloqueio_apos_5_falhas(client):
    for _ in range(5):
        logar(client, "fiscal", "errada")
    r = logar(client, "fiscal", SENHA)  # mesmo a senha certa é recusada durante o bloqueio
    assert r.status_code == 429


def test_lista_exige_login(client):
    r = client.get("/os")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


# ---------- US02 emitir ----------
def test_gestor_emite_ordem_no_estado_emitida(como, app):
    gestor = como("gestor")
    r = post(gestor, "/os/nova", objeto="Licença de software", valor="1500,00", contrato_id=1)
    assert r.status_code == 302
    with app.app_context():
        o = Ordem.query.one()
        assert o.estado == "Emitida" and o.valor_centavos == 150000


def test_emissao_invalida_nao_grava(como, app):
    gestor = como("gestor")
    r = post(gestor, "/os/nova", objeto="", valor="0", contrato_id=1)
    assert r.status_code == 200
    with app.app_context():
        assert Ordem.query.count() == 0


def test_emissao_com_contrato_inexistente_nao_grava(como, app):
    r = post(como("gestor"), "/os/nova", objeto="X", valor="10", contrato_id=999)
    assert r.status_code == 200
    with app.app_context():
        assert Ordem.query.count() == 0


def test_fiscal_e_contratada_nao_emitem(como):
    for login in ("fiscal", "contratada1"):
        assert como(login).get("/os/nova").status_code == 403
        assert post(como(login), "/os/nova", objeto="X", valor="10", contrato_id=1).status_code == 403


# ---------- US03 listar ----------
def _emitir(client, objeto, contrato_id):
    assert post(client, "/os/nova", objeto=objeto, valor="100,00", contrato_id=contrato_id).status_code == 302


def test_lista_mostra_ordens(como):
    _emitir(como("gestor"), "Servidor de arquivos", 1)
    html = como("fiscal").get("/os").get_data(as_text=True)
    assert "Servidor de arquivos" in html and "Emitida" in html and "R$ 100,00" in html


def test_ordem_persiste_apos_reiniciar(app):
    """Persistência: a 'reinicialização' é uma nova aplicação sobre o mesmo arquivo de banco."""
    from app import create_app
    from conftest import logar as entrar
    gestor = app.test_client()
    entrar(gestor, "gestor")
    _emitir(gestor, "Persistente", 1)
    outra = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": app.config["SQLALCHEMY_DATABASE_URI"],
                        "SECRET_KEY": app.config["SECRET_KEY"], "HASH_METHOD": "pbkdf2:sha256:1000"})
    c2 = outra.test_client()
    entrar(c2, "fiscal")
    assert "Persistente" in c2.get("/os").get_data(as_text=True)


def test_contratada_so_ve_o_proprio_contrato(como):
    gestor = como("gestor")
    _emitir(gestor, "OS do contrato 1", 1)
    _emitir(gestor, "OS do contrato 2", 2)
    html = como("contratada1").get("/os").get_data(as_text=True)
    assert "OS do contrato 1" in html and "OS do contrato 2" not in html
