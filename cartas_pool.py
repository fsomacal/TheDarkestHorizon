from classes.carta import Carta


def carregar_todas_as_cartas():
    """Retorna o catálogo completo de cartas rebalanceadas do jogo."""
    pool = []

    # ============================================================
    # COMUNS (Cartas sólidas de fundamento)
    # ============================================================

    comuns = [
        # --- ATAQUES ---
        Carta(
            "Golpe Básico",
            1,
            dano=6,
            descricao="Causa 6 de dano.",
            raridade="Comum",
            tags=["BURST"]
        ),
        Carta(
            "Corte Rápido",
            0,
            dano=4,
            descricao="Causa 4 de dano.",
            raridade="Comum",
            tags=["BURST"]
        ),
        Carta(
            "Estocada",
            1,
            dano=7,
            vulneravel=1,
            descricao="Causa 7 de dano e aplica 1 de Vulnerável.",
            raridade="Comum",
            tags=["BURST", "SCALING"]
        ),
        Carta(
            "Ataque Temerário",
            1,
            dano=11,
            sanidade_mod=-2,
            descricao="Causa 11 de dano brutal. Perde 2 de Sanidade.",
            raridade="Comum",
            tags=["BURST"]
        ),
        Carta(
            "Faca de Osso",
            1,
            dano=9,
            custo_hp=1,
            descricao="Custa 1 de HP. Causa 9 de dano penetrante.",
            raridade="Comum",
            tags=["BURST"]
        ),
        Carta(
            "Golpe Baixo",
            0,
            dano=3,
            vulneravel=1,
            descricao="Causa 3 de dano e aplica 1 de Vulnerável.",
            raridade="Comum",
            tags=["BURST", "SCALING"]
        ),
        Carta(
            "Talho",
            1,
            dano=8,
            descricao="Causa 8 de dano cortante.",
            raridade="Comum",
            tags=["BURST"]
        ),
        Carta(
            "Ataque Duplo",
            1,
            dano=5,
            hits=2,
            descricao="Ataca 2 vezes causando 5 de dano por golpe (10 total).",
            raridade="Comum",
            tags=["BURST"]
        ),
        Carta(
            "Golpe Sujo",
            1,
            dano=6,
            fraco=1,
            descricao="Causa 6 de dano e aplica 1 de Fraco.",
            raridade="Comum",
            tags=["BURST", "SCALING"]
        ),
        Carta(
            "Mordida Voraz",
            1,
            dano=7,
            custo_hp=1,
            efeito_especial="lifesteal",
            descricao="Custa 1 de HP. Causa 7 de dano e recupera 3 de HP.",
            raridade="Comum",
            tags=["BURST"]
        ),
        Carta(
            "Sangria Menor",
            0,
            dano=8,
            custo_hp=2,
            descricao="Custa 2 de HP. Causa 8 de dano imediato.",
            raridade="Comum",
            tags=["BURST"]
        ),
        Carta(
            "Tensão",
            0,
            dano=5,
            custo_hp=1,
            draw=1,
            descricao="Custa 1 de HP. Causa 5 de dano e compra 1 carta.",
            raridade="Comum",
            tags=["BURST", "DRAW"]
        ),

        # --- DEFESAS ---
        Carta(
            "Defesa Básica",
            1,
            bloqueio=5,
            descricao="Ganha 5 de Bloqueio.",
            raridade="Comum",
            tags=["BLOCK"]
        ),
        Carta(
            "Esquiva Ágil",
            0,
            bloqueio=4,
            descricao="Ganha 4 de Bloqueio rápido.",
            raridade="Comum",
            tags=["BLOCK"]
        ),
        Carta(
            "Aparar",
            1,
            bloqueio=7,
            draw=1,
            descricao="Ganha 7 de Bloqueio e compra 1 carta.",
            raridade="Comum",
            tags=["BLOCK", "DRAW"]
        ),
        Carta(
            "Fôlego",
            0,
            bloqueio=3,
            sanidade_mod=3,
            descricao="Ganha 3 de Bloqueio e recupera 3 de Sanidade.",
            raridade="Comum",
            tags=["BLOCK"]
        ),
        Carta(
            "Escudo Espinhoso",
            1,
            dano=4,
            bloqueio=6,
            descricao="Ganha 6 de Bloqueio e causa 4 de dano.",
            raridade="Comum",
            tags=["BLOCK", "BURST"]
        ),
        Carta(
            "Postura Firme",
            1,
            bloqueio=8,
            descricao="Ganha 8 de Bloqueio sólido.",
            raridade="Comum",
            tags=["BLOCK"]
        ),

        # --- UTILIDADE & SANIDADE ---
        Carta(
            "Respirar Fundo",
            1,
            bloqueio=6,
            sanidade_mod=8,
            descricao="Ganha 6 de Bloqueio e recupera 8 de Sanidade.",
            raridade="Comum",
            tags=["BLOCK"]
        ),
        Carta(
            "Olhar Vazio",
            0,
            bloqueio=5,
            sanidade_mod=-2,
            descricao="Perde 2 de Sanidade. Ganha 5 de Bloqueio.",
            raridade="Comum",
            tags=["BLOCK"]
        ),
        Carta(
            "Previsão Tática",
            0,
            draw=2,
            discard=1,
            descricao="Compra 2 cartas e descarta 1 carta da mão.",
            raridade="Comum",
            tags=["DRAW"]
        ),
        Carta(
            "Pílula de Foco",
            0,
            energia_extra=1,
            exaustao=True,
            descricao="Ganha 1 de Energia adicional neste turno. Exaure.",
            raridade="Comum",
            tags=["BURST", "EXHAUST"]
        ),
        Carta(
            "Roleta do Caos",
            1,
            efeito_especial="dano_random",
            descricao="Causa entre 5 e 22 de dano caótico aleatório.",
            raridade="Comum",
            tags=["BURST"]
        ),
        Carta(
            "Barricada Espinhosa",
            1,
            efeito_especial="bloqueio_energia",
            descricao="Ganha 6 de Bloqueio por ponto de Energia atual.",
            raridade="Comum",
            tags=["BLOCK"]
        ),
    ]

    pool.extend(comuns)

    # ============================================================
    # INCOMUNS (Sinergias profundas e combos de classe)
    # ============================================================

    incomuns = [
        Carta(
            "Pacto de Sangue",
            0,
            dano=14,
            custo_hp=4,
            descricao="Custa 4 de HP. Causa 14 de dano fulminante.",
            raridade="Incomum",
            tags=["BURST"]
        ),
        Carta(
            "Lâmina Sanguessuga",
            2,
            dano=16,
            custo_hp=3,
            efeito_especial="lifesteal",
            descricao="Custa 3 de HP. Causa 16 de dano e recupera 8 de HP.",
            raridade="Incomum",
            tags=["BURST"]
        ),
        Carta(
            "Golpe do Desespero",
            1,
            efeito_especial="hp_perdido",
            descricao="Causa dano proporcional a 60% do seu HP perdido.",
            raridade="Incomum",
            tags=["BURST", "SCALING"]
        ),
        Carta(
            "Devorar Mente",
            1,
            efeito_especial="pct_hp_atual",
            descricao="Causa dano igual a 15% do HP atual do alvo.",
            raridade="Incomum",
            tags=["BURST", "SCALING"]
        ),
        Carta(
            "Execução Sombria",
            2,
            efeito_especial="execucao",
            descricao="Causa 10 de dano. Se o alvo tiver ≤ 35% de vida, causa 40 de dano!",
            raridade="Incomum",
            tags=["BURST", "FINISHER"]
        ),
        Carta(
            "Mente Blindada",
            2,
            bloqueio=14,
            sanidade_mod=12,
            descricao="Ganha 14 de Bloqueio e recupera 12 de Sanidade.",
            raridade="Incomum",
            tags=["BLOCK"]
        ),
        Carta(
            "Sussurros na Escuridão",
            1,
            dano=12,
            sanidade_mod=-8,
            draw=2,
            descricao="Causa 12 de dano, perde 8 de Sanidade e compra 2 cartas.",
            raridade="Incomum",
            tags=["BURST", "DRAW"]
        ),
        Carta(
            "Dança Macabra",
            1,
            dano=7,
            hits=2,
            custo_hp=2,
            sanidade_mod=-4,
            descricao="Custa 2 de HP e 4 de Sanidade. Ataca 2 vezes causando 7 de dano cada.",
            raridade="Incomum",
            tags=["BURST"]
        ),
        Carta(
            "Golpe Enlouquecedor",
            2,
            dano=18,
            sanidade_mod=-10,
            vulneravel=2,
            descricao="Causa 18 de dano e aplica 2 de Vulnerável. Perde 10 de Sanidade.",
            raridade="Incomum",
            tags=["BURST", "SCALING"]
        ),
        Carta(
            "Meditação Profunda",
            1,
            bloqueio=10,
            sanidade_mod=16,
            draw=1,
            descricao="Ganha 10 de Bloqueio, recupera 16 de Sanidade e compra 1 carta.",
            raridade="Incomum",
            tags=["BLOCK", "DRAW"]
        ),
        Carta(
            "Sentença de Morte",
            2,
            vulneravel=2,
            fraco=2,
            sanidade_mod=-6,
            descricao="Aplica 2 de Vulnerável e 2 de Fraco ao alvo. Perde 6 de Sanidade.",
            raridade="Incomum",
            tags=["SCALING"]
        ),
        Carta(
            "Mil Cortes",
            2,
            dano=5,
            hits=4,
            descricao="Ataca 4 vezes causando 5 de dano por golpe (20 total, escala com Força).",
            raridade="Incomum",
            tags=["BURST"]
        ),
        Carta(
            "Espelho da Alma",
            1,
            efeito_especial="sanidade_para_bloqueio",
            descricao="Ganha Bloqueio igual a toda a sua Sanidade perdida.",
            raridade="Incomum",
            tags=["BLOCK", "SCALING"]
        ),
        Carta(
            "Golpe da Loucura",
            1,
            efeito_especial="sanidade_perdida",
            descricao="Causa dano igual a toda a sua Sanidade perdida.",
            raridade="Incomum",
            tags=["BURST", "SCALING"]
        ),
        Carta(
            "Gume Ofensivo",
            1,
            efeito_especial="escudo_para_dano",
            descricao="Converte todo o seu Bloqueio atual diretamente em dano.",
            raridade="Incomum",
            tags=["BURST", "FINISHER"]
        ),
        Carta(
            "Clareza Momentânea",
            0,
            sanidade_mod=18,
            draw=1,
            exaustao=True,
            descricao="Recupera 18 de Sanidade e compra 1 carta. Exaure.",
            raridade="Incomum",
            tags=["DRAW", "EXHAUST"]
        ),
        Carta(
            "Fogo Fátuo",
            1,
            dano=9,
            bloqueio=9,
            descricao="Causa 9 de dano e ganha 9 de Bloqueio.",
            raridade="Incomum",
            tags=["BURST", "BLOCK"]
        ),
        Carta(
            "Surto Psíquico",
            1,
            dano=10,
            efeito_especial="insano",
            descricao="Se tiver ≤ 30 de Sanidade, causa 28 de dano e ganha 1 Energia. Senão, 10 de dano.",
            raridade="Incomum",
            tags=["BURST", "SCALING"]
        ),
        Carta(
            "Pele de Ferro",
            2,
            bloqueio=18,
            descricao="Ganha 18 de Bloqueio maciço.",
            raridade="Incomum",
            tags=["BLOCK"]
        ),
        Carta(
            "Reflexo Distorcido",
            1,
            bloqueio=13,
            sanidade_mod=-4,
            descricao="Ganha 13 de Bloqueio pagando 4 de Sanidade.",
            raridade="Incomum",
            tags=["BLOCK"]
        ),
        Carta(
            "Golpe Esmagador",
            2,
            dano=15,
            vulneravel=2,
            descricao="Causa 15 de dano contundente e aplica 2 de Vulnerável.",
            raridade="Incomum",
            tags=["BURST", "SCALING"]
        ),
        Carta(
            "Guarda Vigilante",
            1,
            bloqueio=8,
            retida=True,
            descricao="Ganha 8 de Bloqueio. Retida (permanece na mão até ser jogada).",
            raridade="Incomum",
            tags=["BLOCK"]
        ),
        Carta(
            "Espectro Fugaz",
            0,
            dano=12,
            ethereal=True,
            descricao="Causa 12 de dano rápido. Etérea (exaure no fim do turno se não for jogada).",
            raridade="Incomum",
            tags=["BURST", "EXHAUST"]
        ),
        Carta(
            "Meditação Serena",
            1,
            bloqueio=6,
            sanidade_mod=15,
            retida=True,
            descricao="Ganha 6 de Bloqueio e recupera 15 de Sanidade. Retida.",
            raridade="Incomum",
            tags=["BLOCK"]
        ),
    ]

    pool.extend(incomuns)

    # ============================================================
    # RARAS (Cartas de impacto lendário, rebalanceadas e satisfatórias)
    # ============================================================

    raras = [
        Carta(
            "Vislumbre do Caos",
            1,
            dano=28,
            sanidade_mod=-14,
            ritual=True,
            exaustao=True,
            descricao="Ritual: Causa 28 de dano fulminante ao custo de 14 de Sanidade. Exaure.",
            raridade="Rara",
            tags=["BURST", "EXHAUST", "SCALING"]
        ),
        Carta(
            "Forma Demoníaca",
            2,
            forca=3,
            custo_hp=4,
            sanidade_mod=-15,
            ritual=True,
            exaustao=True,
            descricao="Ritual: Custa 4 de HP e 15 de Sanidade. Ganha +3 de Força permanente. Exaure.",
            raridade="Rara",
            tags=["STRENGTH", "EXHAUST", "SCALING"]
        ),
        Carta(
            "Sacrifício Supremo",
            1,
            dano=36,
            custo_hp=10,
            ritual=True,
            exaustao=True,
            descricao="Ritual: Custa 10 de HP. Desfere 36 de dano catastrófico. Exaure.",
            raridade="Rara",
            tags=["BURST", "EXHAUST"]
        ),
        Carta(
            "Muralha Intransponível",
            2,
            bloqueio=32,
            sanidade_mod=12,
            ritual=True,
            exaustao=True,
            descricao="Ritual: Ganha 32 de Bloqueio impenetrável e recupera 12 de Sanidade. Exaure.",
            raridade="Rara",
            tags=["BLOCK", "EXHAUST"]
        ),
        Carta(
            "Loucura Abissal",
            0,
            dano=38,
            sanidade_mod=-25,
            ritual=True,
            exaustao=True,
            descricao="Ritual: Custa 0 de Energia e 25 de Sanidade. Causa 38 de dano abissal. Exaure.",
            raridade="Rara",
            tags=["BURST", "EXHAUST"]
        ),
        Carta(
            "Luz no Fim do Túnel",
            1,
            bloqueio=24,
            sanidade_mod=45,
            ritual=True,
            exaustao=True,
            descricao="Ritual: Ganha 24 de Bloqueio e recupera 45 de Sanidade. Exaure.",
            raridade="Rara",
            tags=["BLOCK", "EXHAUST"]
        ),
        Carta(
            "Golpe Obliterador",
            3,
            dano=44,
            custo_hp=6,
            vulneravel=2,
            descricao="Custa 6 de HP. Causa 44 de dano obliterador e aplica 2 de Vulnerável.",
            raridade="Rara",
            tags=["BURST", "FINISHER"]
        ),
        Carta(
            "Eclipse Devastador",
            2,
            dano=26,
            bloqueio=8,
            sanidade_mod=-10,
            efeito_especial="lifesteal",
            ritual=True,
            exaustao=True,
            descricao="Ritual: Causa 26 de dano com Dreno (cura 13 HP), ganha 8 Bloqueio e perde 10 Sanidade. Exaure.",
            raridade="Rara",
            tags=["BURST", "BLOCK", "EXHAUST"]
        ),
        Carta(
            "Fúria Descontrolada",
            2,
            dano=6,
            hits=5,
            sanidade_mod=-8,
            ritual=True,
            exaustao=True,
            descricao="Ritual: Ataca 5 vezes causando 6 de dano por golpe (30 total, escala com Força). Exaure.",
            raridade="Rara",
            tags=["BURST", "EXHAUST"]
        ),
        Carta(
            "Pacto com o Vazio",
            0,
            energia_extra=3,
            draw=2,
            sanidade_mod=-20,
            ritual=True,
            exaustao=True,
            descricao="Ritual: Perde 20 de Sanidade. Ganha 3 de Energia e compra 2 cartas neste turno. Exaure.",
            raridade="Rara",
            tags=["DRAW", "BURST", "EXHAUST"]
        ),
        Carta(
            "Eco Sombrio",
            1,
            efeito_especial="eco",
            ritual=True,
            exaustao=True,
            descricao="Ritual: Repete a última carta jogada neste turno com todos os seus efeitos. Exaure.",
            raridade="Rara",
            tags=["SCALING", "EXHAUST"]
        ),
        Carta(
            "Apocalipse",
            3,
            dano=62,
            custo_hp=15,
            sanidade_mod=-30,
            ritual=True,
            exaustao=True,
            descricao="Ritual: Custa 15 de HP e 30 de Sanidade. Causa 62 de dano apocalíptico. Exaure.",
            raridade="Rara",
            tags=["BURST", "FINISHER", "EXHAUST"]
        ),
        Carta(
            "Apoteose da Ruína",
            2,
            forca=2,
            bloqueio=14,
            draw=2,
            ritual=True,
            exaustao=True,
            descricao="Ritual: Ganha +2 de Força, 14 de Bloqueio e compra 2 cartas. Exaure.",
            raridade="Rara",
            tags=["STRENGTH", "BLOCK", "DRAW", "EXHAUST"]
        ),
    ]

    pool.extend(raras)

    return pool