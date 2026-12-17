#-------------------- PART 1 OF 5 -----------------------------------------------------

import pygame
import random
import math
import os
import sys
import json
from array import array

# ==========================================================
# HO, HO, HOP! - CHRISTMAS EDITION
# ==========================================================

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()

WIDTH, HEIGHT = 900, 650
FPS = 60
GROUND = 75

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Ho, Ho, Hop!")
clock = pygame.time.Clock()

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MUSIC_FILE = os.path.join(BASE_DIR, "christmas_song.mp3")
SAVE_FILE = os.path.join(BASE_DIR, "santa_highscore.json")

# ==========================================================
# COLORS
# ==========================================================

WHITE = (255, 255, 255)
RED = (220, 25, 45)
DARK_RED = (120, 10, 25)
GOLD = (255, 205, 65)
GREEN = (20, 125, 70)
BLACK = (15, 15, 20)
CREAM = (255, 245, 220)
ICE_BLUE = (150, 220, 255)
NAVY = (5, 15, 40)

# ==========================================================
# FONTS
# ==========================================================

def font(size, bold=True):
    return pygame.font.SysFont("georgia", size, bold=bold)


title_font = font(48)
subtitle_font = font(28)
main_font = font(22)
small_font = font(16)


def draw_text(text, fnt, color, center):
    image = fnt.render(str(text), True, color)
    screen.blit(image, image.get_rect(center=center))


# ==========================================================
# GAME STATES
# ==========================================================

MENU = "menu"
PLAYING = "playing"
PAUSED = "paused"
SETTINGS = "settings"
INSTRUCTIONS = "instructions"
GAME_OVER = "game_over"

state = MENU

# ==========================================================
# AUDIO
# ==========================================================

try:
    if not pygame.mixer.get_init():
        pygame.mixer.init(44100, -16, 2, 512)
except pygame.error:
    pass

music_available = False
muted = False
music_volume = 0.35
dragging_volume = False

# Load background music

if pygame.mixer.get_init() and os.path.exists(MUSIC_FILE):
    try:
        pygame.mixer.music.load(MUSIC_FILE)
        pygame.mixer.music.set_volume(music_volume)
        music_available = True
    except pygame.error as error:
        print("Music error:", error)


# ==========================================================
# SYNTHESIZED HO HO HO SOUND
# ==========================================================

def create_laugh():

    if not pygame.mixer.get_init():
        return None

    sample_rate = pygame.mixer.get_init()[0]
    samples = array("h")

    syllables = [
        (0.24, 145),
        (0.24, 125),
        (0.32, 105)
    ]

    for duration, pitch in syllables:

        total = int(sample_rate * duration)

        for i in range(total):

            t = i / sample_rate
            progress = i / total

            envelope = min(1, progress * 15)
            envelope *= min(1, (1 - progress) * 9)

            frequency = pitch - progress * 25

            wave = (
                math.sin(2 * math.pi * frequency * t) * 0.55
                + math.sin(2 * math.pi * frequency * 2 * t) * 0.25
                + math.sin(2 * math.pi * frequency * 3 * t) * 0.12
            )

            vibrato = 1 + 0.025 * math.sin(2 * math.pi * 5 * t)

            value = int(
                18000 * envelope * wave * vibrato
            )

            value = max(-32767, min(32767, value))

            samples.append(value)
            samples.append(value)

        for _ in range(int(sample_rate * 0.08)):
            samples.append(0)
            samples.append(0)

    try:
        return pygame.mixer.Sound(buffer=samples.tobytes())
    except pygame.error:
        return None


laugh_sound = create_laugh()


def santa_laugh():
    if laugh_sound:
        laugh_sound.play()


def start_music():

    if music_available and not muted:
        pygame.mixer.music.set_volume(music_volume)
        pygame.mixer.music.play(-1)


def toggle_mute():

    global muted

    muted = not muted

    if not music_available:
        return

    if muted:
        pygame.mixer.music.pause()
    else:
        pygame.mixer.music.unpause()
        pygame.mixer.music.set_volume(music_volume)


def change_volume(value):

    global music_volume

    music_volume = max(0.0, min(1.0, value))

    if music_available and not muted:
        pygame.mixer.music.set_volume(music_volume)


# ==========================================================
# HIGH SCORE
# ==========================================================

def load_highscore():

    try:
        with open(SAVE_FILE, "r") as file:
            return max(0, int(json.load(file).get("high_score", 0)))
    except (OSError, ValueError, TypeError):
        return 0


def save_highscore(value):

    try:
        with open(SAVE_FILE, "w") as file:
            json.dump({"high_score": value}, file)
    except OSError:
        pass


high_score = load_highscore()

# ==========================================================
# GAME VARIABLES
# ==========================================================

