class Carta:
    def __init__(self, nome, custo_energia, dano=0, bloqueio=0, custo_hp=0, sanidade_mod=0, ritual=False, descricao="", raridade="Comum"):
        self.nome = nome
        self.custo_energia = custo_energia
        self.dano = dano
        self.bloqueio = bloqueio
        self.custo_hp = custo_hp
        self.sanidade_mod = sanidade_mod
        self.ritual = ritual
        self.descricao = descricao
        self.raridade = raridade

    def usar(self, personagem, alvo):
        # Verifica custo de Energia e HP
        if personagem.energia < self.custo_energia:
            print(f"Energia insuficiente para {self.nome}!")
            return False
        
        if self.custo_hp > 0 and personagem.vida <= self.custo_hp:
            print(f"HP insuficiente para pagar o sacrifício de {self.nome}!")
            return False

        # Aplica os custos
        personagem.gastar_energia(self.custo_energia)
        if self.custo_hp > 0:
            personagem.receber_dano_direto(self.custo_hp)
            
        if hasattr(personagem, 'alterar_sanidade'):
            personagem.alterar_sanidade(self.sanidade_mod)

        multiplicador_dano = 1.5 if hasattr(personagem, 'esta_insano') and personagem.esta_insano() else 1.0

        if self.dano > 0:
            dano_total = int((self.dano + personagem.forca) * multiplicador_dano)
            alvo.receber_dano(dano_total)

        if self.bloqueio > 0:
            personagem.ganhar_bloqueio(self.bloqueio)

        print(f"✨ {personagem.nome} usou {self.nome}.")
        return True

    def exibir_info(self):
        cor = {"Comum": "⚪", "Incomum": "🔵", "Rara": "🟡"}.get(self.raridade, "⚪")
        return f"{cor} [{self.raridade}] {self.nome} (Custo: {self.custo_energia}E) - {self.descricao}"
