import argparse
import sys
import time

from game_engine import GameEngine, STATE_BLESSING, STATE_MAP, STATE_COMBAT, STATE_REWARD, STATE_CAMPFIRE, STATE_SHOP, STATE_EVENT, STATE_VICTORY, STATE_GAME_OVER
from ai_combat_brain import AICombatBrain
from ai_macro_brain import AIMacroBrain
from synergy_engine import identificar_arquetipos_dominantes


def executar_uma_run(combat_brain, macro_brain, seed=None, max_turnos_combate=40, dificuldade="medio"):
    """Executa uma run completa do Floor 0 até a vitória ou derrota."""
    engine = GameEngine(seed=seed, dificuldade=dificuldade)
    turnos_totais = 0

    while engine.state.state not in [STATE_VICTORY, STATE_GAME_OVER]:
        st = engine.state.state

        # Floor 0: Bênção
        if st == STATE_BLESSING:
            bencao_id = macro_brain.escolher_bencao(engine.state.protagonista)
            engine.escolher_bencao(bencao_id)

        # Mapa: Escolha de Nó
        elif st == STATE_MAP:
            proximo_id = macro_brain.escolher_proximo_no(engine.state.mapa, engine.state.protagonista)
            if proximo_id:
                engine.escolher_no_mapa(proximo_id)
            else:
                break

        # Combate
        elif st == STATE_COMBAT:
            turnos_combate = 0
            acoes_este_turno = 0
            max_acoes_por_turno = 20
            while engine.state.state == STATE_COMBAT and turnos_combate < max_turnos_combate:
                acoes_este_turno += 1
                if acoes_este_turno > max_acoes_por_turno:
                    engine.encerrar_turno_jogador()
                    turnos_combate += 1
                    turnos_totais += 1
                    acoes_este_turno = 0
                    continue

                acao, param = combat_brain.decidir_acao(engine)

                if acao == "pocao":
                    engine.usar_pocao(param)
                elif acao == "reroll":
                    engine.usar_reroll()
                elif acao == "jogar_carta":
                    sucesso = engine.jogar_carta(param)
                    if not sucesso:
                        # Se falhou em jogar a carta, encerra o turno para evitar loop infinito
                        engine.encerrar_turno_jogador()
                        turnos_combate += 1
                        turnos_totais += 1
                        acoes_este_turno = 0
                elif acao == "encerrar":
                    engine.encerrar_turno_jogador()
                    turnos_combate += 1
                    turnos_totais += 1
                    acoes_este_turno = 0

            if turnos_combate >= max_turnos_combate and engine.state.state == STATE_COMBAT:
                # Timeout de combate
                engine.state.state = STATE_GAME_OVER

        # Recompensa de Cartas
        elif st == STATE_REWARD:
            escolha = macro_brain.escolher_recompensa_carta(
                engine.state.recompensas_cartas,
                engine.state.protagonista.baralho
            )
            engine.escolher_recompensa_carta(escolha)

        # Fogueira
        elif st == STATE_CAMPFIRE:
            acao, carta_idx = macro_brain.escolher_fogueira(engine.state.protagonista)
            engine.escolher_fogueira(acao, carta_idx)

        # Loja
        elif st == STATE_SHOP:
            macro_brain.gerenciar_loja(engine)

        # Evento
        elif st == STATE_EVENT:
            if engine.state.evento_atual:
                opcao_idx = macro_brain.escolher_opcao_evento(
                    engine.state.evento_atual, engine.state.protagonista
                )
                engine.escolher_opcao_evento(opcao_idx)
            else:
                if engine.state.mapa.no_atual:
                    engine.state.mapa.no_atual.feito = True
                engine.state.state = STATE_MAP


    venceu = (engine.state.state == STATE_VICTORY)
    andar_alcancado = engine.state.mapa.no_atual.andar if engine.state.mapa.no_atual else 0

    return {
        "venceu": venceu,
        "andar_alcancado": andar_alcancado,
        "dano_causado": engine.state.dano_total_causado,
        "dano_recebido": engine.state.dano_total_recebido,
        "combates_vencidos": engine.state.combates_vencidos,
        "rerolls_usados": engine.state.rerolls_usados_total,
        "deck_size": len(engine.state.protagonista.baralho),
        "hp_final": engine.state.protagonista.vida,
        "ouro_final": engine.state.protagonista.ouro,
        "arquetipos": identificar_arquetipos_dominantes(engine.state.protagonista.baralho)
    }


