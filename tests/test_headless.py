import sys
import unittest

from run_headless import executar_uma_run
from ai_combat_brain import AICombatBrain
from ai_macro_brain import AIMacroBrain


class TestHeadless(unittest.TestCase):
    def test_headless_execution_without_pygame(self):
        """Garante que a execução completa da engine e da IA roda sem importar o Pygame."""
        self.assertNotIn("pygame", sys.modules, "Pygame não deveria estar importado no modo headless!")

        combat_brain = AICombatBrain(modo="heuristica")
        macro_brain = AIMacroBrain()

        resultado = executar_uma_run(combat_brain, macro_brain, seed=123)

        self.assertIn("venceu", resultado)
        self.assertIn("andar_alcancado", resultado)
        self.assertGreaterEqual(resultado["andar_alcancado"], 1)
        self.assertGreater(resultado["dano_causado"], 0)
        self.assertNotIn("pygame", sys.modules)

    def test_multiple_runs_statistical_stability(self):
        """Testa múltiplas simulações sucessivas garantindo estabilidade e ausência de travamentos."""
        combat_brain = AICombatBrain(modo="heuristica")
        macro_brain = AIMacroBrain()

        for i in range(5):
            resultado = executar_uma_run(combat_brain, macro_brain, seed=1000 + i)
            self.assertGreaterEqual(resultado["andar_alcancado"], 1)


if __name__ == "__main__":
    unittest.main()
