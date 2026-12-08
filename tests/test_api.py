"""Incremento 3 — API /api/v1 e painel (US11, US12, H4)."""
from conftest import post, token

NC = "Relatório entregue sem a seção de testes exigida no termo."
MOTIVO = "Testes ausentes conforme o termo de referência."


def _cenario(como):
    gestor = como("gestor")
    post(gestor, "/os/nova", objeto="OS do contrato 1", valor="1000,00", contrato_id=1)
    post(gestor, "/os/nova", objeto="OS do contrato 2", valor="500,00", contrato_id=2)
    fiscal = como("fiscal")
    post(fiscal, "/os/1/acao/receber_provisorio")
    post(fiscal, "/os/1/acao/devolver_para_correcao", nao_conformidade=NC)
    post(como("contratada1"), "/os/1/acao/reapresentar")
    post(fiscal, "/os/1/glosa", valor="100,00", motivo=MOTIVO)
    return fiscal


def test_api_sem_login_401_json(client):
    r = client.get("/api/v1/os")
    assert r.status_code == 401 and r.is_json and "erro" in r.get_json()


def test_api_lista_json(como):
    fiscal = _cenario(como)
    r = fiscal.get("/api/v1/os")
    assert r.status_code == 200 and r.is_json
    dados = r.get_json()
    assert dados["versao"] == "v1" and dados["total"] == 2
    o1 = next(i for i in dados["itens"] if i["id"] == 1)
    assert o1["estado"] == "Recebida provisoriamente"
    assert (o1["valor_centavos"], o1["total_glosado_centavos"], o1["valor_liquido_centavos"]) == (100000, 10000, 90000)
    assert o1["contrato"]["numero"] == "01/2026"


def test_api_filtra_por_estado(como):
    fiscal = _cenario(como)
    assert fiscal.get("/api/v1/os?estado=Emitida").get_json()["total"] == 1
    assert fiscal.get("/api/v1/os?estado=Recebida provisoriamente").get_json()["total"] == 1


def test_api_estado_invalido_400(como):
    r = _cenario(como).get("/api/v1/os?estado=Inventado")
    assert r.status_code == 400 and "validos" in r.get_json()


def test_api_detalhe_traz_glosas_e_eventos(como):
    item = _cenario(como).get("/api/v1/os/1").get_json()["item"]
    assert item["nao_conformidade"] == NC
    assert item["glosas"][0]["valor_centavos"] == 10000
    assert [e["acao"] for e in item["eventos"]][-1] == "aplicar_glosa"


def test_api_respeita_escopo_do_contrato(como):
    _cenario(como)
    c2 = como("contratada2")
    ids = [i["id"] for i in c2.get("/api/v1/os").get_json()["itens"]]
    assert ids == [2]
    assert c2.get("/api/v1/os/1").status_code == 404  # IDOR: não revela que a OS existe


def test_api_e_somente_leitura(como):
    fiscal = _cenario(como)
    r = fiscal.post("/api/v1/os", data={"csrf_token": token(fiscal)})
    assert r.status_code == 405 and r.is_json


def test_painel_consome_api_sem_script_inline(como):
    c = como("fiscal")
    html = c.get("/painel").get_data(as_text=True)
    assert "/static/painel.js" in html and "/api/v1/os" in html
    assert "<script>" not in html  # nenhum script inline (compatível com a CSP)
    js = c.get("/static/painel.js").get_data(as_text=True)
    assert "fetch(" in js and "/api/v1/os" in js and "innerHTML" not in js  # H4 + sem XSS por DOM


def test_painel_exige_login(client):
    assert client.get("/painel").status_code == 302
