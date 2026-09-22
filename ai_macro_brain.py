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
    # FOGUEIRA (DESCANSAR VS APRIMORAR)
    # ==========================================================

    def escolher_fogueira(self, protagonista):
        """Decide entre curar ou aprimorar uma carta."""
        pct_hp = protagonista.vida / max(1, protagonista.vida_maxima)

        if pct_hp < 0.50:
            return "descansar", None

        # Procura a melhor carta para aprimorar (cartas não aprimoradas)
        cartas_aprimoraveis = [
            (idx, c) for idx, c in enumerate(protagonista.baralho)
            if not getattr(c, "aprimorada", False)
        ]

        if cartas_aprimoraveis:
            # Prioriza ataques e habilidades incomuns/raras
            cartas_aprimoraveis.sort(
                key=lambda x: (
                    2 if x[1].raridade == "Rara" else 1 if x[1].raridade == "Incomum" else 0,
                    x[1].dano + x[1].bloqueio
                ),
                reverse=True
            )
            return "aprimorar", cartas_aprimoraveis[0][0]

        return "descansar", None
