class Pocao:
    """Representa uma poção consumível durante o combate."""

    def __init__(self, nome, descricao, efeito_tipo, valor):
        self.nome = nome
        self.descricao = descricao
        self.efeito_tipo = efeito_tipo  # "cura", "bloqueio", "dano"
        self.valor = valor

    def usar(self, protagonista, alvo=None):
        """Aplica o efeito da poção."""
        if self.efeito_tipo == "cura":
            protagonista.curar(self.valor)
            print(f"🧪 {protagonista.nome} usou {self.nome} e curou {self.valor} HP!")
            return True
        elif self.efeito_tipo == "bloqueio":
            protagonista.ganhar_bloqueio(self.valor)
            print(f"🧪 {protagonista.nome} usou {self.nome} e ganhou {self.valor} Bloqueio!")
            return True
        elif self.efeito_tipo == "sanidade":
            if hasattr(protagonista, "alterar_sanidade"):
                protagonista.alterar_sanidade(self.valor)
                print(f"🧪 {protagonista.nome} usou {self.nome} e recuperou {self.valor} de Sanidade!")
                return True
        elif self.efeito_tipo == "dano" and alvo is not None:
            if hasattr(alvo, "receber_dano"):
                alvo.receber_dano(self.valor)
            else:
                alvo.vida = max(0, alvo.vida - self.valor)
            print(f"🧪 {self.nome} causou {self.valor} de dano a {getattr(alvo, 'nome', 'Alvo')}!")
            return True
        return False

    def clone(self):
        return Pocao(self.nome, self.descricao, self.efeito_tipo, self.valor)


def criar_pocao_sangue():
    return Pocao("Poção de Sangue", "Recupera 20 de Vida.", "cura", 20)


def criar_pocao_escudo():
    return Pocao("Poção de Escudo", "Ganha 12 de Bloqueio.", "bloqueio", 12)


def criar_pocao_dano():
    return Pocao("Poção de Dano", "Causa 20 de Dano a um alvo.", "dano", 20)


def criar_pocao_sanidade():
    return Pocao("Elixir da Clareza", "Restaura 30 de Sanidade.", "sanidade", 30)


def obter_todas_as_pocoes():
    return [
        criar_pocao_sangue(),
        criar_pocao_escudo(),
        criar_pocao_dano(),
        criar_pocao_sanidade()
    ]

