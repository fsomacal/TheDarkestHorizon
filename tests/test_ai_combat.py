import unittest

from game_engine import GameEngine, STATE_COMBAT
from ai_combat_brain import AICombatBrain
from classes.carta import Carta
from classes.inimigo import Cultista, GuardiaoElite
from potions import criar_pocao_sangue, criar_pocao_escudo


class TestAICombat(unittest.TestCase):
    def test_ai_triggers_reroll_on_bad_hand(self):
        """Garante que a IA aciona o Reroll quando a mão inicial for ineficiente contra ataque pesado."""
        engine = GameEngine(seed=42)
        engine.iniciar_combate(dificuldade="normal")

        p = engine.state.protagonista
        inimigo = engine.state.inimigo

        # Força ataque pesado do inimigo
        inimigo.intencao = {
            "tipo": "ataque",
            "valor": 25,
            "nome": "Golpe Massivo"
        }

        # Força mão do jogador sem defesas suficientes
        p.mao = [
            Carta("Golpe Fraco", 1, dano=2),
            Carta("Golpe Fraco", 1, dano=2),
            Carta("Golpe Fraco", 1, dano=2)
        ]
        p.rerolls_disponiveis = 1

        brain = AICombatBrain()
        self.assertTrue(brain.deve_usar_reroll(p, inimigo))

        acao, param = brain.decidir_acao(engine)
        self.assertEqual(acao, "reroll")

    def test_ai_prioritizes_block_when_lethal(self):
        """Garante que com dano letal iminente a IA prioriza bloqueio (w_block = 10.0)."""
        engine = GameEngine(seed=42)
        engine.iniciar_combate(dificuldade="normal")

        p = engine.state.protagonista
        inimigo = engine.state.inimigo

        # Inimigo com ataque que mataria o jogador
        p.vida = 10
        p.bloqueio = 0
        inimigo.intencao = {
            "tipo": "ataque",
            "valor": 15,
            "nome": "Golpe Letal"
        }

        carta_ataque = Carta("Ataque", 1, dano=8)
        carta_defesa = Carta("Defesa Grande", 1, bloqueio=12)

        p.mao = [carta_ataque, carta_defesa]
        p.energia = 1
        p.rerolls_disponiveis = 0

        brain = AICombatBrain()
        w_block, w_damage, _ = brain.obter_pesos_dinamicos(p, inimigo)
        self.assertEqual(w_block, 10.0)
        self.assertEqual(w_damage, 0.5)

        acao, idx = brain.decidir_acao(engine)
        self.assertEqual(acao, "jogar_carta")
        self.assertEqual(p.mao[idx], carta_defesa)

    def test_ai_prioritizes_damage_when_enemy_buffs(self):
        """Garante que quando o inimigo não ataca (buff/debuff), a IA foca em dano (w_block = 0.0)."""
        engine = GameEngine(seed=42)
        engine.iniciar_combate(dificuldade="normal")

        p = engine.state.protagonista
        inimigo = engine.state.inimigo

        # Inimigo preparando ritual (sem dano neste turno)
        inimigo.intencao = {
            "tipo": "buff",
            "buff": "forca",
            "valor": 3,
            "nome": "Ritual Sombrio"
        }

        carta_ataque = Carta("Golpe Brutal", 1, dano=10)
        carta_defesa = Carta("Defesa Simples", 1, bloqueio=6)

        p.mao = [carta_defesa, carta_ataque]
        p.energia = 1
        p.rerolls_disponiveis = 0

        brain = AICombatBrain()
        w_block, w_damage, _ = brain.obter_pesos_dinamicos(p, inimigo)
        self.assertEqual(w_block, 0.0)
        self.assertEqual(w_damage, 2.0)

        acao, idx = brain.decidir_acao(engine)
        self.assertEqual(acao, "jogar_carta")
        self.assertEqual(p.mao[idx], carta_ataque)

    def test_ai_uses_potion_on_critical_hp(self):
        """Garante que a IA consome poção de cura se o HP estiver abaixo de 30%."""
        engine = GameEngine(seed=42)
        engine.iniciar_combate(dificuldade="normal")

        p = engine.state.protagonista
        p.vida = 15  # < 30% de 80
        p.pocoes[0] = criar_pocao_sangue()

        brain = AICombatBrain()
        acao, param = brain.decidir_acao(engine)

        self.assertEqual(acao, "pocao")
        self.assertEqual(param, 0)


if __name__ == "__main__":
    unittest.main()