score = 0
new_record = False

player = pygame.Rect(130, 270, 80, 48)

velocity = 0

GRAVITY = 0.43
FLAP = -7.8

PIPE_WIDTH = 78
PIPE_GAP = 225
PIPE_SPEED = 3.8

pipes = []
particles = []

last_pipe = 0
SPAWN_DELAY = 1650

ground_scroll = 0
background_scroll = 0

menu_selection = 0

# ==========================================================
# BACKGROUND ELEMENTS
# ==========================================================

snowflakes = [
    [
        random.randint(0, WIDTH),
        random.randint(0, HEIGHT),
        random.uniform(1, 3),
        random.random() * 6.28
    ]
    for _ in range(120)
]

stars = [
    (
        random.randint(0, WIDTH),
        random.randint(10, 380),
        random.randint(1, 3)
    )
    for _ in range(80)
]


# ==========================================================
# SNOW ANIMATION
# ==========================================================

def update_snow():

    for flake in snowflakes:

        flake[1] += flake[2]
        flake[0] += math.sin(flake[1] * 0.02 + flake[3]) * 0.5

        if flake[1] > HEIGHT - GROUND:
            flake[1] = -5
            flake[0] = random.randint(0, WIDTH)


def draw_snow():

    for x, y, speed, phase in snowflakes:

        pygame.draw.circle(
            screen,
            WHITE,
            (int(x), int(y)),
            max(1, int(speed))
        )


# ==========================================================
# CHRISTMAS VILLAGE MAP
# ==========================================================

def draw_tree(x, y, scale=1):

    pygame.draw.rect(
        screen,
        (100, 60, 35),
        (x - 5, y - 15, 10, 18)
    )

    for i in range(3):

        top = y - int(100 * scale) + int(i * 28 * scale)
        half = int((23 + i * 12) * scale)

        pygame.draw.polygon(
            screen,
            (10, 85 + i * 12, 50),
            [
                (x, top),
                (x - half, top + int(55 * scale)),
                (x + half, top + int(55 * scale))
            ]
        )

        pygame.draw.line(
            screen,
            WHITE,
            (x - half + 3, top + int(52 * scale)),
            (x + half - 3, top + int(52 * scale)),
            3
        )

    pygame.draw.circle(
        screen,
        GOLD,
        (x, y - int(105 * scale)),
        max(3, int(5 * scale))
    )


def draw_house(x, y, color):

    pygame.draw.rect(
        screen,
        color,
        (x, y - 65, 90, 65)
    )

    pygame.draw.polygon(
        screen,
        WHITE,
        [
            (x - 10, y - 62),
            (x + 45, y - 112),
            (x + 100, y - 62)
        ]
    )

    pygame.draw.rect(
        screen,
        (90, 50, 30),
        (x + 35, y - 38, 20, 38)
    )

    for wx in (x + 10, x + 65):

        pygame.draw.rect(
            screen,
            GOLD,
            (wx, y - 48, 15, 17)
        )


def draw_village():

    screen.fill((7, 23, 55))

    for y in range(0, HEIGHT - GROUND, 5):

        t = y / HEIGHT

        color = (
            int(7 + 10 * t),
            int(23 + 35 * t),
            int(55 + 60 * t)
        )

        pygame.draw.rect(
            screen,
            color,
            (0, y, WIDTH, 5)
        )

    # Moon
    pygame.draw.circle(screen, CREAM, (755, 90), 35)
    pygame.draw.circle(screen, (10, 30, 65), (770, 75), 30)

    # Stars
    for x, y, radius in stars:
        pygame.draw.circle(screen, WHITE, (x, y), radius)

    # Mountains
    pygame.draw.polygon(
        screen,
        (25, 50, 90),
        [
            (0, 420),
            (140, 220),
            (290, 420),
            (440, 250),
            (610, 420),
            (760, 230),
            (900, 420),
            (900, 570),
            (0, 570)
        ]
    )

    # Village ground
    pygame.draw.rect(
        screen,
        (180, 215, 240),
        (0, 500, WIDTH, 75)
    )

    offset = int(background_scroll % 1100)

    # Houses
    colors = [
        (150, 45, 55),
        (55, 100, 145),
        (130, 90, 50),
        (105, 65, 125)
    ]

    for i in range(8):

        x = i * 180 - offset % 180

        if i % 2 == 0:
            draw_house(x, 535, colors[i % 4])

    # Trees
    for i in range(13):

        x = (i * 100 - offset) % 1100

        draw_tree(
            int(x),
            560,
            0.8 + (i % 3) * 0.15
        )


#-------------------- PART 2 OF 5 --------------------------------------------------------------------------------

# ==========================================================
# FROZEN ICE LAKE MAP
# ==========================================================

