"""Relatorio estatico e dados do dashboard interativo."""

from __future__ import annotations

import html
import json
from pathlib import Path

from .build import RAIZ


def renderizar_relatorio(metricas: dict, raiz: Path = RAIZ) -> Path:
    publicados = metricas["publicados"]
    linhas = "".join(
        "<tr>"
        f"<td>{html.escape(r['descricao'])}</td>"
        f"<td>{html.escape(r['valor'] or 'nao publicado')}</td>"
        f"<td>{html.escape(r['status'])}</td>"
        f"<td>{html.escape(r['fonte'])}, {html.escape(r['data_fonte'])}</td>"
        "</tr>"
        for r in metricas["recortes"]
    )
    nomeados = "".join(
        "<tr>"
        f"<td>{html.escape(m['produto'])}</td><td>{html.escape(m['categoria'])}</td>"
        f"<td>{m['dias_espera']}</td><td>nao publicado</td>"
        f"<td>nao publicado</td><td>sem versao corrigida na coleta</td>"
        "</tr>"
        for m in metricas["nomeados"]
    )
    pagina = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:; base-uri 'none'; form-action 'none'">
<title>MCP Sem Correcao em Dados: relatorio</title>
<style>
body{{font-family:Verdana,Geneva,sans-serif;background:#f3efe4;color:#221c14;margin:0;padding:2rem 1rem}}
main{{max-width:64rem;margin:0 auto}}h1{{color:#7a2e1d;font-size:2.2rem}}
table{{border-collapse:collapse;width:100%;background:#ffffff;margin:1rem 0}}
th,td{{border:1px solid #c9b896;padding:.5rem;text-align:left}}
.aviso{{border-left:.4rem solid #b7791f;padding:.5rem 1rem;background:#ffffff}}
</style>
</head>
<body>
<main>
<h1>Seis produtos, tres sem correcao</h1>
<p>Em 21/12/2026 a NVD publicou CVEs de <strong>{int(publicados['produtos_total'])} produtos</strong>
MCP e agentes. Na coleta de 31/12/2026, dez dias depois,
<strong>{int(publicados['produtos_sem_correcao'])} seguiam sem versao corrigida</strong>:
Continue CLI, cli-mcp-server e mcp-python-interpreter. Isso e
{str(metricas['derivados']['participacao_sem_correcao_pct']).replace('.', ',')}% do recorte.</p>
<p class="aviso">Severidade, vetor e versao corrigida nao foram publicados
no recorte coletado: aparecem como nao publicado, nunca inventados.
Cenarios sinteticos rotulados no dashboard provam distribuicao e ranking.</p>
<h2>Produtos nomeados sem correcao</h2>
<table><thead><tr><th>Produto</th><th>Categoria</th><th>Dias ate a coleta</th>
<th>Severidade</th><th>Vetor</th><th>Versao corrigida</th></tr></thead>
<tbody>{nomeados}</tbody></table>
<h2>Recortes declarados</h2>
<table><thead><tr><th>Recorte</th><th>Valor</th><th>Status</th><th>Fonte e data</th></tr></thead>
<tbody>{linhas}</tbody></table>
<p>Recorte valido ate {html.escape(metricas['validade_ate'])}. Pipeline
reproduzivel com DuckDB e Polars conferindo os mesmos agregados.</p>
</main>
</body>
</html>
"""
    destino = raiz / "report" / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(pagina, encoding="utf-8")
    return destino


def renderizar_dados_painel(metricas: dict, ranking: list[dict], raiz: Path = RAIZ) -> Path:
    dados = {
        "publicados": metricas["publicados"],
        "derivados": metricas["derivados"],
        "recortes": metricas["recortes"],
        "validade_ate": metricas["validade_ate"],
        "nomeados": metricas["nomeados"],
        "ranking_demo": ranking,
        "demonstracao": metricas["demonstracao"],
    }
    destino = raiz / "docs" / "data.js"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(
        "window.DADOS_MCP = "
        + json.dumps(dados, ensure_ascii=False, sort_keys=True)
        + ";\n",
        encoding="utf-8",
    )
    return destino
