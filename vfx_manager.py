import random
import math
import pygame


class Particle:
    """Partícula visual física com transparência alfa, amortecimento e gravidade."""

    def __init__(self, x, y, vx, vy, color, size, life, shape="circle", gravity=0.15, drag=0.96):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.color = color
        self.size = float(size)
        self.initial_size = float(size)
        self.life = float(life)
        self.max_life = float(life)
        self.shape = shape
        self.gravity = gravity
        self.drag = drag

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravity
        self.vx *= self.drag
        self.vy *= self.drag
        self.life -= 1.0

        ratio = max(0.0, self.life / self.max_life)
        self.size = self.initial_size * ratio
        return self.life > 0 and self.size > 0.5

    def draw(self, surface):
        alpha = int(max(0, min(255, (self.life / self.max_life) * 255)))
        s = int(max(1, self.size))

        if self.shape == "spark":
            # Traço de faísca alinhado com a velocidade
            end_x = int(self.x - self.vx * 2.5)
            end_y = int(self.y - self.vy * 2.5)
            pygame.draw.line(surface, self.color, (int(self.x), int(self.y)), (end_x, end_y), max(1, s // 2))

        elif self.shape == "shard":
            # Losango / fragmento de escudo
            points = [
                (int(self.x), int(self.y - s)),
                (int(self.x + s), int(self.y)),
                (int(self.x), int(self.y + s)),
                (int(self.x - s), int(self.y))
            ]
            pygame.draw.polygon(surface, self.color, points)

        else:
            # Círculo com halo suave
            pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), s)


class ScreenShake:
    """Tremor de câmera responsivo para impactos dramáticos."""

    def __init__(self):
        self.trauma = 0.0
        self.max_offset = 14

    def add_trauma(self, amount):
        self.trauma = min(1.0, self.trauma + amount)

    def update(self):
        if self.trauma <= 0.001:
            self.trauma = 0.0
            return (0, 0)

        shake_mag = (self.trauma ** 2) * self.max_offset
        ox = int(random.uniform(-shake_mag, shake_mag))
        oy = int(random.uniform(-shake_mag, shake_mag))

        # Decaimento suave
        self.trauma = max(0.0, self.trauma - 0.08)
        return (ox, oy)


class VFXManager:
    """Gerenciador unificado de efeitos visuais: partículas e tremor de tela."""

    def __init__(self):
        self.particles = []
        self.shake = ScreenShake()

    def trigger_shake(self, intensity=0.5):
        self.shake.add_trauma(intensity)

    def emit_slash(self, x, y, count=18, color=(255, 75, 75)):
        """Dispara faíscas cortantes em leque para ataques físicos."""
        for _ in range(count):
            angle = random.uniform(-math.pi * 0.75, math.pi * 0.75)
            speed = random.uniform(3.5, 9.0)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            life = random.randint(12, 24)
            size = random.uniform(3.0, 6.0)
            self.particles.append(Particle(x, y, vx, vy, color, size, life, shape="spark", gravity=0.2))

    def emit_block(self, x, y, count=14):
        """Dispara fragmentos geométricos de barreira ciano ao erguer escudo."""
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(2.0, 5.5)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            life = random.randint(15, 28)
            size = random.uniform(3.0, 5.0)
            col = random.choice([(65, 190, 240), (120, 220, 255), (210, 245, 255)])
            self.particles.append(Particle(x, y, vx, vy, col, size, life, shape="shard", gravity=-0.05, drag=0.94))

    def emit_heal(self, x, y, count=16):
        """Motes esmeralda e dourados ascendentes para cura."""
        for _ in range(count):
            vx = random.uniform(-1.5, 1.5)
            vy = random.uniform(-4.5, -1.8)
            life = random.randint(20, 38)
            size = random.uniform(3.0, 5.5)
            col = random.choice([(85, 225, 120), (160, 250, 180), (245, 215, 95)])
            self.particles.append(Particle(x, y, vx, vy, col, size, life, shape="circle", gravity=-0.08, drag=0.98))

    def emit_madness(self, x, y, count=16):
        """Partículas de névoa abissal carmesim e púrpura para perda de sanidade."""
        for _ in range(count):
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(1.0, 4.0)
            vx = math.cos(angle) * speed
            vy = math.sin(angle) * speed
            life = random.randint(22, 42)
            size = random.uniform(4.0, 7.5)
            col = random.choice([(160, 60, 210), (110, 30, 160), (220, 40, 70)])
            self.particles.append(Particle(x, y, vx, vy, col, size, life, shape="circle", gravity=-0.03, drag=0.95))

    def emit_campfire_ember(self, cx, cy):
        """Emite brasas douradas lentas na fogueira ancestral."""
        if random.random() < 0.65:
            vx = random.uniform(-0.8, 0.8)
            vy = random.uniform(-2.5, -1.2)
            life = random.randint(40, 75)
            size = random.uniform(2.0, 4.5)
            col = random.choice([(255, 140, 40), (255, 195, 60), (240, 80, 30)])
            self.particles.append(Particle(cx + random.randint(-40, 40), cy, vx, vy, col, size, life, shape="circle", gravity=-0.04, drag=0.99))

    def update_and_draw(self, surface):
        """Atualiza todas as partículas ativas e desenha na superfície."""
        self.particles = [p for p in self.particles if p.update()]
        for p in self.particles:
            p.draw(surface)
