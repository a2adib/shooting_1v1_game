import pygame 
import sys 
import math
import json
import os
import random
from enum import Enum

# Load Config
def load_config():
    config_path = "config.json"
    if os.path.exists(config_path):
        with open(config_path, "r") as f:
            return json.load(f)
    return {
        "screen": {"width": 1200, "height": 700, "fps": 60},
        "player": {"size": 30, "speed": 5, "max_health": 100, "bullet_cooldown": 20},
        "bullet": {"size": 5, "speed": 7, "damage": 10},
        "colors": {
            "black": [0, 0, 0], "white": [255, 255, 255], "red": [255, 0, 0],
            "blue": [0, 0, 255], "green": [0, 255, 0], "yellow": [255, 255, 0], "gray": [50, 50, 50]
        }
    }

CONFIG = load_config()

# Constants from Config
SCREEN_WIDTH = CONFIG["screen"]["width"]
SCREEN_HEIGHT = CONFIG["screen"]["height"]
FPS = CONFIG["screen"]["fps"]
PLAYER_SIZE = CONFIG["player"]["size"]
BULLET_SIZE = CONFIG["bullet"]["size"]
BULLET_SPEED = CONFIG["bullet"]["speed"]
PLAYER_SPEED = CONFIG["player"]["speed"]
BULLET_COOLDOWN = CONFIG["player"]["bullet_cooldown"]

# Colors from Config
BLACK = tuple(CONFIG["colors"]["black"])
WHITE = tuple(CONFIG["colors"]["white"])
RED = tuple(CONFIG["colors"]["red"])
BLUE = tuple(CONFIG["colors"]["blue"])
GREEN = tuple(CONFIG["colors"]["green"])
YELLOW = tuple(CONFIG["colors"]["yellow"])
GRAY = tuple(CONFIG["colors"]["gray"])

class GameState(Enum):
    MENU = 1
    PLAYING = 2
    PAUSED = 3
    SETTINGS = 4
    GAME_OVER = 5

class PowerUpType(Enum):
    HEALTH = 1
    SPEED = 2
    TRIPLE_SHOT = 3

