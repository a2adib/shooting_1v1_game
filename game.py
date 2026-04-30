import pygame
import sys
import math
from enum import Enum

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 700
FPS = 60
PLAYER_SIZE = 30
BULLET_SIZE = 5
BULLET_SPEED = 7
PLAYER_SPEED = 5
BULLET_COOLDOWN = 20

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)

class PlayerID(Enum):
    PLAYER_A = 1
    PLAYER_B = 2

class Player:
    def __init__(self, x, y, player_id):
        self.x = x
        self.y = y
        self.player_id = player_id
        self.vx = 0
        self.vy = 0
        self.size = PLAYER_SIZE
        self.health = 100
        self.max_health = 100
        self.bullet_cooldown = 0
        self.color = RED if player_id == PlayerID.PLAYER_A else BLUE
        
    def update(self):
        # Update position
        self.x += self.vx
        self.y += self.vy
        
        # Boundary collision
        if self.player_id == PlayerID.PLAYER_A:
            # Player A stays on the left half
            if self.x - self.size // 2 < 0:
                self.x = self.size // 2
            if self.x + self.size // 2 > SCREEN_WIDTH // 2:
                self.x = SCREEN_WIDTH // 2 - self.size // 2
        else:
            # Player B stays on the right half
            if self.x - self.size // 2 < SCREEN_WIDTH // 2:
                self.x = SCREEN_WIDTH // 2 + self.size // 2
            if self.x + self.size // 2 > SCREEN_WIDTH:
                self.x = SCREEN_WIDTH - self.size // 2

        if self.y - self.size // 2 < 0:
            self.y = self.size // 2
        if self.y + self.size // 2 > SCREEN_HEIGHT:
            self.y = SCREEN_HEIGHT - self.size // 2
        
        # Update cooldown
        if self.bullet_cooldown > 0:
            self.bullet_cooldown -= 1
    
    def set_velocity(self, vx, vy):
        self.vx = vx
        self.vy = vy
    
    def can_shoot(self):
        return self.bullet_cooldown <= 0
    
    def shoot(self, target_x=None, target_y=None):
        if not self.can_shoot():
            return None
        
        self.bullet_cooldown = BULLET_COOLDOWN
        
        # Calculate direction
        if target_x is not None and target_y is not None:
            # Shooting towards target
            dx = target_x - self.x
            dy = target_y - self.y
            distance = math.sqrt(dx**2 + dy**2)
            if distance > 0:
                dx /= distance
                dy /= distance
        else:
            # Default directions: A shoots RIGHT, B shoots LEFT
            if self.player_id == PlayerID.PLAYER_A:
                dx = 1
                dy = 0
            else:
                dx = -1
                dy = 0
        
        bullet = Bullet(self.x, self.y, dx, dy, self.player_id)
        return bullet
    
    def take_damage(self, damage):
        self.health -= damage
        return self.health <= 0
    
    def draw(self, screen):
        # Draw player body
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size // 2)
        
        # Draw character label
        font = pygame.font.Font(None, 24)
        label = "A" if self.player_id == PlayerID.PLAYER_A else "B"
        text = font.render(label, True, WHITE)
        text_rect = text.get_rect(center=(int(self.x), int(self.y)))
        screen.blit(text, text_rect)
        
        # Draw health bar
        health_bar_width = 60
        health_bar_height = 8
        health_percent = self.health / self.max_health
        
        bar_x = self.x - health_bar_width // 2
        bar_y = self.y - self.size // 2 - 20
        
        # Background (red)
        pygame.draw.rect(screen, RED, (bar_x, bar_y, health_bar_width, health_bar_height))
        # Foreground (green)
        pygame.draw.rect(screen, GREEN, (bar_x, bar_y, health_bar_width * health_percent, health_bar_height))
        # Border
        pygame.draw.rect(screen, WHITE, (bar_x, bar_y, health_bar_width, health_bar_height), 1)


