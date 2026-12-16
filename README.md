#-------------------- PART 3 OF 5 --------------------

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
