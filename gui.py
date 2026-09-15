import sys
import pygame
import random

from classes.protagonista import Protagonista
from classes.inimigo import gerar_inimigo
from classes.carta import Carta

try:
    from cartas_pool import carregar_todas_as_cartas
    pool_de_cartas = carregar_todas_as_cartas()
except (ImportError, ModuleNotFoundError):
    pool_de_cartas = [
        Carta("Golpe Padrão", custo_energia=1, dano=6,
              descricao="Causa 6 de Dano.", raridade="Comum"),
        Carta("Defesa", custo_energia=1, bloqueio=5,
              descricao="Ganha 5 de Bloqueio.", raridade="Comum")
    ]


# ==============================================================
# CONFIGURAÇÃO
# ==============================================================

pygame.init()

WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("The Darkest Horizon")
clock = pygame.time.Clock()


# ==============================================================
# CORES
# ==============================================================

BG = (13, 14, 20)
PANEL = (25, 27, 38)
PANEL_2 = (32, 34, 48)
CARD = (35, 37, 51)
CARD_HOVER = (53, 56, 74)

WHITE = (240, 240, 245)
GRAY = (155, 160, 175)
DARK_GRAY = (70, 73, 88)

RED = (210, 60, 65)
RED_DARK = (105, 35, 42)
GREEN = (65, 190, 105)
BLUE = (65, 135, 235)
PURPLE = (145, 80, 205)
GOLD = (235, 190, 65)
ORANGE = (225, 125, 55)
CYAN = (65, 190, 200)

RARITY_COLORS = {
    "Comum": (150, 155, 170),
    "Incomum": BLUE,
    "Rara": GOLD
}


# ==============================================================
# FONTES
# ==============================================================

try:
    font_tiny = pygame.font.SysFont("consolas", 13)
    font_small = pygame.font.SysFont("consolas", 16)
    font_medium = pygame.font.SysFont("consolas", 20)
    font_large = pygame.font.SysFont("consolas", 30, bold=True)
    font_title = pygame.font.SysFont("consolas", 46, bold=True)
except Exception:
    font_tiny = pygame.font.Font(None, 18)
    font_small = pygame.font.Font(None, 22)
    font_medium = pygame.font.Font(None, 28)
    font_large = pygame.font.Font(None, 38)
    font_title = pygame.font.Font(None, 56)


# ==============================================================
# ESTADOS
# ==============================================================

STATE_START = 0
STATE_MAP = 1
STATE_COMBAT_PLAYER = 2
STATE_COMBAT_ENEMY = 3
STATE_REWARD = 4
STATE_CAMPFIRE = 5
STATE_GAME_OVER = 6
STATE_VICTORY = 7


# ==============================================================
# FUNÇÕES AUXILIARES
# ==============================================================

def draw_round_rect(surface, color, rect, radius=12, outline=None, width=0):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if outline is not None:
        pygame.draw.rect(surface, outline, rect, width, border_radius=radius)


def draw_button(text, x, y, w, h, hover=False, enabled=True):
    rect = pygame.Rect(x, y, w, h)

    if not enabled:
        color = (43, 45, 55)
        text_color = (100, 103, 115)
        border = (70, 72, 82)
    else:
        color = (68, 71, 88) if hover else (48, 50, 65)
        text_color = WHITE
        border = (115, 118, 135)

    draw_round_rect(screen, color, rect, 9, border, 2)
    img = font_small.render(text, True, text_color)
    screen.blit(img, img.get_rect(center=rect.center))
    return rect


# ==============================================================
# GAME STATE
# ==============================================================

