import random
import copy
from classes.personagem import Personagem
from classes.carta import criar_queimadura, criar_ferimento
from intent_system import Intent, IntentDeclaration


class Inimigo(Personagem):
    def __init__(self, nome, vida_maxima, energia_maxima=3, dano_base=8, bloqueio_base=5):
        super().__init__(nome=nome, vida_maxima=vida_maxima, energia_maxima=energia_maxima)
        self.dano_base = dano_base
        self.bloqueio_base = bloqueio_base
        self.intencao = None
        self.turnos_ativos = 0
        self.historico_acoes = []  # Regra anti-repetição

        # Fases de Vida
        self.em_frenesi = False
        self.usou_desespero = False

    def checar_fases(self):
        """Verifica limiares de vida (50% e 20%)."""
        pct_vida = self.vida / max(1, self.vida_maxima)
        if pct_vida <= 0.50 and not self.em_frenesi:
            self.em_frenesi = True
            self.dano_base += 3
            print(f"🔥 {self.nome} entrou em FRENESI! (+3 Dano Base)")

        if pct_vida <= 0.20 and not self.usou_desespero:
            self.usou_desespero = True
            return "desespero"
        return None

    def anti_repeticao_valida(self, tipo_acao):
        """Impede mais de 2 ações pesadas consecutivas."""
        if len(self.historico_acoes) >= 2:
            if self.historico_acoes[-1] == tipo_acao and self.historico_acoes[-2] == tipo_acao:
                return False
        return True

    def definir_intencao(self, jogador=None):
        """Gera a intenção para o próximo turno considerando contexto e regras."""
        fase = self.checar_fases()

        # Ação desesperada a <= 20% de HP
        if fase == "desespero":
            self.intencao = {
                "tipo": "defesa",
                "valor": 20,
                "nome": "Barreira do Desespero",
                "intent_enum": Intent.BLOCK
            }
            self.historico_acoes.append("defesa")
            return self.intencao

        # Leitura de contexto do jogador
        jogador_sem_bloqueio = (getattr(jogador, "bloqueio", 0) == 0) if jogador else False
        jogador_com_buffs = (getattr(jogador, "forca", 0) > 1) if jogador else False

        # Escolhe ação padrão inteligente
        opcoes = ["ataque", "defesa", "debuff"]
        if jogador_sem_bloqueio and self.anti_repeticao_valida("ataque"):
            opcoes.append("ataque")  # Prioriza ataque
        if jogador_com_buffs and self.anti_repeticao_valida("debuff"):
            opcoes.append("debuff")  # Prioriza enfraquecer o jogador

        # Filtra opções para não violar anti-repetição
        opcoes_validas = [op for op in opcoes if self.anti_repeticao_valida(op)]
        if not opcoes_validas:
            opcoes_validas = ["ataque" if self.historico_acoes[-1] != "ataque" else "defesa"]

        tipo_acao = random.choice(opcoes_validas)
        self.historico_acoes.append(tipo_acao)

        if tipo_acao == "ataque":
            dano = self.dano_base + (2 if self.em_frenesi else 0)
            self.intencao = {
                "tipo": "ataque",
                "valor": dano,
                "nome": "Golpe Sombrio",
                "intent_enum": Intent.ATTACK
            }
        elif tipo_acao == "defesa":
            self.intencao = {
                "tipo": "defesa",
                "valor": self.bloqueio_base,
                "nome": "Barreira do Vazio",
                "intent_enum": Intent.BLOCK
            }
        elif tipo_acao == "debuff":
            tipo_debuff = random.choice(["vulneravel", "fraco"])
            self.intencao = {
                "tipo": "debuff",
                "debuff": tipo_debuff,
                "valor": 2,
                "nome": "Olhar Aterrorizante" if tipo_debuff == "vulneravel" else "Grito Enfraquecedor",
                "intent_enum": Intent.DEBUFF
            }

        return self.intencao

    def obter_descricao_intencao(self):
        if not self.intencao:
            return "Nenhuma ação planejada."

        tipo = self.intencao.get("tipo")
        if tipo == "ataque":
            dano = self.calcular_dano_causado(self.intencao.get("valor", 0))
            desc = f"ATACAR ({dano} Dano)"
        elif tipo == "defesa":
            desc = f"DEFENDER (+{self.intencao.get('valor', 0)} Bloqueio)"
        elif tipo == "debuff":
            debuff = self.intencao.get("debuff", "")
            desc = f"DEBUFF (+{debuff.title()})"
        elif tipo == "buff":
            buff = self.intencao.get("buff", "")
            desc = f"BUFF (+{self.intencao.get('valor', 0)} {buff.title()})"
        elif tipo == "status":
            desc = f"INSERIR STATUS ({self.intencao.get('nome', 'Status')})"
        elif tipo == "dano_sanidade":
            desc = f"DANO MENTAL (-{self.intencao.get('valor', 0)} Sanidade)"
        else:
            desc = "Ação desconhecida."

        if self.intencao.get("bloqueio", 0) > 0 and tipo != "defesa":
            desc += f" + DEFESA (+{self.intencao['bloqueio']})"

        return desc

    def executar_intencao(self, alvo):
        if not self.esta_vivo() or not self.intencao:
            return

        tipo = self.intencao.get("tipo")
        nome_acao = self.intencao.get("nome", "Ação")
        print(f"\n👹 {self.nome} usou {nome_acao}:")

        if tipo == "ataque":
            self.atacar(alvo, self.intencao["valor"])
        elif tipo == "defesa":
            self.ganhar_bloqueio(self.intencao["valor"])
        elif tipo == "debuff":
            debuff = self.intencao.get("debuff")
            turnos = self.intencao.get("valor", 1)
            if debuff == "vulneravel":
                alvo.aplicar_vulneravel(turnos)
            elif debuff == "fraco":
                alvo.aplicar_fraco(turnos)
        elif tipo == "buff":
            if self.intencao.get("buff") == "forca":
                self.aplicar_forca(self.intencao["valor"])
        elif tipo == "status":
            # Poluição de baralho: insere Queimadura ou Ferimento no descarte do jogador
            status_tipo = self.intencao.get("status_tipo", "queimadura")
            carta_status = criar_queimadura() if status_tipo == "queimadura" else criar_ferimento()
            if hasattr(alvo, "descarte"):
                alvo.descarte.append(carta_status)
                print(f"🃏 {alvo.nome} recebeu uma carta de {carta_status.nome} no descarte!")
        elif tipo == "dano_sanidade":
            if hasattr(alvo, "alterar_sanidade"):
                alvo.alterar_sanidade(-self.intencao["valor"])

        # Se a intenção possui ganho de bloqueio acoplado
        if self.intencao.get("bloqueio", 0) > 0 and tipo != "defesa":
            self.ganhar_bloqueio(self.intencao["bloqueio"])

        self.intencao = None
        self.turnos_ativos += 1

    def clone(self):
        return copy.deepcopy(self)


