#!/usr/bin/env python3
"""
Simplicity in Ants — Pygame recreation
Converted from the supplied Scratch project. Some Scratch timing/clone behavior
is approximated; see README.md for controls and known differences.
"""
import math
import os
import random
import sys
import pygame

pygame.init()
try:
    pygame.mixer.init()
except pygame.error:
    pass

WIDTH, HEIGHT = 600, 350
SCALE = 2
FPS = 60
ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
screen = pygame.display.set_mode((WIDTH * SCALE, HEIGHT * SCALE))
pygame.display.set_caption("Simplicity in Ants — Pygame")
canvas = pygame.Surface((WIDTH, HEIGHT))
clock = pygame.time.Clock()
font = pygame.font.Font(None, 18)
big_font = pygame.font.Font(None, 24)

def load_image(filename):
    img = pygame.image.load(os.path.join(ASSETS, filename)).convert_alpha()
    # Costume SVGs were exported at 3x size.
    size = (max(1, round(img.get_width() / 3)), max(1, round(img.get_height() / 3)))
    return pygame.transform.smoothscale(img, size)

def load_background():
    img = pygame.image.load(os.path.join(ASSETS, "Stage_backdrop1.png")).convert()
    return pygame.transform.smoothscale(img, (WIDTH, HEIGHT))

BACKGROUND = load_background()
ANTONY_COSTUMES = [load_image("Antony_ant1.png"), load_image("Antony_ant2.png"), load_image("Antony_ant3.png")]
ENEMY_COSTUMES = [
    load_image("Antonio_ant2.png"),
    load_image("Antonio_ant3.png"),
    load_image("Antonio_ant4.png"),
    load_image("Antonio_ant5.png"),
    load_image("Antonio_ant6.png"),
]
CAVE_COSTUMES = [load_image("caves_cliffs_wave.png"), load_image("caves_cliffs_wave2.png")]

# Scratch coordinates: x=-240..240, y=-180..180.
def to_screen(x, y):
    return int(round(x + WIDTH / 2)), int(round(HEIGHT / 2 - y))

def clamp(v, low, high):
    return max(low, min(high, v))

def heading_to(x1, y1, x2, y2):
    # Scratch direction: 90=right, 0=up.
    return math.degrees(math.atan2(y2-y1, x2-x1))

def move_heading(x, y, direction, distance):
    rad = math.radians(direction)
    return x + math.cos(rad) * distance, y - math.sin(rad) * distance

def draw_sprite(surface, image, x, y, direction=90, scale=1.0):
    if scale != 1:
        image = pygame.transform.smoothscale(image, (max(1, int(image.get_width()*scale)), max(1, int(image.get_height()*scale))))
    # Ant artwork faces right; Scratch's 90 degrees is right.
    rotated = pygame.transform.rotate(image, direction - 90)
    surface.blit(rotated, rotated.get_rect(center=to_screen(x, y)))

class Ant:
    def __init__(self, x=None, y=None, clone=False):
        self.x = random.uniform(-220, 220) if x is None else x
        self.y = random.uniform(-160, 160) if y is None else y
        self.direction = random.uniform(-180, 180)
        self.costume = random.randrange(len(ENEMY_COSTUMES))
        self.clone = clone
        self.visible = True
        self.turn_timer = random.uniform(0.1, 0.8)
        self.move_timer = random.uniform(0.2, 0.8)
        self.speed = random.uniform(10, 42)
        self.age = 0

    def update(self, dt):
        if not self.visible:
            return
        self.age += dt
        self.turn_timer -= dt
        self.move_timer -= dt
        if self.turn_timer <= 0:
            self.direction += random.uniform(-180, 180)
            self.turn_timer = random.uniform(0.05, 0.8)
        if self.move_timer <= 0:
            steps = random.randint(1, 7)
            distance = random.uniform(1, 50) * steps
            self.x, self.y = move_heading(self.x, self.y, self.direction, distance)
            self.x = clamp(self.x, -232, 232)
            self.y = clamp(self.y, -172, 172)
            self.move_timer = random.uniform(0.1, 0.8)
        # Keep moving smoothly between the random Scratch-style steps.
        self.x, self.y = move_heading(self.x, self.y, self.direction, self.speed * dt)
        self.x = clamp(self.x, -232, 232)
        self.y = clamp(self.y, -172, 172)

    def draw(self, surface):
        if self.visible:
            draw_sprite(surface, ENEMY_COSTUMES[self.costume], self.x, self.y, self.direction)

class Cave:
    def __init__(self):
        self.x = random.uniform(-220, 220)
        self.y = random.uniform(-155, 155)
        self.image = random.choice(CAVE_COSTUMES)
        self.visible = True

    def draw(self, surface):
        if self.visible:
            draw_sprite(surface, self.image, self.x, self.y, 90, 0.55)

