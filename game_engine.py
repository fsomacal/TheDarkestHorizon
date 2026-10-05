import random
import copy

from classes.protagonista import Protagonista
from classes.inimigo import Inimigo, gerar_inimigo
from classes.carta import Carta
from map_system import MapSystem
from blessings import OPCOES_BENCAOS, aplicar_bencao
from potions import obter_todas_as_pocoes

# Constantes de Estado
STATE_BLESSING = "blessing"
STATE_MAP = "map"
STATE_COMBAT = "combat"
STATE_REWARD = "reward"
STATE_CAMPFIRE = "campfire"
STATE_SHOP = "shop"
STATE_EVENT = "event"
STATE_VICTORY = "victory"
STATE_GAME_OVER = "game_over"


class GameState:
    """Estado desacoplado puro do jogo, sem nenhuma dependência gráfica."""

    def __init__(self, seed=None):
        self.seed = seed
        self.state = STATE_BLESSING
        self.protagonista = Protagonista("Herói")
        self.inimigo = None
        self.mapa = MapSystem(seed=seed)

        # Recompensas e Escolhas
        self.recompensas_cartas = []
        self.recompensas_ouro = 0

        # Loja
        self.loja_cartas = []
        self.loja_pocoes = []
        self.loja_reliquias = []
        self.custo_remocao_carta = 75

        # Eventos
        self.evento_atual = None
        self.ultimo_resultado_evento = ""


        # Estatísticas de Run
        self.andares_completados = 0
        self.combates_vencidos = 0
        self.dano_total_causado = 0
        self.dano_total_recebido = 0
        self.rerolls_usados_total = 0

    def clone(self):
        """Retorna uma cópia rápida e independente do estado para MCTS ou heurísticas."""
        return copy.deepcopy(self)


