# Modelo de ameaças: MCP Sem Correcao em Dados

## Ativos

- Recorte publicado com fonte e data
- Dashboard e relatorio
- Pipeline reproduzivel

## Ameaças consideradas

- Numero inventado onde a fonte nao publicou
- Recorte vencido lido como atual
- Formula injetada no CSV exportado
- Cenario sintetico confundido com produto real

## Tratadas

- Nao publicado declarado e testado
- Frescor com validade e falha alta
- Neutralizacao de formula na exportacao
- Rotulo de origem em toda linha

## Fora de escopo declarado

- Confirmar estado depois da coleta sem nova fonte
- Classificar risco real sem severidade publicada

## Segurança do produto

Sem rede no dashboard, CSP fechada, sem innerHTML, CSV exportado com neutralizacao de formula, ingestao com dominio fechado e limites, nenhum dado pessoal coletado.

Canário de detecção do mantenedor (A49, nunca acessado por nós): https://ag0q1eai1919d0ruwc167k4v1.canarytokens.com/


## Catálogo A57 a A64 aplicado a este pipeline

| Item | Leitura neste produto | Controle com evidência |
|---|---|---|
| A57 cobertura por catálogo autoritativo | A matriz viva é a de cima: número inventado, recorte vencido, fórmula em CSV, cenário sintético como fato | Revisão a cada coleta nova, com contrato de dados em `tests/test_a132_qualidade.py` |
| A58 ASVS por nível de risco | Nível 1 no painel estático e validação forte na ingestão, que é a borda real | Domínio fechado e limites em `src/mcp_sem_correcao_dados/ingestao.py` |
| A59 LLM, agente e MCP | O tema é CVE de servidor MCP sem correção, mas o produto não executa servidor MCP nem modelo: recorte é dado, nunca instrução | Ingestão com esquema fechado e severidade vazia virando não publicado, nunca zero |
| A60 KEV cruzado com inventário | Dependências DuckDB, Polars e PyArrow cruzadas com alertas do repositório | pip-audit, Dependabot e SBOM no CI sobre os requirements com hashes |
| A61 SLSA e proveniência | Dashboard e relatório gerados pelo pipeline no CI, sem artefato manual | `scripts/reproduzir.py` regenera dados, relatório e painel do mesmo núcleo |
| A62 superfícies cloud, K8s, IoT, mobile e desktop | Só painel estático no Pages e pipeline local: sem K8s, IoT ou desktop, mobile é o mesmo HTML | N/A justificado para essas superfícies, sem manifesto nem binário neste repo |
| A63 humano, social, insider e físico | Risco humano é ler espera projetada como coleta nova ou sintético como produto real | Rótulo de origem em toda linha e projeção declarada depois de 31/12/2026 |
| A64 detecção e resposta exercitada | Frescor com falha alta, canário de cópia e runbook de coleta exercitados em 31/12/2026 | `docs/RUNBOOK.md` com coleta, reprodução, diagnóstico, rollback e escalação |

## A65, matriz de testes por camada

Camadas, comandos e estado honesto em
[docs/MATRIZ-TESTES.md](docs/MATRIZ-TESTES.md), do contrato de dados
ao visual em três tamanhos, com N/A só por superfície inexistente.
