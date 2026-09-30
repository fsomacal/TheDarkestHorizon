import random
import copy


class Reliquia:
    """Classe base para relíquias com hooks no ciclo de vida do jogo."""

    def __init__(self, id_reliquia, nome, descricao, raridade="Comum"):
        self.id_reliquia = id_reliquia
        self.nome = nome
        self.descricao = descricao
        self.raridade = raridade

    def ao_obter(self, protagonista):
        """Disparado quando a relíquia é coletada pelo jogador."""
        pass

    def ao_iniciar_combate(self, protagonista, inimigo):
        """Disparado no início do combate."""
        pass

    def ao_iniciar_turno(self, protagonista):
        """Disparado no início de cada turno do jogador."""
        pass

    def ao_fim_turno(self, protagonista):
        """Disparado ao finalizar o turno do jogador."""
        pass

    def ao_jogar_carta(self, carta, protagonista, alvo):
        """Disparado sempre que uma carta é jogada com sucesso."""
        pass

    def ao_receber_dano(self, protagonista, dano_bruto):
        """Permite modificar ou absorver dano antes de ser aplicado. Retorna dano resultante."""
        return dano_bruto

    def ao_vencer_combate(self, protagonista):
        """Disparado ao vencer um combate."""
        pass

    def clone(self):
        return copy.deepcopy(self)

    def to_dict(self):
        return {
            "id": self.id_reliquia,
            "nome": self.nome,
            "descricao": self.descricao,
            "raridade": self.raridade
        }


class AmuletoDoAbismo(Reliquia):
    def __init__(self):
        super().__init__(
            "amuleto_do_abismo",
            "Amuleto do Abismo",
            "Começa todo combate com 6 de Bloqueio.",
            raridade="Comum"
        )

    def ao_iniciar_combate(self, protagonista, inimigo):
        protagonista.ganhar_bloqueio(6)
        print(f"🧿 {self.nome} concedeu 6 de Bloqueio inicial!")


class IdoloSemRosto(Reliquia):
    def __init__(self):
        super().__init__(
            "idolo_sem_rosto",
            "Ídolo Sem Rosto",
            "Se estiver com Sanidade <= 50, ganha +2 de Força no início de cada combate.",
            raridade="Incomum"
        )

    def ao_iniciar_combate(self, protagonista, inimigo):
        if getattr(protagonista, "sanidade", 100) <= 50:
            protagonista.aplicar_forca(2)
            print(f"🗿 {self.nome} ressoou com sua insanidade (+2 Força)!")


class AmpulhetaDaLoucura(Reliquia):
    def __init__(self):
        super().__init__(
            "ampulheta_da_loucura",
            "Ampulheta da Loucura",
            "No primeiro turno de cada combate, compra 1 carta adicional.",
            raridade="Incomum"
        )
        self.primeiro_turno = True

    def ao_iniciar_combate(self, protagonista, inimigo):
        self.primeiro_turno = True

    def ao_iniciar_turno(self, protagonista):
        if self.primeiro_turno:
            self.primeiro_turno = False
            protagonista.comprar_cartas(1)
            print(f"⏳ {self.nome} acelerou o tempo (+1 Carta comprada)!")


class TalonVampirico(Reliquia):
    def __init__(self):
        super().__init__(
            "talon_vampirico",
            "Tálon Vampírico",
            "Ao vencer um combate, recupera 5 de Vida.",
            raridade="Comum"
        )

    def ao_vencer_combate(self, protagonista):
        protagonista.curar(5)
        print(f"🩸 {self.nome} absorveu a essência do inimigo (+5 HP)!")


class FrascoDeNevoa(Reliquia):
    def __init__(self):
        super().__init__(
            "frasco_de_nevoa",
            "Frasco de Névoa",
            "O primeiro dano recebido em cada combate é reduzido em 50%.",
            raridade="Rara"
        )
        self.escudo_ativo = True

    def ao_iniciar_combate(self, protagonista, inimigo):
        self.escudo_ativo = True

    def ao_receber_dano(self, protagonista, dano_bruto):
        if self.escudo_ativo and dano_bruto > 0:
            self.escudo_ativo = False
            dano_reduzido = max(1, dano_bruto // 2)
            print(f"🌫️ {self.nome} dispersou parte do impacto ({dano_bruto} -> {dano_reduzido})!")
            return dano_reduzido
        return dano_bruto


class SinoDaAgonia(Reliquia):
    def __init__(self):
        super().__init__(
            "sino_da_agonia",
            "Sino da Agonia",
            "Concede +1 de Energia Máxima permanente, mas reduz 15 de Sanidade Máxima.",
            raridade="Boss"
        )

    def ao_obter(self, protagonista):
        protagonista.energia_maxima += 1
        protagonista.sanidade_max = max(20, protagonista.sanidade_max - 15)
        protagonista.sanidade = min(protagonista.sanidade, protagonista.sanidade_max)
        print(f"🔔 {self.nome}: +1 Energia Máxima, -15 Sanidade Máxima!")


class CrisolDePoder(Reliquia):
    def __init__(self):
        super().__init__(
            "crisol_de_poder",
            "Crisol de Poder",
            "Ao jogar uma carta de Ritual, ganha 4 de Bloqueio.",
            raridade="Incomum"
        )

    def ao_jogar_carta(self, carta, protagonista, alvo):
        if getattr(carta, "ritual", False):
            protagonista.ganhar_bloqueio(4)
            print(f"🔮 {self.nome} reagiu ao Ritual (+4 Bloqueio)!")


class BolsaDeOuroAntiga(Reliquia):
    def __init__(self):
        super().__init__(
            "bolsa_de_ouro_antiga",
            "Bolsa de Ouro Antiga",
            "Concede imediatamente +80 de Ouro ao ser obtida.",
            raridade="Comum"
        )

    def ao_obter(self, protagonista):
        protagonista.ouro += 80
        print(f"💰 {self.nome}: +80 Ouro!")


def obter_catalogo_reliquias():
    return [
        AmuletoDoAbismo(),
        IdoloSemRosto(),
        AmpulhetaDaLoucura(),
        TalonVampirico(),
        FrascoDeNevoa(),
        CrisolDePoder(),
        BolsaDeOuroAntiga(),
        SinoDaAgonia()
    ]


def sortear_reliquia(raridade=None, reliquias_atuais=None):
    """Sorteia uma relíquia não possuída pelo jogador."""
    catalogo = obter_catalogo_reliquias()
    ids_atuais = set()
    if reliquias_atuais:
        for r in reliquias_atuais:
            if isinstance(r, Reliquia):
                ids_atuais.add(r.id_reliquia)
            elif isinstance(r, str):
                ids_atuais.add(r.lower().replace(" ", "_"))

    candidatas = [r for r in catalogo if r.id_reliquia not in ids_atuais]
    if raridade:
        filtradas = [r for r in candidatas if r.raridade == raridade]
        if filtradas:
            candidatas = filtradas

    if not candidatas:
        return None
    return random.choice(candidatas).clone()


def obter_reliquia_por_id(relic_id):
    for r in obter_catalogo_reliquias():
        if r.id_reliquia == relic_id or r.nome == relic_id:
            return r.clone()
    return None
