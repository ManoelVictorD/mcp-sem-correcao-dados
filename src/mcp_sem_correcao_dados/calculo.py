"""Regras de calculo da espera por correcao em produtos MCP.

Dor: em 21/12/2026 a NVD publicou CVEs de seis produtos MCP e
agentes, tres sem versao corrigida na coleta: Continue CLI,
cli-mcp-server e mcp-python-interpreter (analise de 24/12/2026).
Severidade, vetor e versao corrigida nao publicados no recorte ficam
None, nunca inventados. O indice de exposicao e premissa declarada
para ordenar cenarios, nao medida de risco real.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date

SEVERIDADES: dict[str, float] = {"baixa": 1.0, "media": 2.0, "alta": 3.0, "critica": 4.0}
STATUS = frozenset({"sem_correcao", "com_correcao", "nao_publicado"})
PUBLICACAO = date(2026, 12, 21)
COLETA = date(2026, 12, 31)


@dataclass(frozen=True)
class Pesos:
    espera: float = 55.0
    severidade: float = 30.0
    sem_correcao: float = 15.0

    def validar(self) -> None:
        for nome, valor in vars(self).items():
            if not math.isfinite(valor) or valor < 0:
                raise ValueError(f"peso {nome} invalido: {valor!r}")
        if sum(vars(self).values()) <= 0:
            raise ValueError("a soma dos pesos precisa ser positiva")


def dias_sem_correcao(publicacao: date = PUBLICACAO, coleta: date = COLETA) -> int:
    dias = (coleta - publicacao).days
    if dias < 0:
        raise ValueError("coleta antes da publicacao")
    return dias


def indice_exposicao(
    *,
    dias_espera: int,
    dias_referencia: int,
    severidade: str | None,
    sem_correcao: bool,
    pesos: Pesos | None = None,
) -> float:
    pesos = pesos or Pesos()
    pesos.validar()
    if severidade is not None and severidade not in SEVERIDADES:
        raise ValueError(f"severidade desconhecida: {severidade!r}")
    if dias_espera < 0 or dias_referencia < max(dias_espera, 1):
        raise ValueError("dias_espera fora do intervalo da referencia")
    bruto = (
        pesos.espera * (dias_espera / dias_referencia)
        + pesos.severidade * ((SEVERIDADES[severidade] / 4.0) if severidade else 0.0)
        + pesos.sem_correcao * (1.0 if sem_correcao else 0.0)
    )
    return round(100.0 * bruto / sum(vars(pesos).values()), 2)


def classe_espera(dias: int) -> str:
    if dias < 0:
        raise ValueError(f"dias invalido: {dias!r}")
    if dias >= 30:
        return "longa"
    if dias >= 14:
        return "duas_semanas"
    if dias >= 7:
        return "uma_semana"
    return "recente"


def faixa_exposicao(indice: float) -> str:
    if not math.isfinite(indice) or indice < 0 or indice > 100:
        raise ValueError(f"indice fora de 0 a 100: {indice!r}")
    if indice >= 75:
        return "intensa"
    if indice >= 55:
        return "elevada"
    if indice >= 35:
        return "moderada"
    return "baixa"


def variacao_percentual(anterior: float, atual: float) -> float:
    if anterior <= 0 or atual < 0 or not math.isfinite(anterior + atual):
        raise ValueError("totais invalidos para variacao")
    return round(100.0 * (atual - anterior) / anterior, 2)


def participacao(parte: float, total: float) -> float:
    if total <= 0 or parte < 0 or parte > total:
        raise ValueError("participacao invalida")
    return round(100.0 * parte / total, 2)
