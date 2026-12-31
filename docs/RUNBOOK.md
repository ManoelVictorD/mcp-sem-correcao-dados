# Runbook

Analise reproduzivel, em DuckDB e Polars, dos CVEs MCP sem versao
corrigida publicados pela NVD em 21/12/2026.

1. Coleta honesta em data/raw/recortes.csv com fonte, data e status.
2. python scripts/reproduzir.py valida, constroi, renderiza relatorio
   e dashboard, com DuckDB e Polars conferindo os agregados.
3. python scripts/check_frescor.py falha alto apos 2027-02-28.
4. Microdado real entra por scripts/ingerir_produtos.py com dominio
   fechado; severidade vazia vira nao publicado.
