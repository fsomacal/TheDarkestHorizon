import sys
import pygame
import random

from classes.protagonista import Protagonista
from classes.inimigo import gerar_inimigo
from classes.carta import Carta
from map_system import MapSystem
from blessings import OPCOES_BENCAOS, aplicar_bencao
from potions import criar_pocao_sangue, criar_pocao_escudo, criar_pocao_dano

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

def load_font(names, size, bold=False):
    for name in names:
        try:
            f = pygame.font.SysFont(name, size, bold=bold)
            if f:
                return f
        except Exception:
            pass
    return pygame.font.Font(None, size)

FONT_FAMILY = ["segoeui", "trebuchetms", "arial", "consolas"]

font_tiny = load_font(FONT_FAMILY, 12)
font_small = load_font(FONT_FAMILY, 15)
font_medium = load_font(FONT_FAMILY, 19, bold=True)
font_large = load_font(FONT_FAMILY, 28, bold=True)
font_title = load_font(FONT_FAMILY, 42, bold=True)


# ==============================================================
# ESTADOS
# ==============================================================

STATE_START = 0
STATE_BLESSING = 8
STATE_MAP = 1
STATE_COMBAT_PLAYER = 2
STATE_COMBAT_ENEMY = 3
STATE_REWARD = 4
STATE_CAMPFIRE = 5
STATE_GAME_OVER = 6
STATE_VICTORY = 7


# ==============================================================
# ÍCONES VETORIAIS E FUNÇÕES AUXILIARES
# ==============================================================

def draw_round_rect(surface, color, rect, radius=12, outline=None, width=0):
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if outline is not None:
        pygame.draw.rect(surface, outline, rect, width, border_radius=radius)


def draw_button(text, x, y, w, h, hover=False, enabled=True, accent_color=None):
    rect = pygame.Rect(x, y, w, h)

    if not enabled:
        color = (36, 38, 48)
        text_color = (95, 100, 115)
        border = (55, 58, 70)
    elif hover:
        color = (65, 70, 92) if not accent_color else (75, 60, 25)
        text_color = WHITE
        border = GOLD if accent_color else (145, 155, 185)
    else:
        color = (45, 48, 64) if not accent_color else (50, 42, 22)
        text_color = WHITE if not accent_color else GOLD
        border = (90, 95, 120) if not accent_color else (170, 135, 40)

    draw_round_rect(screen, color, rect, 9, border, 2)
    img = font_small.render(text, True, text_color)
    screen.blit(img, img.get_rect(center=rect.center))
    return rect


def draw_icon_sword(surface, cx, cy, size=13, color=WHITE):
    """Desenha espadas cruzadas limpas e elegantes."""
    s = size
    pygame.draw.line(surface, color, (cx - s, cy - s), (cx + s, cy + s), 3)
    pygame.draw.line(surface, color, (int(cx - s * 0.4), int(cy - s * 0.1)), (int(cx - s * 0.1), int(cy - s * 0.4)), 2)
    pygame.draw.line(surface, color, (cx + s, cy - s), (cx - s, cy + s), 3)
    pygame.draw.line(surface, color, (int(cx + s * 0.4), int(cy - s * 0.1)), (int(cx + s * 0.1), int(cy - s * 0.4)), 2)


def draw_icon_shield(surface, cx, cy, size=13, color=BLUE):
    """Desenha um escudo heráldico."""
    s = size
    points = [
        (cx - s, cy - int(s * 0.7)),
        (cx + s, cy - int(s * 0.7)),
        (cx + s, cy + int(s * 0.2)),
        (cx, cy + s),
        (cx - s, cy + int(s * 0.2)),
    ]
    pygame.draw.polygon(surface, color, points)
    pygame.draw.polygon(surface, WHITE, points, 1)


def draw_icon_flame(surface, cx, cy, size=15, color=GOLD):
    """Desenha a chama da fogueira com núcleo aquecido."""
    s = size
    outer = [
        (cx, cy - s),
        (cx + int(s * 0.6), cy - int(s * 0.1)),
        (cx + int(s * 0.75), cy + int(s * 0.5)),
        (cx + int(s * 0.4), cy + int(s * 0.9)),
        (cx - int(s * 0.4), cy + int(s * 0.9)),
        (cx - int(s * 0.75), cy + int(s * 0.5)),
        (cx - int(s * 0.6), cy - int(s * 0.1)),
    ]
    pygame.draw.polygon(surface, color, outer)
    inner = [
        (cx, cy - int(s * 0.4)),
        (cx + int(s * 0.35), cy + int(s * 0.2)),
        (cx + int(s * 0.2), cy + int(s * 0.7)),
        (cx - int(s * 0.2), cy + int(s * 0.7)),
        (cx - int(s * 0.35), cy + int(s * 0.2)),
    ]
    pygame.draw.polygon(surface, (255, 235, 120), inner)


def draw_icon_skull(surface, cx, cy, size=15, color=RED):
    """Desenha um crânio estilizado para inimigos e elites."""
    s = size
    pygame.draw.circle(surface, color, (cx, int(cy - s * 0.2)), int(s * 0.65))
    jaw = pygame.Rect(int(cx - s * 0.35), int(cy + s * 0.1), int(s * 0.7), int(s * 0.5))
    pygame.draw.rect(surface, color, jaw, border_radius=3)
    eye_r = max(2, int(s * 0.18))
    pygame.draw.circle(surface, BG, (int(cx - s * 0.25), int(cy - s * 0.15)), eye_r)
    pygame.draw.circle(surface, BG, (int(cx + s * 0.25), int(cy - s * 0.15)), eye_r)


def draw_icon_crown(surface, cx, cy, size=15, color=GOLD):
    """Desenha a coroa do Boss."""
    s = size
    base_y = cy + int(s * 0.6)
    points = [
        (cx - s, base_y),
        (cx - s, cy - int(s * 0.2)),
        (cx - int(s * 0.5), cy + int(s * 0.2)),
        (cx, cy - int(s * 0.7)),
        (cx + int(s * 0.5), cy + int(s * 0.2)),
        (cx + s, cy - int(s * 0.2)),
        (cx + s, base_y),
    ]
    pygame.draw.polygon(surface, color, points)
    pygame.draw.polygon(surface, WHITE, points, 1)