class GameEngine:
    """Controlador de regras e transições de estado desacoplado."""

    def __init__(self, state=None, seed=None, carregar_save=False, auto_save=False):
        self.state = state if state is not None else GameState(seed=seed)
        self.auto_save = auto_save
        if carregar_save and state is None:
            try:
                from save_system import carregar_baralho_salvo
                deck_salvo = carregar_baralho_salvo()
                if deck_salvo:
                    self.state.protagonista.baralho = deck_salvo
            except Exception:
                pass

    # ==========================================================
    # BÊNÇÃO INICIAL (ANDAR 0)
    # ==========================================================

    def escolher_bencao(self, bencao_id):
        """Aplica a bênção inicial e avança para o mapa."""
        if self.state.state != STATE_BLESSING:
            return False

        sucesso = aplicar_bencao(bencao_id, self.state.protagonista)
        if sucesso:
            if self.state.mapa.no_atual:
                self.state.mapa.no_atual.feito = True
            self.state.state = STATE_MAP
            return True
        return False

    # ==========================================================
    # MAPA
    # ==========================================================

    def obter_proximos_nos(self):
        return self.state.mapa.obter_proximos_nos_validos()

    def escolher_no_mapa(self, target_node_id):
        """Move o jogador para o nó selecionado e inicia o encontro apropriado."""
        if self.state.state != STATE_MAP:
            return False

        sucesso = self.state.mapa.avancar_para(target_node_id)
        if not sucesso:
            return False

        no = self.state.mapa.no_atual

        if no.tipo == "combate":
            self.iniciar_combate(dificuldade=no.dificuldade)
        elif no.tipo == "elite":
            self.iniciar_combate(dificuldade="elite")
        elif no.tipo == "boss":
            self.iniciar_combate(dificuldade="boss")
        elif no.tipo == "fogueira":
            self.state.state = STATE_CAMPFIRE
        elif no.tipo == "loja":
            self.iniciar_loja()
        elif no.tipo == "evento":
            self.iniciar_evento()
        else:
            self.iniciar_combate(dificuldade="normal")

        return True

    # ==========================================================
    # COMBATE
    # ==========================================================

    def iniciar_combate(self, dificuldade="normal"):
        self.state.inimigo = gerar_inimigo(dificuldade=dificuldade)
        p = self.state.protagonista

        p.recuperar_energia()
        p.bloqueio = 0

        # Reseta mão para o baralho e embaralha
        p.descarte.extend(p.mao)
        p.mao.clear()
        p.baralho.extend(p.descarte)
        p.descarte.clear()
        random.shuffle(p.baralho)

        # Inicia turno do protagonista e define intenção do inimigo
        p.ao_iniciar_combate(self.state.inimigo)
        p.inicio_turno()
        self.state.inimigo.definir_intencao(p)

        self.state.state = STATE_COMBAT


    def jogar_carta(self, carta_idx, alvo=None):
        """Joga a carta pelo índice na mão do protagonista."""
        if self.state.state != STATE_COMBAT:
            return False

        p = self.state.protagonista
        if carta_idx < 0 or carta_idx >= len(p.mao):
            return False

        carta = p.mao[carta_idx]
        if alvo is None:
            alvo = self.state.inimigo

        if p.energia < carta.custo_energia:
            return False

        dano_antes = getattr(alvo, "vida", 0)
        sucesso = p.jogar_carta(carta, alvo)

        if sucesso:
            dano_causado = dano_antes - getattr(alvo, "vida", 0)
            if dano_causado > 0:
                self.state.dano_total_causado += dano_causado

            # Verifica vitória imediata
            if not self.state.inimigo.esta_vivo():
                self.finalizar_combate(vitoria=True)

        return sucesso

    def usar_reroll(self):
        """Executa o Reroll gratuito de mão se disponível."""
        if self.state.state != STATE_COMBAT:
            return False
        sucesso = self.state.protagonista.usar_reroll()
        if sucesso:
            self.state.rerolls_usados_total += 1
        return sucesso

    def usar_pocao(self, slot_idx, alvo=None):
        if self.state.state != STATE_COMBAT:
            return False
        if alvo is None:
            alvo = self.state.inimigo
        return self.state.protagonista.usar_pocao(slot_idx, alvo)

    def encerrar_turno_jogador(self):
        """Finaliza o turno do jogador e processa o turno do inimigo."""
        if self.state.state != STATE_COMBAT:
            return False

        p = self.state.protagonista
        if hasattr(p, "finalizar_turno"):
            p.finalizar_turno()
        else:
            p.processar_status_fim_turno()
            p.descarte.extend(p.mao)
            p.mao.clear()

        # Executa turno do inimigo
        return self.executar_turno_inimigo()

    def executar_turno_inimigo(self):
        inimigo = self.state.inimigo
        p = self.state.protagonista

        if not inimigo.esta_vivo():
            self.finalizar_combate(vitoria=True)
            return True

        vida_antes = p.vida
        inimigo.executar_intencao(p)
        dano_tomado = vida_antes - p.vida
        if dano_tomado > 0:
            self.state.dano_total_recebido += dano_tomado

        # Checa derrota do jogador
        if not p.esta_vivo():
            self.state.state = STATE_GAME_OVER
            return False

        # Inicia novo turno do jogador
        if hasattr(inimigo, "inicio_turno"):
            inimigo.inicio_turno()
        inimigo.definir_intencao(p)
        p.inicio_turno()

        return True

    def finalizar_combate(self, vitoria=True):
        if not vitoria:
            self.state.state = STATE_GAME_OVER
            return

        p = self.state.protagonista
        p.ao_vencer_combate()

        self.state.combates_vencidos += 1
        self.state.andares_completados += 1
        no = self.state.mapa.no_atual

        if no:
            no.feito = True

        # Boss final vencido -> Vitória do Ato!
        if no and no.tipo == "boss":
            from relics import sortear_reliquia
            reliquia_boss = sortear_reliquia(raridade="Boss", reliquias_atuais=p.reliquias)
            if reliquia_boss:
                p.adicionar_reliquia(reliquia_boss)
            self.state.state = STATE_VICTORY
            return

        # Recompensas
        ouro_ganho = random.randint(15, 25)
        if no and no.tipo == "elite":
            ouro_ganho += random.randint(25, 45)
            from relics import sortear_reliquia
            reliquia_elite = sortear_reliquia(reliquias_atuais=p.reliquias)
            if reliquia_elite:
                p.adicionar_reliquia(reliquia_elite)

        self.state.protagonista.ouro += ouro_ganho
        self.state.recompensas_ouro = ouro_ganho
        self.gerar_recompensas_cartas()

        # Devolve mão, descarte e exílio ao baralho, purgando status temporários de combate (Queimadura)
        p.baralho = [c for c in p.baralho if c.nome != "Queimadura"]
        p.baralho.extend([c for c in p.mao if c.nome != "Queimadura"])
        p.baralho.extend([c for c in p.descarte if c.nome != "Queimadura"])
        if hasattr(p, "exilio"):
            p.baralho.extend([c for c in p.exilio if c.nome != "Queimadura"])
            p.exilio.clear()
        p.mao.clear()
        p.descarte.clear()
        p.bloqueio = 0
        p.forca = 0
        p.vulneravel = 0
        p.fraco = 0

        self.state.state = STATE_REWARD


    # ==========================================================
    # RECOMPENSAS
    # ==========================================================

    def gerar_recompensas_cartas(self):
        from cartas_pool import carregar_todas_as_cartas
        try:
            pool = carregar_todas_as_cartas()
        except Exception:
            pool = [
                Carta("Golpe Pesado", 2, dano=14, raridade="Incomum", tags=["BURST", "FINISHER"]),
                Carta("Muralha Protetora", 2, bloqueio=12, raridade="Incomum", tags=["BLOCK"]),
                Carta("Golpe Venenoso", 1, dano=5, raridade="Comum", tags=["POISON", "SCALING"])
            ]

        self.state.recompensas_cartas = [random.choice(pool).clone() for _ in range(3)]

    def escolher_recompensa_carta(self, carta_idx):
        """Adiciona a carta escolhida ao baralho ou pula (-1)."""
        if self.state.state != STATE_REWARD:
            return False

        if carta_idx is not None and 0 <= carta_idx < len(self.state.recompensas_cartas):
            carta_escolhida = self.state.recompensas_cartas[carta_idx]
            self.state.protagonista.adicionar_carta(carta_escolhida)

        self.state.recompensas_cartas.clear()
        self.state.state = STATE_MAP
        return True

    # ==========================================================
    # FOGUEIRA
    # ==========================================================

    def escolher_fogueira(self, acao="descansar", carta_idx=None):
        """
        Fogueira Ancestral:
        - Curar Vida ('descansar' ou 'curar'): recupera +30% da Vida Máxima.
        - Upar Carta ('aprimorar' ou 'upar'): melhora permanentemente a carta selecionada (+3 Dano/+3 Bloqueio/Buff).
        - Mantido 'meditar' para retrocompatibilidade de testes.
        """
        if self.state.state != STATE_CAMPFIRE:
            return False

        p = self.state.protagonista
        if acao in ["descansar", "curar", "curar_vida"]:
            cura = int(p.vida_maxima * 0.30)
            p.curar(cura)
        elif acao in ["aprimorar", "upar", "upar_carta"] and carta_idx is not None:
            if 0 <= carta_idx < len(p.baralho):
                p.baralho[carta_idx].aprimorar()
        elif acao == "meditar":
            p.alterar_sanidade(30)

        if self.state.mapa.no_atual:
            self.state.mapa.no_atual.feito = True
        self.state.state = STATE_MAP
        return True

    def finalizar_run(self, salvar=True):
        """Finaliza a run, consome metade do baralho e persiste no PC se salvar=True."""
        if self.state.state in [STATE_VICTORY, STATE_GAME_OVER]:
            if salvar:
                try:
                    from save_system import processar_e_salvar_fim_de_run
                    vitoria = (self.state.state == STATE_VICTORY)
                    andar = self.state.mapa.no_atual.andar if self.state.mapa.no_atual else 0
                    return processar_e_salvar_fim_de_run(
                        protagonista=self.state.protagonista,
                        vitoria=vitoria,
                        andar=andar,
                        dano_causado=self.state.dano_total_causado,
                        dano_recebido=self.state.dano_total_recebido
                    )
                except Exception as e:
                    print(f"⚠️ Erro ao salvar fim de run: {e}")
        return None

    # ==========================================================
    # LOJA
    # ==========================================================

    def iniciar_loja(self):
        from cartas_pool import carregar_todas_as_cartas
        from relics import sortear_reliquia
        try:
            pool = carregar_todas_as_cartas()
        except Exception:
            pool = [
                Carta("Golpe do Caos", 1, dano=10, raridade="Incomum", tags=["BURST"]),
                Carta("Bastião de Ferro", 1, bloqueio=9, raridade="Comum", tags=["BLOCK"])
            ]
        self.state.loja_cartas = [
            {"carta": random.choice(pool).clone(), "preco": random.randint(45, 75)}
            for _ in range(3)
        ]
        self.state.loja_pocoes = [
            {"pocao": p.clone(), "preco": random.randint(40, 60)}
            for p in random.sample(obter_todas_as_pocoes(), min(2, len(obter_todas_as_pocoes())))
        ]
        reliquia_loja = sortear_reliquia(reliquias_atuais=self.state.protagonista.reliquias)
        self.state.loja_reliquias = [
            {"reliquia": reliquia_loja, "preco": random.randint(140, 180)}
        ] if reliquia_loja else []

        self.state.state = STATE_SHOP

    def comprar_carta_loja(self, item_idx):
        if self.state.state != STATE_SHOP or item_idx >= len(self.state.loja_cartas):
            return False
        item = self.state.loja_cartas[item_idx]
        p = self.state.protagonista
        if p.ouro >= item["preco"]:
            p.ouro -= item["preco"]
            p.adicionar_carta(item["carta"])
            self.state.loja_cartas.pop(item_idx)
            return True
        return False

    def comprar_pocao_loja(self, item_idx):
        if self.state.state != STATE_SHOP or item_idx >= len(self.state.loja_pocoes):
            return False
        item = self.state.loja_pocoes[item_idx]
        p = self.state.protagonista
        if p.ouro >= item["preco"]:
            if p.adicionar_pocao(item["pocao"].clone()):
                p.ouro -= item["preco"]
                self.state.loja_pocoes.pop(item_idx)
                return True
        return False

    def comprar_reliquia_loja(self, item_idx):
        if self.state.state != STATE_SHOP or item_idx >= len(self.state.loja_reliquias):
            return False
        item = self.state.loja_reliquias[item_idx]
        p = self.state.protagonista
        if p.ouro >= item["preco"]:
            p.ouro -= item["preco"]
            p.adicionar_reliquia(item["reliquia"].clone())
            self.state.loja_reliquias.pop(item_idx)
            return True
        return False

    def remover_carta_loja(self, carta_idx):
        if self.state.state != STATE_SHOP:
            return False
        p = self.state.protagonista
        if p.ouro >= self.state.custo_remocao_carta and 0 <= carta_idx < len(p.baralho):
            p.ouro -= self.state.custo_remocao_carta
            p.baralho.pop(carta_idx)
            self.state.custo_remocao_carta += 25
            return True
        return False

    def sair_loja(self):
        if self.state.state == STATE_SHOP:
            if self.state.mapa.no_atual:
                self.state.mapa.no_atual.feito = True
            self.state.state = STATE_MAP
            return True
        return False

    # ==========================================================
    # EVENTOS NARRATIVOS
    # ==========================================================

    def iniciar_evento(self):
        from events import sortear_evento
        self.state.evento_atual = sortear_evento()
        self.state.ultimo_resultado_evento = ""
        self.state.state = STATE_EVENT

    def escolher_opcao_evento(self, opcao_idx):
        if self.state.state != STATE_EVENT or not self.state.evento_atual:
            return False

        evento = self.state.evento_atual
        if opcao_idx < 0 or opcao_idx >= len(evento.opcoes):
            return False

        opcao = evento.opcoes[opcao_idx]
        p = self.state.protagonista
        if not opcao.esta_disponivel(p):
            return False

        resultado = opcao.executar(p, self)
        self.state.ultimo_resultado_evento = resultado

        if self.state.mapa.no_atual:
            self.state.mapa.no_atual.feito = True

        self.state.state = STATE_MAP
        return True

