import enum

class Intent(enum.Enum):
    ATTACK = "attack"
    BLOCK = "block"
    BUFF = "buff"
    DEBUFF = "debuff"
    STATUS = "status"
    CURSE = "curse"
    NONE = "none"


class IntentDeclaration:
    """Declaração estruturada da intenção de um inimigo."""

    def __init__(self, tipo, valor=0, nome="Ação", detalhe="", card_status=None):
        self.tipo = tipo if isinstance(tipo, Intent) else Intent(tipo)
        self.valor = valor
        self.nome = nome
        self.detalhe = detalhe
        self.card_status = card_status

    def obter_descricao(self, enemy=None):
        if self.tipo == Intent.ATTACK:
            dano = self.valor
            if enemy and hasattr(enemy, "calcular_dano_causado"):
                dano = enemy.calcular_dano_causado(self.valor)
            return f"ATACAR ({dano} Dano)"
        elif self.tipo == Intent.BLOCK:
            return f"DEFENDER (+{self.valor} Bloqueio)"
        elif self.tipo == Intent.DEBUFF:
            return f"DEBUFF (+{self.detalhe.title()})" if self.detalhe else "DEBUFF"
        elif self.tipo == Intent.BUFF:
            return f"BUFF (+{self.valor} {self.detalhe.title()})" if self.detalhe else f"BUFF (+{self.valor})"
        elif self.tipo == Intent.STATUS or self.tipo == Intent.CURSE:
            return f"INSERIR STATUS ({self.nome})"
        return "AGUARDANDO"

    def to_dict(self):
        return {
            "tipo": self.tipo.value,
            "valor": self.valor,
            "nome": self.nome,
            "detalhe": self.detalhe,
            "card_status": self.card_status
        }
