"""Incremento 2 — fluxo completo pela interface web (US04 a US10)."""
from conftest import post
from models import Evento, Glosa, Ordem, db

NC = "Relatório entregue sem a seção de testes exigida no termo."
MOTIVO = "Testes ausentes conforme o termo de referência."


def _nova_os(como, valor="1000,00", contrato=1):
    assert post(como("gestor"), "/os/nova", objeto="Relatório técnico", valor=valor, contrato_id=contrato).status_code == 302
    return 1


def _acao(client, oid, acao, **dados):
    return post(client, f"/os/{oid}/acao/{acao}", **dados)


def _estado(app, oid=1):
    with app.app_context():
        return db.session.get(Ordem, oid).estado


# ---------- US04 / US07 ----------
def test_fiscal_recebe_provisoria_e_definitivamente(como, app):
    oid = _nova_os(como)
    fiscal = como("fiscal")
    assert _acao(fiscal, oid, "receber_provisorio").status_code == 302
    assert _estado(app) == "Recebida provisoriamente"
    assert _acao(fiscal, oid, "receber_definitivo").status_code == 302
    assert _estado(app) == "Recebida definitivamente"


def test_acao_de_perfil_errado_403_e_nao_muda_estado(como, app):
    oid = _nova_os(como)
    r = _acao(como("contratada1"), oid, "receber_provisorio")
    assert r.status_code == 403 and _estado(app) == "Emitida"


def test_transicao_fora_da_maquina_409(como, app):
    oid = _nova_os(como)
    r = _acao(como("gestor"), oid, "autorizar_faturamento")
    assert r.status_code == 409 and _estado(app) == "Emitida"


# ---------- US05 / US06 ----------
def test_devolver_sem_nao_conformidade_422(como, app):
    oid = _nova_os(como)
    fiscal = como("fiscal")
    _acao(fiscal, oid, "receber_provisorio")
    r = _acao(fiscal, oid, "devolver_para_correcao", nao_conformidade="")
    assert r.status_code == 422 and _estado(app) == "Recebida provisoriamente"


def test_devolver_registra_nc_e_contratada_reapresenta(como, app):
    oid = _nova_os(como)
    fiscal = como("fiscal")
    _acao(fiscal, oid, "receber_provisorio")
    assert _acao(fiscal, oid, "devolver_para_correcao", nao_conformidade=NC).status_code == 302
    with app.app_context():
        o = db.session.get(Ordem, oid)
        assert o.estado == "Em correção" and o.nao_conformidade == NC
    assert _acao(como("contratada1"), oid, "reapresentar").status_code == 302
    assert _estado(app) == "Recebida provisoriamente"


def test_contratada_de_outro_contrato_nao_age_nem_ve(como, app):
    oid = _nova_os(como, contrato=1)
    c2 = como("contratada2")
    assert c2.get(f"/os/{oid}").status_code == 404
    assert _acao(c2, oid, "reapresentar").status_code == 404


# ---------- US08 glosa ----------
def _ate_recebida_com_nc(como):
    oid = _nova_os(como)
    fiscal = como("fiscal")
    _acao(fiscal, oid, "receber_provisorio")
    _acao(fiscal, oid, "devolver_para_correcao", nao_conformidade=NC)
    _acao(como("contratada1"), oid, "reapresentar")
    return oid, fiscal


def test_glosa_valida_recalcula_liquido(como, app):
    oid, fiscal = _ate_recebida_com_nc(como)
    assert post(fiscal, f"/os/{oid}/glosa", valor="250,00", motivo=MOTIVO).status_code == 302
    with app.app_context():
        o = db.session.get(Ordem, oid)
        assert o.total_glosado == 25000 and o.valor_liquido_centavos == 75000
    assert "R$ 750,00" in fiscal.get(f"/os/{oid}").get_data(as_text=True)


def test_glosa_sem_nao_conformidade_recusada(como, app):
    oid = _nova_os(como)
    fiscal = como("fiscal")
    _acao(fiscal, oid, "receber_provisorio")  # recebeu, mas nunca registrou NC
    r = post(fiscal, f"/os/{oid}/glosa", valor="10,00", motivo=MOTIVO)
    assert r.status_code == 422
    with app.app_context():
        assert Glosa.query.count() == 0


def test_glosa_acima_do_valor_da_os_recusada(como, app):
    oid, fiscal = _ate_recebida_com_nc(como)
    assert post(fiscal, f"/os/{oid}/glosa", valor="1000,01", motivo=MOTIVO).status_code == 422
    with app.app_context():
        assert Glosa.query.count() == 0


def test_glosa_por_gestor_ou_contratada_403(como, app):
    oid, _ = _ate_recebida_com_nc(como)
    for login in ("gestor", "contratada1"):
        assert post(como(login), f"/os/{oid}/glosa", valor="10,00", motivo=MOTIVO).status_code == 403
    with app.app_context():
        assert Glosa.query.count() == 0


# ---------- US09 faturamento ----------
def test_faturamento_pelo_valor_liquido(como, app):
    oid, fiscal = _ate_recebida_com_nc(como)
    post(fiscal, f"/os/{oid}/glosa", valor="400,00", motivo=MOTIVO)
    _acao(fiscal, oid, "receber_definitivo")
    assert _acao(como("gestor"), oid, "autorizar_faturamento").status_code == 302
    with app.app_context():
        o = db.session.get(Ordem, oid)
        assert o.estado == "Faturamento autorizado" and o.valor_liquido_centavos == 60000


def test_glosa_total_impede_faturamento(como, app):
    oid, fiscal = _ate_recebida_com_nc(como)
    post(fiscal, f"/os/{oid}/glosa", valor="1000,00", motivo=MOTIVO)  # glosa de 100%
    _acao(fiscal, oid, "receber_definitivo")
    r = _acao(como("gestor"), oid, "autorizar_faturamento")
    assert r.status_code == 422 and _estado(app) == "Recebida definitivamente"


def test_glosa_depois_do_faturamento_recusada(como, app):
    oid, fiscal = _ate_recebida_com_nc(como)
    _acao(fiscal, oid, "receber_definitivo")
    _acao(como("gestor"), oid, "autorizar_faturamento")
    assert post(fiscal, f"/os/{oid}/glosa", valor="10,00", motivo=MOTIVO).status_code == 409


# ---------- US10 histórico ----------
def test_historico_registra_quem_fez_o_que(como, app):
    oid, fiscal = _ate_recebida_com_nc(como)
    post(fiscal, f"/os/{oid}/glosa", valor="10,00", motivo=MOTIVO)
    with app.app_context():
        acoes = [e.acao for e in Evento.query.order_by(Evento.id).all()]
        assert acoes == ["receber_provisorio", "devolver_para_correcao", "reapresentar", "aplicar_glosa"]
        assert Evento.query.filter_by(acao="devolver_para_correcao").one().observacao == NC
    html = fiscal.get(f"/os/{oid}").get_data(as_text=True)
    assert "Fiscal Técnico" in html and "aplicar_glosa" in html
