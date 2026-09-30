from synergy_engine import avaliar_carta_para_deck
from blessings import OPCOES_BENCAOS


class AIMacroBrain:
    """Cérebro macroestratégico da IA para rota no mapa, drafting e escolhas globais."""

    def __init__(self, heuristica_routing="astar"):
        self.heuristica_routing = heuristica_routing

    # ==========================================================
    # BÊNÇÃO INICIAL (ANDAR 0)
    # ==========================================================

    def escolher_bencao(self, protagonista) -> str:
        """Seleciona a melhor bênção inicial."""
        # Se baralho tiver muitas defesas básicas, 'troca_rara' é excelente
        defesas = sum(1 for c in protagonista.baralho if "Defesa" in c.nome)
        if defesas >= 4:
            return "troca_rara"
        return "vida_maxima"

    # ==========================================================
    # ROTA NO MAPA (A* HEURÍSTICO)
    # ==========================================================

    def calcular_peso_no(self, no, protagonista) -> float:
        """Calcula o custo/peso de um nó com base na heurística de HP e recompensas."""
        pct_hp = protagonista.vida / max(1, protagonista.vida_maxima)
        tipo = no.tipo

        # Custo base
        peso = 10.0

        if tipo == "fogueira":
            if pct_hp < 0.30:
                peso -= 25.0  # Muito atraente quando com pouca vida
            elif pct_hp < 0.50:
                peso -= 15.0
            else:
                peso += 5.0

        elif tipo == "elite":
            if pct_hp > 0.70:
                peso -= 20.0  # Muito atraente para farmar relíquias/ouro se saudável
            elif pct_hp < 0.40:
                peso += 30.0  # Evita elites se ferido

        elif tipo == "combate":
            if pct_hp > 0.60:
                peso -= 8.0  # Bom para obter cartas e ouro
            elif pct_hp < 0.30:
                peso += 10.0

        elif tipo == "loja":
            if protagonista.ouro >= 150:
                peso -= 12.0  # Atraente se tiver ouro suficiente
            else:
                peso += 8.0

        elif tipo == "evento":
            peso -= 2.0

        return peso

    def escolher_proximo_no(self, mapa, protagonista):
        """Seleciona o próximo nó do mapa usando a heurística A*."""
        proximos = mapa.obter_proximos_nos_validos()
        if not proximos:
            return None

        melhor_no = None
        menor_peso = 99999.0

        for no in proximos:
            peso = self.calcular_peso_no(no, protagonista)
            if peso < menor_peso:
                menor_peso = peso
                melhor_no = no

        return melhor_no.node_id if melhor_no else None

    # ==========================================================
    # DRAFT DE CARTAS (RECOMPENSA)
    # ==========================================================

    def escolher_recompensa_carta(self, recompensas, baralho_atual) -> int:
        """Avalia cartas usando o SynergyEngine e escolhe a melhor ou pula (-1)."""
        if not recompensas:
            return -1

        melhor_score = -1.0
        melhor_idx = -1

        for idx, carta in enumerate(recompensas):
            score = avaliar_carta_para_deck(carta, baralho_atual)
            if score > melhor_score:
                melhor_score = score
                melhor_idx = idx

        # Só adiciona a carta se o score de sinergia for suficiente (evita inchar o deck com lixo)
        if melhor_score >= 25.0:
            return melhor_idx
        return -1  # Pula recompensa

    # ==========================================================
    # FOGUEIRA (DESCANSAR VS MEDITAR VS APRIMORAR)
    # ==========================================================

    def escolher_fogueira(self, protagonista):
        """Decide entre curar HP, meditar para sanidade ou aprimorar uma carta."""
        pct_hp = protagonista.vida / max(1, protagonista.vida_maxima)
        sanidade = getattr(protagonista, "sanidade", 100)

        # Se HP crítico (< 45%), descanso prioritário
        if pct_hp < 0.45:
            return "descansar", None

        # Se Sanidade perigosamente baixa (<= 50%), meditação é vital para evitar x2 de dano
        if sanidade <= 50:
            return "meditar", None

        # Procura a melhor carta para aprimorar (cartas não aprimoradas)
        cartas_aprimoraveis = [
            (idx, c) for idx, c in enumerate(protagonista.baralho)
            if not getattr(c, "aprimorada", False)
        ]

        if cartas_aprimoraveis:
            cartas_aprimoraveis.sort(
                key=lambda x: (
                    2 if getattr(x[1], "raridade", "") == "Rara" else 1 if getattr(x[1], "raridade", "") == "Incomum" else 0,
                    getattr(x[1], "dano", 0) + getattr(x[1], "bloqueio", 0)
                ),
                reverse=True
            )
            return "aprimorar", cartas_aprimoraveis[0][0]

        if pct_hp < 0.85:
            return "descansar", None

        return "meditar", None

    # ==========================================================
    # LOJA (COMPRAS E REMOÇÃO INTELIGENTES)
    # ==========================================================

    def gerenciar_loja(self, engine):
        """Decide compras de cartas, poções, relíquias e remoção de cartas na loja."""
        p = engine.state.protagonista

        # 1. Tenta comprar relíquia se disponível e puder pagar
        if engine.state.loja_reliquias and p.ouro >= engine.state.loja_reliquias[0]["preco"]:
            engine.comprar_reliquia_loja(0)

        # 2. Tenta comprar poção útil se tiver espaço livre
        if None in p.pocoes and engine.state.loja_pocoes:
            for idx, item in enumerate(list(engine.state.loja_pocoes)):
                if p.ouro >= item["preco"]:
                    engine.comprar_pocao_loja(idx)
                    break

        # 3. Remoção de carta fraca (Golpe Básico ou Defesa Básica) se rico
        if p.ouro >= engine.state.custo_remocao_carta:
            for idx, c in enumerate(p.baralho):
                if c.nome in ["Golpe Básico", "Defesa Básica", "Ferimento"]:
                    engine.remover_carta_loja(idx)
                    break

        # 4. Avalia compra de cartas de alta sinergia
        for idx in range(len(engine.state.loja_cartas) - 1, -1, -1):
            if idx < len(engine.state.loja_cartas):
                item = engine.state.loja_cartas[idx]
                if p.ouro >= item["preco"]:
                    score = avaliar_carta_para_deck(item["carta"], p.baralho)
                    if score >= 30.0:
                        engine.comprar_carta_loja(idx)

        # Sai da loja ao terminar compras
        engine.sair_loja()

    # ==========================================================
    # EVENTOS NARRATIVOS (AVALIAÇÃO DE RISCO / RECOMPENSA)
    # ==========================================================

    def escolher_opcao_evento(self, evento, protagonista) -> int:
        """Seleciona a opção mais vantajosa e segura no evento atual."""
        opcoes_validas = [
            (idx, op) for idx, op in enumerate(evento.opcoes)
            if op.esta_disponivel(protagonista)
        ]

        if not opcoes_validas:
            return 0

        pct_hp = protagonista.vida / max(1, protagonista.vida_maxima)
        sanidade = getattr(protagonista, "sanidade", 100)

        # Se muito ferido, prioriza opções que curam e evita sacrifício de HP
        if pct_hp < 0.35:
            for idx, op in opcoes_validas:
                desc = op.descricao_efeito.lower()
                if "cura" in desc or "recupera" in desc and "vida" in desc:
                    return idx

        # Se sanidade crítica, prioriza restaurar sanidade e evita perdas mentais
        if sanidade <= 40:
            for idx, op in opcoes_validas:
                desc = op.descricao_efeito.lower()
                if "sanidade" in desc and ("recupera" in desc or "+" in desc):
                    return idx

        # Se estiver saudável, arrisca por relíquias ou cartas raras
        for idx, op in opcoes_validas:
            desc = op.descricao_efeito.lower()
            if "relíquia" in desc or "rara" in desc:
                # Evita se o custo matar o jogador
                if "perde" in desc and "hp" in desc and pct_hp < 0.40:
                    continue
                return idx

        # Retorna a primeira opção disponível segura
        return opcoes_validas[0][0]

