import random
from intent_system import Intent
from game_engine import STATE_COMBAT


class AICombatBrain:
    """Cérebro tático de combate da IA com avaliação de mão, pesos dinâmicos e simulação."""

    def __init__(self, modo="heuristica", mcts_simulacoes=500, profundidade_max=5):
        self.modo = modo
        self.mcts_simulacoes = mcts_simulacoes
        self.profundidade_max = profundidade_max

    # ==========================================================
    # AVALIADOR DE MÃO E REROLL
    # ==========================================================

    def calcular_hand_score(self, protagonista, inimigo) -> float:
        """Calcula a utilidade da mão atual (0.0 a 1.0) em relação à intenção do inimigo."""
        if not protagonista.mao:
            return 0.0

        intencao = getattr(inimigo, "intencao", None) or {}
        tipo_intencao = intencao.get("tipo", "")
        dano_inimigo = inimigo.calcular_dano_causado(intencao.get("valor", 0)) if tipo_intencao == "ataque" else 0

        bloqueio_total_mao = sum(getattr(c, "bloqueio", 0) for c in protagonista.mao)
        dano_total_mao = sum(getattr(c, "dano", 0) for c in protagonista.mao)

        # Caso 1: Inimigo atacando pesado e a mão quase não tem defesa
        if dano_inimigo > 10:
            if bloqueio_total_mao < dano_inimigo * 0.4:
                return 0.20  # Mão fraca defensivamente

        # Caso 2: Inimigo não está atacando (buff/debuff) e a mão é cheia de defesas inúteis
        if tipo_intencao in ["buff", "debuff", "status"]:
            if dano_total_mao <= 4 and bloqueio_total_mao >= 15:
                return 0.15  # Mão desperdiçada com escudos desnecessários

        # Caso 3: Mão com cartas de custo alto que não podem ser jogadas
        cartas_jogaveis = [c for c in protagonista.mao if c.custo_energia <= protagonista.energia]
        if not cartas_jogaveis:
            return 0.10

        return 0.70  # Mão aceitável

    def deve_usar_reroll(self, protagonista, inimigo) -> bool:
        """Decide se deve acionar o Reroll (Mudar Mão) no início do turno."""
        if getattr(protagonista, "rerolls_disponiveis", 0) <= 0:
            return False
        score = self.calcular_hand_score(protagonista, inimigo)
        return score < 0.30

    # ==========================================================
    # PESOS DINÂMICOS
    # ==========================================================

    def obter_pesos_dinamicos(self, protagonista, inimigo):
        """Retorna (w_block, w_damage, w_scaling) com base na intenção do inimigo."""
        intencao = getattr(inimigo, "intencao", None) or {}
        tipo = intencao.get("tipo", "")

        dano_inimigo = 0
        if tipo == "ataque":
            dano_inimigo = inimigo.calcular_dano_causado(intencao.get("valor", 0))

        # Dano Letal iminente
        if dano_inimigo >= (protagonista.vida + protagonista.bloqueio):
            return 10.0, 0.5, 0.0

        # Turno de ataque padrão
        if tipo == "ataque":
            return 1.5, 1.0, 1.0

        # Turno sem ataque (Buff, Debuff, Status)
        return 0.0, 2.0, 3.0

    # ==========================================================
    # TOMADA DE DECISÃO TÁTICA
    # ==========================================================

    def decidir_acao(self, engine):
        """Retorna uma tupla (tipo_acao, parametros)."""
        p = engine.state.protagonista
        inimigo = engine.state.inimigo

        if not inimigo or not inimigo.esta_vivo():
            return ("encerrar", None)

        # 1. Checa uso de poções emergenciais
        for i, pocao in enumerate(p.pocoes):
            if pocao is not None:
                # Poção de dano se mata o inimigo
                if pocao.efeito_tipo == "dano" and inimigo.vida <= pocao.valor:
                    return ("pocao", i)
                # Poção de cura se HP < 30%
                if pocao.efeito_tipo == "cura" and (p.vida / max(1, p.vida_maxima)) < 0.30:
                    return ("pocao", i)
                # Poção de escudo se dano inimigo for letal
                intencao = getattr(inimigo, "intencao", None) or {}
                if intencao.get("tipo") == "ataque":
                    dano = inimigo.calcular_dano_causado(intencao.get("valor", 0))
                    if dano >= p.vida + p.bloqueio and pocao.efeito_tipo == "bloqueio":
                        return ("pocao", i)
                # Poção de sanidade se Insanidade grave
                if pocao.efeito_tipo == "sanidade" and getattr(p, "sanidade", 100) <= 50:
                    return ("pocao", i)


        # 2. Avaliador de mão e Reroll no início do turno
        if self.deve_usar_reroll(p, inimigo):
            return ("reroll", None)

        # 3. Escolhe a melhor carta jogável
        cartas_jogaveis = [
            (idx, c) for idx, c in enumerate(p.mao)
            if c.custo_energia <= p.energia
            and not (getattr(c, "custo_hp", 0) > 0 and p.vida <= getattr(c, "custo_hp", 0))
            and c.nome not in ("Queimadura", "Ferimento")  # Status cards - não jogáveis utilmente
        ]

        if not cartas_jogaveis:
            return ("encerrar", None)

        # Se modo for MCTS e tiver profundidade
        if self.modo == "mcts" and len(cartas_jogaveis) > 1:
            melhor_idx = self._mcts_melhor_carta(engine, cartas_jogaveis)
            if melhor_idx is not None:
                return ("jogar_carta", melhor_idx)

        # Modo Heurístico com Pesos Dinâmicos
        w_block, w_damage, w_scaling = self.obter_pesos_dinamicos(p, inimigo)

        melhor_score = -9999.0
        melhor_idx = None

        for idx, carta in cartas_jogaveis:
            dano = getattr(carta, "dano", 0) * getattr(carta, "hits", 1)
            bloqueio = getattr(carta, "bloqueio", 0)
            scaling = (
                getattr(carta, "forca", 0) * 4 +
                getattr(carta, "vulneravel", 0) * 3 +
                (5 if getattr(carta, "ritual", False) else 0)
            )

            # Letal: prioriza matar o inimigo se possível
            dano_calculado = p.calcular_dano_causado(dano) if hasattr(p, "calcular_dano_causado") else dano
            if dano_calculado >= inimigo.vida + inimigo.bloqueio:
                return ("jogar_carta", idx)

            score = (dano * w_damage) + (bloqueio * w_block) + (scaling * w_scaling)

            # Custo benefício de energia
            custo = max(1, getattr(carta, "custo_energia", 1))
            score = score / custo

            # Evita desperdício de bloqueio se já tiver bloqueio suficiente
            if bloqueio > 0:
                dano_esperado = inimigo.calcular_dano_causado(
                    (inimigo.intencao or {}).get("valor", 0)
                ) if (inimigo.intencao or {}).get("tipo") == "ataque" else 0

                if p.bloqueio >= dano_esperado and dano_esperado > 0:
                    score *= 0.2  # Penaliza sobre-defesa

            if score > melhor_score:
                melhor_score = score
                melhor_idx = idx

        if melhor_idx is not None:
            return ("jogar_carta", melhor_idx)

        return ("encerrar", None)

    def _mcts_melhor_carta(self, engine, cartas_jogaveis):
        """Simula rollouts rápidos com clone para selecionar a melhor carta."""
        melhor_carta_idx = None
        melhor_recompensa = -99999.0

        num_sims = min(len(cartas_jogaveis) * 15, self.mcts_simulacoes)

        for idx, _ in cartas_jogaveis:
            recompensa_total = 0.0

            for _ in range(max(1, num_sims // len(cartas_jogaveis))):
                clone_engine = engine.__class__(engine.state.clone())
                sucesso = clone_engine.jogar_carta(idx)
                if not sucesso:
                    continue

                # Rollout rápido até profundidade_max
                depth = 0
                while depth < self.profundidade_max and clone_engine.state.state == STATE_COMBAT:
                    p_clone = clone_engine.state.protagonista
                    jogaveis = [
                        i for i, c in enumerate(p_clone.mao)
                        if c.custo_energia <= p_clone.energia
                        and not (getattr(c, "custo_hp", 0) > 0 and p_clone.vida <= getattr(c, "custo_hp", 0))
                        and c.nome not in ("Queimadura", "Ferimento")
                    ]
                    if not jogaveis or p_clone.energia <= 0:
                        clone_engine.encerrar_turno_jogador()
                        depth += 1
                        continue

                    c_idx = random.choice(jogaveis)
                    clone_engine.jogar_carta(c_idx)
                    depth += 1

                # Avalia resultado do clone
                p_end = clone_engine.state.protagonista
                e_end = clone_engine.state.inimigo

                hp_prot = p_end.vida if p_end.esta_vivo() else -50
                hp_inim = e_end.vida if (e_end and e_end.esta_vivo()) else 0
                recompensa = (hp_prot * 2.0) - (hp_inim * 1.5)
                recompensa_total += recompensa

            if recompensa_total > melhor_recompensa:
                melhor_recompensa = recompensa_total
                melhor_carta_idx = idx

        return melhor_carta_idx
