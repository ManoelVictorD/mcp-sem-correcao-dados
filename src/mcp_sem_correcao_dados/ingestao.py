"""Ingestao de produtos MCP e ranking de exposicao.

Contrato CSV: codigo, produto, categoria, status, severidade,
dias_espera. Severidade pode vir vazia (nao publicado) e vira None,
nunca inventada. Duplicado e dominio invalido reprovam o arquivo.
"""

from __future__ import annotations

import csv
from pathlib import Path

from .calculo import SEVERIDADES, STATUS, classe_espera, faixa_exposicao, indice_exposicao

COLUNAS_OBRIGATORIAS = ("codigo", "produto", "categoria", "status", "severidade", "dias_espera")
LIMITE_LINHAS = 200_000


def _texto_seguro(valor: str, campo: str, numero: int) -> str:
    texto = valor.strip()
    if (
        not texto
        or len(texto) > 120
        or texto[0] in "=+-@\t\r"
        or any(c in texto for c in "<>\x00")
        or any(ord(c) < 32 for c in texto)
    ):
        raise ValueError(f"linha {numero}: {campo} fora do dominio seguro")
    return texto


def ler_produtos(caminho: Path) -> list[dict]:
    texto = caminho.read_text(encoding="utf-8-sig")
    linhas_brutas = texto.splitlines()
    primeira = linhas_brutas[0] if linhas_brutas else ""
    delimitador = ";" if primeira.count(";") > primeira.count(",") else ","
    linhas = list(csv.DictReader(linhas_brutas, delimiter=delimitador))
    if not linhas:
        raise ValueError("arquivo de produtos vazio")
    if len(linhas) > LIMITE_LINHAS:
        raise ValueError(f"arquivo acima do limite de {LIMITE_LINHAS} linhas")
    cabecalho = set(linhas[0].keys())
    faltantes = [c for c in COLUNAS_OBRIGATORIAS if c not in cabecalho]
    if faltantes:
        raise ValueError(f"colunas obrigatorias ausentes: {', '.join(faltantes)}")
    resultado: list[dict] = []
    vistos: set[str] = set()
    for numero, linha in enumerate(linhas, start=2):
        if any(linha[c] is None for c in COLUNAS_OBRIGATORIAS):
            raise ValueError(f"linha {numero}: campos obrigatorios ausentes")
        codigo = _texto_seguro(linha["codigo"], "codigo", numero)
        if codigo in vistos:
            raise ValueError(f"linha {numero}: produto duplicado {codigo}")
        vistos.add(codigo)
        status = linha["status"].strip().lower()
        if status not in STATUS:
            raise ValueError(f"linha {numero}: status fora do dominio {status!r}")
        severidade_bruta = linha["severidade"].strip().lower()
        severidade = severidade_bruta or None
        if severidade is not None and severidade not in SEVERIDADES:
            raise ValueError(f"linha {numero}: severidade fora do dominio {severidade!r}")
        try:
            dias = int(linha["dias_espera"].strip())
        except ValueError as erro:
            raise ValueError(f"linha {numero}: dias_espera invalido") from erro
        if dias < 0:
            raise ValueError(f"linha {numero}: dias_espera negativo")
        resultado.append(
            {
                "codigo": codigo,
                "produto": _texto_seguro(linha["produto"], "produto", numero),
                "categoria": _texto_seguro(linha["categoria"], "categoria", numero),
                "status": status,
                "severidade": severidade,
                "vetor": None,
                "versao_corrigida": None,
                "dias_espera": dias,
                "dados_faltantes": int(severidade is None) + 2,
                "origem": "microdado_publicado",
            }
        )
    return resultado


def ranquear(produtos: list[dict]) -> list[dict]:
    if not produtos:
        raise ValueError("nada para ranquear")
    referencia = max(max(p["dias_espera"] for p in produtos), 1)
    resultado = []
    for p in produtos:
        indice = indice_exposicao(
            dias_espera=p["dias_espera"],
            dias_referencia=referencia,
            severidade=p.get("severidade"),
            sem_correcao=p["status"] == "sem_correcao",
        )
        resultado.append(
            {
                **p,
                "indice_exposicao": indice,
                "classe_espera": classe_espera(p["dias_espera"]),
                "faixa": faixa_exposicao(indice),
            }
        )
    resultado.sort(key=lambda p: (-p["indice_exposicao"], -p["dias_espera"], p["codigo"]))
    for posicao, item in enumerate(resultado, start=1):
        item["posicao"] = posicao
    return resultado
