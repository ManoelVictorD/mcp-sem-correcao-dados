# Dicionário de dados: MCP Sem Correcao em Dados

| Campo | Significado |
|---|---|
| `produtos_total` | Seis produtos MCP e agentes com CVEs publicados pela NVD em 21/12/2026 |
| `produtos_sem_correcao` | Tres produtos sem versao corrigida na coleta de 31/12/2026 |
| `dias_espera` | Dias da publicacao ate a coleta, derivado de datas com fonte |
| `severidade` | Nao publicada no recorte, null, nunca inventada |
| `indice_exposicao` | Premissa declarada de ordenacao, nao medida de risco real |
| `origem` | recorte_publicado ou demonstracao_sintetica rotulada |

## Contrato e camada semântica (ESP)

Contrato de dados: opções fechadas validadas na entrada e na importação. Camada semântica: resultado deriva das regras declaradas, nunca de texto livre. Variação lenta tipo 2: regra nova entra com fonte e data novas. Fato sem fato: conferência sem achado continua registrada.
