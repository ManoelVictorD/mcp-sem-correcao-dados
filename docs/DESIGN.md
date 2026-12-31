# Design: MCP Sem Correcao em Dados

## Identidade

Fila de correcao em papel quente #f3efe4, tinta #221c14, vermelho de carimbo #7a2e1d, ambar #b7791f e verde #315c46, Georgia nos titulos e Verdana no texto, quatro abas com narrativa e serie de espera. Arsenal aplicado: bruin-data/dac, dashboard como codigo versionado gerado por pipeline em build.py; spiculedata/saiku, analise multidimensional com segmentacoes cruzando KPIs, ranking, distribuicao e tabela em docs/app.js; Zipstack/unstract, extracao com proveniencia em data/raw/recortes.csv com fonte, data e status por linha.

## Referências de direção

Power BI profissional como regua de completude, sem copia generica: abas, KPIs com contexto, segmentacoes, drill-down, serie, comparativos, ranking, distribuicao, tabela exportavel, qualidade, frescor, metodologia e fontes.

## Estados da interface

Carregando com aria-busy, vazio com proxima acao, erro com recuperacao, foco visivel, toque de 44px, movimento reduzido e cores forcadas.

## Práticas de UX (ESP)

Jornada da tarefa principal: entrada guiada até o resultado com fonte. Blueprint de serviço: interface local, núcleo puro, saída exportável. Percurso cognitivo: perguntas fechadas, sem campo de dado sensível. Divulgação progressiva: ajuda contextual e detalhe no resultado. Validação por tree testing registrada como hipótese.