def draw_icon_check(surface, cx, cy, size=12, color=GREEN):
    """Desenha o ícone de concluído no mapa."""
    s = size
    pygame.draw.line(surface, color, (int(cx - s * 0.7), cy), (int(cx - s * 0.1), int(cy + s * 0.6)), 3)
    pygame.draw.line(surface, color, (int(cx - s * 0.1), int(cy + s * 0.6)), (int(cx + s * 0.8), int(cy - s * 0.6)), 3)


def draw_energy_orb(surface, cx, cy, radius=9, filled=True):
    """Desenha um orbe cristalino de energia."""
    if filled:
        pygame.draw.circle(surface, (40, 110, 200), (cx, cy), radius + 3)
        pygame.draw.circle(surface, CYAN, (cx, cy), radius)
        pygame.draw.circle(surface, WHITE, (cx - 2, cy - 2), max(2, radius // 3))
    else:
        pygame.draw.circle(surface, (45, 48, 62), (cx, cy), radius)
        pygame.draw.circle(surface, (75, 80, 100), (cx, cy), radius, 1)



# ==============================================================
# GAME STATE
# ==============================================================

class GameState:
    def __init__(self):
        self.state = STATE_START
        self.protagonista = Protagonista("Herói")
        self.inimigo = None

        # Poções iniciais
        self.protagonista.pocoes[0] = criar_pocao_sangue()
        self.protagonista.pocoes[1] = criar_pocao_escudo()

        # Mapa procedural em árvore de 15 andares
        self.map_system = MapSystem()
        self.map_nodes = []  # mantido para compatibilidade se necessário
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

    def clone(self):
        """Return a deep copy of the GameState for simulation purposes."""
        import copy
        return copy.deepcopy(self)

    def render_hud(self):
        # Top bar background
        pygame.draw.rect(screen, PANEL, (0, 0, WIDTH, 108))
        pygame.draw.line(screen, (48, 52, 70), (0, 108), (WIDTH, 108), 2)

        # ---------------- PLAYER PANEL ----------------
        player_rect = pygame.Rect(20, 12, 430, 84)
        draw_round_rect(screen, PANEL_2, player_rect, 12, (60, 65, 86), 2)

        # Row 1: Player Name & Class
        self.render_text(screen, self.protagonista.nome, font_medium, WHITE, 35, 18)
        self.render_text(screen, "VIAJANTE", font_tiny, (140, 145, 168), 105, 23)

        # Row 2: Bars
        hp = getattr(self.protagonista, "vida", 0)
        hp_max = getattr(self.protagonista, "vida_maxima", 1)
        self.draw_bar(screen, 35, 43, 205, 20, hp, hp_max, RED, f"HP {hp}/{hp_max}")

        san = getattr(self.protagonista, "sanidade", 0)
        san_max = getattr(self.protagonista, "sanidade_max", 100)
        self.draw_bar(screen, 248, 43, 185, 20, san, san_max, PURPLE, f"SAN {san}/{san_max}")

        # Row 3: Block Pill and Energy Orbs
        block = getattr(self.protagonista, "bloqueio", 0)
        blq_color = BLUE if block > 0 else (65, 70, 88)
        draw_round_rect(screen, (22, 26, 40), pygame.Rect(35, 68, 92, 22), 6, blq_color, 1)
        draw_icon_shield(screen, 47, 79, 6, blq_color)
        self.render_text(screen, f"BLQ {block}", font_tiny, WHITE if block > 0 else GRAY, 58, 72)

        # Energy Orbs
        max_energy = getattr(self.protagonista, "energia_maxima", 3)
        energy = getattr(self.protagonista, "energia", 0)

        self.render_text(screen, "ENERGIA", font_tiny, GRAY, 150, 72)
        for i in range(max_energy):
            cx = 218 + i * 26
            cy = 79
            draw_energy_orb(screen, cx, cy, 9, filled=(i < energy))

        self.render_text(screen, f"{energy}/{max_energy}", font_tiny, CYAN, 222 + max_energy * 26, 72)

        # Slots de Poções (2 slots no painel do jogador)
        self.potion_rects = []
        poc_start_x = 345
        for p_idx in range(2):
            poc_r = pygame.Rect(poc_start_x + p_idx * 40, 64, 34, 28)
            self.potion_rects.append(poc_r)
            pocao = self.protagonista.pocoes[p_idx] if p_idx < len(self.protagonista.pocoes) else None
            
            p_hover = poc_r.collidepoint(pygame.mouse.get_pos())
            if pocao:
                p_border = RED if pocao.efeito_tipo == "cura" else (BLUE if pocao.efeito_tipo == "bloqueio" else ORANGE)
                p_bg = (40, 24, 28) if pocao.efeito_tipo == "cura" else (22, 32, 45)
                draw_round_rect(screen, (55, 30, 36) if p_hover else p_bg, poc_r, 6, p_border, 2 if p_hover else 1)
                sigla = "HP" if pocao.efeito_tipo == "cura" else ("BLQ" if pocao.efeito_tipo == "bloqueio" else "DMG")
                self.render_text(screen, sigla, font_tiny, WHITE, poc_r.centerx, poc_r.centery, center=True)
            else:
                draw_round_rect(screen, (22, 24, 32), poc_r, 6, (50, 52, 65), 1)
                self.render_text(screen, "VAGO", font_tiny, (75, 78, 92), poc_r.centerx, poc_r.centery, center=True)

        # ---------------- ENEMY PANEL ----------------
        if self.inimigo:
            enemy_rect = pygame.Rect(WIDTH - 450, 12, 430, 84)
            draw_round_rect(screen, (38, 23, 29), enemy_rect, 12, (95, 48, 56), 2)

            # Row 1: Enemy Name
            self.render_text(screen, self.inimigo.nome, font_medium, WHITE, WIDTH - 435, 18)

            # Row 2: Bars & Block
            hp = getattr(self.inimigo, "vida", 0)
            hp_max = getattr(self.inimigo, "vida_maxima", 1)
            self.draw_bar(screen, WIDTH - 435, 43, 295, 20, hp, hp_max, RED, f"HP {hp}/{hp_max}")

            block = getattr(self.inimigo, "bloqueio", 0)
            blq_color = BLUE if block > 0 else (65, 70, 88)
            draw_round_rect(screen, (22, 26, 40), pygame.Rect(WIDTH - 130, 43, 95, 20), 6, blq_color, 1)
            draw_icon_shield(screen, WIDTH - 120, 53, 5, blq_color)
            self.render_text(screen, f"BLQ {block}", font_tiny, WHITE if block > 0 else GRAY, WIDTH - 110, 47)

            # Row 3: Intent Pill & Status chips inside enemy panel!
            self.draw_intent_badge(self.inimigo, WIDTH - 435, 68)
            self.draw_status_chips(self.inimigo, WIDTH - 230, 68, max_width=205)

    def draw_intent_badge(self, enemy, x, y):
        if not enemy or not getattr(enemy, "intencao", None):
            return

        intencao = enemy.intencao
        tipo = intencao.get("tipo", "")

        if tipo == "ataque":
            dano = enemy.calcular_dano_causado(intencao.get("valor", 0))
            texto = f"ATACAR {dano}"
            bg = (55, 25, 30)
            border = RED
            icon_fn = lambda s, cx, cy: draw_icon_sword(s, cx, cy, 6, RED)
        elif tipo == "defesa":
            val = intencao.get("valor", 0)
            texto = f"DEFESA +{val}"
            bg = (20, 32, 50)
            border = BLUE
            icon_fn = lambda s, cx, cy: draw_icon_shield(s, cx, cy, 6, BLUE)
        elif tipo == "debuff":
            debuff = intencao.get("debuff", "")
            texto = f"DEBUFF (+{debuff.title()})" if debuff else "DEBUFF"
            bg = (40, 24, 48)
            border = PURPLE
            icon_fn = lambda s, cx, cy: draw_icon_skull(s, cx, cy, 6, PURPLE)
        elif tipo == "buff":
            buff = intencao.get("buff", "")
            val = intencao.get("valor", "")
            texto = f"BUFF (+{val} {buff.title()})" if buff else "BUFF"
            bg = (50, 42, 22)
            border = GOLD
            icon_fn = None
        elif tipo == "dano_sanidade":
            val = intencao.get("valor", 0)
            texto = f"MENTE -{val}"
            bg = (45, 20, 45)
            border = (210, 90, 210)
            icon_fn = None
        else:
            texto = "AGUARDANDO"
            bg = (32, 35, 45)
            border = GRAY
            icon_fn = None

        tw = font_tiny.size(texto)[0] + (30 if icon_fn else 18)
        pill_rect = pygame.Rect(x, y, tw, 22)
        draw_round_rect(screen, bg, pill_rect, 6, border, 1)
        if icon_fn:
            icon_fn(screen, x + 11, y + 11)
            self.render_text(screen, texto, font_tiny, WHITE, x + 22, y + 4)
        else:
            self.render_text(screen, texto, font_tiny, WHITE, pill_rect.centerx, pill_rect.centery, center=True)

    # ----------------------------------------------------------
    # Carta
    # ----------------------------------------------------------

    def draw_stat_pill(self, x, y, text, color, w=None, icon_fn=None):
        if w is None:
            w = font_tiny.size(text)[0] + (22 if icon_fn else 14)
        pill_rect = pygame.Rect(x, y, w, 20)
        draw_round_rect(screen, (22, 24, 34), pill_rect, 5, color, 1)
        if icon_fn:
            icon_fn(screen, x + 9, y + 10)
            self.render_text(screen, text, font_tiny, WHITE, x + 18, y + 3)
        else:
            self.render_text(screen, text, font_tiny, WHITE, pill_rect.centerx, pill_rect.centery, center=True)

    def draw_card(self, carta, x, y, width=160, height=225,
                  hover=False, disabled=False):

        rarity = getattr(carta, "raridade", "Comum")
        border_color = RARITY_COLORS.get(rarity, GRAY)

        base_color = CARD_HOVER if hover else CARD
        if disabled:
            base_color = (25, 27, 36)
            border_color = (60, 62, 75)

        lift = 28 if hover else 0
        rect = pygame.Rect(x, y - lift, width, height)

        # Sombra sob hover
        if hover:
            shadow_rect = pygame.Rect(x + 4, y - lift + 6, width, height)
            draw_round_rect(screen, (8, 9, 14), shadow_rect, 12)

        # Corpo da carta
        draw_round_rect(screen, base_color, rect, 12, border_color, 2 if not hover else 3)

        # Faixa superior de raridade
        pygame.draw.rect(screen, border_color, (rect.left + 8, rect.top + 3, rect.width - 16, 4), border_radius=2)

        # Categoria da carta
        dano = getattr(carta, "dano", 0)
        bloqueio = getattr(carta, "bloqueio", 0)
        ritual = getattr(carta, "ritual", False)

        if ritual:
            cat_name = "RITUAL"
            cat_color = PURPLE
        elif dano > 0:
            cat_name = "ATAQUE"
            cat_color = RED
        elif bloqueio > 0:
            cat_name = "DEFESA"
            cat_color = BLUE
        else:
            cat_name = "HABILIDADE"
            cat_color = CYAN

        # Orbe de Energia
        custo = getattr(carta, "custo_energia", 0)
        orb_cx = rect.left + 22
        orb_cy = rect.top + 22
        orb_color = BLUE if not disabled else (50, 54, 66)
        pygame.draw.circle(screen, (20, 22, 32), (orb_cx, orb_cy), 15)
        pygame.draw.circle(screen, orb_color, (orb_cx, orb_cy), 13)
        pygame.draw.circle(screen, WHITE if not disabled else GRAY, (orb_cx, orb_cy), 13, 1)
        self.render_text(screen, str(custo), font_small, WHITE if not disabled else GRAY, orb_cx, orb_cy, center=True)

        # Nome da carta
        self.render_text(
            screen,
            getattr(carta, "nome", "Carta"),
            font_small,
            WHITE if not disabled else GRAY,
            rect.left + 42,
            rect.top + 14,
            max_width=width - 48
        )

        # Tag de categoria
        cat_rect = pygame.Rect(rect.centerx - 42, rect.top + 35, 84, 16)
        draw_round_rect(screen, (20, 22, 32), cat_rect, 4, cat_color, 1)
        self.render_text(screen, cat_name, font_tiny, cat_color, rect.centerx, rect.top + 43, center=True)

        # Caixa ilustrativa
        art_rect = pygame.Rect(rect.left + 14, rect.top + 55, width - 28, 56)
        draw_round_rect(screen, (20, 21, 30), art_rect, 6, (46, 50, 66), 1)
        if cat_name == "ATAQUE":
            draw_icon_sword(screen, art_rect.centerx, art_rect.centery, 16, RED)
        elif cat_name == "DEFESA":
            draw_icon_shield(screen, art_rect.centerx, art_rect.centery, 16, BLUE)
        elif cat_name == "RITUAL":
            draw_icon_skull(screen, art_rect.centerx, art_rect.centery, 16, PURPLE)
        else:
            draw_icon_flame(screen, art_rect.centerx, art_rect.centery, 16, CYAN)

        # Badges de dano / bloqueio
        stat_y = rect.top + 118
        hits = getattr(carta, "hits", 1)

        if dano > 0 and bloqueio > 0:
            self.draw_stat_pill(rect.left + 12, stat_y, f"ATQ {dano}", RED, icon_fn=lambda s, cx, cy: draw_icon_sword(s, cx, cy, 5, RED))
            self.draw_stat_pill(rect.left + 78, stat_y, f"DEF {bloqueio}", BLUE, icon_fn=lambda s, cx, cy: draw_icon_shield(s, cx, cy, 5, BLUE))
        elif dano > 0:
            d_str = f"DANO {dano}" + (f" x{hits}" if hits > 1 else "")
            self.draw_stat_pill(rect.centerx - 48, stat_y, d_str, RED, w=96, icon_fn=lambda s, cx, cy: draw_icon_sword(s, cx, cy, 5, RED))
        elif bloqueio > 0:
            self.draw_stat_pill(rect.centerx - 48, stat_y, f"BLQ {bloqueio}", BLUE, w=96, icon_fn=lambda s, cx, cy: draw_icon_shield(s, cx, cy, 5, BLUE))
        elif ritual:
            self.draw_stat_pill(rect.centerx - 45, stat_y, "RITUAL", PURPLE, w=90)
        else:
            self.draw_stat_pill(rect.centerx - 45, stat_y, "HABILIDADE", CYAN, w=90)

        # Descrição formatada
        self.render_text(
            screen,
            getattr(carta, "descricao", ""),
            font_tiny,
            (170, 175, 192) if not disabled else (100, 105, 118),
            rect.centerx,
            rect.top + 146,
            center=True,
            max_width=width - 20
        )

        return rect

    # ----------------------------------------------------------
    # Tooltip de carta
    # ----------------------------------------------------------

    def draw_card_tooltip(self, carta, mouse_x, mouse_y):
        tooltip_w = 300
        tooltip_h = 160

        x = mouse_x + 18
        y = mouse_y - tooltip_h - 10

        if x + tooltip_w > WIDTH:
            x = WIDTH - tooltip_w - 15

        if y < 112:
            y = mouse_y + 24

        rect = pygame.Rect(x, y, tooltip_w, tooltip_h)
        draw_round_rect(
            screen,
            (20, 22, 32),
            rect,
            10,
            RARITY_COLORS.get(getattr(carta, "raridade", "Comum"), GRAY),
            2
        )

        self.render_text(screen, getattr(carta, "nome", "Carta"), font_medium, WHITE, x + 15, y + 12)
        self.render_text(screen, f"{getattr(carta, 'raridade', 'Comum')} • {getattr(carta, 'custo_energia', 0)} Energia", font_tiny, GRAY, x + 15, y + 36)

        yy = y + 60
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

        for item in extras[:4]:
            self.render_text(screen, item, font_tiny, WHITE, x + 15, yy)
            yy += 18

        self.render_text(screen, getattr(carta, "descricao", ""), font_tiny, (180, 185, 200), x + 150, y + 60, max_width=135)

    # ----------------------------------------------------------
    # Mapa
    # ----------------------------------------------------------

    # ----------------------------------------------------------
    # Mapa Procedural (15 Andares)
    # ----------------------------------------------------------

    def render_map(self):
        self.render_text(screen, "MAPA DA RUÍNA", font_title, WHITE, WIDTH // 2, 45, center=True)
        no_atual = getattr(self.map_system, "no_atual", None)
        andar_atual = getattr(no_atual, "andar", 0) if no_atual else 0
        self.render_text(screen, f"ATO 1   •   ANDAR {andar_atual} / 15", font_small, CYAN, WIDTH // 2, 85, center=True)

        mouse = pygame.mouse.get_pos()
        self.map_clickable_nodes = []  # Lista de (rect, node)

        # Janela de visualização: mostra 4 andares por vez centrados no progresso
        start_andar = max(0, min(andar_atual, 15 - 3))
        end_andar = min(15, start_andar + 3)

        col_spacing = 260
        start_x = 220

        # Desenha conexões primeiro
        for a in range(start_andar, end_andar):
            nos_origem = self.map_system.obter_nos_andar(a)
            nos_dest = self.map_system.obter_nos_andar(a + 1)
            x1 = start_x + (a - start_andar) * col_spacing
            x2 = start_x + (a + 1 - start_andar) * col_spacing

            for i1, no1 in enumerate(nos_origem):
                y1 = 200 + i1 * 130
                for i2, no2 in enumerate(nos_dest):
                    if no2.node_id in no1.conexoes:
                        y2 = 200 + i2 * 130
                        line_col = GREEN if no1.feito else ((65, 70, 90) if no1 == no_atual else (40, 42, 55))
                        pygame.draw.line(screen, line_col, (x1, y1), (x2, y2), 3 if no1.feito or no1 == no_atual else 2)

        # Desenha nós
        proximos_validos = self.map_system.obter_proximos_nos_validos()
        ids_validos = [n.node_id for n in proximos_validos]

        for a in range(start_andar, end_andar + 1):
            nos_andar = self.map_system.obter_nos_andar(a)
            x = start_x + (a - start_andar) * col_spacing

            for i, no in enumerate(nos_andar):
                y = 200 + i * 130
                is_current = (no == no_atual)
                is_valid_next = (no.node_id in ids_validos)
                is_done = no.feito

                radius = 36
                node_rect = pygame.Rect(x - radius, y - radius, radius * 2, radius * 2)
                hover = node_rect.collidepoint(mouse)

                if is_done:
                    bg = (20, 38, 28)
                    ring = GREEN
                elif is_current:
                    bg = (40, 36, 22)
                    ring = GOLD
                elif is_valid_next:
                    bg = (35, 45, 65) if hover else (25, 32, 48)
                    ring = CYAN if hover else BLUE
                    self.map_clickable_nodes.append((node_rect, no))
                else:
                    bg = (20, 22, 30)
                    ring = (50, 52, 65)

                pygame.draw.circle(screen, bg, (x, y), radius)
                pygame.draw.circle(screen, ring, (x, y), radius, 3 if (is_current or hover) else 2)
                if is_valid_next:
                    pygame.draw.circle(screen, CYAN, (x, y), radius + 5, 1)

                # Ícone
                if is_done:
                    draw_icon_check(screen, x, y, 12, GREEN)
                else:
                    ic_col = GOLD if is_current else (CYAN if is_valid_next else GRAY)
                    if no.tipo == "boss":
                        draw_icon_crown(screen, x, y, 16, RED)
                    elif no.tipo == "elite":
                        draw_icon_skull(screen, x, y, 14, RED if is_valid_next else ic_col)
                    elif no.tipo == "fogueira":
                        draw_icon_flame(screen, x, y, 14, GOLD)
                    elif no.tipo == "loja":
                        draw_icon_crown(screen, x, y, 12, GOLD)
                    else:
                        draw_icon_sword(screen, x, y, 13, ic_col)

                # Badge label
                label = no.tipo.upper()
                bw = font_tiny.size(label)[0] + 14
                b_r = pygame.Rect(x - bw // 2, y + 44, bw, 18)
                draw_round_rect(screen, (20, 22, 32), b_r, 5, ring, 1)
                self.render_text(screen, label, font_tiny, WHITE if (is_current or is_valid_next) else GRAY, x, y + 53, center=True)

        # Painel Informativo na base
        info_rect = pygame.Rect(WIDTH // 2 - 320, HEIGHT - 130, 640, 95)
        draw_round_rect(screen, PANEL, info_rect, 10, (55, 60, 80), 2)
        if proximos_validos:
            self.render_text(screen, "ESCOLHA SEU PRÓXIMO DESTINO", font_medium, GOLD, WIDTH // 2, HEIGHT - 110, center=True)
            self.render_text(screen, "Clique em um dos nós iluminados em azul para avançar.", font_small, WHITE, WIDTH // 2, HEIGHT - 82, center=True)
            self.render_text(screen, f"Caminhos disponíveis: {len(proximos_validos)}", font_tiny, GRAY, WIDTH // 2, HEIGHT - 55, center=True)
        else:
            self.render_text(screen, "DESTINO ALCANÇADO!", font_medium, GREEN, WIDTH // 2, HEIGHT - 85, center=True)

        return None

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
# BÊNÇÃO INICIAL (ANDAR 0)
# ==============================================================

def render_blessings(game):
    screen.fill(BG)
    game.render_text(screen, "ESCOLHA DA BÊNÇÃO ANCESTRAL", font_title, GOLD, WIDTH // 2, 85, center=True)
    game.render_text(screen, "Antes de adentrar a ruína, as antigas entidades oferecem uma dádiva.", font_medium, WHITE, WIDTH // 2, 140, center=True)
    game.render_text(screen, "Escolha com sabedoria. Cada bênção molda o início de sua jornada.", font_tiny, GRAY, WIDTH // 2, 175, center=True)

    card_w = 260
    card_h = 320
    gap = 40
    total_w = len(OPCOES_BENCAOS) * card_w + (len(OPCOES_BENCAOS) - 1) * gap
    start_x = (WIDTH - total_w) // 2

    mouse = pygame.mouse.get_pos()
    clicked_bencao = None

    for i, opcao in enumerate(OPCOES_BENCAOS):
        x = start_x + i * (card_w + gap)
        y = 230
        card_rect = pygame.Rect(x, y, card_w, card_h)
        hover = card_rect.collidepoint(mouse)

        if hover:
            shadow_r = pygame.Rect(x + 4, y + 6, card_w, card_h)
            draw_round_rect(screen, (8, 9, 14), shadow_r, 12)

        bg_col = (38, 40, 56) if hover else (26, 28, 38)
        border_col = GOLD if hover else (65, 70, 90)
        draw_round_rect(screen, bg_col, card_rect, 12, border_col, 2 if hover else 1)

        # Ícone de bênção
        icon_cx = card_rect.centerx
        icon_cy = y + 55
        if opcao["id"] == "vida_maxima":
            draw_icon_shield(screen, icon_cx, icon_cy, 18, RED)
        elif opcao["id"] == "tributo_ouro":
            draw_icon_crown(screen, icon_cx, icon_cy, 18, GOLD)
        else:
            draw_icon_flame(screen, icon_cx, icon_cy, 18, PURPLE)

        # Nome da bênção
        game.render_text(screen, opcao["nome"], font_medium, GOLD if hover else WHITE, card_rect.centerx, y + 115, center=True)

        # Detalhe badge
        badge_w = font_tiny.size(opcao["detalhe"])[0] + 16
        b_rect = pygame.Rect(card_rect.centerx - badge_w // 2, y + 148, badge_w, 22)
        draw_round_rect(screen, (18, 20, 28), b_rect, 5, CYAN if hover else GRAY, 1)
        game.render_text(screen, opcao["detalhe"], font_tiny, CYAN if hover else GRAY, b_rect.centerx, b_rect.centery, center=True)

        # Descrição explicativa
        game.render_text(screen, opcao["descricao"], font_small, (190, 195, 210), card_rect.centerx, y + 205, center=True, max_width=card_w - 30)

        # Botão selecionar
        btn_sel = draw_button("ESCOLHER", card_rect.centerx - 75, y + 260, 150, 40, hover=hover, accent_color=GOLD)
        if hover:
            clicked_bencao = opcao["id"]

    return clicked_bencao


# ==============================================================
# COMBATE
# ==============================================================

def render_combat_player(game):

    game.render_hud()

    # Battlefield Arena
    arena_rect = pygame.Rect(30, 118, WIDTH - 60, 275)
    draw_round_rect(screen, (18, 19, 27), arena_rect, 14, (45, 48, 65), 2)

    # Turn Banner (Top Center of Arena)
    turn_rect = pygame.Rect(WIDTH // 2 - 80, 126, 160, 26)
    draw_round_rect(screen, (36, 32, 22), turn_rect, 6, GOLD, 1)
    game.render_text(screen, "SEU TURNO", font_tiny, GOLD, WIDTH // 2, 139, center=True)

    if game.inimigo:
        enemy_cx = WIDTH // 2
        enemy_cy = 225

        # Floating Intent Banner above enemy
        if hasattr(game.inimigo, "intencao") and game.inimigo.intencao:
            desc = game.inimigo.obter_descricao_intencao()
            for emoji in ["⚔️", "🛡️", "💀", "💪", "🧠"]:
                desc = desc.replace(emoji, "")
            intent_bubble = pygame.Rect(enemy_cx - 110, 156, 220, 24)
            draw_round_rect(screen, (28, 22, 32), intent_bubble, 6, GOLD, 1)
            game.render_text(screen, desc.strip().upper(), font_tiny, GOLD, enemy_cx, 168, center=True)

        # Shadow pedestal ellipse
        pygame.draw.ellipse(screen, (12, 13, 18), (enemy_cx - 85, enemy_cy + 42, 170, 26))

        # Enemy Avatar Frame
        avatar_rect = pygame.Rect(enemy_cx - 65, enemy_cy - 40, 130, 85)
        draw_round_rect(screen, (48, 24, 30), avatar_rect, 12, RED, 2)
        draw_icon_skull(screen, enemy_cx, enemy_cy - 6, 22, RED)

        # Full Enemy Nameplate Banner
        name_rect = pygame.Rect(enemy_cx - 100, enemy_cy + 52, 200, 22)
        draw_round_rect(screen, (25, 27, 38), name_rect, 5, (65, 68, 85), 1)
        game.render_text(screen, game.inimigo.nome, font_tiny, WHITE, enemy_cx, enemy_cy + 63, center=True)

        # Enemy Mini Health Bar
        ehp = getattr(game.inimigo, "vida", 0)
        ehp_max = getattr(game.inimigo, "vida_maxima", 1)
        game.draw_bar(screen, enemy_cx - 75, enemy_cy + 78, 150, 14, ehp, ehp_max, RED, f"{ehp}/{ehp_max}")

        # Status chips below health bar
        game.draw_status_chips(game.inimigo, enemy_cx - 120, enemy_cy + 96, max_width=240)

    # Deck and Discard counters at bottom
    deck = getattr(game.protagonista, "baralho", [])
    descarte = getattr(game.protagonista, "descarte", [])

    # Draw Pile Pill (Bottom Left)
    draw_pile_rect = pygame.Rect(30, HEIGHT - 64, 150, 42)
    draw_round_rect(screen, (24, 26, 36), draw_pile_rect, 8, (55, 60, 78), 1)
    game.render_text(screen, f"BARALHO: {len(deck)}", font_small, CYAN, draw_pile_rect.centerx, draw_pile_rect.centery, center=True)

    # Discard Pile Pill
    discard_rect = pygame.Rect(WIDTH - 530, HEIGHT - 64, 130, 42)
    draw_round_rect(screen, (24, 26, 36), discard_rect, 8, (55, 60, 78), 1)
    game.render_text(screen, f"DESCARTE: {len(descarte)}", font_small, GRAY, discard_rect.centerx, discard_rect.centery, center=True)

    # Reroll (Mudar Mão) Button
    rerolls = getattr(game.protagonista, "rerolls_disponiveis", 0)
    reroll_rect = pygame.Rect(WIDTH - 380, HEIGHT - 66, 170, 46)
    btn_reroll = draw_button(
        f"REROLL ({rerolls}/1)",
        reroll_rect.x,
        reroll_rect.y,
        reroll_rect.w,
        reroll_rect.h,
        hover=reroll_rect.collidepoint(pygame.mouse.get_pos()),
        enabled=(rerolls > 0),
        accent_color=GOLD if rerolls > 0 else None
    )

    # End Turn Button (Bottom Right)
    end_rect = pygame.Rect(WIDTH - 195, HEIGHT - 66, 175, 46)
    btn_end = draw_button(
        "ENCERRAR TURNO",
        end_rect.x,
        end_rect.y,
        end_rect.w,
        end_rect.h,
        hover=end_rect.collidepoint(pygame.mouse.get_pos()),
        accent_color=RED
    )

    # Cards in Hand
    mao = getattr(game.protagonista, "mao", [])
    num_cartas = len(mao)
    card_w = 160
    card_h = 225
    gap = 14

    total_w = num_cartas * card_w + max(0, num_cartas - 1) * gap
    start_x = max(25, (WIDTH - total_w) // 2)

    hovered = None
    mouse = pygame.mouse.get_pos()

    for i, carta in enumerate(mao):
        x = start_x + i * (card_w + gap)
        custo = getattr(carta, "custo_energia", 0)
        energia = getattr(game.protagonista, "energia", 0)
        disabled = energia < custo

        rect = game.draw_card(carta, x, HEIGHT - 275, width=card_w, height=card_h, hover=False, disabled=disabled)

        normal_rect = pygame.Rect(x, HEIGHT - 275, card_w, card_h)
        if normal_rect.collidepoint(mouse):
            hovered = carta

    if hovered is not None:
        index = mao.index(hovered)
        x = start_x + index * (card_w + gap)
        energia = getattr(game.protagonista, "energia", 0)
        disabled = energia < getattr(hovered, "custo_energia", 0)

        game.draw_card(hovered, x, HEIGHT - 275, width=card_w, height=card_h, hover=True, disabled=disabled)
        game.draw_card_tooltip(hovered, mouse[0], mouse[1])
        game.hovered_card = hovered
    else:
        game.hovered_card = None

    return btn_end, btn_reroll


def render_enemy_turn(game):

    game.render_hud()

    # Battlefield Arena
    arena_rect = pygame.Rect(30, 118, WIDTH - 60, 275)
    draw_round_rect(screen, (18, 19, 27), arena_rect, 14, (65, 35, 42), 2)

    # Turn Banner (Enemy Turn)
    turn_rect = pygame.Rect(WIDTH // 2 - 100, 126, 200, 26)
    draw_round_rect(screen, (48, 22, 28), turn_rect, 6, RED, 1)
    game.render_text(screen, "TURNO DO INIMIGO", font_tiny, RED, WIDTH // 2, 139, center=True)

    if game.inimigo:
        enemy_cx = WIDTH // 2
        enemy_cy = 225

        intencao_desc = game.inimigo.obter_descricao_intencao()
        for emoji in ["⚔️", "🛡️", "💀", "💪", "🧠"]:
            intencao_desc = intencao_desc.replace(emoji, "")
        action_bubble = pygame.Rect(enemy_cx - 120, 156, 240, 24)
        draw_round_rect(screen, (48, 22, 28), action_bubble, 6, RED, 1)
        game.render_text(screen, f"EXECUTANDO: {intencao_desc.strip().upper()}", font_tiny, WHITE, enemy_cx, 168, center=True)

        pygame.draw.ellipse(screen, (12, 13, 18), (enemy_cx - 85, enemy_cy + 42, 170, 26))

        avatar_rect = pygame.Rect(enemy_cx - 65, enemy_cy - 40, 130, 85)
        draw_round_rect(screen, (60, 22, 28), avatar_rect, 12, (240, 70, 80), 3)
        draw_icon_skull(screen, enemy_cx, enemy_cy - 6, 24, (255, 100, 100))

        name_rect = pygame.Rect(enemy_cx - 100, enemy_cy + 52, 200, 22)
        draw_round_rect(screen, (25, 27, 38), name_rect, 5, (65, 68, 85), 1)
        game.render_text(screen, game.inimigo.nome, font_tiny, WHITE, enemy_cx, enemy_cy + 63, center=True)

        ehp = getattr(game.inimigo, "vida", 0)
        ehp_max = getattr(game.inimigo, "vida_maxima", 1)
        game.draw_bar(screen, enemy_cx - 75, enemy_cy + 78, 150, 14, ehp, ehp_max, RED, f"{ehp}/{ehp_max}")

    ratio = max(0, min(1, game.enemy_turn_timer / 45))
    bar_w = 300
    pygame.draw.rect(screen, (45, 48, 60), (WIDTH // 2 - bar_w // 2, 360, bar_w, 10), border_radius=5)
    pygame.draw.rect(screen, RED, (WIDTH // 2 - bar_w // 2, 360, int(bar_w * (1 - ratio)), 10), border_radius=5)


# ==============================================================
# MAIN LOOP
# ==============================================================

def run_game(ai_player=None):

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
                game.state = STATE_BLESSING

        # ======================================================
        # BLESSING (ANDAR 0)
        # ======================================================

        elif game.state == STATE_BLESSING:

            bencao_id = render_blessings(game)

            if clicked and bencao_id:
                sucesso = aplicar_bencao(bencao_id, game.protagonista)
                if sucesso:
                    if game.map_system.no_atual:
                        game.map_system.no_atual.feito = True
                    game.mostrar_mensagem(f"✦ Dádiva concedida: {game.protagonista.bencao_inicial}!", 75)
                    game.state = STATE_MAP

        # ======================================================
        # MAP (PROCEDURAL 15 FLOORS)
        # ======================================================

        elif game.state == STATE_MAP:

            screen.fill(BG)

            game.render_map()

            if clicked and hasattr(game, "map_clickable_nodes"):
                for n_rect, no in game.map_clickable_nodes:
                    if n_rect.collidepoint(mouse_pos):
                        sucesso = game.map_system.avancar_para(no.node_id)
                        if sucesso:
                            if no.tipo in ["combate", "elite", "boss"]:
                                game.inimigo = gerar_inimigo(no.dificuldade)
                                game.protagonista.recuperar_energia()
                                game.protagonista.bloqueio = 0

                                # Reseta a mão
                                if hasattr(game.protagonista, "descarte"):
                                    game.protagonista.descarte.extend(game.protagonista.mao)
                                game.protagonista.mao.clear()

                                if not game.protagonista.baralho:
                                    game.protagonista.baralho = game.protagonista.descarte.copy()
                                    game.protagonista.descarte.clear()

                                random.shuffle(game.protagonista.baralho)
                                game.protagonista.inicio_turno()
                                game.inimigo.definir_intencao(game.protagonista)

                                game.state = STATE_COMBAT_PLAYER

                            elif no.tipo == "fogueira":
                                game.state = STATE_CAMPFIRE
                            elif no.tipo == "evento":
                                game.protagonista.curar(10)
                                game.map_system.no_atual.feito = True
                                game.mostrar_mensagem("✦ Evento místico restaurou 10 HP!", 60)
                            elif no.tipo == "loja":
                                game.protagonista.ouro = max(0, game.protagonista.ouro - 40)
                                game.protagonista.adicionar_pocao(criar_pocao_sangue())
                                game.map_system.no_atual.feito = True
                                game.mostrar_mensagem("✦ Loja do Abismo: comprou 1 Poção de Sangue!", 60)
                        break

        # ======================================================
        # CAMPFIRE
        # ======================================================

        elif game.state == STATE_CAMPFIRE:

            screen.fill(BG)
            game.render_hud()

            game.render_text(
                screen,
                "FOGUEIRA ANCESTRAL",
                font_title,
                GOLD,
                WIDTH // 2,
                185,
                center=True
            )

            game.render_text(
                screen,
                "O calor das brasas abriga sua alma cansada. Escolha seu refúgio.",
                font_small,
                GRAY,
                WIDTH // 2,
                232,
                center=True
            )

            # Cartas de Escolha
            rest_rect = pygame.Rect(WIDTH // 2 - 260, 290, 240, 160)
            medit_rect = pygame.Rect(WIDTH // 2 + 20, 290, 240, 160)

            hover_rest = rest_rect.collidepoint(mouse_pos)
            hover_medit = medit_rect.collidepoint(mouse_pos)

            # Opção 1: Descansar
            draw_round_rect(screen, (38, 24, 28) if hover_rest else (30, 20, 24), rest_rect, 12, RED if hover_rest else (90, 45, 52), 2)
            draw_icon_flame(screen, rest_rect.centerx, rest_rect.top + 38, 18, (255, 120, 60))
            game.render_text(screen, "DESCANSAR", font_medium, WHITE, rest_rect.centerx, rest_rect.top + 75, center=True)
            game.render_text(screen, "Recupera +30% de Vida", font_tiny, RED, rest_rect.centerx, rest_rect.top + 105, center=True)
            cura_val = int(game.protagonista.vida_maxima * 0.3)
            game.render_text(screen, f"(+{cura_val} HP)", font_tiny, GRAY, rest_rect.centerx, rest_rect.top + 128, center=True)

            # Opção 2: Meditar
            draw_round_rect(screen, (28, 22, 38) if hover_medit else (24, 18, 32), medit_rect, 12, PURPLE if hover_medit else (75, 45, 95), 2)
            draw_energy_orb(screen, medit_rect.centerx, medit_rect.top + 38, 14, filled=True)
            game.render_text(screen, "MEDITAR", font_medium, WHITE, medit_rect.centerx, medit_rect.top + 75, center=True)
            game.render_text(screen, "Restaura +40 de Sanidade", font_tiny, PURPLE, medit_rect.centerx, medit_rect.top + 105, center=True)
            game.render_text(screen, "Purifica a mente da loucura", font_tiny, GRAY, medit_rect.centerx, medit_rect.top + 128, center=True)

            if clicked:
                if hover_rest:
                    game.protagonista.curar(int(game.protagonista.vida_maxima * 0.3))
                    if game.map_system.no_atual:
                        game.map_system.no_atual.feito = True
                    game.state = STATE_MAP

                elif hover_medit:
                    if hasattr(game.protagonista, "alterar_sanidade"):
                        game.protagonista.alterar_sanidade(40)
                    if game.map_system.no_atual:
                        game.map_system.no_atual.feito = True
                    game.state = STATE_MAP

        # ======================================================
        # COMBAT - PLAYER
        # ======================================================

        elif game.state == STATE_COMBAT_PLAYER:

            screen.fill(BG)

            end_btn, reroll_btn = render_combat_player(game)

            if clicked and end_btn.collidepoint(mouse_pos):
                # Descarta as cartas restantes da mão ao encerrar o turno
                if hasattr(game.protagonista, "processar_status_fim_turno"):
                    game.protagonista.processar_status_fim_turno()
                if hasattr(game.protagonista, "descarte"):
                    game.protagonista.descarte.extend(game.protagonista.mao)
                game.protagonista.mao.clear()

                game.enemy_turn_timer = 45
                game.state = STATE_COMBAT_ENEMY

            elif clicked and reroll_btn.collidepoint(mouse_pos):
                sucesso = game.protagonista.usar_reroll()
                if sucesso:
                    game.mostrar_mensagem("🔄 Mão descartada e 5 novas cartas compradas!", 60)
                else:
                    game.mostrar_mensagem("❌ Reroll indisponível neste turno!", 60)

            # Clique nos slots de poções
            if clicked and hasattr(game, "potion_rects"):
                for p_idx, p_rect in enumerate(game.potion_rects):
                    if p_rect.collidepoint(mouse_pos):
                        pocao = game.protagonista.pocoes[p_idx] if p_idx < len(game.protagonista.pocoes) else None
                        if pocao:
                            sucesso = game.protagonista.usar_pocao(p_idx, game.inimigo)
                            if sucesso:
                                game.mostrar_mensagem(f"🧪 {pocao.nome} usada!", 60)
                                if not game.inimigo.esta_vivo():
                                    game.gerar_recompensas()
                                    game.state = STATE_REWARD

            # Clique nas cartas
            mao = getattr(game.protagonista, "mao", [])

            card_w = 160
            card_h = 225
            gap = 14

            total_w = len(mao) * card_w + max(0, len(mao) - 1) * gap
            start_x = max(25, (WIDTH - total_w) // 2)

            for i, carta in enumerate(mao):

                rect = pygame.Rect(
                    start_x + i * (card_w + gap),
                    HEIGHT - 275,
                    card_w,
                    card_h
                )

                if clicked and rect.collidepoint(mouse_pos):

                    energia = getattr(game.protagonista, "energia", 0)
                    custo = getattr(carta, "custo_energia", 0)

                    if energia < custo:
                        game.mostrar_mensagem("⚡ Energia insuficiente!", 75)
                    else:
                        sucesso = game.protagonista.jogar_carta(carta, game.inimigo)

                        if sucesso is not False:
                            game.last_played = carta
                            game.mostrar_mensagem(f"✦ {carta.nome}", 60)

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

                game.inimigo.executar_intencao(game.protagonista)

                if not game.protagonista.esta_vivo():
                    game.state = STATE_GAME_OVER
                else:
                    if hasattr(game.inimigo, "inicio_turno"):
                        game.inimigo.inicio_turno()
                    game.inimigo.definir_intencao()
                    game.protagonista.inicio_turno()

                    game.state = STATE_COMBAT_PLAYER

        # ======================================================
        # REWARD
        # ======================================================

        elif game.state == STATE_REWARD:

            screen.fill(BG)

            game.render_text(screen, "VITÓRIA!", font_title, GOLD, WIDTH // 2, 68, center=True)
            game.render_text(screen, "Escolha uma carta para incorporar ao seu baralho", font_medium, WHITE, WIDTH // 2, 118, center=True)
            game.render_text(screen, "Selecione a carta desejada ou pule para manter seu baralho focado.", font_tiny, GRAY, WIDTH // 2, 148, center=True)

            card_w = 175
            card_h = 240
            gap = 26

            total_w = len(game.recompensas) * card_w + max(0, len(game.recompensas) - 1) * gap
            start_x = (WIDTH - total_w) // 2

            hovered_reward = None

            for i, carta in enumerate(game.recompensas):
                x = start_x + i * (card_w + gap)
                rect = game.draw_card(carta, x, 220, width=card_w, height=card_h, hover=False)
                if rect.collidepoint(mouse_pos):
                    hovered_reward = (i, carta)

            if hovered_reward:
                i, carta = hovered_reward
                x = start_x + i * (card_w + gap)
                game.draw_card(carta, x, 220, width=card_w, height=card_h, hover=True)
                game.draw_card_tooltip(carta, mouse_pos[0], mouse_pos[1])

                if clicked:
                    game.protagonista.adicionar_carta(carta)
                    if game.map_system.no_atual:
                        game.map_system.no_atual.feito = True
                        if game.map_system.no_atual.tipo == "boss":
                            game.finalizar_encontro()
                            game.state = STATE_VICTORY
                            continue
                    game.finalizar_encontro()
                    game.state = STATE_MAP

            skip_rect = pygame.Rect(WIDTH // 2 - 120, HEIGHT - 80, 240, 50)
            btn_skip = draw_button(
                "PULAR RECOMPENSA",
                skip_rect.x,
                skip_rect.y,
                skip_rect.w,
                skip_rect.h,
                hover=skip_rect.collidepoint(mouse_pos)
            )

            if clicked and btn_skip.collidepoint(mouse_pos):
                if game.map_system.no_atual:
                    game.map_system.no_atual.feito = True
                    if game.map_system.no_atual.tipo == "boss":
                        game.finalizar_encontro()
                        game.state = STATE_VICTORY
                        continue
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
