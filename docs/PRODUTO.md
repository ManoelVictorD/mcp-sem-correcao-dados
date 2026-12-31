# Produto: MCP Sem Correcao em Dados

Dashboard completo de dados dos CVEs MCP sem correcao: seis produtos, tres nomeados sem versao corrigida, espera de dez dias, distribuicao, ranking, tabela exportavel, fonte e data. Nao publicado nunca vira zero.

## Dor validada

Em 21/12/2026 a NVD publicou CVEs de seis produtos MCP e agentes, tres sem versao corrigida na coleta de 31/12/2026: Continue CLI, cli-mcp-server e mcp-python-interpreter. Quem usa MCP nao sabe quanto tempo a espera ja dura nem o que continua nao publicado.

## Entrega

- Dashboard em quatro abas com narrativa: visao geral, produtos e ranking, tempo sem correcao, tabela e metodo
- KPIs com contexto, segmentacoes por status, categoria e classe cruzando graficos e tabela
- Ranking, distribuicao, comparativo por categoria e drill-down ao clicar
- Serie temporal da espera e comparador de data de referencia
- Tabela detalhada ordenavel e exportavel em CSV com neutralizacao de formula
- Pipeline DuckDB e Polars com cross-check e cenarios sinteticos rotulados

## Limites

Severidade, vetor, versao corrigida e nomes dos outros tres produtos nao foram publicados no recorte coletado e ficam null. Depois de 31/12/2026 a serie e projecao declarada sem nova coleta. Cenarios sinteticos nao descrevem produto real. Mapa nao cabe: a dor nao tem geografia, e mapa inventado reprova.

## Critérios de aceite

- Tres nomeados reais com severidade nao publicado
- DuckDB e Polars conferem os agregados
- Filtros cruzam KPIs, graficos e tabela
- Tabela exportavel e drill-down funcionais

## Práticas de produto (ESP-01 a ESP-06)

Árvore de oportunidade: resolver a dor declarada sem coletar dado desnecessário. Classes de Kano: Obrigatória (resultado correto com fonte), Unidimensional (mais conferência, mais confiança), Atrativa (texto e exportação prontos), Indiferente (tema), Reversa (pedir dado sensível, que nunca entra). CD3: atrasar custa a dor repetida. Pré-mortem: se falhar, foi por fonte vencida sem aviso. Hipótese registrada sem amostra: quem confere antes decide melhor.
