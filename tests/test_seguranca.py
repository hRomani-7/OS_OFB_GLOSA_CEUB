"""Incremento 3 — evidências OWASP Top 10:2025 (nomes dos testes = categoria)."""
import logging
import pathlib

import pytest

from app import create_app
from conftest import SENHA, logar, post, token
from models import Ordem, Usuario, db

RAIZ = pathlib.Path(__file__).resolve().parents[1]


# ------------------------------------------------ A01 Broken Access Control
def test_a01_rotas_protegidas_exigem_login(client):
    for url in ("/os", "/os/1", "/os/nova", "/painel"):
        assert client.get(url).status_code == 302, url
    assert client.get("/api/v1/os").status_code == 401


def test_a01_perfis_nao_acessam_rotas_de_outros(como):
    assert como("fiscal").get("/os/nova").status_code == 403
    assert como("contratada1").get("/os/nova").status_code == 403


def test_a01_idor_contratada_nao_le_os_de_outro_contrato(como):
    post(como("gestor"), "/os/nova", objeto="Sigilosa", valor="10,00", contrato_id=1)
    r = como("contratada2").get("/os/1")
    assert r.status_code == 404 and "Sigilosa" not in r.get_data(as_text=True)


# ------------------------------------------------ A02 Security Misconfiguration
def test_a02_cabecalhos_de_seguranca(como):
    r = como("fiscal").get("/os")
    h = r.headers
    assert "default-src 'self'" in h["Content-Security-Policy"] and "frame-ancestors 'none'" in h["Content-Security-Policy"]
    assert h["X-Content-Type-Options"] == "nosniff"
    assert h["X-Frame-Options"] == "DENY"
    assert h["Referrer-Policy"] == "no-referrer"
    assert h["Cache-Control"] == "no-store"


def test_a02_cookie_de_sessao_httponly_e_samesite(client):
    r = logar(client, "fiscal")
    cookie = r.headers["Set-Cookie"]
    assert "HttpOnly" in cookie and "SameSite=Lax" in cookie


def test_a02_debug_desligado_por_padrao(app):
    assert app.debug is False


def test_a02_nenhum_segredo_fixo_no_codigo():
    codigo = "".join(p.read_text() for p in (RAIZ / "src").glob("*.py"))
    assert "troque-em-producao" not in codigo


# ------------------------------------------------ A03 Software Supply Chain Failures
def test_a03_dependencias_fixadas_em_lockfile():
    lock = (RAIZ / "requirements.lock").read_text()
    for pacote in ("Flask==", "Flask-SQLAlchemy==", "SQLAlchemy==", "Werkzeug=="):
        assert pacote in lock


# ------------------------------------------------ A04 Cryptographic Failures
def test_a04_senha_nunca_em_texto_puro(app):
    with app.app_context():
        for u in Usuario.query.all():
            assert SENHA not in u.senha_hash and u.senha_hash.startswith(("pbkdf2:", "scrypt:"))


def test_a04_chave_secreta_gerada_fica_fora_do_git():
    assert "instance/" in (RAIZ / ".gitignore").read_text()


# ------------------------------------------------ A05 Injection
PAYLOAD_SQL = "x'); DROP TABLE ordem; --"
PAYLOAD_XSS = "<script>alert(1)</script>"


def test_a05_sql_injection_no_objeto_vira_texto(como, app):
    post(como("gestor"), "/os/nova", objeto=PAYLOAD_SQL, valor="10,00", contrato_id=1)
    with app.app_context():
        assert Ordem.query.one().objeto == PAYLOAD_SQL  # gravado como texto; a tabela continua existindo


def test_a05_sql_injection_no_login(client):
    for payload in ("' OR '1'='1", "fiscal'--", "admin' OR 1=1 --"):
        assert logar(client, payload, "qualquer").status_code == 401


def test_a05_xss_e_escapado_na_lista_no_detalhe_e_no_motivo(como):
    gestor = como("gestor")
    post(gestor, "/os/nova", objeto=PAYLOAD_XSS, valor="100,00", contrato_id=1)
    fiscal = como("fiscal")
    post(fiscal, "/os/1/acao/receber_provisorio")
    post(fiscal, "/os/1/acao/devolver_para_correcao", nao_conformidade="<img src=x onerror=alert(1)> defeito grave")
    for url in ("/os", "/os/1"):
        html = fiscal.get(url).get_data(as_text=True)
        assert PAYLOAD_XSS not in html and "<img src=x" not in html
        assert "&lt;script&gt;" in html


