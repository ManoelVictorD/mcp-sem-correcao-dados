"""Pipeline: valida, calcula em DuckDB e Polars e confere."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import duckdb
import polars as pl

from .calculo import participacao
from .demo import PRODUTOS_NOMEADOS, gerar_cenarios_demo
from .ingestao import ranquear
from .validate import validar_manifesto, validar_recortes

RAIZ = Path(__file__).resolve().parents[2]


def _agregados_polars(ranking: list[dict]) -> dict:
    quadro = pl.DataFrame(ranking)
    por_categoria = (
        quadro.group_by("categoria")
        .agg(
            pl.len().alias("cenarios"),
            pl.col("dias_espera").sum().alias("dias_espera_total"),
            pl.col("indice_exposicao").mean().round(2).alias("indice_medio"),
            (pl.col("status") == "sem_correcao").sum().alias("sem_correcao"),
        )
        .sort("categoria")
    )
    por_classe = (
        quadro.group_by("classe_espera")
        .agg(pl.len().alias("cenarios"), pl.col("dias_espera").sum().alias("dias_espera"))
        .sort("classe_espera")
    )
    por_status = (
        quadro.group_by("status").agg(pl.len().alias("cenarios")).sort("status")
    )
    return {
        "por_categoria": por_categoria.to_dicts(),
        "por_classe": por_classe.to_dicts(),
        "por_status": por_status.to_dicts(),
        "dias_espera_total": int(quadro["dias_espera"].sum()),
        "cenarios_sem_correcao": int((quadro["status"] == "sem_correcao").sum()),
    }


def _agregados_duckdb(ranking: list[dict], caminho_banco: Path) -> dict:
    conexao = duckdb.connect(str(caminho_banco))
    try:
        conexao.execute("DROP TABLE IF EXISTS cenarios_demo")
        conexao.execute(
            "CREATE TABLE cenarios_demo (codigo VARCHAR, produto VARCHAR,"
            " categoria VARCHAR, status VARCHAR, severidade VARCHAR,"
            " dias_espera INTEGER, indice_exposicao DOUBLE,"
            " classe_espera VARCHAR, faixa VARCHAR, posicao INTEGER)"
        )
        conexao.executemany(
            "INSERT INTO cenarios_demo VALUES (?,?,?,?,?,?,?,?,?,?)",
            [
                (
                    m["codigo"], m["produto"], m["categoria"], m["status"],
                    m["severidade"], m["dias_espera"], m["indice_exposicao"],
                    m["classe_espera"], m["faixa"], m["posicao"],
                )
                for m in ranking
            ],
        )
        por_categoria = conexao.execute(
            "SELECT categoria, count(*), sum(dias_espera),"
            " round(avg(indice_exposicao), 2),"
            " sum(CASE WHEN status = 'sem_correcao' THEN 1 ELSE 0 END)"
            " FROM cenarios_demo GROUP BY categoria ORDER BY categoria"
        ).fetchall()
        por_classe = conexao.execute(
            "SELECT classe_espera, count(*), sum(dias_espera)"
            " FROM cenarios_demo GROUP BY classe_espera ORDER BY classe_espera"
        ).fetchall()
        por_status = conexao.execute(
            "SELECT status, count(*) FROM cenarios_demo GROUP BY status ORDER BY status"
        ).fetchall()
        total = conexao.execute(
            "SELECT sum(dias_espera),"
            " sum(CASE WHEN status = 'sem_correcao' THEN 1 ELSE 0 END)"
            " FROM cenarios_demo"
        ).fetchone() or (0, 0)
    finally:
        conexao.close()
    return {
        "por_categoria": [
            {
                "categoria": cat, "cenarios": int(n),
                "dias_espera_total": int(dias), "indice_medio": float(indice),
                "sem_correcao": int(sem),
            }
            for cat, n, dias, indice, sem in por_categoria
        ],
        "por_classe": [
            {"classe_espera": classe, "cenarios": int(n), "dias_espera": int(dias)}
            for classe, n, dias in por_classe
        ],
        "por_status": [
            {"status": status, "cenarios": int(n)} for status, n in por_status
        ],
        "dias_espera_total": int(total[0]),
        "cenarios_sem_correcao": int(total[1]),
    }


def construir(raiz: Path = RAIZ) -> dict:
    recortes = validar_recortes(raiz / "data" / "raw" / "recortes.csv")
    manifesto = validar_manifesto(raiz / "data" / "raw" / "manifest.json")
    ranking = ranquear(gerar_cenarios_demo(manifesto["semente_demonstracao"]))
    nomeados = ranquear([dict(p, dados_faltantes=3) for p in PRODUTOS_NOMEADOS])
    processado = raiz / "data" / "processed"
    processado.mkdir(parents=True, exist_ok=True)
    via_polars = _agregados_polars(ranking)
    via_duckdb = _agregados_duckdb(ranking, processado / "mcp-sem-correcao.duckdb")
    medias_ok = all(
        abs(a["indice_medio"] - b["indice_medio"]) <= 0.011
        for a, b in zip(via_polars["por_categoria"], via_duckdb["por_categoria"], strict=True)
    )
    sem_media = [{k: v for k, v in linha.items() if k != "indice_medio"}
                 for linha in via_polars["por_categoria"]]
    sem_media_duck = [{k: v for k, v in linha.items() if k != "indice_medio"}
                      for linha in via_duckdb["por_categoria"]]
    if (
        not medias_ok
        or sem_media != sem_media_duck
        or via_polars["por_classe"] != via_duckdb["por_classe"]
        or via_polars["por_status"] != via_duckdb["por_status"]
        or via_polars["dias_espera_total"] != via_duckdb["dias_espera_total"]
        or via_polars["cenarios_sem_correcao"] != via_duckdb["cenarios_sem_correcao"]
    ):
        raise RuntimeError("DuckDB e Polars divergiram nos agregados")
    publicados = {
        linha["recorte"]: float(linha["valor"])
        for linha in recortes if linha["status"] == "publicado"
    }
    derivados = {
        "participacao_sem_correcao_pct": participacao(
            publicados["produtos_sem_correcao"], publicados["produtos_total"]
        ),
        "nota": "Tres de seis produtos sem versao corrigida na coleta de "
        "31/12/2026, dez dias apos a publicacao de 21/12/2026. Severidade, "
        "vetor e versao corrigida nao publicados no recorte ficam null.",
    }
    metricas = {
        "fontes": manifesto["fontes"],
        "recorte_declarado": manifesto["recorte_declarado"],
        "validade_ate": manifesto["validade_ate"],
        "publicados": publicados,
        "derivados": derivados,
        "recortes": recortes,
        "nomeados": nomeados,
        "demonstracao": {
            "origem": "demonstracao_sintetica",
            "semente": manifesto["semente_demonstracao"],
            "cenarios": len(ranking),
            "dias_espera_total": via_polars["dias_espera_total"],
            "cenarios_sem_correcao": via_polars["cenarios_sem_correcao"],
            "por_categoria": via_polars["por_categoria"],
            "por_classe": via_polars["por_classe"],
            "por_status": via_polars["por_status"],
            "topo_ranking": ranking[:10],
        },
        "cross_check": "duckdb_e_polars_conferem",
    }
    (processado / "metricas.json").write_text(
        json.dumps(metricas, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    campos = list(ranking[0].keys())
    with (processado / "agregados_demo.csv").open("w", newline="", encoding="utf-8") as arq:
        escritor = csv.DictWriter(arq, fieldnames=campos, lineterminator="\n")
        escritor.writeheader()
        escritor.writerows(ranking)
    pl.DataFrame(ranking).write_parquet(processado / "agregados_demo.parquet")
    return metricas
