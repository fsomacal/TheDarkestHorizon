class Personagem:
    """
    Classe base para todos os seres do jogo (Protagonista e Inimigos).
    Gerencia atributos vitais, recursos, bloqueio e efeitos de status.
    """

    def __init__(self, nome, vida_maxima, energia_maxima):
        self.nome = nome
        self.vida_maxima = vida_maxima
        self.vida = vida_maxima
        self.energia_maxima = energia_maxima
        self.energia = energia_maxima
        self.bloqueio = 0
        self.forca = 0
        self.vulneravel = 0
        self.fraco = 0

    def calcular_dano_causado(self, dano_base):
        """
        Calcula o dano final causado considerando modificadores:
        - Força: aumenta o dano (+forca).
        - Fraco: reduz o dano causado em 25% (* 0.75).
        """
        dano = dano_base + self.forca
        if self.fraco > 0:
            dano = int(dano * 0.75)
        return max(0, dano)

    def atacar(self, alvo, dano_base):
        """
        Desfere um ataque contra o alvo, calculando os modificadores
        de Força e Fraco antes de aplicar o dano.
        """
        dano_final = self.calcular_dano_causado(dano_base)
        alvo.receber_dano(dano_final)
        return dano_final

    def receber_dano(self, dano):
        """
        Processa o dano recebido:
        - Vulnerável: aumenta o dano recebido em 50% (* 1.5).
        - Bloqueio: absorve dano antes da vida.
        """
        if self.vulneravel > 0:
            dano = int(dano * 1.5)
            print(f"💥 {self.nome} está Vulnerável! Dano recebido aumentado para {dano}.")

        dano_bloqueado = min(self.bloqueio, dano)
        self.bloqueio -= dano_bloqueado
        dano_real = dano - dano_bloqueado
        self.vida -= dano_real
        
        if self.vida < 0: 
            self.vida = 0
        print(f"{self.nome} recebeu {dano_real} de dano. (Bloqueio restante: {self.bloqueio})")

    def receber_dano_direto(self, dano):
        """Dano de sacrifício/custo de HP que ignora bloqueio e vulnerabilidade."""
        self.vida -= dano
        if self.vida < 0: 
            self.vida = 0
        print(f"{self.nome} pagou {dano} de Vida.")

    def ganhar_bloqueio(self, quantidade):
        self.bloqueio += quantidade
        print(f"{self.nome} ganhou {quantidade} de bloqueio.")

    def curar(self, quantidade):
        self.vida = min(self.vida + quantidade, self.vida_maxima)
        print(f"{self.nome} recuperou {quantidade} de vida.")

    def aplicar_forca(self, quantidade):
        self.forca += quantidade
        print(f"💪 {self.nome} ganhou {quantidade} de Força! (Total: {self.forca})")

    def aplicar_vulneravel(self, turnos):
        self.vulneravel += turnos
        print(f"💔 {self.nome} recebeu {turnos} turno(s) de Vulnerável! (Total: {self.vulneravel})")

    def aplicar_fraco(self, turnos):
        self.fraco += turnos
        print(f"🕸️ {self.nome} recebeu {turnos} turno(s) de Fraco! (Total: {self.fraco})")

    def gastar_energia(self, quantidade):
        if self.energia >= quantidade:
            self.energia -= quantidade
            return True
        return False

    def recuperar_energia(self):
        self.energia = self.energia_maxima

    def inicio_turno(self):
        """
        Prepara o personagem no início de seu turno:
        - Restaura energia máxima.
        - Zera o bloqueio acumulado da rodada anterior.
        - Reduz a duração de efeitos temporários (Vulnerável e Fraco) em 1.
        """
        self.recuperar_energia()
        self.bloqueio = 0

        # Reduz contadores de status temporários em 1 a cada turno
        if self.vulneravel > 0:
            self.vulneravel -= 1
        if self.fraco > 0:
            self.fraco -= 1

    def esta_vivo(self):
        return self.vida > 0

    def status(self):
        print(f"\n--- {self.nome} ---")
        extra_sanidade = f" | Sanidade: {self.sanidade}/{self.sanidade_max}" if hasattr(self, 'sanidade') else ""
        alerta_insano = " ⚠️ [INSANO]" if hasattr(self, 'esta_insano') and self.esta_insano() else ""
        print(f"Vida: {self.vida}/{self.vida_maxima}{extra_sanidade}{alerta_insano}")
        print(f"Energia: {self.energia}/{self.energia_maxima} | Bloqueio: {self.bloqueio}")
        
        status_ativos = []
        if self.forca != 0:
            status_ativos.append(f"Força: {self.forca:+d}")
        if self.vulneravel > 0:
            status_ativos.append(f"Vulnerável: {self.vulneravel}t")
        if self.fraco > 0:
            status_ativos.append(f"Fraco: {self.fraco}t")

        if status_ativos:
            print("Status: " + " | ".join(status_ativos))
        else:
            print("Status: Normal")

    def usar_carta(self, carta, alvo):
        return carta.usar(self, alvo)
