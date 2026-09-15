from classes.carta import Carta


def carregar_todas_as_cartas():

    pool = []

    # ============================================================
    # COMUNS
    # ============================================================

    comuns = [

        # -------------------------
        # ATAQUES
        # -------------------------

        Carta(
            "Golpe Padrão",
            1,
            dano=6,
            descricao="Causa 6 de Dano.",
            raridade="Comum"
        ),

        Carta(
            "Corte Rápido",
            0,
            dano=3,
            descricao="Causa 3 de Dano.",
            raridade="Comum"
        ),

        Carta(
            "Estocada",
            1,
            dano=5,
            descricao="Causa 5 de Dano.",
            raridade="Comum"
        ),

        Carta(
            "Ataque Temerário",
            1,
            dano=9,
            sanidade_mod=-2,
            descricao="Causa 9 de Dano. Perde 2 de Sanidade.",
            raridade="Comum"
        ),

        Carta(
            "Faca de Osso",
            1,
            dano=7,
            custo_hp=1,
            descricao="Custa 1 HP. Causa 7 de Dano.",
            raridade="Comum"
        ),

        Carta(
            "Golpe Baixo",
            0,
            dano=2,
            vulneravel=1,
            descricao="Causa 2 de Dano e aplica 1 Vulnerável.",
            raridade="Comum"
        ),

        Carta(
            "Talho",
            1,
            dano=7,
            descricao="Causa 7 de Dano.",
            raridade="Comum"
        ),

        Carta(
            "Ataque Duplo",
            1,
            dano=4,
            hits=2,
            descricao="Ataca 2 vezes causando 4 de Dano.",
            raridade="Comum"
        ),

        Carta(
            "Golpe Sujo",
            1,
            dano=5,
            fraco=1,
            descricao="Causa 5 de Dano e aplica 1 Fraco.",
            raridade="Comum"
        ),

        # -------------------------
        # DEFESA
        # -------------------------

        Carta(
            "Defesa",
            1,
            bloqueio=5,
            descricao="Ganha 5 de Bloqueio.",
            raridade="Comum"
        ),

        Carta(
            "Esquiva",
            0,
            bloqueio=3,
            descricao="Ganha 3 de Bloqueio.",
            raridade="Comum"
        ),

        Carta(
            "Aparar",
            1,
            bloqueio=7,
            draw=1,
            descricao="Ganha 7 de Bloqueio. Compra 1 carta.",
            raridade="Comum"
        ),

        Carta(
            "Fôlego",
            0,
            bloqueio=2,
            sanidade_mod=1,
            descricao="Ganha 2 Bloqueio e 1 Sanidade.",
            raridade="Comum"
        ),

        Carta(
            "Escudo Espinhoso",
            1,
            dano=3,
            bloqueio=5,
            descricao="Ganha 5 Bloqueio e causa 3 de Dano.",
            raridade="Comum"
        ),

        # -------------------------
        # HP
        # -------------------------

        Carta(
            "Sangria Menor",
            0,
            dano=6,
            custo_hp=2,
            descricao="Custa 2 HP. Causa 6 de Dano.",
            raridade="Comum"
        ),

        Carta(
            "Tensão",
            0,
            dano=4,
            custo_hp=1,
            descricao="Custa 1 HP. Causa 4 de Dano.",
            raridade="Comum"
        ),

        Carta(
            "Mordida",
            1,
            dano=6,
            custo_hp=1,
            efeito_especial="lifesteal",
            descricao="Custa 1 HP. Causa 6 e recupera 3 HP.",
            raridade="Comum"
        ),

        # -------------------------
        # SANIDADE
        # -------------------------

        Carta(
            "Respirar Fundo",
            1,
            bloqueio=5,
            sanidade_mod=5,
            descricao="Ganha 5 Bloqueio e 5 Sanidade.",
            raridade="Comum"
        ),

        Carta(
            "Olhar Vazio",
            0,
            bloqueio=4,
            sanidade_mod=-2,
            descricao="Perde 2 Sanidade. Ganha 4 Bloqueio.",
            raridade="Comum"
        ),

        # -------------------------
        # UTILIDADE
        # -------------------------

        Carta(
            "Roubo de Cartas",
            0,
            draw=2,
            descricao="Compra 2 cartas.",
            raridade="Comum"
        ),

        Carta(
            "Pílula de Dopamina",
            0,
            energia_extra=1,
            descricao="Ganha 1 Energia.",
            raridade="Comum"
        ),

        Carta(
            "Golpe Baixo",
            0,
            dano=2,
            vulneravel=1,
            descricao="Causa 2 Dano e aplica 1 Vulnerável.",
            raridade="Comum"
        ),

        Carta(
            "Roleta do Caos",
            1,
            efeito_especial="dano_random",
            descricao="Causa entre 3 e 25 de Dano.",
            raridade="Comum"
        ),

        Carta(
            "Barricada Espinhosa",
            1,
            efeito_especial="bloqueio_energia",
            descricao="Ganha 5 Bloqueio por Energia atual.",
            raridade="Comum"
        ),
    ]

    pool.extend(comuns)

    # ============================================================
    # INCOMUNS
    # ============================================================

    incomuns = [

        Carta(
            "Pacto de Sangue",
            0,
            dano=12,
            custo_hp=5,
            descricao="Custa 5 HP. Causa 12 de Dano.",
            raridade="Incomum"
        ),

        Carta(
            "Lâmina Sanguessuga",
            2,
            dano=15,
            custo_hp=4,
            efeito_especial="lifesteal",
            descricao="Custa 4 HP. Causa 15 e recupera metade do dano.",
            raridade="Incomum"
        ),

        Carta(
            "Golpe do Desespero",
            1,
            efeito_especial="hp_perdido",
            descricao="Causa dano baseado no HP perdido.",
            raridade="Incomum"
        ),

        Carta(
            "Devorar Mente",
            1,
            efeito_especial="pct_hp_atual",
            descricao="Causa 15% do HP atual do alvo.",
            raridade="Incomum"
        ),

        Carta(
            "Execução Sombria",
            2,
            efeito_especial="execucao",
            descricao="Causa 8 Dano. Se o alvo estiver abaixo de 30%, causa 35.",
            raridade="Incomum"
        ),

        Carta(
            "Mente Blindada",
            2,
            bloqueio=12,
            sanidade_mod=8,
            descricao="Ganha 12 Bloqueio e 8 Sanidade.",
            raridade="Incomum"
        ),

        Carta(
            "Sussurros na Escuridão",
            1,
            dano=10,
            sanidade_mod=-10,
            draw=1,
            descricao="Causa 10 Dano, perde 10 Sanidade e compra 1.",
            raridade="Incomum"
        ),

        Carta(
            "Dança Macabra",
            1,
            dano=12,
            custo_hp=2,
            sanidade_mod=-5,
            hits=2,
            descricao="Custa 2 HP. Ataca 2 vezes. Perde 5 Sanidade.",
            raridade="Incomum"
        ),

        Carta(
            "Golpe Enlouquecedor",
            2,
            dano=18,
            sanidade_mod=-15,
            vulneravel=2,
            descricao="18 Dano, -15 Sanidade e 2 Vulnerável.",
            raridade="Incomum"
        ),

        Carta(
            "Meditação Sombria",
            1,
            bloqueio=8,
            sanidade_mod=12,
            draw=1,
            descricao="8 Bloqueio, +12 Sanidade e compra 1.",
            raridade="Incomum"
        ),

        Carta(
            "Sentença de Morte",
            2,
            sanidade_mod=-10,
            vulneravel=3,
            fraco=3,
            descricao="Aplica 3 Vulnerável e 3 Fraco. Perde 10 Sanidade.",
            raridade="Incomum"
        ),

        Carta(
            "Mil Cortes",
            2,
            efeito_especial="multi_hit",
            descricao="Ataca 4 vezes causando dano aleatório.",
            raridade="Incomum"
        ),

        Carta(
            "Espelho da Alma",
            1,
            efeito_especial="sanidade_para_bloqueio",
            descricao="Ganha Bloqueio igual à Sanidade perdida.",
            raridade="Incomum"
        ),

        Carta(
            "Golpe da Loucura",
            1,
            efeito_especial="sanidade_perdida",
            descricao="Causa dano igual à Sanidade perdida.",
            raridade="Incomum"
        ),

        Carta(
            "Gume Ofensivo",
            1,
            efeito_especial="escudo_para_dano",
            descricao="Converte todo o Bloqueio atual em Dano.",
            raridade="Incomum"
        ),

        Carta(
            "Clareza Momentânea",
            0,
            sanidade_mod=15,
            draw=1,
            descricao="Recupera 15 Sanidade e compra 1 carta.",
            raridade="Incomum"
        ),

        Carta(
            "Fogo Fátuo",
            1,
            dano=8,
            bloqueio=8,
            descricao="Causa 8 Dano e ganha 8 Bloqueio.",
            raridade="Incomum"
        ),

        Carta(
            "Surto Psíquico",
            1,
            dano=8,
            efeito_especial="insano",
            descricao="Se tiver ≤30 Sanidade, causa 25 e ganha 1 Energia. Senão, 8.",
            raridade="Incomum"
        ),

        Carta(
            "Pele de Ferro",
            2,
            bloqueio=16,
            descricao="Ganha 16 Bloqueio.",
            raridade="Incomum"
        ),

        Carta(
            "Reflexo Distorcido",
            1,
            bloqueio=10,
            sanidade_mod=-8,
            descricao="Ganha 10 Bloqueio e perde 8 Sanidade.",
            raridade="Incomum"
        ),
    ]

    pool.extend(incomuns)

    # ============================================================
    # RARAS
    # ============================================================

    raras = [

        Carta(
            "Vislumbre do Caos",
            1,
            dano=25,
            sanidade_mod=-30,
            ritual=True,
            exaustao=True,
            descricao="25 Dano. -30 Sanidade. Exaure.",
            raridade="Rara"
        ),

        Carta(
            "Forma Demoníaca",
            3,
            custo_hp=10,
            sanidade_mod=-50,
            forca=3,
            ritual=True,
            descricao="Custa 10 HP e 50 Sanidade. Ganha 3 Força.",
            raridade="Rara"
        ),

        Carta(
            "Sacrifício Supremo",
            0,
            dano=40,
            custo_hp=20,
            ritual=True,
            exaustao=True,
            descricao="Custa 20 HP. Causa 40 Dano. Exaure.",
            raridade="Rara"
        ),

        Carta(
            "Muralha Intransponível",
            3,
            bloqueio=40,
            ritual=True,
            exaustao=True,
            descricao="Ganha 40 Bloqueio. Exaure.",
            raridade="Rara"
        ),

        Carta(
            "Loucura Abissal",
            0,
            dano=50,
            sanidade_mod=-80,
            ritual=True,
            exaustao=True,
            descricao="Causa 50 Dano. Perde 80 Sanidade. Exaure.",
            raridade="Rara"
        ),

        Carta(
            "Luz no Fim do Túnel",
            2,
            bloqueio=20,
            sanidade_mod=50,
            ritual=True,
            exaustao=True,
            descricao="20 Bloqueio, +50 Sanidade. Exaure.",
            raridade="Rara"
        ),

        Carta(
            "Golpe Obliterador",
            3,
            dano=45,
            custo_hp=15,
            descricao="Custa 15 HP. Causa 45 Dano.",
            raridade="Rara"
        ),

        Carta(
            "Colapso",
            3,
            dano=50,
            custo_hp=10,
            sanidade_mod=-50,
            ritual=True,
            exaustao=True,
            descricao="Custa 10 HP e 50 Sanidade. Causa 50 Dano. Exaure.",
            raridade="Rara"
        ),

        Carta(
            "Fúria Descontrolada",
            3,
            efeito_especial="furia",
            sanidade_mod=-10,
            ritual=True,
            exaustao=True,
            descricao="Ataca 6 vezes. Perde 10 Sanidade.",
            raridade="Rara"
        ),

        Carta(
            "Pacto com o Vazio",
            0,
            efeito_especial="sanidade_para_dano",
            ritual=True,
            exaustao=True,
            descricao="Zera sua Sanidade e causa 1,5x a Sanidade atual.",
            raridade="Rara"
        ),

        Carta(
            "Sacrifício da Mente",
            0,
            sanidade_mod=-30,
            energia_extra=3,
            ritual=True,
            exaustao=True,
            descricao="Perde 30 Sanidade. Ganha 3 Energia.",
            raridade="Rara"
        ),

        Carta(
            "Eco Sombrio",
            1,
            efeito_especial="eco",
            ritual=True,
            exaustao=True,
            descricao="Repete a última carta usada neste turno.",
            raridade="Rara"
        ),

        Carta(
            "Apocalipse",
            3,
            efeito_especial="apocalipse",
            ritual=True,
            exaustao=True,
            descricao="Causa 60 Dano. Perde metade do HP e 40 Sanidade.",
            raridade="Rara"
        ),
    ]

    pool.extend(raras)

    return pool