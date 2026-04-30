import turtle
import math

# Screen setup
screen = turtle.Screen()
screen.setup(width=1200, height=700)
screen.bgcolor("black")
screen.title("1v1 Mini Game")

# Game constants
PLAYER_SIZE = 20
BULLET_SIZE = 5
PLAYER_SPEED = 8
BULLET_SPEED = 15
PLAYER_HEALTH = 100

# Game state variables
game_over = False
winner = None
game_paused = False
show_menu = True
show_settings = False
player_a_name = "Player A"
player_b_name = "Player B"
rename_mode = None
temp_name = ""

# Game state
class Player:
    def __init__(self, x, y, name, color):
        self.turtle = turtle.Turtle()
        self.turtle.shape("circle")
        self.turtle.color(color)
        self.turtle.penup()
        self.turtle.setposition(x, y)
        self.turtle.shapesize(PLAYER_SIZE / 10)
        self.name = name
        self.color = color
        self.vx = 0
        self.vy = 0
        self.health = PLAYER_HEALTH
        self.shoot_cooldown = 0
        
    def update(self):
        # Update position
        new_x = self.turtle.xcor() + self.vx
        new_y = self.turtle.ycor() + self.vy
        
        # Boundary check
        if self.name == player_a_name:
            # Player A stays on left half
            if -580 < new_x < -10:
                self.turtle.setx(new_x)
        else:
            # Player B stays on right half
            if 10 < new_x < 580:
                self.turtle.setx(new_x)

        if -340 < new_y < 340:
            self.turtle.sety(new_y)
        
        # Cooldown
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
    
    def draw_health(self):
        pass  # Will be drawn in main loop

class Bullet:
    def __init__(self, x, y, dx, dy, shooter_name, color):
        self.turtle = turtle.Turtle()
        self.turtle.shape("circle")
        self.turtle.color(color)
        self.turtle.penup()
        self.turtle.setposition(x, y)
        self.turtle.shapesize(BULLET_SIZE / 10)
        self.dx = dx
        self.dy = dy
        self.shooter = shooter_name
        self.alive = True
    
    def update(self):
        self.turtle.setposition(
            self.turtle.xcor() + self.dx,
            self.turtle.ycor() + self.dy
        )
        
        # Boundary check
        if (self.turtle.xcor() < -600 or self.turtle.xcor() > 600 or 
            self.turtle.ycor() < -360 or self.turtle.ycor() > 360):
            self.turtle.hideturtle()
            self.alive = False

# Create players
player_a = Player(-250, 0, player_a_name, "red")
player_b = Player(250, 0, player_b_name, "blue")
bullets = []

# Text displays
score_display = turtle.Turtle()
score_display.hideturtle()
score_display.penup()
score_display.speed(0)

menu_turtle = turtle.Turtle()
menu_turtle.hideturtle()
menu_turtle.penup()
menu_turtle.speed(0)

def draw_menu():
    menu_turtle.clear()
    menu_turtle.setposition(0, 100)
    menu_turtle.color("yellow")
    menu_turtle.write("MINI GAME 1v1", align="center", font=("Arial", 36, "bold"))
    
    menu_turtle.setposition(0, 20)
    menu_turtle.color("white")
    menu_turtle.write("Click to Start", align="center", font=("Arial", 24, "normal"))
    
    menu_turtle.setposition(0, -50)
    menu_turtle.color("cyan")
    menu_turtle.write("Player A (LEFT): WASD to Move | F to Shoot (Shoots RIGHT)", align="center", font=("Arial", 14, "normal"))
    
    menu_turtle.setposition(0, -100)
    menu_turtle.write("Player B (RIGHT): ARROWS to Move | RETURN to Shoot (Shoots LEFT)", align="center", font=("Arial", 14, "normal"))
    
    menu_turtle.setposition(0, -160)
    menu_turtle.color("lime")
    menu_turtle.write("Settings: Press 'S' | Pause in-game: Press 'P'", align="center", font=("Arial", 12, "normal"))
    
    menu_turtle.setposition(0, -210)
    menu_turtle.color("red")
    menu_turtle.write("Press 'Q' to Quit", align="center", font=("Arial", 12, "normal"))

