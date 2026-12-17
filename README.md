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
