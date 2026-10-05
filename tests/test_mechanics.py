import sys
import unittest

if sys.stdout and hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
if sys.stderr and hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from classes.protagonista import Protagonista
from classes.carta import Carta
from classes.inimigo import YamabushiElite, LoboAncestralElite, Rastejante
from game_engine import GameEngine, STATE_CAMPFIRE, STATE_MAP, STATE_COMBAT
from cartas_pool import carregar_todas_as_cartas


class TestMechanics(unittest.TestCase):
    def test_retain_mechanic(self):
        """Testa se cartas com a propriedade 'retida' permanecem na mão ao fim do turno."""
        p = Protagonista("Herói Teste")
        c_normal = Carta("Golpe Básico", custo_energia=1, dano=6)
        c_retida = Carta("Guarda Vigilante", custo_energia=1, bloqueio=8, retida=True)

        p.mao = [c_normal, c_retida]
        p.finalizar_turno()

        self.assertIn(c_retida, p.mao, "Carta com 'retida' deve permanecer na mão.")
        self.assertIn(c_normal, p.descarte, "Carta normal deve ser enviada para o descarte.")
        self.assertEqual(len(p.mao), 1)

    def test_ethereal_mechanic(self):
        """Testa se cartas etéreas são exauridas para o exílio se não forem jogadas no turno."""
        p = Protagonista("Herói Teste")
        c_normal = Carta("Defesa Básica", custo_energia=1, bloqueio=5)
        c_eterea = Carta("Espectro Fugaz", custo_energia=0, dano=12, ethereal=True)

        p.mao = [c_normal, c_eterea]
        p.finalizar_turno()

        self.assertNotIn(c_eterea, p.mao, "Carta etérea não deve permanecer na mão.")
        self.assertIn(c_eterea, p.exilio, "Carta etérea não jogada deve ir para o exílio.")
        self.assertIn(c_normal, p.descarte, "Carta normal deve ir para o descarte.")

    def test_exiled_cards_recovered_after_combat(self):
        """Garante que cartas no exílio retornem ao baralho ao fim do combate, prevenindo perda definitiva."""
        engine = GameEngine(seed=42)
        p = engine.state.protagonista

        # Simula ritual / carta exaurida no combate
        carta_rara = Carta("Forma Demoníaca", custo_energia=3, ritual=True)
        carta_queimadura = Carta("Queimadura", custo_energia=0, exaustao=True)

        p.baralho.clear()
        p.mao = [carta_rara, carta_queimadura]
        p.jogar_carta(carta_rara, None)
        p.exilio.append(carta_queimadura)

        self.assertIn(carta_rara, p.exilio)
        self.assertIn(carta_queimadura, p.exilio)

        # Finaliza o combate
        engine.finalizar_combate()

        self.assertIn(carta_rara, p.baralho, "Cartas exiladas devem retornar ao baralho pós-combate.")
        self.assertNotIn(carta_queimadura, p.baralho, "Cartas de status transitórias como Queimadura devem ser expurgadas.")
        self.assertEqual(len(p.exilio), 0, "A pilha de exílio deve ser limpa após o combate.")

    def test_enemy_intent_block_execution_timing(self):
        """Garante que o inimigo não ganhe bloqueio na declaração da intenção, apenas ao executá-la."""
        inimigo = YamabushiElite()
        p = Protagonista("Alvo")

        # Força intenção de meditação (ataque + bloqueio)
        inimigo.turno_ia = 2  # turno de Meditação Marcial
        inimigo.bloqueio = 0
        inimigo.definir_intencao(p)

        self.assertEqual(inimigo.bloqueio, 0, "O inimigo NÃO deve ganhar bloqueio ao apenas declarar intenção!")
        self.assertGreater(inimigo.intencao.get("bloqueio", 0), 0, "A intenção deve armazenar o bloqueio futuro.")

        # Executa intenção
        inimigo.executar_intencao(p)
        self.assertGreater(inimigo.bloqueio, 0, "O inimigo deve ganhar o bloqueio quando seu turno é executado.")

    def test_campfire_forge_upgrade(self):
        """Testa o aprimoramento de carta na fogueira via GameEngine."""
        engine = GameEngine(seed=42)
        engine.state.state = STATE_CAMPFIRE
        p = engine.state.protagonista

        carta = p.baralho[0]
        dano_orig = getattr(carta, "dano", 0)
        bloq_orig = getattr(carta, "bloqueio", 0)

        # Escolhe aprimorar
        sucesso = engine.escolher_fogueira("aprimorar", carta_idx=0)
        self.assertTrue(sucesso)
        self.assertTrue(carta.aprimorada)
        self.assertTrue(carta.nome.endswith("+"))
        if dano_orig > 0:
            self.assertGreater(carta.dano, dano_orig)
        if bloq_orig > 0:
            self.assertGreater(carta.bloqueio, bloq_orig)

    def test_campfire_meditation_sanity(self):
        """Testa a recuperação de sanidade na fogueira (+30 Sanidade)."""
        engine = GameEngine(seed=42)
        engine.state.state = STATE_CAMPFIRE
        p = engine.state.protagonista

        p.sanidade = 40
        sucesso = engine.escolher_fogueira("meditar")
        self.assertTrue(sucesso)
        self.assertEqual(p.sanidade, 70)


if __name__ == "__main__":
    unittest.main()