# ==============================================================
# SUBCLASSES DE INIMIGOS
# ==============================================================

class Cultista(Inimigo):
    def __init__(self):
        super().__init__("Cultista do Vazio", vida_maxima=45, dano_base=6)

    def definir_intencao(self, jogador=None):
        self.checar_fases()
        if self.turnos_ativos == 0:
            self.intencao = {
                "tipo": "buff",
                "buff": "forca",
                "valor": 3,
                "nome": "Ritual Sombrio",
                "intent_enum": Intent.BUFF
            }
        elif self.em_frenesi and self.turnos_ativos % 3 == 0:
            # Poluição de baralho: lança Queimadura
            self.intencao = {
                "tipo": "status",
                "status_tipo": "queimadura",
                "nome": "Chamas do Fanático",
                "intent_enum": Intent.STATUS
            }
        else:
            self.intencao = {
                "tipo": "ataque",
                "valor": self.dano_base,
                "nome": "Corte Fanático",
                "intent_enum": Intent.ATTACK
            }
        self.historico_acoes.append(self.intencao["tipo"])
        return self.intencao


class Rastejante(Inimigo):
    def __init__(self):
        super().__init__("Rastejante Sombrio", vida_maxima=38, dano_base=6)

    def definir_intencao(self, jogador=None):
        self.checar_fases()
        if self.turnos_ativos % 2 == 0:
            self.intencao = {
                "tipo": "debuff",
                "debuff": "fraco",
                "valor": 2,
                "nome": "Cuspir Veneno",
                "intent_enum": Intent.DEBUFF
            }
        else:
            self.intencao = {
                "tipo": "ataque",
                "valor": self.dano_base,
                "bloqueio": 4,
                "nome": "Mordida Rápida",
                "intent_enum": Intent.ATTACK
            }
        self.historico_acoes.append(self.intencao["tipo"])
        return self.intencao