class GameState:
    def __init__(self):
        self.state = STATE_START
        self.protagonista = Protagonista("Herói")
        self.inimigo = None

        # Deck inicial
        for _ in range(3):
            self.protagonista.adicionar_carta(
                Carta("Golpe Padrão", 1, dano=6,
                      descricao="Causa 6 de Dano.", raridade="Comum")
            )

        for _ in range(3):
            self.protagonista.adicionar_carta(
                Carta("Defesa", 1, bloqueio=5,
                      descricao="Ganha 5 de Bloqueio.", raridade="Comum")
            )

        # Mapa
        self.map_nodes = [
            {"tipo": "combate", "dificuldade": "normal", "feito": False},
            {"tipo": "fogueira", "feito": False},
            {"tipo": "combate", "dificuldade": "elite", "feito": False},
            {"tipo": "fogueira", "feito": False},
            {"tipo": "combate", "dificuldade": "boss", "feito": False},
        ]

        self.current_node_index = 0

        self.msg_flutuante = ""
        self.msg_timer = 0

        self.recompensas = []
        self.reward_generated = False

        # Feedback visual
        self.hovered_card = None
        self.last_played = None

        # Turno do inimigo sem travar a janela
        self.enemy_turn_timer = 0

    # ----------------------------------------------------------
    # Texto
    # ----------------------------------------------------------

    def mostrar_mensagem(self, texto, frames=90):
        self.msg_flutuante = texto
        self.msg_timer = frames

    def render_text(self, surface, text, font, color, x, y,
                    center=False, max_width=None):

        if max_width is None:
            img = font.render(str(text), True, color)
            rect = img.get_rect()
            rect.center = (x, y) if center else rect.center
            if not center:
                rect.topleft = (x, y)
            surface.blit(img, rect)
            return

        words = str(text).split()
        lines = []
        line = ""

        for word in words:
            test = (line + " " + word).strip()
            if font.size(test)[0] <= max_width:
                line = test
            else:
                if line:
                    lines.append(line)
                line = word

        if line:
            lines.append(line)

        line_height = font.get_height() + 2

        for i, current in enumerate(lines):
            img = font.render(current, True, color)
            if center:
                rect = img.get_rect(center=(x, y + i * line_height))
            else:
                rect = img.get_rect(topleft=(x, y + i * line_height))
            surface.blit(img, rect)

    # ----------------------------------------------------------
    # Barras
    # ----------------------------------------------------------

    def draw_bar(self, surface, x, y, w, h,
                 current, maximum, color, label=""):

        maximum = max(1, maximum)
        ratio = max(0.0, min(1.0, current / maximum))

        pygame.draw.rect(surface, (48, 50, 62), (x, y, w, h),
                         border_radius=5)

        pygame.draw.rect(
            surface, color,
            (x, y, int(w * ratio), h),
            border_radius=5
        )

        pygame.draw.rect(
            surface, (95, 97, 112),
            (x, y, w, h), 2,
            border_radius=5
        )

        if label:
            self.render_text(
                surface,
                label,
                font_tiny,
                WHITE,
                x + w // 2,
                y + h // 2,
                center=True
            )

    # ----------------------------------------------------------
    # Status
    # ----------------------------------------------------------

    def draw_status_chips(self, entity, x, y, max_width=300):

        chips = []

        vulnerable = getattr(entity, "vulneravel", 0)
        weak = getattr(entity, "fraco", 0)
        strength = getattr(entity, "forca", 0)
        block = getattr(entity, "bloqueio", 0)

        if vulnerable > 0:
            chips.append(("VUL " + str(vulnerable), ORANGE))

        if weak > 0:
            chips.append(("FRA " + str(weak), CYAN))

        if strength > 0:
            chips.append(("FOR " + str(strength), RED))

        if block > 0:
            chips.append(("BLQ " + str(block), BLUE))

        if not chips:
            return

        cursor_x = x
        cursor_y = y

        for text, color in chips:
            width = font_tiny.size(text)[0] + 16

            if cursor_x + width > x + max_width:
                cursor_x = x
                cursor_y += 25

            rect = pygame.Rect(cursor_x, cursor_y, width, 21)
            draw_round_rect(screen, color, rect, 8)
            self.render_text(
                screen, text, font_tiny,
                WHITE, rect.centerx, rect.centery, center=True
            )

            cursor_x += width + 5

    # ----------------------------------------------------------
    # HUD
    # ----------------------------------------------------------

    def render_hud(self):
        # Top bar
        pygame.draw.rect(screen, PANEL, (0, 0, WIDTH, 105))

        # ---------------- PLAYER ----------------
        draw_round_rect(
            screen, PANEL_2,
            pygame.Rect(20, 15, 380, 75),
            12,
            (55, 58, 75), 2
        )

        self.render_text(
            screen,
            self.protagonista.nome,
            font_medium,
            WHITE,
            35,
            25
        )

        hp = getattr(self.protagonista, "vida", 0)
        hp_max = getattr(self.protagonista, "vida_maxima", 1)

        self.draw_bar(
            screen, 35, 52, 205, 22,
            hp, hp_max, RED,
            f"HP {hp}/{hp_max}"
        )

        san = getattr(self.protagonista, "sanidade", 0)
        san_max = getattr(self.protagonista, "sanidade_max", 100)

        self.draw_bar(
            screen, 250, 52, 115, 22,
            san, san_max, PURPLE,
            f"SAN {san}"
        )

        block = getattr(self.protagonista, "bloqueio", 0)

        self.render_text(
            screen,
            f"🛡 {block}",
            font_small,
            BLUE,
            35,
            80
        )

        # ---------------- ENERGY ----------------
        max_energy = getattr(self.protagonista, "energia_maxima", 3)
        energy = getattr(self.protagonista, "energia", 0)

        for i in range(max_energy):
            cx = 205 + i * 31
            cy = 77

            color = BLUE if i < energy else (50, 55, 70)

            pygame.draw.circle(screen, color, (cx, cy), 10)
            pygame.draw.circle(screen, (105, 110, 130),
                               (cx, cy), 10, 1)

        self.render_text(
            screen,
            f"{energy}/{max_energy}",
            font_tiny,
            WHITE,
            315,
            78
        )

        # ---------------- ENEMY ----------------
        if self.inimigo:

            draw_round_rect(
                screen, (44, 25, 30),
                pygame.Rect(WIDTH - 400, 15, 380, 75),
                12,
                (85, 50, 55), 2
            )

            self.render_text(
                screen,
                self.inimigo.nome,
                font_medium,
                WHITE,
                WIDTH - 385,
                25
            )

            hp = getattr(self.inimigo, "vida", 0)
            hp_max = getattr(self.inimigo, "vida_maxima", 1)

            self.draw_bar(
                screen,
                WIDTH - 385,
                52,
                205,
                22,
                hp,
                hp_max,
                RED,
                f"HP {hp}/{hp_max}"
            )

            block = getattr(self.inimigo, "bloqueio", 0)

            self.render_text(
                screen,
                f"BLQ {block}",
                font_small,
                BLUE,
                WIDTH - 165,
                52
            )

            self.draw_status_chips(
                self.inimigo,
                WIDTH - 385,
                80,
                350
            )

            # Intenção visual
            intencao = self.inimigo.obter_descricao_intencao()

            for emoji in ["⚔️", "🛡️", "💀", "💪", "🧠"]:
                intencao = intencao.replace(emoji, "")

            self.render_text(
                screen,
                "INTENÇÃO: " + intencao.strip(),
                font_tiny,
                GOLD,
                WIDTH - 385,
                102
            )

    # ----------------------------------------------------------
    # Carta
    # ----------------------------------------------------------

    def draw_card(self, carta, x, y, width=158, height=205,
                  hover=False, disabled=False):

        rarity = getattr(carta, "raridade", "Comum")
        border_color = RARITY_COLORS.get(rarity, GRAY)

        if disabled:
            base_color = (27, 29, 39)
            border_color = (65, 67, 78)
        elif hover:
            base_color = CARD_HOVER
        else:
            base_color = CARD

        lift = 20 if hover else 0

        rect = pygame.Rect(
            x,
            y - lift,
            width,
            height
        )

        draw_round_rect(
            screen,
            base_color,
            rect,
            12,
            border_color,
            3
        )

        # faixa de tipo/raridade
        pygame.draw.rect(
            screen,
            border_color,
            (rect.left, rect.top, rect.width, 6),
            border_radius=5
        )

        # custo
        pygame.draw.circle(
            screen,
            BLUE if not disabled else (55, 60, 72),
            (rect.left + 25, rect.top + 28),
            19
        )

        custo = getattr(carta, "custo_energia", 0)

        self.render_text(
            screen, str(custo),
            font_medium,
            WHITE,
            rect.left + 25,
            rect.top + 28,
            center=True
        )

        # Nome
        self.render_text(
            screen,
            getattr(carta, "nome", "Carta"),
            font_small,
            WHITE,
            rect.centerx,
            rect.top + 63,
            center=True,
            max_width=width - 18
        )

        # Dano / defesa
        dano = getattr(carta, "dano", 0)
        bloqueio = getattr(carta, "bloqueio", 0)
        hits = getattr(carta, "hits", 1)

        stat_y = rect.top + 91

        if dano > 0:
            dano_text = f"⚔ {dano}"

            if hits > 1:
                dano_text += f" x{hits}"

            self.render_text(
                screen,
                dano_text,
                font_small,
                RED,
                rect.left + 15,
                stat_y
            )

        if bloqueio > 0:
            self.render_text(
                screen,
                f"🛡 {bloqueio}",
                font_small,
                BLUE,
                rect.left + 85,
                stat_y
            )

        # Tags
        tags = []

        if getattr(carta, "exaustao", False):
            tags.append(("EXAURE", ORANGE))

        if getattr(carta, "retida", False):
            tags.append(("RETIDA", GOLD))

        if getattr(carta, "ethereal", False):
            tags.append(("ETÉREA", PURPLE))

        if getattr(carta, "ritual", False):
            tags.append(("RITUAL", RED))

        tag_y = stat_y + 24
        tag_x = rect.left + 10

        for tag, color in tags:
            tw = font_tiny.size(tag)[0] + 10

            if tag_x + tw > rect.right - 5:
                tag_x = rect.left + 10
                tag_y += 20

            tag_rect = pygame.Rect(tag_x, tag_y, tw, 17)

            draw_round_rect(
                screen, color, tag_rect, 6
            )

            self.render_text(
                screen,
                tag,
                font_tiny,
                WHITE,
                tag_rect.centerx,
                tag_rect.centery,
                center=True
            )

            tag_x += tw + 5

        # Descrição
        desc_y = rect.top + 143

        self.render_text(
            screen,
            getattr(carta, "descricao", ""),
            font_tiny,
            GRAY,
            rect.centerx,
            desc_y,
            center=True,
            max_width=width - 18
        )

        return rect

    # ----------------------------------------------------------
    # Tooltip de carta
    # ----------------------------------------------------------

    def draw_card_tooltip(self, carta, mouse_x, mouse_y):

        tooltip_w = 310
        tooltip_h = 170

        x = mouse_x + 15
        y = mouse_y - tooltip_h - 10

        if x + tooltip_w > WIDTH:
            x = WIDTH - tooltip_w - 10

        if y < 110:
            y = mouse_y + 20

        rect = pygame.Rect(x, y, tooltip_w, tooltip_h)

        draw_round_rect(
            screen,
            (18, 20, 28),
            rect,
            10,
            RARITY_COLORS.get(
                getattr(carta, "raridade", "Comum"),
                GRAY
            ),
            2
        )

        self.render_text(
            screen,
            getattr(carta, "nome", "Carta"),
            font_medium,
            WHITE,
            x + 15,
            y + 12
        )

        self.render_text(
            screen,
            f"{getattr(carta, 'raridade', 'Comum')} • "
            f"{getattr(carta, 'custo_energia', 0)} Energia",
            font_tiny,
            GRAY,
            x + 15,
            y + 39
        )

        yy = y + 65

        extras = []

        if getattr(carta, "dano", 0):
            extras.append(f"Dano: {carta.dano}")

        if getattr(carta, "bloqueio", 0):
            extras.append(f"Bloqueio: {carta.bloqueio}")

        if getattr(carta, "draw", 0):
            extras.append(f"Compra: {carta.draw}")

        if getattr(carta, "vulneravel", 0):
            extras.append(f"Vulnerável: +{carta.vulneravel}")

        if getattr(carta, "fraco", 0):
            extras.append(f"Fraco: +{carta.fraco}")

        if getattr(carta, "forca", 0):
            extras.append(f"Força: +{carta.forca}")

        if getattr(carta, "custo_hp", 0):
            extras.append(f"Custo HP: {carta.custo_hp}")

        if getattr(carta, "sanidade_mod", 0):
            extras.append(f"Sanidade: {carta.sanidade_mod:+}")

        if getattr(carta, "energia_extra", 0):
            extras.append(f"Energia extra: +{carta.energia_extra}")

        for item in extras[:4]:
            self.render_text(
                screen,
                item,
                font_tiny,
                WHITE,
                x + 15,
                yy
            )
            yy += 18

        self.render_text(
            screen,
            getattr(carta, "descricao", ""),
            font_tiny,
            GRAY,
            x + 155,
            y + 66,
            max_width=140
        )

    # ----------------------------------------------------------
    # Mapa
    # ----------------------------------------------------------

    def render_map(self):

        self.render_text(
            screen,
            "MAPA DA RUÍNA",
            font_title,
            WHITE,
            WIDTH // 2,
            60,
            center=True
        )

        self.render_text(
            screen,
            "Escolha seu próximo destino",
            font_small,
            GRAY,
            WIDTH // 2,
            102,
            center=True
        )

        line_y = 220

        # Conexões
        for i in range(len(self.map_nodes) - 1):
            x1 = 150 + i * 225
            x2 = 150 + (i + 1) * 225

            pygame.draw.line(
                screen,
                (70, 73, 90),
                (x1, line_y),
                (x2, line_y),
                4
            )

        for i, node in enumerate(self.map_nodes):

            x = 150 + i * 225
            y = line_y

            if node["feito"]:
                color = GREEN
            elif i == self.current_node_index:
                color = GOLD
            else:
                color = DARK_GRAY

            pygame.draw.circle(screen, (20, 21, 29), (x, y), 43)
            pygame.draw.circle(screen, color, (x, y), 38, 5)

            tipo = node["tipo"]

            simbolo = {
                "combate": "⚔",
                "fogueira": "🔥"
            }.get(tipo, "?")

            self.render_text(
                screen,
                simbolo,
                font_large,
                color,
                x,
                y - 2,
                center=True
            )

            nome = tipo.upper()

            if "dificuldade" in node:
                nome += "\n" + node["dificuldade"].upper()

            self.render_text(
                screen,
                nome.replace("\n", " "),
                font_tiny,
                WHITE,
                x,
                y + 58,
                center=True
            )

        # Painel de progresso
        draw_round_rect(
            screen,
            PANEL,
            pygame.Rect(350, 390, 500, 120),
            12,
            (60, 63, 80), 2
        )

        self.render_text(
            screen,
            f"Ato 1   •   Nó {self.current_node_index + 1}/"
            f"{len(self.map_nodes)}",
            font_medium,
            WHITE,
            WIDTH // 2,
            420,
            center=True
        )

        self.render_text(
            screen,
            "Prepare-se para o próximo encontro.",
            font_small,
            GRAY,
            WIDTH // 2,
            455,
            center=True
        )

        btn = draw_button(
            "Avançar",
            WIDTH // 2 - 100,
            600,
            200,
            52,
            hover=pygame.Rect(
                WIDTH // 2 - 100, 600, 200, 52
            ).collidepoint(pygame.mouse.get_pos()),
            enabled=self.current_node_index < len(self.map_nodes)
        )

        return btn

    # ----------------------------------------------------------
    # Recompensas
    # ----------------------------------------------------------

    def gerar_recompensas(self):

        comuns = [c for c in pool_de_cartas
                  if getattr(c, "raridade", "Comum") == "Comum"]

        incomuns = [c for c in pool_de_cartas
                    if getattr(c, "raridade", "") == "Incomum"]

        raras = [c for c in pool_de_cartas
                 if getattr(c, "raridade", "") == "Rara"]

        self.recompensas = []

        candidatos = []

        for _ in range(3):

            chance = random.randint(1, 100)

            if chance <= 10 and raras:
                candidatos.append(random.choice(raras))
            elif chance <= 40 and incomuns:
                candidatos.append(random.choice(incomuns))
            elif comuns:
                candidatos.append(random.choice(comuns))
            else:
                candidatos.append(random.choice(pool_de_cartas))

        self.recompensas = candidatos

    # ----------------------------------------------------------
    # Limpar combate
    # ----------------------------------------------------------

    def finalizar_encontro(self):
        self.protagonista.forca = 0
        self.protagonista.vulneravel = 0
        self.protagonista.fraco = 0
        self.protagonista.bloqueio = 0

        # Devolve a mão ao descarte
        if hasattr(self.protagonista, "descarte"):
            self.protagonista.descarte.extend(
                getattr(self.protagonista, "mao", [])
            )

        if hasattr(self.protagonista, "mao"):
            self.protagonista.mao.clear()

        if hasattr(self.protagonista, "baralho") and hasattr(
            self.protagonista, "descarte"
        ):
            self.protagonista.baralho.extend(
                self.protagonista.descarte
            )
            self.protagonista.descarte.clear()


