from typing import List, Dict

TAGS_BASE = [
    "POISON", "STRENGTH", "DRAW", "EXHAUST",
    "BURST", "BLOCK", "AOE", "SCALING",
    "FINISHER", "STATUS", "CURSE"
]

ARQUETIPOS = {
    "AGRESSIVO": ["BURST", "FINISHER", "AOE"],
    "DEFENSIVO": ["BLOCK", "SCALING"],
    "CONTROLE": ["DRAW", "EXHAUST", "SCALING"],
    "FORCA": ["STRENGTH", "BURST", "SCALING"],
    "VENENO": ["POISON", "AOE", "SCALING"]
}


def calcular_distribuicao_tags(baralho) -> Dict[str, int]:
    """Conta a frequência de cada tag no baralho."""
    contagem = {tag: 0 for tag in TAGS_BASE}
    for carta in baralho:
        for tag in getattr(carta, "tags", []):
            if tag in contagem:
                contagem[tag] += 1
    return contagem


def identificar_arquetipos_dominantes(baralho) -> Dict[str, float]:
    """Identifica o grau de afinidade do baralho com cada arquétipo estratégico."""
    tags = calcular_distribuicao_tags(baralho)
    total_tags = sum(tags.values()) or 1
    afinidades = {}

    for arq, tags_arq in ARQUETIPOS.items():
        peso = sum(tags.get(t, 0) for t in tags_arq)
        afinidades[arq] = peso / total_tags

    return afinidades


def avaliar_carta_para_deck(carta, baralho_atual) -> float:
    """Calcula uma pontuação de sinergia (0 a 100) para uma carta candidata."""
    if not carta:
        return 0.0

    tags_carta = getattr(carta, "tags", [])
    if "CURSE" in tags_carta or "STATUS" in tags_carta:
        return -50.0  # Cartas prejudiciais

    afinidades = identificar_arquetipos_dominantes(baralho_atual)
    tags_deck = calcular_distribuicao_tags(baralho_atual)

    # Score base por raridade e atributos fundamentais
    score = 15.0
    if getattr(carta, "raridade", "") == "Incomum":
        score += 10.0
    elif getattr(carta, "raridade", "") == "Rara":
        score += 25.0

    # Bonificação por sinergia de tags com o baralho atual
    for tag in tags_carta:
        freq = tags_deck.get(tag, 0)
        # Recompensa acumulação de tags sinérgicas
        score += freq * 3.5

        # Bônus específico se a tag apoia o arquétipo dominante
        for arq, af in afinidades.items():
            if tag in ARQUETIPOS[arq]:
                score += af * 15.0

    # Balanço entre ataque e defesa
    tem_ataque = getattr(carta, "dano", 0) > 0
    tem_bloqueio = getattr(carta, "bloqueio", 0) > 0
    total_ataques = sum(1 for c in baralho_atual if getattr(c, "dano", 0) > 0)
    total_defesas = sum(1 for c in baralho_atual if getattr(c, "bloqueio", 0) > 0)

    # Se o baralho tem pouca defesa, valoriza cartas de defesa
    if total_defesas < 4 and tem_bloqueio:
        score += 18.0
    # Se o baralho tem pouco ataque, valoriza cartas de ataque
    if total_ataques < 4 and tem_ataque:
        score += 18.0

    return max(0.0, score)
