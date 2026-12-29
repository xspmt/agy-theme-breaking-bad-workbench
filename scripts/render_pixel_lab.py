import math
import os
from pathlib import Path
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = REPO_ROOT / "assets"
PREVIEWS_DIR = REPO_ROOT / "previews"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)
PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

W, H = 480, 270
NUM_FRAMES = 48
FRAME_MS = 250  # 48 * 250ms = 12s smooth retro pixel loop

# ---------------------------------------------------------------------------
# Palettes (Dark Superlab vs Light New Mexico Sunlit Lab)
# ---------------------------------------------------------------------------
PALETTES = {
    "dark": {
        "wall": (13, 24, 26),
        "wall_hi": (21, 36, 40),
        "wall_lo": (9, 17, 19),
        "wall_line": (25, 43, 48),
        "pipe": (38, 56, 62),
        "pipe_hi": (62, 86, 94),
        "pipe_lo": (22, 34, 38),
        "bench_top": (78, 96, 102),
        "bench_top_hi": (106, 126, 134),
        "bench_top_lo": (56, 72, 78),
        "bench_front": (46, 60, 66),
        "bench_front_hi": (66, 82, 90),
        "bench_cab": (28, 40, 44),
        "bench_cab_lo": (18, 28, 31),
        "bench_cab_hi": (40, 54, 60),
        "ink": (12, 16, 18),
        "glass": (160, 220, 235),
        "glass_hi": (235, 250, 255),
        "glass_edge": (74, 118, 132),
        "metal": (118, 134, 140),
        "metal_hi": (168, 184, 190),
        "metal_lo": (68, 82, 88),
        "wood": (122, 88, 56),
        "wood_lo": (84, 58, 36),
        # Breaking Bad × Rick & Morty signature neon colors
        "blue_dark": (14, 116, 178),
        "blue_mid": (38, 182, 246),
        "blue_hi": (125, 228, 255),
        "blue_spark": (230, 252, 255),
        "green_dark": (77, 146, 18),
        "green_mid": (144, 224, 38),
        "green_hi": (205, 252, 112),
        "green_spark": (240, 255, 190),
        "hazmat": (242, 200, 32),
        "hazmat_hi": (254, 228, 92),
        "hazmat_lo": (196, 148, 18),
        "skin": (232, 186, 152),
        "skin_lo": (192, 142, 112),
        "skin_hi": (248, 212, 182),
        "beard": (108, 66, 42),
        "beanie": (76, 86, 82),
        "beanie_lo": (50, 58, 56),
        "beanie_hi": (104, 116, 110),
        "glove_walt": (48, 56, 62),
        "glove_walt_hi": (78, 90, 98),
        "glove_jesse": (56, 146, 214),
        "glove_jesse_hi": (108, 188, 245),
        "white": (246, 250, 252),
        "flame_out": (56, 189, 248),
        "flame_in": (224, 248, 255),
        "gold": (250, 204, 21),
        "ambient_glow": True,
    },
    "light": {
        "wall": (242, 239, 226),
        "wall_hi": (250, 248, 238),
        "wall_lo": (228, 223, 206),
        "wall_line": (218, 212, 194),
        "pipe": (184, 180, 168),
        "pipe_hi": (212, 208, 196),
        "pipe_lo": (146, 142, 132),
        "bench_top": (226, 222, 208),
        "bench_top_hi": (242, 238, 226),
        "bench_top_lo": (196, 191, 176),
        "bench_front": (198, 192, 176),
        "bench_front_hi": (216, 210, 195),
        "bench_cab": (212, 206, 188),
        "bench_cab_lo": (180, 174, 156),
        "bench_cab_hi": (228, 222, 205),
        "ink": (34, 42, 46),
        "glass": (166, 214, 228),
        "glass_hi": (244, 252, 255),
        "glass_edge": (96, 134, 146),
        "metal": (152, 164, 168),
        "metal_hi": (198, 208, 212),
        "metal_lo": (104, 116, 122),
        "wood": (168, 126, 84),
        "wood_lo": (124, 90, 56),
        "blue_dark": (14, 124, 188),
        "blue_mid": (46, 184, 242),
        "blue_hi": (146, 230, 255),
        "blue_spark": (250, 254, 255),
        "green_dark": (78, 146, 20),
        "green_mid": (136, 212, 42),
        "green_hi": (196, 244, 112),
        "green_spark": (244, 255, 205),
        "hazmat": (242, 198, 34),
        "hazmat_hi": (254, 226, 98),
        "hazmat_lo": (198, 150, 22),
        "skin": (236, 192, 158),
        "skin_lo": (198, 152, 122),
        "skin_hi": (250, 218, 190),
        "beard": (118, 74, 48),
        "beanie": (168, 154, 118),
        "beanie_lo": (128, 114, 84),
        "beanie_hi": (200, 188, 150),
        "glove_walt": (56, 144, 208),
        "glove_walt_hi": (108, 188, 242),
        "glove_jesse": (56, 144, 208),
        "glove_jesse_hi": (108, 188, 242),
        "white": (252, 252, 252),
        "flame_out": (38, 168, 236),
        "flame_in": (240, 250, 255),
        "gold": (234, 179, 8),
        "ambient_glow": False,
    },
}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def blend_px(img, x, y, col, alpha):
    if 0 <= x < img.width and 0 <= y < img.height:
        br, bg, bb = img.getpixel((x, y))
        nr = int(br * (1 - alpha) + col[0] * alpha)
        ng = int(bg * (1 - alpha) + col[1] * alpha)
        nb = int(bb * (1 - alpha) + col[2] * alpha)
        img.putpixel((x, y), (nr, ng, nb))


def rect(draw, x, y, w, h, fill, outline=None):
    if w <= 0 or h <= 0:
        return
    draw.rectangle([x, y, x + w - 1, y + h - 1], fill=fill, outline=outline)


def draw_sparkle(img, cx, cy, col, size=1, phase=0):
    """Crisp pixel-art star sparkle."""
    if phase == 0:
        px(img, cx, cy, col)
    elif phase == 1:
        px(img, cx, cy, col)
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            px(img, cx + dx, cy + dy, col)
    else:
        px(img, cx, cy, col)
        for d in range(1, size + 2):
            px(img, cx - d, cy, col)
            px(img, cx + d, cy, col)
            px(img, cx, cy - d, col)
            px(img, cx, cy + d, col)