class GuardiaoElite(Inimigo):
    def __init__(self):
        super().__init__("Guardião da Ruína (Elite)", vida_maxima=95, dano_base=14, bloqueio_base=12)

    def definir_intencao(self, jogador=None):
        fase = self.checar_fases()
        if fase == "desespero":
            self.intencao = {
                "tipo": "ataque",
                "valor": 24,
                "nome": "Golpe do Tudo-ou-Nada",
                "intent_enum": Intent.ATTACK
            }
            self.historico_acoes.append("ataque")
            return self.intencao

        ciclo = self.turnos_ativos % 3
        if ciclo == 0:
            self.intencao = {
                "tipo": "defesa",
                "valor": self.bloqueio_base + (5 if self.em_frenesi else 0),
                "nome": "Postura Inabalável",
                "intent_enum": Intent.BLOCK
            }
        elif ciclo == 1:
            self.intencao = {
                "tipo": "debuff",
                "debuff": "vulneravel",
                "valor": 2,
                "nome": "Esmagar Armadura",
                "intent_enum": Intent.DEBUFF
            }
        else:
            self.intencao = {
                "tipo": "ataque",
                "valor": self.dano_base + (4 if self.em_frenesi else 0),
                "nome": "Golpe Devastador",
                "intent_enum": Intent.ATTACK
            }
        self.historico_acoes.append(self.intencao["tipo"])
        return self.intencao


class BossDevorador(Inimigo):
    def __init__(self):
        super().__init__("Devorador de Mentes (CHEFE)", vida_maxima=200, dano_base=15, bloqueio_base=18)
        self.fase_despertar = False

    def definir_intencao(self, jogador=None):
        fase = self.checar_fases()

        # Ativação épica da Fase 2: Despertar do Vazio (< 50% HP)
        if not self.fase_despertar and self.vida <= self.vida_maxima * 0.5:
            self.fase_despertar = True
            self.aplicar_forca(2)
            self.intencao = {
                "tipo": "buff",
                "buff": "forca",
                "valor": 2,
                "bloqueio": 18,
                "nome": "Despertar do Vazio",
                "intent_enum": Intent.BUFF
            }
            self.historico_acoes.append("buff")
            return self.intencao

        if fase == "desespero":
            self.intencao = {
                "tipo": "defesa",
                "valor": 30,
                "nome": "Carapaça do Infinito",
                "intent_enum": Intent.BLOCK
            }
            self.historico_acoes.append("defesa")
            return self.intencao

        # Ciclo da Fase 2 (Despertado)
        if self.fase_despertar:
            ciclo = self.turnos_ativos % 3
            if ciclo == 0:
                self.intencao = {
                    "tipo": "dano_sanidade",
                    "valor": 14,
                    "bloqueio": 10,
                    "nome": "Singularidade Abissal",
                    "intent_enum": Intent.DEBUFF
                }
            elif ciclo == 1:
                dano = self.dano_base + 6 + (4 if self.em_frenesi else 0)
                self.intencao = {
                    "tipo": "ataque",
                    "valor": dano,
                    "status_tipo": "queimadura",
                    "nome": "Invasão Cósmica",
                    "intent_enum": Intent.ATTACK
                }
            else:
                dano = self.dano_base + 10 + (4 if self.em_frenesi else 0)
                self.intencao = {
                    "tipo": "ataque",
                    "valor": dano,
                    "bloqueio": 8,
                    "nome": "Rasgar o Véu",
                    "intent_enum": Intent.ATTACK
                }
            self.historico_acoes.append(self.intencao["tipo"])
            return self.intencao

        # Ciclo da Fase 1 Padrão
        ciclo = self.turnos_ativos % 4
        if ciclo == 0:
            self.intencao = {
                "tipo": "dano_sanidade",
                "valor": 15,
                "nome": "Pesadelo Indescritível",
                "intent_enum": Intent.DEBUFF
            }
        elif ciclo == 1:
            dano = self.dano_base + (5 if self.em_frenesi else 0)
            self.intencao = {
                "tipo": "ataque",
                "valor": dano,
                "nome": "Tentáculo Brutal",
                "intent_enum": Intent.ATTACK
            }
        elif ciclo == 2:
            self.intencao = {
                "tipo": "status",
                "status_tipo": "queimadura",
                "nome": "Distorção Mental",
                "intent_enum": Intent.STATUS
            }
        else:
            dano = self.dano_base + 8 + (5 if self.em_frenesi else 0)
            self.intencao = {
                "tipo": "ataque",
                "valor": dano,
                "nome": "Consumir Realidade",
                "intent_enum": Intent.ATTACK
            }
        self.historico_acoes.append(self.intencao["tipo"])
        return self.intencao


