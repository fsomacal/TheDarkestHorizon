import os
import unittest
import tempfile
import shutil

from classes.protagonista import Protagonista
from classes.carta import Carta
from relics import Reliquia
import run_history


class TestRunHistory(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.orig_file = run_history.ARQUIVO_HISTORICO
        run_history.ARQUIVO_HISTORICO = os.path.join(self.temp_dir, "test_run_history.json")

    def tearDown(self):
        run_history.ARQUIVO_HISTORICO = self.orig_file
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_empty_history(self):
        dados = run_history.carregar_historico()
        self.assertEqual(dados["runs"], [])
        self.assertEqual(dados["stats"]["runs_totais"], 0)
        self.assertEqual(dados["stats"]["vitorias"], 0)

    def test_record_victory_run(self):
        p = Protagonista("Herói Teste")
        p.vida = 45
        p.sanidade = 80
        p.ouro = 150
        p.baralho = [Carta("Golpe Básico", 1, dano=6), Carta("Defesa Básica", 1, bloqueio=5)]
        p.reliquias = [Reliquia("talon_vampirico", "Tálon Vampírico", "Cura ao derrotar inimigo.")]

        nova_run = run_history.registrar_fim_de_run(
            vitoria=True,
            andar_alcancado=15,
            protagonista=p,
            dano_causado=720,
            dano_recebido=65
        )

        self.assertTrue(nova_run["vitoria"])
        self.assertEqual(nova_run["andar"], 15)
        self.assertEqual(nova_run["hp_final"], 45)
        self.assertEqual(nova_run["ouro_final"], 150)
        self.assertEqual(len(nova_run["cartas"]), 2)
        self.assertIn("Tálon Vampírico", nova_run["reliquias"])

        dados = run_history.carregar_historico()
        stats = dados["stats"]
        self.assertEqual(stats["runs_totais"], 1)
        self.assertEqual(stats["vitorias"], 1)
        self.assertEqual(stats["andar_maximo"], 15)
        self.assertEqual(stats["maior_dano"], 720)
        self.assertIn("Tálon Vampírico", stats["reliquias_descobertas"])

    def test_record_defeat_run(self):
        p = Protagonista("Herói Derrotado")
        p.vida = 0
        p.sanidade = 15
        p.ouro = 40

        run_history.registrar_fim_de_run(
            vitoria=False,
            andar_alcancado=8,
            protagonista=p,
            dano_causado=310,
            dano_recebido=95
        )

        dados = run_history.carregar_historico()
        stats = dados["stats"]
        self.assertEqual(stats["runs_totais"], 1)
        self.assertEqual(stats["vitorias"], 0)
        self.assertEqual(stats["andar_maximo"], 8)
        self.assertEqual(stats["maior_dano"], 310)


if __name__ == "__main__":
    unittest.main()
