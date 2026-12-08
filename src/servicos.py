"""Regras de negócio do OS_OFB_GLOSA_CEUB — funções puras, sem Flask e sem banco (ADR-001).

Incremento 1: emissão válida, perfis e conversão de valores monetários.
Incremento 2: máquina de estados (fluxo GCTIC), não conformidade, glosa e valor líquido.
Valores monetários são inteiros em **centavos** para evitar erro de ponto flutuante.

Máquina de estados da OS/OFB:
    Emitida -> Recebida provisoriamente -> (Em correção <-> Recebida provisoriamente)
            -> Recebida definitivamente -> Faturamento autorizado
"""
from decimal import Decimal, InvalidOperation

GESTOR = "gestor"
FISCAL = "fiscal"
CONTRATADA = "contratada"
PERFIS = (GESTOR, FISCAL, CONTRATADA)

EMITIDA = "Emitida"
RECEBIDA_PROV = "Recebida provisoriamente"
EM_CORRECAO = "Em correção"
RECEBIDA_DEF = "Recebida definitivamente"
FATURAMENTO = "Faturamento autorizado"

ESTADOS = [EMITIDA, RECEBIDA_PROV, EM_CORRECAO, RECEBIDA_DEF, FATURAMENTO]

# (estado_atual, ação) -> (novo_estado, perfis autorizados)   [R-TRANSICAO, R-PERFIL]
TRANSICOES = {
    (EMITIDA, "receber_provisorio"): (RECEBIDA_PROV, {FISCAL}),
    (RECEBIDA_PROV, "devolver_para_correcao"): (EM_CORRECAO, {FISCAL, GESTOR}),
    (EM_CORRECAO, "reapresentar"): (RECEBIDA_PROV, {CONTRATADA}),
    (RECEBIDA_PROV, "receber_definitivo"): (RECEBIDA_DEF, {FISCAL}),
    (RECEBIDA_DEF, "autorizar_faturamento"): (FATURAMENTO, {GESTOR}),
}

ROTULOS_ACOES = {
    "receber_provisorio": "Receber provisoriamente",
    "devolver_para_correcao": "Devolver para correção",
    "reapresentar": "Reapresentar após correção",
    "receber_definitivo": "Receber definitivamente",
    "autorizar_faturamento": "Autorizar faturamento",
}

ESTADOS_COM_GLOSA = {RECEBIDA_PROV, RECEBIDA_DEF}  # R-GLOSA-3
TAMANHO_MIN_TEXTO = 10  # R-NC e R-GLOSA-2: não conformidade e motivo precisam de descrição real

PERFIS_QUE_EMITEM = {GESTOR}  # R-PERFIL: só o gestor emite OS/OFB
VALOR_MAXIMO = Decimal("999999999.99")


class RegraNegocioError(ValueError):
    """Violação de regra de negócio (dado inválido, transição ou perfil não permitido)."""


class PerfilNaoAutorizadoError(RegraNegocioError):
    """O perfil não pode executar a ação (HTTP 403)."""


class TransicaoInvalidaError(RegraNegocioError):
    """A ação não existe a partir do estado atual (HTTP 409)."""


def para_centavos(texto) -> int:
    """Converte '1500,50' ou '1500.50' em 150050. Rejeita vazio, NaN, valores gigantes e mais de 2 casas decimais."""
    if texto is None or str(texto).strip() == "":
        raise RegraNegocioError("Valor obrigatório.")
    bruto = str(texto).strip().replace(" ", "")
    if "," in bruto and "." in bruto:  # 1.500,50 -> 1500.50
        bruto = bruto.replace(".", "").replace(",", ".")
    else:
        bruto = bruto.replace(",", ".")
    try:
        valor = Decimal(bruto)
    except InvalidOperation:
        raise RegraNegocioError("Valor inválido.")
    if not valor.is_finite():
        raise RegraNegocioError("Valor inválido.")
    if abs(valor) > VALOR_MAXIMO:  # também evita estouro do quantize com expoentes enormes (ex.: 1e400)
        raise RegraNegocioError("Valor acima do limite permitido.")
    if valor != valor.quantize(Decimal("0.01")):
        raise RegraNegocioError("Valor deve ter no máximo 2 casas decimais.")
    return int(valor * 100)


