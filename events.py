import random
from classes.carta import Carta, criar_ferimento
from potions import criar_pocao_sangue, criar_pocao_sanidade
from relics import sortear_reliquia


class OpcaoEvento:
    """Representa uma escolha dentro de um evento narrativo."""

    def __init__(self, texto, descricao_efeito, efeito_func, condicao_func=None):
        self.texto = texto
        self.descricao_efeito = descricao_efeito
        self.efeito_func = efeito_func
        self.condicao_func = condicao_func if condicao_func else (lambda p: True)

    def esta_disponivel(self, protagonista):
        return self.condicao_func(protagonista)

    def executar(self, protagonista, engine=None):
        return self.efeito_func(protagonista, engine)


class Evento:
    """Representa um evento com narrativa e opções de ramificação."""

    def __init__(self, id_evento, titulo, narrativa, opcoes):
        self.id_evento = id_evento
        self.titulo = titulo
        self.narrativa = narrativa
        self.opcoes = opcoes

    def clone(self):
        return Evento(self.id_evento, self.titulo, self.narrativa, list(self.opcoes))


# ==============================================================
# DEFINIÇÃO DOS EVENTOS NARRATIVOS
# ==============================================================

def criar_evento_altar_esquecido():
    def efeito_sangue(p, eng):
        dano = min(12, p.vida - 1)
        p.vida -= dano
        carta_rara = Carta(
            "Eclipse Devastador",
            2,
            dano=24,
            descricao="Causa 24 de Dano aterrorizante.",
            raridade="Rara",
            tags=["BURST", "FINISHER"]
        )
        p.adicionar_carta(carta_rara)
        return f"Você verteu {dano} de sangue no altar de obsidiana e recebeu {carta_rara.nome}!"

    def efeito_meditar(p, eng):
        p.ouro = max(0, p.ouro - 35)
        p.alterar_sanidade(25)
        return "Você ofertou 35 moedas ao silêncio do templo e recuperou 25 de Sanidade."

    def efeito_ignorar(p, eng):
        return "Você decide não perturbar as divindades adormecidas e segue adiante."

    return Evento(
        id_evento="altar_esquecido",
        titulo="O Altar Esquecido",
        narrativa=(
            "No coração de uma câmara em ruínas, repousa um monólito de obsidiana pulsando com luz carmesim. "
            "Inscrições arcaicas clamam por sacrifício ou tributos para aliviar a angústia da sua mente."
        ),
        opcoes=[
            OpcaoEvento(
                "Oferecer Sangue",
                "Perde 12 HP -> Recebe 1 Carta Rara (Eclipse Devastador)",
                efeito_sangue,
                condicao_func=lambda p: p.vida > 12
            ),
            OpcaoEvento(
                "Tributo de Ouro",
                "Custa 35 Ouro -> Recupera +25 de Sanidade",
                efeito_meditar,
                condicao_func=lambda p: p.ouro >= 35
            ),
            OpcaoEvento(
                "Afastar-se",
                "Não arriscar nada e partir.",
                efeito_ignorar
            )
        ]
    )


def criar_evento_escriba_louco():
    def efeito_ler(p, eng):
        p.alterar_sanidade(-25)
        reliquia = sortear_reliquia(raridade="Incomum", reliquias_atuais=p.reliquias)
        if not reliquia:
            reliquia = sortear_reliquia(reliquias_atuais=p.reliquias)
        if reliquia:
            p.adicionar_reliquia(reliquia)
            return f"As palavras proibidas queimam seus olhos (-25 Sanidade). Você desvendou o segredo de: {reliquia.nome}!"
        p.ouro += 60
        return "As palavras ecoam em sua mente (-25 Sanidade). Você encontrou 60 de Ouro entre as anotações."

    def efeito_purificar(p, eng):
        p.curar(15)
        return "Você queimou os pergaminhos malditos. O calor da chama aliviou suas dores (+15 HP)."

    def efeito_ignorar(p, eng):
        return "Você tapa os ouvidos aos murmúrios incoerentes e sai apressado."

    return Evento(
        id_evento="escriba_louco",
        titulo="O Escriba Despedaçado",
        narrativa=(
            "Um homem encapuzado rabisca freneticamente nas paredes com as próprias unhas ensanguentadas. "
            "Ele sussurra fórmulas cósmicas incompreensíveis, cercado por pergaminhos banhados em cera negra."
        ),
        opcoes=[
            OpcaoEvento(
                "Estudar o Conhecimento Proibido",
                "Perde 25 Sanidade -> Recebe 1 Relíquia Misteriosa",
                efeito_ler
            ),
            OpcaoEvento(
                "Queimar os Escritos Blasfemos",
                "Recupera +15 de Vida",
                efeito_purificar
            ),
            OpcaoEvento(
                "Ignorar os Murmúrios",
                "Seguir viagem sem interferir.",
                efeito_ignorar
            )
        ]
    )