def draw_settings():
    menu_turtle.clear()
    menu_turtle.setposition(0, 100)
    menu_turtle.color("yellow")
    menu_turtle.write("SETTINGS", align="center", font=("Arial", 36, "bold"))
    
    menu_turtle.setposition(0, 20)
    menu_turtle.color("white")
    menu_turtle.write("1: Rename Player A", align="center", font=("Arial", 20, "normal"))
    
    menu_turtle.setposition(0, -40)
    menu_turtle.write("2: Rename Player B", align="center", font=("Arial", 20, "normal"))
    
    menu_turtle.setposition(0, -100)
    menu_turtle.color("cyan")
    menu_turtle.write("3: Back to Menu", align="center", font=("Arial", 16, "normal"))
    
    menu_turtle.setposition(0, -180)
    menu_turtle.color("lime")
    menu_turtle.write(f"Player A: {player_a_name}", align="center", font=("Arial", 14, "normal"))
    
    menu_turtle.setposition(0, -220)
    menu_turtle.write(f"Player B: {player_b_name}", align="center", font=("Arial", 14, "normal"))
    
    menu_turtle.setposition(0, -280)
    menu_turtle.color("red")
    menu_turtle.write("Press ESC to Menu | Press Q to Quit", align="center", font=("Arial", 12, "normal"))

def draw_pause_menu():
    menu_turtle.setposition(0, 50)
    menu_turtle.color("yellow")
    menu_turtle.write("PAUSED", align="center", font=("Arial", 36, "bold"))
    
    menu_turtle.setposition(0, -50)
    menu_turtle.color("white")
    menu_turtle.write("Press P to Resume", align="center", font=("Arial", 20, "normal"))
    
    menu_turtle.setposition(0, -120)
    menu_turtle.write("Press M for Menu", align="center", font=("Arial", 20, "normal"))
    
    menu_turtle.setposition(0, -190)
    menu_turtle.write("Press N for New Game", align="center", font=("Arial", 20, "normal"))
    
    menu_turtle.setposition(0, -250)
    menu_turtle.color("red")
    menu_turtle.write("Press ESC to Menu | Press Q to Quit", align="center", font=("Arial", 12, "normal"))

def draw_in_game_hud():
    score_display.clear()
    score_display.setposition(-590, 320)
    score_display.color("white")
    score_display.write(f"{player_a_name} (A) vs {player_b_name} (B) | Press P: Pause | Press S: Settings", 
                       font=("Arial", 12, "normal"))
    
    score_display.setposition(-590, -320)
    score_display.color("red")
    score_display.write(f"{player_a_name} HP: {max(0, int(player_a.health))}", font=("Arial", 14, "normal"))
    
    score_display.setposition(400, -320)
    score_display.color("blue")
    score_display.write(f"{player_b_name} HP: {max(0, int(player_b.health))}", font=("Arial", 14, "normal"))

def start_game():
    global show_menu, game_paused, game_over, winner, player_a, player_b, bullets
    show_menu = False
    game_paused = False
    game_over = False
    winner = None
    menu_turtle.clear()
    player_a = Player(-250, 0, player_a_name, "red")
    player_b = Player(250, 0, player_b_name, "blue")
    bullets = []

def pause_game():
    global game_paused
    game_paused = not game_paused

def go_to_settings():
    global show_settings
    show_settings = True
    menu_turtle.clear()

def back_to_menu():
    global show_menu, show_settings, game_paused
    show_menu = True
    show_settings = False
    game_paused = False
    menu_turtle.clear()
    draw_menu()

def start_rename_a():
    global rename_mode, temp_name
    rename_mode = "A"
    temp_name = ""
    menu_turtle.clear()
    menu_turtle.setposition(0, 0)
    menu_turtle.color("yellow")
    menu_turtle.write("Type new name for Player A (press ENTER):", align="center", font=("Arial", 16, "normal"))

def start_rename_b():
    global rename_mode, temp_name
    rename_mode = "B"
    temp_name = ""
    menu_turtle.clear()
    menu_turtle.setposition(0, 0)
    menu_turtle.color("yellow")
    menu_turtle.write("Type new name for Player B (press ENTER):", align="center", font=("Arial", 16, "normal"))

