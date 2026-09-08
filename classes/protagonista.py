from classes.personagem import Personagem
class Protagonista(Personagem):
    def __init__(self, nome):
        super().__init__(
            nome=nome,
            vida_maxima=80,
            energia_maxima=3
        )

        self.baralho = []
        self.mao = []
        self.descarte = []

    def adicionar_carta(self, carta):
        self.baralho.append(carta)

    def comprar_carta(self):
        if len(self.baralho) == 0:
            print("O baralho está vazio!")
            return None

        carta = self.baralho.pop(0)
        self.mao.append(carta)

        print(f"{self.nome} comprou {carta.nome}.")
        return carta

    def comprar_cartas(self, quantidade):
        for _ in range(quantidade):
            if self.comprar_carta() is None:
                break

    def jogar_carta(self, carta, alvo):
        if carta not in self.mao:
            print("Essa carta não está na sua mão!")
            return False

        if self.usar_carta(carta, alvo): 
            self.mao.remove(carta)
            self.descarte.append(carta)
            return True

        return False

    def mostrar_mao(self):
        print("\n--- Mão ---")

        if len(self.mao) == 0:
            print("Sua mão está vazia.")
            return

        for i, carta in enumerate(self.mao):
            print(f"{i + 1}. {carta.nome} - {carta.custo} energia")

    def inicio_turno(self):
        super().inicio_turno()

        self.mao.clear()

        self.comprar_cartas(5)

        print(f"\n{self.nome} iniciou o turno!")