def draw_ice_tree(x, y, scale=1):

    pygame.draw.rect(
        screen,
        (75, 65, 55),
        (x - 5, y - 15, 10, 18)
    )

    for i in range(3):

        top = y - int(100 * scale) + int(i * 27 * scale)
        half = int((25 + i * 12) * scale)

        pygame.draw.polygon(
            screen,
            (5, 65 + i * 12, 90),
            [
                (x, top),
                (x - half, top + int(55 * scale)),
                (x + half, top + int(55 * scale))
            ]
        )

        pygame.draw.line(
            screen,
            ICE_BLUE,
            (x - half + 4, top + int(52 * scale)),
            (x + half - 4, top + int(52 * scale)),
            3
        )


def draw_ice_map():

    screen.fill((10, 40, 85))

    for y in range(0, HEIGHT - GROUND, 5):

        t = y / HEIGHT

        color = (
            int(10 + 45 * t),
            int(40 + 90 * t),
            int(85 + 110 * t)
        )

        pygame.draw.rect(
            screen,
            color,
            (0, y, WIDTH, 5)
        )

    # Stars
    for x, y, radius in stars:
        pygame.draw.circle(
            screen,
            (220, 245, 255),
            (x, y),
            radius
        )

    # Mountains
    pygame.draw.polygon(
        screen,
        (105, 170, 215),
        [
            (0, 410),
            (150, 180),
            (300, 410),
            (470, 160),
            (650, 410),
            (790, 200),
            (900, 410),
            (900, 570),
            (0, 570)
        ]
    )

    for x, y in [(150, 180), (470, 160), (790, 200)]:

        pygame.draw.polygon(
            screen,
            WHITE,
            [
                (x, y),
                (x - 35, y + 65),
                (x, y + 45),
                (x + 35, y + 65)
            ]
        )

    # Frozen lake
    pygame.draw.rect(
        screen,
        (115, 200, 240),
        (0, 440, WIDTH, 135)
    )

    pygame.draw.rect(
        screen,
        (220, 245, 255),
        (0, 452, WIDTH, 10)
    )

    # Ice reflections
    for i in range(14):

        x = (i * 100 - int(background_scroll * 0.7)) % WIDTH
        y = 480 + (i % 4) * 20

        pygame.draw.line(
            screen,
            WHITE,
            (x, y),
            (x + 45, y - 3),
            3
        )

    offset = int(background_scroll * 0.7 % 1200)

    for i in range(13):

        x = i * 105 - offset

        for shift in (-1200, 0, 1200):

            tx = x + shift

            if -80 < tx < WIDTH + 80:

                draw_ice_tree(
                    tx,
                    555,
                    0.8 + (i % 3) * 0.15
                )


# ==========================================================
# FIXED MAP SELECTOR
# ==========================================================

def draw_background():

    # Village until score 9
    # Ice Lake permanently starts at score 10

    if score >= 10:
        draw_ice_map()
    else:
        draw_village()

    draw_snow()


# ==========================================================
# REINDEER
# ==========================================================

def draw_reindeer(x, y, scale=1, lead=False):

    ticks = pygame.time.get_ticks()

    body = (145, 85, 45)

    # Body
    pygame.draw.ellipse(
        screen,
        body,
        (
            int(x),
            int(y),
            int(36 * scale),
            int(19 * scale)
        )
    )

    # Neck
    pygame.draw.ellipse(
        screen,
        (165, 105, 60),
        (
            int(x + 22 * scale),
            int(y - 8 * scale),
            int(13 * scale),
            int(20 * scale)
        )
    )

    # Head
    hx = int(x + 33 * scale)
    hy = int(y - 8 * scale)

    pygame.draw.circle(
        screen,
        (170, 110, 60),
        (hx, hy),
        max(3, int(9 * scale))
    )

    # Eyes
    pygame.draw.circle(
        screen,
        BLACK,
        (int(hx + 3 * scale), hy - 2),
        2
    )

    # Nose
    nose_color = RED if lead else (55, 30, 20)

    pygame.draw.circle(
        screen,
        nose_color,
        (int(hx + 8 * scale), hy),
        max(2, int(4 * scale))
    )

    # Antlers
    ax = int(hx - 2 * scale)
    ay = int(hy - 7 * scale)

    antler = (225, 205, 165)

    pygame.draw.line(
        screen,
        antler,
        (ax, ay),
        (int(ax - 6 * scale), int(ay - 14 * scale)),
        2
    )

    pygame.draw.line(
        screen,
        antler,
        (int(ax - 6 * scale), int(ay - 14 * scale)),
        (int(ax - 12 * scale), int(ay - 15 * scale)),
        2
    )

    pygame.draw.line(
        screen,
        antler,
        (int(ax - 6 * scale), int(ay - 14 * scale)),
        (int(ax - 5 * scale), int(ay - 20 * scale)),
        2
    )

    # Legs
    movement = math.sin(ticks * 0.018) * 4 * scale

    for leg_x in (x + 8 * scale, x + 27 * scale):

        pygame.draw.line(
            screen,
            (85, 50, 30),
            (int(leg_x), int(y + 12 * scale)),
            (int(leg_x + movement), int(y + 25 * scale)),
            3
        )

    # Bell
    pygame.draw.circle(
        screen,
        GOLD,
        (int(x + 15 * scale), int(y + 13 * scale)),
        3
    )