def draw_soft_glow(img, cx, cy, radius, col, max_alpha):
    r2 = radius * radius
    for y in range(max(0, cy - radius), min(img.height, cy + radius + 1)):
        dy = y - cy
        for x in range(max(0, cx - radius), min(img.width, cx + radius + 1)):
            dx = x - cx
            d2 = dx * dx + dy * dy
            if d2 < r2:
                a = max_alpha * (1.0 - math.sqrt(d2) / radius) ** 1.8
                if a > 0.01:
                    blend_px(img, x, y, col, a)


# ---------------------------------------------------------------------------
# Background + Continuous Workbench
# ---------------------------------------------------------------------------
def draw_room_and_bench(img, draw, p, bench_y, is_home=False):
    # Base wall
    rect(draw, 0, 0, W, bench_y, p["wall"])

    # Subtle outer-corner architectural details (strictly outside x=96..384 text area!)
    if not is_home:
        # Very subtle lab pipes tucked in top-left (x=0..46) & top-right (x=434..480)
        # Left vertical vent pipe
        rect(draw, 10, 0, 8, 22, p["pipe"])
        rect(draw, 12, 0, 2, 22, p["pipe_hi"])
        rect(draw, 17, 0, 1, 22, p["pipe_lo"])
        rect(draw, 8, 22, 12, 3, p["pipe_lo"])
        rect(draw, 10, 22, 8, 2, p["pipe_hi"])
        # Right overhead pipe
        rect(draw, 444, 8, 36, 5, p["pipe"])
        rect(draw, 444, 9, 36, 1, p["pipe_hi"])
        rect(draw, 444, 12, 36, 1, p["pipe_lo"])
        rect(draw, 456, 0, 3, 9, p["pipe_lo"])
    else:
        # Home mode: subtle tiled steel lab wall joints behind upper bench
        for y_line in [24, 62, 100]:
            if y_line < bench_y - 10:
                draw.line([(0, y_line), (W, y_line)], fill=p["wall_line"])
        for x_line in [48, 108, 372, 432]:
            draw.line([(x_line, 0), (x_line, bench_y)], fill=p["wall_line"])
        # Subtle lab exhaust hood & ceiling lights on left & right sides
        rect(draw, 22, 0, 56, 10, p["pipe_lo"])
        rect(draw, 26, 10, 48, 3, p["blue_hi"] if p["ambient_glow"] else p["wall_hi"])
        rect(draw, 402, 0, 56, 10, p["pipe_lo"])
        rect(draw, 406, 10, 48, 3, p["green_hi"] if p["ambient_glow"] else p["wall_hi"])

    # Continuous Stainless-Steel / Lab Workbench Counter (zero vertical boundary lines!)
    # Back splash trim
    rect(draw, 0, bench_y - 2, W, 2, p["ink"])
    rect(draw, 0, bench_y, W, 1, p["bench_top_hi"])
    # Tabletop surface (20px deep)
    rect(draw, 0, bench_y + 1, W, 18, p["bench_top"])
    rect(draw, 0, bench_y + 16, W, 3, p["bench_top_lo"])
    # Subtle specular horizontal sheen on tabletop
    draw.line([(16, bench_y + 4), (120, bench_y + 4)], fill=p["bench_top_hi"])
    draw.line([(180, bench_y + 4), (300, bench_y + 4)], fill=p["bench_top_hi"])
    draw.line([(360, bench_y + 4), (464, bench_y + 4)], fill=p["bench_top_hi"])
    # Front lip bevel
    rect(draw, 0, bench_y + 19, W, 1, p["ink"])
    rect(draw, 0, bench_y + 20, W, 2, p["bench_front_hi"])
    rect(draw, 0, bench_y + 22, W, 4, p["bench_front"])
    rect(draw, 0, bench_y + 26, W, 1, p["ink"])
    # Lower cabinet & drawers extending cleanly to bottom
    cab_y = bench_y + 27
    if cab_y < H:
        rect(draw, 0, cab_y, W, H - cab_y, p["bench_cab"])
        rect(draw, 0, cab_y, W, 2, p["bench_cab_lo"])
        # Subtle drawer seams on outer sides & center
        for dx in [26, 94, 160, 320, 386, 454]:
            draw.line([(dx, cab_y + 2), (dx, H)], fill=p["bench_cab_lo"])
        # Subtle stainless drawer handles
        for hx in [52, 120, 232, 344, 412]:
            if cab_y + 10 < H:
                rect(draw, hx, cab_y + 8, 16, 2, p["metal_lo"])
                rect(draw, hx + 1, cab_y + 7, 14, 1, p["metal_hi"])


