from datetime import date

import pytest

from mcp_sem_correcao_dados.calculo import (
    Pesos,
    classe_espera,
    dias_sem_correcao,
    faixa_exposicao,
    indice_exposicao,
    participacao,
    variacao_percentual,
)

BASE=dict(dias_espera=30,dias_referencia=30,severidade="critica",sem_correcao=True)
def test_indice_maximo_e_cem(): assert indice_exposicao(**BASE)==100.0
def test_recente_baixa():
    assert indice_exposicao(**{**BASE,"dias_espera":1,"severidade":"baixa","sem_correcao":False})<35
def test_severidade_crescente():
    v=[indice_exposicao(**{**BASE,"severidade":s}) for s in ("baixa","media","alta","critica")]
    assert v==sorted(v) and len(set(v))==4
def test_mais_dias_aumenta(): assert indice_exposicao(**BASE)>indice_exposicao(**{**BASE,"dias_espera":10})
def test_ausencia_nao_inventada():
    assert indice_exposicao(**{**BASE,"severidade":None})<indice_exposicao(**BASE)
def test_peso_muda(): assert indice_exposicao(**{**BASE,"dias_espera":10},pesos=Pesos(espera=0))!=indice_exposicao(**{**BASE,"dias_espera":10})
@pytest.mark.parametrize("m",[{"severidade":"apocalipse"},{"dias_espera":-1},{"dias_espera":31}])
def test_invalidas(m):
    with pytest.raises(ValueError): indice_exposicao(**{**BASE,**m})
def test_pesos_invalidos():
    with pytest.raises(ValueError): indice_exposicao(**BASE,pesos=Pesos(espera=-1))
    with pytest.raises(ValueError): indice_exposicao(**BASE,pesos=Pesos(0,0,0))
@pytest.mark.parametrize("v,e",[(100,"intensa"),(75,"intensa"),(74.99,"elevada"),(55,"elevada"),(54.9,"moderada"),(35,"moderada"),(34.9,"baixa"),(0,"baixa")])
def test_faixas(v,e): assert faixa_exposicao(v)==e
def test_faixa_fora():
    with pytest.raises(ValueError): faixa_exposicao(101)
@pytest.mark.parametrize("d,e",[(0,"recente"),(6,"recente"),(7,"uma_semana"),(13,"uma_semana"),(14,"duas_semanas"),(29,"duas_semanas"),(30,"longa")])
def test_classes(d,e): assert classe_espera(d)==e
def test_classe_invalida():
    with pytest.raises(ValueError): classe_espera(-1)
def test_dias_e_participacao():
    assert dias_sem_correcao()==10
    assert dias_sem_correcao(date(2026,12,21),date(2026,12,21))==0
    with pytest.raises(ValueError): dias_sem_correcao(date(2026,12,22),date(2026,12,21))
    assert participacao(3,6)==50.0
    with pytest.raises(ValueError): participacao(7,6)
def test_variacao():
    assert variacao_percentual(6,3)==-50.0
    with pytest.raises(ValueError): variacao_percentual(0,1)
