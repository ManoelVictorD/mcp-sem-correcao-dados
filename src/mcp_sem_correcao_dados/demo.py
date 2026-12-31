"""Produtos nomeados do recorte e cenarios sinteticos rotulados.

Real: tres produtos nomeados sem versao corrigida na coleta de
31/12/2026. Sintetico: cenarios de espera para provar distribuicao,
ranking e filtros sem inventar severidade de produto real.
"""

from __future__ import annotations

import random

PRODUTOS_NOMEADOS = (
    {"codigo": "continue-cli", "produto": "Continue CLI", "categoria": "agente",
     "status": "sem_correcao", "severidade": None, "vetor": None,
     "versao_corrigida": None, "dias_espera": 10, "origem": "recorte_publicado"},
    {"codigo": "cli-mcp-server", "produto": "cli-mcp-server", "categoria": "servidor_mcp",
     "status": "sem_correcao", "severidade": None, "vetor": None,
     "versao_corrigida": None, "dias_espera": 10, "origem": "recorte_publicado"},
    {"codigo": "mcp-python-interpreter", "produto": "mcp-python-interpreter",
     "categoria": "servidor_mcp", "status": "sem_correcao", "severidade": None,
     "vetor": None, "versao_corrigida": None, "dias_espera": 10,
     "origem": "recorte_publicado"},
)
CATEGORIAS_DEMO = ("servidor_mcp", "agente", "cliente_mcp")
SEVERIDADES_DEMO = ("baixa", "media", "media", "alta", "alta", "critica")
DIAS_DEMO = (1, 3, 7, 10, 10, 14, 21, 30, 45)


def gerar_cenarios_demo(semente: int, quantidade: int = 36) -> list[dict]:
    if quantidade <= 0 or quantidade > 5000:
        raise ValueError("quantidade de demonstracao fora do intervalo seguro")
    rng = random.Random(semente)  # noqa: S311 - cenario sintetico deterministico
    linhas: list[dict] = []
    for i in range(1, quantidade + 1):
        sem = rng.random() < 0.5
        linhas.append(
            {
                "codigo": f"CENARIO-{i:03d}",
                "produto": f"Cenario demonstrativo {i:03d}",
                "categoria": CATEGORIAS_DEMO[(i - 1) % len(CATEGORIAS_DEMO)],
                "status": "sem_correcao" if sem else "com_correcao",
                "severidade": SEVERIDADES_DEMO[rng.randrange(len(SEVERIDADES_DEMO))],
                "vetor": None,
                "versao_corrigida": None if sem else "declarada_no_cenario",
                "dias_espera": DIAS_DEMO[rng.randrange(len(DIAS_DEMO))],
                "dados_faltantes": 1,
                "origem": "demonstracao_sintetica",
            }
        )
    return linhas