def on_key_type(key):
    global temp_name, rename_mode, player_a_name, player_b_name
    
    if rename_mode:
        if key == "Return":
            if temp_name.strip():
                if rename_mode == "A":
                    player_a_name = temp_name
                else:
                    player_b_name = temp_name
            rename_mode = None
            temp_name = ""
            draw_settings()
        elif key == "BackSpace":
            temp_name = temp_name[:-1]
        elif len(key) == 1:
            temp_name += key

def on_click(x, y):
    global show_menu
    if show_menu:
        start_game()

def on_right_click(x, y):
    """Handle right mouse button click for Player B shooting"""
    if not show_menu and not game_paused and not game_over and not show_settings and not rename_mode:
        shoot_b()

# Bind right-click for Player B
try:
    screen.getcanvas().bind("<Button-3>", lambda e: on_right_click(e.x, e.y))
except:
    pass  # Right-click binding not available on all platforms

def quit_game():
    global show_menu
    if show_menu:
        screen.bye()
        exit()
    else:
        # Show menu if not already showing
        show_menu_from_game()

def show_menu_from_game():
    global show_menu, game_paused, show_settings
    if not show_menu:
        show_menu = True
        game_paused = False
        show_settings = False
        menu_turtle.clear()
        draw_menu()

# Bind keys
screen.listen()

def move_a_up():
    if not show_menu and not game_paused and not show_settings and not rename_mode:
        player_a.vy = PLAYER_SPEED

def move_a_down():
    if not show_menu and not game_paused and not show_settings and not rename_mode:
        player_a.vy = -PLAYER_SPEED

def move_a_left():
    if not show_menu and not game_paused and not show_settings and not rename_mode:
        player_a.vx = -PLAYER_SPEED

def move_a_right():
    if not show_menu and not game_paused and not show_settings and not rename_mode:
        player_a.vx = PLAYER_SPEED

def stop_a_vertical():
    player_a.vy = 0

def stop_a_horizontal():
    player_a.vx = 0

def move_b_up():
    if not show_menu and not game_paused and not show_settings and not rename_mode:
        player_b.vy = PLAYER_SPEED

def move_b_down():
    if not show_menu and not game_paused and not show_settings and not rename_mode:
        player_b.vy = -PLAYER_SPEED

def move_b_left():
    if not show_menu and not game_paused and not show_settings and not rename_mode:
        player_b.vx = -PLAYER_SPEED

def move_b_right():
    if not show_menu and not game_paused and not show_settings and not rename_mode:
        player_b.vx = PLAYER_SPEED

def stop_b_vertical():
    player_b.vy = 0

def stop_b_horizontal():
    player_b.vx = 0

def shoot_a():
    global bullets, game_over, winner
    if not show_menu and not game_paused and not game_over and not show_settings and not rename_mode and player_a.shoot_cooldown <= 0:
        player_a.shoot_cooldown = 15
        # Player A shoots RIGHT
        bullet = Bullet(player_a.turtle.xcor(), player_a.turtle.ycor(), 
                       BULLET_SPEED, 0, "A", "red")
        bullets.append(bullet)

def shoot_b():
    global bullets, game_over, winner
    if not show_menu and not game_paused and not game_over and not show_settings and not rename_mode and player_b.shoot_cooldown <= 0:
        player_b.shoot_cooldown = 15
        # Player B shoots LEFT
        bullet = Bullet(player_b.turtle.xcor(), player_b.turtle.ycor(), 
                       -BULLET_SPEED, 0, "B", "blue")
        bullets.append(bullet)

def handle_pause():
    global game_paused
    if not show_menu and not show_settings and not rename_mode:
        pause_game()

def handle_settings():
    if not show_menu and not game_paused and not show_settings and not rename_mode:
        go_to_settings()
    elif show_settings:
        back_to_menu()

def handle_menu_key(key):
    if show_settings and key in ["1", "2", "3"] and not rename_mode:
        if key == "1":
            start_rename_a()
        elif key == "2":
            start_rename_b()
        elif key == "3":
            back_to_menu()