# ==============================================================
# INÍCIO
# ==============================================================

def render_start(game):

    # Fundo com vinheta simples
    screen.fill(BG)

    for i in range(8):
        alpha_rect = pygame.Rect(
            100 - i * 10,
            100 - i * 6,
            WIDTH - 200 + i * 20,
            HEIGHT - 200 + i * 12
        )
        pygame.draw.rect(
            screen,
            (17 + i * 2, 18 + i * 2, 27 + i * 2),
            alpha_rect,
            2
        )

    game.render_text(
        screen,
        "THE DARKest HORIZON".upper(),
        font_title,
        WHITE,
        WIDTH // 2,
        225,
        center=True
    )

    game.render_text(
        screen,
        "SANIDADE • SACRIFÍCIO • CAOS",
        font_medium,
        PURPLE,
        WIDTH // 2,
        285,
        center=True
    )

    game.render_text(
        screen,
        "Uma descida onde cada carta pode ser sua salvação",
        font_small,
        GRAY,
        WIDTH // 2,
        325,
        center=True
    )

    btn_rect = pygame.Rect(
        WIDTH // 2 - 135, 430, 270, 58
    )

    btn = draw_button(
        "INICIAR DESCIDA",
        btn_rect.x,
        btn_rect.y,
        btn_rect.w,
        btn_rect.h,
        hover=btn_rect.collidepoint(pygame.mouse.get_pos())
    )

    return btn