# ---------------------------------------------------------------------------
# Walter White Pixel Sprite (Left side, strictly inside x=54..88)
# ---------------------------------------------------------------------------
def draw_walt(img, draw, p, x, bench_y, frame, phase):
    """
    Compact Rick & Morty × Breaking Bad pixel-art Walter White (~34px tall).
    Anchored at center-x = x, standing behind bench_y.
    phase: 'work' (frames 0..31) or 'proud' (frames 32..47)
    """
    ink = p["ink"]
    # Subtle breathing / nodding offset
    if phase == "work":
        bob = 1 if (frame % 4) in (1, 2) else 0
    else:
        # Proud nod during celebration
        bob = -1 if ((frame - 32) % 6) in (1, 2) else 0

    hy = bench_y - 34 + bob  # Top of head (~y = bench_y - 34)
    by = bench_y - 17        # Shoulders / torso stays anchored at bench

    # --- Torso (Yellow Hazmat Suit) ---
    # Outline
    rect(draw, x - 8, by, 16, 17, ink)
    rect(draw, x - 7, by + 1, 14, 16, p["hazmat"])
    # Suit shading folds & collar
    rect(draw, x - 7, by + 1, 3, 16, p["hazmat_hi"])
    rect(draw, x + 4, by + 2, 3, 15, p["hazmat_lo"])
    # Hood rim behind neck
    rect(draw, x - 8, by - 1, 16, 3, ink)
    rect(draw, x - 7, by, 14, 2, p["hazmat_lo"])
    # Center zipper line
    draw.line([(x, by + 3), (x, bench_y - 1)], fill=p["hazmat_lo"])
    # Dark gray respirator mask hanging on chest!
    rect(draw, x - 4, by + 3, 9, 5, ink)
    rect(draw, x - 3, by + 4, 7, 3, p["metal_lo"])
    rect(draw, x - 4, by + 5, 2, 3, p["metal"])  # left filter pod
    rect(draw, x + 3, by + 5, 2, 3, p["metal"])  # right filter pod
    px(img, x, by + 5, p["metal_hi"])

    # --- Bald Head (Rounded Heisenberg silhouette + Rick & Morty eyes) ---
    # Rounded dome outline (12px wide x 15px tall, rounded corners!)
    rect(draw, x - 4, hy, 8, 1, ink)
    rect(draw, x - 5, hy + 1, 10, 1, ink)
    rect(draw, x - 6, hy + 2, 12, 11, ink)
    rect(draw, x - 5, hy + 13, 10, 2, ink)
    rect(draw, x - 4, hy + 15, 8, 1, ink)
    # Skin fill
    rect(draw, x - 4, hy + 1, 8, 1, p["skin"])
    rect(draw, x - 5, hy + 2, 10, 11, p["skin"])
    rect(draw, x - 4, hy + 13, 8, 2, p["skin"])
    # Bald head specular shine + shading
    rect(draw, x - 4, hy + 2, 3, 2, p["skin_hi"])
    px(img, x - 3, hy + 1, p["skin_hi"])
    rect(draw, x + 3, hy + 2, 2, 10, p["skin_lo"])
    # Ears
    rect(draw, x - 7, hy + 7, 2, 3, ink)
    px(img, x - 6, hy + 8, p["skin"])
    rect(draw, x + 5, hy + 7, 2, 3, ink)
    px(img, x + 5, hy + 8, p["skin_lo"])

    # --- Eyebrows ---
    if phase == "work":
        # Focused furrowed brow
        draw.line([(x - 5, hy + 5), (x - 2, hy + 6)], fill=p["beard"])
        draw.line([(x + 1, hy + 6), (x + 4, hy + 5)], fill=p["beard"])
    else:
        # Confident raised eyebrow!
        draw.line([(x - 5, hy + 5), (x - 2, hy + 5)], fill=p["beard"])
        draw.line([(x + 1, hy + 4), (x + 4, hy + 5)], fill=p["beard"])

    # --- Rectangular Heisenberg Glasses + Rick & Morty Eyes ---
    # Frames
    rect(draw, x - 5, hy + 6, 5, 4, ink)
    rect(draw, x + 1, hy + 6, 5, 4, ink)
    px(img, x, hy + 7, ink)  # bridge
    # White oval lenses
    rect(draw, x - 4, hy + 7, 3, 2, p["white"])
    rect(draw, x + 2, hy + 7, 3, 2, p["white"])
    # Tiny dot pupils (Rick & Morty signature!)
    if phase == "work":
        # Looking slightly left toward his flask/condenser!
        px(img, x - 4, hy + 8, ink)
        px(img, x + 2, hy + 8, ink)
    else:
        # Looking proudly forward/toward the crystal trays!
        px(img, x - 2, hy + 7, ink)
        px(img, x + 4, hy + 7, ink)
        # Anime/cartoon glasses white glint sweep!
        glint = (frame - 32) % 8
        if glint == 2:
            px(img, x - 4, hy + 7, p["blue_hi"])
            px(img, x - 3, hy + 8, p["white"])
            px(img, x + 2, hy + 7, p["blue_hi"])
        elif glint == 3:
            px(img, x - 3, hy + 7, p["white"])
            px(img, x - 2, hy + 8, p["blue_hi"])
            px(img, x + 3, hy + 7, p["white"])
            px(img, x + 4, hy + 8, p["blue_hi"])

    # --- Iconic Goatee & Expression ---
    rect(draw, x - 3, hy + 11, 7, 4, p["beard"])
    px(img, x - 2, hy + 12, p["skin"])  # mouth cutout
    px(img, x - 1, hy + 12, p["skin"])
    px(img, x, hy + 12, p["skin"])
    px(img, x + 1, hy + 12, p["skin"])
    if phase == "work":
        # Serious straight mouth
        draw.line([(x - 2, hy + 12), (x + 1, hy + 12)], fill=ink)
    else:
        # Smug confident Heisenberg smirk!
        px(img, x - 2, hy + 12, ink)
        px(img, x - 1, hy + 12, p["white"])
        px(img, x, hy + 12, p["white"])
        px(img, x + 1, hy + 11, ink)

    # --- Arms & Action ---
    if phase == "work":
        # Left arm reaches left to pour glowing blue beaker into flask/condenser!
        tilt = frame % 4
        arm_y = by + 4 + (1 if tilt in (1, 2) else 0)
        # Left arm extending left toward condenser
        rect(draw, x - 14, arm_y, 7, 4, ink)
        rect(draw, x - 13, arm_y + 1, 6, 2, p["hazmat"])
        # Gloved hand holding small blue beaker
        rect(draw, x - 16, arm_y, 4, 4, ink)
        rect(draw, x - 15, arm_y + 1, 2, 2, p["glove_walt"])
        # Small glowing blue beaker tilted
        bx = x - 20
        by_b = arm_y - 1 + (1 if tilt in (1, 2) else 0)
        rect(draw, bx, by_b, 5, 5, ink)
        rect(draw, bx + 1, by_b + 1, 3, 3, p["glass"])
        rect(draw, bx + 1, by_b + 2, 3, 2, p["blue_mid"])
        px(img, bx + 1, by_b + 2, p["blue_hi"])
        # Pouring blue liquid stream on frames 1 & 2!
        if tilt in (1, 2):
            for dy in range(0, 6):
                px(img, bx - 1, by_b + 4 + dy, p["blue_hi"] if dy % 2 == 0 else p["blue_mid"])
        # Right arm working on bench
        rect(draw, x + 6, by + 5, 4, 7, ink)
        rect(draw, x + 7, by + 6, 2, 5, p["hazmat_lo"])
        rect(draw, x + 5, by + 11, 4, 4, ink)
        rect(draw, x + 6, by + 12, 2, 2, p["glove_walt"])
    else:
        # PROUD POSE: Arms crossed / hands on hips like a boss!
        # Left elbow out on hip
        rect(draw, x - 11, by + 4, 4, 7, ink)
        rect(draw, x - 10, by + 5, 2, 5, p["hazmat_hi"])
        rect(draw, x - 8, by + 9, 4, 3, ink)
        rect(draw, x - 7, by + 10, 2, 1, p["glove_walt"])
        # Right arm raised slightly holding a gleaming blue crystal chunk in triumph!
        lift_y = by + 1 + bob
        rect(draw, x + 6, lift_y + 2, 5, 5, ink)
        rect(draw, x + 7, lift_y + 3, 3, 3, p["hazmat"])
        rect(draw, x + 9, lift_y - 1, 4, 4, ink)
        rect(draw, x + 10, lift_y, 2, 2, p["glove_walt_hi"])
        # Gleaming blue crystal held up!
        px(img, x + 11, lift_y - 3, p["blue_hi"])
        px(img, x + 10, lift_y - 2, p["blue_mid"])
        px(img, x + 11, lift_y - 2, p["blue_spark"])
        px(img, x + 12, lift_y - 2, p["blue_dark"])
        # Proud gold/cyan sparkle & smug pixel crown/star emote above Walt!
        sp_phase = (frame - 32) % 4
        if sp_phase in (0, 1):
            draw_sparkle(img, x + 8, hy + 2, p["gold"], size=1, phase=sp_phase)
        # Cute floating pixel-art smug emote bubble (sparkling blue crystal icon!)
        ey = hy - 11 + (0 if (frame % 4) < 2 else 1)
        rect(draw, x - 4, ey, 9, 8, ink)
        rect(draw, x - 3, ey + 1, 7, 6, p["white"])
        px(img, x, ey + 8, ink)
        px(img, x, ey + 7, p["white"])
        # Tiny blue crystal diamond inside bubble!
        px(img, x, ey + 2, p["blue_spark"])
        px(img, x - 1, ey + 3, p["blue_hi"])
        px(img, x, ey + 3, p["blue_mid"])
        px(img, x + 1, ey + 3, p["blue_dark"])
        px(img, x - 1, ey + 4, p["blue_mid"])
        px(img, x, ey + 4, p["blue_hi"])
        px(img, x + 1, ey + 4, p["blue_dark"])
        px(img, x, ey + 5, p["blue_dark"])


