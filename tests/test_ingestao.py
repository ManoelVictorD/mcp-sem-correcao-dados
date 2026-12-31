import pytest

from mcp_sem_correcao_dados.demo import PRODUTOS_NOMEADOS, gerar_cenarios_demo
from mcp_sem_correcao_dados.ingestao import ler_produtos, ranquear

CAB="codigo,produto,categoria,status,severidade,dias_espera\n"
LINHA="continue-cli,Continue CLI,agente,sem_correcao,,10\n"
LINHA2="outro,Outro MCP,servidor_mcp,com_correcao,alta,3\n"
def _arquivo(tmp_path,conteudo):
    p=tmp_path/"produtos.csv";p.write_text(conteudo,encoding="utf-8");return p
def test_ler_e_ranquear(tmp_path):
    produtos=ler_produtos(_arquivo(tmp_path,CAB+LINHA+LINHA2))
    assert len(produtos)==2
    assert produtos[0]["severidade"] is None and produtos[0]["dados_faltantes"]==3
    ranking=ranquear(produtos)
    assert ranking[0]["posicao"]==1 and ranking[0]["classe_espera"] in {"uma_semana","recente"}
def test_ponto_e_virgula(tmp_path):
    conteudo=CAB.replace(",",";")+"x;Produto X;agente;sem_correcao;media;14\n"
    assert ler_produtos(_arquivo(tmp_path,conteudo))[0]["dias_espera"]==14
@pytest.mark.parametrize("linha",["x,Produto,agente,inventado,alta,3\n","x,Produto,agente,sem_correcao,apocalipse,3\n","x,Produto,agente,sem_correcao,alta,-1\n","x,Produto,agente,sem_correcao,alta,abc\n","=formula,Produto,agente,sem_correcao,alta,3\n"])
def test_invalidas(tmp_path,linha):
    with pytest.raises(ValueError): ler_produtos(_arquivo(tmp_path,CAB+linha))
def test_coluna_ausente_e_duplicado(tmp_path):
    with pytest.raises(ValueError): ler_produtos(_arquivo(tmp_path,"codigo,produto\nx,X\n"))
    with pytest.raises(ValueError): ler_produtos(_arquivo(tmp_path,CAB+LINHA+LINHA))
def test_demo_deterministica_e_rotulada():
    a=gerar_cenarios_demo(20261226);b=gerar_cenarios_demo(20261226)
    assert a==b and len(a)==36
    assert all(x["origem"]=="demonstracao_sintetica" for x in a)
    with pytest.raises(ValueError): gerar_cenarios_demo(1,0)
    ranking=ranquear(a)
    assert ranking[0]["indice_exposicao"]>=ranking[-1]["indice_exposicao"]
def test_nomeados_reais_sem_inventar():
    assert [p["produto"] for p in PRODUTOS_NOMEADOS]==["Continue CLI","cli-mcp-server","mcp-python-interpreter"]
    assert all(p["severidade"] is None and p["versao_corrigida"] is None for p in PRODUTOS_NOMEADOS)
def test_ranquear_vazio():
    with pytest.raises(ValueError): ranquear([])
