import json
from pathlib import Path

from mcp_sem_correcao_dados.demo import gerar_cenarios_demo
from mcp_sem_correcao_dados.ingestao import ranquear
from mcp_sem_correcao_dados.report import renderizar_dados_painel, renderizar_relatorio

RAIZ=Path(__file__).resolve().parents[1]
def test_renderizar(tmp_path):
    metricas=json.loads((RAIZ/"data"/"processed"/"metricas.json").read_text())
    relatorio=renderizar_relatorio(metricas,tmp_path)
    texto=relatorio.read_text(encoding="utf-8")
    assert "Continue CLI" in texto and "nao publicado" in texto and "<script" not in texto
    ranking=ranquear(gerar_cenarios_demo(20261226))
    dados=renderizar_dados_painel(metricas,ranking,tmp_path)
    assert dados.read_text(encoding="utf-8").startswith("window.DADOS_MCP = ")