# ---------------------------------------------------------------------------
# Left Lab Equipment (Coiled Condenser, Boiling Blue Flask, Bunsen Burner)
# Strictly inside x=24..54
# ---------------------------------------------------------------------------
def draw_left_lab_gear(img, draw, p, base_x, bench_y, frame, phase):
    ink = p["ink"]
    # Retort stand rod & base
    rect(draw, base_x + 2, bench_y + 5, 16, 3, ink)
    rect(draw, base_x + 3, bench_y + 6, 14, 1, p["metal"])
    rect(draw, base_x + 5, bench_y - 34, 2, 40, ink)
    draw.line([(base_x + 5, bench_y - 34), (base_x + 5, bench_y + 5)], fill=p["metal_hi"])

    # Coiled Glass Condenser clamped at x = base_x + 12
    cx = base_x + 12
    cy = bench_y - 30
    # Clamp arm
    rect(draw, base_x + 6, cy + 6, 6, 2, p["metal_lo"])
    rect(draw, base_x + 6, cy + 16, 6, 2, p["metal_lo"])
    # Outer glass cylinder
    rect(draw, cx, cy, 8, 22, ink)
    rect(draw, cx + 1, cy + 1, 6, 20, p["glass_edge"])
    rect(draw, cx + 2, cy + 1, 4, 20, p["glass"])
    # Zigzag inner glass coil
    for i in range(6):
        yy = cy + 3 + i * 3
        c_col = p["blue_hi"] if ((i + frame) % 3 == 0 and phase == "work") else p["blue_mid"]
        draw.line([(cx + 2, yy), (cx + 5, yy + 1)], fill=c_col)
    # Funnel on top of condenser
    draw.line([(cx + 1, cy - 3), (cx + 6, cy - 3)], fill=ink)
    draw.line([(cx + 2, cy - 2), (cx + 5, cy - 2)], fill=p["glass_hi"])
    draw.line([(cx + 3, cy - 1), (cx + 4, cy - 1)], fill=p["blue_mid"])

    # Dripping blue droplet falling from condenser into boiling flask during work!
    if phase == "work":
        drop_y = bench_y - 7 + (frame % 3) * 2
        px(img, cx + 3, drop_y, p["blue_hi"])
        px(img, cx + 4, drop_y + 1, p["blue_mid"])

    # Boiling Round-Bottom Blue Flask sitting on tripod over Bunsen burner (x = base_x + 18)
    fx = base_x + 14
    fy = bench_y - 4
    if p["ambient_glow"]:
        draw_soft_glow(img, fx + 6, fy + 4, 14, p["blue_mid"], 0.22)
    # Tripod legs
    draw.line([(fx + 1, bench_y + 5), (fx + 1, bench_y + 11)], fill=ink)
    draw.line([(fx + 11, bench_y + 5), (fx + 11, bench_y + 11)], fill=ink)
    rect(draw, fx, bench_y + 4, 13, 2, p["metal_lo"])
    # Flask bulb
    rect(draw, fx + 4, fy - 4, 5, 5, ink)
    rect(draw, fx + 5, fy - 3, 3, 4, p["glass"])
    rect(draw, fx + 2, fy, 9, 8, ink)
    rect(draw, fx + 1, fy + 2, 11, 5, ink)
    rect(draw, fx + 2, fy + 1, 9, 6, p["glass"])
    # Glowing blue liquid inside flask
    liq_top = fy + 3 + (1 if (frame % 4) in (1, 3) and phase == "work" else 0)
    rect(draw, fx + 2, liq_top, 9, fy + 7 - liq_top, p["blue_mid"])
    rect(draw, fx + 3, liq_top, 6, 1, p["blue_hi"])
    px(img, fx + 3, fy + 2, p["glass_hi"])  # specular highlight
    # Animated bubbles inside boiling flask!
    b_y = fy + 5 - (frame % 3)
    px(img, fx + 5 + (frame % 2), b_y, p["blue_spark"])
    # Floating steam / vapor pixels above flask neck
    if phase == "work":
        v1 = (frame * 2) % 8
        blend_px(img, fx + 6 + (frame % 2), fy - 5 - v1, p["blue_hi"], 0.55)
        blend_px(img, fx + 5, fy - 7 - ((v1 + 4) % 8), p["glass_hi"], 0.4)

    # Bunsen Burner with flickering blue flame underneath tripod!
    bx = fx + 5
    rect(draw, bx - 1, bench_y + 10, 5, 2, ink)
    rect(draw, bx, bench_y + 10, 3, 1, p["metal"])
    rect(draw, bx + 1, bench_y + 7, 1, 3, p["metal_hi"])
    flame_h = 3 if (frame % 2 == 0) else 4
    if phase == "proud":
        flame_h = 2  # Low simmer when batch is done!
    for dy in range(flame_h):
        px(img, bx + 1, bench_y + 6 - dy, p["flame_in"] if dy == 0 else p["flame_out"])
    if flame_h >= 3:
        px(img, bx, bench_y + 6, p["flame_out"])
        px(img, bx + 2, bench_y + 6, p["flame_out"])


