"""Dados de demonstração: 2 contratos e 4 usuários (um por perfil + uma segunda contratada)."""
import os
import secrets

from flask import current_app
from werkzeug.security import generate_password_hash

from models import db, Contrato, Usuario


def semear(senha=None):
    """Cria contratos e usuários se o banco estiver vazio. Retorna a senha usada (ou None se já havia dados)."""
    if Usuario.query.first():
        return None
    senha = senha or os.environ.get("OSOFB_SEED_PASSWORD") or secrets.token_urlsafe(9)
    metodo = current_app.config.get("HASH_METHOD", "scrypt")
    c1 = Contrato(numero="01/2026", contratada="Empresa Exemplo Ltda")
    c2 = Contrato(numero="02/2026", contratada="Outra Contratada S.A.")
    db.session.add_all([c1, c2])
    db.session.flush()
    usuarios = [
        ("gestor", "Gestora do Contrato", "gestor", None),
        ("fiscal", "Fiscal Técnico", "fiscal", None),
        ("contratada1", "Preposto da Empresa Exemplo", "contratada", c1.id),
        ("contratada2", "Preposto da Outra Contratada", "contratada", c2.id),
    ]
    for login, nome, perfil, contrato_id in usuarios:
        db.session.add(Usuario(login=login, nome=nome, perfil=perfil, contrato_id=contrato_id,
                               senha_hash=generate_password_hash(senha, method=metodo)))
    db.session.commit()
    return senha
