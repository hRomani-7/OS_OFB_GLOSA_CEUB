// Painel: consome a API versionada /api/v1. Insere dados só como texto (textContent), para evitar XSS.
(function () {
  const ESTADOS = ["Emitida", "Recebida provisoriamente", "Em correção", "Recebida definitivamente", "Faturamento autorizado"];
  const corpo = document.getElementById("corpo");
  const resumo = document.getElementById("resumo");
  const filtro = document.getElementById("filtro-estado");
  const brl = (c) => (c / 100).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });

  ESTADOS.forEach((e) => { const o = document.createElement("option"); o.value = e; o.textContent = e; filtro.appendChild(o); });

  function linha(o) {
    const tr = document.createElement("tr");
    [o.id, o.objeto, o.estado, brl(o.valor_centavos), brl(o.valor_liquido_centavos), o.contrato.numero].forEach((v) => {
      const td = document.createElement("td"); td.textContent = String(v); tr.appendChild(td);
    });
    return tr;
  }

  async function carregar() {
    const url = "/api/v1/os" + (filtro.value ? "?estado=" + encodeURIComponent(filtro.value) : "");
    const r = await fetch(url, { headers: { Accept: "application/json" }, credentials: "same-origin" });
    corpo.replaceChildren();
    if (!r.ok) { resumo.textContent = "Erro ao consultar a API (" + r.status + ")."; return; }
    const dados = await r.json();
    resumo.textContent = dados.total + " ordem(ns) encontrada(s).";
    dados.itens.forEach((o) => corpo.appendChild(linha(o)));
  }

  filtro.addEventListener("change", carregar);
  carregar();
})();