def formatar_brl(centavos: int) -> str:
    """150050 -> 'R$ 1.500,50'."""
    sinal = "-" if centavos < 0 else ""
    inteiro, frac = divmod(abs(int(centavos)), 100)
    return f"{sinal}R$ {inteiro:,}".replace(",", ".") + f",{frac:02d}"


def validar_emissao(objeto, valor_centavos, contrato_id) -> None:
    """R-EMISSAO: a ordem nasce válida ou não nasce."""
    if not objeto or not str(objeto).strip():
        raise RegraNegocioError("Objeto obrigatório.")
    if len(str(objeto).strip()) > 200:
        raise RegraNegocioError("Objeto deve ter no máximo 200 caracteres.")
    if valor_centavos is None or valor_centavos <= 0:
        raise RegraNegocioError("Valor deve ser maior que zero.")
    if contrato_id is None:
        raise RegraNegocioError("Toda OS/OFB pertence a um contrato.")


def estado_inicial() -> str:
    return EMITIDA


def pode_emitir(perfil: str) -> bool:
    return perfil in PERFIS_QUE_EMITEM


# ---------------------------------------------------------------- Incremento 2
def validar_texto_minimo(texto, rotulo: str) -> str:
    limpo = (texto or "").strip()
    if len(limpo) < TAMANHO_MIN_TEXTO:
        raise RegraNegocioError(f"{rotulo} deve ter ao menos {TAMANHO_MIN_TEXTO} caracteres.")
    if len(limpo) > 1000:
        raise RegraNegocioError(f"{rotulo} deve ter no máximo 1000 caracteres.")
    return limpo


def total_glosado(glosas_centavos) -> int:
    return sum(glosas_centavos)


def valor_liquido(valor_ordem: int, glosas_centavos) -> int:
    """R-LIQUIDO: valor da OS menos a soma das glosas."""
    return valor_ordem - total_glosado(glosas_centavos)


def transicionar(estado_atual: str, acao: str, perfil: str, nao_conformidade=None, liquido=None) -> str:
    """Retorna o novo estado ou levanta RegraNegocioError (falha fechada: na dúvida, recusa)."""
    chave = (estado_atual, acao)
    if chave not in TRANSICOES:
        raise TransicaoInvalidaError(f"Transição '{acao}' não permitida a partir de '{estado_atual}'.")
    novo, perfis = TRANSICOES[chave]
    if perfil not in perfis:
        raise PerfilNaoAutorizadoError(f"Perfil '{perfil}' não autorizado para '{acao}'.")
    if acao == "devolver_para_correcao":  # R-NC
        validar_texto_minimo(nao_conformidade, "A não conformidade")
    if acao == "autorizar_faturamento":  # R-FATURA
        if liquido is None or liquido <= 0:
            raise RegraNegocioError("Valor líquido deve ser maior que zero para autorizar o faturamento.")
    return novo


def acoes_disponiveis(estado_atual: str, perfil: str) -> list:
    return [a for (e, a), (_, p) in TRANSICOES.items() if e == estado_atual and perfil in p]


def validar_glosa(perfil, estado, nao_conformidade, valor_ordem, ja_glosado, valor_glosa, motivo) -> str:
    """R-GLOSA-1/2/3. Retorna o motivo normalizado."""
    if perfil != FISCAL:
        raise PerfilNaoAutorizadoError("Somente o fiscal pode aplicar glosa.")
    if estado not in ESTADOS_COM_GLOSA:
        raise TransicaoInvalidaError(f"Glosa não permitida no estado '{estado}'.")
    if not (nao_conformidade or "").strip():
        raise RegraNegocioError("Glosa exige não conformidade registrada na OS (devolva para correção antes).")
    motivo_ok = validar_texto_minimo(motivo, "O motivo da glosa")
    if valor_glosa is None or valor_glosa <= 0:
        raise RegraNegocioError("Valor da glosa deve ser maior que zero.")
    if ja_glosado + valor_glosa > valor_ordem:
        raise RegraNegocioError("A soma das glosas não pode superar o valor da OS.")
    return motivo_ok
