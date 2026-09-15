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
        if self.sanidade <= 50:
            print("ALERTA: INSANIDADE GRAVE! (Dano Causado +50%, Dano Recebido +100%, Cura -50%)")
        elif self.sanidade <= 90:
            print("ALERTA: PERTURBADO! (Dano Causado +25%, Dano Recebido +50%)")

    def obter_multiplicador_dano_causado(self):
        if self.sanidade <= 50: return 1.5
        if self.sanidade <= 90: return 1.25
        return 1.0

    def obter_multiplicador_dano_recebido(self):
        if self.sanidade <= 50: return 2.0
        if self.sanidade <= 90: return 1.5
        return 1.0

    def curar(self, quantidade):
        if self.sanidade <= 50:
            quantidade = max(1, quantidade // 2)
            print("⚠️ Cura reduzida pela metade devido à Insanidade Grave!")
        super().curar(quantidade)

    def receber_dano(self, dano):
        mult = self.obter_multiplicador_dano_recebido()
        if mult > 1.0:
            dano = int(dano * mult)
            print(f"💥 Dano ampliado pela Sanidade (x{mult})!")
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

        # Reset rotation counter each turn
        self.rotacoes_restantes = 2  # allow up to 2 rotations per turn
        
    def rotacionar_mao(self):
        """Rotate hand: discard current hand and draw new hand of 5 cards if rotations remain."""
        if self.rotacoes_restantes <= 0:
            print("❌ Você não tem rotações restantes neste turno.")
            return False
        # Discard current hand
        self.descarte.extend(self.mao)
        self.mao.clear()
        # Draw new hand (same number as before, default 5) - use comprar_cartas
        self.comprar_cartas(5)
        self.rotacoes_restantes -= 1
        print(f"🔄 Rotação realizada. Restam {self.rotacoes_restantes} rotações neste turno.")
        return True
        super().inicio_turno()
        self.descarte.extend(self.mao)
        self.mao.clear()
        
        self.comprar_cartas(5)
        print(f"\n🔔 {self.nome} iniciou o turno!")