if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def main():
    parser = argparse.ArgumentParser(description="TheDarkestHorizon - Benchmark Headless da IA")
    parser.add_argument("--runs", type=int, default=100, help="Número de runs completas a simular (padrão: 100)")
    parser.add_argument("--mode", type=str, default="heuristica", choices=["heuristica", "mcts"], help="Modo da IA de combate")
    parser.add_argument("--sims", type=int, default=500, help="Simulações MCTS por turno (se ativo)")
    parser.add_argument("--seed", type=int, default=42, help="Seed inicial para reprodutibilidade")
    parser.add_argument("--difficulty", type=str, default="medio", choices=["facil", "medio", "dificil"], help="Dificuldade da simulação")
    args = parser.parse_args()

    print(f"\n========================================================")
    print(f"[BENCHMARK] INICIANDO BENCHMARK HEADLESS (SEM PYGAME)")
    print(f"Total de Runs: {args.runs} | Modo IA: {args.mode.upper()} | Dificuldade: {args.difficulty.upper()}")
    print(f"========================================================\n")

    combat_brain = AICombatBrain(modo=args.mode, mcts_simulacoes=args.sims)
    macro_brain = AIMacroBrain()

    vitorias = 0
    andares_totais = 0
    dano_causado_total = 0
    dano_recebido_total = 0
    rerolls_totais = 0

    inicio_tempo = time.time()

    for i in range(args.runs):
        seed_run = args.seed + i
        res = executar_uma_run(combat_brain, macro_brain, seed=seed_run, dificuldade=args.difficulty)

        if res["venceu"]:
            vitorias += 1

        andares_totais += res["andar_alcancado"]
        dano_causado_total += res["dano_causado"]
        dano_recebido_total += res["dano_recebido"]
        rerolls_totais += res["rerolls_usados"]

        if (i + 1) % max(1, args.runs // 5) == 0 or (i + 1) == args.runs:
            pct = ((i + 1) / args.runs) * 100
            taxa_atual = (vitorias / (i + 1)) * 100
            andar_medio = andares_totais / (i + 1)
            print(f"Progresso: {i+1}/{args.runs} ({pct:.0f}%) | Vitórias: {vitorias} ({taxa_atual:.1f}%) | Andar Médio: {andar_medio:.1f}")

    tempo_decorrido = time.time() - inicio_tempo

    win_rate = (vitorias / args.runs) * 100
    andar_medio = andares_totais / args.runs
    dano_medio_causado = dano_causado_total / args.runs
    dano_medio_recebido = dano_recebido_total / args.runs
    rerolls_medio = rerolls_totais / args.runs
    runs_por_seg = args.runs / max(0.001, tempo_decorrido)

    print(f"\n========================================================")
    print(f"[RESULTADOS] RESULTADOS FINAIS DO BENCHMARK")
    print(f"========================================================")
    print(f"Total de Runs:           {args.runs}")
    print(f"Tempo Total:             {tempo_decorrido:.2f}s ({runs_por_seg:.1f} runs/seg)")
    print(f"Vitórias (Boss 15):      {vitorias}")
    print(f"Taxa de Vitória:         {win_rate:.2f}%")
    print(f"Andar Médio Alcançado:   {andar_medio:.2f} / 15")
    print(f"Dano Médio Causado:      {dano_medio_causado:.1f}")
    print(f"Dano Médio Recebido:     {dano_medio_recebido:.1f}")
    print(f"Média de Rerolls Usados: {rerolls_medio:.1f}")
    print(f"========================================================\n")


if __name__ == "__main__":
    main()