def reset_game():
    global player_x, player_y, player_direction, movement_x, movement_y
    global running_game, trails, ants, caves, speed_setting, last_line, cave_timer
    global clear_wave_x, clear_wave_active, enemy_spawned, message_timer
    player_x = player_y = movement_x = movement_y = 0.0
    player_direction = 90.0
    running_game = False
    trails = []
    ants = []
    caves = []
    speed_setting = 3
    last_line = 0
    cave_timer = random.uniform(8, 18)
    clear_wave_x = 50.0
    clear_wave_active = False
    enemy_spawned = False
    message_timer = 2.0

reset_game()
elapsed = 0.0
running = True

def spawn_more_ants():
    global enemy_spawned
    if not enemy_spawned:
        ants.extend(Ant(clone=(i > 0)) for i in range(4))
        enemy_spawned = True


def make_line():
    global movement_x, movement_y, last_line

    # Use Antony's current position as the start of the path.
    movement_x, movement_y = player_x, player_y

    # Choose a new point for the path to travel toward.
    angle = random.uniform(-180, 180)
    distance = 99

    next_x, next_y = move_heading(
        movement_x, movement_y, angle, distance
    )

    # Keep the endpoint inside the stage.
    next_x = clamp(next_x, -220, 220)
    next_y = clamp(next_y, -160, 160)

    # Draw the path segment that Antony will follow.
    color = (
        (0, 0, 0)
        if random.randint(1, 2) == 1
        else (255, 51, 51)
    )

    trails.append((
        to_screen(movement_x, movement_y),
        to_screen(next_x, next_y),
        color,
        2
    ))

    # The next waypoint is also the Movement target.
    movement_x, movement_y = next_x, next_y
    last_line = elapsed


while running:
    dt = min(clock.tick(FPS) / 1000.0, 0.05)
    elapsed += dt

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            elif event.key == pygame.K_SPACE:
                if not running_game:
                    running_game = True
                    message_timer = 0
                # A space press starts the main follower/line behavior.
            elif event.key == pygame.K_s:
                speed_setting -= 1
                if speed_setting <= 0:
                    speed_setting = 3
            elif event.key == pygame.K_e:
                clear_wave_active = True
                clear_wave_x = 50.0
                message_timer = 0
            elif event.key == pygame.K_r:
                reset_game()
                elapsed = 0.0



        # Antony follows the next point along the drawn path.
        dx = movement_x - player_x
        dy = movement_y - player_y
        distance = math.hypot(dx, dy)

        if distance > 2:
            player_direction = math.degrees(math.atan2(-dy, dx))
            step = min(distance, 60 * dt)
            player_x += (dx / distance) * step
            player_y += (dy / distance) * step
        else:
            # Antony reached the waypoint: draw the next segment.
            make_line()

        # Lines are created when Antony reaches a waypoint.

        # Delayed cave/obstacle spawns.
        cave_timer -= dt
        if cave_timer <= 0:
            caves.append(Cave())
            cave_timer = random.uniform(8, 20)

        for ant in ants:
            ant.update(dt)


        # Clear Wave moves from right to left and removes ants it touches.
        if clear_wave_active:
            clear_wave_x -= 15 * (dt * 30)
            wave_x_px, _ = to_screen(clear_wave_x, 0)
            for ant in ants:
                if ant.visible and abs(ant.x - clear_wave_x) < 12:
                    ant.visible = False
            if clear_wave_x <= -240:
                clear_wave_active = False

    # Draw scene in Scratch's 480x360 logical resolution.
    canvas.blit(BACKGROUND, (0, 0))
    for start, end, color, thickness in trails:
        pygame.draw.line(canvas, color, start, end, thickness)
    for cave in caves:
        cave.draw(canvas)
    for ant in ants:
        ant.draw(canvas)

    # Player is hidden until Space is pressed, matching the start prompt.
    if running_game:
        costume = ANTONY_COSTUMES[0]
        draw_sprite(canvas, costume, player_x, player_y, player_direction, 1.0)
    else:
        draw_sprite(canvas, ANTONY_COSTUMES[0], 0, 0, 90, 1.0)
        prompt = big_font.render("Press Space to Start", True, (255, 255, 255))
        shadow = big_font.render("Press Space to Start", True, (30, 30, 30))
        px, py = to_screen(0, 28)
        canvas.blit(shadow, (px - prompt.get_width()//2 + 1, py - 1))
        canvas.blit(prompt, (px - prompt.get_width()//2, py - 2))

    if clear_wave_active:
        # A thin visible sweep represents the original tall wave costume.
        wx, _ = to_screen(clear_wave_x, 0)
        pygame.draw.line(canvas, (80, 40, 20), (wx, 0), (wx, HEIGHT), 3)

    # Status/control hint.
    hint = font.render("move cursor to move the ant", True, (20, 50, 20))
    canvas.blit(hint, (5, HEIGHT - 15))
    screen.blit(pygame.transform.scale(canvas, screen.get_size()), (0, 0))
    pygame.display.flip()

pygame.quit()
sys.exit()
