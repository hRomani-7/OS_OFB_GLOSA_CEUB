import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))

import pytest  # noqa: E402

import seed  # noqa: E402
import seguranca  # noqa: E402
from app import create_app  # noqa: E402

SENHA = "senha-de-teste-123"


@pytest.fixture
def app(tmp_path):
    seguranca.resetar_bloqueios()
    aplicacao = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'teste.db'}",
        "SECRET_KEY": "chave-de-teste-" + "x" * 32,
        "HASH_METHOD": "pbkdf2:sha256:1000",  # rápido; produção usa scrypt
    })
    with aplicacao.app_context():
        seed.semear(SENHA)
    return aplicacao


@pytest.fixture
def client(app):
    return app.test_client()


def token(client):
    """Obtém (criando, se preciso) o token CSRF da sessão do cliente de teste."""
    client.get("/login")
    with client.session_transaction() as s:
        return s["csrf"]


def logar(client, login, senha=SENHA):
    return client.post("/login", data={"login": login, "senha": senha, "csrf_token": token(client)})


def post(client, url, **dados):
    dados["csrf_token"] = token(client)
    return client.post(url, data=dados)


@pytest.fixture
def como(app):
    """Fábrica de clientes já autenticados: como('fiscal')."""
    def _como(login):
        c = app.test_client()
        r = logar(c, login)
        assert r.status_code == 302, "login de teste falhou"
        return c
    return _como
