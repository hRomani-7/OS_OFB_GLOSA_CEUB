"""Persistência (detalhe, segundo Martin, 2019). Contrato 1 — N Ordem; Contrato 1 — N Usuario(contratada)."""
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Contrato(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(30), nullable=False, unique=True)
    contratada = db.Column(db.String(120), nullable=False)
    ordens = db.relationship("Ordem", backref="contrato", lazy=True)


class Usuario(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    login = db.Column(db.String(40), nullable=False, unique=True)
    nome = db.Column(db.String(120), nullable=False)
    perfil = db.Column(db.String(20), nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    # Só a contratada é presa a um contrato (R-ESCOPO); gestor e fiscal enxergam todos.
    contrato_id = db.Column(db.Integer, db.ForeignKey("contrato.id"), nullable=True)


class Ordem(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    objeto = db.Column(db.String(200), nullable=False)
    valor_centavos = db.Column(db.Integer, nullable=False)
    estado = db.Column(db.String(40), nullable=False)
    criado_em = db.Column(db.DateTime, server_default=db.func.now())
    contrato_id = db.Column(db.Integer, db.ForeignKey("contrato.id"), nullable=False)
    nao_conformidade = db.Column(db.Text, nullable=True)  # R-NC: última não conformidade registrada
    glosas = db.relationship("Glosa", backref="ordem", order_by="Glosa.id", lazy=True)
    eventos = db.relationship("Evento", backref="ordem", order_by="Evento.id", lazy=True)

    @property
    def total_glosado(self):
        return sum(g.valor_centavos for g in self.glosas)

    @property
    def valor_liquido_centavos(self):
        return self.valor_centavos - self.total_glosado


class Glosa(db.Model):
    """Desconto aplicado pelo fiscal a uma OS, com motivo e valor (ADR-004: entidade própria)."""
    id = db.Column(db.Integer, primary_key=True)
    ordem_id = db.Column(db.Integer, db.ForeignKey("ordem.id"), nullable=False)
    valor_centavos = db.Column(db.Integer, nullable=False)
    motivo = db.Column(db.Text, nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    criado_em = db.Column(db.DateTime, server_default=db.func.now())


class Evento(db.Model):
    """Trilha de auditoria: quem fez o quê e quando (US10; OWASP registro de eventos)."""
    id = db.Column(db.Integer, primary_key=True)
    ordem_id = db.Column(db.Integer, db.ForeignKey("ordem.id"), nullable=False)
    acao = db.Column(db.String(40), nullable=False)
    de_estado = db.Column(db.String(40), nullable=False)
    para_estado = db.Column(db.String(40), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    observacao = db.Column(db.Text, nullable=True)
    criado_em = db.Column(db.DateTime, server_default=db.func.now())
    usuario = db.relationship("Usuario")
