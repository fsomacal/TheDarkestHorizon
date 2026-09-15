import random
from classes.personagem import Personagem

class Inimigo(Personagem):
    def __init__(self, nome, vida_maxima, energia_maxima=3, dano_base=8, bloqueio_base=5):
        super().__init__(nome=nome, vida_maxima=vida_maxima, energia_maxima=energia_maxima)
        self.dano_base = dano_base
        self.bloqueio_base = bloqueio_base
        self.intencao = None
        self.turnos_ativos = 0

    def definir_intencao(self):
        # Comportamento padrão genérico
        tipo_acao = random.choice(["ataque", "defesa", "debuff"])
        if tipo_acao == "ataque":
            self.intencao = {"tipo": "ataque", "valor": self.dano_base, "nome": "Golpe Sombrio"}
        elif tipo_acao == "defesa":
            self.intencao = {"tipo": "defesa", "valor": self.bloqueio_base, "nome": "Barreira do Vazio"}
        elif tipo_acao == "debuff":
            tipo_debuff = random.choice(["vulneravel", "fraco"])
            self.intencao = {"tipo": "debuff", "debuff": tipo_debuff, "valor": 2, "nome": "Olhar Aterrorizante" if tipo_debuff == "vulneravel" else "Grito Enfraquecedor"}
        return self.intencao

    def obter_descricao_intencao(self):
        if not self.intencao:
            return "Nenhuma ação planejada."

        tipo = self.intencao["tipo"]
        if tipo == "ataque":
            dano_previsto = self.calcular_dano_causado(self.intencao["valor"])
            return f"⚔️ Atacar ({dano_previsto} dano)"
        elif tipo == "defesa":
            return f"🛡️ Defender ({self.intencao['valor']} bloqueio)"
        elif tipo == "debuff":
            debuff = self.intencao.get("debuff")
            if debuff == "vulneravel": return f"💀 Debuff (+Vulnerável)"
            if debuff == "fraco": return f"💀 Debuff (+Fraco)"
            return "💀 Debuff"
        elif tipo == "buff":
            buff = self.intencao.get("buff")
            if buff == "forca": return f"💪 Buff (+Força)"
            return "💪 Buff"
        elif tipo == "dano_sanidade":
            return f"🧠 Dano Mental ({self.intencao['valor']} sanidade)"
        
        return "Ação desconhecida."

    def executar_intencao(self, alvo):
        if not self.esta_vivo() or not self.intencao:
            return

        tipo = self.intencao["tipo"]
        nome_acao = self.intencao.get("nome", "Ação")
        print(f"\n👹 {self.nome} usou {nome_acao}:")

        if tipo == "ataque":
            self.atacar(alvo, self.intencao["valor"])
        elif tipo == "defesa":
            self.ganhar_bloqueio(self.intencao["valor"])
        elif tipo == "debuff":
            debuff = self.intencao["debuff"]
            turnos = self.intencao["valor"]
            if debuff == "vulneravel":
                alvo.aplicar_vulneravel(turnos)
            elif debuff == "fraco":
                alvo.aplicar_fraco(turnos)
        elif tipo == "buff":
            if self.intencao["buff"] == "forca":
                self.aplicar_forca(self.intencao["valor"])
        elif tipo == "dano_sanidade":
            print(f"Sussurros ecoam na mente de {alvo.nome}...")
            if hasattr(alvo, 'alterar_sanidade'):
                alvo.alterar_sanidade(-self.intencao["valor"])

        self.intencao = None
        self.turnos_ativos += 1


# --- SUBCLASSES DE INIMIGOS ---

class Cultista(Inimigo):
    def __init__(self):
        super().__init__("Cultista do Vazio", vida_maxima=45)
    
    def definir_intencao(self):
        # Cultista: Ganha força no turno 1, depois ataca sem parar
        if self.turnos_ativos == 0:
            self.intencao = {"tipo": "buff", "buff": "forca", "valor": 3, "nome": "Ritual Sombrio"}
        else:
            self.intencao = {"tipo": "ataque", "valor": 6, "nome": "Corte Fanático"}
        return self.intencao

class Rastejante(Inimigo):
    def __init__(self):
        super().__init__("Rastejante Sombrio", vida_maxima=35)
    
    def definir_intencao(self):
        # Alterna entre debuff fraco e ataques leves com defesa
        if self.turnos_ativos % 2 == 0:
            self.intencao = {"tipo": "debuff", "debuff": "fraco", "valor": 2, "nome": "Cuspir Veneno"}
        else:
            self.intencao = {"tipo": "ataque", "valor": 5, "nome": "Mordida Rápida"}
            self.ganhar_bloqueio(5) # Ação bônus de escudo
        return self.intencao

class GuardiaoElite(Inimigo):
    def __init__(self):
        super().__init__("Guardião da Ruína (Elite)", vida_maxima=90)
    
    def definir_intencao(self):
        # Elite: Sequência fixa pesada
        ciclo = self.turnos_ativos % 3
        if ciclo == 0:
            self.intencao = {"tipo": "defesa", "valor": 15, "nome": "Postura Inabalável"}
        elif ciclo == 1:
            self.intencao = {"tipo": "debuff", "debuff": "vulneravel", "valor": 2, "nome": "Esmagar Armadura"}
        else:
            self.intencao = {"tipo": "ataque", "valor": 18, "nome": "Golpe Devastador"}
        return self.intencao

class BossDevorador(Inimigo):
    def __init__(self):
        super().__init__("Devorador de Mentes (CHEFE)", vida_maxima=200)
    
    def definir_intencao(self):
        # Boss: Drena sanidade, bate forte, e se defende
        ciclo = self.turnos_ativos % 4
        if ciclo == 0:
            self.intencao = {"tipo": "dano_sanidade", "valor": 20, "nome": "Pesadelo Indescritível"}
        elif ciclo == 1:
            self.intencao = {"tipo": "ataque", "valor": 12, "nome": "Tentáculo Brutal"}
        elif ciclo == 2:
            self.intencao = {"tipo": "defesa", "valor": 20, "nome": "Carapaça Astral"}
        else:
            self.intencao = {"tipo": "ataque", "valor": 25, "nome": "Consumir Realidade"}
        return self.intencao

def gerar_inimigo(dificuldade="normal"):
    if dificuldade == "normal":
        return random.choice([Cultista(), Rastejante()])
    elif dificuldade == "elite":
        return GuardiaoElite()
    elif dificuldade == "boss":
        return BossDevorador()

