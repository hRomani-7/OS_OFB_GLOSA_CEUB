"""Interface web (detalhe). As rotas apenas orquestram: a regra mora em servicos.py (ADR-001)."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import seguranca
import servicos
from models import Contrato, Evento, Glosa, Ordem, Usuario, db

bp = Blueprint("web", __name__)

# Hash fictício para gastar o mesmo tempo quando o login não existe (evita enumeração de usuários).
_HASH_FALSO = generate_password_hash("senha-inexistente", method="pbkdf2:sha256:1000")


def ordens_visiveis(usuario):
    """R-ESCOPO: contratada só enxerga as OS do seu contrato."""
    consulta = Ordem.query
    if usuario.perfil == servicos.CONTRATADA:
        consulta = consulta.filter(Ordem.contrato_id == usuario.contrato_id)
    return consulta


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        login_informado = (request.form.get("login") or "").strip()
        senha = request.form.get("senha") or ""
        if seguranca.bloqueado(login_informado):
            seguranca.log_evento("login_bloqueado", login=login_informado)
            flash("Muitas tentativas. Aguarde alguns minutos e tente de novo.")
            return render_template("login.html"), 429
        usuario = Usuario.query.filter_by(login=login_informado).first()
        senha_ok = check_password_hash(usuario.senha_hash if usuario else _HASH_FALSO, senha)
        if usuario and senha_ok:
            seguranca.limpar_falhas(login_informado)
            seguranca.entrar(usuario)
            return redirect(url_for("web.listar"))
        seguranca.registrar_falha(login_informado)
        seguranca.log_evento("login_falhou", login=login_informado)
        flash("Login ou senha inválidos.")  # mensagem genérica
        return render_template("login.html"), 401
    return render_template("login.html")


@bp.post("/logout")
def logout():
    seguranca.sair()
    return redirect(url_for("web.login"))


@bp.get("/")
@bp.get("/os")
@seguranca.login_required
def listar():
    usuario = seguranca.usuario_atual()
    ordens = ordens_visiveis(usuario).order_by(Ordem.id.desc()).all()
    return render_template("os_lista.html", ordens=ordens, usuario=usuario)


@bp.route("/os/nova", methods=["GET", "POST"])
@seguranca.perfil_required(servicos.GESTOR)
def nova():
    contratos = Contrato.query.order_by(Contrato.numero).all()
    if request.method == "POST":
        try:
            valor = servicos.para_centavos(request.form.get("valor"))
            contrato_id = request.form.get("contrato_id", type=int)
            objeto = (request.form.get("objeto") or "").strip()
            servicos.validar_emissao(objeto, valor, contrato_id)
            if db.session.get(Contrato, contrato_id) is None:
                raise servicos.RegraNegocioError("Contrato inexistente.")
            db.session.add(Ordem(objeto=objeto, valor_centavos=valor, contrato_id=contrato_id,
                                 estado=servicos.estado_inicial()))
            db.session.commit()
            flash("OS/OFB emitida.")
            return redirect(url_for("web.listar"))
        except servicos.RegraNegocioError as e:
            flash(str(e))
    return render_template("os_form.html", contratos=contratos)


# ---------------------------------------------------------------- Incremento 2
def _ordem_visivel_ou_404(ordem_id, usuario):
    """R-ESCOPO: OS de outro contrato responde 404 (não revela que existe)."""
    ordem = ordens_visiveis(usuario).filter(Ordem.id == ordem_id).first()
    if ordem is None:
        abort(404)
    return ordem


def _evento(ordem, acao, de, para, usuario, observacao=None):
    db.session.add(Evento(ordem_id=ordem.id, acao=acao, de_estado=de, para_estado=para,
                          usuario_id=usuario.id, observacao=observacao))


def _detalhe(ordem, usuario, erro=None, codigo=200):
    if codigo == 403:
        seguranca.log_evento("acao_nao_autorizada", usuario=usuario.login, ordem=ordem.id)
    acoes = [(a, servicos.ROTULOS_ACOES[a]) for a in servicos.acoes_disponiveis(ordem.estado, usuario.perfil)]
    pode_glosar = usuario.perfil == servicos.FISCAL and ordem.estado in servicos.ESTADOS_COM_GLOSA
    return render_template("os_detalhe.html", ordem=ordem, usuario=usuario, acoes=acoes,
                           pode_glosar=pode_glosar, erro=erro), codigo


def _codigo_do_erro(e):
    if isinstance(e, servicos.PerfilNaoAutorizadoError):
        return 403
    if isinstance(e, servicos.TransicaoInvalidaError):
        return 409
    return 422


@bp.get("/os/<int:ordem_id>")
@seguranca.login_required
def detalhe(ordem_id):
    usuario = seguranca.usuario_atual()
    return _detalhe(_ordem_visivel_ou_404(ordem_id, usuario), usuario)


@bp.post("/os/<int:ordem_id>/acao/<acao>")
@seguranca.login_required
def executar_acao(ordem_id, acao):
    usuario = seguranca.usuario_atual()
    ordem = _ordem_visivel_ou_404(ordem_id, usuario)
    try:
        nc = request.form.get("nao_conformidade")
        novo = servicos.transicionar(ordem.estado, acao, usuario.perfil, nao_conformidade=nc,
                                     liquido=ordem.valor_liquido_centavos)
    except servicos.RegraNegocioError as e:
        return _detalhe(ordem, usuario, erro=str(e), codigo=_codigo_do_erro(e))
    anterior = ordem.estado
    observacao = None
    if acao == "devolver_para_correcao":
        ordem.nao_conformidade = nc.strip()
        observacao = nc.strip()
    ordem.estado = novo
    _evento(ordem, acao, anterior, novo, usuario, observacao)
    db.session.commit()
    flash(f"{servicos.ROTULOS_ACOES[acao]}: OS {ordem.id} agora está '{novo}'.")
    return redirect(url_for("web.detalhe", ordem_id=ordem.id))


@bp.post("/os/<int:ordem_id>/glosa")
@seguranca.login_required
def aplicar_glosa(ordem_id):
    usuario = seguranca.usuario_atual()
    ordem = _ordem_visivel_ou_404(ordem_id, usuario)
    try:
        valor = servicos.para_centavos(request.form.get("valor"))
        motivo = servicos.validar_glosa(usuario.perfil, ordem.estado, ordem.nao_conformidade,
                                        ordem.valor_centavos, ordem.total_glosado, valor,
                                        request.form.get("motivo"))
    except servicos.RegraNegocioError as e:
        return _detalhe(ordem, usuario, erro=str(e), codigo=_codigo_do_erro(e))
    db.session.add(Glosa(ordem_id=ordem.id, valor_centavos=valor, motivo=motivo, usuario_id=usuario.id))
    _evento(ordem, "aplicar_glosa", ordem.estado, ordem.estado, usuario,
            f"{servicos.formatar_brl(valor)}: {motivo}")
    db.session.commit()
    flash(f"Glosa de {servicos.formatar_brl(valor)} registrada. Valor líquido: "
          f"{servicos.formatar_brl(ordem.valor_liquido_centavos)}.")
    return redirect(url_for("web.detalhe", ordem_id=ordem.id))


# ---------------------------------------------------------------- Incremento 3
@bp.get("/painel")
@seguranca.login_required
def painel():
    return render_template("painel.html")