class PowerUp:
    def __init__(self, x, y, type):
        self.x, self.y, self.type = x, y, type
        self.size = 20
        self.alive = True
        self.color = GREEN if type == PowerUpType.HEALTH else (YELLOW if type == PowerUpType.SPEED else (255, 0, 255))
        self.spawn_time = pygame.time.get_ticks()
        self.duration = 10000

    def update(self):
        if pygame.time.get_ticks() - self.spawn_time > self.duration: self.alive = False

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (self.x - self.size//2, self.y - self.size//2, self.size, self.size))
        font = pygame.font.Font(None, 18)
        label = "H" if self.type == PowerUpType.HEALTH else ("S" if self.type == PowerUpType.SPEED else "T")
        text = font.render(label, True, BLACK)
        screen.blit(text, text.get_rect(center=(self.x, self.y)))

class Obstacle:
    def __init__(self, x, y, w, h):
        self.rect = pygame.Rect(x, y, w, h)
        self.color = GRAY
    def draw(self, screen): pygame.draw.rect(screen, self.color, self.rect)

class PlayerID(Enum):
    PLAYER_A = 1
    PLAYER_B = 2

class Player:
    def __init__(self, x, y, player_id, name=None):
        self.x, self.y, self.player_id = x, y, player_id
        self.name = name if name else ("Player A" if player_id == PlayerID.PLAYER_A else "Player B")
        self.vx = self.vy = 0
        self.base_speed = self.speed = PLAYER_SPEED
        self.size = PLAYER_SIZE
        self.health = self.max_health = CONFIG["player"]["max_health"]
        self.bullet_cooldown = 0
        self.color = RED if player_id == PlayerID.PLAYER_A else BLUE
        self.powerup_timers = {PowerUpType.SPEED: 0, PowerUpType.TRIPLE_SHOT: 0}
        self.flash_timer = 0
        
    def update(self):
        ct = pygame.time.get_ticks()
        self.speed = self.base_speed * 1.5 if self.powerup_timers[PowerUpType.SPEED] > ct else self.base_speed
        self.x += self.vx; self.y += self.vy
        if self.player_id == PlayerID.PLAYER_A:
            self.x = max(self.size//2, min(self.x, SCREEN_WIDTH//2 - 5 - self.size//2))
        else:
            self.x = max(SCREEN_WIDTH//2 + 5 + self.size//2, min(self.x, SCREEN_WIDTH - self.size//2))
        self.y = max(self.size//2, min(self.y, SCREEN_HEIGHT - self.size//2))
        if self.bullet_cooldown > 0: self.bullet_cooldown -= 1
        if self.flash_timer > 0: self.flash_timer -= 1
    
    def set_velocity(self, vx, vy):
        if vx != 0 and vy != 0: vx *= 0.707; vy *= 0.707
        self.vx, self.vy = vx * self.speed, vy * self.speed
    
    def shoot(self):
        if self.bullet_cooldown > 0: return []
        self.bullet_cooldown = BULLET_COOLDOWN
        dx = 1 if self.player_id == PlayerID.PLAYER_A else -1
        bullets = [Bullet(self.x, self.y, dx, 0, self.player_id)]
        if self.powerup_timers[PowerUpType.TRIPLE_SHOT] > pygame.time.get_ticks():
            bullets.extend([Bullet(self.x, self.y, dx, 0.2, self.player_id), Bullet(self.x, self.y, dx, -0.2, self.player_id)])
        return bullets
    
    def take_damage(self, damage):
        self.health -= damage; self.flash_timer = 5
        return self.health <= 0
    
    def apply_powerup(self, ptype):
        if ptype == PowerUpType.HEALTH: self.health = min(self.max_health, self.health + 30)
        else: self.powerup_timers[ptype] = pygame.time.get_ticks() + 5000

    def draw(self, screen):
        color = WHITE if self.flash_timer > 0 else self.color
        s = self.size // 2
        if self.player_id == PlayerID.PLAYER_A:
            pts = [(self.x+s, self.y), (self.x-s, self.y-s), (self.x-s//2, self.y), (self.x-s, self.y+s)]
        else:
            pts = [(self.x-s, self.y), (self.x+s, self.y-s), (self.x+s//2, self.y), (self.x+s, self.y+s)]
        pygame.draw.polygon(screen, color, pts)
        font = pygame.font.Font(None, 20)
        txt = font.render(self.name, True, WHITE)
        screen.blit(txt, txt.get_rect(center=(int(self.x), int(self.y)+s+15)))
        pygame.draw.rect(screen, RED, (self.x-30, self.y-s-15, 60, 6))
        pygame.draw.rect(screen, GREEN, (self.x-30, self.y-s-15, 60*(max(0, self.health/self.max_health)), 6))

class Bullet:
    def __init__(self, x, y, dx, dy, shooter_id):
        self.x, self.y = x, y
        mag = math.sqrt(dx**2 + dy**2)
        self.dx, self.dy = dx/mag, dy/mag
        self.shooter_id = shooter_id
        self.size, self.speed = BULLET_SIZE, BULLET_SPEED
        self.alive, self.color, self.trail = True, (RED if shooter_id == PlayerID.PLAYER_A else BLUE), []

    def update(self, obstacles):
        self.trail.append((self.x, self.y))
        if len(self.trail) > 5: self.trail.pop(0)
        self.x += self.dx * self.speed; self.y += self.dy * self.speed
        if self.x < 0 or self.x > SCREEN_WIDTH or self.y < 0 or self.y > SCREEN_HEIGHT: self.alive = False
        br = pygame.Rect(self.x-self.size, self.y-self.size, self.size*2, self.size*2)
        for o in obstacles:
            if o.rect.colliderect(br): self.alive = False; break
    
    def check_collision(self, player):
        if player.player_id == self.shooter_id: return False
        return math.sqrt((self.x-player.x)**2 + (self.y-player.y)**2) < (self.size + player.size//2)

    def draw(self, screen):
        for p in self.trail: pygame.draw.circle(screen, self.color, (int(p[0]), int(p[1])), self.size-1)
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.size)

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Ultimate 1v1 Arena")
        self.clock = pygame.time.Clock()
        self.font_title = pygame.font.Font(None, 72); self.font_large = pygame.font.Font(None, 48); self.font_small = pygame.font.Font(None, 28)
        self.state = GameState.MENU; self.player_a_name, self.player_b_name = "Player A", "Player B"
        self.is_ai_mode = False; self.reset_game(); self.running = True

    def reset_game(self):
        self.player_a = Player(150, SCREEN_HEIGHT//2, PlayerID.PLAYER_A, self.player_a_name)
        self.player_b = Player(SCREEN_WIDTH-150, SCREEN_HEIGHT//2, PlayerID.PLAYER_B, "AI Bot" if self.is_ai_mode else self.player_b_name)
        self.players, self.bullets, self.powerups = [self.player_a, self.player_b], [], []
        self.obstacles = [Obstacle(SCREEN_WIDTH//2-20, 100, 40, 150), Obstacle(SCREEN_WIDTH//2-20, SCREEN_HEIGHT-250, 40, 150)]
        self.spawn_timer = 0; self.winner = None

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: self.running = False
            if event.type == pygame.KEYDOWN:
                if self.state == GameState.MENU:
                    if event.key == pygame.K_1: self.is_ai_mode = True; self.state = GameState.PLAYING; self.reset_game()
                    elif event.key == pygame.K_2: self.is_ai_mode = False; self.state = GameState.PLAYING; self.reset_game()
                    elif event.key == pygame.K_s: self.state = GameState.SETTINGS
                    elif event.key == pygame.K_q: self.running = False
                elif self.state == GameState.SETTINGS:
                    if hasattr(self, "renaming") and self.renaming:
                        if event.key == pygame.K_RETURN:
                            if self.temp_name.strip():
                                if self.renaming == "Player A": self.player_a_name = self.temp_name
                                else: self.player_b_name = self.temp_name
                            self.renaming = None; self.reset_game()
                        elif event.key == pygame.K_BACKSPACE: self.temp_name = self.temp_name[:-1]
                        elif event.key == pygame.K_ESCAPE: self.renaming = None
                        elif len(self.temp_name) < 15 and event.unicode.isprintable(): self.temp_name += event.unicode
                    else:
                        if event.key == pygame.K_1: self.renaming, self.temp_name = "Player A", ""
                        elif event.key == pygame.K_2: self.renaming, self.temp_name = "Player B", ""
                        elif event.key == pygame.K_ESCAPE: self.state = GameState.MENU
                elif self.state == GameState.PLAYING:
                    if event.key in [pygame.K_p, pygame.K_ESCAPE]: self.state = GameState.PAUSED
                elif self.state == GameState.PAUSED:
                    if event.key in [pygame.K_p, pygame.K_ESCAPE]: self.state = GameState.PLAYING
                    elif event.key == pygame.K_m: self.state = GameState.MENU; self.reset_game()
                elif self.state == GameState.GAME_OVER:
                    if event.key == pygame.K_r: self.reset_game(); self.state = GameState.PLAYING
                    elif event.key == pygame.K_m: self.state = GameState.MENU; self.reset_game()

    def update(self):
        if self.state != GameState.PLAYING: return
        self.spawn_timer += 1
        if self.spawn_timer > 300:
            self.spawn_timer = 0
            self.powerups.append(PowerUp(random.randint(50, SCREEN_WIDTH-50), random.randint(50, SCREEN_HEIGHT-50), random.choice(list(PowerUpType))))
        keys = pygame.key.get_pressed()
        self.player_a.set_velocity(keys[pygame.K_d]-keys[pygame.K_a], keys[pygame.K_s]-keys[pygame.K_w])
        if keys[pygame.K_SPACE]: self.bullets.extend(self.player_a.shoot())
        if self.is_ai_mode:
            target_y = self.player_a.y
            dy = 1 if self.player_b.y < target_y - 5 else (-1 if self.player_b.y > target_y + 5 else 0)
            self.player_b.set_velocity(0, dy)
            if random.random() < 0.02: self.bullets.extend(self.player_b.shoot())
        else:
            self.player_b.set_velocity(keys[pygame.K_RIGHT]-keys[pygame.K_LEFT], keys[pygame.K_DOWN]-keys[pygame.K_UP])
            if keys[pygame.K_RETURN]: self.bullets.extend(self.player_b.shoot())
        for p in self.players:
            p.update(); pr = pygame.Rect(p.x-p.size//2, p.y-p.size//2, p.size, p.size)
            for pu in self.powerups[:]:
                if pr.colliderect(pygame.Rect(pu.x-pu.size//2, pu.y-pu.size//2, pu.size, pu.size)): p.apply_powerup(pu.type); self.powerups.remove(pu)
        for pu in self.powerups[:]:
            pu.update()
            if not pu.alive: self.powerups.remove(pu)
        for b in self.bullets[:]:
            b.update(self.obstacles)
            for p in self.players:
                if b.check_collision(p):
                    if p.take_damage(CONFIG["bullet"]["damage"]): self.winner, self.state = ("Player A" if p == self.player_b else "Player B"), GameState.GAME_OVER
                    b.alive = False; break
            if not b.alive: self.bullets.remove(b)

    def draw(self):
        self.screen.fill(BLACK)
        if self.state == GameState.MENU:
            self.draw_text("ULTIMATE 1v1 ARENA", self.font_title, YELLOW, SCREEN_WIDTH//2, 150)
            self.draw_text("Press 1: Single Player (AI)", self.font_large, WHITE, SCREEN_WIDTH//2, 280)
            self.draw_text("Press 2: Two Player (Local)", self.font_large, WHITE, SCREEN_WIDTH//2, 340)
            self.draw_text("S: Settings | Q: Quit", self.font_small, GREEN, SCREEN_WIDTH//2, 450)
        elif self.state in [GameState.PLAYING, GameState.PAUSED]:
            pygame.draw.line(self.screen, GRAY, (SCREEN_WIDTH//2, 0), (SCREEN_WIDTH//2, SCREEN_HEIGHT), 2)
            for x in [self.obstacles, self.powerups, self.players, self.bullets]:
                for i in x: i.draw(self.screen)
            if self.state == GameState.PAUSED:
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA); overlay.fill((0,0,0,150)); self.screen.blit(overlay, (0,0))
                self.draw_text("PAUSED", self.font_title, YELLOW, SCREEN_WIDTH//2, 250)
                self.draw_text("P to Resume | M for Menu", self.font_small, WHITE, SCREEN_WIDTH//2, 380)
        elif self.state == GameState.SETTINGS:
            self.draw_text("SETTINGS", self.font_large, YELLOW, SCREEN_WIDTH//2, 100)
            self.draw_text(f"1. Rename {self.player_a_name} | 2. Rename {self.player_b_name}", self.font_small, WHITE, SCREEN_WIDTH//2, 250)
            if hasattr(self, 'renaming') and self.renaming:
                overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA); overlay.fill((0,0,0,200)); self.screen.blit(overlay, (0,0))
                self.draw_text(f"New Name: {self.temp_name}_", self.font_large, WHITE, SCREEN_WIDTH//2, 350)
        elif self.state == GameState.GAME_OVER:
            self.draw_text(f"{self.winner} Wins!", self.font_title, YELLOW, SCREEN_WIDTH//2, 250)
            self.draw_text("R to Rematch | M for Menu", self.font_large, WHITE, SCREEN_WIDTH//2, 380)
        pygame.display.flip()

    def draw_text(self, text, font, color, x, y):
        img = font.render(text, True, color); self.screen.blit(img, img.get_rect(center=(x, y)))

    def run(self):
        while self.running: self.handle_events(); self.update(); self.draw(); self.clock.tick(FPS)
        pygame.quit()

if __name__ == "__main__": Game().run()
