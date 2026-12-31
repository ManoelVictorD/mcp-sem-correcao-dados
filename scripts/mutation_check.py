#!/usr/bin/env python3
"""Mutacao dirigida: cada mutante precisa mudar o resultado esperado."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from mcp_sem_correcao_dados.calculo import (  # noqa: E402
    Pesos,
    classe_espera,
    faixa_exposicao,
    indice_exposicao,
)

BASE = dict(dias_espera=10, dias_referencia=30, severidade="alta", sem_correcao=True)

if __name__ == "__main__":
    original = indice_exposicao(**BASE)
    mutantes = {
        "espera zerada": indice_exposicao(**BASE, pesos=Pesos(espera=0)),
        "severidade zerada": indice_exposicao(**BASE, pesos=Pesos(severidade=0)),
        "severidade trocada": indice_exposicao(**{**BASE, "severidade": "baixa"}),
        "dias trocados": indice_exposicao(**{**BASE, "dias_espera": 30}),
        "correcao declarada": indice_exposicao(**{**BASE, "sem_correcao": False}),
    }
    mortos = sum(1 for valor in mutantes.values() if valor != original)
    assert faixa_exposicao(75) == "intensa" and faixa_exposicao(74.99) == "elevada"
    assert classe_espera(30) == "longa" and classe_espera(10) == "uma_semana"
    print(f"mutacao dirigida: {mortos}/{len(mutantes)} mortos")
    if mortos != len(mutantes):
        raise SystemExit("mutante sobrevivente: teste fraco")
