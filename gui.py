import sys
import os
import math
import random
import pygame

from classes.protagonista import Protagonista
from classes.inimigo import gerar_inimigo
from classes.carta import Carta
from map_system import MapSystem
from blessings import OPCOES_BENCAOS, aplicar_bencao
from potions import criar_pocao_sangue, criar_pocao_escudo, criar_pocao_dano
from sprite_manager import criar_sprite_heroi, criar_sprite_inimigo
from ai_combat_brain import AICombatBrain
from ai_macro_brain import AIMacroBrain
from synergy_engine import avaliar_carta_para_deck
import audio_manager
from vfx_manager import VFXManager
import run_history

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
flags = pygame.RESIZABLE | pygame.SCALED
screen = pygame.display.set_mode((WIDTH, HEIGHT), flags)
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
STATE_MAP = 1
STATE_COMBAT_PLAYER = 2
STATE_COMBAT_ENEMY = 3
STATE_REWARD = 4
STATE_CAMPFIRE = 5
STATE_GAME_OVER = 6
STATE_VICTORY = 7
STATE_BLESSING = 8
STATE_SHOP = 9
STATE_EVENT = 10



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
# CENÁRIOS, EFEITOS E TEXTO FLUTUANTE
# ==============================================================

_SCENE_CACHE = {}

def get_scene_background(name, width=WIDTH, height=HEIGHT, darken=165):
    """Carrega e aplica overlay escuro nos cenários em assets/Scenes/<name>.jpg para ambientação."""
    chave = (name, width, height, darken)
    if chave in _SCENE_CACHE:
        return _SCENE_CACHE[chave]

    caminho = os.path.join("assets", "Scenes", f"{name}.jpg")
    if not os.path.exists(caminho):
        return None

    try:
        surf = pygame.image.load(caminho)
        if pygame.display.get_surface():
            surf = surf.convert()
        scaled = pygame.transform.scale(surf, (width, height))
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((12, 14, 20, darken))
        scaled.blit(overlay, (0, 0))
        _SCENE_CACHE[chave] = scaled
        return scaled
    except Exception:
        return None


class FloatingText:
    """Texto animado que flutua e esmaece suavemente sobre os personagens."""
    def __init__(self, text, color, x, y, duration=48, size="medium"):
        self.text = text
        self.color = color
        self.x = float(x)
        self.y = float(y)
        self.duration = duration
        self.max_duration = duration
        self.size = size

    def update(self):
        self.y -= 0.85
        self.duration -= 1
        return self.duration > 0

    def draw(self, surface):
        alpha_ratio = max(0.0, self.duration / self.max_duration)
        font = font_large if self.size == "large" else font_medium
        txt_surf = font.render(str(self.text), True, self.color)
        if alpha_ratio < 0.6:
            txt_surf.set_alpha(int(255 * (alpha_ratio / 0.6)))
        rect = txt_surf.get_rect(center=(int(self.x), int(self.y)))
        # Sombra sutil escura para legibilidade perfeita
        shadow = font.render(str(self.text), True, (0, 0, 0))
        shadow.set_alpha(int(txt_surf.get_alpha() * 0.75))
        surface.blit(shadow, (rect.x + 2, rect.y + 2))
        surface.blit(txt_surf, rect)


def render_insanity_vignette(surface, sanity):
    """Renderiza pulso eldritch nas bordas da tela baseado na gravidade da loucura."""
    if sanity > 90:
        return
    ticks = pygame.time.get_ticks()
    pulse = (math.sin(ticks * 0.004) + 1.0) * 0.5
    if sanity <= 50:
        # Insanidade Grave: Vinheta carmesim sinistra pulsante
        color = (145, 20, 45)
        base_alpha = 65 + int(pulse * 40)
        border_w = 35
    else:
        # Perturbado: Bruma roxa etérea nas bordas
        color = (75, 25, 95)
        base_alpha = 30 + int(pulse * 25)
        border_w = 20

    vig_surf = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    pygame.draw.rect(vig_surf, (*color, base_alpha), (0, 0, WIDTH, HEIGHT), border_w)
    surface.blit(vig_surf, (0, 0))


