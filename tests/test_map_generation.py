import unittest
from map_system import MapSystem


class TestMapGeneration(unittest.TestCase):
    def test_map_15_floors_exist(self):
        """Garante que o mapa procedural gera todos os 15 andares (0 a 15)."""
        mapa = MapSystem(seed=123)
        for andar in range(16):
            nos = mapa.obter_nos_andar(andar)
            self.assertGreater(len(nos), 0, f"Andar {andar} não possui nenhum nó!")

    def test_no_orphan_nodes(self):
        """Garante que não existem nós órfãos e que todos os nós têm conexões adiante."""
        mapa = MapSystem(seed=456)
        # Todos os andares de 0 a 14 devem ter conexões para o próximo andar
        for andar in range(15):
            nos = mapa.obter_nos_andar(andar)
            for no in nos:
                self.assertGreater(len(no.conexoes), 0, f"Nó {no.node_id} no andar {andar} não tem conexões de saída!")
                # Todas as conexões devem apontar para nós válidos no andar seguinte
                for cid in no.conexoes:
                    self.assertIn(cid, mapa.nos, f"Conexão inválida {cid} em {no.node_id}")
                    self.assertEqual(mapa.nos[cid].andar, andar + 1, f"Conexão {cid} não está no andar seguinte!")

    def test_boss_is_final_destination(self):
        """Garante que o Floor 15 é o Boss e que todos os nós do Floor 14 conectam nele."""
        mapa = MapSystem(seed=789)
        nos_15 = mapa.obter_nos_andar(15)
        self.assertEqual(len(nos_15), 1)
        self.assertEqual(nos_15[0].tipo, "boss")
        self.assertEqual(nos_15[0].dificuldade, "boss")

        for no_14 in mapa.obter_nos_andar(14):
            self.assertIn(nos_15[0].node_id in no_14.conexoes, [True])

    def test_map_navigation_forward(self):
        """Testa avanço passo a passo no mapa."""
        mapa = MapSystem(seed=101)
        self.assertEqual(mapa.no_atual.andar, 0)

        proximos = mapa.obter_proximos_nos_validos()
        self.assertGreater(len(proximos), 0)

        escolhido = proximos[0]
        sucesso = mapa.avancar_para(escolhido.node_id)
        self.assertTrue(sucesso)
        self.assertEqual(mapa.no_atual.node_id, escolhido.node_id)
        self.assertEqual(mapa.no_atual.andar, 1)


if __name__ == "__main__":
    unittest.main()
