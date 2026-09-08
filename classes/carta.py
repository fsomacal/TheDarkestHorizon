class Carta:
    def __init__(self, nome, custo, dano=0, bloqueio=0):
        self.nome = nome
        self.custo = custo
        self.dano = dano
        self.bloqueio = bloqueio

    def usar(self, personagem, alvo):
        # Verifica se o personagem possui energia suficiente
        if not personagem.gastar_energia(self.custo):
            return False

        # Causa dano
        if self.dano > 0:
            dano_total = self.dano + personagem.forca
            alvo.receber_dano(dano_total)

        # Adiciona bloqueio
        if self.bloqueio > 0:
            personagem.ganhar_bloqueio(self.bloqueio)

        print(f"{personagem.nome} usou {self.nome}.")

        return True

    def descricao(self):
        print(f"\n--- {self.nome} ---")
        print(f"Custo: {self.custo} energia")
        print(f"Dano: {self.dano}")
        print(f"Bloqueio: {self.bloqueio}")