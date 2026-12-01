import os
import shutil
import tempfile
import unittest

import logger
from database import RankingDatabase
from difficulty import obter_dificuldade, listar_dificuldades, calcular_pontuacao
from map_system import MapSystem
from game_engine import GameEngine, STATE_MAP, STATE_COMBAT
from classes.protagonista import Protagonista
from classes.carta import Carta
from classes.inimigo import BossDevorador, inimigo_from_dict
from potions import criar_pocao_dano, criar_pocao_sanidade
from relics import AmuletoDoAbismo, AmpulhetaDaLoucura
from save_system import (
    salvar_partida,
    carregar_partida,
    listar_slots_save,
    tem_save_partida,
    deletar_save_partida,
    serializar_protagonista,
    deserializar_protagonista,
)


class TestT2Requirements(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.log_path = os.path.join(self.temp_dir, "test_error.log")
        self.db_path = os.path.join(self.temp_dir, "test_ranking.db")
        self.saves_dir = os.path.join(self.temp_dir, "saves")
        logger.reconfigurar_arquivo_log(self.log_path)

    def tearDown(self):
        logger.reconfigurar_arquivo_log(logger.ARQUIVO_LOG_PADRAO)
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_logger_writes_to_error_log(self):
        logger.registrar_info("teste", "Inicialização de teste.")
        logger.registrar_aviso("teste", "Asset ausente simulado.")
        logger.registrar_erro("teste", "Erro simulado de execução.")

        with open(self.log_path, "r", encoding="utf-8") as f:
            conteudo = f.read()

        self.assertIn("[INFO]", conteudo)
        self.assertIn("[WARNING]", conteudo)
        self.assertIn("[ERROR]", conteudo)
        self.assertIn("Asset ausente simulado.", conteudo)

    def test_sqlite_ranking_crud_and_invalid_access_logging(self):
        db = RankingDatabase(db_path=self.db_path)

        ok1 = db.registrar_pontuacao("Felipe", 2450, "Difícil", andar_alcancado=15, vitoria=True, tempo_segundos=180.5)
        ok2 = db.registrar_pontuacao("Ana", 1200, "Fácil", andar_alcancado=9, vitoria=False, tempo_segundos=95.0)
        ok3 = db.registrar_pontuacao("Carlos", 1850, "Médio", andar_alcancado=15, vitoria=True, tempo_segundos=210.0)
        self.assertTrue(ok1 and ok2 and ok3)

        top = db.obter_ranking(limite=10)
        self.assertEqual(len(top), 3)
        self.assertEqual(top[0]["nome_jogador"], "Felipe")
        self.assertEqual(top[0]["dificuldade"], "Difícil")
        self.assertEqual(top[1]["nome_jogador"], "Carlos")

        medios = db.obter_ranking(limite=10, dificuldade="Médio")
        self.assertEqual(len(medios), 1)
        self.assertEqual(medios[0]["nome_jogador"], "Carlos")

        # Tentativas inválidas devem falhar e registrar no log
        self.assertFalse(db.registrar_pontuacao("", 500, "Médio", 5, False))
        self.assertFalse(db.registrar_pontuacao("Teste", -10, "Médio", 5, False))
        self.assertFalse(db.registrar_pontuacao("Teste", 100, "Extrema", 5, False))
        self.assertEqual(db.obter_ranking(limite=-5), [])
        self.assertEqual(db.obter_ranking(limite=5, dificuldade="Invalida"), [])

        with open(self.log_path, "r", encoding="utf-8") as f:
            log_txt = f.read()
        self.assertIn("Tentativa inválida", log_txt)

    def test_difficulty_configs_and_scoring(self):
        difs = listar_dificuldades()
        self.assertEqual(len(difs), 3)
        facil = obter_dificuldade("facil")
        medio = obter_dificuldade("medio")
        dificil = obter_dificuldade("dificil")

        self.assertLess(facil.velocidade_jogo, medio.velocidade_jogo)
        self.assertLess(medio.velocidade_jogo, dificil.velocidade_jogo)
        self.assertIsNone(facil.tempo_limite_turno)
        self.assertGreater(medio.tempo_limite_turno, dificil.tempo_limite_turno)
        self.assertEqual(facil.obter_qtd_inimigos(10, "combate"), 1)
        self.assertEqual(medio.obter_qtd_inimigos(10, "combate"), 2)
        self.assertEqual(dificil.obter_qtd_inimigos(5, "combate"), 2)

        pts_facil = calcular_pontuacao(15, 12, 600, 120, 60, 80, True, 180.0, "facil")
        pts_dificil = calcular_pontuacao(15, 12, 600, 120, 60, 80, True, 180.0, "dificil")
        self.assertEqual(pts_dificil, pts_facil * 2)

    def test_mid_run_save_and_load_across_slots(self):
        p = Protagonista("Felipe")
        p.vida = 52
        p.sanidade = 65
        p.ouro = 180
        p.adicionar_reliquia(AmuletoDoAbismo())
        p.adicionar_reliquia(AmpulhetaDaLoucura())
        p.pocoes[0] = criar_pocao_dano()
        p.pocoes[1] = criar_pocao_sanidade()
        c_up = Carta("Golpe Teste", 1, dano=9, tags=["BURST"])
        c_up.aprimorar()
        p.baralho.append(c_up)

        mapa = MapSystem(seed=77)
        prox = mapa.obter_proximos_nos_validos()[0]
        mapa.avancar_para(prox.node_id)

        boss = BossDevorador()
        boss.vida = 110
        boss.definir_intencao(p)

        estado_save = {
            "nome_jogador": "Felipe",
            "dificuldade_id": "dificil",
            "dificuldade_nome": "Difícil",
            "estado_tela": 2,
            "andar": mapa.no_atual.andar,
            "fase_atual": 1,
            "tempo_decorrido": 124.5,
            "pontuacao": 980,
            "inimigos_derrotados": 4,
            "dano_total_causado": 210,
            "dano_total_recebido": 28,
            "protagonista": serializar_protagonista(p),
            "mapa": mapa.to_dict(),
            "inimigo": boss.to_dict(),
            "fila_inimigos": [],
            "onda_atual": 1,
            "total_ondas": 1,
        }

        self.assertFalse(tem_save_partida(self.saves_dir))
        self.assertTrue(salvar_partida(estado_save, slot=2, pasta_saves=self.saves_dir))
        self.assertTrue(tem_save_partida(self.saves_dir))

        slots = listar_slots_save(self.saves_dir)
        self.assertFalse(slots[0]["ocupado"])
        self.assertTrue(slots[1]["ocupado"])
        self.assertEqual(slots[1]["nome_jogador"], "Felipe")
        self.assertEqual(slots[1]["pontuacao"], 980)

        carregado = carregar_partida(slot=2, pasta_saves=self.saves_dir)
        self.assertIsNotNone(carregado)

        p_rest = deserializar_protagonista(carregado["protagonista"])
        self.assertEqual(p_rest.vida, 52)
        self.assertEqual(p_rest.sanidade, 65)
        self.assertEqual(p_rest.ouro, 180)
        self.assertEqual(len(p_rest.reliquias), 2)
        self.assertEqual(p_rest.pocoes[0].nome, "Poção de Dano")
        self.assertTrue(any(c.nome == "Golpe Teste+" and c.aprimorada for c in p_rest.baralho))

        mapa_rest = MapSystem.from_dict(carregado["mapa"])
        self.assertEqual(mapa_rest.no_atual.node_id, prox.node_id)

        boss_rest = inimigo_from_dict(carregado["inimigo"])
        self.assertEqual(boss_rest.vida, 110)
        self.assertIsNotNone(boss_rest.intencao)

        self.assertTrue(deletar_save_partida(slot=2, pasta_saves=self.saves_dir))
        self.assertFalse(tem_save_partida(self.saves_dir))

    def test_two_phases_and_wave_mechanics(self):
        engine = GameEngine(seed=42, dificuldade="dificil")
        mapa = engine.state.mapa
        self.assertEqual(mapa.obter_fase_atual(), 1)

        # Andar 7 deve ser elite (guardião de fase)
        nos_7 = mapa.obter_nos_andar(7)
        self.assertTrue(any(n.tipo == "elite" for n in nos_7))

        # Simula avanço até andar 8 (Fase 2)
        mapa.no_atual = mapa.obter_nos_andar(8)[0]
        self.assertEqual(mapa.obter_fase_atual(), 2)

        san_antes = engine.state.protagonista.sanidade
        engine.iniciar_combate(dificuldade="normal")
        self.assertEqual(engine.state.fase_atual, 2)
        self.assertEqual(engine.state.total_ondas, 2)
        self.assertEqual(len(engine.state.fila_inimigos), 1)
        self.assertLess(engine.state.protagonista.sanidade, san_antes)

        # Derrotar o primeiro inimigo da onda deve chamar o segundo em vez de sair do combate
        engine.state.inimigo.vida = 1
        engine.state.protagonista.mao = [Carta("Golpe Fatal", 0, dano=50)]
        engine.jogar_carta(0)
        self.assertEqual(engine.state.state, STATE_COMBAT)
        self.assertEqual(engine.state.onda_atual, 2)
        self.assertEqual(engine.state.inimigos_derrotados, 1)


if __name__ == "__main__":
    unittest.main()
