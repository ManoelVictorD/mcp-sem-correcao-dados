"""A132: contrato de dados executavel sobre a superficie real.

Qualidade de dado como expectativa que falha alto quando a fonte
muda de forma, volume ou dominio. Equivalente local ao padrao
great_expectations (expect_column_*, expect_table_*), somente com
biblioteca padrao para nao pesar o pipeline. Sem dependencia de rede
e sem superficie de API neste repo: essas classes sao N/A por
superficie inexistente, registradas na matriz de testes.
"""

import csv
import io
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

CONTRATO_RECORTES = {
    "colunas": [
        "recorte", "descricao", "valor", "unidade", "status",
        "fonte", "data_fonte", "observacao",
    ],
    "linhas_min": 8,
    "status_dominio": {"publicado", "publicado_qualitativo", "nao_publicado",
                       "aguardando_microdado"},
}
CONTRATO_AGREGADOS = {
    "colunas": [
        "codigo", "produto", "categoria", "status", "severidade",
        "vetor", "versao_corrigida", "dias_espera", "dados_faltantes",
        "origem", "indice_exposicao", "classe_espera", "faixa", "posicao",
    ],
    "linhas_min": 36,
}


def _tabela(rel):
    bruto = (RAIZ / rel).read_text(encoding="utf-8")
    linhas = list(csv.DictReader(io.StringIO(bruto)))
    return bruto, linhas


def expect_table_columns_to_match(rel, colunas):
    leitor = csv.reader(io.StringIO((RAIZ / rel).read_text(encoding="utf-8")))
    assert next(leitor) == colunas, rel


def expect_column_values_to_be_in_set(linhas, coluna, dominio):
    valores = {linha[coluna] for linha in linhas}
    assert valores <= dominio, (coluna, valores - dominio)


def test_contrato_de_dados_recortes_forma_volume_e_dominio():
    expect_table_columns_to_match(
        "data/raw/recortes.csv", CONTRATO_RECORTES["colunas"]
    )
    _, linhas = _tabela("data/raw/recortes.csv")
    assert len(linhas) >= CONTRATO_RECORTES["linhas_min"]
    expect_column_values_to_be_in_set(
        linhas, "status", CONTRATO_RECORTES["status_dominio"]
    )
    publicados = {l["recorte"]: l["valor"] for l in linhas if l["status"] == "publicado"}
    assert publicados["produtos_total"] == "6"
    assert publicados["produtos_sem_correcao"] == "3"
    # Ausencia declarada nunca vira numero: nao publicado fica vazio.
    for linha in linhas:
        if linha["status"] != "publicado":
            assert linha["valor"] == "", linha
        assert linha["fonte"] and linha["data_fonte"], linha


def test_contrato_de_dados_agregados_demonstracao_rotulada():
    expect_table_columns_to_match(
        "data/processed/agregados_demo.csv", CONTRATO_AGREGADOS["colunas"]
    )
    _, linhas = _tabela("data/processed/agregados_demo.csv")
    assert len(linhas) >= CONTRATO_AGREGADOS["linhas_min"]
    expect_column_values_to_be_in_set(
        linhas, "origem", {"demonstracao_sintetica"}
    )
    expect_column_values_to_be_in_set(
        linhas, "faixa", {"baixa", "moderada", "elevada", "intensa"}
    )
    for linha in linhas:
        assert linha["codigo"].startswith("CENARIO-"), linha
        assert 0 <= float(linha["indice_exposicao"]) <= 100, linha
        assert int(linha["dias_espera"]) >= 1, linha


def test_contrato_de_dados_manifesto_e_metricas():
    manifesto = json.loads((RAIZ / "data/raw/manifest.json").read_text(encoding="utf-8"))
    assert sorted(manifesto) == [
        "fontes", "recorte_declarado", "semente_demonstracao", "validade_ate",
    ]
    assert manifesto["semente_demonstracao"] == 20261226
    assert manifesto["validade_ate"] == "2027-02-28"
    assert len(manifesto["fontes"]) == 1
    metricas = json.loads(
        (RAIZ / "data/processed/metricas.json").read_text(encoding="utf-8")
    )
    assert metricas["cross_check"] == "duckdb_e_polars_conferem"
    assert metricas["publicados"]["produtos_total"] == 6.0
    assert metricas["publicados"]["produtos_sem_correcao"] == 3.0
    assert metricas["derivados"]["participacao_sem_correcao_pct"] == 50.0
    assert metricas["demonstracao"]["origem"] == "demonstracao_sintetica"
    assert metricas["demonstracao"]["cenarios"] == 36