# ---------------------------------------------------------------------------
# Jesse Pinkman Pixel Sprite (Right side, strictly inside x=394..426)
# ---------------------------------------------------------------------------
def draw_jesse(img, draw, p, x, bench_y, frame, phase):
    """
    Compact Rick & Morty × Breaking Bad pixel-art Jesse Pinkman (~33px tall).
    """
    ink = p["ink"]
    if phase == "work":
        bob = 1 if (frame % 4) in (0, 3) else 0
    else:
        # Excited victory bounce! ("YEAH SCIENCE!")
        bob = -2 if ((frame - 32) % 4) in (1, 2) else 0

    hy = bench_y - 33 + bob
    by = bench_y - 16 + (bob if phase == "proud" else 0)

    # --- Torso (Yellow Hazmat Hoodie) ---
    rect(draw, x - 7, by, 14, bench_y - by, ink)
    rect(draw, x - 6, by + 1, 12, max(1, bench_y - by - 1), p["hazmat"])
    rect(draw, x - 6, by + 1, 3, max(1, bench_y - by - 1), p["hazmat_hi"])
    rect(draw, x + 3, by + 2, 3, max(1, bench_y - by - 2), p["hazmat_lo"])
    # Open white/dark undershirt V-neck
    rect(draw, x - 2, by + 1, 4, 4, p["ink"])
    rect(draw, x - 1, by + 1, 2, 3, p["white"] if not p["ambient_glow"] else p["metal_lo"])
    draw.line([(x, by + 5), (x, bench_y - 1)], fill=p["hazmat_lo"])

    # --- Head + Rounded Knit Beanie (Rick & Morty Morty-style big oval eyes!) ---
    # Rounded knit beanie cap (top 6px)
    rect(draw, x - 4, hy, 8, 1, ink)
    rect(draw, x - 5, hy + 1, 10, 1, ink)
    rect(draw, x - 6, hy + 2, 12, 5, ink)
    rect(draw, x - 4, hy + 1, 8, 1, p["beanie"])
    rect(draw, x - 5, hy + 2, 10, 4, p["beanie"])
    rect(draw, x - 4, hy + 2, 4, 2, p["beanie_hi"])
    # Beanie ribbed brim
    rect(draw, x - 6, hy + 4, 12, 3, ink)
    rect(draw, x - 5, hy + 5, 10, 1, p["beanie_lo"])
    for rx in range(x - 4, x + 5, 2):
        px(img, rx, hy + 5, p["beanie_hi"])

    # Rounded face below beanie
    rect(draw, x - 6, hy + 7, 12, 8, ink)
    rect(draw, x - 5, hy + 15, 10, 1, ink)
    rect(draw, x - 5, hy + 7, 10, 7, p["skin"])
    rect(draw, x - 4, hy + 14, 8, 1, p["skin"])
    rect(draw, x + 3, hy + 7, 2, 7, p["skin_lo"])
    # Ears
    px(img, x - 6, hy + 10, p["skin"])
    px(img, x + 5, hy + 10, p["skin_lo"])
    # Light chin stubble
    draw.line([(x - 3, hy + 14), (x + 2, hy + 14)], fill=p["skin_lo"])

    # Big expressive Rick & Morty oval white eyes (3x3!)
    rect(draw, x - 4, hy + 8, 3, 3, p["white"])
    rect(draw, x + 1, hy + 8, 3, 3, p["white"])
    # Tiny dot pupils
    if phase == "work":
        # Looking right at his bubbling green flasks!
        px(img, x - 2, hy + 9, ink)
        px(img, x + 3, hy + 9, ink)
        # Determined / slightly frantic open mouth
        rect(draw, x - 2, hy + 12, 4, 2, ink)
        px(img, x - 1, hy + 12, p["white"])
        px(img, x, hy + 12, p["white"])
    else:
        # Looking forward/left at the giant pile of crystals with HUGE triumphant grin!
        px(img, x - 3, hy + 9, ink)
        px(img, x + 2, hy + 9, ink)
        rect(draw, x - 3, hy + 12, 6, 3, ink)
        rect(draw, x - 2, hy + 12, 4, 1, p["white"])
        rect(draw, x - 2, hy + 13, 4, 1, (220, 96, 96))

    # --- Arms & Action ---
    if phase == "work":
        stir = frame % 4
        # Left arm stabilizing bench
        rect(draw, x - 9, by + 4, 3, 8, ink)
        rect(draw, x - 8, by + 5, 1, 6, p["hazmat_hi"])
        rect(draw, x - 9, by + 11, 4, 3, ink)
        rect(draw, x - 8, by + 12, 2, 1, p["glove_jesse"])
        # Right arm reaching right to stir/shake glowing acid-green flask!
        ay = by + 4 + (1 if stir in (1, 2) else 0)
        rect(draw, x + 6, ay, 7, 4, ink)
        rect(draw, x + 6, ay + 1, 6, 2, p["hazmat"])
        rect(draw, x + 12, ay, 4, 4, ink)
        rect(draw, x + 13, ay + 1, 2, 2, p["glove_jesse_hi"])
        # Stirring rod moving back & forth!
        rod_x = x + 15 + (1 if stir in (1, 2) else 0)
        draw.line([(rod_x, ay + 2), (rod_x + 2, bench_y + 4)], fill=p["glass_hi"])
    else:
        # TRIUMPHANT POSE: BOTH ARMS THROWN UP IN VICTORY ("YEAH SCIENCE!")
        # Left arm raised pumping fist!
        rect(draw, x - 11, by - 4, 5, 8, ink)
        rect(draw, x - 10, by - 3, 3, 6, p["hazmat_hi"])
        rect(draw, x - 11, by - 7, 4, 4, ink)
        rect(draw, x - 10, by - 6, 2, 2, p["glove_jesse_hi"])
        # Right arm raised holding up a glowing portal-green mini flask!
        rect(draw, x + 6, by - 4, 5, 8, ink)
        rect(draw, x + 7, by - 3, 3, 6, p["hazmat"])
        rect(draw, x + 7, by - 7, 4, 4, ink)
        rect(draw, x + 8, by - 6, 2, 2, p["glove_jesse_hi"])
        # Glowing green celebratory flask held high!
        fx = x + 9
        fy = by - 13
        rect(draw, fx, fy, 5, 6, ink)
        rect(draw, fx + 1, fy + 1, 3, 4, p["glass"])
        rect(draw, fx + 1, fy + 3, 3, 2, p["green_mid"])
        px(img, fx + 2, fy + 3, p["green_hi"])
        # Victory sparkles & cute pixel "!" celebration emote bubble above Jesse!
        sp = (frame - 32) % 4
        if sp in (0, 2):
            draw_sparkle(img, x - 12, hy + 2, p["gold"], size=1, phase=1)
        if sp in (1, 3):
            draw_sparkle(img, x + 13, hy, p["green_hi"], size=1, phase=1)
        ey = hy - 11 + (0 if (frame % 4) in (1, 2) else 1)
        rect(draw, x - 4, ey, 9, 8, ink)
        rect(draw, x - 3, ey + 1, 7, 6, p["white"])
        px(img, x, ey + 8, ink)
        px(img, x, ey + 7, p["white"])
        # Golden victory star/exclamation inside bubble!
        px(img, x - 1, ey + 2, p["gold"])
        px(img, x - 1, ey + 3, p["gold"])
        px(img, x - 1, ey + 5, p["gold"])
        px(img, x + 1, ey + 2, p["green_dark"])
        px(img, x + 1, ey + 3, p["green_mid"])
        px(img, x + 1, ey + 5, p["green_dark"])