# ==============================================================
# COMBATE
# ==============================================================

def render_combat_player(game):

    game.render_hud()

    # Área central
    draw_round_rect(
        screen,
        (19, 20, 28),
        pygame.Rect(30, 125, WIDTH - 60, 250),
        15,
        (43, 45, 58),
        2
    )

    if game.inimigo:

        # Inimigo no centro
        enemy_x = WIDTH // 2
        enemy_y = 230

        pygame.draw.circle(
            screen,
            (75, 30, 38),
            (enemy_x, enemy_y),
            75
        )

        pygame.draw.circle(
            screen,
            RED,
            (enemy_x, enemy_y),
            68,
            4
        )

        game.render_text(
            screen,
            game.inimigo.nome[:12],
            font_medium,
            WHITE,
            enemy_x,
            enemy_y,
            center=True
        )

        game.draw_status_chips(
            game.inimigo,
            enemy_x - 150,
            enemy_y + 82,
            300
        )

    # Mensagem de turno
    game.render_text(
        screen,
        "SEU TURNO",
        font_medium,
        GOLD,
        WIDTH // 2,
        145,
        center=True
    )

    # Painel de informações do deck
    deck = getattr(game.protagonista, "baralho", [])
    descarte = getattr(game.protagonista, "descarte", [])

    game.render_text(
        screen,
        f"BARALHO {len(deck)}",
        font_tiny,
        GRAY,
        45,
        390
    )

    game.render_text(
        screen,
        f"DESCARTE {len(descarte)}",
        font_tiny,
        GRAY,
        45,
        410
    )

    # Botão encerrar
    end_rect = pygame.Rect(
        WIDTH - 210, HEIGHT - 72, 175, 48
    )

    btn_end = draw_button(
        "ENCERRAR TURNO",
        end_rect.x,
        end_rect.y,
        end_rect.w,
        end_rect.h,
        hover=end_rect.collidepoint(pygame.mouse.get_pos())
    )

    # Mão
    mao = getattr(game.protagonista, "mao", [])
    num_cartas = len(mao)

    card_w = 158
    gap = 12

    total_w = num_cartas * card_w + max(0, num_cartas - 1) * gap
    start_x = max(25, (WIDTH - total_w) // 2)

    hovered = None
    mouse = pygame.mouse.get_pos()

    for i, carta in enumerate(mao):

        x = start_x + i * (card_w + gap)

        custo = getattr(carta, "custo_energia", 0)
        energia = getattr(game.protagonista, "energia", 0)

        disabled = energia < custo

        rect = game.draw_card(
            carta,
            x,
            HEIGHT - 285,
            width=card_w,
            height=205,
            hover=False,
            disabled=disabled
        )

        hit_rect = rect.copy()

        # A área clicável inclui a carta normal sem o lift
        normal_rect = pygame.Rect(
            x,
            HEIGHT - 285,
            card_w,
            205
        )

        if normal_rect.collidepoint(mouse):
            hovered = carta

    # Redesenha a carta hovered por cima
    if hovered is not None:

        index = mao.index(hovered)

        x = start_x + index * (card_w + gap)

        energia = getattr(game.protagonista, "energia", 0)

        disabled = energia < getattr(
            hovered, "custo_energia", 0
        )

        game.draw_card(
            hovered,
            x,
            HEIGHT - 285,
            width=card_w,
            height=205,
            hover=True,
            disabled=disabled
        )

        game.draw_card_tooltip(
            hovered,
            mouse[0],
            mouse[1]
        )

        game.hovered_card = hovered
    else:
        game.hovered_card = None

    return btn_end


def render_enemy_turn(game):

    game.render_hud()

    draw_round_rect(
        screen,
        (25, 17, 22),
        pygame.Rect(
            280, 210, WIDTH - 560, 230
        ),
        18,
        RED_DARK,
        2
    )

    game.render_text(
        screen,
        "TURNO DO INIMIGO",
        font_title,
        RED,
        WIDTH // 2,
        270,
        center=True
    )

    game.render_text(
        screen,
        "O inimigo está preparando seu próximo movimento...",
        font_small,
        GRAY,
        WIDTH // 2,
        320,
        center=True
    )

    # Barra de progresso da ação
    ratio = max(0, min(1, game.enemy_turn_timer / 45))

    pygame.draw.rect(
        screen,
        (50, 45, 55),
        (430, 370, 340, 14),
        border_radius=7
    )

    pygame.draw.rect(
        screen,
        RED,
        (430, 370, int(340 * (1 - ratio)), 14),
        border_radius=7
    )


# ==============================================================
# MAIN LOOP
# ==============================================================

def run_game():

    game = GameState()
    running = True

    while running:

        mouse_pos = pygame.mouse.get_pos()
        clicked = False

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    clicked = True

        # ======================================================
        # START
        # ======================================================

        if game.state == STATE_START:

            btn = render_start(game)

            if clicked and btn.collidepoint(mouse_pos):
                game.state = STATE_MAP

        # ======================================================
        # MAP
        # ======================================================

        elif game.state == STATE_MAP:

            screen.fill(BG)

            btn = game.render_map()

            if clicked and btn.collidepoint(mouse_pos):

                if game.current_node_index < len(game.map_nodes):

                    node = game.map_nodes[
                        game.current_node_index
                    ]

                    if node["tipo"] == "combate":

                        game.inimigo = gerar_inimigo(
                            node["dificuldade"]
                        )

                        game.protagonista.recuperar_energia()
                        game.protagonista.bloqueio = 0

                        # Reseta a mão
                        if hasattr(game.protagonista, "descarte"):
                            game.protagonista.descarte.extend(
                                game.protagonista.mao
                            )

                        game.protagonista.mao.clear()

                        if not game.protagonista.baralho:
                            game.protagonista.baralho = (
                                game.protagonista.descarte.copy()
                            )
                            game.protagonista.descarte.clear()

                        random.shuffle(game.protagonista.baralho)

                        game.protagonista.inicio_turno()
                        game.inimigo.definir_intencao()

                        game.state = STATE_COMBAT_PLAYER

                    elif node["tipo"] == "fogueira":

                        game.state = STATE_CAMPFIRE

                else:
                    game.state = STATE_VICTORY

        # ======================================================
        # CAMPFIRE
        # ======================================================

        elif game.state == STATE_CAMPFIRE:

            screen.fill(BG)
            game.render_hud()

            game.render_text(
                screen,
                "FOGUEIRA",
                font_title,
                GOLD,
                WIDTH // 2,
                205,
                center=True
            )

            game.render_text(
                screen,
                "Escolha como preparar seu corpo e sua mente.",
                font_small,
                GRAY,
                WIDTH // 2,
                250,
                center=True
            )

            rest_rect = pygame.Rect(
                WIDTH // 2 - 260, 330, 220, 80
            )

            medit_rect = pygame.Rect(
                WIDTH // 2 + 40, 330, 220, 80
            )

            btn_rest = draw_button(
                "DESCANSAR",
                rest_rect.x,
                rest_rect.y,
                rest_rect.w,
                rest_rect.h,
                hover=rest_rect.collidepoint(mouse_pos)
            )

            btn_medit = draw_button(
                "MEDITAR",
                medit_rect.x,
                medit_rect.y,
                medit_rect.w,
                medit_rect.h,
                hover=medit_rect.collidepoint(mouse_pos)
            )

            game.render_text(
                screen,
                "+30% HP",
                font_small,
                RED,
                rest_rect.centerx,
                rest_rect.bottom + 18,
                center=True
            )

            game.render_text(
                screen,
                "+40 SAN",
                font_small,
                PURPLE,
                medit_rect.centerx,
                medit_rect.bottom + 18,
                center=True
            )

            if clicked:

                if btn_rest.collidepoint(mouse_pos):

                    game.protagonista.curar(
                        int(
                            game.protagonista.vida_maxima * 0.3
                        )
                    )

                    game.map_nodes[
                        game.current_node_index
                    ]["feito"] = True

                    game.current_node_index += 1
                    game.state = STATE_MAP

                elif btn_medit.collidepoint(mouse_pos):

                    if hasattr(
                        game.protagonista,
                        "alterar_sanidade"
                    ):
                        game.protagonista.alterar_sanidade(40)

                    game.map_nodes[
                        game.current_node_index
                    ]["feito"] = True

                    game.current_node_index += 1
                    game.state = STATE_MAP

        # ======================================================
        # COMBAT - PLAYER
        # ======================================================

        elif game.state == STATE_COMBAT_PLAYER:

            screen.fill(BG)

            end_btn = render_combat_player(game)

            if clicked and end_btn.collidepoint(mouse_pos):

                game.enemy_turn_timer = 45
                game.state = STATE_COMBAT_ENEMY

            # Clique nas cartas
            mao = getattr(game.protagonista, "mao", [])

            card_w = 158
            gap = 12

            total_w = len(mao) * card_w + max(
                0, len(mao) - 1
            ) * gap

            start_x = max(
                25,
                (WIDTH - total_w) // 2
            )

            for i, carta in enumerate(mao):

                rect = pygame.Rect(
                    start_x + i * (card_w + gap),
                    HEIGHT - 285,
                    card_w,
                    205
                )

                if clicked and rect.collidepoint(mouse_pos):

                    energia = getattr(
                        game.protagonista,
                        "energia",
                        0
                    )

                    custo = getattr(
                        carta,
                        "custo_energia",
                        0
                    )

                    if energia < custo:

                        game.mostrar_mensagem(
                            "⚡ Energia insuficiente!",
                            75
                        )

                    else:

                        sucesso = game.protagonista.jogar_carta(
                            carta,
                            game.inimigo
                        )

                        if sucesso is not False:

                            game.last_played = carta
                            game.mostrar_mensagem(
                                f"✦ {carta.nome}",
                                60
                            )

                            if not game.inimigo.esta_vivo():

                                game.gerar_recompensas()
                                game.state = STATE_REWARD

                            elif not game.protagonista.esta_vivo():

                                game.state = STATE_GAME_OVER

                    break

        # ======================================================
        # COMBAT - ENEMY
        # ======================================================

        elif game.state == STATE_COMBAT_ENEMY:

            screen.fill(BG)
            render_enemy_turn(game)

            game.enemy_turn_timer -= 1

            if game.enemy_turn_timer <= 0:

                game.inimigo.executar_intencao(
                    game.protagonista
                )

                if not game.protagonista.esta_vivo():

                    game.state = STATE_GAME_OVER

                else:

                    game.inimigo.definir_intencao()
                    game.protagonista.inicio_turno()

                    game.state = STATE_COMBAT_PLAYER

        # ======================================================
        # REWARD
        # ======================================================

        elif game.state == STATE_REWARD:

            screen.fill(BG)

            game.render_text(
                screen,
                "VITÓRIA",
                font_title,
                GREEN,
                WIDTH // 2,
                75,
                center=True
            )

            game.render_text(
                screen,
                "Escolha uma carta para adicionar ao seu baralho",
                font_medium,
                WHITE,
                WIDTH // 2,
                125,
                center=True
            )

            game.render_text(
                screen,
                "Ou pule para manter o deck enxuto.",
                font_small,
                GRAY,
                WIDTH // 2,
                155,
                center=True
            )

            card_w = 190
            card_h = 235
            gap = 25

            total_w = len(game.recompensas) * card_w + (
                max(0, len(game.recompensas) - 1) * gap
            )

            start_x = (WIDTH - total_w) // 2

            hovered_reward = None

            for i, carta in enumerate(game.recompensas):

                x = start_x + i * (card_w + gap)

                rect = game.draw_card(
                    carta,
                    x,
                    235,
                    width=card_w,
                    height=235,
                    hover=False
                )

                if rect.collidepoint(mouse_pos):
                    hovered_reward = (i, carta)

            if hovered_reward:

                i, carta = hovered_reward

                game.draw_card(
                    carta,
                    start_x + i * (card_w + gap),
                    235,
                    width=card_w,
                    height=235,
                    hover=True
                )

                game.draw_card_tooltip(
                    carta,
                    mouse_pos[0],
                    mouse_pos[1]
                )

                if clicked:

                    game.protagonista.adicionar_carta(
                        carta
                    )

                    game.map_nodes[
                        game.current_node_index
                    ]["feito"] = True

                    game.current_node_index += 1
                    game.finalizar_encontro()

                    game.state = STATE_MAP

            skip_rect = pygame.Rect(
                WIDTH // 2 - 120,
                HEIGHT - 82,
                240,
                52
            )

            btn_skip = draw_button(
                "PULAR RECOMPENSA",
                skip_rect.x,
                skip_rect.y,
                skip_rect.w,
                skip_rect.h,
                hover=skip_rect.collidepoint(mouse_pos)
            )

            if clicked and btn_skip.collidepoint(mouse_pos):

                game.map_nodes[
                    game.current_node_index
                ]["feito"] = True

                game.current_node_index += 1
                game.finalizar_encontro()

                game.state = STATE_MAP

        # ======================================================
        # GAME OVER
        # ======================================================

        elif game.state == STATE_GAME_OVER:

            screen.fill(BG)

            game.render_text(
                screen,
                "GAME OVER",
                font_title,
                RED,
                WIDTH // 2,
                260,
                center=True
            )

            game.render_text(
                screen,
                "A ruína consumiu você.",
                font_medium,
                GRAY,
                WIDTH // 2,
                320,
                center=True
            )

            btn_rect = pygame.Rect(
                WIDTH // 2 - 110,
                410,
                220,
                55
            )

            btn = draw_button(
                "SAIR",
                btn_rect.x,
                btn_rect.y,
                btn_rect.w,
                btn_rect.h,
                hover=btn_rect.collidepoint(mouse_pos)
            )

            if clicked and btn.collidepoint(mouse_pos):
                running = False

        # ======================================================
        # VICTORY
        # ======================================================

        elif game.state == STATE_VICTORY:

            screen.fill(BG)

            game.render_text(
                screen,
                "VOCÊ SOBREVIVEU",
                font_title,
                GOLD,
                WIDTH // 2,
                255,
                center=True
            )

            game.render_text(
                screen,
                "ATO 1 CONCLUÍDO",
                font_large,
                GREEN,
                WIDTH // 2,
                315,
                center=True
            )

            game.render_text(
                screen,
                "Mas a verdadeira descida apenas começou...",
                font_small,
                GRAY,
                WIDTH // 2,
                355,
                center=True
            )

            btn_rect = pygame.Rect(
                WIDTH // 2 - 110,
                430,
                220,
                55
            )

            btn = draw_button(
                "SAIR",
                btn_rect.x,
                btn_rect.y,
                btn_rect.w,
                btn_rect.h,
                hover=btn_rect.collidepoint(mouse_pos)
            )

            if clicked and btn.collidepoint(mouse_pos):
                running = False

        # ======================================================
        # MENSAGEM
        # ======================================================

        if game.msg_timer > 0:

            msg_rect = pygame.Rect(
                WIDTH // 2 - 190,
                485,
                380,
                42
            )

            draw_round_rect(
                screen,
                (30, 31, 42),
                msg_rect,
                10,
                GOLD,
                2
            )

            game.render_text(
                screen,
                game.msg_flutuante,
                font_small,
                GOLD,
                msg_rect.centerx,
                msg_rect.centery,
                center=True
            )

            game.msg_timer -= 1

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    run_game()
