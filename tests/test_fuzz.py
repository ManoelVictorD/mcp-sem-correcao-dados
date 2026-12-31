import random

import pytest

from mcp_sem_correcao_dados.calculo import faixa_exposicao, indice_exposicao


def test_fuzz_indice_sempre_no_intervalo():
    rng=random.Random(20261226)  # noqa: S311
    for _ in range(4000):
        dias=rng.randint(0,60)
        valor=indice_exposicao(dias_espera=dias,dias_referencia=max(dias,1),severidade=rng.choice([None,"baixa","media","alta","critica"]),sem_correcao=rng.choice([True,False]))
        assert 0<=valor<=100
        assert faixa_exposicao(valor) in {"baixa","moderada","elevada","intensa"}
def test_fuzz_fora_do_dominio_reprova():
    rng=random.Random(7)  # noqa: S311
    for _ in range(200):
        with pytest.raises(ValueError):
            indice_exposicao(dias_espera=rng.randint(61,99),dias_referencia=60,severidade="alta",sem_correcao=True)