class GuerreiroEsqueleto(Inimigo):
    """Guerreiro esqueleto balanceado com postura defensiva e contra-ataques."""
    def __init__(self):
        super().__init__("Guerreiro Esqueleto", vida_maxima=44, dano_base=7, bloqueio_base=8)

    def definir_intencao(self, jogador=None):
        self.checar_fases()
        ciclo = self.turnos_ativos % 3
        if ciclo == 0:
            self.intencao = {
                "tipo": "ataque",
                "valor": self.dano_base + (2 if self.em_frenesi else 0),
                "nome": "Golpe com Espada",
                "intent_enum": Intent.ATTACK
            }
        elif ciclo == 1:
            self.intencao = {
                "tipo": "defesa",
                "valor": self.bloqueio_base + (4 if self.em_frenesi else 0),
                "nome": "Erguer Escudo",
                "intent_enum": Intent.BLOCK
            }
        else:
            self.intencao = {
                "tipo": "ataque",
                "valor": self.dano_base - 1 + (2 if self.em_frenesi else 0),
                "bloqueio": 5,
                "nome": "Pancada com Escudo",
                "intent_enum": Intent.ATTACK
            }
        self.historico_acoes.append(self.intencao["tipo"])
        return self.intencao


class ArqueiroEsqueleto(Inimigo):
    """Arqueiro à distância que aplica enfraquecimento e tiros múltiplos."""
    def __init__(self):
        super().__init__("Arqueiro Esqueleto", vida_maxima=36, dano_base=8)

    def definir_intencao(self, jogador=None):
        self.checar_fases()
        if self.em_frenesi and self.turnos_ativos % 3 == 0:
            self.intencao = {
                "tipo": "status",
                "status_tipo": "queimadura",
                "nome": "Flecha em Chamas",
                "intent_enum": Intent.STATUS
            }
        elif self.turnos_ativos % 3 == 0:
            self.intencao = {
                "tipo": "debuff",
                "debuff": "fraco",
                "valor": 2,
                "nome": "Flecha Envenenada",
                "intent_enum": Intent.DEBUFF
            }
        elif self.turnos_ativos % 3 == 1:
            self.intencao = {
                "tipo": "ataque",
                "valor": self.dano_base + 2,
                "nome": "Tiro no Ponto Fraco",
                "intent_enum": Intent.ATTACK
            }
        else:
            self.intencao = {
                "tipo": "ataque",
                "valor": self.dano_base - 2,
                "bloqueio": 4,
                "nome": "Disparo Rápido",
                "intent_enum": Intent.ATTACK
            }
        self.historico_acoes.append(self.intencao["tipo"])
        return self.intencao


class LanceiroEsqueleto(Inimigo):
    """Lanceiro veloz que aplica vulnerabilidade e estocadas perfurantes."""
    def __init__(self):
        super().__init__("Lanceiro Esqueleto", vida_maxima=48, dano_base=8, bloqueio_base=6)

    def definir_intencao(self, jogador=None):
        self.checar_fases()
        ciclo = self.turnos_ativos % 3
        if ciclo == 0:
            self.intencao = {
                "tipo": "ataque",
                "valor": self.dano_base + (2 if self.em_frenesi else 0),
                "nome": "Estocada Firme",
                "intent_enum": Intent.ATTACK
            }
        elif ciclo == 1:
            self.intencao = {
                "tipo": "defesa",
                "valor": self.bloqueio_base + 2,
                "nome": "Barreira da Falange",
                "intent_enum": Intent.BLOCK
            }
        else:
            self.intencao = {
                "tipo": "debuff",
                "debuff": "vulneravel",
                "valor": 2,
                "nome": "Investida Penetrante",
                "intent_enum": Intent.DEBUFF
            }
        self.historico_acoes.append(self.intencao["tipo"])
        return self.intencao