# ==========================================================
# SANTA AND SLEIGH
# ==========================================================

def draw_santa():

    x = player.x
    y = player.y

    bob = math.sin(pygame.time.get_ticks() * 0.007) * 2
    y += bob

    # One reindeer harness
    reindeer_x = x + 105
    reindeer_y = y + 10

    pygame.draw.line(
        screen,
        GOLD,
        (x + 60, y + 23),
        (reindeer_x, reindeer_y + 5),
        3
    )

    # Only one reindeer (Rudolph with the red nose)
    draw_reindeer(
        reindeer_x,
        reindeer_y,
        0.95,
        lead=True
    )

    # Sleigh runners
    pygame.draw.arc(
        screen,
        GOLD,
        (x - 5, y + 27, 95, 35),
        0,
        math.pi,
        4
    )

    # Sleigh
    pygame.draw.ellipse(
        screen,
        DARK_RED,
        (x - 5, y + 15, 92, 34)
    )

    pygame.draw.ellipse(
        screen,
        RED,
        (x - 5, y + 10, 92, 30)
    )

    pygame.draw.line(
        screen,
        GOLD,
        (x + 5, y + 34),
        (x + 75, y + 34),
        3
    )

    # Gifts
    pygame.draw.rect(screen, GREEN, (x + 5, y + 4, 16, 16))
    pygame.draw.rect(screen, GOLD, (x + 11, y + 4, 4, 16))

    pygame.draw.rect(screen, (30, 105, 190), (x + 65, y + 5, 15, 15))

    # Santa body
    pygame.draw.ellipse(
        screen,
        RED,
        (x + 21, y - 4, 37, 37)
    )

    # Face
    pygame.draw.circle(
        screen,
        (255, 205, 170),
        (x + 40, int(y - 13)),
        14
    )

    # Beard
    pygame.draw.circle(
        screen,
        WHITE,
        (x + 40, int(y - 3)),
        12
    )

    pygame.draw.polygon(
        screen,
        WHITE,
        [
            (x + 29, y - 8),
            (x + 52, y - 8),
            (x + 40, y + 15)
        ]
    )

    # Eyes
    pygame.draw.circle(screen, BLACK, (x + 36, int(y - 16)), 2)
    pygame.draw.circle(screen, BLACK, (x + 45, int(y - 16)), 2)

    # Hat
    pygame.draw.polygon(
        screen,
        RED,
        [
            (x + 24, y - 23),
            (x + 55, y - 23),
            (x + 48, y - 43)
        ]
    )

    pygame.draw.rect(
        screen,
        WHITE,
        (x + 24, y - 25, 31, 7),
        border_radius=3
    )

    pygame.draw.circle(screen, WHITE, (x + 49, int(y - 43)), 5)


# ==========================================================
# COLLISION BOXES
# ==========================================================

def get_hitboxes():

    x = player.x
    y = player.y

    boxes = [

        # Santa
        pygame.Rect(x + 20, y - 36, 43, 80),

        # Sleigh
        pygame.Rect(x - 5, y + 12, 92, 43)
    ]

    # One reindeer collision box, including its antler area
    reindeer_x = x + 105
    reindeer_y = y + 10

    boxes.append(
        pygame.Rect(
            reindeer_x - 3,
            int(reindeer_y - 23),
            55,
            56
        )
    )

    return boxes


# ==========================================================
# PIPES
# ==========================================================

def create_pipe():

    gap_y = random.randint(185, HEIGHT - GROUND - 170)

    pipes.append({
        "x": WIDTH + 30,
        "gap_y": gap_y,
        "scored": False
    })


def draw_pipe(rect, top):

    if rect.height <= 0:
        return

    pygame.draw.rect(screen, RED, rect)

    old_clip = screen.get_clip()
    screen.set_clip(rect)

    for sy in range(rect.y - 80, rect.bottom + 80, 30):

        pygame.draw.line(
            screen,
            WHITE,
            (rect.x, sy),
            (rect.right, sy + 25),
            8
        )

    screen.set_clip(old_clip)

    pygame.draw.rect(screen, GOLD, rect, 3)

    cap_y = rect.bottom - 23 if top else rect.y

    cap = pygame.Rect(
        rect.x - 5,
        cap_y,
        rect.width + 10,
        23
    )

    pygame.draw.rect(
        screen,
        DARK_RED,
        cap,
        border_radius=5
    )

    pygame.draw.rect(
        screen,
        GOLD,
        cap,
        3,
        border_radius=5
    )


