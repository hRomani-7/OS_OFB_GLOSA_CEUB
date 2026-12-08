"""Incremento 2 — máquina de estados, não conformidade, glosa e valor líquido (regras puras)."""
import pytest

import servicos as s

NC = "Relatório entregue sem a seção de testes exigida no termo."


# ---------- R-TRANSICAO / R-PERFIL ----------
def test_fluxo_feliz_completo():
    e = s.estado_inicial()
    e = s.transicionar(e, "receber_provisorio", s.FISCAL)
    e = s.transicionar(e, "receber_definitivo", s.FISCAL)
    e = s.transicionar(e, "autorizar_faturamento", s.GESTOR, liquido=100000)
    assert e == s.FATURAMENTO


def test_ciclo_de_correcao():
    e = s.transicionar(s.EMITIDA, "receber_provisorio", s.FISCAL)
    e = s.transicionar(e, "devolver_para_correcao", s.FISCAL, nao_conformidade=NC)
    assert e == s.EM_CORRECAO
    assert s.transicionar(e, "reapresentar", s.CONTRATADA) == s.RECEBIDA_PROV


def test_gestor_tambem_pode_devolver():
    assert s.transicionar(s.RECEBIDA_PROV, "devolver_para_correcao", s.GESTOR, nao_conformidade=NC) == s.EM_CORRECAO


def test_nao_fatura_sem_recebimento_definitivo():
    with pytest.raises(s.TransicaoInvalidaError):
        s.transicionar(s.EMITIDA, "autorizar_faturamento", s.GESTOR, liquido=1000)


def test_perfil_nao_autorizado():
    with pytest.raises(s.PerfilNaoAutorizadoError):
        s.transicionar(s.EMITIDA, "receber_provisorio", s.CONTRATADA)


def test_contratada_nao_recebe_nem_fatura():
    for acao, estado in [("receber_definitivo", s.RECEBIDA_PROV), ("autorizar_faturamento", s.RECEBIDA_DEF)]:
        with pytest.raises(s.PerfilNaoAutorizadoError):
            s.transicionar(estado, acao, s.CONTRATADA, liquido=1000)


@pytest.mark.parametrize("estado", s.ESTADOS)
@pytest.mark.parametrize("acao", ["receber_provisorio", "devolver_para_correcao", "reapresentar",
                                  "receber_definitivo", "autorizar_faturamento", "acao_que_nao_existe"])
@pytest.mark.parametrize("perfil", s.PERFIS)
def test_nenhuma_transicao_indevida_passa(estado, acao, perfil):
    """H2: varre TODAS as combinações estado x ação x perfil; só as 5 da máquina de estados são aceitas."""
    permitido = (estado, acao) in s.TRANSICOES and perfil in s.TRANSICOES[(estado, acao)][1]
    try:
        s.transicionar(estado, acao, perfil, nao_conformidade=NC, liquido=1000)
        aceito = True
    except s.RegraNegocioError:
        aceito = False
    assert aceito == permitido


def test_estado_final_nao_tem_acoes():
    for perfil in s.PERFIS:
        assert s.acoes_disponiveis(s.FATURAMENTO, perfil) == []


def test_acoes_disponiveis_para_fiscal():
    assert set(s.acoes_disponiveis(s.RECEBIDA_PROV, s.FISCAL)) == {"devolver_para_correcao", "receber_definitivo"}


# ---------- R-NC ----------
@pytest.mark.parametrize("nc", [None, "", "   ", "curto"])
def test_devolver_exige_nao_conformidade(nc):
    with pytest.raises(s.RegraNegocioError):
        s.transicionar(s.RECEBIDA_PROV, "devolver_para_correcao", s.FISCAL, nao_conformidade=nc)


# ---------- R-GLOSA ----------
def _glosa(**kw):
    base = dict(perfil=s.FISCAL, estado=s.RECEBIDA_PROV, nao_conformidade=NC, valor_ordem=100000,
                ja_glosado=0, valor_glosa=20000, motivo="Testes ausentes conforme o termo de referência.")
    base.update(kw)
    return s.validar_glosa(**base)


def test_glosa_valida():
    assert "Testes ausentes" in _glosa()


def test_glosa_exige_nao_conformidade_registrada():  # R-GLOSA-1
    for nc in (None, "", "   "):
        with pytest.raises(s.RegraNegocioError):
            _glosa(nao_conformidade=nc)


@pytest.mark.parametrize("valor", [0, -1, None])
def test_glosa_valor_positivo(valor):  # R-GLOSA-2
    with pytest.raises(s.RegraNegocioError):
        _glosa(valor_glosa=valor)


def test_glosa_exige_motivo():  # R-GLOSA-2
    for motivo in (None, "", "curto"):
        with pytest.raises(s.RegraNegocioError):
            _glosa(motivo=motivo)


def test_glosa_nao_supera_valor_da_ordem():  # R-GLOSA-2
    _glosa(ja_glosado=80000, valor_glosa=20000)  # exatamente o teto: ok
    with pytest.raises(s.RegraNegocioError):
        _glosa(ja_glosado=80000, valor_glosa=20001)


def test_glosa_so_do_fiscal():  # R-GLOSA-3
    for perfil in (s.GESTOR, s.CONTRATADA):
        with pytest.raises(s.PerfilNaoAutorizadoError):
            _glosa(perfil=perfil)


@pytest.mark.parametrize("estado", [s.EMITIDA, s.EM_CORRECAO, s.FATURAMENTO])
def test_glosa_so_em_recebida(estado):  # R-GLOSA-3
    with pytest.raises(s.TransicaoInvalidaError):
        _glosa(estado=estado)


# ---------- R-LIQUIDO / R-FATURA ----------
def test_valor_liquido():
    assert s.valor_liquido(100000, [20000, 5000]) == 75000
    assert s.valor_liquido(100000, []) == 100000


@pytest.mark.parametrize("liquido", [0, -1, None])
def test_faturamento_exige_liquido_positivo(liquido):
    with pytest.raises(s.RegraNegocioError):
        s.transicionar(s.RECEBIDA_DEF, "autorizar_faturamento", s.GESTOR, liquido=liquido)
