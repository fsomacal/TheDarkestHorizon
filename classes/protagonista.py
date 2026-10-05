from classes.personagem import Personagem
from classes.carta import Carta
import random
import copy


def criar_baralho_inicial():
    """Retorna o baralho inicial balanceado de 10 cartas."""
    baralho = []
    # 4x Golpe Básico: Custo 1 | 6 Dano
    for _ in range(4):
        baralho.append(
            Carta("Golpe Básico", 1, dano=6, descricao="Causa 6 de Dano.", raridade="Comum", tags=["BURST"])
        )
    # 4x Defesa Básica: Custo 1 | 5 Bloqueio
    for _ in range(4):
        baralho.append(
            Carta("Defesa Básica", 1, bloqueio=5, descricao="Ganha 5 de Bloqueio.", raridade="Comum", tags=["BLOCK"])
        )
    # 1x Tática de Abertura: Custo 1 | 4 Dano + 1 Vulnerável
    baralho.append(
        Carta("Tática de Abertura", 1, dano=4, vulneravel=1, descricao="Causa 4 de Dano. Aplica 1 de Vulnerável.", raridade="Incomum", tags=["BURST", "SCALING"])
    )
    # 1x Preparação Mutilante: Custo 0 | Compre 2 cartas, Descarte 1 carta
    baralho.append(
        Carta("Preparação Mutilante", 0, draw=2, discard=1, descricao="Compre 2 cartas. Descarte 1 carta.", raridade="Incomum", tags=["DRAW"])
    )
    return baralho


