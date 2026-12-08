"""Autenticação, sessão, CSRF e bloqueio de tentativas (OWASP: controle de acesso e autenticação)."""
import hmac
import secrets
import time
from functools import wraps

from flask import abort, current_app, jsonify, redirect, render_template, request, session, url_for
from werkzeug.exceptions import HTTPException

from models import db, Usuario

TENTATIVAS_MAX = 5
BLOQUEIO_SEGUNDOS = 300
_falhas = {}  # chave -> (contagem, instante da primeira falha)


# ---------- sessão ----------
def usuario_atual():
    uid = session.get("uid")
    return db.session.get(Usuario, uid) if uid is not None else None


def entrar(usuario):
    session.clear()  # evita fixação de sessão
    session["uid"] = usuario.id
    session["csrf"] = secrets.token_hex(16)


def sair():
    session.clear()


# ---------- CSRF ----------
def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_hex(16)
    return session["csrf"]


def _verificar_csrf():
    if request.method in ("GET", "HEAD", "OPTIONS"):
        return
    enviado = request.form.get("csrf_token") or request.headers.get("X-CSRF-Token", "")
    esperado = session.get("csrf", "")
    if not esperado or not hmac.compare_digest(str(enviado), esperado):
        abort(400, description="Token CSRF ausente ou inválido.")


# ---------- bloqueio de força bruta ----------
def _chave(login):
    return f"{(login or '').lower()}|{request.remote_addr}"


def bloqueado(login):
    contagem, inicio = _falhas.get(_chave(login), (0, 0))
    if contagem >= TENTATIVAS_MAX and time.time() - inicio < BLOQUEIO_SEGUNDOS:
        return True
    if contagem >= TENTATIVAS_MAX:
        _falhas.pop(_chave(login), None)
    return False


def registrar_falha(login):
    contagem, inicio = _falhas.get(_chave(login), (0, time.time()))
    _falhas[_chave(login)] = (contagem + 1, inicio)


def limpar_falhas(login):
    _falhas.pop(_chave(login), None)


def resetar_bloqueios():
    _falhas.clear()


# ---------- registro de eventos de segurança (OWASP A09) ----------
def log_evento(tipo, **dados):
    ip = request.remote_addr if request else "-"
    detalhes = " ".join(f"{k}={str(v)[:60]!r}" for k, v in dados.items())
    current_app.logger.warning("seguranca evento=%s ip=%s %s", tipo, ip, detalhes)


# ---------- decoradores ----------
def _nega(codigo, mensagem):
    if request.path.startswith("/api/"):
        return jsonify(erro=mensagem), codigo
    abort(codigo, description=mensagem)


def login_required(f):
    @wraps(f)
    def interno(*args, **kwargs):
        if usuario_atual() is None:
            if request.path.startswith("/api/"):
                return jsonify(erro="Não autenticado."), 401
            return redirect(url_for("web.login"))
        return f(*args, **kwargs)
    return interno


def perfil_required(*perfis):
    def decorador(f):
        @wraps(f)
        @login_required
        def interno(*args, **kwargs):
            if usuario_atual().perfil not in perfis:
                return _nega(403, "Perfil não autorizado para esta ação.")
            return f(*args, **kwargs)
        return interno
    return decorador


# ---------- cabeçalhos de segurança (OWASP A02) ----------
CSP = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; frame-ancestors 'none'; form-action 'self'; base-uri 'none'"


def _cabecalhos(resposta):
    resposta.headers["Content-Security-Policy"] = CSP
    resposta.headers["X-Content-Type-Options"] = "nosniff"
    resposta.headers["X-Frame-Options"] = "DENY"
    resposta.headers["Referrer-Policy"] = "no-referrer"
    if not request.path.startswith("/static/"):
        resposta.headers["Cache-Control"] = "no-store"
    return resposta


# ---------- tratamento de erros sem vazar detalhes (OWASP A10) ----------
def _erro_http(e):
    codigo = e.code or 500
    if codigo in (401, 403):
        log_evento("acesso_negado", codigo=codigo, caminho=request.path)
    mensagem = e.description if codigo < 500 else "Erro interno."
    if request.path.startswith("/api/"):
        return jsonify(erro=mensagem), codigo
    return render_template("erro.html", codigo=codigo, mensagem=mensagem), codigo


def _erro_inesperado(e):
    if isinstance(e, HTTPException):
        return _erro_http(e)
    current_app.logger.exception("erro inesperado em %s", request.path)  # detalhe só no log do servidor
    if request.path.startswith("/api/"):
        return jsonify(erro="Erro interno."), 500
    return render_template("erro.html", codigo=500, mensagem="Erro interno."), 500


def init_app(app):
    app.before_request(_verificar_csrf)
    app.after_request(_cabecalhos)
    app.register_error_handler(HTTPException, _erro_http)
    app.register_error_handler(Exception, _erro_inesperado)
    app.jinja_env.globals["csrf_token"] = csrf_token
    app.jinja_env.globals["usuario_atual"] = usuario_atual
