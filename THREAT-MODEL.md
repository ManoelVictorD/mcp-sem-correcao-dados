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
