#-------------------- PART 2 OF 5 --------------------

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
