import sys
import pytest

from run_headless import executar_uma_run
from ai_combat_brain import AICombatBrain
from ai_macro_brain import AIMacroBrain


def test_headless_execution_without_pygame():
    """Garante que a execução completa da engine e da IA roda sem importar o Pygame."""
    assert "pygame" not in sys.modules, "Pygame não deveria estar importado no modo headless!"

    combat_brain = AICombatBrain(modo="heuristica")
    macro_brain = AIMacroBrain()

    resultado = executar_uma_run(combat_brain, macro_brain, seed=123)

    assert "venceu" in resultado
    assert "andar_alcancado" in resultado
    assert resultado["andar_alcancado"] >= 1
    assert resultado["dano_causado"] > 0
    assert "pygame" not in sys.modules


def test_multiple_runs_statistical_stability():
    """Testa múltiplas simulações sucessivas garantindo estabilidade e ausência de travamentos."""
    combat_brain = AICombatBrain(modo="heuristica")
    macro_brain = AIMacroBrain()

    for i in range(5):
        resultado = executar_uma_run(combat_brain, macro_brain, seed=1000 + i)
        assert resultado["andar_alcancado"] >= 1
