import random


class Carta:
    def __init__(
        self,
        nome,
        custo_energia,
        dano=0,
        bloqueio=0,
        custo_hp=0,
        sanidade_mod=0,
        ritual=False,
        descricao="",
        raridade="Comum",
        efeito_especial=None,
        exaustao=False,
        retida=False,
        ethereal=False,
        draw=0,
        discard=0,
        hits=1,
        vulneravel=0,
        fraco=0,
        forca=0,
        energia_extra=0,
        tags=None
    ):
        self.nome = nome
        self.custo_energia = custo_energia

        self.dano = dano
        self.bloqueio = bloqueio

        self.custo_hp = custo_hp
        self.sanidade_mod = sanidade_mod

        self.ritual = ritual
        self.descricao = descricao
        self.raridade = raridade

        self.efeito_especial = efeito_especial

        # Mecânicas estilo Slay the Spire
        self.exaustao = exaustao
        self.retida = retida
        self.ethereal = ethereal

        self.draw = draw
        self.discard = discard
        self.hits = hits

        self.vulneravel = vulneravel
        self.fraco = fraco
        self.forca = forca
        self.energia_extra = energia_extra

        # Tags e Sinergias
        if tags is not None:
            self.tags = list(tags)
        else:
            self.tags = []
            if dano > 0:
                self.tags.append("BURST")
            if bloqueio > 0:
                self.tags.append("BLOCK")
            if draw > 0:
                self.tags.append("DRAW")
            if exaustao:
                self.tags.append("EXHAUST")
            if forca > 0:
                self.tags.append("STRENGTH")
            if ritual or vulneravel > 0 or fraco > 0:
                self.tags.append("SCALING")

        self.aprimorada = False
        # Algumas cartas podem ganhar dano temporariamente
        self.dano_bonus = 0

    def usar(self, personagem, alvo):

        # =========================
        # VERIFICA CUSTOS
        # =========================

        if personagem.energia < self.custo_energia:
            print(f"❌ Energia insuficiente para {self.nome}!")
            return False

        if self.custo_hp > 0 and personagem.vida <= self.custo_hp:
            print(f"❌ HP insuficiente para {self.nome}!")
            return False

        # =========================
        # PAGAR CUSTOS
        # =========================

        personagem.gastar_energia(self.custo_energia)

        if self.custo_hp > 0:
            personagem.receber_dano_direto(self.custo_hp)

        if self.sanidade_mod != 0:
            if hasattr(personagem, "alterar_sanidade"):
                personagem.alterar_sanidade(self.sanidade_mod)

        # =========================
        # EFEITO ESPECIAL
        # =========================

        if self.efeito_especial:
            self._executar_efeito_especial(personagem, alvo)

        # =========================
        # DANO
        # =========================

        if self.dano > 0:

            dano_base = self.dano + self.dano_bonus

            multiplicador = 1.0

            if hasattr(personagem, "obter_multiplicador_dano_causado"):
                multiplicador = personagem.obter_multiplicador_dano_causado()

            for _ in range(self.hits):

                if hasattr(personagem, "calcular_dano_causado"):
                    dano = personagem.calcular_dano_causado(dano_base)
                else:
                    dano = dano_base

                dano = int(dano * multiplicador)

                alvo.receber_dano(max(0, dano))

        # =========================
        # BLOQUEIO
        # =========================

        if self.bloqueio > 0:
            personagem.ganhar_bloqueio(self.bloqueio)

        # =========================
        # STATUS NO INIMIGO
        # =========================

        if self.vulneravel > 0:
            if hasattr(alvo, "vulneravel"):
                alvo.vulneravel += self.vulneravel

        if self.fraco > 0:
            if hasattr(alvo, "fraco"):
                alvo.fraco += self.fraco

        # =========================
        # FORÇA
        # =========================

        if self.forca > 0:

            if hasattr(personagem, "forca"):
                personagem.forca += self.forca

        # =========================
        # COMPRAR CARTAS
        # =========================

        if self.draw > 0:

            if hasattr(personagem, "comprar_cartas"):
                personagem.comprar_cartas(self.draw)

        # =========================
        # DESCARTAR CARTAS
        # =========================

        if self.discard > 0:
            if hasattr(personagem, "descartar_cartas"):
                personagem.descartar_cartas(self.discard)
            elif hasattr(personagem, "mao") and hasattr(personagem, "descarte") and len(personagem.mao) > 0:
                for _ in range(min(self.discard, len(personagem.mao))):
                    carta_desc = personagem.mao.pop(0)
                    personagem.descarte.append(carta_desc)
                    print(f"🗑️ {personagem.nome} descartou {carta_desc.nome}.")

        # =========================
        # ENERGIA EXTRA
        # =========================

        if self.energia_extra > 0:
            personagem.energia += self.energia_extra

        print(f"✨ {personagem.nome} usou {self.nome}.")

        if self.exaustao:
            print(f"🔥 {self.nome} foi exaurida.")

        return True

    def _executar_efeito_especial(self, atacante, alvo):

        efeito = self.efeito_especial

        # ==================================================
        # DANO BASEADO NO HP
        # ==================================================

        if efeito == "pct_hp_atual":

            dano = max(1, int(alvo.vida * 0.15))

            alvo.receber_dano(dano)

        elif efeito == "hp_perdido":

            hp_perdido = atacante.vida_maxima - atacante.vida

            dano = max(1, int(hp_perdido * 0.6))

            alvo.receber_dano(dano)

        elif efeito == "execucao":

            porcentagem = alvo.vida / alvo.vida_maxima

            if porcentagem <= 0.30:
                alvo.receber_dano(35)
                print("☠️ EXECUÇÃO!")
            else:
                alvo.receber_dano(8)

        # ==================================================
        # SANIDADE
        # ==================================================

        elif efeito == "sanidade_perdida":

            if hasattr(atacante, "sanidade"):

                perdida = 100 - atacante.sanidade

                alvo.receber_dano(max(1, perdida))

        elif efeito == "sanidade_para_bloqueio":

            if hasattr(atacante, "sanidade"):

                perdida = 100 - atacante.sanidade

                atacante.ganhar_bloqueio(perdida)

        elif efeito == "sanidade_para_dano":

            if hasattr(atacante, "sanidade"):

                atual = atacante.sanidade

                atacante.alterar_sanidade(-atual)

                alvo.receber_dano(int(atual * 1.5))

        # ==================================================
        # CURA
        # ==================================================

        elif efeito == "lifesteal":
            dano_calculado = self.dano if self.dano > 0 else 6
            cura = max(1, dano_calculado // 2)
            atacante.curar(cura)
            if self.dano == 0:
                alvo.receber_dano(dano_calculado)
            print(f"🩸 Dreno de Vida: recuperou {cura} HP!")

        elif efeito == "cura_condicional":

            if hasattr(alvo, "vulneravel") and alvo.vulneravel > 0:
                atacante.curar(10)
                print("🩸 Alvo vulnerável: cura adicional!")

            else:
                atacante.curar(3)

        # ==================================================
        # RANDOM
        # ==================================================

        elif efeito == "dano_random":

            dano = random.randint(3, 25)

            alvo.receber_dano(dano)

            print(f"🎲 Roleta causou {dano} de dano!")

        elif efeito == "caos":

            dano = random.randint(5, 40)

            sanidade = random.randint(1, 15)

            alvo.receber_dano(dano)

            atacante.alterar_sanidade(-sanidade)

            print(
                f"☠️ CAOS: {dano} dano / "
                f"-{sanidade} sanidade"
            )

        # ==================================================
        # MULTI HIT
        # ==================================================

        elif efeito == "multi_hit":

            for i in range(4):

                dano = random.randint(2, 5)

                alvo.receber_dano(dano)

                print(f"🗡️ Hit {i + 1}: {dano}")

        elif efeito == "furia":

            for i in range(6):

                dano = 4

                alvo.receber_dano(dano)

        # ==================================================
        # ESCUDO → DANO
        # ==================================================

        elif efeito == "escudo_para_dano":

            dano = atacante.bloqueio

            atacante.bloqueio = 0

            alvo.receber_dano(dano)

            print(
                f"🛡️➡️⚔️ {dano} de bloqueio convertido em dano!"
            )

        # ==================================================
        # BLOQUEIO BASEADO EM ENERGIA
        # ==================================================

        elif efeito == "bloqueio_energia":

            bloqueio = atacante.energia * 5

            atacante.ganhar_bloqueio(bloqueio)

        # ==================================================
        # COMPRAR E DESCARTAR
        # ==================================================

        elif efeito == "comprar":

            if hasattr(atacante, "comprar_cartas"):

                atacante.comprar_cartas(2)

        elif efeito == "descartar_mao":

            if hasattr(atacante, "descartar_mao"):

                atacante.descartar_mao()

        # ==================================================
        # ENERGIA
        # ==================================================

        elif efeito == "energia":

            atacante.energia += 2

            print("⚡ +2 Energia!")

        elif efeito == "energia_por_hp":

            hp_perdido = atacante.vida_maxima - atacante.vida

            energia = hp_perdido // 10

            atacante.energia += energia

            print(f"🩸 +{energia} Energia pelo HP perdido!")

        # ==================================================
        # STATUS
        # ==================================================

        elif efeito == "dobrar_status":

            if hasattr(alvo, "vulneravel"):
                alvo.vulneravel *= 2

            if hasattr(alvo, "fraco"):
                alvo.fraco *= 2

        elif efeito == "status_random":

            if hasattr(alvo, "vulneravel"):
                alvo.vulneravel += random.randint(1, 3)

            if hasattr(alvo, "fraco"):
                alvo.fraco += random.randint(1, 3)

        # ==================================================
        # SANIDADE ALTA / BAIXA
        # ==================================================

        elif efeito == "mente_saudavel":

            if atacante.sanidade >= 70:

                atacante.curar(12)

            else:

                atacante.ganhar_bloqueio(12)

        elif efeito == "insano":

            if atacante.sanidade <= 30:

                alvo.receber_dano(25)

                atacante.energia += 1

                print("🧠 ESTADO INSANO!")

            else:

                alvo.receber_dano(8)

        # ==================================================
        # ÚLTIMA CARTA
        # ==================================================

        elif efeito == "eco":

            if hasattr(atacante, "ultima_carta"):

                ultima = atacante.ultima_carta

                if ultima and ultima != self:

                    print(f"🔄 Eco de {ultima.nome}!")

                    ultima.usar(atacante, alvo)

        # ==================================================
        # APAGÃO
        # ==================================================

        elif efeito == "apocalipse":

            dano = 60

            alvo.receber_dano(dano)

            atacante.receber_dano_direto(
                max(1, atacante.vida // 2)
            )

            atacante.alterar_sanidade(-40)

    def exibir_info(self):

        cor = {
            "Comum": "⚪",
            "Incomum": "🔵",
            "Rara": "🟡"
        }.get(self.raridade, "⚪")

        extras = []

        if self.exaustao:
            extras.append("🔥 Exaure")

        if self.retida:
            extras.append("📌 Retida")

        if self.ethereal:
            extras.append("👻 Etérea")

        extra_texto = ""

        if extras:
            extra_texto = " | " + " ".join(extras)

        return (
            f"{cor} [{self.raridade}] "
            f"{self.nome} "
            f"(Custo: {self.custo_energia}E) - "
            f"{self.descricao}{extra_texto}"
        )

    def aprimorar(self):
        """Aprimora permanentemente os atributos da carta."""
        if self.aprimorada:
            return False

        self.aprimorada = True
        self.nome += "+"
        if self.dano > 0:
            self.dano += 3
        if self.bloqueio > 0:
            self.bloqueio += 3
        if self.vulneravel > 0:
            self.vulneravel += 1
        if self.fraco > 0:
            self.fraco += 1
        if self.forca > 0:
            self.forca += 1
        if self.draw > 0:
            self.draw += 1
        if self.custo_energia > 1 and self.dano == 0 and self.bloqueio == 0:
            self.custo_energia = max(0, self.custo_energia - 1)
        self.descricao = f"{self.descricao} (Aprimorada)"
        return True

    def clone(self):
        """Retorna uma cópia independente da carta."""
        import copy
        return copy.deepcopy(self)

    def to_dict(self):
        """Serializa a carta em um dicionário para o sistema de save."""
        return {
            "nome": self.nome,
            "custo_energia": self.custo_energia,
            "dano": self.dano,
            "bloqueio": self.bloqueio,
            "custo_hp": self.custo_hp,
            "sanidade_mod": self.sanidade_mod,
            "ritual": self.ritual,
            "descricao": self.descricao,
            "raridade": self.raridade,
            "efeito_especial": self.efeito_especial,
            "exaustao": self.exaustao,
            "retida": self.retida,
            "ethereal": self.ethereal,
            "draw": self.draw,
            "discard": self.discard,
            "hits": self.hits,
            "vulneravel": self.vulneravel,
            "fraco": self.fraco,
            "forca": self.forca,
            "energia_extra": self.energia_extra,
            "tags": list(self.tags),
            "aprimorada": getattr(self, "aprimorada", False),
        }

    @classmethod
    def from_dict(cls, dados):
        """Reconstrói uma instância de Carta a partir de um dicionário serializado."""
        c = cls(
            nome=dados.get("nome", "Golpe Básico"),
            custo_energia=dados.get("custo_energia", 1),
            dano=dados.get("dano", 0),
            bloqueio=dados.get("bloqueio", 0),
            custo_hp=dados.get("custo_hp", 0),
            sanidade_mod=dados.get("sanidade_mod", 0),
            ritual=dados.get("ritual", False),
            descricao=dados.get("descricao", ""),
            raridade=dados.get("raridade", "Comum"),
            efeito_especial=dados.get("efeito_especial", None),
            exaustao=dados.get("exaustao", False),
            retida=dados.get("retida", False),
            ethereal=dados.get("ethereal", False),
            draw=dados.get("draw", 0),
            discard=dados.get("discard", 0),
            hits=dados.get("hits", 1),
            vulneravel=dados.get("vulneravel", 0),
            fraco=dados.get("fraco", 0),
            forca=dados.get("forca", 0),
            energia_extra=dados.get("energia_extra", 0),
            tags=dados.get("tags", []),
        )
        c.aprimorada = dados.get("aprimorada", False)
        return c


def criar_queimadura():
    """Carta de status que causa dano ao fim do turno se estiver na mão."""
    return Carta(
        "Queimadura",
        custo_energia=1,
        dano=0,
        bloqueio=0,
        descricao="No fim do turno na mão, sofre 2 de dano.",
        raridade="Comum",
        tags=["STATUS"]
    )


def criar_ferimento():
    """Carta de status inútil que polui a mão do jogador."""
    return Carta(
        "Ferimento",
        custo_energia=1,
        dano=0,
        bloqueio=0,
        descricao="Injogável. Polui a mão até ser descartada.",
        raridade="Comum",
        tags=["STATUS"]
    )