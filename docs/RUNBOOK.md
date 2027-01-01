# Caderno de coleta: operação do painel de CVEs MCP sem correção

Três produtos nomeados esperam versão corrigida desde a publicação da
NVD em 21/12/2026: Continue CLI, cli-mcp-server e
mcp-python-interpreter. Este caderno existe para a espera continuar
medida com honestidade, sem severidade inventada e sem projeção
disfarçada de coleta.

## Nova coleta, passo a passo

Registre a fonte em `data/raw/recortes.csv` com data e status de cada
produto, mantendo severidade, vetor e versão corrigida como não
publicados enquanto a fonte não publicar. Microdado novo entra só por
`python scripts/ingerir_produtos.py entrada.csv saida.json`, com
domínio fechado recusando linha fora do esquema. Depois rode
`python scripts/reproduzir.py`: DuckDB e Polars precisam concordar
nos agregados antes de qualquer número chegar ao painel.

## Conferência de saúde do recorte

`python scripts/check_frescor.py` precisa passar dentro da validade
de 2027-02-28. Abra o painel e confira os seis produtos, os três
nomeados sem correção, o ranking de espera e a tabela exportável com
o rótulo de origem em cada linha. Cenário sintético aparece rotulado
como sintético em qualquer filtro: se um filtro fizer o sintético
parecer produto real, pare a publicação e corrija a rotulagem.

## Diagnóstico de divergência

DuckDB e Polars discordando: não escolha o número mais bonito,
compare `data/processed/metricas.json` com a coleta bruta e ache a
linha que mudou de domínio. Exportação CSV abrindo fórmula na
planilha: a neutralização regrediu, rode a suíte de validação e
corrija antes de subir. Painel em branco depois da subida: confira o
console pelo gate visual e o caminho dos arquivos em `docs/`, porque
o Pages publica essa pasta, não a raiz.

## Rollback da coleta

Coleta errada volta inteira: republicar a árvore do último commit bom
como commit novo, regenerar com `scripts/reproduzir.py` e conferir os
agregados dos dois motores antes de declarar pronto. Nunca corrija um
produto só na mão no JSON processado, porque o próximo reproduzir
apaga a correção e o painel passa a mentir em silêncio.

## Escalação e contatos

Mantenedor: Manoel Victor Duarte, pelo repositório
ManoelVictorD/mcp-sem-correcao-dados. Segurança em `SECURITY.md` e
incidente em `INCIDENT-RESPONSE.md`. Recorte vencido sem nova coleta
em 24 horas: o painel declara vencido pelo gate de frescor e nenhum
texto afirma espera atual até a NVD ser reconferida.
