import pytest
from map_system import MapSystem


def test_map_15_floors_exist():
    """Garante que o mapa procedural gera todos os 15 andares (0 a 15)."""
    mapa = MapSystem(seed=123)
    for andar in range(16):
        nos = mapa.obter_nos_andar(andar)
        assert len(nos) > 0, f"Andar {andar} não possui nenhum nó!"


def test_no_orphan_nodes():
    """Garante que não existem nós órfãos e que todos os nós têm conexões adiante."""
    mapa = MapSystem(seed=456)
    # Todos os andares de 0 a 14 devem ter conexões para o próximo andar
    for andar in range(15):
        nos = mapa.obter_nos_andar(andar)
        for no in nos:
            assert len(no.conexoes) > 0, f"Nó {no.node_id} no andar {andar} não tem conexões de saída!"
            # Todas as conexões devem apontar para nós válidos no andar seguinte
            for cid in no.conexoes:
                assert cid in mapa.nos, f"Conexão inválida {cid} em {no.node_id}"
                assert mapa.nos[cid].andar == andar + 1, f"Conexão {cid} não está no andar seguinte!"


def test_boss_is_final_destination():
    """Garante que o Floor 15 é o Boss e que todos os nós do Floor 14 conectam nele."""
    mapa = MapSystem(seed=789)
    nos_15 = mapa.obter_nos_andar(15)
    assert len(nos_15) == 1
    assert nos_15[0].tipo == "boss"
    assert nos_15[0].dificuldade == "boss"

    for no_14 in mapa.obter_nos_andar(14):
        assert nos_15[0].node_id in no_14.conexoes


def test_map_navigation_forward():
    """Testa avanço passo a passo no mapa."""
    mapa = MapSystem(seed=101)
    assert mapa.no_atual.andar == 0

    proximos = mapa.obter_proximos_nos_validos()
    assert len(proximos) > 0

    escolhido = proximos[0]
    sucesso = mapa.avancar_para(escolhido.node_id)
    assert sucesso is True
    assert mapa.no_atual.node_id == escolhido.node_id
    assert mapa.no_atual.andar == 1
