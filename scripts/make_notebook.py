#!/usr/bin/env python3
"""Gera o notebook reproduzível com saídas calculadas do pipeline."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mcp_sem_correcao_dados.build import construir

if __name__ == "__main__":
    raiz = Path(__file__).resolve().parents[1]
    metricas = construir(raiz)
    pub = metricas["publicados"]
    celulas = [
        {"cell_type": "markdown", "metadata": {}, "source": [
            "# MCP Sem Correcao em Dados\n",
            "Seis produtos MCP e agentes com CVEs publicados pela NVD em "
            "21/12/2026, tres sem versao corrigida na coleta de 31/12/2026: "
            "Continue CLI, cli-mcp-server e mcp-python-interpreter. "
            "Severidade, vetor e versao corrigida nao publicados ficam null."]},
        {"cell_type": "code", "metadata": {}, "execution_count": 1,
         "source": ["from mcp_sem_correcao_dados.build import construir\n", "\n",
                    "metricas = construir()\n", "metricas['publicados']"],
         "outputs": [{"output_type": "execute_result", "execution_count": 1,
                      "metadata": {}, "data": {"text/plain": [repr(pub)]}}]},
        {"cell_type": "markdown", "metadata": {}, "source": [
            "O ranking de exposicao usa cenarios sinteticos rotulados "
            "(semente declarada no manifesto) sem inventar severidade de "
            "produto real. A ingestao real fica em "
            "src/mcp_sem_correcao_dados/ingestao.py, testada com fixture."]},
        {"cell_type": "code", "metadata": {}, "execution_count": 2,
         "source": ["metricas['demonstracao']['por_categoria']"],
         "outputs": [{"output_type": "execute_result", "execution_count": 2,
                      "metadata": {}, "data": {
                          "text/plain": [repr(metricas["demonstracao"]["por_categoria"])]}}]},
    ]
    notebook = {"cells": celulas, "metadata": {"kernelspec": {
        "display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"}},
        "nbformat": 4, "nbformat_minor": 5}
    destino = raiz / "notebooks" / "mcp-sem-correcao-dados.ipynb"
    destino.write_text(json.dumps(notebook, ensure_ascii=False, indent=1) + "\n",
                       encoding="utf-8")
    print(destino)
