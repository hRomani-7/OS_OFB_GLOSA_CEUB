"""Fábrica da aplicação Flask do OS_OFB_GLOSA_CEUB."""
import os
import secrets
from pathlib import Path

from flask import Flask

import seed
import seguranca
import servicos
from models import db


def _chave_secreta(app):
    """SECRET_KEY vem do ambiente; sem ela, gera uma vez e guarda em instance/ (fora do Git)."""
    do_ambiente = os.environ.get("OSOFB_SECRET_KEY")
    if do_ambiente:
        return do_ambiente
    arquivo = Path(app.instance_path) / "secret_key"
    if not arquivo.exists():
        arquivo.write_text(secrets.token_hex(32))
    return arquivo.read_text().strip()


def create_app(config=None):
    app = Flask(__name__)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    app.config.update(
        SQLALCHEMY_DATABASE_URI=os.environ.get("OSOFB_DATABASE_URL", "sqlite:///os_ofb.db"),
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        SESSION_COOKIE_SECURE=os.environ.get("OSOFB_COOKIE_SECURE") == "1",
    )
    if config:
        app.config.update(config)
    if not app.config.get("SECRET_KEY"):
        app.config["SECRET_KEY"] = _chave_secreta(app)

    db.init_app(app)
    seguranca.init_app(app)
    app.jinja_env.filters["brl"] = servicos.formatar_brl

    from api import bp as api_bp
    from web import bp as web_bp
    app.register_blueprint(web_bp)
    app.register_blueprint(api_bp)

    with app.app_context():
        db.create_all()

    @app.cli.command("seed")
    def seed_cmd():
        """Cria contratos e usuários de demonstração."""
        senha = seed.semear()
        print(f"Usuários criados. Senha inicial: {senha}" if senha else "Banco já possui usuários.")

    return app


if __name__ == "__main__":
    aplicacao = create_app()
    with aplicacao.app_context():
        senha_inicial = seed.semear()
        if senha_inicial:
            print("=" * 60)
            print("Usuários de demonstração criados: gestor, fiscal, contratada1, contratada2")
            print(f"Senha inicial (mostrada uma única vez): {senha_inicial}")
            print("=" * 60)
    # debug desligado por padrão (OWASP A02); ligue só em desenvolvimento: OSOFB_DEBUG=1
    aplicacao.run(debug=os.environ.get("OSOFB_DEBUG") == "1")
