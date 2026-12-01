import unittest
import sys

if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
if hasattr(sys.stderr, "reconfigure"):
    try:
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

from game_engine import GameEngine, STATE_COMBAT, STATE_SHOP, STATE_EVENT, STATE_CAMPFIRE, STATE_MAP
from classes.protagonista import Protagonista
from classes.inimigo import Cultista
from classes.carta import Carta
from potions import criar_pocao_sanidade, criar_pocao_sangue
from relics import (
    AmuletoDoAbismo, IdoloSemRosto, AmpulhetaDaLoucura,
    FrascoDeNevoa, TalonVampirico, SinoDaAgonia, CrisolDePoder,
    sortear_reliquia, obter_catalogo_reliquias
)
from events import sortear_evento, criar_evento_altar_esquecido


class TestRelicsEventsShop(unittest.TestCase):

    # ==========================================================
    # TESTES DE RELÍQUIAS
    # ==========================================================

    def test_amuleto_do_abismo_start_combat_block(self):
        """Testa se o Amuleto do Abismo concede 6 de bloqueio no início do combate."""
        p = Protagonista("Herói")
        amuleto = AmuletoDoAbismo()
        p.adicionar_reliquia(amuleto)

        self.assertEqual(p.bloqueio, 0)
        p.ao_iniciar_combate(Cultista())
        self.assertEqual(p.bloqueio, 6)

    def test_idolo_sem_rosto_strength_on_insanity(self):
        """Testa se o Ídolo Sem Rosto concede +2 de Força se Sanidade <= 50."""
        p = Protagonista("Herói")
        idolo = IdoloSemRosto()
        p.adicionar_reliquia(idolo)

        # Sanidade alta (100) -> Não deve ativar
        p.ao_iniciar_combate(Cultista())
        self.assertEqual(p.forca, 0)

        # Sanidade baixa (40) -> Deve conceder +2 Força
        p.sanidade = 40
        p.ao_iniciar_combate(Cultista())
        self.assertEqual(p.forca, 2)

    def test_frasco_de_nevoa_damage_reduction(self):
        """Testa se o Frasco de Névoa reduz o primeiro dano recebido em 50%."""
        p = Protagonista("Herói")
        frasco = FrascoDeNevoa()
        p.adicionar_reliquia(frasco)

        p.ao_iniciar_combate(Cultista())
        vida_inicial = p.vida

        # Primeiro dano de 20 deve ser reduzido para 10
        p.receber_dano(20)
        self.assertEqual(p.vida, vida_inicial - 10)

        # Segundo dano não deve mais ser reduzido
        p.receber_dano(20)
        self.assertEqual(p.vida, vida_inicial - 30)

    def test_talon_vampirico_heal_on_victory(self):
        """Testa se o Tálon Vampírico cura 5 HP ao vencer o combate."""
        p = Protagonista("Herói")
        talon = TalonVampirico()
        p.adicionar_reliquia(talon)

        p.vida = 50
        p.ao_vencer_combate()
        self.assertEqual(p.vida, 55)

    def test_sino_da_agonia_energy_and_sanity_max(self):
        """Testa o Sino da Agonia: +1 Energia Máxima e -15 Sanidade Máxima permanente."""
        p = Protagonista("Herói")
        energia_antiga = p.energia_maxima
        san_max_antiga = p.sanidade_max

        sino = SinoDaAgonia()
        p.adicionar_reliquia(sino)

        self.assertEqual(p.energia_maxima, energia_antiga + 1)
        self.assertEqual(p.sanidade_max, san_max_antiga - 15)

    def test_crisol_de_poder_ritual_block(self):
        """Testa se o Crisol de Poder concede 4 de bloqueio ao usar carta de ritual."""
        p = Protagonista("Herói")
        crisol = CrisolDePoder()
        p.adicionar_reliquia(crisol)

        carta_ritual = Carta("Ritual", 1, dano=10, ritual=True)
        carta_normal = Carta("Golpe", 1, dano=6)
        p.mao = [carta_ritual, carta_normal]

        inimigo = Cultista()
        p.jogar_carta(carta_normal, inimigo)
        self.assertEqual(p.bloqueio, 0)

        p.jogar_carta(carta_ritual, inimigo)
        self.assertEqual(p.bloqueio, 4)

    # ==========================================================
    # TESTES DE POÇÕES (SANIDADE)
    # ==========================================================

    def test_pocao_sanidade_restores_sanity(self):
        """Testa se o Elixir da Clareza recupera 30 de Sanidade."""
        p = Protagonista("Herói")
        p.sanidade = 30
        pocao = criar_pocao_sanidade()
        p.adicionar_pocao(pocao)

        sucesso = p.usar_pocao(0)
        self.assertTrue(sucesso)
        self.assertEqual(p.sanidade, 60)
        self.assertIsNone(p.pocoes[0])

    # ==========================================================
    # TESTES DE FOGUEIRA (MEDITAÇÃO)
    # ==========================================================

    def test_campfire_meditation_restores_sanity(self):
        """Testa ação de meditar na fogueira para restaurar 30 de sanidade."""
        engine = GameEngine(seed=42)
        engine.state.state = STATE_CAMPFIRE
        engine.state.protagonista.sanidade = 40

        sucesso = engine.escolher_fogueira(acao="meditar")
        self.assertTrue(sucesso)
        self.assertEqual(engine.state.protagonista.sanidade, 70)
        self.assertEqual(engine.state.state, STATE_MAP)

    # ==========================================================
    # TESTES DA LOJA
    # ==========================================================

    def test_shop_purchases_and_card_removal(self):
        """Testa compra de cartas, poções, relíquias e remoção escalonada na loja."""
        engine = GameEngine(seed=42)
        engine.iniciar_loja()
        self.assertEqual(engine.state.state, STATE_SHOP)

        p = engine.state.protagonista
        p.ouro = 500

        # Compra carta
        qtd_cartas_antes = len(engine.state.loja_cartas)
        item_carta = engine.state.loja_cartas[0]
        preco_carta = item_carta["preco"]
        sucesso_carta = engine.comprar_carta_loja(0)
        self.assertTrue(sucesso_carta)
        self.assertEqual(len(engine.state.loja_cartas), qtd_cartas_antes - 1)
        self.assertEqual(p.ouro, 500 - preco_carta)

        # Compra poção
        ouro_atual = p.ouro
        item_pocao = engine.state.loja_pocoes[0]
        sucesso_pocao = engine.comprar_pocao_loja(0)
        self.assertTrue(sucesso_pocao)
        self.assertEqual(p.ouro, ouro_atual - item_pocao["preco"])

        # Compra relíquia se disponível
        if engine.state.loja_reliquias:
            ouro_atual = p.ouro
            item_r = engine.state.loja_reliquias[0]
            sucesso_r = engine.comprar_reliquia_loja(0)
            self.assertTrue(sucesso_r)
            ouro_esperado = ouro_atual - item_r["preco"]
            if getattr(item_r.get("reliquia"), "id_reliquia", "") == "bolsa_de_ouro_antiga":
                ouro_esperado += 80
            self.assertEqual(p.ouro, ouro_esperado)

        # Remoção de carta e escalonamento de custo (+25)
        ouro_atual = p.ouro
        custo_remocao = engine.state.custo_remocao_carta
        deck_size_antes = len(p.baralho)
        sucesso_remocao = engine.remover_carta_loja(0)
        self.assertTrue(sucesso_remocao)
        self.assertEqual(len(p.baralho), deck_size_antes - 1)
        self.assertEqual(p.ouro, ouro_atual - custo_remocao)
        self.assertEqual(engine.state.custo_remocao_carta, custo_remocao + 25)

        # Sair da loja
        sucesso_sair = engine.sair_loja()
        self.assertTrue(sucesso_sair)
        self.assertEqual(engine.state.state, STATE_MAP)

    # ==========================================================
    # TESTES DE EVENTOS
    # ==========================================================

    def test_narrative_event_flow(self):
        """Testa geração de evento e resolução de escolha."""
        engine = GameEngine(seed=42)
        engine.iniciar_evento()
        self.assertEqual(engine.state.state, STATE_EVENT)
        self.assertIsNotNone(engine.state.evento_atual)

        evento = engine.state.evento_atual
        self.assertGreater(len(evento.opcoes), 0)

        # Escolhe a última opção (normalmente segura/ignorar)
        sucesso = engine.escolher_opcao_evento(len(evento.opcoes) - 1)
        self.assertTrue(sucesso)
        self.assertNotEqual(engine.state.ultimo_resultado_evento, "")
        self.assertEqual(engine.state.state, STATE_MAP)


if __name__ == "__main__":
    unittest.main()