class YamabushiElite(Inimigo):
    """Monge corvo místico elite que canaliza força e ataca a sanidade."""
    def __init__(self):
        super().__init__("Tengu Yamabushi (Elite)", vida_maxima=88, dano_base=13, bloqueio_base=10)

    def definir_intencao(self, jogador=None):
        fase = self.checar_fases()
        if fase == "desespero":
            self.intencao = {
                "tipo": "ataque",
                "valor": 22,
                "nome": "Julgamento Ascético",
                "intent_enum": Intent.ATTACK
            }
            self.historico_acoes.append("ataque")
            return self.intencao

        ciclo = self.turnos_ativos % 4
        if ciclo == 0:
            self.intencao = {
                "tipo": "buff",
                "buff": "forca",
                "valor": 2,
                "bloqueio": 8,
                "nome": "Meditação Mística",
                "intent_enum": Intent.BUFF
            }
        elif ciclo == 1:
            self.intencao = {
                "tipo": "ataque",
                "valor": self.dano_base + (3 if self.em_frenesi else 0),
                "nome": "Dança dos Ventos Cortantes",
                "intent_enum": Intent.ATTACK
            }
        elif ciclo == 2:
            self.intencao = {
                "tipo": "dano_sanidade",
                "valor": 12,
                "nome": "Grito da Montanha Sagrada",
                "intent_enum": Intent.DEBUFF
            }
        else:
            self.intencao = {
                "tipo": "ataque",
                "valor": self.dano_base + 4 + (3 if self.em_frenesi else 0),
                "nome": "Lâmina Espiritual",
                "intent_enum": Intent.ATTACK
            }
        self.historico_acoes.append(self.intencao["tipo"])
        return self.intencao


class LoboAncestralElite(Inimigo):
    """Lobisomem albino ancestral focado em velocidade, uivo e sangria."""
    def __init__(self):
        super().__init__("Lobo Ancestral Albino (Elite)", vida_maxima=92, dano_base=14, bloqueio_base=8)

    def definir_intencao(self, jogador=None):
        fase = self.checar_fases()
        if fase == "desespero":
            self.intencao = {
                "tipo": "ataque",
                "valor": 24,
                "nome": "Ira do Predador Alfa",
                "intent_enum": Intent.ATTACK
            }
            self.historico_acoes.append("ataque")
            return self.intencao

        ciclo = self.turnos_ativos % 4
        if ciclo == 0:
            self.intencao = {
                "tipo": "debuff",
                "debuff": "vulneravel",
                "valor": 2,
                "nome": "Uivo Aterrorizante",
                "intent_enum": Intent.DEBUFF
            }
        elif ciclo == 1:
            self.intencao = {
                "tipo": "ataque",
                "valor": self.dano_base + (3 if self.em_frenesi else 0),
                "bloqueio": 6,
                "nome": "Mordida Feroz",
                "intent_enum": Intent.ATTACK
            }
        elif ciclo == 2:
            self.intencao = {
                "tipo": "ataque",
                "valor": self.dano_base + 3 + (3 if self.em_frenesi else 0),
                "nome": "Garras Dilacerantes",
                "intent_enum": Intent.ATTACK
            }
        else:
            self.intencao = {
                "tipo": "status",
                "status_tipo": "queimadura",
                "nome": "Frenesi Sangrento",
                "intent_enum": Intent.STATUS
            }
        self.historico_acoes.append(self.intencao["tipo"])
        return self.intencao


def gerar_inimigo(dificuldade="normal"):
    if dificuldade == "normal":
        return random.choice([
            Cultista(),
            Rastejante(),
            GuerreiroEsqueleto(),
            ArqueiroEsqueleto(),
            LanceiroEsqueleto()
        ])
    elif dificuldade == "elite":
        return random.choice([
            GuardiaoElite(),
            YamabushiElite(),
            LoboAncestralElite()
        ])
    elif dificuldade == "boss":
        return BossDevorador()
    return Cultista()