def criar_evento_cripta_selada():
    def efeito_saquear(p, eng):
        p.ouro += 85
        ferimento = criar_ferimento()
        p.baralho.append(ferimento)
        return f"Você arrombou o sarcófago e pegou 85 de Ouro, mas contraiu uma maldição ({ferimento.nome})!"

    def efeito_respeito(p, eng):
        p.alterar_sanidade(15)
        return "Você fechou os olhos e prestou homenagem aos mortos. A paz momentânea restaurou 15 de Sanidade."

    def efeito_ignorar(p, eng):
        return "A sensação de olhos invisíveis o faz recuar cautelosamente."

    return Evento(
        id_evento="cripta_selada",
        titulo="A Cripta do Nobre Esquecido",
        narrativa=(
            "Um esquife esculpido em mármore cinzento repousa sobre um estrado enfeitado com joias decadentes. "
            "O selo parece intacto, guardando riquezas intocadas há séculos."
        ),
        opcoes=[
            OpcaoEvento(
                "Profanar a Tumba",
                "Recebe +85 de Ouro -> Adiciona 'Ferimento' (Maldição) ao seu Baralho",
                efeito_saquear
            ),
            OpcaoEvento(
                "Orar pelos Sepultados",
                "Recupera +15 de Sanidade",
                efeito_respeito
            ),
            OpcaoEvento(
                "Passar em Silêncio",
                "Evitar a ira do descanso eterno.",
                efeito_ignorar
            )
        ]
    )


def criar_evento_fonte_carmesim():
    def efeito_beber(p, eng):
        p.curar(25)
        p.alterar_sanidade(-15)
        return "A água com gosto de ferro ardeu em sua garganta (+25 HP, -15 Sanidade)!"

    def efeito_lavar(p, eng):
        p.alterar_sanidade(20)
        return "Você lavou o suor frio do rosto nas águas calmas (+20 Sanidade)."

    def efeito_frasco(p, eng):
        pocao = criar_pocao_sangue()
        if p.adicionar_pocao(pocao):
            return f"Você coletou a essência em um frasco ({pocao.nome})!"
        p.curar(10)
        return "Seus cintos de poção estavam cheios, então você bebeu um pouco (+10 HP)."

    return Evento(
        id_evento="fonte_carmesim",
        titulo="A Fonte das Lamentações",
        narrativa=(
            "Em uma gruta escura, um filete de líquido avermelhado jorra de uma gárgula partida. "
            "O líquido cheira a sândalo e cobre fresco. Lendas dizem que suas águas fecham feridas ao custo da lucidez."
        ),
        opcoes=[
            OpcaoEvento(
                "Beber Sofregamente",
                "Cura +25 HP -> Perde 15 de Sanidade",
                efeito_beber
            ),
            OpcaoEvento(
                "Lavar o Rosto",
                "Recupera +20 de Sanidade",
                efeito_lavar
            ),
            OpcaoEvento(
                "Engarrafar Amostra",
                "Ganha 1 Poção de Sangue",
                efeito_frasco
            )
        ]
    )


_EVENTOS_CRIADORES = {
    "altar_esquecido": criar_evento_altar_esquecido,
    "escriba_louco": criar_evento_escriba_louco,
    "cripta_selada": criar_evento_cripta_selada,
    "fonte_carmesim": criar_evento_fonte_carmesim,
}


def sortear_evento():
    """Retorna um evento narrativo aleatório pronto para interação."""
    return random.choice(list(_EVENTOS_CRIADORES.values()))()


def obter_evento_por_id(id_evento):
    criador = _EVENTOS_CRIADORES.get(id_evento)
    if criador:
        return criador()
    return None
