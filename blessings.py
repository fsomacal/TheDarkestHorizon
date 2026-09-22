import random
from classes.carta import Carta

OPCOES_BENCAOS = [
    {
        "id": "vida_maxima",
        "nome": "Vitalidade Primordial",
        "descricao": "+10 de Vida Máxima permanente.",
        "detalhe": "+10 HP Máximo"
    },
    {
        "id": "tributo_ouro",
        "nome": "Pacto da Ganância",
        "descricao": "Perde 10% da Vida atual para receber +100 de Ouro.",
        "detalhe": "-10% HP / +100 Ouro"
    },
    {
        "id": "troca_rara",
        "nome": "Graça do Arcano",
        "descricao": "Substitui 1 Defesa Básica por 1 Carta Rara aleatória.",
        "detalhe": "1 Defesa -> 1 Carta Rara"
    }
]


def aplicar_bencao(bencao_id, protagonista, cartas_raras_pool=None):
    """Aplica o efeito da bênção escolhida ao protagonista."""
    if bencao_id == "vida_maxima":
        protagonista.vida_maxima += 10
        protagonista.vida += 10
        protagonista.bencao_inicial = "Vitalidade Primordial"
        return True

    elif bencao_id == "tributo_ouro":
        dano = max(1, int(protagonista.vida * 0.10))
        protagonista.vida -= dano
        protagonista.ouro += 100
        protagonista.bencao_inicial = "Pacto da Ganância"
        return True

    elif bencao_id == "troca_rara":
        # Remove uma Defesa Básica
        removida = False
        for c in protagonista.baralho:
            if "Defesa" in c.nome:
                protagonista.baralho.remove(c)
                removida = True
                break

        # Escolhe ou cria carta rara
        if cartas_raras_pool:
            carta_rara = random.choice(cartas_raras_pool).clone()
        else:
            carta_rara = Carta(
                "Eclipse Devastador",
                custo_energia=2,
                dano=24,
                descricao="Causa 24 de Dano aterrorizante.",
                raridade="Rara",
                tags=["BURST", "FINISHER"]
            )

        protagonista.baralho.append(carta_rara)
        protagonista.bencao_inicial = f"Graça do Arcano ({carta_rara.nome})"
        return True

    return False
