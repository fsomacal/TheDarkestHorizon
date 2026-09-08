from classes.protagonista import Protagonista
from classes.personagem import Personagem
from classes.carta import Carta

protagonista = Protagonista("Herói")

golpe = Carta("Golpe", 1, dano=6)
defesa = Carta("Defender", 1, bloqueio=5)
golpe_forte = Carta("Golpe Forte", 2, dano=12)

protagonista.adicionar_carta(golpe)
protagonista.adicionar_carta(defesa)
protagonista.adicionar_carta(golpe_forte)

inimigo = Personagem("Goblin", 40, 2)

protagonista.inicio_turno()

protagonista.mostrar_mao()

protagonista.jogar_carta(golpe, inimigo)