class Protagonista(Personagem):
    def __init__(self, nome, baralho=None):
        super().__init__(nome=nome, vida_maxima=80, energia_maxima=3)
        self.sanidade_max = 100
        self.sanidade = 100
        self.baralho = []
        self.mao = []
        self.descarte = []
        self.exilio = []

        # Economia e Itens
        self.ouro = 99
        self.reliquias = []
        self.pocoes = [None, None]  # 2 slots de poção
        self.bencao_inicial = None

        # Mecânica de Reroll (Mudar Mão)
        self.rerolls_disponiveis = 1

        # Carrega o baralho inicial ou o baralho fornecido
        if baralho is not None:
            self.baralho = [c.clone() for c in baralho]
        else:
            self.baralho = criar_baralho_inicial()

    def alterar_sanidade(self, valor):
        if valor == 0:
            return
        self.sanidade = max(0, min(self.sanidade + valor, self.sanidade_max))
        sinal = "+" if valor > 0 else ""
        print(f"Sanidade {sinal}{valor} (Atual: {self.sanidade}/{self.sanidade_max})")
        if self.sanidade <= 50:
            print("ALERTA: INSANIDADE GRAVE! (Dano Causado +50%, Dano Recebido +100%, Cura -50%)")
        elif self.sanidade <= 90:
            print("ALERTA: PERTURBADO! (Dano Causado +25%, Dano Recebido +50%)")

    def obter_multiplicador_dano_causado(self):
        if self.sanidade <= 50:
            return 1.5
        if self.sanidade <= 90:
            return 1.25
        return 1.0

    def obter_multiplicador_dano_recebido(self):
        if self.sanidade <= 50:
            return 2.0
        if self.sanidade <= 90:
            return 1.5
        return 1.0

    def curar(self, quantidade):
        if self.sanidade <= 50:
            quantidade = max(1, quantidade // 2)
            print("⚠️ Cura reduzida pela metade devido à Insanidade Grave!")
        super().curar(quantidade)

    def adicionar_reliquia(self, reliquia):
        """Adiciona uma relíquia e dispara seu hook ao_obter."""
        if isinstance(reliquia, str):
            try:
                from relics import obter_reliquia_por_id
                r_obj = obter_reliquia_por_id(reliquia)
                if r_obj:
                    reliquia = r_obj
            except Exception:
                pass

        self.reliquias.append(reliquia)
        if hasattr(reliquia, "ao_obter"):
            reliquia.ao_obter(self)
        nome = getattr(reliquia, "nome", str(reliquia))
        print(f"🎁 {self.nome} obteve a relíquia: {nome}!")

    def receber_dano(self, dano):
        # Permite que relíquias modifiquem o dano recebido antes da insanidade
        for r in self.reliquias:
            if hasattr(r, "ao_receber_dano"):
                dano = r.ao_receber_dano(self, dano)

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
                self.baralho = self.descarte.copy()
                self.descarte.clear()
                random.shuffle(self.baralho)
            else:
                return None

        if self.baralho:
            carta = self.baralho.pop(0)
            self.mao.append(carta)
            return carta
        return None

    def comprar_cartas(self, quantidade):
        compradas = []
        for _ in range(quantidade):
            c = self.comprar_carta()
            if c is not None:
                compradas.append(c)
            else:
                break
        return compradas

    def descartar_cartas(self, quantidade):
        """Descarta cartas da mão para o descarte."""
        for _ in range(min(quantidade, len(self.mao))):
            c = self.mao.pop(0)
            self.descarte.append(c)
            print(f"🗑️ {self.nome} descartou {c.nome}.")

    def usar_reroll(self):
        """Mecânica de Reroll (Mudar Mão): descarta a mão atual e compra 5 novas cartas."""
        if self.rerolls_disponiveis <= 0:
            print("❌ Reroll indisponível neste turno!")
            return False

        self.rerolls_disponiveis -= 1
        print(f"🔄 {self.nome} usou REROLL (Mudar Mão)!")
        self.descarte.extend(self.mao)
        self.mao.clear()
        self.comprar_cartas(5)
        return True

    def jogar_carta(self, carta, alvo):
        if carta not in self.mao:
            print("Essa carta não está na sua mão!")
            return False

        if self.usar_carta(carta, alvo):
            if carta in self.mao:
                self.mao.remove(carta)
            if getattr(carta, "exaustao", False) or getattr(carta, "ritual", False):
                self.exilio.append(carta)
                print(f"☠️ {carta.nome} foi EXILADA.")
            else:
                self.descarte.append(carta)

            # Notifica relíquias sobre a carta jogada
            for r in self.reliquias:
                if hasattr(r, "ao_jogar_carta"):
                    r.ao_jogar_carta(carta, self, alvo)

            return True

        return False

    def usar_pocao(self, slot_idx, alvo=None):
        """Usa a poção no slot especificado (0 ou 1)."""
        if slot_idx < 0 or slot_idx >= len(self.pocoes):
            return False
        pocao = self.pocoes[slot_idx]
        if pocao is None:
            return False

        sucesso = pocao.usar(self, alvo)
        if sucesso:
            self.pocoes[slot_idx] = None
            return True
        return False

    def adicionar_pocao(self, pocao):
        """Adiciona uma poção ao primeiro slot livre."""
        for i in range(len(self.pocoes)):
            if self.pocoes[i] is None:
                self.pocoes[i] = pocao
                return True
        return False

    def processar_status_fim_turno(self):
        """Processa efeitos de status que ativam no fim do turno (ex: Queimadura)."""
        for carta in list(self.mao):
            if carta.nome == "Queimadura":
                print(f"🔥 Queimadura na mão causou 2 de dano a {self.nome}!")
                self.receber_dano_direto(2)
        for r in self.reliquias:
            if hasattr(r, "ao_fim_turno"):
                r.ao_fim_turno(self)

    def ao_iniciar_combate(self, inimigo):
        """Dispara gatilhos de início de combate para relíquias."""
        for r in self.reliquias:
            if hasattr(r, "ao_iniciar_combate"):
                r.ao_iniciar_combate(self, inimigo)

    def ao_vencer_combate(self):
        """Dispara gatilhos de vitória de combate para relíquias."""
        for r in self.reliquias:
            if hasattr(r, "ao_vencer_combate"):
                r.ao_vencer_combate(self)

    def finalizar_turno(self):
        """Finaliza o turno do jogador, processando status e descartando com suporte a Retida e Etérea."""
        self.processar_status_fim_turno()
        cartas_retidas = []
        for carta in list(self.mao):
            if getattr(carta, "ethereal", False):
                self.exilio.append(carta)
                print(f"👻 {carta.nome} etérea foi exaurida no fim do turno.")
            elif getattr(carta, "retida", False):
                cartas_retidas.append(carta)
                print(f"📌 {carta.nome} foi retida na mão.")
            else:
                self.descarte.append(carta)
        self.mao = cartas_retidas

    def inicio_turno(self):
        super().inicio_turno()
        self.rerolls_disponiveis = 1
        # Compra cartas completando até 5 cartas na mão
        cartas_a_comprar = max(1, 5 - len(self.mao))
        self.comprar_cartas(cartas_a_comprar)
        for r in self.reliquias:
            if hasattr(r, "ao_iniciar_turno"):
                r.ao_iniciar_turno(self)
        print(f"\n🔔 {self.nome} iniciou o turno!")


    def clone(self):
        """Retorna uma cópia independente e completa do protagonista."""
        return copy.deepcopy(self)
