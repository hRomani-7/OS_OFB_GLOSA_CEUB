"""API REST versionada /api/v1 (US11). Somente leitura; a regra continua em servicos.py (ADR-005)."""
from flask import Blueprint, jsonify, request

import seguranca
import servicos
from models import Ordem

bp = Blueprint("api", __name__, url_prefix="/api/v1")


def _ordem_json(o, detalhe=False):
    dados = {
        "id": o.id,
        "objeto": o.objeto,
        "estado": o.estado,
        "valor_centavos": o.valor_centavos,
        "total_glosado_centavos": o.total_glosado,
        "valor_liquido_centavos": o.valor_liquido_centavos,
        "contrato": {"numero": o.contrato.numero, "contratada": o.contrato.contratada},
        "criado_em": o.criado_em.isoformat() if o.criado_em else None,
    }
    if detalhe:
        dados["nao_conformidade"] = o.nao_conformidade
        dados["glosas"] = [{"id": g.id, "valor_centavos": g.valor_centavos, "motivo": g.motivo,
                            "criado_em": g.criado_em.isoformat() if g.criado_em else None} for g in o.glosas]
        dados["eventos"] = [{"acao": e.acao, "de": e.de_estado, "para": e.para_estado,
                             "por": e.usuario.nome, "observacao": e.observacao,
                             "criado_em": e.criado_em.isoformat() if e.criado_em else None} for e in o.eventos]
    return dados


def _visiveis(usuario):
    from web import ordens_visiveis  # mesma regra de escopo da interface (R-ESCOPO)
    return ordens_visiveis(usuario)


@bp.get("/os")
@seguranca.login_required
def listar():
    usuario = seguranca.usuario_atual()
    consulta = _visiveis(usuario)
    estado = request.args.get("estado")
    if estado:
        if estado not in servicos.ESTADOS:
            return jsonify(erro="Estado inválido.", validos=servicos.ESTADOS), 400
        consulta = consulta.filter(Ordem.estado == estado)
    itens = [_ordem_json(o) for o in consulta.order_by(Ordem.id.desc()).all()]
    return jsonify(versao="v1", total=len(itens), itens=itens)


@bp.get("/os/<int:ordem_id>")
@seguranca.login_required
def obter(ordem_id):
    ordem = _visiveis(seguranca.usuario_atual()).filter(Ordem.id == ordem_id).first()
    if ordem is None:
        return jsonify(erro="OS não encontrada."), 404
    return jsonify(versao="v1", item=_ordem_json(ordem, detalhe=True))