def draw_pipes():

    for pipe in pipes:

        x = int(pipe["x"])
        gap = pipe["gap_y"]

        top = pygame.Rect(
            x,
            0,
            PIPE_WIDTH,
            gap - PIPE_GAP // 2
        )

        bottom_y = gap + PIPE_GAP // 2

        bottom = pygame.Rect(
            x,
            bottom_y,
            PIPE_WIDTH,
            HEIGHT - GROUND - bottom_y
        )

        draw_pipe(top, True)
        draw_pipe(bottom, False)


#-------------------- PART 3 OF 5 ---------------------------------------------------------------------------------------

# ==========================================================
# PARTICLES
# ==========================================================

def create_particles():

    for _ in range(5):

        particles.append({
            "x": player.left,
            "y": player.centery + random.randint(-8, 8),
            "speed": random.uniform(-1.5, 1.5),
            "life": 255
        })


def update_particles():

    for p in particles[:]:

        p["x"] -= PIPE_SPEED
        p["y"] += p["speed"]
        p["life"] -= 9

        if p["life"] <= 0:
            particles.remove(p)


def draw_particles():

    for p in particles:

        color = GOLD if score < 10 else ICE_BLUE

        pygame.draw.circle(
            screen,
            color,
            (int(p["x"]), int(p["y"])),
            3
        )


# ==========================================================
# GROUND
# ==========================================================

def draw_ground():

    y = HEIGHT - GROUND

    pygame.draw.rect(
        screen,
        WHITE,
        (0, y, WIDTH, GROUND)
    )

    pygame.draw.rect(
        screen,
        (155, 195, 225),
        (0, y, WIDTH, 8)
    )

    offset = int(ground_scroll % 40)

    for x in range(-40, WIDTH + 40, 40):

        pygame.draw.polygon(
            screen,
            RED,
            [
                (x - offset, y + 12),
                (x + 15 - offset, y + 12),
                (x + 5 - offset, y + 28),
                (x - 10 - offset, y + 28)
            ]
        )


# ==========================================================
# HUD
# ==========================================================