def handle_new_game():
    if game_paused or game_over:
        start_game()

def handle_menu_key_press():
    pass

# Player A controls
screen.onkeypress(move_a_up, "w")
screen.onkeypress(move_a_down, "s")
screen.onkeypress(move_a_left, "a")
screen.onkeypress(move_a_right, "d")
screen.onkeyrelease(stop_a_vertical, "w")
screen.onkeyrelease(stop_a_vertical, "s")
screen.onkeyrelease(stop_a_horizontal, "a")
screen.onkeyrelease(stop_a_horizontal, "d")
screen.onkeypress(shoot_a, "f")

# Player B controls
screen.onkeypress(move_b_up, "Up")
screen.onkeypress(move_b_down, "Down")
screen.onkeypress(move_b_left, "Left")
screen.onkeypress(move_b_right, "Right")
screen.onkeyrelease(stop_b_vertical, "Up")
screen.onkeyrelease(stop_b_vertical, "Down")
screen.onkeyrelease(stop_b_horizontal, "Left")
screen.onkeyrelease(stop_b_horizontal, "Right")
screen.onkeypress(shoot_b, "Return")

# Menu/Game controls
screen.onkeypress(handle_pause, "p")
screen.onkeypress(handle_settings, "s")
screen.onkeypress(handle_new_game, "n")
screen.onkeypress(quit_game, "q")
screen.onkeypress(show_menu_from_game, "Escape")
screen.onclick(on_click)

# Draw initial menu
draw_menu()

# Main game loop
while True:
    if show_menu:
        if show_settings:
            draw_settings()
    elif show_settings:
        draw_settings()
    elif rename_mode:
        menu_turtle.setposition(0, -50)
        menu_turtle.color("cyan")
        menu_turtle.write(f"Current input: {temp_name}", align="center", font=("Arial", 14, "normal"))
    elif game_paused:
        menu_turtle.clear()
        draw_pause_menu()
    else:
        if not game_over:
            player_a.update()
            player_b.update()
            
            for bullet in bullets[:]:
                bullet.update()
                
                if not bullet.alive:
                    bullets.remove(bullet)
                    continue
                
                # Check collision with players
                if bullet.shooter == "A":
                    bx = bullet.turtle.xcor()
                    by = bullet.turtle.ycor()
                    px = player_b.turtle.xcor()
                    py = player_b.turtle.ycor()
                    
                    if math.sqrt((bx-px)**2 + (by-py)**2) < 30:
                        player_b.health -= 10
                        bullet.turtle.hideturtle()
                        bullet.alive = False
                        
                        if player_b.health <= 0:
                            game_over = True
                            winner = "A"
                
                elif bullet.shooter == "B":
                    bx = bullet.turtle.xcor()
                    by = bullet.turtle.ycor()
                    px = player_a.turtle.xcor()
                    py = player_a.turtle.ycor()
                    
                    if math.sqrt((bx-px)**2 + (by-py)**2) < 30:
                        player_a.health -= 10
                        bullet.turtle.hideturtle()
                        bullet.alive = False
                        
                        if player_a.health <= 0:
                            game_over = True
                            winner = "B"
        
        draw_in_game_hud()
        
        if game_over:
            menu_turtle.clear()
            menu_turtle.setposition(0, 50)
            menu_turtle.color("yellow")
            menu_turtle.write(f"Player {winner} ({player_a_name if winner == 'A' else player_b_name}) Wins!", 
                            align="center", font=("Arial", 28, "bold"))
            
            menu_turtle.setposition(0, -50)
            menu_turtle.color("white")
            menu_turtle.write("Press N for New Game | Press M for Menu", align="center", font=("Arial", 16, "normal"))
    
    # Handle menu key input
    for key in ["1", "2", "3"]:
        if show_settings:
            screen.onkey(lambda k=key: handle_menu_key(k), key)
    
    # Handle text input for renaming
    if rename_mode:
        for char in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ":
            screen.onkey(lambda c=char: on_key_type(c), char)
        screen.onkey(lambda: on_key_type("Return"), "Return")
        screen.onkey(lambda: on_key_type("BackSpace"), "BackSpace")
    
    screen.update()

turtle.done()
