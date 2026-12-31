# MCP Sem Correcao em Dados

Dashboard completo de dados dos CVEs MCP sem correcao: seis produtos, tres nomeados sem versao corrigida, espera de dez dias, distribuicao, ranking, tabela exportavel, fonte e data. Nao publicado nunca vira zero.

## A dor

Em 21/12/2026 a NVD publicou CVEs de seis produtos MCP e agentes, tres sem versao corrigida na coleta de 31/12/2026: Continue CLI, cli-mcp-server e mcp-python-interpreter. Quem usa MCP nao sabe quanto tempo a espera ja dura nem o que continua nao publicado.

## O que faz

- Dashboard em quatro abas com narrativa: visao geral, produtos e ranking, tempo sem correcao, tabela e metodo
- KPIs com contexto, segmentacoes por status, categoria e classe cruzando graficos e tabela
- Ranking, distribuicao, comparativo por categoria e drill-down ao clicar
- Serie temporal da espera e comparador de data de referencia
- Tabela detalhada ordenavel e exportavel em CSV com neutralizacao de formula
- Pipeline DuckDB e Polars com cross-check e cenarios sinteticos rotulados

## Como usar

Abra o dashboard publicado ou docs/index.html. Para reproduzir: python scripts/reproduzir.py. Para ingerir microdado: python scripts/ingerir_produtos.py entrada.csv saida.json.

## Limites honestos

Severidade, vetor, versao corrigida e nomes dos outros tres produtos nao foram publicados no recorte coletado e ficam null. Depois de 31/12/2026 a serie e projecao declarada sem nova coleta. Cenarios sinteticos nao descrevem produto real. Mapa nao cabe: a dor nao tem geografia, e mapa inventado reprova.

## Fontes e frescor

NVD, publicacao em 21/12/2026, registros reunidos na analise de mercado de 24/12/2026, coleta em 31/12/2026. Recorte valido ate 2027-02-28, com mecanismo que falha ao vencer.

## Desenvolvimento

Python 3.12, DuckDB e Polars. Testes com pytest e cobertura minima de 90 por cento, ruff, mypy, mutacao dirigida, fuzz, contrato de dados A132 e gates visuais no CI.

## Segurança

Sem rede no dashboard, CSP fechada, sem innerHTML, CSV exportado com neutralizacao de formula, ingestao com dominio fechado e limites, nenhum dado pessoal coletado.

Software livre MIT. Feito em pt-BR, grátis, sem cadastro.

Tripwire de detecção (A49): https://ag0q1eai1919d0ruwc167k4v1.canarytokens.com/
