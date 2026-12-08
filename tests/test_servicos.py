"""Incremento 1 — regras puras (sem Flask e sem banco)."""
import pytest

import servicos as s


def test_ordem_nasce_emitida():
    assert s.estado_inicial() == s.EMITIDA


@pytest.mark.parametrize("objeto,valor,contrato", [
    ("", 1000, 1), ("   ", 1000, 1), ("Notebook", 0, 1), ("Notebook", -500, 1),
    ("Notebook", None, 1), ("Notebook", 1000, None), ("x" * 201, 1000, 1),
])
def test_emissao_invalida(objeto, valor, contrato):
    with pytest.raises(s.RegraNegocioError):
        s.validar_emissao(objeto, valor, contrato)


def test_emissao_valida():
    s.validar_emissao("Licença de software", 150000, 1)


@pytest.mark.parametrize("texto,esperado", [
    ("1500", 150000), ("1500,50", 150050), ("1500.50", 150050), ("1.500,50", 150050), ("0,01", 1), (" 10 ", 1000),
])
def test_para_centavos(texto, esperado):
    assert s.para_centavos(texto) == esperado


@pytest.mark.parametrize("texto", ["", None, "abc", "nan", "inf", "10,555", "1e400", "9999999999"])
def test_para_centavos_invalido(texto):
    with pytest.raises(s.RegraNegocioError):
        s.para_centavos(texto)


@pytest.mark.parametrize("centavos,esperado", [(150050, "R$ 1.500,50"), (5, "R$ 0,05"), (100000000, "R$ 1.000.000,00")])
def test_formatar_brl(centavos, esperado):
    assert s.formatar_brl(centavos) == esperado


def test_so_gestor_emite():
    assert s.pode_emitir(s.GESTOR)
    assert not s.pode_emitir(s.FISCAL)
    assert not s.pode_emitir(s.CONTRATADA)
