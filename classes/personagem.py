class Personagem:
    def __init__(self, nome, vida_maxima, energia_maxima):
        self.nome = nome
        self.vida_maxima = vida_maxima
        self.vida = vida_maxima

        self.energia_maxima = energia_maxima
        self.energia = energia_maxima

        self.bloqueio = 0

        # Efeitos de status
        self.forca = 0
        self.vulneravel = 0
        self.fraco = 0

    def receber_dano(self, dano):
        # Reduz o dano usando o bloqueio
        dano_bloqueado = min(self.bloqueio, dano)
        self.bloqueio -= dano_bloqueado

        dano_real = dano - dano_bloqueado
        self.vida -= dano_real

        if self.vida < 0:
            self.vida = 0

        print(f"{self.nome} recebeu {dano_real} de dano.")

    def ganhar_bloqueio(self, quantidade):
        self.bloqueio += quantidade
        print(f"{self.nome} ganhou {quantidade} de bloqueio.")

    def curar(self, quantidade):
        self.vida += quantidade

        if self.vida > self.vida_maxima:
            self.vida = self.vida_maxima

        print(f"{self.nome} recuperou {quantidade} de vida.")

    def gastar_energia(self, quantidade):
        if self.energia >= quantidade:
            self.energia -= quantidade
            return True

        print("Energia insuficiente!")
        return False

    def recuperar_energia(self):
        self.energia = self.energia_maxima

    def inicio_turno(self):
        self.recuperar_energia()
        self.bloqueio = 0

    def esta_vivo(self):
        return self.vida > 0

    def status(self):

        print(f"\n--- {self.nome} ---")
        print(f"Vida: {self.vida}/{self.vida_maxima}")
        print(f"Energia: {self.energia}/{self.energia_maxima}")
        print(f"Bloqueio: {self.bloqueio}")
        print(f"Força: {self.forca}")
        print(f"Vulnerável: {self.vulneravel}")
        print(f"Fraco: {self.fraco}")

    def usar_carta(self, carta, alvo):
        return carta.usar(self, alvo)