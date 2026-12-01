import os
import pygame
from logger import registrar_aviso, registrar_erro

# Cache global de frames para evitar I/O redundante
_FRAME_CACHE = {}


def carregar_frames(pasta_personagem, nome_animacao, frame_w=128, frame_h=128, escala=1.65, flip_x=False):
    """Carrega uma spritesheet de assets/<pasta>/<animacao>.png, fatia os frames e retorna lista de surfaces."""
    chave = (pasta_personagem, nome_animacao.lower(), escala, flip_x)
    if chave in _FRAME_CACHE:
        return _FRAME_CACHE[chave]

    # Procura o arquivo correspondente ignorando maiúsculas/minúsculas
    dir_path = os.path.join("assets", pasta_personagem)
    if not os.path.exists(dir_path):
        registrar_erro("sprite_manager", f"Diretório de asset não encontrado: '{dir_path}'.")
        return []

    arquivo_alvo = None
    for f in os.listdir(dir_path):
        if f.lower() == f"{nome_animacao.lower()}.png":
            arquivo_alvo = os.path.join(dir_path, f)
            break

    if not arquivo_alvo:
        registrar_aviso("sprite_manager", f"Spritesheet '{nome_animacao}.png' ausente em '{dir_path}'.")
        return []

    try:
        sheet = pygame.image.load(arquivo_alvo)
        if pygame.display.get_surface():
            sheet = sheet.convert_alpha()
    except Exception as e:
        registrar_erro("sprite_manager", f"Falha ao carregar imagem '{arquivo_alvo}': {e}")
        return []

    w, h = sheet.get_size()
    # A altura padrão do frame é h, largura padrão é frame_w
    frame_altura = h
    num_frames = max(1, w // frame_w)

    target_w = int(frame_w * escala)
    target_h = int(frame_altura * escala)

    frames = []
    for i in range(num_frames):
        rect = pygame.Rect(i * frame_w, 0, frame_w, frame_altura)
        try:
            sub = sheet.subsurface(rect)
            scaled = pygame.transform.scale(sub, (target_w, target_h))
            if flip_x:
                scaled = pygame.transform.flip(scaled, True, False)
            frames.append(scaled)
        except Exception:
            continue

    _FRAME_CACHE[chave] = frames
    return frames


class AnimatedCharacter:
    """Gerencia estados, ciclos de animação e renderização de um personagem com sprites."""

    def __init__(self, pasta_personagem, flip_x=False, escala=1.65, offset_y=0):
        self.pasta = pasta_personagem
        self.flip_x = flip_x
        self.escala = escala
        self.offset_y = offset_y

        self.current_anim = "idle"
        self.frame_index = 0.0
        self.loop = True
        self.anim_speed = 0.18
        self.speed_multiplier = 1.0

        # Efeitos visuais de combate
        self.lunge_x = 0.0  # Avanço para ataque
        self.hurt_timer = 0  # Flash / tremor de dano
        self.fade_alpha = 255  # Para morte

        # Pré-carrega idle para prontidão
        self._carregar_animacao("idle")

    def _resolver_nome_arquivo(self, anim):
        anim_l = anim.lower()
        if anim_l in ["idle", "parado"]:
            return "Idle"
        elif anim_l in ["attack", "ataque", "attack_1"]:
            if self.pasta == "Skeleton_Archer":
                return "Shot_1"
            return "Attack_1"
        elif anim_l in ["attack_2", "ataque_pesado"]:
            return "Attack_2"
        elif anim_l in ["attack_3"]:
            return "Attack_3"
        elif anim_l in ["protection", "defesa", "bloqueio"]:
            if self.pasta in ["Skeleton_Warrior", "Skeleton_Spearman"]:
                return "Protect"
            elif self.pasta == "Samurai":
                return "Protection"
            return "Idle"
        elif anim_l in ["hurt", "dano", "ferido"]:
            return "Hurt"
        elif anim_l in ["dead", "morte", "derrota"]:
            return "Dead"
        elif anim_l in ["run", "correr"]:
            return "Run"
        elif anim_l in ["walk", "andar"]:
            return "Walk"
        elif anim_l in ["dialogue", "falar", "conversar"]:
            return "Dialogue"
        elif anim_l in ["approval", "aprovar", "comprar"]:
            return "Approval"
        return "Idle"

    def _carregar_animacao(self, anim):
        arquivo = self._resolver_nome_arquivo(anim)
        return carregar_frames(self.pasta, arquivo, escala=self.escala, flip_x=self.flip_x)

    def play(self, anim, loop=False, force_restart=False):
        """Dispara uma animação específica (ataque, dano, morte, etc.)."""
        nome_resolvido = anim.lower()
        if not force_restart and self.current_anim == nome_resolvido:
            return

        self.current_anim = nome_resolvido
        self.frame_index = 0.0
        self.loop = loop

        # Adiciona impulso de ataque
        if "attack" in nome_resolvido or "ataque" in nome_resolvido:
            self.lunge_x = -35.0 if self.flip_x else 35.0
        elif "hurt" in nome_resolvido:
            self.hurt_timer = 12

    def trigger_attack(self):
        self.play("attack_1", loop=False, force_restart=True)

    def trigger_defend(self):
        if self.pasta == "Samurai":
            self.play("protection", loop=False, force_restart=True)
        else:
            self.play("idle", loop=True)

    def trigger_hurt(self):
        self.play("hurt", loop=False, force_restart=True)

    def trigger_dead(self):
        self.play("dead", loop=False, force_restart=True)

    def obter_velocidade(self):
        """Retorna a velocidade de avanço de frames adequada para cada tipo de animação."""
        anim = self.current_anim.lower()
        base = 0.10
        if anim in ["idle", "parado"]:
            base = 0.085
        elif anim in ["protection", "defesa", "bloqueio"]:
            base = 0.10
        elif anim in ["hurt", "dano", "ferido"]:
            base = 0.15
        elif anim in ["dead", "morte", "derrota"]:
            base = 0.11
        elif "attack" in anim or "ataque" in anim:
            base = 0.18
        elif "dialogue" in anim or "falar" in anim:
            base = 0.13
        elif "approval" in anim or "aprovar" in anim:
            base = 0.14
        return base * getattr(self, "speed_multiplier", 1.0)

    def update(self):
        """Atualiza o avanço dos frames e atenua efeitos de impacto."""
        frames = self._carregar_animacao(self.current_anim)
        if not frames:
            frames = self._carregar_animacao("idle")

        num_frames = len(frames)
        if num_frames > 0:
            self.frame_index += self.obter_velocidade()
            if self.frame_index >= num_frames:
                if self.loop:
                    self.frame_index %= num_frames
                else:
                    # Animações de impacto que terminam voltam para idle
                    if self.current_anim not in ["dead", "morte"]:
                        self.current_anim = "idle"
                        self.frame_index = 0.0
                        self.loop = True
                    else:
                        # Mantém no último frame da morte
                        self.frame_index = num_frames - 1

        # Retorna o impulso gradualmente
        if abs(self.lunge_x) > 0.5:
            self.lunge_x *= 0.82
        else:
            self.lunge_x = 0.0

        if self.hurt_timer > 0:
            self.hurt_timer -= 1

    def draw(self, surface, center_x, ground_y):
        """Desenha o frame atual posicionado no chão com sombra elíptica."""
        frames = self._carregar_animacao(self.current_anim)
        if not frames:
            frames = self._carregar_animacao("idle")
        if not frames:
            return

        idx = int(self.frame_index) % len(frames)
        frame = frames[idx]

        fw, fh = frame.get_size()
        pos_x = center_x + self.lunge_x - fw // 2
        pos_y = ground_y - fh + self.offset_y

        # Tremor leve quando ferido
        if self.hurt_timer > 0:
            import random
            pos_x += random.randint(-4, 4)
            pos_y += random.randint(-2, 2)

        # Sombra no chão
        sombra_w = int(fw * 0.55)
        sombra_h = 22
        sombra_rect = pygame.Rect(center_x + self.lunge_x - sombra_w // 2, ground_y - 12, sombra_w, sombra_h)
        pygame.draw.ellipse(surface, (10, 11, 16), sombra_rect)

        # Desenha o sprite
        surface.blit(frame, (pos_x, pos_y))


# ==============================================================
# FÁBRICA DE SPRITES DO JOGO
# ==============================================================

def criar_sprite_heroi():
    """Retorna o sprite animado do Herói Samurai (virado para a direita)."""
    return AnimatedCharacter("Samurai", flip_x=False, escala=1.75, offset_y=10)


def criar_sprite_inimigo(nome_ou_obj):
    """Mapeia o tipo de inimigo para a pasta de sprites correspondente."""
    nome = nome_ou_obj.nome if hasattr(nome_ou_obj, "nome") else str(nome_ou_obj)
    nome_l = nome.lower()

    if "cultista" in nome_l or "sacerdote" in nome_l:
        return AnimatedCharacter("Karasu_tengu", flip_x=True, escala=1.75, offset_y=10)
    elif "rastejante" in nome_l or "lobo sombrio" in nome_l:
        return AnimatedCharacter("Black_Werewolf", flip_x=True, escala=1.75, offset_y=10)
    elif "guerreiro esqueleto" in nome_l or "guerreiro" in nome_l:
        # Guerreiro Esqueleto -> Skeleton_Warrior
        return AnimatedCharacter("Skeleton_Warrior", flip_x=True, escala=1.75, offset_y=10)
    elif "arqueiro" in nome_l:
        # Arqueiro Esqueleto -> Skeleton_Archer
        return AnimatedCharacter("Skeleton_Archer", flip_x=True, escala=1.75, offset_y=10)
    elif "lanceiro" in nome_l:
        # Lanceiro Esqueleto -> Skeleton_Spearman
        return AnimatedCharacter("Skeleton_Spearman", flip_x=True, escala=1.75, offset_y=10)
    elif "yamabushi" in nome_l:
        # Tengu Yamabushi (Elite) -> Yamabushi_tengu
        return AnimatedCharacter("Yamabushi_tengu", flip_x=True, escala=1.85, offset_y=10)
    elif "lobo ancestral" in nome_l or "albino" in nome_l or "white" in nome_l:
        # Lobo Ancestral Albino (Elite) -> White_Werewolf
        return AnimatedCharacter("White_Werewolf", flip_x=True, escala=1.95, offset_y=10)
    elif "guardião" in nome_l or "guardiao" in nome_l or "elite" in nome_l:
        # Guardião da Ruína (Elite) -> Red_Werewolf (Bruto carmesim ameaçador)
        return AnimatedCharacter("Red_Werewolf", flip_x=True, escala=1.90, offset_y=10)
    elif "devorador" in nome_l or "chefe" in nome_l or "boss" in nome_l:
        # Devorador de Mentes (Boss) -> Kitsune (Espírito cósmico transcendental)
        return AnimatedCharacter("Kitsune", flip_x=True, escala=2.00, offset_y=10)

    # Padrão
    return AnimatedCharacter("Yamabushi_tengu", flip_x=True, escala=1.75, offset_y=10)


def criar_sprite_mercador():
    """Retorna o sprite animado do Mercador Trader_1 para o Bazar."""
    return AnimatedCharacter("Trader_1", flip_x=False, escala=1.90, offset_y=10)