def draw_hud():

    pygame.draw.rect(
        screen,
        NAVY,
        (18, 20, 160, 44),
        border_radius=10
    )

    pygame.draw.rect(
        screen,
        GOLD,
        (18, 20, 160, 44),
        2,
        border_radius=10
    )

    draw_text(
        f"SCORE: {score}",
        main_font,
        WHITE,
        (98, 42)
    )

    pygame.draw.rect(
        screen,
        NAVY,
        (WIDTH - 188, 20, 170, 44),
        border_radius=10
    )

    pygame.draw.rect(
        screen,
        GOLD,
        (WIDTH - 188, 20, 170, 44),
        2,
        border_radius=10
    )

    draw_text(
        f"BEST: {high_score}",
        main_font,
        GOLD,
        (WIDTH - 103, 42)
    )

    draw_text(
        "FROZEN ICE LAKE" if score >= 10 else "CHRISTMAS VILLAGE",
        small_font,
        ICE_BLUE if score >= 10 else CREAM,
        (WIDTH // 2, 42)
    )


# ==========================================================
# PAUSE ICON
# ==========================================================

def draw_pause_icon():

    rect = pygame.Rect(WIDTH - 65, 78, 45, 42)

    pygame.draw.rect(
        screen,
        NAVY,
        rect,
        border_radius=10
    )

    pygame.draw.rect(
        screen,
        GOLD,
        rect,
        2,
        border_radius=10
    )

    pygame.draw.rect(
        screen,
        WHITE,
        (WIDTH - 52, 88, 5, 22)
    )

    pygame.draw.rect(
        screen,
        WHITE,
        (WIDTH - 40, 88, 5, 22)
    )

    return rect


# ==========================================================
# LIGHTS
# ==========================================================

def draw_lights():

    for i in range(20):

        x = i * 48

        y = 18 + int(
            math.sin(pygame.time.get_ticks() * 0.003 + i) * 4
        )

        color = [
            RED,
            GOLD,
            GREEN,
            ICE_BLUE,
            (230, 120, 255)
        ][i % 5]

        pygame.draw.circle(
            screen,
            color,
            (x, y + 7),
            6
        )


# ==========================================================
# BUTTON
# ==========================================================

def button(label, y, selected=False):

    rect = pygame.Rect(
        WIDTH // 2 - 140,
        y,
        280,
        58
    )

    color = RED if selected else NAVY

    pygame.draw.rect(
        screen,
        color,
        rect,
        border_radius=12
    )

    pygame.draw.rect(
        screen,
        GOLD,
        rect,
        3,
        border_radius=12
    )

    draw_text(label, main_font, WHITE, rect.center)

    return rect


# ==========================================================
# MENU
# ==========================================================

def draw_menu():

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 120))
    screen.blit(overlay, (0, 0))

    draw_text(
        "HO, HO, HOP!",
        title_font,
        CREAM,
        (WIDTH // 2, 135)
    )

    draw_text(
        "CHRISTMAS EDITION",
        subtitle_font,
        GOLD,
        (WIDTH // 2, 190)
    )

    draw_text(
        f"High Score: {high_score}",
        main_font,
        WHITE,
        (WIDTH // 2, 235)
    )

    rects = []

    for i, label in enumerate([
        "PLAY",
        "INSTRUCTIONS",
        "QUIT"
    ]):

        rects.append(
            button(
                label,
                290 + i * 76,
                i == menu_selection
            )
        )

    draw_text(
        "UP/DOWN SELECT | ENTER CONFIRM | M MUSIC",
        small_font,
        WHITE,
        (WIDTH // 2, 550)
    )

    return rects


# ==========================================================
# INSTRUCTIONS
# ==========================================================

def draw_instructions():

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 205))
    screen.blit(overlay, (0, 0))

    draw_text(
        "HOW TO PLAY",
        title_font,
        GOLD,
        (WIDTH // 2, 140)
    )

    lines = [
        "SPACE / UP / W / CLICK - Fly",
        "Avoid the Christmas pipes.",
        "Earn one point for every pipe passed.",
        "Reach SCORE 10 to unlock Frozen Ice Lake!",
        "P - Pause the game",
        "M - Toggle background music",
        "ESC - Quit"
    ]

    for i, line in enumerate(lines):

        draw_text(
            line,
            small_font,
            WHITE,
            (WIDTH // 2, 220 + i * 42)
        )

    return button("BACK TO MENU", 525, True)


# ==========================================================
# PAUSE MENU
# ==========================================================

def draw_pause_menu():

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 205))
    screen.blit(overlay, (0, 0))

    draw_text(
        "GAME PAUSED",
        title_font,
        GOLD,
        (WIDTH // 2, 175)
    )

    rects = []

    for i, label in enumerate([
        "RESUME",
        "SETTINGS",
        "QUIT"
    ]):

        rects.append(
            button(
                label,
                260 + i * 80,
                True
            )
        )

    draw_text(
        "PRESS P TO RESUME",
        small_font,
        WHITE,
        (WIDTH // 2, 525)
    )

    return rects


#-------------------- PART 4 OF 5 --------------------------------------------------------------------------------------

# ==========================================================
# SETTINGS
# ==========================================================

def draw_settings():

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 210))
    screen.blit(overlay, (0, 0))

    draw_text(
        "SETTINGS",
        title_font,
        GOLD,
        (WIDTH // 2, 165)
    )

    mute_rect = button(
        "UNMUTE" if muted else "MUTE",
        245,
        True
    )

    draw_text(
        f"MUSIC VOLUME: {int(music_volume * 100)}%",
        main_font,
        WHITE,
        (WIDTH // 2, 365)
    )

    slider = pygame.Rect(
        WIDTH // 2 - 140,
        410,
        280,
        12
    )

    pygame.draw.rect(
        screen,
        (100, 120, 145),
        slider,
        border_radius=8
    )

    fill_width = int(music_volume * slider.width)

    pygame.draw.rect(
        screen,
        GOLD,
        (slider.x, slider.y, fill_width, slider.height),
        border_radius=8
    )

    knob_x = slider.x + fill_width

    pygame.draw.circle(
        screen,
        WHITE,
        (knob_x, slider.centery),
        13
    )

    pygame.draw.circle(
        screen,
        GOLD,
        (knob_x, slider.centery),
        13,
        3
    )

    back_rect = button(
        "BACK",
        490,
        True
    )

    return mute_rect, back_rect, slider


# ==========================================================
# GAME OVER
# ==========================================================

def draw_game_over():

    overlay = pygame.Surface(
        (WIDTH, HEIGHT),
        pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 200))
    screen.blit(overlay, (0, 0))

    draw_text(
        "GAME OVER",
        title_font,
        RED,
        (WIDTH // 2, 180)
    )

    draw_text(
        f"Your Score: {score}",
        main_font,
        WHITE,
        (WIDTH // 2, 250)
    )

    draw_text(
        f"High Score: {high_score}",
        main_font,
        GOLD,
        (WIDTH // 2, 295)
    )

    if new_record:

        draw_text(
            "NEW HIGH SCORE!",
            subtitle_font,
            GREEN,
            (WIDTH // 2, 345)
        )

    retry_rect = button("RETRY", 405, True)
    menu_rect = button("MAIN MENU", 480, True)

    return retry_rect, menu_rect


# ==========================================================
# RESET GAME
# ==========================================================

def reset_game():

    global score, velocity, state
    global last_pipe, new_record
    global ground_scroll, background_scroll
    global PIPE_SPEED

    score = 0
    velocity = 0

    player.x = 130
    player.y = 270

    pipes.clear()
    particles.clear()

    ground_scroll = 0
    background_scroll = 0

    PIPE_SPEED = 3.8

    last_pipe = pygame.time.get_ticks()

    new_record = False

    state = PLAYING


# ==========================================================
# GAME OVER
# ==========================================================

def end_game():

    global state

    state = GAME_OVER


# ==========================================================
# FLAP
# ==========================================================

def flap():

    global velocity

    velocity = FLAP
    create_particles()


# ==========================================================
# GAME UPDATE
# ==========================================================

def update_game():

    global score, high_score, new_record
    global velocity, last_pipe
    global ground_scroll, background_scroll
    global PIPE_SPEED

    ticks = pygame.time.get_ticks()

    PIPE_SPEED = 3.8 + min(score * 0.055, 2.0)

    ground_scroll += PIPE_SPEED
    background_scroll += PIPE_SPEED * 0.45

    # Santa physics
    velocity = min(10, velocity + GRAVITY)
    player.y += velocity

    # Spawn pipes
    if ticks - last_pipe >= SPAWN_DELAY:

        create_pipe()
        last_pipe = ticks

    # Collision boxes
    hitboxes = get_hitboxes()

    # Pipe movement
    for pipe in pipes[:]:

        pipe["x"] -= PIPE_SPEED

        x = int(pipe["x"])
        gap = pipe["gap_y"]

        top = pygame.Rect(
            x,
            0,
            PIPE_WIDTH,
            gap - PIPE_GAP // 2
        )

        bottom_y = gap + PIPE_GAP // 2

        bottom = pygame.Rect(
            x,
            bottom_y,
            PIPE_WIDTH,
            HEIGHT - GROUND - bottom_y
        )

        # Check every hitbox
        for hitbox in hitboxes:

            if hitbox.colliderect(top) or hitbox.colliderect(bottom):

                end_game()
                return

        # Scoring
        if (
            not pipe["scored"]
            and pipe["x"] + PIPE_WIDTH < player.left
        ):

            pipe["scored"] = True
            score += 1

            if score > high_score:

                high_score = score
                new_record = True
                save_highscore(high_score)

        if pipe["x"] < -PIPE_WIDTH:
            pipes.remove(pipe)

    # Ceiling
    if player.top < 0:

        player.top = 0
        velocity = 0

    # Ground
    if player.bottom >= HEIGHT - GROUND:

        end_game()

    update_particles()


#-------------------- PART 5 OF 5 --------------------------------------------------------------------------------------

# ==========================================================
# MAIN PROGRAM
# ==========================================================

running = True

# Start music immediately
start_music()

while running:

    dt = clock.tick(FPS)

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        # --------------------------------------------------
        # KEYBOARD
        # --------------------------------------------------

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:

                if state == SETTINGS:
                    state = PAUSED
                elif state == PAUSED:
                    state = PLAYING
                else:
                    running = False

            elif event.key == pygame.K_m:

                toggle_mute()

            elif event.key == pygame.K_p:

                if state == PLAYING:
                    state = PAUSED

                elif state == PAUSED:
                    state = PLAYING

                elif state == SETTINGS:
                    state = PAUSED

            elif state == MENU:

                if event.key in (pygame.K_UP, pygame.K_w):

                    menu_selection = (menu_selection - 1) % 3

                elif event.key in (pygame.K_DOWN, pygame.K_s):

                    menu_selection = (menu_selection + 1) % 3

                elif event.key == pygame.K_RETURN:

                    if menu_selection == 0:

                        reset_game()
                        santa_laugh()

                    elif menu_selection == 1:

                        state = INSTRUCTIONS

                    elif menu_selection == 2:

                        running = False

            elif state == INSTRUCTIONS:

                if event.key in (
                    pygame.K_RETURN,
                    pygame.K_SPACE,
                    pygame.K_BACKSPACE
                ):

                    state = MENU

            elif state == PLAYING:

                if event.key in (
                    pygame.K_SPACE,
                    pygame.K_UP,
                    pygame.K_w
                ):

                    flap()

            elif state == GAME_OVER:

                if event.key == pygame.K_r:

                    reset_game()

                elif event.key == pygame.K_n:

                    state = MENU

        # --------------------------------------------------
        # MOUSE DOWN
        # --------------------------------------------------

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:

                if state == MENU:

                    rects = [
                        pygame.Rect(
                            WIDTH // 2 - 140,
                            290 + i * 76,
                            280,
                            58
                        )
                        for i in range(3)
                    ]

                    for i, rect in enumerate(rects):

                        if rect.collidepoint(event.pos):

                            menu_selection = i

                            if i == 0:

                                reset_game()
                                santa_laugh()

                            elif i == 1:

                                state = INSTRUCTIONS

                            elif i == 2:

                                running = False

                elif state == INSTRUCTIONS:

                    back_rect = pygame.Rect(
                        WIDTH // 2 - 140,
                        525,
                        280,
                        58
                    )

                    if back_rect.collidepoint(event.pos):
                        state = MENU

                elif state == PLAYING:

                    pause_rect = pygame.Rect(
                        WIDTH - 65, 78, 45, 42
                    )

                    if pause_rect.collidepoint(event.pos):
                        state = PAUSED
                    else:
                        flap()

                elif state == PAUSED:

                    buttons = [
                        pygame.Rect(WIDTH // 2 - 140, 260, 280, 58),
                        pygame.Rect(WIDTH // 2 - 140, 340, 280, 58),
                        pygame.Rect(WIDTH // 2 - 140, 420, 280, 58)
                    ]

                    if buttons[0].collidepoint(event.pos):

                        state = PLAYING

                    elif buttons[1].collidepoint(event.pos):

                        state = SETTINGS

                    elif buttons[2].collidepoint(event.pos):

                        running = False

                elif state == SETTINGS:

                    mute_rect = pygame.Rect(
                        WIDTH // 2 - 140, 245, 280, 58
                    )

                    back_rect = pygame.Rect(
                        WIDTH // 2 - 140, 490, 280, 58
                    )

                    slider = pygame.Rect(
                        WIDTH // 2 - 140, 397, 280, 38
                    )

                    if mute_rect.collidepoint(event.pos):

                        toggle_mute()

                    elif back_rect.collidepoint(event.pos):

                        state = PAUSED

                    elif slider.collidepoint(event.pos):

                        dragging_volume = True

                        change_volume(
                            (event.pos[0] - slider.x) / slider.width
                        )

                elif state == GAME_OVER:

                    retry_rect = pygame.Rect(
                        WIDTH // 2 - 140, 405, 280, 58
                    )

                    menu_rect = pygame.Rect(
                        WIDTH // 2 - 140, 480, 280, 58
                    )

                    if retry_rect.collidepoint(event.pos):

                        reset_game()

                    elif menu_rect.collidepoint(event.pos):

                        state = MENU

        # --------------------------------------------------
        # MOUSE DRAG
        # --------------------------------------------------

        if event.type == pygame.MOUSEMOTION:

            if dragging_volume and state == SETTINGS:

                slider = pygame.Rect(
                    WIDTH // 2 - 140, 397, 280, 38
                )

                change_volume(
                    (event.pos[0] - slider.x) / slider.width
                )

        # --------------------------------------------------
        # MOUSE RELEASE
        # --------------------------------------------------

        if event.type == pygame.MOUSEBUTTONUP:

            if event.button == 1:
                dragging_volume = False

    # ======================================================
    # UPDATE
    # ======================================================

    if state == PLAYING:

        update_game()
        update_snow()

    elif state == MENU:

        background_scroll += 0.7
        ground_scroll += 1
        update_snow()

    elif state == GAME_OVER:

        update_snow()

    # PAUSED AND SETTINGS:
    # No game movement, no score changes, no snow movement.

    # ======================================================
    # DRAW
    # ======================================================

    draw_background()
    draw_ground()

    if state == MENU:

        player.y = 360 + int(
            math.sin(pygame.time.get_ticks() * 0.004) * 12
        )

        draw_santa()
        draw_menu()

    elif state == INSTRUCTIONS:

        draw_santa()
        draw_instructions()

    elif state == PLAYING:

        draw_pipes()
        draw_particles()
        draw_santa()
        draw_hud()
        draw_pause_icon()

    elif state == PAUSED:

        draw_pipes()
        draw_particles()
        draw_santa()
        draw_hud()
        draw_pause_menu()

    elif state == SETTINGS:

        draw_pipes()
        draw_particles()
        draw_santa()
        draw_hud()
        draw_settings()

    elif state == GAME_OVER:

        draw_pipes()
        draw_santa()
        draw_hud()
        draw_game_over()

    draw_lights()

    pygame.display.flip()


# ==========================================================
# EXIT
# ==========================================================

if pygame.mixer.get_init():

    pygame.mixer.music.stop()

pygame.quit()
sys.exit()