"use strict";
if (window.top !== window.self) { window.top.location = window.self.location; }

const SEVERIDADE = { baixa: 1, media: 2, alta: 3, critica: 4 };
const ROTULO_STATUS = { sem_correcao: "sem correcao", com_correcao: "com correcao" };
const ROTULO_CLASSE = {
  recente: "recente", uma_semana: "uma semana",
  duas_semanas: "duas semanas", longa: "longa",
};

function indice(item, pesoEspera, referencia) {
  const bruto =
    pesoEspera * (item.dias_espera / referencia) +
    30 * (item.severidade ? SEVERIDADE[item.severidade] / 4 : 0) +
    15 * (item.status === "sem_correcao" ? 1 : 0);
  return Math.round((100 * bruto) / (45 + pesoEspera) * 100) / 100;
}

function classe(dias) {
  if (dias >= 30) return "longa";
  if (dias >= 14) return "duas_semanas";
  if (dias >= 7) return "uma_semana";
  return "recente";
}

function csvSeguro(valor) {
  const texto = String(valor == null ? "" : valor);
  const seguro = /^[=+\-@\t\r]/.test(texto) ? "'" + texto : texto;
  return '"' + seguro.replaceAll('"', '""') + '"';
}

function iniciar() {
  const dados = window.DADOS_MCP;
  const estado = document.getElementById("estado");
  if (!dados || !Array.isArray(dados.ranking_demo) || !Array.isArray(dados.nomeados)) {
    estado.className = "erro";
    estado.removeAttribute("aria-busy");
    estado.textContent = "Erro: os dados do dashboard nao carregaram. Recarregue a pagina para tentar de novo.";
    return;
  }
  const todos = [...dados.nomeados, ...dados.ranking_demo];
  const referencia = Math.max(...todos.map((m) => m.dias_espera), 1);
  const selStatus = document.getElementById("filtro-status");
  const selCategoria = document.getElementById("filtro-categoria");
  const selClasse = document.getElementById("filtro-classe");
  const busca = document.getElementById("busca");
  const ordenar = document.getElementById("ordenar");
  const peso = document.getElementById("peso-espera");
  const pesoSaida = document.getElementById("peso-saida");
  const corpo = document.getElementById("corpo-tabela");
  const vazio = document.getElementById("vazio");
  const detalhe = document.getElementById("detalhe");
  [...new Set(todos.map((m) => m.categoria))].sort().forEach((cat) => {
    const opcao = document.createElement("option");
    opcao.value = cat;
    opcao.textContent = cat.replaceAll("_", " ");
    selCategoria.appendChild(opcao);
  });

  document.querySelectorAll(".aba").forEach((botao) => {
    botao.addEventListener("click", () => {
      document.querySelectorAll(".aba").forEach((b) => b.classList.toggle("ativa", b === botao));
      ["geral", "produtos", "tempo", "tabela"].forEach((nome) => {
        document.getElementById("painel-" + nome).hidden = nome !== botao.dataset.aba;
      });
    });
  });

  function filtrados() {
    const termo = busca.value.trim().toLowerCase();
    const linhas = todos
      .map((m) => ({
        ...m,
        indice: indice(m, Number(peso.value), referencia),
        classe_espera: classe(m.dias_espera),
      }))
      .filter((m) => !selStatus.value || m.status === selStatus.value)
      .filter((m) => !selCategoria.value || m.categoria === selCategoria.value)
      .filter((m) => !selClasse.value || m.classe_espera === selClasse.value)
      .filter((m) => !termo || (m.codigo + " " + m.produto).toLowerCase().includes(termo));
    if (ordenar.value === "dias") linhas.sort((a, b) => b.dias_espera - a.dias_espera);
    else if (ordenar.value === "nome") linhas.sort((a, b) => a.produto.localeCompare(b.produto));
    else linhas.sort((a, b) => b.indice - a.indice || b.dias_espera - a.dias_espera);
    return linhas;
  }

  function barra(rotulo, valor, maximo, texto) {
    const linha = document.createElement("button");
    linha.type = "button";
    linha.className = "linha-barra";
    const nome = document.createElement("span");
    nome.textContent = rotulo;
    const trilho = document.createElement("span");
    trilho.className = "trilho";
    const preenchimento = document.createElement("span");
    preenchimento.className = "barra";
    preenchimento.style.width = (maximo ? (100 * valor) / maximo : 0) + "%";
    trilho.appendChild(preenchimento);
    const numero = document.createElement("strong");
    numero.textContent = texto;
    linha.append(nome, trilho, numero);
    return linha;
  }

  function abrirDetalhe(m) {
    detalhe.hidden = false;
    detalhe.textContent =
      m.produto + " (" + m.categoria.replaceAll("_", " ") + "): " +
      ROTULO_STATUS[m.status] + ", " + m.dias_espera + " dias de espera, classe " +
      ROTULO_CLASSE[m.classe_espera] + ", severidade " +
      (m.severidade || "nao publicado") + ", vetor nao publicado, versao corrigida " +
      (m.versao_corrigida ? m.versao_corrigida.replaceAll("_", " ") : "nao publicado") +
      ", indice " + m.indice.toFixed(2) + ". Origem: " +
      m.origem.replaceAll("_", " ") + ".";
    document.querySelector('[data-aba="produtos"]').click();
  }

  function agrupar(linhas, campo) {
    const mapa = new Map();
    linhas.forEach((m) => mapa.set(m[campo], (mapa.get(m[campo]) || 0) + 1));
    return [...mapa.entries()].sort((a, b) => b[1] - a[1]);
  }

  function renderizar() {
    pesoSaida.textContent = peso.value;
    const linhas = filtrados();
    const sem = linhas.filter((m) => m.status === "sem_correcao").length;
    const esperaMedia = linhas.length
      ? linhas.reduce((soma, m) => soma + m.dias_espera, 0) / linhas.length : 0;
    const kpis = [
      ["Produtos no recorte real", "6", "NVD, 21/12/2026"],
      ["Sem versao corrigida", "3 de 6", "50% do recorte, coleta 31/12/2026"],
      ["Dias ate a coleta", "10", "de 21/12 a 31/12/2026"],
      ["Itens no filtro", String(linhas.length), sem + " sem correcao no recorte visivel"],
      ["Espera media do filtro", esperaMedia.toFixed(1).replace(".", ",") + " dias",
        "cenarios sinteticos incluidos e rotulados"],
    ];
    const caixaKpis = document.getElementById("kpis");
    caixaKpis.textContent = "";
    kpis.forEach(([rotulo, valor, contexto]) => {
      const cartao = document.createElement("article");
      cartao.className = "kpi";
      const r = document.createElement("span"); r.textContent = rotulo;
      const v = document.createElement("strong"); v.textContent = valor;
      const c = document.createElement("small"); c.textContent = contexto;
      cartao.append(r, v, c);
      caixaKpis.appendChild(cartao);
    });

    const dist = document.getElementById("distribuicao-status");
    dist.textContent = "";
    [["Sem correcao", 3], ["Restante do recorte", 3]].forEach(([rotulo, valor]) => {
      dist.appendChild(barra(rotulo, valor, 6, valor + " de 6, 50%"));
    });
    const nomeados = document.getElementById("nomeados");
    nomeados.textContent = "";
    dados.nomeados.forEach((m) => {
      const item = barra(m.produto, m.dias_espera, 10, m.dias_espera + " dias");
      item.addEventListener("click", () =>
        abrirDetalhe({ ...m, indice: indice(m, Number(peso.value), referencia),
          classe_espera: classe(m.dias_espera) }));
      nomeados.appendChild(item);
    });

    const ranking = document.getElementById("ranking");
    ranking.textContent = "";
    linhas.slice(0, 8).forEach((m) => {
      const item = barra(m.produto, m.indice, 100, m.indice.toFixed(2));
      item.addEventListener("click", () => abrirDetalhe(m));
      ranking.appendChild(item);
    });
    const porCategoria = document.getElementById("por-categoria");
    porCategoria.textContent = "";
    agrupar(linhas, "categoria").forEach(([cat, n]) => {
      porCategoria.appendChild(barra(cat.replaceAll("_", " "), n, linhas.length,
        n + " itens, " + Math.round((100 * n) / Math.max(linhas.length, 1)) + "%"));
    });
    const porClasse = document.getElementById("por-classe");
    porClasse.textContent = "";
    agrupar(linhas, "classe_espera").forEach(([nome, n]) => {
      porClasse.appendChild(barra(ROTULO_CLASSE[nome], n, linhas.length,
        n + " itens, " + Math.round((100 * n) / Math.max(linhas.length, 1)) + "%"));
    });

    corpo.textContent = "";
    linhas.forEach((m, i) => {
      const tr = document.createElement("tr");
      tr.tabIndex = 0;
      [String(i + 1), m.produto, m.categoria.replaceAll("_", " "),
       ROTULO_STATUS[m.status], String(m.dias_espera), ROTULO_CLASSE[m.classe_espera],
       m.severidade || "nao publicado", m.indice.toFixed(2),
       m.origem.replaceAll("_", " ")].forEach((texto, coluna) => {
        const td = document.createElement("td");
        td.textContent = texto;
        if (coluna === 7) {
          const preenchimento = document.createElement("span");
          preenchimento.className = "barra";
          preenchimento.style.width = m.indice + "%";
          td.appendChild(preenchimento);
        }
        tr.appendChild(td);
      });
      tr.addEventListener("click", () => abrirDetalhe(m));
      tr.addEventListener("keydown", (evento) => {
        if (evento.key === "Enter" || evento.key === " ") {
          evento.preventDefault(); abrirDetalhe(m);
        }
      });
      corpo.appendChild(tr);
    });
    vazio.hidden = linhas.length > 0;
    estado.textContent = linhas.length
      ? "Mostrando " + linhas.length + " itens no filtro, com graficos e tabela na mesma segmentacao."
      : "Nenhum resultado para esse filtro.";
    return linhas;
  }

  function renderizarTempo() {
    const entrada = document.getElementById("data-referencia");
    const alvo = new Date(entrada.value + "T00:00:00Z");
    const publicacao = new Date("2026-12-21T00:00:00Z");
    const dias = Math.round((alvo - publicacao) / 86400000);
    const serie = document.getElementById("serie-tempo");
    serie.textContent = "";
    for (let d = 0; d <= Math.min(Math.max(dias, 0), 69); d += d < 10 ? 1 : 7) {
      const data = new Date(publicacao.getTime() + d * 86400000);
      serie.appendChild(barra(data.toISOString().slice(0, 10).split("-").reverse().join("/"),
        d, Math.max(dias, 1), d + " dias de espera"));
    }
    document.getElementById("comparador-tempo").textContent =
      dias < 0
        ? "Data anterior a publicacao de 21/12/2026: escolha outra data."
        : "Em " + entrada.value.split("-").reverse().join("/") +
          ", os tres nomeados acumulariam " + dias +
          " dias desde a publicacao, se nada mudasse. Depois de 31/12/2026 " +
          "isso e projecao declarada, nao estado confirmado sem nova coleta.";
  }

  [selStatus, selCategoria, selClasse, busca, ordenar, peso].forEach((el) =>
    el.addEventListener("input", renderizar));
  document.getElementById("data-referencia").addEventListener("input", renderizarTempo);
  document.getElementById("exportar-csv").addEventListener("click", () => {
    const linhas = filtrados();
    const cabecalho = ["produto", "categoria", "status", "dias_espera", "classe",
      "severidade", "indice", "origem"];
    const csv = [cabecalho.join(";")].concat(linhas.map((m) =>
      [m.produto, m.categoria, m.status, m.dias_espera, m.classe_espera,
       m.severidade || "nao_publicado", m.indice.toFixed(2), m.origem]
        .map(csvSeguro).join(";"))).join("\n");
    const url = URL.createObjectURL(new Blob([csv], { type: "text/csv;charset=utf-8" }));
    const link = document.createElement("a");
    link.href = url;
    link.download = "mcp-sem-correcao-recorte.csv";
    link.click();
    URL.revokeObjectURL(url);
  });
  document.getElementById("copiar-resumo").addEventListener("click", async () => {
    const linhas = filtrados();
    const texto = "MCP sem correcao: 3 de 6 produtos sem versao corrigida na " +
      "coleta de 31/12/2026, dez dias apos a publicacao da NVD em 21/12/2026. " +
      "Filtro atual com " + linhas.length + " itens. Severidade, vetor e " +
      "versao corrigida nao publicados no recorte.";
    try {
      await navigator.clipboard.writeText(texto);
      estado.textContent = "Resumo copiado.";
    } catch {
      estado.textContent = texto;
    }
  });
  estado.className = "";
  estado.removeAttribute("aria-busy");
  renderizar();
  renderizarTempo();
}

document.addEventListener("DOMContentLoaded", iniciar);