# ---------------------------------------------------------------------------
# Right Lab Equipment (Bubbling Acid-Green Flasks, Twisted Tube, Gauge, Rack)
# Strictly inside x=424..458
# ---------------------------------------------------------------------------
def draw_right_lab_gear(img, draw, p, base_x, bench_y, frame, phase):
    ink = p["ink"]
    # Big Bubbling Neon Acid-Green Erlenmeyer Flask (x = base_x + 2)
    fx = base_x + 2
    fy = bench_y - 2
    if p["ambient_glow"]:
        draw_soft_glow(img, fx + 7, fy + 6, 16, p["green_mid"], 0.24)
    # Conical Erlenmeyer outline
    rect(draw, fx + 4, fy - 5, 5, 6, ink)
    rect(draw, fx + 5, fy - 4, 3, 5, p["glass"])
    for row in range(10):
        half = 2 + row // 2
        cx = fx + 6
        draw.line([(cx - half - 1, fy + row), (cx + half + 1, fy + row)], fill=ink)
        col = p["green_mid"] if row >= 3 else p["glass"]
        draw.line([(cx - half, fy + row), (cx + half, fy + row)], fill=col)
    draw.line([(fx, fy + 10), (fx + 12, fy + 10)], fill=ink)
    # Green surface highlight & meniscus wobble
    men_y = fy + 3 + (1 if (frame % 4) == 2 and phase == "work" else 0)
    draw.line([(fx + 3, men_y), (fx + 9, men_y)], fill=p["green_hi"])
    px(img, fx + 3, fy + 5, p["glass_hi"])
    # Rising neon green bubbles inside & floating out top!
    b1 = (frame % 4)
    px(img, fx + 6, fy + 8 - b1, p["green_spark"])
    px(img, fx + 8, fy + 9 - ((b1 + 2) % 4), p["green_hi"])
    # Bubbles floating above Erlenmeyer mouth
    fb = (frame % 6)
    px(img, fx + 6 + (fb % 2), fy - 7 - fb * 2, p["green_hi"])
    if phase == "work":
        px(img, fx + 5, fy - 9 - ((fb + 3) % 6) * 2, p["green_spark"])

    # Twisted Glass Distillation Coil & Pressure Gauge Stand (x = base_x + 17)
    gx = base_x + 18
    # Stand rod
    rect(draw, gx + 6, bench_y - 30, 2, 38, ink)
    draw.line([(gx + 6, bench_y - 30), (gx + 6, bench_y + 7)], fill=p["metal"])
    # Pressure gauge dial at top!
    rect(draw, gx + 2, bench_y - 34, 9, 9, ink)
    rect(draw, gx + 3, bench_y - 33, 7, 7, p["white"])
    px(img, gx + 6, bench_y - 30, ink)
    # Animated gauge needle!
    needle_dirs = [(-2, -2), (0, -2), (2, -2), (2, 0)]
    ndx, ndy = needle_dirs[frame % 4] if phase == "work" else (2, -2)
    draw.line([(gx + 6, bench_y - 30), (gx + 6 + ndx, bench_y - 30 + ndy)], fill=(220, 52, 52))

    # Twisted spiral glass tube with glowing acid-green pulses flowing down!
    for i in range(6):
        ty = bench_y - 22 + i * 3
        tx = gx + (0 if i % 2 == 0 else 2)
        pulse = ((i - frame) % 3 == 0)
        rect(draw, tx, ty, 5, 2, ink)
        draw.line([(tx + 1, ty), (tx + 3, ty)], fill=p["green_spark"] if pulse else p["green_mid"])

    # Wooden Test Tube Rack on far right (x = base_x + 16, y = bench_y + 4)
    rx = base_x + 15
    ry = bench_y + 2
    rect(draw, rx, ry + 7, 15, 5, ink)
    rect(draw, rx + 1, ry + 8, 13, 3, p["wood"])
    draw.line([(rx + 1, ry + 10), (rx + 13, ry + 10)], fill=p["wood_lo"])
    # 3 glowing test tubes
    for idx, tcol in enumerate([p["green_mid"], p["blue_mid"], p["green_hi"]]):
        tx = rx + 2 + idx * 4
        rect(draw, tx, ry, 3, 9, ink)
        px(img, tx + 1, ry + 1, p["glass_hi"])
        px(img, tx + 1, ry + 2, p["glass"])
        for ty in range(ry + 3, ry + 8):
            px(img, tx + 1, ty, tcol)


