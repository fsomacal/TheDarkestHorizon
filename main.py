import random
from classes.protagonista import Protagonista
from classes.personagem import Personagem
from classes.carta import Carta

# --- 1. CRIANDO O BANCO DE DADOS DE CARTAS (POOL) ---
pool_de_cartas = [
    # Comuns (70% de chance)
    Carta("Golpe Padrão", custo_energia=1, dano=6, descricao="Causa 6 de Dano.", raridade="Comum"),
    Carta("Defesa", custo_energia=1, bloqueio=5, descricao="Ganha 5 de Bloqueio.", raridade="Comum"),
    Carta("Corte Rápido", custo_energia=0, dano=3, descricao="Causa 3 de Dano.", raridade="Comum"),
    
    # Incomuns (25% de chance)
    Carta("Pacto de Sangue", custo_energia=0, custo_hp=5, dano=12, descricao="Custa 5 HP. Causa 12 Dano.", raridade="Incomum"),
    Carta("Mente Blindada", custo_energia=2, bloqueio=12, sanidade_mod=5, descricao="Ganha 12 Bloqueio e recupera 5 Sanidade.", raridade="Incomum"),
    
    # Raras (5% de chance)
    Carta("Vislumbre do Caos", custo_energia=1, dano=25, sanidade_mod=-30, ritual=True, descricao="Causa 25 Dano. Perde 30 Sanidade. Exila.", raridade="Rara"),
    Carta("Forma Demoníaca", custo_energia=3, custo_hp=10, sanidade_mod=-50, ritual=True, descricao="Custa 10 HP. Perde 50 Sanidade. Dano Massivo.", raridade="Rara")
]

# --- 2. SISTEMA DE SORTEIO DE RECOMPENSA ---
def gerar_recompensa_cartas(quantidade=3):
    recompensas = []
    
    comuns = [c for c in pool_de_cartas if c.raridade == "Comum"]
    incomuns = [c for c in pool_de_cartas if c.raridade == "Incomum"]
    raras = [c for c in pool_de_cartas if c.raridade == "Rara"]
    
    for _ in range(quantidade):
        chance = random.randint(1, 100)
        
        if chance <= 5 and raras:
            carta_sorteada = random.choice(raras)
        elif chance <= 30 and incomuns:
            carta_sorteada = random.choice(incomuns)
        else:
            carta_sorteada = random.choice(comuns)
            
        recompensas.append(carta_sorteada)
        
    return recompensas

# --- 3. JOGO ---
protagonista = Protagonista("Herói")

# Cartas Iniciais
golpe = Carta("Golpe Padrão", custo_energia=1, dano=6, descricao="Causa 6 de Dano.", raridade="Comum")
defesa = Carta("Defesa", custo_energia=1, bloqueio=5, descricao="Ganha 5 de Bloqueio.", raridade="Comum")
pacto_sangue = Carta("Pacto de Sangue", custo_energia=0, custo_hp=5, dano=12, descricao="Custa 5 HP. Causa 12 Dano.", raridade="Incomum")
ritual_sombrio = Carta("Vislumbre do Caos", custo_energia=1, dano=15, sanidade_mod=-30, ritual=True, descricao="Causa 15 de Dano. Perde 30 Sanidade. Exila ao usar.", raridade="Rara")

protagonista.adicionar_carta(golpe)
protagonista.adicionar_carta(defesa)
protagonista.adicionar_carta(pacto_sangue)
protagonista.adicionar_carta(ritual_sombrio)

inimigo = Personagem("Goblin do Vazio", 40, 2)

protagonista.inicio_turno()
protagonista.mostrar_mao()

print("\n--- Combate ---")
protagonista.jogar_carta(pacto_sangue, inimigo)
protagonista.jogar_carta(ritual_sombrio, inimigo)

print(f"\nVida do Inimigo restante: {inimigo.vida}/{inimigo.vida_maxima}")

print("\nVOCÊ VENCEU A BATALHA! Escolha sua recompensa:\n")
opcoes = gerar_recompensa_cartas(3)
for i, carta in enumerate(opcoes):
    print(f"{i + 1}. {carta.exibir_info()}")