def render_cards_modal(game, titulo, cartas, mouse_pos, clickable=False, clicked=False):
    """Renderiza um modal elegante com todas as cartas da pilha, com abas de filtro e ordenação."""
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((10, 12, 18, 230))
    screen.blit(overlay, (0, 0))

    game.render_text(screen, titulo, font_title, GOLD, WIDTH // 2, 38, center=True)
    sub = "Clique em uma carta não aprimorada para forjá-la!" if clickable else "Pressione ESC ou clique em Fechar para voltar"
    game.render_text(
        screen,
        f"Total de cartas: {len(cartas)} | {sub}",
        font_tiny,
        GRAY,
        WIDTH // 2,
        74,
        center=True
    )

    # Abas de Filtro: TODAS, ATAQUES, DEFESAS, PODER/RITUAL
    filtros = ["TODAS", "ATAQUES", "DEFESAS", "PODER/RITUAL"]
    f_start_x = WIDTH // 2 - 280
    for f_idx, f_nome in enumerate(filtros):
        fr = pygame.Rect(f_start_x + f_idx * 110, 88, 100, 26)
        ativo = getattr(game, "modal_filter", "TODAS") == f_nome
        f_hover = fr.collidepoint(mouse_pos)
        draw_round_rect(screen, (40, 36, 52) if ativo else ((30, 32, 44) if f_hover else (22, 24, 32)), fr, 6, GOLD if ativo else (70, 75, 95), 1)
        game.render_text(screen, f_nome, font_tiny, GOLD if ativo else WHITE, fr.centerx, fr.centery, center=True)
        if clicked and f_hover:
            game.modal_filter = f_nome
            audio_manager.tocar_som("click")

    # Botão de Ordenação
    sort_rect = pygame.Rect(WIDTH // 2 + 180, 88, 140, 26)
    s_hover = sort_rect.collidepoint(mouse_pos)
    cur_sort = getattr(game, "modal_sort", "CUSTO")
    draw_round_rect(screen, (34, 40, 56) if s_hover else (24, 28, 40), sort_rect, 6, CYAN if s_hover else (60, 75, 100), 1)
    game.render_text(screen, f"ORDEM: {cur_sort}", font_tiny, CYAN if s_hover else WHITE, sort_rect.centerx, sort_rect.centery, center=True)
    if clicked and s_hover:
        sort_opts = ["CUSTO", "RARIDADE", "NOME"]
        next_idx = (sort_opts.index(cur_sort) + 1) % len(sort_opts)
        game.modal_sort = sort_opts[next_idx]
        audio_manager.tocar_som("click")

    # Filtra as cartas exibidas
    filtro_atual = getattr(game, "modal_filter", "TODAS")
    cartas_filtradas = []
    for c in cartas:
        if filtro_atual == "TODAS":
            cartas_filtradas.append(c)
        elif filtro_atual == "ATAQUES" and getattr(c, "dano", 0) > 0:
            cartas_filtradas.append(c)
        elif filtro_atual == "DEFESAS" and getattr(c, "bloqueio", 0) > 0:
            cartas_filtradas.append(c)
        elif filtro_atual == "PODER/RITUAL" and (getattr(c, "ritual", False) or (getattr(c, "dano", 0) == 0 and getattr(c, "bloqueio", 0) == 0)):
            cartas_filtradas.append(c)

    # Ordena as cartas
    sort_atual = getattr(game, "modal_sort", "CUSTO")
    if sort_atual == "CUSTO":
        cartas_filtradas.sort(key=lambda c: getattr(c, "custo_energia", 0))
    elif sort_atual == "RARIDADE":
        raridade_peso = {"Comum": 1, "Incomum": 2, "Rara": 3}
        cartas_filtradas.sort(key=lambda c: raridade_peso.get(getattr(c, "raridade", "Comum"), 0), reverse=True)
    elif sort_atual == "NOME":
        cartas_filtradas.sort(key=lambda c: getattr(c, "nome", ""))

    card_w, card_h = 135, 185
    cols = 7
    spacing_x = 150
    spacing_y = 195
    start_gx = max(20, (WIDTH - min(len(cartas_filtradas), cols) * spacing_x) // 2)
    start_gy = 124

    hovered_c = None
    clicked_card = None

    for idx, c in enumerate(cartas_filtradas):
        row = idx // cols
        col = idx % cols
        cx = start_gx + col * spacing_x
        cy = start_gy + row * spacing_y
        if cy + card_h > HEIGHT - 70:
            break

        c_rect = pygame.Rect(cx, cy, card_w, card_h)
        c_hover = c_rect.collidepoint(mouse_pos)
        is_upgraded = getattr(c, "aprimorada", False)

        if c_hover:
            hovered_c = c
            if clickable and not is_upgraded:
                clicked_card = c

        game.draw_card(c, cx, cy, width=card_w, height=card_h, hover=c_hover, disabled=(clickable and is_upgraded))
        if is_upgraded:
            badge_r = pygame.Rect(cx + card_w - 26, cy + 4, 22, 18)
            draw_round_rect(screen, (40, 32, 15), badge_r, 4, GOLD, 1)
            game.render_text(screen, "+", font_tiny, GOLD, badge_r.centerx, badge_r.centery, center=True)

    close_rect = pygame.Rect(WIDTH // 2 - 90, HEIGHT - 58, 180, 42)
    btn_close = draw_button("FECHAR (ESC)", close_rect.x, close_rect.y, close_rect.w, close_rect.h, hover=close_rect.collidepoint(mouse_pos))

    if hovered_c:
        game.draw_card_tooltip(hovered_c, mouse_pos[0], mouse_pos[1])

    return btn_close, clicked_card


# ==============================================================
# GAME STATE
# ==============================================================

class GameState:
    def __init__(self):
        self.state = STATE_START
        self.protagonista = Protagonista("Herói")
        self.inimigo = None

        # Cenários e efeitos
        self.floating_texts = []
        self.active_modal = None  # None, "baralho", "descarte", "aprimorar"

        # Inicializa Áudio Procedural
        audio_manager.inicializar_audio()

        # VFX e Partículas
        self.vfx = VFXManager()

        # Filtro e ordenação de modal
        self.modal_filter = "TODAS"
        self.modal_sort = "CUSTO"

        # Métricas da run
        self.dano_total_causado = 0
        self.dano_total_recebido = 0

        # Modo IA Bot Integrado
        self.ai_mode = False
        self.ai_action_timer = 0
        self.ai_speed_delay = 24  # ~0.4s por ação
        self.ai_combat_brain = AICombatBrain()
        self.ai_macro_brain = AIMacroBrain()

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

        # Loja
        self.loja_cartas = []
        self.loja_pocoes = []
        self.loja_reliquias = []
        self.custo_remocao = 75
        self.modo_remocao = False

        # Eventos
        self.evento_atual = None
        self.ultimo_resultado_evento = ""

        # Sprites Animados
        self.heroi_sprite = criar_sprite_heroi()
        self.inimigo_sprite = None

        # Histórico de Batalha (Battle Log)
        self.battle_log = []

        # Tooltips de Interface (HUD e Status)
        self.hud_hover_tooltip = None
        self.status_hover_tooltip = None

        # Carrega o baralho persistido no PC se houver save existente
        try:
            from save_system import carregar_baralho_salvo, tem_save
            if tem_save():
                deck_salvo = carregar_baralho_salvo()
                if deck_salvo:
                    self.protagonista.baralho = deck_salvo
        except Exception as e:
            print(f"⚠️ Erro ao carregar save inicial: {e}")

        self.resultado_save = None
        self.run_registrada = False

    def reiniciar_run(self):
        """Reinicia a jornada mantendo o baralho persistido no PC."""
        self.protagonista = Protagonista("Herói")
        try:
            from save_system import carregar_baralho_salvo
            deck_salvo = carregar_baralho_salvo()
            if deck_salvo:
                self.protagonista.baralho = deck_salvo
        except Exception:
            pass

        self.inimigo = None
        self.map_system = MapSystem()
        self.current_node_index = 0
        self.state = STATE_BLESSING
        self.run_registrada = False
        self.resultado_save = None
        self.dano_total_causado = 0
        self.dano_total_recebido = 0
        if hasattr(self, "floating_texts"):
            self.floating_texts.clear()
        self.active_modal = None
        self.recompensas = []
        self.reward_generated = False
        self.battle_log = []
        self.protagonista.pocoes[0] = criar_pocao_sangue()
        self.protagonista.pocoes[1] = criar_pocao_escudo()
        if hasattr(self, "heroi_sprite") and self.heroi_sprite:
            self.heroi_sprite.play("idle", loop=True)
        self.mostrar_mensagem("✦ Nova descida iniciada com seu baralho persistente!", 80)

    def log_combat(self, text, color=WHITE):
        """Adiciona uma entrada colorida ao histórico das últimas ações de combate."""
        if not hasattr(self, "battle_log"):
            self.battle_log = []
        self.battle_log.append({"text": str(text), "color": color})
        if len(self.battle_log) > 30:
            self.battle_log.pop(0)

    def spawn_floating_text(self, text, color, x, y, size="medium"):
        """Gera um popup de dano, cura ou bloqueio na posição desejada."""
        if not hasattr(self, "floating_texts"):
            self.floating_texts = []
        self.floating_texts.append(FloatingText(text, color, x, y, size=size))

    def update_and_render_floating_texts(self, surface):
        """Atualiza e renderiza todos os textos flutuantes ativos."""
        if not hasattr(self, "floating_texts"):
            self.floating_texts = []
        self.floating_texts = [ft for ft in self.floating_texts if ft.update()]
        for ft in self.floating_texts:
            ft.draw(surface)

    def trigger_shake(self, intensity=0.45):
        """Aciona tremor de tela responsivo para impactos dramáticos."""
        if hasattr(self, "vfx") and self.vfx:
            self.vfx.trigger_shake(intensity)

    def spawn_particles_slash(self, x, y, color=RED):
        if hasattr(self, "vfx") and self.vfx:
            self.vfx.emit_slash(x, y, color=color)

    def spawn_particles_block(self, x, y):
        if hasattr(self, "vfx") and self.vfx:
            self.vfx.emit_block(x, y)

    def spawn_particles_heal(self, x, y):
        if hasattr(self, "vfx") and self.vfx:
            self.vfx.emit_heal(x, y)

    def spawn_particles_madness(self, x, y):
        if hasattr(self, "vfx") and self.vfx:
            self.vfx.emit_madness(x, y)

    def update_and_render_vfx(self, surface):
        if hasattr(self, "vfx") and self.vfx:
            self.vfx.update_and_draw(surface)


    def iniciar_loja(self):
        from cartas_pool import carregar_todas_as_cartas
        from potions import obter_todas_as_pocoes
        from relics import sortear_reliquia
        try:
            pool = carregar_todas_as_cartas()
        except Exception:
            pool = pool_de_cartas

        self.loja_cartas = [
            {"carta": random.choice(pool).clone(), "preco": random.randint(45, 75)}
            for _ in range(3)
        ]
        self.loja_pocoes = [
            {"pocao": p.clone(), "preco": random.randint(40, 60)}
            for p in random.sample(obter_todas_as_pocoes(), min(2, len(obter_todas_as_pocoes())))
        ]
        r = sortear_reliquia(reliquias_atuais=self.protagonista.reliquias)
        self.loja_reliquias = [
            {"reliquia": r, "preco": random.randint(140, 180)}
        ] if r else []
        self.modo_remocao = False

        from sprite_manager import criar_sprite_mercador
        self.mercador_sprite = criar_sprite_mercador()
        if self.mercador_sprite:
            self.mercador_sprite.play("idle", loop=True)
        self.mercador_dialogo = "Ouro vivo por mercadorias raras... O que vai levar, guerreiro?"

    def iniciar_evento(self):
        from events import sortear_evento
        self.evento_atual = sortear_evento()
        self.ultimo_resultado_evento = ""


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

        mouse = pygame.mouse.get_pos()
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

            if rect.collidepoint(mouse):
                status_legendas = {
                    "VUL": ("VULNERÁVEL", "Alvo sofre +50% de dano de ataques.", ORANGE),
                    "FRA": ("FRACO", "Alvo causa 25% a menos de dano com seus ataques.", CYAN),
                    "FOR": ("FORÇA", f"+{strength} de dano extra em cada ataque.", RED),
                    "BLQ": ("BLOQUEIO", f"Absorve até {block} de dano antes do HP.", BLUE)
                }
                prefix = text[:3]
                if prefix in status_legendas:
                    st_name, st_desc, st_col = status_legendas[prefix]
                    self.status_hover_tooltip = (st_name, st_desc, st_col, mouse)

            cursor_x += width + 5

    # ----------------------------------------------------------
    # HUD
    # ----------------------------------------------------------

    def clone(self):
        """Return a deep copy of the GameState for simulation purposes."""
        import copy
        return copy.deepcopy(self)

    def render_hud(self):
        # Fundo da barra superior
        pygame.draw.rect(screen, PANEL, (0, 0, WIDTH, 108))
        pygame.draw.line(screen, (48, 52, 70), (0, 108), (WIDTH, 108), 2)

        # ---------------- PAINEL DO JOGADOR (ESQUERDA: 530px) ----------------
        player_rect = pygame.Rect(20, 12, 530, 84)
        draw_round_rect(screen, PANEL_2, player_rect, 12, (60, 65, 86), 2)

        # Linha 1: Nome, Classe, Escudo, Energia e Poções
        self.render_text(screen, self.protagonista.nome, font_medium, WHITE, 35, 18)
        self.render_text(screen, "VIAJANTE", font_tiny, (140, 145, 168), 98, 23)

        block = getattr(self.protagonista, "bloqueio", 0)
        blq_color = BLUE if block > 0 else (65, 70, 88)
        draw_round_rect(screen, (22, 26, 40), pygame.Rect(175, 18, 80, 22), 6, blq_color, 1)
        draw_icon_shield(screen, 185, 29, 5, blq_color)
        self.render_text(screen, f"BLQ {block}", font_tiny, WHITE if block > 0 else GRAY, 196, 22)

        # Energia
        max_energy = getattr(self.protagonista, "energia_maxima", 3)
        energy = getattr(self.protagonista, "energia", 0)
        for i in range(max_energy):
            cx = 282 + i * 22
            cy = 29
            draw_energy_orb(screen, cx, cy, 7, filled=(i < energy))
        self.render_text(screen, f"{energy}/{max_energy}", font_tiny, CYAN, 286 + max_energy * 22, 22)

        # Slots de Poções
        self.potion_rects = []
        poc_start_x = 420
        m_pos = pygame.mouse.get_pos()
        hovered_poc_tooltip = None

        for p_idx in range(2):
            poc_r = pygame.Rect(poc_start_x + p_idx * 48, 16, 42, 26)
            self.potion_rects.append(poc_r)
            pocao = self.protagonista.pocoes[p_idx] if p_idx < len(self.protagonista.pocoes) else None
            p_hover = poc_r.collidepoint(m_pos)

            if pocao:
                p_border = RED if pocao.efeito_tipo == "cura" else (BLUE if pocao.efeito_tipo == "bloqueio" else ORANGE)
                p_bg = (40, 24, 28) if pocao.efeito_tipo == "cura" else ((22, 32, 45) if pocao.efeito_tipo == "bloqueio" else (45, 30, 20))
                draw_round_rect(screen, (55, 32, 38) if p_hover else p_bg, poc_r, 6, p_border, 2 if p_hover else 1)
                sigla = "HP" if pocao.efeito_tipo == "cura" else ("BLQ" if pocao.efeito_tipo == "bloqueio" else "DMG")
                self.render_text(screen, sigla, font_tiny, WHITE, poc_r.centerx, poc_r.centery, center=True)
                if p_hover:
                    hovered_poc_tooltip = pocao
            else:
                draw_round_rect(screen, (22, 24, 32), poc_r, 6, (50, 52, 65), 1)
                self.render_text(screen, "VAZIO", font_tiny, (75, 78, 92), poc_r.centerx, poc_r.centery, center=True)

        # Linha 2: Barras de Vida e Sanidade
        hp = getattr(self.protagonista, "vida", 0)
        hp_max = getattr(self.protagonista, "vida_maxima", 1)
        hp_rect = pygame.Rect(35, 48, 235, 20)
        hp_hover = hp_rect.collidepoint(m_pos)
        self.draw_bar(screen, hp_rect.x, hp_rect.y, hp_rect.w, hp_rect.h, hp, hp_max, RED if not hp_hover else (240, 75, 75), f"HP {hp}/{hp_max}")
        if hp_hover:
            pygame.draw.rect(screen, GOLD, hp_rect, 2, border_radius=5)

        san = getattr(self.protagonista, "sanidade", 0)
        san_max = getattr(self.protagonista, "sanidade_max", 100)
        if san > 90:
            san_tag = "LÚCIDO"
            san_cor = (140, 235, 160)
            san_bar_col = (130, 80, 200)
        elif san > 50:
            san_tag = "PERTURBADO"
            san_cor = (255, 175, 70)
            san_bar_col = (205, 110, 50)
        else:
            san_tag = "INSANO"
            san_cor = (255, 80, 95)
            san_bar_col = (185, 35, 55)

        san_rect = pygame.Rect(285, 48, 235, 20)
        san_hover = san_rect.collidepoint(m_pos)
        self.draw_bar(screen, san_rect.x, san_rect.y, san_rect.w, san_rect.h, san, san_max, san_bar_col, f"SAN {san}/{san_max} ({san_tag})")
        if san_hover:
            pygame.draw.rect(screen, san_cor, san_rect, 2, border_radius=5)

        # ---------------- PAINEL DA JORNADA (DIREITA: 615px) ----------------
        run_rect = pygame.Rect(565, 12, WIDTH - 585, 84)
        draw_round_rect(screen, PANEL_2, run_rect, 12, (60, 65, 86), 2)

        # Linha 1: Andar, Ouro e Botão de Tela Cheia
        andar_num = self.map_system.no_atual.andar if getattr(self.map_system, "no_atual", None) else 0
        self.render_text(screen, f"ANDAR {andar_num}/15", font_medium, CYAN, 582, 18)

        # Ouro com moeda vetorial dourada
        pygame.draw.circle(screen, GOLD, (736, 29), 8)
        pygame.draw.circle(screen, (180, 140, 30), (736, 29), 8, 1)
        self.render_text(screen, f"{self.protagonista.ouro} OURO", font_medium, GOLD, 750, 18)

        # Botão Deck Viewer
        deck_rect = pygame.Rect(WIDTH - 535, 17, 95, 26)
        self.deck_button_rect = deck_rect
        d_hover = deck_rect.collidepoint(m_pos)
        draw_round_rect(screen, (36, 42, 58) if d_hover else (24, 28, 40), deck_rect, 6, CYAN if d_hover else (55, 65, 90), 1)
        self.render_text(screen, "DECK (D)", font_tiny, CYAN if d_hover else WHITE, deck_rect.centerx, deck_rect.centery, center=True)

        # Botão IA Bot (Auto-play)
        ai_rect = pygame.Rect(WIDTH - 430, 17, 105, 26)
        self.ai_button_rect = ai_rect
        ai_hover = ai_rect.collidepoint(m_pos)
        ai_color = GREEN if getattr(self, "ai_mode", False) else GRAY
        ai_bg = (24, 42, 30) if getattr(self, "ai_mode", False) else (24, 26, 36)
        draw_round_rect(screen, (32, 55, 40) if (getattr(self, "ai_mode", False) and ai_hover) else ai_bg, ai_rect, 6, ai_color, 1)
        ai_label = "IA: ATIVA (A)" if getattr(self, "ai_mode", False) else "IA: OFF (A)"
        self.render_text(screen, ai_label, font_tiny, ai_color, ai_rect.centerx, ai_rect.centery, center=True)

        # Botão de Áudio (SFX)
        snd_muted = audio_manager.esta_mutado()
        snd_rect = pygame.Rect(WIDTH - 315, 17, 105, 26)
        self.audio_button_rect = snd_rect
        snd_hover = snd_rect.collidepoint(m_pos)
        snd_color = GRAY if snd_muted else GOLD
        snd_bg = (35, 26, 26) if snd_muted else (36, 32, 22)
        draw_round_rect(screen, (48, 40, 28) if snd_hover else snd_bg, snd_rect, 6, snd_color, 1)
        snd_label = "🔇 MUDO (M)" if snd_muted else "🔊 SOM (M)"
        self.render_text(screen, snd_label, font_tiny, snd_color, snd_rect.centerx, snd_rect.centery, center=True)

        # Botão de Tela Cheia
        fs_rect = pygame.Rect(WIDTH - 200, 17, 170, 26)
        self.fs_button_rect = fs_rect
        fs_hover = fs_rect.collidepoint(m_pos)
        draw_round_rect(screen, (36, 40, 56) if fs_hover else (24, 26, 36), fs_rect, 6, GOLD if fs_hover else (65, 70, 90), 1)
        self.render_text(screen, "TELA CHEIA (F11)", font_tiny, GOLD if fs_hover else WHITE, fs_rect.centerx, fs_rect.centery, center=True)

        # Linha 2: Relíquias
        self.relic_rects = []
        rx = 582
        self.render_text(screen, "RELÍQUIAS:", font_tiny, GRAY, rx, 56)

        relics_list = getattr(self.protagonista, "reliquias", [])
        for r_idx, r in enumerate(relics_list[:8]):
            r_rect = pygame.Rect(rx + 80 + r_idx * 38, 48, 30, 30)
            self.relic_rects.append((r_rect, r))
            r_hover = r_rect.collidepoint(m_pos)
            draw_round_rect(screen, (48, 40, 60) if r_hover else (30, 26, 40), r_rect, 6, GOLD if r_hover else (120, 95, 140), 2 if r_hover else 1)
            # Runa estilizada ou primeira letra elegante
            nome_r = getattr(r, "nome", str(r))
            simbolo = nome_r[0].upper() if nome_r else "✦"
            self.render_text(screen, simbolo, font_small, GOLD if r_hover else WHITE, r_rect.centerx, r_rect.centery, center=True)

        # Determina tooltip de hover do HUD para renderização na camada superior (overlay)
        self.hud_hover_tooltip = None
        if san_hover:
            self.hud_hover_tooltip = {
                "type": "SANIDADE",
                "san": san,
                "san_max": san_max,
                "tag": san_tag,
                "tag_col": san_cor,
                "bar_col": san_bar_col
            }
        elif hp_hover:
            self.hud_hover_tooltip = {
                "type": "HP",
                "hp": hp,
                "hp_max": hp_max,
                "insano": (san <= 50)
            }
        elif hovered_poc_tooltip:
            self.hud_hover_tooltip = {
                "type": "POTION",
                "pocao": hovered_poc_tooltip,
                "pos": m_pos
            }
        else:
            for r_rect, r in self.relic_rects:
                if r_rect.collidepoint(m_pos):
                    self.hud_hover_tooltip = {
                        "type": "RELIC",
                        "relic": r,
                        "pos": m_pos
                    }
                    break

    def render_hud_tooltip(self):
        """Renderiza o tooltip ativo do HUD na camada mais alta da tela (sobrepondo arenas e menus)."""
        if not hasattr(self, "hud_hover_tooltip") or not self.hud_hover_tooltip:
            return

        tip = self.hud_hover_tooltip
        tip_type = tip.get("type")
        m_pos = pygame.mouse.get_pos()

        if tip_type == "SANIDADE":
            san = tip["san"]
            san_max = tip["san_max"]
            tag = tip["tag"]
            tag_col = tip["tag_col"]

            tw = 450
            th = 178
            tx = 250
            ty = 76

            if tx + tw > WIDTH - 15:
                tx = WIDTH - tw - 15

            tip_rect = pygame.Rect(tx, ty, tw, th)

            # Sombra suave
            shadow_rect = pygame.Rect(tx + 4, ty + 4, tw, th)
            draw_round_rect(screen, (8, 10, 15), shadow_rect, 10)

            # Painel com borda na cor do estado
            draw_round_rect(screen, (16, 18, 28), tip_rect, 10, tag_col, 2)

            # 1. Cabeçalho com ícone e badge de estado
            draw_icon_skull(screen, tx + 18, ty + 18, 10, tag_col)
            self.render_text(screen, f"SANIDADE MENTAL ({san}/{san_max})", font_medium, WHITE, tx + 34, ty + 9)

            badge_w = font_tiny.size(tag)[0] + 16
            badge_rect = pygame.Rect(tx + tw - badge_w - 14, ty + 10, badge_w, 20)
            draw_round_rect(screen, (24, 26, 38), badge_rect, 5, tag_col, 1)
            self.render_text(screen, tag, font_tiny, tag_col, badge_rect.centerx, badge_rect.centery, center=True)

            # Linha divisória
            pygame.draw.line(screen, (40, 44, 62), (tx + 12, ty + 36), (tx + tw - 12, ty + 36), 1)

            # 2. Modificadores Ativos
            cur_y = ty + 43
            self.render_text(screen, "EFEITO ATUAL:", font_tiny, GOLD, tx + 14, cur_y)

            if san > 90:
                mod_text = "Dano Causado: 1.0x  |  Dano Sofrido: 1.0x  |  Cura: 100%"
                mod_desc = "Mente estável e equilibrada. Sem penalidades ou alterações de loucura."
                mod_col = (130, 230, 160)
            elif san > 50:
                mod_text = "Dano Causado: +25% (1.25x)  |  Dano Sofrido: +50% (1.5x)"
                mod_desc = "Perturbação mental: a loucura aguça seus golpes, mas o expõe a mais dano!"
                mod_col = (255, 175, 75)
            else:
                mod_text = "Dano Causado: +50%  |  Dano Sofrido: +100% (DOBRO)  |  Curas: -50%"
                mod_desc = "Frenesi do abismo: fúria destrutiva, mas vulnerabilidade mortal e curas cortadas!"
                mod_col = (255, 80, 95)

            self.render_text(screen, mod_text, font_tiny, mod_col, tx + 106, cur_y)
            self.render_text(screen, mod_desc, font_tiny, (175, 180, 198), tx + 14, cur_y + 18)

            # Linha divisória
            cur_y += 38
            pygame.draw.line(screen, (34, 38, 54), (tx + 12, cur_y), (tx + tw - 12, cur_y), 1)
            cur_y += 6

            # 3. Escala e Limiares
            self.render_text(screen, "LIMIARES:", font_tiny, (140, 145, 165), tx + 14, cur_y)
            self.render_text(screen, "> 90: Lúcido (1.0x)  •  51-90: Perturbado (+25% atk, +50% sofrido)", font_tiny, (200, 205, 220), tx + 80, cur_y)
            self.render_text(screen, "<= 50: Insanidade Grave (+50% atk, DOBRO sofrido, curas pela metade)", font_tiny, (255, 120, 130), tx + 14, cur_y + 18)

            # 4. Caixa de Recuperação
            cur_y += 39
            rec_rect = pygame.Rect(tx + 10, cur_y, tw - 20, 24)
            draw_round_rect(screen, (22, 25, 38), rec_rect, 4, (45, 55, 75), 1)
            self.render_text(screen, "[DICA] Use Elixires da Clareza e cartas de Luz para recuperar Sanidade.", font_tiny, (135, 205, 250), rec_rect.centerx, rec_rect.centery, center=True)

        elif tip_type == "HP":
            hp = tip["hp"]
            hp_max = tip["hp_max"]
            insano = tip.get("insano", False)

            tw = 370
            th = 138 if insano else 118
            tx = 35
            ty = 76

            tip_rect = pygame.Rect(tx, ty, tw, th)
            shadow_rect = pygame.Rect(tx + 4, ty + 4, tw, th)
            draw_round_rect(screen, (8, 10, 15), shadow_rect, 10)
            draw_round_rect(screen, (16, 18, 28), tip_rect, 10, RED, 2)

            draw_icon_sword(screen, tx + 18, ty + 18, 9, RED)
            self.render_text(screen, f"PONTOS DE VIDA ({hp}/{hp_max})", font_medium, WHITE, tx + 34, ty + 9)

            pct = int((hp / max(1, hp_max)) * 100)
            pct_col = GREEN if pct > 60 else (ORANGE if pct > 30 else RED)
            pct_badge = f"{pct}% HP"
            badge_w = font_tiny.size(pct_badge)[0] + 16
            badge_rect = pygame.Rect(tx + tw - badge_w - 14, ty + 10, badge_w, 20)
            draw_round_rect(screen, (24, 26, 38), badge_rect, 5, pct_col, 1)
            self.render_text(screen, pct_badge, font_tiny, pct_col, badge_rect.centerx, badge_rect.centery, center=True)

            pygame.draw.line(screen, (40, 44, 62), (tx + 12, ty + 36), (tx + tw - 12, ty + 36), 1)

            cur_y = ty + 44
            self.render_text(screen, "• Condição Vital: Se seus Pontos de Vida chegarem a 0, a jornada termina.", font_tiny, (200, 205, 220), tx + 14, cur_y)
            cur_y += 20

            if insano:
                self.render_text(screen, "• [ALERTA] Sob Insanidade Grave, curas são reduzidas em 50%!", font_tiny, (255, 95, 105), tx + 14, cur_y)
                cur_y += 20

            rec_rect = pygame.Rect(tx + 10, cur_y, tw - 20, 24)
            draw_round_rect(screen, (22, 25, 38), rec_rect, 4, (45, 55, 75), 1)
            self.render_text(screen, "[DICA] Curar Vida na Fogueira (+30% HP), Poções ou cartas de Dreno.", font_tiny, (135, 205, 250), rec_rect.centerx, rec_rect.centery, center=True)

        elif tip_type == "POTION":
            pocao = tip.get("pocao")
            if pocao:
                p_tip = pygame.Rect(m_pos[0] + 12, m_pos[1] + 16, 230, 52)
                draw_round_rect(screen, (20, 22, 32), p_tip, 6, GOLD, 1)
                self.render_text(screen, pocao.nome, font_tiny, GOLD, p_tip.x + 8, p_tip.y + 6)
                self.render_text(screen, pocao.descricao, font_tiny, WHITE, p_tip.x + 8, p_tip.y + 24, max_width=214)

        elif tip_type == "RELIC":
            r = tip.get("relic")
            if r:
                r_nome = getattr(r, "nome", str(r))
                r_desc = getattr(r, "descricao", "Relíquia Ancestral")
                r_rar = getattr(r, "raridade", "Comum")
                tip_rect = pygame.Rect(max(10, min(WIDTH - 300, m_pos[0] - 140)), m_pos[1] + 16, 290, 62)
                draw_round_rect(screen, (18, 20, 30), tip_rect, 8, GOLD, 1)
                self.render_text(screen, f"{r_nome} ({r_rar})", font_tiny, GOLD, tip_rect.x + 10, tip_rect.y + 7)
                self.render_text(screen, r_desc, font_tiny, WHITE, tip_rect.x + 10, tip_rect.y + 27, max_width=270)

        self.hud_hover_tooltip = None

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
            icon_fn = lambda s, cx, cy: draw_icon_skull(s, cx, cy, 6, (210, 90, 210))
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

        m_pos = pygame.mouse.get_pos()
        if pill_rect.collidepoint(m_pos):
            int_descs = {
                "ataque": ("INTENÇÃO: ATAQUE", f"Causará {dano if 'dano' in locals() else 0} de dano ao herói.", RED),
                "defesa": ("INTENÇÃO: DEFESA", f"Ganhará {val if 'val' in locals() else 0} de Bloqueio protetor.", BLUE),
                "debuff": ("INTENÇÃO: ENFRAQUECER", f"Aplicará o debuff {debuff.title() if 'debuff' in locals() and debuff else ''} ao herói.", PURPLE),
                "buff": ("INTENÇÃO: FORTALECER", f"Aumentará seus atributos em +{val if 'val' in locals() else 0}.", GOLD),
                "dano_sanidade": ("INTENÇÃO: ATAQUE PSÍQUICO", f"Abalará sua mente causando -{val if 'val' in locals() else 0} de Sanidade!", (210, 90, 210))
            }
            if tipo in int_descs:
                n, d, c = int_descs[tipo]
                self.status_hover_tooltip = (n, d, c, m_pos)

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

    def draw_card(self, carta, x, y, width=150, height=220,
                  hover=False, disabled=False):

        rarity = getattr(carta, "raridade", "Comum")
        border_color = RARITY_COLORS.get(rarity, GRAY)

        base_color = CARD_HOVER if hover else CARD
        if disabled:
            base_color = (25, 27, 36)
            border_color = (60, 62, 75)

        lift = 24 if hover else 0
        rect = pygame.Rect(x, y - lift, width, height)

        # Sombra sutil sob hover
        if hover:
            shadow_rect = pygame.Rect(x + 3, y - lift + 5, width, height)
            draw_round_rect(screen, (8, 9, 14), shadow_rect, 12)

        # Corpo da carta
        draw_round_rect(screen, base_color, rect, 12, border_color if not hover else GOLD, 2 if not hover else 3)

        # Faixa superior de raridade
        pygame.draw.rect(screen, border_color, (rect.left + 8, rect.top + 3, rect.width - 16, 3), border_radius=2)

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
        orb_cx = rect.left + 17
        orb_cy = rect.top + 18
        orb_color = BLUE if not disabled else (50, 54, 66)
        pygame.draw.circle(screen, (20, 22, 32), (orb_cx, orb_cy), 13)
        pygame.draw.circle(screen, orb_color, (orb_cx, orb_cy), 11)
        pygame.draw.circle(screen, WHITE if not disabled else GRAY, (orb_cx, orb_cy), 11, 1)
        self.render_text(screen, str(custo), font_small, WHITE if not disabled else GRAY, orb_cx, orb_cy, center=True)

        # Nome da carta com ajuste de tamanho para não cortar
        nome = getattr(carta, "nome", "Carta")
        title_font = font_tiny if len(nome) > 13 else font_small
        self.render_text(
            screen,
            nome,
            title_font,
            WHITE if not disabled else GRAY,
            rect.left + 35,
            rect.top + 10,
            max_width=width - 40
        )

        # Tag de categoria padronizada
        cat_rect = pygame.Rect(rect.centerx - 37, rect.top + 38, 74, 15)
        draw_round_rect(screen, (18, 20, 28), cat_rect, 4, cat_color, 1)
        self.render_text(screen, cat_name, font_tiny, cat_color, rect.centerx, rect.top + 45, center=True)

        # Caixa ilustrativa central
        art_rect = pygame.Rect(rect.left + 12, rect.top + 57, width - 24, 52)
        draw_round_rect(screen, (19, 20, 28), art_rect, 6, (44, 48, 62), 1)
        if cat_name == "ATAQUE":
            draw_icon_sword(screen, art_rect.centerx, art_rect.centery, 15, RED)
        elif cat_name == "DEFESA":
            draw_icon_shield(screen, art_rect.centerx, art_rect.centery, 15, BLUE)
        elif cat_name == "RITUAL":
            draw_icon_skull(screen, art_rect.centerx, art_rect.centery, 15, PURPLE)
        else:
            draw_icon_flame(screen, art_rect.centerx, art_rect.centery, 15, CYAN)

        # Badge de estatística (SEM DUPLICAÇÃO DE TEXTO!)
        stat_y = rect.top + 115
        hits = getattr(carta, "hits", 1)
        has_stat = False

        if dano > 0 and bloqueio > 0:
            self.draw_stat_pill(rect.left + 8, stat_y, f"ATQ {dano}", RED, icon_fn=lambda s, cx, cy: draw_icon_sword(s, cx, cy, 5, RED))
            self.draw_stat_pill(rect.left + 74, stat_y, f"DEF {bloqueio}", BLUE, icon_fn=lambda s, cx, cy: draw_icon_shield(s, cx, cy, 5, BLUE))
            has_stat = True
        elif dano > 0:
            d_str = f"DANO {dano}" + (f" x{hits}" if hits > 1 else "")
            self.draw_stat_pill(rect.centerx - 45, stat_y, d_str, RED, w=90, icon_fn=lambda s, cx, cy: draw_icon_sword(s, cx, cy, 5, RED))
            has_stat = True
        elif bloqueio > 0:
            self.draw_stat_pill(rect.centerx - 45, stat_y, f"BLQ {bloqueio}", BLUE, w=90, icon_fn=lambda s, cx, cy: draw_icon_shield(s, cx, cy, 5, BLUE))
            has_stat = True
        elif getattr(carta, "draw", 0) > 0:
            self.draw_stat_pill(rect.centerx - 45, stat_y, f"COMPRA {carta.draw}", CYAN, w=90)
            has_stat = True
        elif getattr(carta, "sanidade_mod", 0) != 0:
            s_col = PURPLE if carta.sanidade_mod < 0 else GREEN
            self.draw_stat_pill(rect.centerx - 45, stat_y, f"SAN {carta.sanidade_mod:+}", s_col, w=90)
            has_stat = True

        # Descrição limpa e legível
        desc_y = rect.top + (142 if has_stat else 122)
        self.render_text(
            screen,
            getattr(carta, "descricao", ""),
            font_tiny,
            (180, 185, 202) if not disabled else (100, 105, 118),
            rect.centerx,
            desc_y,
            center=True,
            max_width=width - 20
        )

        return rect

    # ----------------------------------------------------------
    # Registro de Batalha (Método do GameState)
    # ----------------------------------------------------------

    def render_battle_log(self, x, y, w=350, h=160):
        render_battle_log(self, x, y, w, h)

    # ----------------------------------------------------------
    # Tooltip de carta com Glossário e Legendas de Efeitos
    # ----------------------------------------------------------

    def draw_card_tooltip(self, carta, mouse_x, mouse_y):
        tooltip_w = 370

        # 1. Determina palavras-chave e legendas aplicáveis a esta carta
        glossario = {
            "vulneravel": ("VULNERÁVEL", (235, 115, 75), "Alvo sofre +50% de dano de ataques."),
            "fraco": ("FRACO", (135, 185, 225), "Alvo causa 25% a menos de dano com seus golpes."),
            "forca": ("FORÇA", (245, 185, 65), "+1 de dano por ponto em cada golpe desferido."),
            "bloqueio": ("BLOQUEIO", (70, 160, 245), "Protege o HP contra danos até o próximo turno."),
            "sanidade": ("SANIDADE", (185, 105, 245), "51-90: Perturbado (+25% atk, +50% sofrido). <=50: Insano (dano sofrido x2, curas -50%)."),
            "ritual": ("RITUAL", (210, 80, 230), "Magia proibida. A carta é exilada após o uso."),
            "exaure": ("EXAURE", (220, 80, 80), "Removida do baralho até o fim do combate."),
            "custo_hp": ("CUSTO HP", (230, 60, 60), "Consome a vida do herói diretamente para conjurar."),
            "lifesteal": ("DRENO", (80, 210, 130), "Recupera HP igual à metade do dano causado."),
            "compra": ("COMPRA", (100, 205, 255), "Saca novas cartas do baralho para a sua mão."),
            "retida": ("RETIDA", (240, 210, 90), "Não é descartada da mão ao encerrar o turno."),
            "eterea": ("ETÉREA", (140, 210, 240), "Se não for jogada no turno sacado, é exaurida.")
        }

        desc_lower = getattr(carta, "descricao", "").lower()
        nome_lower = getattr(carta, "nome", "").lower()
        kws = []

        if getattr(carta, "vulneravel", 0) > 0 or "vulnerável" in desc_lower:
            kws.append(glossario["vulneravel"])
        if getattr(carta, "fraco", 0) > 0 or "fraco" in desc_lower:
            kws.append(glossario["fraco"])
        if getattr(carta, "forca", 0) > 0 or "força" in desc_lower:
            kws.append(glossario["forca"])
        if getattr(carta, "ritual", False) or "ritual" in desc_lower or "ritual" in nome_lower:
            kws.append(glossario["ritual"])
        elif getattr(carta, "exaustao", False) or "exaure" in desc_lower or "exaurida" in desc_lower:
            kws.append(glossario["exaure"])
        if getattr(carta, "sanidade_mod", 0) != 0 or "sanidade" in desc_lower:
            kws.append(glossario["sanidade"])
        if getattr(carta, "custo_hp", 0) > 0 or "custo de hp" in desc_lower or "custa " in desc_lower:
            kws.append(glossario["custo_hp"])
        if getattr(carta, "efeito_especial", None) == "lifesteal" or "dreno" in desc_lower or "recupera" in desc_lower:
            kws.append(glossario["lifesteal"])
        if getattr(carta, "draw", 0) > 0 or "compra" in desc_lower:
            if glossario["compra"] not in kws:
                kws.append(glossario["compra"])
        if getattr(carta, "retida", False) or "retida" in desc_lower:
            kws.append(glossario["retida"])
        if getattr(carta, "ethereal", False) or "etérea" in desc_lower:
            kws.append(glossario["eterea"])

        # Limita a no máximo 3 legendas mais relevantes
        kws = kws[:3]

        # Estatísticas numéricas da carta
        stats = []
        if getattr(carta, "dano", 0):
            hits = getattr(carta, "hits", 1)
            stats.append((f"{carta.dano}x{hits} DANO" if hits > 1 else f"{carta.dano} DANO", (235, 90, 90)))
        if getattr(carta, "bloqueio", 0):
            stats.append((f"{carta.bloqueio} BLOQ", (80, 160, 240)))
        if getattr(carta, "custo_hp", 0):
            stats.append((f"-{carta.custo_hp} HP", (230, 70, 70)))
        if getattr(carta, "sanidade_mod", 0):
            mod = carta.sanidade_mod
            stats.append((f"{mod:+} SAN", (190, 110, 245) if mod < 0 else (90, 220, 160)))
        if getattr(carta, "draw", 0):
            stats.append((f"+{carta.draw} COMPRA", (100, 205, 255)))

        # Quebra a descrição para calcular altura exata
        desc_text = getattr(carta, "descricao", "")
        desc_words = desc_text.split()
        desc_lines = []
        cur_line = ""
        for w in desc_words:
            t = f"{cur_line} {w}".strip()
            if font_tiny.size(t)[0] <= tooltip_w - 30:
                cur_line = t
            else:
                desc_lines.append(cur_line)
                cur_line = w
        if cur_line:
            desc_lines.append(cur_line)
        desc_h = max(18, len(desc_lines) * 16)

        # Cálculo dinâmico de altura sem corte
        tooltip_h = 74 + (26 if stats else 0) + desc_h + 10
        if kws:
            kw_total_h = 24
            for tag, col, desc in kws:
                tag_w = font_tiny.size(tag)[0] + 10
                kw_max_w = tooltip_w - tag_w - 35
                d_words = desc.split()
                d_lines_c = 0
                d_cur = ""
                for dw in d_words:
                    d_cand = f"{d_cur} {dw}".strip()
                    if font_tiny.size(d_cand)[0] <= kw_max_w:
                        d_cur = d_cand
                    else:
                        d_lines_c += 1
                        d_cur = dw
                if d_cur:
                    d_lines_c += 1
                kw_total_h += max(24, d_lines_c * 16 + 6)
            tooltip_h += kw_total_h

        # Centraliza acima da mão de cartas
        x = max(20, min(WIDTH - tooltip_w - 20, mouse_x - tooltip_w // 2))
        y = 485 - tooltip_h - 12
        if y < 118:
            y = 118

        rect = pygame.Rect(x, y, tooltip_w, tooltip_h)
        rarity_color = RARITY_COLORS.get(getattr(carta, "raridade", "Comum"), GRAY)

        # Fundo do tooltip com borda destacada na cor da raridade
        draw_round_rect(screen, (16, 18, 27), rect, 10, rarity_color, 2)

        # 1. Cabeçalho (Título e Custo)
        self.render_text(screen, getattr(carta, "nome", "Carta"), font_medium, WHITE, x + 15, y + 10)

        tipo_str = "RITUAL" if getattr(carta, "ritual", False) else ("ATAQUE" if getattr(carta, "dano", 0) > 0 else ("DEFESA" if getattr(carta, "bloqueio", 0) > 0 else "HABILIDADE"))
        raridade_str = getattr(carta, "raridade", "Comum").upper()
        custo_str = f"CUSTO: {getattr(carta, 'custo_energia', 0)} ENERGIA"

        self.render_text(screen, f"[{raridade_str}]  •  [{tipo_str}]  •  {custo_str}", font_tiny, rarity_color, x + 15, y + 34)

        # Linha divisória
        pygame.draw.line(screen, (38, 42, 58), (x + 12, y + 54), (x + tooltip_w - 12, y + 54), 1)

        cur_y = y + 62

        # 2. Linha de Atributos (se houver)
        if stats:
            stat_x = x + 15
            for txt, col in stats:
                tw = font_tiny.size(txt)[0] + 12
                p_rect = pygame.Rect(stat_x, cur_y, tw, 18)
                draw_round_rect(screen, (24, 28, 40), p_rect, 4, col, 1)
                self.render_text(screen, txt, font_tiny, col, p_rect.centerx, p_rect.centery, center=True)
                stat_x += tw + 8
            cur_y += 24

        # 3. Descrição Detalhada Multi-linha
        for l in desc_lines:
            self.render_text(screen, l, font_tiny, (200, 205, 220), x + 15, cur_y)
            cur_y += 16
        cur_y += 6

        # 4. Glossário / Legenda de Efeitos (O que cada efeito causa)
        if kws:
            pygame.draw.line(screen, (34, 38, 52), (x + 12, cur_y - 2), (x + tooltip_w - 12, cur_y - 2), 1)
            self.render_text(screen, "LEGENDA DE EFEITOS:", font_tiny, GOLD, x + 15, cur_y + 2)
            cur_y += 20
            for tag, col, desc in kws:
                tag_w = font_tiny.size(tag)[0] + 10
                tag_rect = pygame.Rect(x + 15, cur_y, tag_w, 18)
                draw_round_rect(screen, (22, 24, 34), tag_rect, 4, col, 1)
                self.render_text(screen, tag, font_tiny, col, tag_rect.centerx, tag_rect.centery, center=True)

                kw_max_w = tooltip_w - tag_w - 35
                d_words = desc.split()
                d_lines_c = 0
                d_cur = ""
                for dw in d_words:
                    d_cand = f"{d_cur} {dw}".strip()
                    if font_tiny.size(d_cand)[0] <= kw_max_w:
                        d_cur = d_cand
                    else:
                        d_lines_c += 1
                        d_cur = dw
                if d_cur:
                    d_lines_c += 1
                d_h = max(18, d_lines_c * 16)

                self.render_text(screen, desc, font_tiny, (180, 185, 200), x + 15 + tag_w + 8, cur_y + 2, max_width=kw_max_w)
                cur_y += max(24, d_h + 6)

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

        # Concede Ouro e Relíquias por vitória
        ouro_ganho = random.randint(15, 25)
        no = getattr(self.map_system, "no_atual", None)
        if no and no.tipo == "elite":
            ouro_ganho += random.randint(25, 45)
            from relics import sortear_reliquia
            reliquia_elite = sortear_reliquia(reliquias_atuais=self.protagonista.reliquias)
            if reliquia_elite:
                self.protagonista.adicionar_reliquia(reliquia_elite)
        elif no and no.tipo == "boss":
            from relics import sortear_reliquia
            reliquia_boss = sortear_reliquia(raridade="Boss", reliquias_atuais=self.protagonista.reliquias)
            if reliquia_boss:
                self.protagonista.adicionar_reliquia(reliquia_boss)

        self.protagonista.ouro += ouro_ganho
        self.protagonista.ao_vencer_combate()


    # ----------------------------------------------------------
    # Limpar combate
    # ----------------------------------------------------------

    def finalizar_encontro(self):
        self.protagonista.forca = 0
        self.protagonista.vulneravel = 0
        self.protagonista.fraco = 0
        self.protagonista.bloqueio = 0

        # Devolve mão, descarte e exílio ao baralho, purgando status temporários (Queimadura)
        if hasattr(self.protagonista, "baralho"):
            self.protagonista.baralho = [c for c in self.protagonista.baralho if c.nome != "Queimadura"]
            if hasattr(self.protagonista, "mao"):
                self.protagonista.baralho.extend([c for c in self.protagonista.mao if c.nome != "Queimadura"])
                self.protagonista.mao.clear()
            if hasattr(self.protagonista, "descarte"):
                self.protagonista.baralho.extend([c for c in self.protagonista.descarte if c.nome != "Queimadura"])
                self.protagonista.descarte.clear()
            if hasattr(self.protagonista, "exilio"):
                self.protagonista.baralho.extend([c for c in self.protagonista.exilio if c.nome != "Queimadura"])
                self.protagonista.exilio.clear()


# ==============================================================
# REGISTRO DE BATALHA
# ==============================================================

def render_battle_log(game, x, y, w=350, h=160):
    """Desenha o painel translúcido de registro das últimas ações de combate."""
    log_rect = pygame.Rect(x, y, w, h)
    draw_round_rect(screen, (16, 18, 27), log_rect, 10, (52, 56, 74), 1)

    # Cabeçalho do log
    game.render_text(screen, "REGISTRO DE COMBATE", font_tiny, GOLD, x + 14, y + 8)
    pygame.draw.line(screen, (38, 42, 58), (x + 10, y + 26), (x + w - 10, y + 26), 1)

    entries = getattr(game, "battle_log", [])[-5:]
    if not entries:
        game.render_text(screen, "Aguardando primeira ação...", font_tiny, GRAY, x + 14, y + 36)
    else:
        yy = y + 32
        for entry in entries:
            txt = entry.get("text", "")
            col = entry.get("color", WHITE)
            game.render_text(screen, txt, font_tiny, col, x + 14, yy, max_width=w - 28)
            yy += 24


# ==============================================================
# INÍCIO
# ==============================================================

def render_start(game):

    # Fundo atmosférico da Catedral com vinheta escura
    bg_scene = get_scene_background("Cathedral", darken=140)
    if bg_scene:
        screen.blit(bg_scene, (0, 0))
    else:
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

    # Registro de carreira persistente
    try:
        hist = run_history.carregar_historico()
        st = hist.get("stats", {})
        runs_tot = st.get("runs_totais", 0)
        vits = st.get("vitorias", 0)
        recorde = st.get("andar_maximo", 0)
        relics_cnt = len(st.get("reliquias_descobertas", []))
        if runs_tot > 0:
            stats_tag = f"HISTÓRICO: {runs_tot} RUNS • {vits} VITÓRIAS • RECORDE: ANDAR {recorde}/15 • {relics_cnt} RELÍQUIAS"
            sw = font_tiny.size(stats_tag)[0] + 24
            s_rect = pygame.Rect(WIDTH // 2 - sw // 2, 365, sw, 26)
            draw_round_rect(screen, (22, 24, 34), s_rect, 6, (80, 85, 110), 1)
            game.render_text(screen, stats_tag, font_tiny, GOLD, WIDTH // 2, 378, center=True)
    except Exception:
        pass

    try:
        from save_system import tem_save
        if tem_save():
            save_tag = f"💾 BARALHO PERSISTENTE SALVO NO PC: {len(game.protagonista.baralho)} CARTAS"
            sw2 = font_tiny.size(save_tag)[0] + 24
            s_rect2 = pygame.Rect(WIDTH // 2 - sw2 // 2, 400, sw2, 26)
            draw_round_rect(screen, (20, 28, 38), s_rect2, 6, (60, 120, 180), 1)
            game.render_text(screen, save_tag, font_tiny, CYAN, WIDTH // 2, 413, center=True)
    except Exception:
        pass

    # Herói animado no menu principal
    if hasattr(game, "heroi_sprite") and game.heroi_sprite:
        game.heroi_sprite.update()
        game.heroi_sprite.draw(screen, WIDTH // 2, 530)

    btn_rect = pygame.Rect(
        WIDTH // 2 - 135, 565, 270, 58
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

    # Cenário de fundo temático
    bg_nome = "Cathedral" if (game.inimigo and ("Elite" in game.inimigo.nome or "CHEFE" in game.inimigo.nome)) else "Runnes"
    bg_scene = get_scene_background(bg_nome, darken=170)
    if bg_scene:
        screen.blit(bg_scene, (0, 0))
    else:
        screen.fill(BG)

    game.render_hud()

    # Battlefield Arena
    arena_rect = pygame.Rect(30, 118, WIDTH - 60, 275)
    draw_round_rect(screen, (18, 19, 27), arena_rect, 14, (45, 48, 65), 2)

    # Banner do Turno (Centro Superior da Arena)
    turn_rect = pygame.Rect(WIDTH // 2 - 80, 126, 160, 26)
    draw_round_rect(screen, (36, 32, 22), turn_rect, 6, GOLD, 1)
    game.render_text(screen, "SEU TURNO", font_tiny, GOLD, WIDTH // 2, 139, center=True)

    # Registro de Batalha (Centro da Arena entre os dois lutadores)
    render_battle_log(game, WIDTH // 2 - 175, 160, w=350, h=165)

    # Herói no lado esquerdo da arena (X=260, Chão=350)
    if not hasattr(game, "heroi_sprite") or game.heroi_sprite is None:
        game.heroi_sprite = criar_sprite_heroi()
    game.heroi_sprite.update()
    game.heroi_sprite.draw(screen, 260, 350)

    # Placa de nome e status do Herói
    hero_name_rect = pygame.Rect(260 - 75, 356, 150, 18)
    draw_round_rect(screen, (25, 27, 38), hero_name_rect, 5, (65, 68, 85), 1)
    game.render_text(screen, game.protagonista.nome, font_tiny, WHITE, 260, 365, center=True)

    if getattr(game.protagonista, "bloqueio", 0) > 0:
        blq = game.protagonista.bloqueio
        blq_rect = pygame.Rect(260 - 50, 376, 100, 14)
        draw_round_rect(screen, (22, 38, 62), blq_rect, 4, BLUE, 1)
        game.render_text(screen, f"ESCUDO: {blq}", font_tiny, CYAN, 260, 383, center=True)

    game.draw_status_chips(game.protagonista, 160, 394, max_width=200)

    # Inimigo no lado direito da arena (X=940, Chão=350)
    if game.inimigo:
        if not hasattr(game, "inimigo_sprite") or game.inimigo_sprite is None:
            game.inimigo_sprite = criar_sprite_inimigo(game.inimigo.nome)
        game.inimigo_sprite.update()
        game.inimigo_sprite.draw(screen, 940, 350)

        # Balão de Intenção flutuante acima da cabeça do Inimigo
        if hasattr(game.inimigo, "intencao") and game.inimigo.intencao:
            desc = game.inimigo.obter_descricao_intencao()
            for emoji in ["⚔️", "🛡️", "💀", "💪", "🧠"]:
                desc = desc.replace(emoji, "")
            intent_bubble = pygame.Rect(940 - 110, 136, 220, 24)
            draw_round_rect(screen, (28, 22, 32), intent_bubble, 6, GOLD, 1)
            game.render_text(screen, desc.strip().upper(), font_tiny, GOLD, 940, 148, center=True)

        # Placa com nome do Inimigo
        name_rect = pygame.Rect(940 - 95, 354, 190, 18)
        draw_round_rect(screen, (25, 27, 38), name_rect, 5, (65, 68, 85), 1)
        game.render_text(screen, game.inimigo.nome, font_tiny, WHITE, 940, 363, center=True)

        # Barra de Vida do Inimigo com bloco
        ehp = getattr(game.inimigo, "vida", 0)
        ehp_max = getattr(game.inimigo, "vida_maxima", 1)
        game.draw_bar(screen, 940 - 80, 374, 160, 14, ehp, ehp_max, RED, f"{ehp}/{ehp_max}")

        eblock = getattr(game.inimigo, "bloqueio", 0)
        if eblock > 0:
            eblq_r = pygame.Rect(940 - 45, 390, 90, 14)
            draw_round_rect(screen, (22, 38, 62), eblq_r, 4, BLUE, 1)
            game.render_text(screen, f"BLQ {eblock}", font_tiny, CYAN, 940, 397, center=True)

        # Chips de status do inimigo
        game.draw_status_chips(game.inimigo, 840, 394 if eblock == 0 else 408, max_width=200)

    # Deck and Discard counters at bottom
    deck = getattr(game.protagonista, "baralho", [])
    descarte = getattr(game.protagonista, "descarte", [])
    m_pos = pygame.mouse.get_pos()

    # Draw Pile Pill (Inferior Esquerdo - Clicável)
    draw_pile_rect = pygame.Rect(30, HEIGHT - 68, 145, 44)
    dp_hover = draw_pile_rect.collidepoint(m_pos)
    draw_round_rect(screen, (32, 38, 54) if dp_hover else (24, 26, 36), draw_pile_rect, 8, CYAN if dp_hover else (55, 60, 78), 2 if dp_hover else 1)
    game.render_text(screen, f"BARALHO: {len(deck)}", font_small, CYAN if dp_hover else (160, 210, 240), draw_pile_rect.centerx, draw_pile_rect.centery, center=True)
    game.draw_pile_rect = draw_pile_rect

    # Discard Pile Pill (Inferior Esquerdo - Clicável)
    discard_rect = pygame.Rect(185, HEIGHT - 68, 145, 44)
    disc_hover = discard_rect.collidepoint(m_pos)
    draw_round_rect(screen, (32, 36, 48) if disc_hover else (24, 26, 36), discard_rect, 8, WHITE if disc_hover else (55, 60, 78), 2 if disc_hover else 1)
    game.render_text(screen, f"DESCARTE: {len(descarte)}", font_small, WHITE if disc_hover else GRAY, discard_rect.centerx, discard_rect.centery, center=True)
    game.discard_rect = discard_rect

    # Reroll (Mudar Mão) Button
    rerolls = getattr(game.protagonista, "rerolls_disponiveis", 0)
    reroll_rect = pygame.Rect(WIDTH - 380, HEIGHT - 68, 175, 46)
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

    # End Turn Button (Inferior Direito)
    end_rect = pygame.Rect(WIDTH - 195, HEIGHT - 68, 175, 46)
    btn_end = draw_button(
        "ENCERRAR TURNO",
        end_rect.x,
        end_rect.y,
        end_rect.w,
        end_rect.h,
        hover=end_rect.collidepoint(pygame.mouse.get_pos()),
        accent_color=RED
    )

    # Cartas na Mão (Organização limpa sem sobreposição com botões)
    mao = getattr(game.protagonista, "mao", [])
    num_cartas = len(mao)
    card_w = 150
    card_h = 220
    card_y = 485  # Termina em 705, com 27px de distância limpa dos botões (732)
    gap = 14

    total_w = num_cartas * card_w + max(0, num_cartas - 1) * gap
    start_x = max(25, (WIDTH - total_w) // 2)

    mouse = pygame.mouse.get_pos()
    hovered_card = None

    # Passo 1: Detecta qual carta está com hover
    for i, carta in enumerate(mao):
        x = start_x + i * (card_w + gap)
        normal_rect = pygame.Rect(x, card_y, card_w, card_h)
        if normal_rect.collidepoint(mouse):
            hovered_card = carta
            break

    # Passo 2: Desenha todas as cartas SEM hover primeiro
    for i, carta in enumerate(mao):
        if carta == hovered_card:
            continue
        x = start_x + i * (card_w + gap)
        custo = getattr(carta, "custo_energia", 0)
        energia = getattr(game.protagonista, "energia", 0)
        disabled = energia < custo
        game.draw_card(carta, x, card_y, width=card_w, height=card_h, hover=False, disabled=disabled)

    # Passo 3: Desenha a carta com hover POR CIMA de todas, sem duplicar o fundo!
    if hovered_card is not None:
        index = mao.index(hovered_card)
        x = start_x + index * (card_w + gap)
        energia = getattr(game.protagonista, "energia", 0)
        disabled = energia < getattr(hovered_card, "custo_energia", 0)

        game.draw_card(hovered_card, x, card_y, width=card_w, height=card_h, hover=True, disabled=disabled)
        game.draw_card_tooltip(hovered_card, mouse[0], mouse[1])
        game.hovered_card = hovered_card
    else:
        game.hovered_card = None

    # Renderiza tooltip de status chip (se o mouse estiver sobre um badge de status)
    if hasattr(game, "status_hover_tooltip") and game.status_hover_tooltip:
        st_name, st_desc, st_col, m_pos = game.status_hover_tooltip
        tw = 265
        th = 52
        tx = max(10, min(WIDTH - tw - 10, m_pos[0] + 12))
        ty = max(10, min(HEIGHT - th - 10, m_pos[1] - th - 6))
        s_rect = pygame.Rect(tx, ty, tw, th)
        draw_round_rect(screen, (16, 18, 27), s_rect, 8, st_col, 2)
        game.render_text(screen, st_name, font_tiny, st_col, tx + 10, ty + 8)
        game.render_text(screen, st_desc, font_tiny, (200, 205, 220), tx + 10, ty + 26, max_width=tw - 20)
        game.status_hover_tooltip = None

    return btn_end, btn_reroll


def render_enemy_turn(game):

    # Cenário de fundo temático
    bg_nome = "Cathedral" if (game.inimigo and ("Elite" in game.inimigo.nome or "CHEFE" in game.inimigo.nome)) else "Runnes"
    bg_scene = get_scene_background(bg_nome, darken=170)
    if bg_scene:
        screen.blit(bg_scene, (0, 0))
    else:
        screen.fill(BG)

    game.render_hud()

    # Battlefield Arena
    arena_rect = pygame.Rect(30, 118, WIDTH - 60, 275)
    draw_round_rect(screen, (18, 19, 27), arena_rect, 14, (65, 35, 42), 2)

    # Turn Banner (Enemy Turn)
    turn_rect = pygame.Rect(WIDTH // 2 - 100, 126, 200, 26)
    draw_round_rect(screen, (48, 22, 28), turn_rect, 6, RED, 1)
    game.render_text(screen, "TURNO DO INIMIGO", font_tiny, RED, WIDTH // 2, 139, center=True)

    # Registro de Batalha (Centro da Arena)
    render_battle_log(game, WIDTH // 2 - 175, 160, w=350, h=165)

    # Herói no lado esquerdo da arena (X=260, Chão=350)
    if not hasattr(game, "heroi_sprite") or game.heroi_sprite is None:
        game.heroi_sprite = criar_sprite_heroi()
    game.heroi_sprite.update()
    game.heroi_sprite.draw(screen, 260, 350)

    # Placa do Herói
    hero_name_rect = pygame.Rect(260 - 75, 356, 150, 18)
    draw_round_rect(screen, (25, 27, 38), hero_name_rect, 5, (65, 68, 85), 1)
    game.render_text(screen, game.protagonista.nome, font_tiny, WHITE, 260, 365, center=True)

    if getattr(game.protagonista, "bloqueio", 0) > 0:
        blq = game.protagonista.bloqueio
        blq_rect = pygame.Rect(260 - 50, 376, 100, 14)
        draw_round_rect(screen, (22, 38, 62), blq_rect, 4, BLUE, 1)
        game.render_text(screen, f"ESCUDO: {blq}", font_tiny, CYAN, 260, 383, center=True)

    # Inimigo no lado direito da arena (X=940, Chão=350)
    if game.inimigo:
        if not hasattr(game, "inimigo_sprite") or game.inimigo_sprite is None:
            game.inimigo_sprite = criar_sprite_inimigo(game.inimigo.nome)

        # Dispara animação de ataque do inimigo e tremor do herói
        if game.enemy_turn_timer == 35:
            game.inimigo_sprite.trigger_attack()
            game.heroi_sprite.trigger_hurt()

        game.inimigo_sprite.update()
        game.inimigo_sprite.draw(screen, 940, 350)

        intencao_desc = game.inimigo.obter_descricao_intencao()
        for emoji in ["⚔️", "🛡️", "💀", "💪", "🧠"]:
            intencao_desc = intencao_desc.replace(emoji, "")
        action_bubble = pygame.Rect(940 - 110, 136, 220, 24)
        draw_round_rect(screen, (48, 22, 28), action_bubble, 6, RED, 1)
        game.render_text(screen, f"EXECUTANDO: {intencao_desc.strip().upper()}", font_tiny, WHITE, 940, 148, center=True)

        name_rect = pygame.Rect(940 - 95, 354, 190, 18)
        draw_round_rect(screen, (25, 27, 38), name_rect, 5, (65, 68, 85), 1)
        game.render_text(screen, game.inimigo.nome, font_tiny, WHITE, 940, 363, center=True)

        ehp = getattr(game.inimigo, "vida", 0)
        ehp_max = getattr(game.inimigo, "vida_maxima", 1)
        game.draw_bar(screen, 940 - 80, 374, 160, 14, ehp, ehp_max, RED, f"{ehp}/{ehp_max}")

        eblock = getattr(game.inimigo, "bloqueio", 0)
        if eblock > 0:
            eblq_r = pygame.Rect(940 - 45, 390, 90, 14)
            draw_round_rect(screen, (22, 38, 62), eblq_r, 4, BLUE, 1)
            game.render_text(screen, f"BLQ {eblock}", font_tiny, CYAN, 940, 397, center=True)

        game.draw_status_chips(game.inimigo, 840, 394 if eblock == 0 else 408, max_width=200)

    # Barra de progresso do turno do inimigo
    ratio = max(0, min(1, game.enemy_turn_timer / 45))
    bar_w = 300
    pygame.draw.rect(screen, (45, 48, 60), (WIDTH // 2 - bar_w // 2, 345, bar_w, 8), border_radius=4)
    pygame.draw.rect(screen, RED, (WIDTH // 2 - bar_w // 2, 345, int(bar_w * (1 - ratio)), 8), border_radius=4)

    # Renderiza tooltip de status chip (se o mouse estiver sobre um badge de status)
    if hasattr(game, "status_hover_tooltip") and game.status_hover_tooltip:
        st_name, st_desc, st_col, m_pos = game.status_hover_tooltip
        tw = 265
        th = 52
        tx = max(10, min(WIDTH - tw - 10, m_pos[0] + 12))
        ty = max(10, min(HEIGHT - th - 10, m_pos[1] - th - 6))
        s_rect = pygame.Rect(tx, ty, tw, th)
        draw_round_rect(screen, (16, 18, 27), s_rect, 8, st_col, 2)
        game.render_text(screen, st_name, font_tiny, st_col, tx + 10, ty + 8)
        game.render_text(screen, st_desc, font_tiny, (200, 205, 220), tx + 10, ty + 26, max_width=tw - 20)
        game.status_hover_tooltip = None


class GUIStateAdapter:
    """Adaptador leve para permitir que o AICombatBrain utilize o GameState da GUI."""
    def __init__(self, game):
        self.state = game


def executar_passo_ia(game):
    """Executa uma ação autônoma inteligente da IA para o estado atual da interface gráfica."""
    st = game.state

    if st == STATE_START:
        game.state = STATE_BLESSING

    elif st == STATE_BLESSING:
        bencao_id = game.ai_macro_brain.escolher_bencao(game.protagonista)
        sucesso = aplicar_bencao(bencao_id, game.protagonista)
        if game.map_system.no_atual:
            game.map_system.no_atual.feito = True
        game.mostrar_mensagem(f"✦ IA escolheu: {game.protagonista.bencao_inicial}!", 75)
        game.state = STATE_MAP

    elif st == STATE_MAP:
        proximo_id = game.ai_macro_brain.escolher_proximo_no(game.map_system, game.protagonista)
        if not proximo_id:
            validos = game.map_system.obter_proximos_nos_validos()
            if validos:
                proximo_id = validos[0].node_id

        if proximo_id:
            sucesso = game.map_system.avancar_para(proximo_id)
            if sucesso:
                no = game.map_system.no_atual
                if no.tipo in ["combate", "elite", "boss"]:
                    game.inimigo = gerar_inimigo(no.dificuldade)
                    game.inimigo_sprite = criar_sprite_inimigo(game.inimigo.nome)
                    if hasattr(game, "heroi_sprite") and game.heroi_sprite:
                        game.heroi_sprite.play("idle", loop=True)
                    game.battle_log = [
                        {"text": f"[*] Batalha iniciada contra {game.inimigo.nome}!", "color": GOLD}
                    ]
                    game.protagonista.recuperar_energia()
                    game.protagonista.bloqueio = 0
                    if hasattr(game.protagonista, "descarte"):
                        game.protagonista.descarte.extend(game.protagonista.mao)
                    game.protagonista.mao.clear()
                    if not game.protagonista.baralho:
                        game.protagonista.baralho = game.protagonista.descarte.copy()
                        game.protagonista.descarte.clear()
                    random.shuffle(game.protagonista.baralho)
                    game.protagonista.ao_iniciar_combate(game.inimigo)
                    game.protagonista.inicio_turno()
                    game.inimigo.definir_intencao(game.protagonista)
                    game.state = STATE_COMBAT_PLAYER
                elif no.tipo == "fogueira":
                    game.state = STATE_CAMPFIRE
                elif no.tipo == "evento":
                    game.iniciar_evento()
                    game.state = STATE_EVENT
                elif no.tipo == "loja":
                    game.iniciar_loja()
                    game.state = STATE_SHOP

    elif st == STATE_CAMPFIRE:
        acao, carta_idx = game.ai_macro_brain.escolher_fogueira(game.protagonista)
        if acao in ["descansar", "curar"]:
            cura = int(game.protagonista.vida_maxima * 0.3)
            game.protagonista.curar(cura)
            game.spawn_floating_text(f"+{cura} HP", GREEN, WIDTH // 2, HEIGHT // 2)
            game.mostrar_mensagem(f"✦ IA curou vida na fogueira (+{cura} HP)!", 70)
        elif acao in ["aprimorar", "upar"]:
            if carta_idx is not None and carta_idx < len(game.protagonista.baralho):
                carta = game.protagonista.baralho[carta_idx]
                carta.aprimorar()
                game.spawn_floating_text(f"+ {carta.nome}+!", GOLD, WIDTH // 2, HEIGHT // 2)
                game.mostrar_mensagem(f"✦ IA upou {carta.nome}+!", 70)
            else:
                cura = int(game.protagonista.vida_maxima * 0.3)
                game.protagonista.curar(cura)
                game.spawn_floating_text(f"+{cura} HP", GREEN, WIDTH // 2, HEIGHT // 2)
        if game.map_system.no_atual:
            game.map_system.no_atual.feito = True
        game.state = STATE_MAP

    elif st == STATE_COMBAT_PLAYER:
        adapter = GUIStateAdapter(game)
        acao, param = game.ai_combat_brain.decidir_acao(adapter)

        if acao == "pocao":
            slot = param
            if slot is not None and slot < len(game.protagonista.pocoes):
                pocao = game.protagonista.pocoes[slot]
                if pocao:
                    nome_poc = pocao.nome
                    tipo_poc = getattr(pocao, "efeito_tipo", "")
                    val_poc = getattr(pocao, "valor", 12)
                    sucesso = game.protagonista.usar_pocao(slot, game.inimigo)
                    if sucesso:
                        audio_manager.tocar_som("potion")
                        game.mostrar_mensagem(f"✦ IA usou {nome_poc}!", 60)
                        game.log_combat(f"[IA] {nome_poc} usada!", GREEN)
                        if tipo_poc == "dano":
                            if game.inimigo_sprite:
                                game.inimigo_sprite.trigger_hurt()
                            game.dano_total_causado += val_poc
                            game.spawn_floating_text(f"-{val_poc}", RED, 940, 270)
                            game.spawn_particles_slash(940, 270, (255, 100, 100))
                            game.trigger_shake(0.35)
                        elif tipo_poc == "bloqueio":
                            if game.heroi_sprite:
                                game.heroi_sprite.trigger_defend()
                            game.spawn_floating_text(f"+{val_poc} BLQ", CYAN, 260, 270)
                            game.spawn_particles_block(260, 270)
                        elif tipo_poc == "cura":
                            game.spawn_floating_text(f"+{val_poc} HP", GREEN, 260, 270)
                            game.spawn_particles_heal(260, 270)
                            audio_manager.tocar_som("heal")
                        elif tipo_poc == "sanidade":
                            game.spawn_floating_text(f"+{val_poc} SAN", PURPLE, 260, 270)
                            game.spawn_particles_heal(260, 270)
                            audio_manager.tocar_som("heal")
                        if not game.inimigo.esta_vivo():
                            if game.inimigo_sprite:
                                game.inimigo_sprite.trigger_dead()
                            audio_manager.tocar_som("victory")
                            game.log_combat(f"[*] {game.inimigo.nome} derrotado!", GOLD)
                            game.gerar_recompensas()
                            game.state = STATE_REWARD

        elif acao == "reroll":
            sucesso = game.protagonista.usar_reroll()
            if sucesso:
                audio_manager.tocar_som("click")
                game.log_combat("[IA] Reroll utilizado!", GOLD)
                game.mostrar_mensagem("✦ IA renovou a mão (Reroll)!", 60)
            else:
                game.protagonista.finalizar_turno()
                audio_manager.tocar_som("click")
                game.log_combat("Turno encerrado pela IA", GRAY)
                game.enemy_turn_timer = 45
                game.state = STATE_COMBAT_ENEMY

        elif acao == "jogar_carta":
            idx = param
            if idx is not None and idx < len(game.protagonista.mao):
                carta = game.protagonista.mao[idx]
                ehp_antes = game.inimigo.vida
                hblq_antes = getattr(game.protagonista, "bloqueio", 0)
                hhp_antes = game.protagonista.vida
                hsan_antes = getattr(game.protagonista, "sanidade", 100)
                sucesso = game.protagonista.jogar_carta(carta, game.inimigo)
                if sucesso is not False:
                    game.last_played = carta
                    dano_causado = ehp_antes - game.inimigo.vida
                    if dano_causado > 0:
                        game.dano_total_causado += dano_causado
                        game.spawn_floating_text(f"-{dano_causado}", RED, 940, 270)
                        if game.heroi_sprite:
                            game.heroi_sprite.trigger_attack()
                        if game.inimigo_sprite:
                            game.inimigo_sprite.trigger_hurt()
                        game.spawn_particles_slash(940, 270)
                        if dano_causado >= 15:
                            game.trigger_shake(0.55)
                            audio_manager.tocar_som("heavy_hit")
                        else:
                            game.trigger_shake(0.3)
                            audio_manager.tocar_som("sword")

                    blq_ganho = getattr(game.protagonista, "bloqueio", 0) - hblq_antes
                    if blq_ganho > 0:
                        game.spawn_floating_text(f"+{blq_ganho} BLQ", CYAN, 260, 270)
                        if game.heroi_sprite:
                            game.heroi_sprite.trigger_defend()
                        game.spawn_particles_block(260, 270)
                        if dano_causado <= 0:
                            audio_manager.tocar_som("shield")

                    cura_ganha = game.protagonista.vida - hhp_antes
                    if cura_ganha > 0:
                        game.spawn_floating_text(f"+{cura_ganha} HP", GREEN, 260, 240)
                        game.spawn_particles_heal(260, 240)
                        audio_manager.tocar_som("heal")

                    san_dif = getattr(game.protagonista, "sanidade", 100) - hsan_antes
                    if san_dif < 0:
                        game.spawn_floating_text(f"{san_dif} SAN", (220, 60, 60), 260, 240)
                        game.spawn_particles_madness(260, 240)
                        audio_manager.tocar_som("madness")
                    elif san_dif > 0:
                        game.spawn_floating_text(f"+{san_dif} SAN", PURPLE, 260, 240)

                    if dano_causado <= 0 and blq_ganho <= 0 and cura_ganha <= 0 and san_dif >= 0:
                        audio_manager.tocar_som("click")

                    game.log_combat(f"[IA] {carta.nome} jogada", WHITE)
                    if not game.inimigo.esta_vivo():
                        if game.inimigo_sprite:
                            game.inimigo_sprite.trigger_dead()
                        audio_manager.tocar_som("victory")
                        game.log_combat(f"[*] {game.inimigo.nome} derrotado!", GOLD)
                        game.gerar_recompensas()
                        game.state = STATE_REWARD
                    elif not game.protagonista.esta_vivo():
                        if game.heroi_sprite:
                            game.heroi_sprite.trigger_dead()
                        audio_manager.tocar_som("madness")
                        game.log_combat("O Herói sucumbiu...", RED)
                        game.state = STATE_GAME_OVER
                else:
                    game.protagonista.finalizar_turno()
                    audio_manager.tocar_som("click")
                    game.log_combat("Turno encerrado pela IA", GRAY)
                    game.enemy_turn_timer = 45
                    game.state = STATE_COMBAT_ENEMY
            else:
                game.protagonista.finalizar_turno()
                audio_manager.tocar_som("click")
                game.log_combat("Turno encerrado pela IA", GRAY)
                game.enemy_turn_timer = 45
                game.state = STATE_COMBAT_ENEMY

        elif acao == "encerrar":
            game.protagonista.finalizar_turno()
            audio_manager.tocar_som("click")
            game.log_combat("Turno encerrado pela IA", GRAY)
            game.enemy_turn_timer = 45
            game.state = STATE_COMBAT_ENEMY

    elif st == STATE_REWARD:
        escolha = game.ai_macro_brain.escolher_recompensa_carta(game.recompensas, game.protagonista.baralho)
        if escolha >= 0 and escolha < len(game.recompensas):
            c = game.recompensas[escolha]
            game.protagonista.adicionar_carta(c)
            game.mostrar_mensagem(f"✦ IA escolheu: {c.nome}!", 60)
        else:
            game.mostrar_mensagem("✦ IA pulou a recompensa de cartas.", 60)
        if game.map_system.no_atual:
            game.map_system.no_atual.feito = True
            if game.map_system.no_atual.tipo == "boss":
                game.finalizar_encontro()
                game.state = STATE_VICTORY
                return
        game.finalizar_encontro()
        game.state = STATE_MAP

    elif st == STATE_SHOP:
        p = game.protagonista
        if getattr(game, "loja_reliquias", []) and p.ouro >= game.loja_reliquias[0]["preco"]:
            r_item = game.loja_reliquias[0]
            p.ouro -= r_item["preco"]
            p.adicionar_reliquia(r_item["reliquia"].clone())
            game.loja_reliquias.clear()
            game.mostrar_mensagem(f"✦ IA comprou {r_item['reliquia'].nome}!", 60)
        if None in p.pocoes and getattr(game, "loja_pocoes", []):
            for p_item in list(game.loja_pocoes):
                if p.ouro >= p_item["preco"]:
                    p.ouro -= p_item["preco"]
                    p.adicionar_pocao(p_item["pocao"].clone())
                    game.loja_pocoes.remove(p_item)
                    game.mostrar_mensagem(f"✦ IA comprou {p_item['pocao'].nome}!", 60)
                    break
        if p.ouro >= game.custo_remocao:
            for idx, c in enumerate(p.baralho):
                if c.nome in ["Golpe Básico", "Defesa Básica"]:
                    p.ouro -= game.custo_remocao
                    p.baralho.pop(idx)
                    game.mostrar_mensagem(f"✦ IA purgou {c.nome}!", 60)
                    break
        for c_item in list(getattr(game, "loja_cartas", [])):
            if p.ouro >= c_item["preco"]:
                score = avaliar_carta_para_deck(c_item["carta"], p.baralho)
                if score >= 30.0:
                    p.ouro -= c_item["preco"]
                    p.adicionar_carta(c_item["carta"].clone())
                    game.loja_cartas.remove(c_item)
                    game.mostrar_mensagem(f"✦ IA comprou {c_item['carta'].nome}!", 60)
        if game.map_system.no_atual:
            game.map_system.no_atual.feito = True
        game.state = STATE_MAP

    elif st == STATE_EVENT:
        ev = getattr(game, "evento_atual", None)
        if ev:
            if not getattr(game, "ultimo_resultado_evento", ""):
                op_idx = game.ai_macro_brain.escolher_opcao_evento(ev, game.protagonista)
                if op_idx < len(ev.opcoes):
                    game.ultimo_resultado_evento = ev.opcoes[op_idx].executar(game.protagonista, game)
            else:
                if game.map_system.no_atual:
                    game.map_system.no_atual.feito = True
                game.state = STATE_MAP
        else:
            if game.map_system.no_atual:
                game.map_system.no_atual.feito = True
            game.state = STATE_MAP


# ==============================================================
# MAIN LOOP
# ==============================================================

def run_game(ai_player=False, ai_speed=0.35):

    game = GameState()
    if ai_player:
        game.ai_mode = True
        game.ai_speed_delay = ai_speed

    running = True

    while running:

        mouse_pos = pygame.mouse.get_pos()
        clicked = False

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_F11:
                    pygame.display.toggle_fullscreen()
                elif event.key == pygame.K_m:
                    mutado = audio_manager.alternar_mudo()
                    game.mostrar_mensagem(f"✦ ÁUDIO: {'MUTADO' if mutado else 'LIGADO'}", 50)
                elif event.key == pygame.K_a or event.key == pygame.K_TAB:
                    game.ai_mode = not game.ai_mode
                    status_ia = "ATIVADA" if game.ai_mode else "DESATIVADA"
                    game.mostrar_mensagem(f"✦ IA {status_ia}!", 60)
                elif event.key == pygame.K_d:
                    if game.active_modal == "baralho":
                        game.active_modal = None
                    else:
                        game.active_modal = "baralho"
                elif event.key == pygame.K_ESCAPE:
                    if game.active_modal is not None:
                        game.active_modal = None
                    elif getattr(game, "modo_remocao", False):
                        game.modo_remocao = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    clicked = True
                    if hasattr(game, "fs_button_rect") and game.fs_button_rect.collidepoint(mouse_pos):
                        pygame.display.toggle_fullscreen()
                    elif hasattr(game, "audio_button_rect") and game.audio_button_rect.collidepoint(mouse_pos):
                        mutado = audio_manager.alternar_mudo()
                        game.mostrar_mensagem(f"✦ ÁUDIO: {'MUTADO' if mutado else 'LIGADO'}", 50)
                        clicked = False
                    elif hasattr(game, "ai_button_rect") and game.ai_button_rect.collidepoint(mouse_pos):
                        game.ai_mode = not game.ai_mode
                        status_ia = "ATIVADA" if game.ai_mode else "DESATIVADA"
                        game.mostrar_mensagem(f"✦ IA {status_ia}!", 60)
                        clicked = False
                    elif hasattr(game, "deck_button_rect") and game.deck_button_rect.collidepoint(mouse_pos):
                        if game.active_modal == "baralho":
                            game.active_modal = None
                        else:
                            game.active_modal = "baralho"
                        clicked = False

        # Se houver modal interativo aberto, isola os cliques para não afetar o jogo em segundo plano
        modal_consumiu_clique = clicked if game.active_modal is not None else False
        if game.active_modal is not None:
            clicked = False

        # Execução autônoma da IA no tempo determinado
        if getattr(game, "ai_mode", False) and game.active_modal is None and game.state not in [STATE_COMBAT_ENEMY, STATE_GAME_OVER, STATE_VICTORY]:
            dt = clock.get_time() / 1000.0
            game.ai_action_timer += dt
            if game.ai_action_timer >= getattr(game, "ai_speed_delay", 0.35):
                game.ai_action_timer = 0.0
                executar_passo_ia(game)

        # ======================================================
        # START
        # ======================================================

        if game.state == STATE_START:

            btn = render_start(game)

            if clicked and btn.collidepoint(mouse_pos):
                audio_manager.tocar_som("click")
                game.state = STATE_BLESSING

        # ======================================================
        # BLESSING (ANDAR 0)
        # ======================================================

        elif game.state == STATE_BLESSING:

            bencao_id = render_blessings(game)

            if clicked and bencao_id:
                sucesso = aplicar_bencao(bencao_id, game.protagonista)
                if sucesso:
                    audio_manager.tocar_som("heal")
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
                            audio_manager.tocar_som("click")
                            if no.tipo in ["combate", "elite", "boss"]:
                                game.inimigo = gerar_inimigo(no.dificuldade)
                                game.inimigo_sprite = criar_sprite_inimigo(game.inimigo.nome)
                                if hasattr(game, "heroi_sprite") and game.heroi_sprite:
                                    game.heroi_sprite.play("idle", loop=True)
                                game.battle_log = [
                                    {"text": f"[*] Batalha iniciada contra {game.inimigo.nome}!", "color": GOLD}
                                ]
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
                                game.protagonista.ao_iniciar_combate(game.inimigo)
                                game.protagonista.inicio_turno()
                                game.inimigo.definir_intencao(game.protagonista)

                                game.state = STATE_COMBAT_PLAYER

                            elif no.tipo == "fogueira":
                                game.state = STATE_CAMPFIRE
                            elif no.tipo == "evento":
                                game.iniciar_evento()
                                game.state = STATE_EVENT
                            elif no.tipo == "loja":
                                game.iniciar_loja()
                                game.state = STATE_SHOP
                        break


        # ======================================================
        # CAMPFIRE
        # ======================================================

        elif game.state == STATE_CAMPFIRE:

            bg_scene = get_scene_background("Runnes", darken=180)
            if bg_scene:
                screen.blit(bg_scene, (0, 0))
            else:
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
                "O calor das brasas abriga sua alma cansada. Escolha: Curar Vida ou Upar Carta.",
                font_small,
                GRAY,
                WIDTH // 2,
                232,
                center=True
            )

            # 2 Opções da Fogueira: Curar Vida ou Upar Carta
            rest_rect = pygame.Rect(WIDTH // 2 - 270, 290, 250, 160)
            forge_rect = pygame.Rect(WIDTH // 2 + 20, 290, 250, 160)

            hover_rest = rest_rect.collidepoint(mouse_pos)
            hover_forge = forge_rect.collidepoint(mouse_pos)

            # Opção 1: Curar Vida
            draw_round_rect(screen, (38, 24, 28) if hover_rest else (30, 20, 24), rest_rect, 12, RED if hover_rest else (90, 45, 52), 2 if hover_rest else 1)
            draw_icon_flame(screen, rest_rect.centerx, rest_rect.top + 38, 18, (255, 120, 60))
            game.render_text(screen, "CURAR VIDA", font_medium, WHITE, rest_rect.centerx, rest_rect.top + 75, center=True)
            game.render_text(screen, "Recupera +30% de Vida", font_tiny, RED, rest_rect.centerx, rest_rect.top + 105, center=True)
            cura_val = int(game.protagonista.vida_maxima * 0.3)
            game.render_text(screen, f"(+{cura_val} HP)", font_tiny, GRAY, rest_rect.centerx, rest_rect.top + 128, center=True)

            # Opção 2: Upar Carta
            draw_round_rect(screen, (34, 30, 22) if hover_forge else (26, 24, 18), forge_rect, 12, GOLD if hover_forge else (85, 75, 50), 2 if hover_forge else 1)
            draw_icon_sword(screen, forge_rect.centerx, forge_rect.top + 38, 15, GOLD)
            game.render_text(screen, "UPAR CARTA", font_medium, WHITE, forge_rect.centerx, forge_rect.top + 75, center=True)
            game.render_text(screen, "Melhora 1 carta permanentemente", font_tiny, GOLD, forge_rect.centerx, forge_rect.top + 105, center=True)
            game.render_text(screen, "(+3 Dano / +3 Bloqueio / Buff)", font_tiny, GRAY, forge_rect.centerx, forge_rect.top + 128, center=True)

            # Partículas de brasas contínuas da fogueira
            if hasattr(game, "vfx") and game.vfx:
                game.vfx.emit_campfire_ember(WIDTH // 2, 450)

            if clicked:
                if hover_rest:
                    cura_hp = int(game.protagonista.vida_maxima * 0.3)
                    game.protagonista.curar(cura_hp)
                    audio_manager.tocar_som("heal")
                    game.spawn_particles_heal(WIDTH // 2, HEIGHT // 2)
                    game.spawn_floating_text(f"+{cura_hp} HP", GREEN, WIDTH // 2, HEIGHT // 2)
                    game.mostrar_mensagem(f"✦ Você descansou na fogueira (+{cura_hp} HP)!", 70)
                    if game.map_system.no_atual:
                        game.map_system.no_atual.feito = True
                    game.state = STATE_MAP

                elif hover_forge:
                    audio_manager.tocar_som("click")
                    game.active_modal = "aprimorar"

        # ======================================================
        # COMBAT - PLAYER
        # ======================================================

        elif game.state == STATE_COMBAT_PLAYER:

            screen.fill(BG)

            end_btn, reroll_btn = render_combat_player(game)

            # Clique para abrir baralho ou descarte durante o combate
            if clicked and hasattr(game, "draw_pile_rect") and game.draw_pile_rect.collidepoint(mouse_pos):
                game.active_modal = "baralho"
            elif clicked and hasattr(game, "discard_rect") and game.discard_rect.collidepoint(mouse_pos):
                game.active_modal = "descarte"

            elif clicked and end_btn.collidepoint(mouse_pos):
                audio_manager.tocar_som("click")
                game.protagonista.finalizar_turno()
                game.log_combat("Turno encerrado pelo Herói", GRAY)
                game.enemy_turn_timer = 45
                game.state = STATE_COMBAT_ENEMY

            elif clicked and reroll_btn.collidepoint(mouse_pos):
                sucesso = game.protagonista.usar_reroll()
                if sucesso:
                    audio_manager.tocar_som("click")
                    game.log_combat("Reroll: Mão descartada e 5 novas cartas!", GOLD)
                    game.mostrar_mensagem("Mão descartada e 5 novas cartas compradas!", 60)
                else:
                    game.mostrar_mensagem("Reroll indisponível neste turno!", 60)

            # Clique nos slots de poções
            if clicked and hasattr(game, "potion_rects"):
                for p_idx, p_rect in enumerate(game.potion_rects):
                    if p_rect.collidepoint(mouse_pos):
                        pocao = game.protagonista.pocoes[p_idx] if p_idx < len(game.protagonista.pocoes) else None
                        if pocao:
                            nome_poc = pocao.nome
                            tipo_poc = getattr(pocao, "efeito_tipo", "")
                            val_poc = getattr(pocao, "valor", 12)
                            sucesso = game.protagonista.usar_pocao(p_idx, game.inimigo)
                            if sucesso:
                                audio_manager.tocar_som("potion")
                                game.mostrar_mensagem(f"{nome_poc} usada!", 60)
                                game.log_combat(f"[+] {nome_poc} utilizada!", GREEN)
                                if tipo_poc == "dano":
                                    if game.inimigo_sprite:
                                        game.inimigo_sprite.trigger_hurt()
                                    game.dano_total_causado += val_poc
                                    game.spawn_floating_text(f"-{val_poc}", RED, 940, 270)
                                    game.spawn_particles_slash(940, 270, (255, 100, 100))
                                    game.trigger_shake(0.35)
                                elif tipo_poc == "bloqueio":
                                    if game.heroi_sprite:
                                        game.heroi_sprite.trigger_defend()
                                    game.spawn_floating_text(f"+{val_poc} BLQ", CYAN, 260, 270)
                                    game.spawn_particles_block(260, 270)
                                elif tipo_poc == "cura":
                                    game.spawn_floating_text(f"+{val_poc} HP", GREEN, 260, 270)
                                    game.spawn_particles_heal(260, 270)
                                    audio_manager.tocar_som("heal")
                                elif tipo_poc == "sanidade":
                                    game.spawn_floating_text(f"+{val_poc} SAN", PURPLE, 260, 270)
                                    game.spawn_particles_heal(260, 270)
                                    audio_manager.tocar_som("heal")

                                if not game.inimigo.esta_vivo():
                                    if game.inimigo_sprite:
                                        game.inimigo_sprite.trigger_dead()
                                    audio_manager.tocar_som("victory")
                                    game.log_combat(f"[*] {game.inimigo.nome} derrotado!", GOLD)
                                    game.gerar_recompensas()
                                    game.state = STATE_REWARD

            # Clique nas cartas
            mao = getattr(game.protagonista, "mao", [])

            card_w = 150
            card_h = 220
            card_y = 485
            gap = 14

            total_w = len(mao) * card_w + max(0, len(mao) - 1) * gap
            start_x = max(25, (WIDTH - total_w) // 2)

            for i, carta in enumerate(mao):

                rect = pygame.Rect(
                    start_x + i * (card_w + gap),
                    card_y,
                    card_w,
                    card_h
                )

                if clicked and rect.collidepoint(mouse_pos):

                    energia = getattr(game.protagonista, "energia", 0)
                    custo = getattr(carta, "custo_energia", 0)

                    if energia < custo:
                        game.mostrar_mensagem("Energia insuficiente!", 75)
                    else:
                        ehp_antes = game.inimigo.vida
                        hblq_antes = getattr(game.protagonista, "bloqueio", 0)
                        hhp_antes = game.protagonista.vida
                        hsan_antes = getattr(game.protagonista, "sanidade", 100)

                        sucesso = game.protagonista.jogar_carta(carta, game.inimigo)

                        if sucesso is not False:
                            game.last_played = carta
                            game.mostrar_mensagem(f"✦ {carta.nome}", 60)

                            # Feedback visual, partículas e popups flutuantes
                            dano_causado = ehp_antes - game.inimigo.vida
                            if dano_causado > 0:
                                game.dano_total_causado += dano_causado
                                game.spawn_floating_text(f"-{dano_causado}", RED, 940, 270)
                                if game.heroi_sprite:
                                    game.heroi_sprite.trigger_attack()
                                if game.inimigo_sprite:
                                    game.inimigo_sprite.trigger_hurt()
                                game.spawn_particles_slash(940, 270)
                                if dano_causado >= 15:
                                    game.trigger_shake(0.55)
                                    audio_manager.tocar_som("heavy_hit")
                                else:
                                    game.trigger_shake(0.3)
                                    audio_manager.tocar_som("sword")

                            blq_ganho = getattr(game.protagonista, "bloqueio", 0) - hblq_antes
                            if blq_ganho > 0:
                                game.spawn_floating_text(f"+{blq_ganho} BLQ", CYAN, 260, 270)
                                if game.heroi_sprite:
                                    game.heroi_sprite.trigger_defend()
                                game.spawn_particles_block(260, 270)
                                if dano_causado <= 0:
                                    audio_manager.tocar_som("shield")

                            cura_ganha = game.protagonista.vida - hhp_antes
                            if cura_ganha > 0:
                                game.spawn_floating_text(f"+{cura_ganha} HP", GREEN, 260, 240)
                                game.spawn_particles_heal(260, 240)
                                audio_manager.tocar_som("heal")

                            san_dif = getattr(game.protagonista, "sanidade", 100) - hsan_antes
                            if san_dif < 0:
                                game.spawn_floating_text(f"{san_dif} SAN", (220, 60, 60), 260, 240)
                                game.spawn_particles_madness(260, 240)
                                audio_manager.tocar_som("madness")
                            elif san_dif > 0:
                                game.spawn_floating_text(f"+{san_dif} SAN", PURPLE, 260, 240)

                            if dano_causado <= 0 and blq_ganho <= 0 and cura_ganha <= 0 and san_dif >= 0:
                                audio_manager.tocar_som("click")

                            # Log descritivo
                            dano = getattr(carta, "dano", 0)
                            bloqueio = getattr(carta, "bloqueio", 0)
                            if dano > 0 and bloqueio > 0:
                                game.log_combat(f"> {carta.nome}: {dano} dano, +{bloqueio} escudo", ORANGE)
                            elif dano > 0:
                                hits = getattr(carta, "hits", 1)
                                d_str = f"{dano}x{hits}" if hits > 1 else f"{dano}"
                                game.log_combat(f"> {carta.nome}: {d_str} de dano", RED)
                            elif bloqueio > 0:
                                game.log_combat(f"+ {carta.nome}: +{bloqueio} de bloqueio", BLUE)
                            elif getattr(carta, "draw", 0) > 0:
                                game.log_combat(f"> {carta.nome}: comprou {carta.draw} cartas", CYAN)
                            elif getattr(carta, "ritual", False):
                                game.log_combat(f"> {carta.nome}: ritual executado!", PURPLE)
                            else:
                                game.log_combat(f"> {carta.nome} jogada", WHITE)

                            if not game.inimigo.esta_vivo():
                                if game.inimigo_sprite:
                                    game.inimigo_sprite.trigger_dead()
                                audio_manager.tocar_som("victory")
                                game.log_combat(f"[*] {game.inimigo.nome} derrotado!", GOLD)
                                game.gerar_recompensas()
                                game.state = STATE_REWARD
                            elif not game.protagonista.esta_vivo():
                                if game.heroi_sprite:
                                    game.heroi_sprite.trigger_dead()
                                audio_manager.tocar_som("madness")
                                game.log_combat("O Herói foi derrotado...", RED)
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

                intencao_desc = game.inimigo.obter_descricao_intencao() if game.inimigo else ""
                for emoji in ["⚔️", "🛡️", "💀", "💪", "🧠"]:
                    intencao_desc = intencao_desc.replace(emoji, "")
                if game.inimigo:
                    game.log_combat(f"v {game.inimigo.nome}: {intencao_desc.strip()}", (255, 130, 130))

                hp_antes = game.protagonista.vida
                eblq_antes = getattr(game.inimigo, "bloqueio", 0)

                game.inimigo.executar_intencao(game.protagonista)

                dano_sofrido = hp_antes - game.protagonista.vida
                if dano_sofrido > 0:
                    game.dano_total_recebido += dano_sofrido
                    game.spawn_floating_text(f"-{dano_sofrido}", RED, 260, 280)
                    if game.heroi_sprite:
                        game.heroi_sprite.trigger_hurt()
                    game.spawn_particles_slash(260, 280, (255, 50, 50))
                    game.trigger_shake(0.65)
                    audio_manager.tocar_som("heavy_hit")
                elif dano_sofrido < 0:
                    game.spawn_floating_text(f"+{-dano_sofrido} HP", GREEN, 260, 280)
                    game.spawn_particles_heal(260, 280)
                    audio_manager.tocar_som("heal")

                blq_ganho = getattr(game.inimigo, "bloqueio", 0) - eblq_antes
                if blq_ganho > 0:
                    game.spawn_floating_text(f"+{blq_ganho} BLQ", BLUE, 940, 280)
                    game.spawn_particles_block(940, 280)
                    if dano_sofrido <= 0:
                        audio_manager.tocar_som("shield")

                if not game.protagonista.esta_vivo():
                    if game.heroi_sprite:
                        game.heroi_sprite.trigger_dead()
                    audio_manager.tocar_som("madness")
                    game.log_combat("O Herói foi derrotado...", RED)
                    game.state = STATE_GAME_OVER
                else:
                    if hasattr(game.inimigo, "inicio_turno"):
                        game.inimigo.inicio_turno()
                    game.inimigo.definir_intencao(game.protagonista)
                    game.protagonista.inicio_turno()
                    game.log_combat("Turno do Herói iniciado!", CYAN)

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
                    audio_manager.tocar_som("click")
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
                audio_manager.tocar_som("click")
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
            if not getattr(game, "run_registrada", False):
                game.run_registrada = True
                audio_manager.tocar_som("madness")
                andar = game.map_system.no_atual.andar if game.map_system.no_atual else 0
                run_history.registrar_fim_de_run(
                    vitoria=False,
                    andar_alcancado=andar,
                    protagonista=game.protagonista,
                    dano_causado=game.dano_total_causado,
                    dano_recebido=game.dano_total_recebido
                )

            screen.fill(BG)

            game.render_text(
                screen,
                "GAME OVER",
                font_title,
                RED,
                WIDTH // 2,
                90,
                center=True
            )

            game.render_text(
                screen,
                "A ruína consumiu seu corpo e sua alma.",
                font_medium,
                GRAY,
                WIDTH // 2,
                140,
                center=True
            )

            # Cartão de Estatísticas da Partida
            stats_rect = pygame.Rect(WIDTH // 2 - 280, 180, 560, 220)
            draw_round_rect(screen, (22, 24, 34), stats_rect, 12, (75, 45, 52), 2)
            andar = game.map_system.no_atual.andar if game.map_system.no_atual else 0
            game.render_text(screen, "RESUMO DA JORNADA", font_medium, GOLD, WIDTH // 2, 205, center=True)
            game.render_text(screen, f"Andar Alcançado: {andar} / 15", font_small, WHITE, stats_rect.x + 35, 240)
            game.render_text(screen, f"Dano Total Causado: {game.dano_total_causado}", font_small, (240, 120, 120), stats_rect.x + 35, 270)
            game.render_text(screen, f"Dano Sofrido: {game.dano_total_recebido}", font_small, (230, 80, 90), stats_rect.x + 35, 300)
            game.render_text(screen, f"Ouro Restante: {game.protagonista.ouro}", font_small, GOLD, stats_rect.x + 35, 330)

            hist = run_history.carregar_historico()
            st = hist.get("stats", {})
            game.render_text(screen, f"Total de Runs: {st.get('runs_totais', 0)}", font_small, CYAN, stats_rect.x + 320, 240)
            game.render_text(screen, f"Vitórias na Carreira: {st.get('vitorias', 0)}", font_small, GREEN, stats_rect.x + 320, 270)
            game.render_text(screen, f"Maior Andar: {st.get('andar_maximo', 0)}", font_small, GOLD, stats_rect.x + 320, 300)
            game.render_text(screen, f"Relíquias Descobertas: {len(st.get('reliquias_descobertas', []))}", font_small, PURPLE, stats_rect.x + 320, 330)

            if hasattr(game, "heroi_sprite") and game.heroi_sprite:
                game.heroi_sprite.play("dead", loop=False)
                game.heroi_sprite.update()
                game.heroi_sprite.draw(screen, WIDTH // 2, 490)

            btn_rect = pygame.Rect(
                WIDTH // 2 - 110,
                550,
                220,
                50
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
            if not getattr(game, "run_registrada", False):
                game.run_registrada = True
                audio_manager.tocar_som("victory")
                run_history.registrar_fim_de_run(
                    vitoria=True,
                    andar_alcancado=15,
                    protagonista=game.protagonista,
                    dano_causado=game.dano_total_causado,
                    dano_recebido=game.dano_total_recebido
                )

            screen.fill(BG)

            game.render_text(
                screen,
                "VOCÊ SOBREVIVEU",
                font_title,
                GOLD,
                WIDTH // 2,
                80,
                center=True
            )

            game.render_text(
                screen,
                "ATO 1 CONCLUÍDO COM VITÓRIA!",
                font_large,
                GREEN,
                WIDTH // 2,
                130,
                center=True
            )

            game.render_text(
                screen,
                "O Devorador de Mentes foi banido para os confins do Vazio.",
                font_small,
                GRAY,
                WIDTH // 2,
                168,
                center=True
            )

            # Cartão de Estatísticas da Partida
            stats_rect = pygame.Rect(WIDTH // 2 - 280, 195, 560, 220)
            draw_round_rect(screen, (22, 28, 26), stats_rect, 12, (50, 95, 65), 2)
            game.render_text(screen, "REGISTRO DE CONQUISTA", font_medium, GOLD, WIDTH // 2, 220, center=True)
            game.render_text(screen, f"Andar Concluído: 15 / 15", font_small, GREEN, stats_rect.x + 35, 255)
            game.render_text(screen, f"Dano Total Causado: {game.dano_total_causado}", font_small, (240, 120, 120), stats_rect.x + 35, 285)
            game.render_text(screen, f"Ouro Acumulado: {game.protagonista.ouro}", font_small, GOLD, stats_rect.x + 35, 315)
            game.render_text(screen, f"Sanidade Restante: {game.protagonista.sanidade}/100", font_small, PURPLE, stats_rect.x + 35, 345)

            hist = run_history.carregar_historico()
            st = hist.get("stats", {})
            game.render_text(screen, f"Total de Runs: {st.get('runs_totais', 0)}", font_small, CYAN, stats_rect.x + 320, 255)
            game.render_text(screen, f"Vitórias na Carreira: {st.get('vitorias', 0)}", font_small, GREEN, stats_rect.x + 320, 285)
            game.render_text(screen, f"Cartas no Deck: {len(game.protagonista.baralho)}", font_small, WHITE, stats_rect.x + 320, 315)
            game.render_text(screen, f"Relíquias Adquiridas: {len(game.protagonista.reliquias)}", font_small, GOLD, stats_rect.x + 320, 345)

            if hasattr(game, "heroi_sprite") and game.heroi_sprite:
                game.heroi_sprite.play("idle", loop=True)
                game.heroi_sprite.update()
                game.heroi_sprite.draw(screen, WIDTH // 2, 490)

            btn_rect = pygame.Rect(
                WIDTH // 2 - 110,
                550,
                220,
                50
            )

            btn = draw_button(
                "SAIR",
                btn_rect.x,
                btn_rect.y,
                btn_rect.w,
                btn_rect.h,
                hover=btn_rect.collidepoint(mouse_pos),
                accent_color=GOLD
            )

            if clicked and btn.collidepoint(mouse_pos):
                running = False

        # ======================================================
        # LOJA (SHOP)
        # ======================================================

        elif game.state == STATE_SHOP:
            screen.fill(BG)
            game.render_hud()

            # Garante que o sprite do Mercador Trader_1 está instanciado
            if not hasattr(game, "mercador_sprite") or game.mercador_sprite is None:
                from sprite_manager import criar_sprite_mercador
                game.mercador_sprite = criar_sprite_mercador()
                if game.mercador_sprite:
                    game.mercador_sprite.play("idle", loop=True)
                game.mercador_dialogo = "Ouro vivo por mercadorias raras... O que procura, viajante?"

            # Modo de Remoção de Carta
            if getattr(game, "modo_remocao", False):
                game.render_text(
                    screen,
                    "SELECIONE UMA CARTA PARA PURGAR PERMANENTEMENTE:",
                    font_medium,
                    RED,
                    WIDTH // 2,
                    165,
                    center=True
                )

                baralho = game.protagonista.baralho
                card_w, card_h = 130, 180
                cols = 7
                spacing_x = 145
                spacing_y = 195
                start_gx = max(20, (WIDTH - min(len(baralho), cols) * spacing_x) // 2)
                start_gy = 210

                cancel_rect = pygame.Rect(WIDTH // 2 - 100, HEIGHT - 70, 200, 45)
                btn_cancel = draw_button("CANCELAR", cancel_rect.x, cancel_rect.y, cancel_rect.w, cancel_rect.h, hover=cancel_rect.collidepoint(mouse_pos))
                if clicked and btn_cancel.collidepoint(mouse_pos):
                    game.modo_remocao = False

                for c_idx, c in enumerate(baralho):
                    row = c_idx // cols
                    col = c_idx % cols
                    cx = start_gx + col * spacing_x
                    cy = start_gy + row * spacing_y

                    c_rect = pygame.Rect(cx, cy, card_w, card_h)
                    c_hover = c_rect.collidepoint(mouse_pos)
                    game.draw_card(c, cx, cy, width=card_w, height=card_h, hover=c_hover)

                    if clicked and c_hover:
                        audio_manager.tocar_som("madness")
                        game.protagonista.ouro -= game.custo_remocao
                        game.protagonista.baralho.pop(c_idx)
                        game.custo_remocao += 25
                        game.modo_remocao = False
                        if game.mercador_sprite:
                            game.mercador_sprite.play("approval", force_restart=True)
                        game.mercador_dialogo = "Menos peso no espírito... Uma escolha sábia."
                        game.mostrar_mensagem(f"✦ {c.nome} foi purgada do seu baralho!", 75)
                        break

            else:
                # ======================================================
                # LADO ESQUERDO: O MERCADOR (TRADER 1)
                # ======================================================

                # Tapete decorativo sob o mercador
                rug_rect = pygame.Rect(100, 475, 220, 30)
                pygame.draw.ellipse(screen, (34, 25, 46), rug_rect)
                pygame.draw.ellipse(screen, (85, 60, 110), rug_rect, 1)

                # Atualiza e desenha o sprite do Mercador
                game.mercador_sprite.update()
                game.mercador_sprite.draw(screen, 210, 485)

                # Placa com nome do Mercador
                name_tag = pygame.Rect(125, 498, 170, 22)
                draw_round_rect(screen, (20, 22, 34), name_tag, 6, (65, 70, 90), 1)
                game.render_text(screen, "Kaelen, o Mercador", font_tiny, WHITE, name_tag.centerx, name_tag.centery, center=True)

                # Interação ao clicar no Mercador (conversa / falas atmosféricas)
                mercador_hit = pygame.Rect(130, 260, 150, 225)
                if clicked and mercador_hit.collidepoint(mouse_pos):
                    game.mercador_sprite.play("dialogue", force_restart=True)
                    falas_clique = [
                        "Cuidado com os monstros do próximo andar...",
                        "Ouro fala mais alto que preces aqui embaixo...",
                        "Paguei com sangue por essas relíquias nas catacumbas.",
                        "Precisa de mais poder? Escolha uma das minhas cartas.",
                        "A sanidade é a primeira coisa que escorre pelos dedos..."
                    ]
                    game.mercador_dialogo = random.choice(falas_clique)

                # Balão de fala do Mercador
                b_rect = pygame.Rect(55, 155, 310, 75)
                draw_round_rect(screen, (22, 24, 36), b_rect, 10, GOLD, 1)
                pygame.draw.polygon(screen, (22, 24, 36), [(180, 230), (205, 230), (192, 245)])
                pygame.draw.lines(screen, GOLD, False, [(180, 230), (192, 245), (205, 230)], 1)
                game.render_text(screen, "KAELEN", font_tiny, GOLD, b_rect.centerx, b_rect.y + 10, center=True)
                game.render_text(
                    screen,
                    f'"{game.mercador_dialogo}"',
                    font_tiny,
                    (220, 225, 235),
                    b_rect.centerx,
                    b_rect.y + 36,
                    center=True,
                    max_width=285
                )

                # ======================================================
                # LADO DIREITO: ARTIGOS DO BAZAR
                # ======================================================

                # Título e cabeçalho da loja
                game.render_text(screen, "BAZAR DO ABISMO", font_title, GOLD, 825, 134, center=True)
                game.render_text(screen, "Mercadorias raras das profundezas. Escolha com sabedoria.", font_small, GRAY, 825, 162, center=True)

                shop_hovered_card = None

                # SEÇÃO 1: CARTAS À VENDA
                card_w, card_h = 150, 220
                gap = 25
                start_cx = 535
                start_cy = 192

                for c_idx, item in enumerate(list(game.loja_cartas)):
                    cx = start_cx + c_idx * (card_w + gap)
                    carta = item["carta"]
                    preco = item["preco"]
                    can_afford = game.protagonista.ouro >= preco

                    c_rect = pygame.Rect(cx, start_cy, card_w, card_h)
                    c_hover = c_rect.collidepoint(mouse_pos)
                    if c_hover:
                        shop_hovered_card = carta

                    game.draw_card(carta, cx, start_cy, width=card_w, height=card_h, hover=c_hover and can_afford)

                    # Etiqueta de Preço da carta
                    price_rect = pygame.Rect(cx, start_cy + card_h + 8, card_w, 28)
                    draw_round_rect(screen, (32, 28, 20) if can_afford else (28, 22, 22), price_rect, 6, GOLD if can_afford else RED, 1)

                    # Moeda vetorial dourada
                    pygame.draw.circle(screen, (245, 195, 60), (price_rect.centerx - 30, price_rect.centery), 6)
                    pygame.draw.circle(screen, (160, 120, 25), (price_rect.centerx - 30, price_rect.centery), 6, 1)
                    game.render_text(screen, f"{preco} OURO", font_tiny, GOLD if can_afford else RED, price_rect.centerx + 8, price_rect.centery, center=True)

                    if clicked and c_rect.collidepoint(mouse_pos):
                        if can_afford:
                            audio_manager.tocar_som("click")
                            game.protagonista.ouro -= preco
                            game.protagonista.adicionar_carta(carta)
                            game.loja_cartas.remove(item)
                            if game.mercador_sprite:
                                game.mercador_sprite.play("approval", force_restart=True)
                            falas_compra = [
                                "Uma excelente escolha, guerreiro!",
                                "Negócio fechado! O abismo que se cuide.",
                                "Ouro bem gasto. Boa sorte lá na frente!"
                            ]
                            game.mercador_dialogo = random.choice(falas_compra)
                            game.mostrar_mensagem(f"✦ Comprou {carta.nome}!", 60)
                            break
                        else:
                            if game.mercador_sprite:
                                game.mercador_sprite.play("dialogue", force_restart=True)
                            game.mercador_dialogo = "Sem ouro suficiente? O abismo não aceita fiado, viajante."
                            game.mostrar_mensagem("❌ Ouro insuficiente!", 60)

                # SEÇÃO 2: POÇÕES E RELÍQUIAS
                shelf_y = 485

                # Poções
                for p_idx, p_item in enumerate(list(game.loja_pocoes)):
                    pocao = p_item["pocao"]
                    preco = p_item["preco"]
                    can_afford = game.protagonista.ouro >= preco
                    has_slot = None in game.protagonista.pocoes

                    px = start_cx + p_idx * 165
                    pr = pygame.Rect(px, shelf_y, 145, 86)
                    pr_hover = pr.collidepoint(mouse_pos)

                    draw_round_rect(screen, (35, 40, 52) if pr_hover else (24, 28, 38), pr, 8, CYAN if pr_hover else (60, 70, 95), 1)
                    game.render_text(screen, pocao.nome, font_tiny, WHITE, pr.centerx, pr.y + 11, center=True)
                    game.render_text(screen, pocao.descricao, font_tiny, GRAY, pr.centerx, pr.y + 32, center=True, max_width=135)

                    # Preço poção
                    pygame.draw.circle(screen, (245, 195, 60), (pr.centerx - 28, pr.y + 68), 5)
                    game.render_text(screen, f"{preco} Ouro", font_tiny, GOLD if can_afford else RED, pr.centerx + 8, pr.y + 68, center=True)

                    if clicked and pr.collidepoint(mouse_pos):
                        if not can_afford:
                            if game.mercador_sprite:
                                game.mercador_sprite.play("dialogue", force_restart=True)
                            game.mercador_dialogo = "Ouro insuficiente para esta poção, amigo."
                            game.mostrar_mensagem("❌ Ouro insuficiente!", 60)
                        elif not has_slot:
                            game.mostrar_mensagem("❌ Cinto de poções cheio!", 60)
                        else:
                            audio_manager.tocar_som("potion")
                            game.protagonista.ouro -= preco
                            game.protagonista.adicionar_pocao(pocao.clone())
                            game.loja_pocoes.remove(p_item)
                            if game.mercador_sprite:
                                game.mercador_sprite.play("approval", force_restart=True)
                            game.mercador_dialogo = "Essa poção vai salvar sua pele quando a coisa ficar feia!"
                            game.mostrar_mensagem(f"✦ Comprou {pocao.nome}!", 60)
                            break

                # Relíquia à Venda
                if getattr(game, "loja_reliquias", []):
                    r_item = game.loja_reliquias[0]
                    reliquia = r_item["reliquia"]
                    preco = r_item["preco"]
                    can_afford = game.protagonista.ouro >= preco

                    rx = start_cx + 335
                    rr = pygame.Rect(rx, shelf_y, 235, 86)
                    rr_hover = rr.collidepoint(mouse_pos)

                    draw_round_rect(screen, (45, 38, 55) if rr_hover else (32, 26, 42), rr, 8, GOLD if rr_hover else (120, 90, 150), 2 if rr_hover else 1)
                    game.render_text(screen, reliquia.nome, font_tiny, GOLD, rr.centerx, rr.y + 11, center=True)
                    game.render_text(screen, reliquia.descricao, font_tiny, WHITE, rr.centerx, rr.y + 32, center=True, max_width=215)

                    pygame.draw.circle(screen, (245, 195, 60), (rr.centerx - 30, rr.y + 68), 5)
                    game.render_text(screen, f"{preco} Ouro", font_tiny, GOLD if can_afford else RED, rr.centerx + 8, rr.y + 68, center=True)

                    if clicked and rr.collidepoint(mouse_pos):
                        if can_afford:
                            audio_manager.tocar_som("forge")
                            game.protagonista.ouro -= preco
                            game.protagonista.adicionar_reliquia(reliquia.clone())
                            game.loja_reliquias.clear()
                            if game.mercador_sprite:
                                game.mercador_sprite.play("approval", force_restart=True)
                            game.mercador_dialogo = "Uma relíquia de poder inimaginável... Cuide bem dela!"
                            game.mostrar_mensagem(f"✦ Relíquia adquirida: {reliquia.nome}!", 75)
                        else:
                            if game.mercador_sprite:
                                game.mercador_sprite.play("dialogue", force_restart=True)
                            game.mercador_dialogo = "Relíquias antigas exigem ouro de verdade, guerreiro."
                            game.mostrar_mensagem("❌ Ouro insuficiente!", 60)

                # SEÇÃO 3: BOTÕES DE AÇÃO (PURGAR & VOLTAR)
                purge_can = game.protagonista.ouro >= game.custo_remocao
                btn_purge_rect = pygame.Rect(535, HEIGHT - 75, 240, 48)
                btn_purge = draw_button(
                    f"PURGAR CARTA ({game.custo_remocao} G)",
                    btn_purge_rect.x,
                    btn_purge_rect.y,
                    btn_purge_rect.w,
                    btn_purge_rect.h,
                    hover=btn_purge_rect.collidepoint(mouse_pos),
                    enabled=purge_can
                )

                if clicked and btn_purge.collidepoint(mouse_pos):
                    if purge_can:
                        audio_manager.tocar_som("click")
                        game.modo_remocao = True
                    else:
                        game.mostrar_mensagem("❌ Ouro insuficiente para remoção!", 60)

                leave_rect = pygame.Rect(795, HEIGHT - 75, 240, 48)
                btn_leave = draw_button(
                    "VOLTAR AO MAPA",
                    leave_rect.x,
                    leave_rect.y,
                    leave_rect.w,
                    leave_rect.h,
                    hover=leave_rect.collidepoint(mouse_pos),
                    accent_color=GOLD
                )

                if clicked and btn_leave.collidepoint(mouse_pos):
                    audio_manager.tocar_som("click")
                    if game.map_system.no_atual:
                        game.map_system.no_atual.feito = True
                    game.state = STATE_MAP

                # Renderiza tooltip da carta com foco no bazar (se houver)
                if shop_hovered_card is not None:
                    game.draw_card_tooltip(shop_hovered_card, mouse_pos[0], mouse_pos[1])

        # ======================================================
        # EVENTOS NARRATIVOS (EVENT)
        # ======================================================

        elif game.state == STATE_EVENT:
            screen.fill(BG)
            game.render_hud()

            evento = getattr(game, "evento_atual", None)
            if not evento:
                if game.map_system.no_atual:
                    game.map_system.no_atual.feito = True
                game.state = STATE_MAP
                continue

            game.render_text(
                screen,
                evento.titulo.upper(),
                font_title,
                GOLD,
                WIDTH // 2,
                160,
                center=True
            )

            # Caixa narrativa do evento
            lore_rect = pygame.Rect(WIDTH // 2 - 380, 215, 760, 140)
            draw_round_rect(screen, (22, 20, 30), lore_rect, 12, (70, 60, 85), 2)
            game.render_text(
                screen,
                evento.narrativa,
                font_small,
                (210, 215, 230),
                lore_rect.x + 25,
                lore_rect.y + 20,
                max_width=710
            )

            # Se o evento já teve seu desfecho escolhido
            if getattr(game, "ultimo_resultado_evento", ""):
                res_rect = pygame.Rect(WIDTH // 2 - 350, 385, 700, 95)
                draw_round_rect(screen, (35, 30, 20), res_rect, 10, GOLD, 2)
                game.render_text(
                    screen,
                    game.ultimo_resultado_evento,
                    font_medium,
                    WHITE,
                    res_rect.centerx,
                    res_rect.centery,
                    center=True,
                    max_width=660
                )

                cont_rect = pygame.Rect(WIDTH // 2 - 110, 515, 220, 50)
                btn_cont = draw_button(
                    "CONTINUAR",
                    cont_rect.x,
                    cont_rect.y,
                    cont_rect.w,
                    cont_rect.h,
                    hover=cont_rect.collidepoint(mouse_pos),
                    accent_color=GOLD
                )
                if clicked and btn_cont.collidepoint(mouse_pos):
                    audio_manager.tocar_som("click")
                    if game.map_system.no_atual:
                        game.map_system.no_atual.feito = True
                    game.state = STATE_MAP

            else:
                # Opções de escolha do evento
                for op_idx, opcao in enumerate(evento.opcoes):
                    op_rect = pygame.Rect(WIDTH // 2 - 350, 380 + op_idx * 75, 700, 62)
                    is_avail = opcao.esta_disponivel(game.protagonista)
                    op_hover = op_rect.collidepoint(mouse_pos) and is_avail

                    bg_col = (45, 38, 55) if op_hover else ((28, 25, 36) if is_avail else (20, 20, 26))
                    border_col = GOLD if op_hover else ((90, 80, 115) if is_avail else (50, 48, 60))
                    draw_round_rect(screen, bg_col, op_rect, 10, border_col, 2 if op_hover else 1)

                    title_col = WHITE if is_avail else (90, 90, 105)
                    desc_col = CYAN if is_avail else (70, 70, 85)
                    game.render_text(screen, opcao.texto, font_medium, title_col, op_rect.x + 20, op_rect.y + 10)
                    game.render_text(screen, opcao.descricao_efeito, font_tiny, desc_col, op_rect.x + 20, op_rect.y + 36)

                    if clicked and op_rect.collidepoint(mouse_pos):
                        if is_avail:
                            audio_manager.tocar_som("click")
                            resultado = opcao.executar(game.protagonista, game)
                            game.ultimo_resultado_evento = resultado
                        else:
                            game.mostrar_mensagem("❌ Requisitos insuficientes para esta escolha!", 60)
                        break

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

        # Renderiza modal de cartas interativo se ativo
        if game.active_modal is not None:
            if game.active_modal == "baralho":
                btn_close, _ = render_cards_modal(game, "BARALHO DO HERÓI", game.protagonista.baralho, mouse_pos, clickable=False, clicked=modal_consumiu_clique)
                if modal_consumiu_clique and btn_close.collidepoint(mouse_pos):
                    audio_manager.tocar_som("click")
                    game.active_modal = None
            elif game.active_modal == "descarte":
                btn_close, _ = render_cards_modal(game, "PILHA DE DESCARTE", getattr(game.protagonista, "descarte", []), mouse_pos, clickable=False, clicked=modal_consumiu_clique)
                if modal_consumiu_clique and btn_close.collidepoint(mouse_pos):
                    audio_manager.tocar_som("click")
                    game.active_modal = None
            elif game.active_modal == "aprimorar":
                btn_close, clicked_card = render_cards_modal(game, "FORJA DA FOGUEIRA - ESCOLHA UMA CARTA", game.protagonista.baralho, mouse_pos, clickable=True, clicked=modal_consumiu_clique)
                if modal_consumiu_clique:
                    if btn_close.collidepoint(mouse_pos):
                        audio_manager.tocar_som("click")
                        game.active_modal = None
                    elif clicked_card is not None:
                        c = clicked_card
                        if not getattr(c, "aprimorada", False):
                            c.aprimorar()
                            audio_manager.tocar_som("forge")
                            game.trigger_shake(0.4)
                            game.spawn_particles_slash(WIDTH // 2, HEIGHT // 2, GOLD)
                            game.spawn_floating_text(f"+ {c.nome}+!", GOLD, WIDTH // 2, HEIGHT // 2)
                            game.mostrar_mensagem(f"✦ {c.nome} foi aprimorada!", 75)
                            game.active_modal = None
                            if game.map_system.no_atual:
                                game.map_system.no_atual.feito = True
                            game.state = STATE_MAP
                        else:
                            game.mostrar_mensagem("❌ Esta carta já foi aprimorada!", 50)

        # Atualiza e desenha partículas visuais (VFX: faíscas, escudos, cura, névoa, brasas)
        game.update_and_render_vfx(screen)

        # Atualiza e desenha textos flutuantes de combate (dano, cura, bloqueio, sanidade)
        game.update_and_render_floating_texts(screen)

        # Renderiza vinheta de insanidade se a sanidade estiver baixa
        render_insanity_vignette(screen, getattr(game.protagonista, "sanidade", 100))

        # Renderiza tooltips de HUD (Sanidade, HP, Poções, Relíquias) na camada superior absoluta
        game.render_hud_tooltip()

        # Aplica tremor de câmera (Screen Shake) instantâneo no frame se houver trauma ativo
        if hasattr(game, "vfx") and game.vfx:
            ox, oy = game.vfx.shake.update()
            if ox != 0 or oy != 0:
                screen.scroll(ox, oy)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    run_game()