# ---------------------------------------------------------------------------
# Center Workbench: Growing Heisenberg Blue Crystal Trays + Specimen Jar
# Strictly centered at x = 166..314, y = bench_y - 16 .. bench_y + 15
# ---------------------------------------------------------------------------
# Pre-authored crystal shard layouts (relative to tray left-top) unlocked progressively!
LEFT_TRAY_SHARDS = [
    # (dx, dy, width, height, stage_required)
    (12, 7, 5, 4, 1),
    (28, 8, 4, 3, 1),
    (20, 6, 6, 5, 2),
    (38, 7, 5, 4, 2),
    (8, 8, 5, 4, 3),
    (33, 5, 6, 6, 3),
    (16, 4, 6, 7, 4),
    (43, 7, 5, 4, 4),
    (25, 3, 7, 8, 5),
    (11, 5, 5, 6, 6),
    (36, 4, 6, 7, 6),
    (21, 1, 8, 9, 7),  # tall proud crystal peak!
    (30, 2, 7, 9, 7),
    (15, 2, 6, 8, 8),  # overflowing batch!
    (40, 3, 6, 7, 8),
    (6, 6, 5, 5, 8),
]

RIGHT_TRAY_SHARDS = [
    (14, 7, 5, 4, 1),
    (30, 8, 4, 3, 1),
    (22, 6, 5, 5, 2),
    (8, 8, 5, 4, 3),
    (36, 7, 5, 4, 3),
    (17, 5, 6, 6, 4),
    (28, 5, 6, 6, 5),
    (12, 4, 6, 7, 6),
    (33, 4, 6, 7, 6),
    (22, 2, 7, 9, 7),
    (16, 3, 6, 8, 8),
    (29, 2, 7, 8, 8),
    (40, 6, 5, 5, 8),
]

LOOSE_CHUNKS = [
    # (x_offset_from_center, y_offset_from_bench, stage_required)
    (-16, 12, 3),
    (18, 13, 4),
    (-22, 15, 6),
    (13, 15, 7),
    (-12, 16, 8),
    (24, 15, 8),
]