class Bullet:
    def __init__(self, x, y, dx, dy, shooter_id):
        self.x = x
        self.y = y
        self.dx = dx
        self.dy = dy
        self.shooter_id = shooter_id
        self.size = BULLET_SIZE
        self.speed = BULLET_SPEED
        self.alive = True
        self.color = RED if shooter_id == PlayerID.PLAYER_A else BLUE
    
    def update(self):
        self.x += self.dx * self.speed
        self.y += self.dy * self.speed
        
        # Check boundaries
        if self.x < 0 or self.x > SCREEN_WIDTH or self.y < 0 or self.y > SCREEN_HEIGHT:
            self.alive = False
    
    def check_collision(self, player):
        # Don't collide with shooter
        if player.player_id == self.shooter_id:
            return False
        
        # Circle collision detection
        dx = self.x - player.x
        dy = self.y - player.y
        distance = math.sqrt(dx**2 + dy**2)
        return distance < self.size + player.size // 2
    
    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.size)


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("1v1 Mini Game - WASD+Space vs Arrows+Mouse Click")
        self.clock = pygame.time.Clock()
        self.running = True
        self.font_large = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 24)
        
        # Initialize players
        self.player_a = Player(150, SCREEN_HEIGHT // 2, PlayerID.PLAYER_A)
        self.player_b = Player(SCREEN_WIDTH - 150, SCREEN_HEIGHT // 2, PlayerID.PLAYER_B)
        self.players = [self.player_a, self.player_b]
        
        self.bullets = []
        self.game_over = False
        self.winner = None
    
    def handle_events(self):
        keys = pygame.key.get_pressed()
        mouse_buttons = pygame.mouse.get_pressed()
        
        # Player A controls (WASD + Spacebar)
        vx_a, vy_a = 0, 0
        if keys[pygame.K_w]:
            vy_a -= PLAYER_SPEED
        if keys[pygame.K_s]:
            vy_a += PLAYER_SPEED
        if keys[pygame.K_a]:
            vx_a -= PLAYER_SPEED
        if keys[pygame.K_d]:
            vx_a += PLAYER_SPEED
        
        self.player_a.set_velocity(vx_a, vy_a)
        
        # Player A shoot (Spacebar)
        if keys[pygame.K_SPACE] and self.player_a.can_shoot():
            bullet = self.player_a.shoot()
            if bullet:
                self.bullets.append(bullet)
        
        # Player B controls (Arrow keys + Mouse click)
        vx_b, vy_b = 0, 0
        if keys[pygame.K_UP]:
            vy_b -= PLAYER_SPEED
        if keys[pygame.K_DOWN]:
            vy_b += PLAYER_SPEED
        if keys[pygame.K_LEFT]:
            vx_b -= PLAYER_SPEED
        if keys[pygame.K_RIGHT]:
            vx_b += PLAYER_SPEED
        
        self.player_b.set_velocity(vx_b, vy_b)
        
        # Player B shoot (Return key)
        if keys[pygame.K_RETURN] and self.player_b.can_shoot():
            bullet = self.player_b.shoot()
            if bullet:
                self.bullets.append(bullet)
        
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                if event.key == pygame.K_r and self.game_over:
                    self.reset_game()
    
    def update(self):
        if self.game_over:
            return
        
        # Update players
        for player in self.players:
            player.update()
        
        # Update bullets
        for bullet in self.bullets[:]:
            bullet.update()
            
            # Check collision with players
            for player in self.players:
                if bullet.check_collision(player):
                    if player.take_damage(10):
                        self.game_over = True
                        self.winner = "A" if player.player_id == PlayerID.PLAYER_B else "B"
                    bullet.alive = False
                    break
            
            # Remove dead bullets
            if not bullet.alive:
                self.bullets.remove(bullet)
    
    def draw(self):
        self.screen.fill(BLACK)
        
        # Draw grid (optional visual aid)
        for x in range(0, SCREEN_WIDTH, 50):
            pygame.draw.line(self.screen, (30, 30, 30), (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, 50):
            pygame.draw.line(self.screen, (30, 30, 30), (0, y), (SCREEN_WIDTH, y), 1)
        
        # Draw players
        for player in self.players:
            player.draw(self.screen)
        
        # Draw bullets
        for bullet in self.bullets:
            bullet.draw(self.screen)
        
        # Draw controls info
        control_text = self.font_small.render("Player A: WASD + Space | Player B: Arrows + Mouse Click", True, WHITE)
        self.screen.blit(control_text, (10, 10))
        
        # Draw health display
        health_a_text = self.font_small.render(f"Player A HP: {max(0, self.player_a.health)}", True, RED)
        health_b_text = self.font_small.render(f"Player B HP: {max(0, self.player_b.health)}", True, BLUE)
        self.screen.blit(health_a_text, (10, 40))
        self.screen.blit(health_b_text, (SCREEN_WIDTH - 250, 40))
        
        # Draw game over screen
        if self.game_over:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(128)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            winner_text = self.font_large.render(f"Player {self.winner} Wins!", True, YELLOW)
            restart_text = self.font_small.render("Press R to Restart or ESC to Quit", True, WHITE)
            
            winner_rect = winner_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
            restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 50))
            
            self.screen.blit(winner_text, winner_rect)
            self.screen.blit(restart_text, restart_rect)
        
        pygame.display.flip()
    
    def reset_game(self):
        self.player_a = Player(150, SCREEN_HEIGHT // 2, PlayerID.PLAYER_A)
        self.player_b = Player(SCREEN_WIDTH - 150, SCREEN_HEIGHT // 2, PlayerID.PLAYER_B)
        self.players = [self.player_a, self.player_b]
        self.bullets = []
        self.game_over = False
        self.winner = None
    
    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