# ------------------------------------------------ A06 Insecure Design
def test_a06_regras_de_negocio_impedem_estado_invalido(como):
    """Cobertura completa em test_servicos_inc2.py (varredura estado x ação x perfil). Aqui, ponta a ponta."""
    gestor = como("gestor")
    post(gestor, "/os/nova", objeto="X de teste", valor="10,00", contrato_id=1)
    assert post(gestor, "/os/1/acao/autorizar_faturamento").status_code == 409


# ------------------------------------------------ A07 Authentication Failures
def test_a07_logout_encerra_a_sessao(como):
    fiscal = como("fiscal")
    assert fiscal.get("/os").status_code == 200
    post(fiscal, "/logout")
    assert fiscal.get("/os").status_code == 302


def test_a07_login_troca_o_token_csrf_da_sessao(client):
    antes = token(client)
    logar(client, "fiscal")
    with client.session_transaction() as s:
        assert s["csrf"] != antes and s["uid"]


def test_a07_forca_bruta_bloqueia(client):
    for _ in range(5):
        logar(client, "gestor", "errada")
    assert logar(client, "gestor", SENHA).status_code == 429


# ------------------------------------------------ A08 Software or Data Integrity Failures (CSRF)
@pytest.mark.parametrize("url", ["/os/nova", "/logout", "/os/1/glosa", "/os/1/acao/receber_provisorio"])
def test_a08_post_sem_token_csrf_e_recusado(como, url):
    gestor = como("gestor")
    assert gestor.post(url, data={}).status_code == 400


def test_a08_post_com_token_errado_e_recusado(como):
    gestor = como("gestor")
    assert gestor.post("/os/nova", data={"csrf_token": "falso", "objeto": "X", "valor": "1", "contrato_id": 1}).status_code == 400


# ------------------------------------------------ A09 Security Logging & Alerting Failures
def test_a09_falha_de_login_e_registrada_em_log(client, caplog):
    with caplog.at_level(logging.WARNING):
        logar(client, "fiscal", "errada")
    assert "evento=login_falhou" in caplog.text and "senha" not in caplog.text.lower().replace("senha_", "")


def test_a09_acesso_negado_e_registrado_em_log(como, caplog):
    fiscal = como("fiscal")
    with caplog.at_level(logging.WARNING):
        fiscal.get("/os/nova")
    assert "evento=acesso_negado" in caplog.text


# ------------------------------------------------ A10 Mishandling of Exceptional Conditions
def test_a10_erro_inesperado_nao_vaza_detalhes(tmp_path):
    aplicacao = create_app({"TESTING": True, "SQLALCHEMY_DATABASE_URI": f"sqlite:///{tmp_path / 'e.db'}",
                            "SECRET_KEY": "k" * 32})

    @aplicacao.get("/boom")
    def boom():
        raise RuntimeError("segredo-interno-123")

    @aplicacao.get("/api/v1/boom")
    def boom_api():
        raise RuntimeError("segredo-interno-123")

    c = aplicacao.test_client()
    for url in ("/boom", "/api/v1/boom"):
        r = c.get(url)
        assert r.status_code == 500
        corpo = r.get_data(as_text=True)
        assert "segredo-interno-123" not in corpo and "Traceback" not in corpo


def test_a10_entradas_estranhas_nao_derrubam_o_servidor(como):
    gestor = como("gestor")
    for valor in ("1e400", "nan", "inf", "-1", "9" * 400, "0,001", "\x00", "💥"):
        r = post(gestor, "/os/nova", objeto="X", valor=valor, contrato_id=1)
        assert r.status_code == 200, valor  # volta ao formulário com mensagem, nunca 500
    assert post(gestor, "/os/nova", objeto="X", valor="1", contrato_id="abc").status_code == 200
    assert gestor.get("/os/999999").status_code == 404