def draw_crystal_shard(img, draw, p, x, y, w, h):
    """Draw a jagged faceted pixel-art Heisenberg blue crystal chunk."""
    ink = p["ink"]
    # Pointed top polygon / pixel pyramid
    for row in range(h):
        frac = (row + 1) / max(1, h)
        cur_w = max(2, int(round(w * (0.35 + 0.65 * frac))))
        lx = x + (w - cur_w) // 2
        # Left/right dark outline
        px(img, lx - 1, y + row, ink)
        px(img, lx + cur_w, y + row, ink)
        for col_i in range(cur_w):
            if col_i == 0:
                c = p["blue_hi"] if row < h - 1 else p["blue_mid"]
            elif col_i == cur_w - 1:
                c = p["blue_dark"]
            elif row == 0:
                c = p["blue_spark"]
            elif col_i <= cur_w // 2:
                c = p["blue_hi"] if (row + col_i) % 3 == 0 else p["blue_mid"]
            else:
                c = p["blue_mid"]
            px(img, lx + col_i, y + row, c)
    # Top tip outline
    px(img, x + w // 2, y - 1, ink)


def draw_tray(img, draw, p, tx, ty, tw, shards, stage, frame, phase):
    ink = p["ink"]
    # Ambient crystal glow under tray in Dark mode
    if p["ambient_glow"] and stage >= 2:
        draw_soft_glow(img, tx + tw // 2, ty + 4, 14 + stage * 2, p["blue_mid"], 0.10 + stage * 0.02)

    # Stainless steel tray back rim & interior
    rect(draw, tx + 2, ty, tw - 4, 1, ink)
    rect(draw, tx + 1, ty + 1, tw - 2, 11, ink)
    rect(draw, tx, ty + 3, tw, 9, ink)
    rect(draw, tx + 2, ty + 1, tw - 4, 9, p["metal_lo"])
    rect(draw, tx + 3, ty + 2, tw - 6, 7, p["metal"])
    # Inner bottom floor highlight
    rect(draw, tx + 4, ty + 7, tw - 8, 2, p["metal_hi"])

    # Draw all crystals up to current growth stage!
    for idx, (dx, dy, cw, ch, req) in enumerate(shards):
        if stage >= req:
            # Slight pop-in scale on the exact stage it first appears
            draw_crystal_shard(img, draw, p, tx + dx, ty + dy - ch + 3, cw, ch)
            # Sparkle burst right when a new crystal grows, or continuous twinkling in proud phase!
            if phase == "work" and stage == req and (frame % 4) in (0, 1):
                draw_sparkle(img, tx + dx + cw // 2, ty + dy - ch + 1, p["blue_spark"], size=1, phase=1)
            elif phase == "proud" and ((frame + idx * 3) % 7 == 0):
                draw_sparkle(img, tx + dx + cw // 2, ty + dy - ch + 1, p["blue_spark"], size=1, phase=(frame + idx) % 2)

    # Front lip rim of tray (overlaps base of crystals for crisp 3D depth!)
    rect(draw, tx + 1, ty + 10, tw - 2, 3, ink)
    rect(draw, tx + 2, ty + 10, tw - 4, 1, p["metal_hi"])
    rect(draw, tx + 2, ty + 11, tw - 4, 1, p["metal_lo"])


def draw_center_crystals(img, draw, p, bench_y, frame, phase):
    """Draw the two baking trays + glass specimen jar + loose shards in the center."""
    cx = W // 2  # 240
    # Determine crystal growth stage (1..8)
    if phase == "work":
        stage = min(8, 1 + frame // 4)
    elif frame < 46:
        stage = 8  # Full overflowing batch during triumphant celebration!
    else:
        # Smooth shimmer transition frames 46..47 back to stage 2/1
        stage = 4 if frame == 46 else 2

    # Left Stainless-Steel Baking Tray (x = 166..220)
    draw_tray(img, draw, p, cx - 74, bench_y + 2, 54, LEFT_TRAY_SHARDS, stage, frame, phase)

    # Right Stainless-Steel Baking Tray (x = 262..314)
    draw_tray(img, draw, p, cx + 22, bench_y + 3, 52, RIGHT_TRAY_SHARDS, stage, frame, phase)

    # Center Clear Glass Specimen Jar (x = 231..249, y = bench_y - 13 .. bench_y + 11)
    jx = cx - 9
    jy = bench_y - 12
    ink = p["ink"]
    if p["ambient_glow"]:
        draw_soft_glow(img, cx, bench_y, 12 + stage, p["blue_mid"], 0.10 + stage * 0.018)
    # Metal screw lid
    rect(draw, jx + 3, jy, 12, 4, ink)
    rect(draw, jx + 4, jy + 1, 10, 2, p["metal_hi"])
    draw.line([(jx + 4, jy + 2), (jx + 13, jy + 2)], fill=p["metal_lo"])
    # Glass jar body
    rect(draw, jx + 1, jy + 4, 16, 20, ink)
    rect(draw, jx + 2, jy + 5, 14, 18, p["glass_edge"])
    rect(draw, jx + 3, jy + 5, 12, 18, p["glass"])
    # Fill level of blue crystals inside jar grows from 2px (stage 1) to 16px (stage 8)!
    fill_h = min(16, stage * 2)
    fill_top = jy + 23 - fill_h
    for ry in range(fill_top, jy + 23):
        for rx in range(jx + 3, jx + 15):
            # Faceted crystal mosaic pattern inside jar
            hval = (rx * 7 + ry * 13) % 5
            if ry == fill_top and (rx % 3 == 0):
                c = p["glass"]  # jagged top surface!
            elif hval == 0:
                c = p["blue_hi"]
            elif hval == 1:
                c = p["blue_dark"]
            elif hval == 2 and ry <= fill_top + 3:
                c = p["blue_spark"]
            else:
                c = p["blue_mid"]
            px(img, rx, ry, c)
    # Vertical glass specular highlight bar on left side of jar
    draw.line([(jx + 4, jy + 6), (jx + 4, jy + 21)], fill=p["glass_hi"])
    px(img, jx + 5, jy + 7, p["glass_hi"])
    # Twinkle on full jar during celebration
    if phase == "proud" and (frame % 4) in (0, 1):
        draw_sparkle(img, jx + 10, jy + 8, p["blue_spark"], size=1, phase=(frame % 2))

    # Scattered loose blue crystal chunks on bench around the jar
    for idx, (ox, oy, req) in enumerate(LOOSE_CHUNKS):
        if stage >= req:
            lx = cx + ox
            ly = bench_y + oy
            rect(draw, lx - 1, ly, 4, 3, ink)
            px(img, lx, ly + 1, p["blue_hi"])
            px(img, lx + 1, ly + 1, p["blue_mid"])
            px(img, lx, ly, p["blue_spark"])

    # Gentle rising crystal-synthesis shimmer particles while working!
    if phase == "work":
        for p_idx, px_off in enumerate([-56, -34, 0, 38, 60]):
            rise = (frame * 2 + p_idx * 5) % 14
            py = bench_y - 2 - rise
            sx_p = cx + px_off + ((frame + p_idx) % 3 - 1)
            col = p["blue_spark"] if rise < 5 else p["blue_hi"]
            blend_px(img, sx_p, py, col, max(0.15, 0.85 - rise * 0.05))


# ---------------------------------------------------------------------------
# Full Frame Renderer
# ---------------------------------------------------------------------------
def render_frame(mode, frame, bench_y, is_home=False):
    p = PALETTES[mode]
    img = Image.new("RGB", (W, H), p["wall"])
    draw = ImageDraw.Draw(img)

    phase = "work" if frame < 32 else "proud"

    # 1. Room + seamless continuous workbench
    draw_room_and_bench(img, draw, p, bench_y, is_home=is_home)

    # 2. Characters standing BEHIND the bench (so bench front overlaps their lower legs cleanly)
    # Walt centered at x=72 (occupies x=56..88, well left of x=102 text edge!)
    draw_walt(img, draw, p, 72, bench_y, frame, phase)
    # Jesse centered at x=408 (occupies x=392..424, well right of x=378 text edge!)
    draw_jesse(img, draw, p, 408, bench_y, frame, phase)

    # 3. Lab gear ON the workbench flanking the characters
    # Left gear: x=24..54
    draw_left_lab_gear(img, draw, p, 24, bench_y, frame, phase)
    # Right gear: x=424..456
    draw_right_lab_gear(img, draw, p, 424, bench_y, frame, phase)

    # 4. Center workbench finished blue crystal trays + growing glass jar
    draw_center_crystals(img, draw, p, bench_y, frame, phase)

    return img


def render_all():
    configs = [
        ("chat-dark.webp", "dark", 214, False),
        ("chat-light.webp", "light", 214, False),
        ("home-dark.webp", "dark", 128, True),
        ("home-light.webp", "light", 128, True),
    ]
    for filename, mode, bench_y, is_home in configs:
        frames = [render_frame(mode, f, bench_y, is_home=is_home) for f in range(NUM_FRAMES)]
        out_path = ASSETS_DIR / filename
        frames[0].save(
            out_path,
            format="WEBP",
            save_all=True,
            append_images=frames[1:],
            duration=FRAME_MS,
            loop=0,
            lossless=True,
            method=4,
        )
        sz_kb = os.path.getsize(out_path) / 1024.0
        print(f"Saved assets/{filename}: {W}x{H}, {NUM_FRAMES} frames, {sz_kb:.1f} KiB")

        # Also export crisp 2x nearest-neighbor animated previews for GitHub README
        if filename.startswith("chat-"):
            prev_frames = [
                fr.resize((W * 2, H * 2), Image.Resampling.NEAREST)
                for fr in frames
            ]
            prev_name = f"preview-{mode}.webp"
            prev_path = PREVIEWS_DIR / prev_name
            prev_frames[0].save(
                prev_path,
                format="WEBP",
                save_all=True,
                append_images=prev_frames[1:],
                duration=FRAME_MS,
                loop=0,
                lossless=True,
                method=4,
            )
            psz_kb = os.path.getsize(prev_path) / 1024.0
            print(f"Saved previews/{prev_name}: {W*2}x{H*2}, {NUM_FRAMES} frames, {psz_kb:.1f} KiB")


if __name__ == "__main__":
    render_all()
