from classes.personagem import Personagem
import random

class Protagonista(Personagem):
    def __init__(self, nome):
        super().__init__(nome=nome, vida_maxima=80, energia_maxima=3)
        self.sanidade_max = 100
        self.sanidade = 100
        self.baralho = []
        self.mao = []
        self.descarte = []
        self.exilio = [] 

    def alterar_sanidade(self, valor):
        if valor == 0: return
        self.sanidade = max(0, min(self.sanidade + valor, self.sanidade_max))
        sinal = "+" if valor > 0 else ""
        print(f"Sanidade {sinal}{valor} (Atual: {self.sanidade}/{self.sanidade_max})")
        if self.esta_insano():
            print("ALERTA: MODO INSANO ATIVADO (Dano Causado e Recebido +50%)!")

    def esta_insano(self):
        return self.sanidade <= 50

    def receber_dano(self, dano):
        # A Insanidade faz você receber mais dano
        if self.esta_insano():
            dano = int(dano * 1.5)
        super().receber_dano(dano)

    def adicionar_carta(self, carta):
        self.baralho.append(carta)

    def comprar_carta(self):
        if len(self.baralho) == 0:
            if len(self.descarte) > 0:
                print("Embaralhando descarte...")
                self.baralho, self.descarte = self.descarte, []
                random.shuffle(self.baralho)
            else:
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
            if carta.ritual:
                self.exilio.append(carta)
                print(f"☠️ {carta.nome} foi EXILADA após o Ritual.")
            else:
                self.descarte.append(carta)
            return True

        return False

    def mostrar_mao(self):
        print(f"\n--- Mão ({self.energia} E | {self.sanidade} Sanidade) ---")
        if len(self.mao) == 0:
            print("Sua mão está vazia.")
            return
            
        for i, c in enumerate(self.mao):
            print(f"{i + 1}. {c.nome} [{c.custo_energia}E] - {c.descricao}")

    def inicio_turno(self):
        super().inicio_turno()
        self.descarte.extend(self.mao)
        self.mao.clear()
        
        self.comprar_cartas(5)
        print(f"\n🔔 {self.nome} iniciou o turno!")
