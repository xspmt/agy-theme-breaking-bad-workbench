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
        "bench_front": (42, 56, 62),
        "bench_front_hi": (64, 80, 88),
        "bench_cab": (26, 38, 42),
        "bench_cab_lo": (16, 26, 29),
        "bench_cab_hi": (38, 52, 58),
        "ink": (12, 16, 18),
        "glass": (160, 220, 235),
        "glass_hi": (235, 250, 255),
        "glass_edge": (74, 118, 132),
        "metal": (118, 134, 140),
        "metal_hi": (168, 184, 190),
        "metal_lo": (68, 82, 88),
        "wood": (122, 88, 56),
        "wood_lo": (84, 58, 36),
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
        "err": (251, 113, 133),
        "err_dark": (180, 42, 68),
        "smoke": (132, 112, 148),
        "smoke_hi": (176, 158, 190),
        "smoke_lo": (82, 68, 96),
        "bar_bg": (16, 26, 30),
        "bar_text": (220, 242, 248),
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
        "bench_front": (194, 188, 172),
        "bench_front_hi": (214, 208, 192),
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
        "gold": (218, 158, 4),
        "err": (210, 38, 68),
        "err_dark": (146, 22, 46),
        "smoke": (124, 112, 134),
        "smoke_hi": (166, 156, 174),
        "smoke_lo": (84, 74, 94),
        "bar_bg": (234, 230, 216),
        "bar_text": (28, 40, 46),
        "ambient_glow": False,
    },
}

# Crisp 3x5 pixel bitmap font for purity readout (e.g. "99.1%", "ERR!", "OFF")
FONT_3X5 = {
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["111", "001", "111", "100", "111"],
    "3": ["111", "001", "111", "001", "111"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "111", "001", "111"],
    "6": ["111", "100", "111", "101", "111"],
    "7": ["111", "001", "001", "010", "010"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "111"],
    ".": ["0", "0", "0", "0", "1"],
    "%": ["101", "001", "010", "100", "101"],
    "E": ["111", "100", "110", "100", "111"],
    "R": ["110", "101", "110", "101", "101"],
    "O": ["111", "101", "101", "101", "111"],
    "F": ["111", "100", "110", "100", "100"],
    "!": ["1", "1", "1", "0", "1"],
    " ": ["0", "0", "0", "0", "0"],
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


def draw_pixel_text(img, x, y, text, col):
    cx = x
    for ch in text:
        glyph = FONT_3X5.get(ch, FONT_3X5[" "])
        gw = len(glyph[0])
        for ry, row in enumerate(glyph):
            for rx, bit in enumerate(row):
                if bit == "1":
                    px(img, cx + rx, y + ry, col)
        cx += gw + 1


def draw_sparkle(img, cx, cy, col, size=1, phase=0):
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


def draw_smoke_puff(img, draw, p, cx, cy, r):
    """Crisp cartoon pixel smoke cloud for error state."""
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d2 = (x - cx) ** 2 + (y - cy) ** 2
            if d2 <= r * r:
                if d2 >= (r - 1) ** 2:
                    px(img, x, y, p["smoke_lo"])
                elif y < cy and x < cx:
                    px(img, x, y, p["smoke_hi"])
                else:
                    px(img, x, y, p["smoke"])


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
# Background + Continuous Workbench + Embedded Purity Progress Gauge
# ---------------------------------------------------------------------------
def draw_room_and_bench(img, draw, p, bench_y, is_home=False):
    rect(draw, 0, 0, W, bench_y, p["wall"])

    if not is_home:
        rect(draw, 10, 0, 8, 22, p["pipe"])
        rect(draw, 12, 0, 2, 22, p["pipe_hi"])
        rect(draw, 17, 0, 1, 22, p["pipe_lo"])
        rect(draw, 8, 22, 12, 3, p["pipe_lo"])
        rect(draw, 10, 22, 8, 2, p["pipe_hi"])
        rect(draw, 444, 8, 36, 5, p["pipe"])
        rect(draw, 444, 9, 36, 1, p["pipe_hi"])
        rect(draw, 444, 12, 36, 1, p["pipe_lo"])
        rect(draw, 456, 0, 3, 9, p["pipe_lo"])
    else:
        for y_line in [24, 62, 100]:
            if y_line < bench_y - 10:
                draw.line([(0, y_line), (W, y_line)], fill=p["wall_line"])
        for x_line in [48, 108, 372, 432]:
            draw.line([(x_line, 0), (x_line, bench_y)], fill=p["wall_line"])
        rect(draw, 22, 0, 56, 10, p["pipe_lo"])
        rect(draw, 26, 10, 48, 3, p["blue_hi"] if p["ambient_glow"] else p["wall_hi"])
        rect(draw, 402, 0, 56, 10, p["pipe_lo"])
        rect(draw, 406, 10, 48, 3, p["green_hi"] if p["ambient_glow"] else p["wall_hi"])

    # Workbench tabletop (19px deep)
    rect(draw, 0, bench_y - 2, W, 2, p["ink"])
    rect(draw, 0, bench_y, W, 1, p["bench_top_hi"])
    rect(draw, 0, bench_y + 1, W, 17, p["bench_top"])
    rect(draw, 0, bench_y + 16, W, 2, p["bench_top_lo"])
    draw.line([(16, bench_y + 4), (120, bench_y + 4)], fill=p["bench_top_hi"])
    draw.line([(180, bench_y + 4), (300, bench_y + 4)], fill=p["bench_top_hi"])
    draw.line([(360, bench_y + 4), (464, bench_y + 4)], fill=p["bench_top_hi"])

    # Front lip bezel (11px tall so the pixel Purity Progress Gauge fits cleanly inside!)
    rect(draw, 0, bench_y + 18, W, 1, p["ink"])
    rect(draw, 0, bench_y + 19, W, 1, p["bench_front_hi"])
    rect(draw, 0, bench_y + 20, W, 9, p["bench_front"])
    rect(draw, 0, bench_y + 29, W, 1, p["ink"])

    # Lower cabinet & drawers
    cab_y = bench_y + 30
    if cab_y < H:
        rect(draw, 0, cab_y, W, H - cab_y, p["bench_cab"])
        rect(draw, 0, cab_y, W, 2, p["bench_cab_lo"])
        for dx in [26, 94, 160, 320, 386, 454]:
            draw.line([(dx, cab_y + 2), (dx, H)], fill=p["bench_cab_lo"])
        for hx in [52, 120, 232, 344, 412]:
            if cab_y + 10 < H:
                rect(draw, hx, cab_y + 8, 16, 2, p["metal_lo"])
                rect(draw, hx + 1, cab_y + 7, 14, 1, p["metal_hi"])


def draw_purity_bar(img, draw, p, bench_y, phase, pct, frame):
    """
    Embedded pixel-art Laboratory Purity / Synthesis Progress Bar inside the workbench bezel!
    Sits at y = bench_y + 20 .. bench_y + 28 (completely below text, right above composer!).
    """
    ink = p["ink"]
    by = bench_y + 20
    # Center panel housing: x = 176 .. 304 (128px wide, 9px tall)
    rect(draw, 176, by, 128, 9, ink)
    rect(draw, 177, by + 1, 126, 7, p["bar_bg"])

    # Status LED dot on far left of panel
    led_x, led_y = 180, by + 3
    if phase == "work":
        led_col = p["green_hi"] if (frame % 2 == 0) else p["green_mid"]
    elif phase == "think":
        led_col = p["blue_hi"] if (frame % 4 < 2) else p["blue_mid"]
    elif phase == "error":
        led_col = p["err"] if (frame % 2 == 0) else p["err_dark"]
    elif phase == "canceled":
        led_col = p["metal_lo"]
    else:  # done
        led_col = p["gold"] if (frame % 4 < 2) else p["blue_hi"]
    rect(draw, led_x, led_y, 3, 3, led_col)

    # Progress tube: x = 186 .. 268 (82px outer, 80px inner fillable)
    tx, ty, tw = 186, by + 2, 82
    rect(draw, tx, ty, tw, 5, ink)
    rect(draw, tx + 1, ty + 1, tw - 2, 3, p["bench_cab_lo"] if p["ambient_glow"] else p["wall_lo"])

    inner_w = tw - 2  # 80px
    fill_w = max(0, min(inner_w, int(round(inner_w * pct / 100.0))))

    if fill_w > 0:
        for i in range(fill_w):
            if phase == "error":
                c_mid = p["err"]
                c_hi = p["gold"] if ((i + frame * 2) % 8 < 2) else p["err"]
                c_lo = p["err_dark"]
            elif phase == "canceled":
                c_mid = p["metal"]
                c_hi = p["metal_hi"]
                c_lo = p["metal_lo"]
            elif phase == "done":
                # Shimmering 99.1% crystal-blue + gold highlight wave!
                wave = (i - frame * 3) % 16
                c_hi = p["blue_spark"] if wave < 3 else (p["gold"] if wave == 3 else p["blue_hi"])
                c_mid = p["blue_hi"] if wave < 3 else p["blue_mid"]
                c_lo = p["blue_dark"]
            elif phase == "work":
                # Active flowing cyan -> acid-green synthesis pulse!
                wave = (i - frame * 4) % 12
                c_hi = p["green_hi"] if wave < 3 else p["blue_hi"]
                c_mid = p["green_mid"] if wave < 3 else p["blue_mid"]
                c_lo = p["blue_dark"]
            else:  # think
                # Calm breathing Heisenberg blue pulse
                wave = (i - frame * 2) % 16
                c_hi = p["blue_spark"] if wave < 2 else p["blue_hi"]
                c_mid = p["blue_mid"]
                c_lo = p["blue_dark"]
            px(img, tx + 1 + i, ty + 1, c_hi)
            px(img, tx + 1 + i, ty + 2, c_mid)
            px(img, tx + 1 + i, ty + 3, c_lo)

    # Graduated tick marks every 16px along top edge of tube
    for tick in range(16, inner_w, 16):
        px(img, tx + 1 + tick, ty + 1, ink)

    # Right numeric readout (x = 272 .. 300)
    if phase == "done":
        label = "99.1%"
        tcol = p["gold"] if (frame % 4 < 2) else p["blue_hi"]
        if not p["ambient_glow"]:
            tcol = p["blue_dark"] if (frame % 4 < 2) else p["gold"]
    elif phase == "error":
        label = "ERR!"
        tcol = p["err"]
    elif phase == "canceled":
        label = "OFF"
        tcol = p["metal_lo"]
    else:
        label = f"{int(pct)}%"
        tcol = p["bar_text"]
    draw_pixel_text(img, 272, by + 2, label, tcol)


# ---------------------------------------------------------------------------
# Walter White Pixel Sprite (Left side, x=56..88)
# Phases: 'think', 'work', 'error', 'canceled', 'done'
# ---------------------------------------------------------------------------
def draw_walt(img, draw, p, x, bench_y, frame, phase):
    ink = p["ink"]
    if phase == "work":
        bob = 1 if (frame % 4) in (1, 2) else 0
    elif phase == "done":
        bob = -1 if (frame % 6) in (1, 2) else 0
    elif phase == "error":
        bob = 1 if (frame % 2 == 0) else 0
    else:
        bob = 0

    hy = bench_y - 34 + bob
    by = bench_y - 17

    # Torso (Yellow Hazmat Suit)
    rect(draw, x - 8, by, 16, 17, ink)
    rect(draw, x - 7, by + 1, 14, 16, p["hazmat"])
    rect(draw, x - 7, by + 1, 3, 16, p["hazmat_hi"])
    rect(draw, x + 4, by + 2, 3, 15, p["hazmat_lo"])
    rect(draw, x - 8, by - 1, 16, 3, ink)
    rect(draw, x - 7, by, 14, 2, p["hazmat_lo"])
    draw.line([(x, by + 3), (x, bench_y - 1)], fill=p["hazmat_lo"])
    # Respirator on chest
    rect(draw, x - 4, by + 3, 9, 5, ink)
    rect(draw, x - 3, by + 4, 7, 3, p["metal_lo"])
    rect(draw, x - 4, by + 5, 2, 3, p["metal"])
    rect(draw, x + 3, by + 5, 2, 3, p["metal"])
    px(img, x, by + 5, p["metal_hi"])

    # Rounded Bald Head
    rect(draw, x - 4, hy, 8, 1, ink)
    rect(draw, x - 5, hy + 1, 10, 1, ink)
    rect(draw, x - 6, hy + 2, 12, 11, ink)
    rect(draw, x - 5, hy + 13, 10, 2, ink)
    rect(draw, x - 4, hy + 15, 8, 1, ink)
    rect(draw, x - 4, hy + 1, 8, 1, p["skin"])
    rect(draw, x - 5, hy + 2, 10, 11, p["skin"])
    rect(draw, x - 4, hy + 13, 8, 2, p["skin"])
    rect(draw, x - 4, hy + 2, 3, 2, p["skin_hi"])
    px(img, x - 3, hy + 1, p["skin_hi"])
    rect(draw, x + 3, hy + 2, 2, 10, p["skin_lo"])
    rect(draw, x - 7, hy + 7, 2, 3, ink)
    px(img, x - 6, hy + 8, p["skin"])
    rect(draw, x + 5, hy + 7, 2, 3, ink)
    px(img, x + 5, hy + 8, p["skin_lo"])

    # Eyebrows
    if phase in ("work", "error"):
        draw.line([(x - 5, hy + 5), (x - 2, hy + 6)], fill=p["beard"])
        draw.line([(x + 1, hy + 6), (x + 4, hy + 5)], fill=p["beard"])
    elif phase == "think":
        # One eyebrow raised thoughtfully!
        draw.line([(x - 5, hy + 5), (x - 2, hy + 5)], fill=p["beard"])
        draw.line([(x + 1, hy + 4), (x + 4, hy + 4)], fill=p["beard"])
    elif phase == "done":
        draw.line([(x - 5, hy + 5), (x - 2, hy + 5)], fill=p["beard"])
        draw.line([(x + 1, hy + 4), (x + 4, hy + 5)], fill=p["beard"])
    else:
        draw.line([(x - 5, hy + 5), (x - 2, hy + 5)], fill=p["beard"])
        draw.line([(x + 1, hy + 5), (x + 4, hy + 5)], fill=p["beard"])

    # Rectangular Glasses + Eyes
    rect(draw, x - 5, hy + 6, 5, 4, ink)
    rect(draw, x + 1, hy + 6, 5, 4, ink)
    px(img, x, hy + 7, ink)
    rect(draw, x - 4, hy + 7, 3, 2, p["white"])
    rect(draw, x + 2, hy + 7, 3, 2, p["white"])

    if phase == "work":
        px(img, x - 4, hy + 8, ink)
        px(img, x + 2, hy + 8, ink)
    elif phase == "think":
        # Eyes glance up thoughtfully!
        px(img, x - 3, hy + 7, ink)
        px(img, x + 3, hy + 7, ink)
    elif phase == "error":
        # Wide startled eyes looking left at smoking flask!
        px(img, x - 4, hy + 7, ink)
        px(img, x + 2, hy + 7, ink)
    elif phase == "done":
        px(img, x - 2, hy + 7, ink)
        px(img, x + 4, hy + 7, ink)
        glint = frame % 6
        if glint == 2:
            px(img, x - 4, hy + 7, p["blue_hi"])
            px(img, x - 3, hy + 8, p["white"])
            px(img, x + 2, hy + 7, p["blue_hi"])
        elif glint == 3:
            px(img, x - 3, hy + 7, p["white"])
            px(img, x - 2, hy + 8, p["blue_hi"])
            px(img, x + 3, hy + 7, p["white"])
            px(img, x + 4, hy + 8, p["blue_hi"])
    else:
        px(img, x - 3, hy + 8, ink)
        px(img, x + 3, hy + 8, ink)

    # Goatee & Mouth
    rect(draw, x - 3, hy + 11, 7, 4, p["beard"])
    for mx in range(x - 2, x + 2):
        px(img, mx, hy + 12, p["skin"])
    if phase == "done":
        px(img, x - 2, hy + 12, ink)
        px(img, x - 1, hy + 12, p["white"])
        px(img, x, hy + 12, p["white"])
        px(img, x + 1, hy + 11, ink)
    elif phase == "error":
        rect(draw, x - 2, hy + 12, 4, 2, ink)
    else:
        draw.line([(x - 2, hy + 12), (x + 1, hy + 12)], fill=ink)

    # Arms & Emotes by Phase
    if phase == "work":
        tilt = frame % 4
        arm_y = by + 4 + (1 if tilt in (1, 2) else 0)
        rect(draw, x - 14, arm_y, 7, 4, ink)
        rect(draw, x - 13, arm_y + 1, 6, 2, p["hazmat"])
        rect(draw, x - 16, arm_y, 4, 4, ink)
        rect(draw, x - 15, arm_y + 1, 2, 2, p["glove_walt"])
        bx = x - 20
        by_b = arm_y - 1 + (1 if tilt in (1, 2) else 0)
        rect(draw, bx, by_b, 5, 5, ink)
        rect(draw, bx + 1, by_b + 1, 3, 3, p["glass"])
        rect(draw, bx + 1, by_b + 2, 3, 2, p["blue_mid"])
        px(img, bx + 1, by_b + 2, p["blue_hi"])
        if tilt in (1, 2):
            for dy in range(0, 6):
                px(img, bx - 1, by_b + 4 + dy, p["blue_hi"] if dy % 2 == 0 else p["blue_mid"])
        rect(draw, x + 6, by + 5, 4, 7, ink)
        rect(draw, x + 7, by + 6, 2, 5, p["hazmat_lo"])
        rect(draw, x + 5, by + 11, 4, 4, ink)
        rect(draw, x + 6, by + 12, 2, 2, p["glove_walt"])
    elif phase == "think":
        # Hand touching chin/glasses thoughtfully + animated "..." thinking bubble!
        rect(draw, x - 10, by + 4, 4, 8, ink)
        rect(draw, x - 9, by + 5, 2, 6, p["hazmat_hi"])
        rect(draw, x - 9, by + 11, 4, 3, ink)
        rect(draw, x - 8, by + 12, 2, 1, p["glove_walt"])
        # Right hand raised to chin!
        rect(draw, x + 5, by + 1, 4, 6, ink)
        rect(draw, x + 6, by + 2, 2, 4, p["hazmat"])
        rect(draw, x + 3, by - 2, 4, 4, ink)
        rect(draw, x + 4, by - 1, 2, 2, p["glove_walt_hi"])
        # Animated "..." thinking bubble above head!
        ey = hy - 10
        rect(draw, x - 5, ey, 11, 7, ink)
        rect(draw, x - 4, ey + 1, 9, 5, p["white"])
        px(img, x, ey + 7, ink)
        px(img, x, ey + 6, p["white"])
        active_dot = frame % 3
        for di in range(3):
            dc = p["blue_mid"] if di == active_dot else p["metal_lo"]
            px(img, x - 3 + di * 3, ey + 3, dc)
            px(img, x - 2 + di * 3, ey + 3, dc)
    elif phase == "error":
        # Hands out bracing / grimacing + "!" red warning bubble
        rect(draw, x - 11, by + 3, 4, 7, ink)
        rect(draw, x - 10, by + 4, 2, 5, p["hazmat_hi"])
        rect(draw, x + 7, by + 3, 4, 7, ink)
        rect(draw, x + 8, by + 4, 2, 5, p["hazmat_lo"])
        ey = hy - 11 + (frame % 2)
        rect(draw, x - 4, ey, 9, 8, ink)
        rect(draw, x - 3, ey + 1, 7, 6, p["white"])
        px(img, x, ey + 8, ink)
        px(img, x, ey + 7, p["white"])
        # Red "!" inside bubble
        rect(draw, x, ey + 2, 1, 3, p["err"])
        px(img, x, ey + 6, p["err"])
    elif phase == "done":
        # Smug proud boss pose holding up blue crystal!
        rect(draw, x - 11, by + 4, 4, 7, ink)
        rect(draw, x - 10, by + 5, 2, 5, p["hazmat_hi"])
        rect(draw, x - 8, by + 9, 4, 3, ink)
        rect(draw, x - 7, by + 10, 2, 1, p["glove_walt"])
        lift_y = by + 1 + bob
        rect(draw, x + 6, lift_y + 2, 5, 5, ink)
        rect(draw, x + 7, lift_y + 3, 3, 3, p["hazmat"])
        rect(draw, x + 9, lift_y - 1, 4, 4, ink)
        rect(draw, x + 10, lift_y, 2, 2, p["glove_walt_hi"])
        px(img, x + 11, lift_y - 3, p["blue_hi"])
        px(img, x + 10, lift_y - 2, p["blue_mid"])
        px(img, x + 11, lift_y - 2, p["blue_spark"])
        px(img, x + 12, lift_y - 2, p["blue_dark"])
        sp_phase = frame % 4
        if sp_phase in (0, 1):
            draw_sparkle(img, x + 8, hy + 2, p["gold"], size=1, phase=sp_phase)
        # Floating blue crystal emote bubble!
        ey = hy - 11 + (0 if (frame % 4) < 2 else 1)
        rect(draw, x - 4, ey, 9, 8, ink)
        rect(draw, x - 3, ey + 1, 7, 6, p["white"])
        px(img, x, ey + 8, ink)
        px(img, x, ey + 7, p["white"])
        px(img, x, ey + 2, p["blue_spark"])
        px(img, x - 1, ey + 3, p["blue_hi"])
        px(img, x, ey + 3, p["blue_mid"])
        px(img, x + 1, ey + 3, p["blue_dark"])
        px(img, x - 1, ey + 4, p["blue_mid"])
        px(img, x, ey + 4, p["blue_hi"])
        px(img, x + 1, ey + 4, p["blue_dark"])
        px(img, x, ey + 5, p["blue_dark"])
    else:  # canceled / idle
        rect(draw, x - 10, by + 4, 3, 10, ink)
        rect(draw, x - 9, by + 5, 1, 8, p["hazmat_hi"])
        rect(draw, x + 7, by + 4, 3, 10, ink)
        rect(draw, x + 8, by + 5, 1, 8, p["hazmat_lo"])


# ---------------------------------------------------------------------------
# Left Lab Equipment (x=24..54)
# ---------------------------------------------------------------------------
def draw_left_lab_gear(img, draw, p, base_x, bench_y, frame, phase):
    ink = p["ink"]
    rect(draw, base_x + 2, bench_y + 5, 16, 3, ink)
    rect(draw, base_x + 3, bench_y + 6, 14, 1, p["metal"])
    rect(draw, base_x + 5, bench_y - 34, 2, 40, ink)
    draw.line([(base_x + 5, bench_y - 34), (base_x + 5, bench_y + 5)], fill=p["metal_hi"])

    cx = base_x + 12
    cy = bench_y - 30
    rect(draw, base_x + 6, cy + 6, 6, 2, p["metal_lo"])
    rect(draw, base_x + 6, cy + 16, 6, 2, p["metal_lo"])
    rect(draw, cx, cy, 8, 22, ink)
    rect(draw, cx + 1, cy + 1, 6, 20, p["glass_edge"])
    rect(draw, cx + 2, cy + 1, 4, 20, p["glass"])
    for i in range(6):
        yy = cy + 3 + i * 3
        active = phase == "work" and ((i + frame) % 2 == 0)
        c_col = p["blue_hi"] if active else p["blue_mid"]
        draw.line([(cx + 2, yy), (cx + 5, yy + 1)], fill=c_col)
    draw.line([(cx + 1, cy - 3), (cx + 6, cy - 3)], fill=ink)
    draw.line([(cx + 2, cy - 2), (cx + 5, cy - 2)], fill=p["glass_hi"])
    draw.line([(cx + 3, cy - 1), (cx + 4, cy - 1)], fill=p["blue_mid"])

    if phase == "work":
        drop_y = bench_y - 7 + (frame % 3) * 2
        px(img, cx + 3, drop_y, p["blue_hi"])
        px(img, cx + 4, drop_y + 1, p["blue_mid"])

    fx = base_x + 14
    fy = bench_y - 4
    if p["ambient_glow"] and phase != "canceled":
        glow_col = p["err"] if phase == "error" else p["blue_mid"]
        draw_soft_glow(img, fx + 6, fy + 4, 14, glow_col, 0.24 if phase == "work" else 0.16)
    draw.line([(fx + 1, bench_y + 5), (fx + 1, bench_y + 11)], fill=ink)
    draw.line([(fx + 11, bench_y + 5), (fx + 11, bench_y + 11)], fill=ink)
    rect(draw, fx, bench_y + 4, 13, 2, p["metal_lo"])
    rect(draw, fx + 4, fy - 4, 5, 5, ink)
    rect(draw, fx + 5, fy - 3, 3, 4, p["glass"])
    rect(draw, fx + 2, fy, 9, 8, ink)
    rect(draw, fx + 1, fy + 2, 11, 5, ink)
    rect(draw, fx + 2, fy + 1, 9, 6, p["glass"])
    liq_top = fy + 3 + (1 if (frame % 2 == 0) and phase == "work" else 0)
    liq_col = p["smoke"] if phase == "error" else p["blue_mid"]
    rect(draw, fx + 2, liq_top, 9, fy + 7 - liq_top, liq_col)
    rect(draw, fx + 3, liq_top, 6, 1, p["smoke_hi"] if phase == "error" else p["blue_hi"])
    px(img, fx + 3, fy + 2, p["glass_hi"])
    if phase in ("work", "think"):
        b_y = fy + 5 - (frame % 3)
        px(img, fx + 5 + (frame % 2), b_y, p["blue_spark"])
    if phase == "work":
        v1 = (frame * 2) % 8
        blend_px(img, fx + 6 + (frame % 2), fy - 5 - v1, p["blue_hi"], 0.65)
    elif phase == "error":
        # Cartoon smoke puffs rising out of flask!
        s_off = (frame % 4) * 3
        draw_smoke_puff(img, draw, p, fx + 6, fy - 8 - s_off, 4)
        draw_smoke_puff(img, draw, p, fx + 3 + (frame % 2), fy - 16 - (s_off // 2), 5)

    # Bunsen Burner
    bx = fx + 5
    rect(draw, bx - 1, bench_y + 10, 5, 2, ink)
    rect(draw, bx, bench_y + 10, 3, 1, p["metal"])
    rect(draw, bx + 1, bench_y + 7, 1, 3, p["metal_hi"])
    if phase == "work":
        flame_h = 4 if (frame % 2 == 0) else 5  # roaring flame!
    elif phase == "think":
        flame_h = 2 if (frame % 4 < 2) else 3   # gentle simmer
    elif phase == "done":
        flame_h = 2
    else:  # error or canceled -> flame off!
        flame_h = 0
    for dy in range(flame_h):
        px(img, bx + 1, bench_y + 6 - dy, p["flame_in"] if dy == 0 else p["flame_out"])
    if flame_h >= 3:
        px(img, bx, bench_y + 6, p["flame_out"])
        px(img, bx + 2, bench_y + 6, p["flame_out"])


# ---------------------------------------------------------------------------
# Jesse Pinkman Pixel Sprite (Right side, x=392..424)
# ---------------------------------------------------------------------------
def draw_jesse(img, draw, p, x, bench_y, frame, phase):
    ink = p["ink"]
    if phase == "work":
        bob = 1 if (frame % 4) in (0, 3) else 0
    elif phase == "done":
        bob = -2 if (frame % 4) in (1, 2) else 0
    elif phase == "error":
        bob = -1 if (frame % 2 == 0) else 0
    else:
        bob = 0

    hy = bench_y - 33 + bob
    by = bench_y - 16 + (bob if phase == "done" else 0)

    # Torso
    rect(draw, x - 7, by, 14, bench_y - by, ink)
    rect(draw, x - 6, by + 1, 12, max(1, bench_y - by - 1), p["hazmat"])
    rect(draw, x - 6, by + 1, 3, max(1, bench_y - by - 1), p["hazmat_hi"])
    rect(draw, x + 3, by + 2, 3, max(1, bench_y - by - 2), p["hazmat_lo"])
    rect(draw, x - 2, by + 1, 4, 4, ink)
    rect(draw, x - 1, by + 1, 2, 3, p["white"] if not p["ambient_glow"] else p["metal_lo"])
    draw.line([(x, by + 5), (x, bench_y - 1)], fill=p["hazmat_lo"])

    # Rounded Beanie
    rect(draw, x - 4, hy, 8, 1, ink)
    rect(draw, x - 5, hy + 1, 10, 1, ink)
    rect(draw, x - 6, hy + 2, 12, 5, ink)
    rect(draw, x - 4, hy + 1, 8, 1, p["beanie"])
    rect(draw, x - 5, hy + 2, 10, 4, p["beanie"])
    rect(draw, x - 4, hy + 2, 4, 2, p["beanie_hi"])
    rect(draw, x - 6, hy + 4, 12, 3, ink)
    rect(draw, x - 5, hy + 5, 10, 1, p["beanie_lo"])
    for rx in range(x - 4, x + 5, 2):
        px(img, rx, hy + 5, p["beanie_hi"])

    # Rounded Face
    rect(draw, x - 6, hy + 7, 12, 8, ink)
    rect(draw, x - 5, hy + 15, 10, 1, ink)
    rect(draw, x - 5, hy + 7, 10, 7, p["skin"])
    rect(draw, x - 4, hy + 14, 8, 1, p["skin"])
    rect(draw, x + 3, hy + 7, 2, 7, p["skin_lo"])
    px(img, x - 6, hy + 10, p["skin"])
    px(img, x + 5, hy + 10, p["skin_lo"])
    draw.line([(x - 3, hy + 14), (x + 2, hy + 14)], fill=p["skin_lo"])

    # Expressive Oval Eyes
    rect(draw, x - 4, hy + 8, 3, 3, p["white"])
    rect(draw, x + 1, hy + 8, 3, 3, p["white"])

    if phase == "work":
        px(img, x - 2, hy + 9, ink)
        px(img, x + 3, hy + 9, ink)
        rect(draw, x - 2, hy + 12, 4, 2, ink)
        px(img, x - 1, hy + 12, p["white"])
        px(img, x, hy + 12, p["white"])
    elif phase == "think":
        # Looking up/right checking the pressure gauge!
        px(img, x - 2, hy + 8, ink)
        px(img, x + 3, hy + 8, ink)
        draw.line([(x - 2, hy + 12), (x + 1, hy + 12)], fill=ink)
    elif phase == "error":
        # Panicked wide eyes + shocked "O" mouth!
        px(img, x - 3, hy + 9, ink)
        px(img, x + 2, hy + 9, ink)
        rect(draw, x - 2, hy + 12, 4, 3, ink)
        rect(draw, x - 1, hy + 13, 2, 1, (220, 96, 96))
    elif phase == "done":
        px(img, x - 3, hy + 9, ink)
        px(img, x + 2, hy + 9, ink)
        rect(draw, x - 3, hy + 12, 6, 3, ink)
        rect(draw, x - 2, hy + 12, 4, 1, p["white"])
        rect(draw, x - 2, hy + 13, 4, 1, (220, 96, 96))
    else:
        px(img, x - 3, hy + 9, ink)
        px(img, x + 2, hy + 9, ink)
        draw.line([(x - 1, hy + 12), (x + 1, hy + 12)], fill=ink)

    # Arms & Action
    if phase == "work":
        stir = frame % 4
        rect(draw, x - 9, by + 4, 3, 8, ink)
        rect(draw, x - 8, by + 5, 1, 6, p["hazmat_hi"])
        rect(draw, x - 9, by + 11, 4, 3, ink)
        rect(draw, x - 8, by + 12, 2, 1, p["glove_jesse"])
        ay = by + 4 + (1 if stir in (1, 2) else 0)
        rect(draw, x + 6, ay, 7, 4, ink)
        rect(draw, x + 6, ay + 1, 6, 2, p["hazmat"])
        rect(draw, x + 12, ay, 4, 4, ink)
        rect(draw, x + 13, ay + 1, 2, 2, p["glove_jesse_hi"])
        rod_x = x + 15 + (1 if stir in (1, 2) else 0)
        draw.line([(rod_x, ay + 2), (rod_x + 2, bench_y + 4)], fill=p["glass_hi"])
    elif phase == "think":
        # Scratching head / watching gauge calmly
        rect(draw, x - 9, by + 4, 3, 9, ink)
        rect(draw, x - 8, by + 5, 1, 7, p["hazmat_hi"])
        rect(draw, x + 6, by + 1, 4, 7, ink)
        rect(draw, x + 7, by + 2, 2, 5, p["hazmat"])
        rect(draw, x + 5, by - 2, 4, 3, ink)
        rect(draw, x + 6, by - 1, 2, 1, p["glove_jesse_hi"])
    elif phase == "error":
        # Hands up near beanie in panic!
        rect(draw, x - 10, by - 2, 4, 7, ink)
        rect(draw, x - 9, by - 1, 2, 5, p["hazmat_hi"])
        rect(draw, x - 9, by - 5, 4, 3, ink)
        rect(draw, x - 8, by - 4, 2, 1, p["glove_jesse_hi"])
        rect(draw, x + 6, by - 2, 4, 7, ink)
        rect(draw, x + 7, by - 1, 2, 5, p["hazmat"])
        rect(draw, x + 5, by - 5, 4, 3, ink)
        rect(draw, x + 6, by - 4, 2, 1, p["glove_jesse_hi"])
    elif phase == "done":
        rect(draw, x - 11, by - 4, 5, 8, ink)
        rect(draw, x - 10, by - 3, 3, 6, p["hazmat_hi"])
        rect(draw, x - 11, by - 7, 4, 4, ink)
        rect(draw, x - 10, by - 6, 2, 2, p["glove_jesse_hi"])
        rect(draw, x + 6, by - 4, 5, 8, ink)
        rect(draw, x + 7, by - 3, 3, 6, p["hazmat"])
        rect(draw, x + 7, by - 7, 4, 4, ink)
        rect(draw, x + 8, by - 6, 2, 2, p["glove_jesse_hi"])
        fx = x + 9
        fy = by - 13
        rect(draw, fx, fy, 5, 6, ink)
        rect(draw, fx + 1, fy + 1, 3, 4, p["glass"])
        rect(draw, fx + 1, fy + 3, 3, 2, p["green_mid"])
        px(img, fx + 2, fy + 3, p["green_hi"])
        sp = frame % 4
        if sp in (0, 2):
            draw_sparkle(img, x - 12, hy + 2, p["gold"], size=1, phase=1)
        if sp in (1, 3):
            draw_sparkle(img, x + 13, hy, p["green_hi"], size=1, phase=1)
        ey = hy - 11 + (0 if (frame % 4) in (1, 2) else 1)
        rect(draw, x - 4, ey, 9, 8, ink)
        rect(draw, x - 3, ey + 1, 7, 6, p["white"])
        px(img, x, ey + 8, ink)
        px(img, x, ey + 7, p["white"])
        px(img, x - 1, ey + 2, p["gold"])
        px(img, x - 1, ey + 3, p["gold"])
        px(img, x - 1, ey + 5, p["gold"])
        px(img, x + 1, ey + 2, p["green_dark"])
        px(img, x + 1, ey + 3, p["green_mid"])
        px(img, x + 1, ey + 5, p["green_dark"])
    else:  # canceled
        rect(draw, x - 9, by + 4, 3, 9, ink)
        rect(draw, x - 8, by + 5, 1, 7, p["hazmat_hi"])
        rect(draw, x + 6, by + 4, 3, 9, ink)
        rect(draw, x + 7, by + 5, 1, 7, p["hazmat_lo"])


# ---------------------------------------------------------------------------
# Right Lab Equipment (x=424..456)
# ---------------------------------------------------------------------------
def draw_right_lab_gear(img, draw, p, base_x, bench_y, frame, phase):
    ink = p["ink"]
    fx = base_x + 2
    fy = bench_y - 2
    if p["ambient_glow"] and phase != "canceled":
        gcol = p["err"] if phase == "error" else p["green_mid"]
        draw_soft_glow(img, fx + 7, fy + 6, 16, gcol, 0.25 if phase == "work" else 0.16)
    rect(draw, fx + 4, fy - 5, 5, 6, ink)
    rect(draw, fx + 5, fy - 4, 3, 5, p["glass"])
    for row in range(10):
        half = 2 + row // 2
        cx = fx + 6
        draw.line([(cx - half - 1, fy + row), (cx + half + 1, fy + row)], fill=ink)
        liq = p["smoke"] if phase == "error" else p["green_mid"]
        col = liq if row >= 3 else p["glass"]
        draw.line([(cx - half, fy + row), (cx + half, fy + row)], fill=col)
    draw.line([(fx, fy + 10), (fx + 12, fy + 10)], fill=ink)
    men_y = fy + 3 + (1 if (frame % 2 == 0) and phase == "work" else 0)
    draw.line([(fx + 3, men_y), (fx + 9, men_y)], fill=p["smoke_hi"] if phase == "error" else p["green_hi"])
    px(img, fx + 3, fy + 5, p["glass_hi"])

    if phase in ("work", "think", "done"):
        b1 = frame % 4
        px(img, fx + 6, fy + 8 - b1, p["green_spark"])
        px(img, fx + 8, fy + 9 - ((b1 + 2) % 4), p["green_hi"])
        fb = frame % 6
        px(img, fx + 6 + (fb % 2), fy - 7 - fb * 2, p["green_hi"])
        if phase == "work":
            px(img, fx + 5, fy - 9 - ((fb + 3) % 6) * 2, p["green_spark"])
    elif phase == "error":
        s_off = (frame % 4) * 3
        draw_smoke_puff(img, draw, p, fx + 6, fy - 9 - s_off, 4)
        draw_smoke_puff(img, draw, p, fx + 9, fy - 17 - (s_off // 2), 5)

    gx = base_x + 18
    rect(draw, gx + 6, bench_y - 30, 2, 38, ink)
    draw.line([(gx + 6, bench_y - 30), (gx + 6, bench_y + 7)], fill=p["metal"])
    rect(draw, gx + 2, bench_y - 34, 9, 9, ink)
    rect(draw, gx + 3, bench_y - 33, 7, 7, p["white"])
    px(img, gx + 6, bench_y - 30, ink)
    if phase == "work":
        needle_dirs = [(-2, -2), (0, -2), (2, -2), (2, 0)]
        ndx, ndy = needle_dirs[frame % 4]
    elif phase == "error":
        ndx, ndy = (2, 2) if (frame % 2 == 0) else (2, 0)
    elif phase == "think":
        ndx, ndy = (0, -2) if (frame % 4 < 2) else (-1, -2)
    elif phase == "done":
        ndx, ndy = (2, -2)
    else:
        ndx, ndy = (-2, 1)
    draw.line([(gx + 6, bench_y - 30), (gx + 6 + ndx, bench_y - 30 + ndy)], fill=(220, 52, 52))

    for i in range(6):
        ty = bench_y - 22 + i * 3
        tx = gx + (0 if i % 2 == 0 else 2)
        pulse = (phase == "work") and ((i - frame) % 3 == 0)
        rect(draw, tx, ty, 5, 2, ink)
        tcol = p["smoke"] if phase == "error" else (p["green_spark"] if pulse else p["green_mid"])
        draw.line([(tx + 1, ty), (tx + 3, ty)], fill=tcol)

    rx = base_x + 15
    ry = bench_y + 2
    rect(draw, rx, ry + 7, 15, 5, ink)
    rect(draw, rx + 1, ry + 8, 13, 3, p["wood"])
    draw.line([(rx + 1, ry + 10), (rx + 13, ry + 10)], fill=p["wood_lo"])
    for idx, tcol in enumerate([p["green_mid"], p["blue_mid"], p["green_hi"]]):
        tx = rx + 2 + idx * 4
        rect(draw, tx, ry, 3, 9, ink)
        px(img, tx + 1, ry + 1, p["glass_hi"])
        px(img, tx + 1, ry + 2, p["glass"])
        for ty in range(ry + 3, ry + 8):
            px(img, tx + 1, ty, tcol)


# ---------------------------------------------------------------------------
# Center Workbench: Growing Heisenberg Blue Crystal Trays + Specimen Jar
# ---------------------------------------------------------------------------
LEFT_TRAY_SHARDS = [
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
    (21, 1, 8, 9, 7),
    (30, 2, 7, 9, 7),
    (15, 2, 6, 8, 8),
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
    (-16, 12, 3),
    (18, 13, 4),
    (-22, 15, 6),
    (13, 15, 7),
    (-12, 16, 8),
    (24, 15, 8),
]


def draw_crystal_shard(img, draw, p, x, y, w, h):
    ink = p["ink"]
    for row in range(h):
        frac = (row + 1) / max(1, h)
        cur_w = max(2, int(round(w * (0.35 + 0.65 * frac))))
        lx = x + (w - cur_w) // 2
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
    px(img, x + w // 2, y - 1, ink)


def draw_tray(img, draw, p, tx, ty, tw, shards, stage, frame, phase):
    ink = p["ink"]
    if p["ambient_glow"] and stage >= 2:
        draw_soft_glow(img, tx + tw // 2, ty + 4, 14 + stage * 2, p["blue_mid"], 0.10 + stage * 0.02)

    rect(draw, tx + 2, ty, tw - 4, 1, ink)
    rect(draw, tx + 1, ty + 1, tw - 2, 11, ink)
    rect(draw, tx, ty + 3, tw, 9, ink)
    rect(draw, tx + 2, ty + 1, tw - 4, 9, p["metal_lo"])
    rect(draw, tx + 3, ty + 2, tw - 6, 7, p["metal"])
    rect(draw, tx + 4, ty + 7, tw - 8, 2, p["metal_hi"])

    for idx, (dx, dy, cw, ch, req) in enumerate(shards):
        if stage >= req:
            draw_crystal_shard(img, draw, p, tx + dx, ty + dy - ch + 3, cw, ch)
            if phase == "work" and stage == req and (frame % 4) in (0, 1):
                draw_sparkle(img, tx + dx + cw // 2, ty + dy - ch + 1, p["blue_spark"], size=1, phase=1)
            elif phase == "done" and ((frame + idx * 3) % 6 == 0):
                draw_sparkle(img, tx + dx + cw // 2, ty + dy - ch + 1, p["blue_spark"], size=1, phase=(frame + idx) % 2)

    rect(draw, tx + 1, ty + 10, tw - 2, 3, ink)
    rect(draw, tx + 2, ty + 10, tw - 4, 1, p["metal_hi"])
    rect(draw, tx + 2, ty + 11, tw - 4, 1, p["metal_lo"])


def draw_center_crystals(img, draw, p, bench_y, stage, frame, phase):
    cx = W // 2
    draw_tray(img, draw, p, cx - 74, bench_y + 2, 54, LEFT_TRAY_SHARDS, stage, frame, phase)
    draw_tray(img, draw, p, cx + 22, bench_y + 3, 52, RIGHT_TRAY_SHARDS, stage, frame, phase)

    jx = cx - 9
    jy = bench_y - 12
    ink = p["ink"]
    if p["ambient_glow"] and stage >= 1:
        draw_soft_glow(img, cx, bench_y, 12 + stage, p["blue_mid"], 0.10 + stage * 0.018)
    rect(draw, jx + 3, jy, 12, 4, ink)
    rect(draw, jx + 4, jy + 1, 10, 2, p["metal_hi"])
    draw.line([(jx + 4, jy + 2), (jx + 13, jy + 2)], fill=p["metal_lo"])
    rect(draw, jx + 1, jy + 4, 16, 20, ink)
    rect(draw, jx + 2, jy + 5, 14, 18, p["glass_edge"])
    rect(draw, jx + 3, jy + 5, 12, 18, p["glass"])
    fill_h = min(16, stage * 2)
    fill_top = jy + 23 - fill_h
    for ry in range(fill_top, jy + 23):
        for rx in range(jx + 3, jx + 15):
            hval = (rx * 7 + ry * 13) % 5
            if ry == fill_top and (rx % 3 == 0):
                c = p["glass"]
            elif hval == 0:
                c = p["blue_hi"]
            elif hval == 1:
                c = p["blue_dark"]
            elif hval == 2 and ry <= fill_top + 3:
                c = p["blue_spark"]
            else:
                c = p["blue_mid"]
            px(img, rx, ry, c)
    draw.line([(jx + 4, jy + 6), (jx + 4, jy + 21)], fill=p["glass_hi"])
    px(img, jx + 5, jy + 7, p["glass_hi"])
    if phase == "done" and (frame % 4) in (0, 1):
        draw_sparkle(img, jx + 10, jy + 8, p["blue_spark"], size=1, phase=(frame % 2))

    for ox, oy, req in LOOSE_CHUNKS:
        if stage >= req:
            lx = cx + ox
            ly = bench_y + oy
            rect(draw, lx - 1, ly, 4, 3, ink)
            px(img, lx, ly + 1, p["blue_hi"])
            px(img, lx + 1, ly + 1, p["blue_mid"])
            px(img, lx, ly, p["blue_spark"])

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
def render_state_frame(mode, phase, stage, pct, frame, bench_y=214, is_home=False):
    p = PALETTES[mode]
    img = Image.new("RGB", (W, H), p["wall"])
    draw = ImageDraw.Draw(img)

    draw_room_and_bench(img, draw, p, bench_y, is_home=is_home)
    draw_walt(img, draw, p, 72, bench_y, frame, phase)
    draw_jesse(img, draw, p, 408, bench_y, frame, phase)
    draw_left_lab_gear(img, draw, p, 24, bench_y, frame, phase)
    draw_right_lab_gear(img, draw, p, 424, bench_y, frame, phase)
    draw_center_crystals(img, draw, p, bench_y, stage, frame, phase)
    draw_purity_bar(img, draw, p, bench_y, phase, pct, frame)
    return img


def save_webp(path, frames, duration_ms):
    frames[0].save(
        path,
        format="WEBP",
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        lossless=True,
        method=4,
    )
    return os.path.getsize(path) / 1024.0


def render_all(out_assets_dir=ASSETS_DIR, out_previews_dir=PREVIEWS_DIR, make_previews=True):
    out_assets_dir = Path(out_assets_dir)
    out_assets_dir.mkdir(parents=True, exist_ok=True)
    total_kb = 0.0

    # Dedicated state animations for hooks.json real-time state sync!
    # Tiers 1..4 represent real progress (step count) during Think & Work!
    state_specs = [
        # (suffix, phase, stage, pct, n_frames, duration_ms)
        ("think-1", "think", 1, 20, 8, 280),
        ("think-2", "think", 3, 45, 8, 280),
        ("think-3", "think", 5, 70, 8, 280),
        ("think-4", "think", 7, 90, 8, 280),
        ("work-1", "work", 2, 30, 8, 200),
        ("work-2", "work", 4, 55, 8, 200),
        ("work-3", "work", 6, 80, 8, 200),
        ("work-4", "work", 7, 95, 8, 200),
        ("error", "error", 3, 35, 8, 220),
        ("canceled", "canceled", 2, 25, 4, 500),
        ("done", "done", 8, 100, 12, 240),
    ]

    for mode in ("dark", "light"):
        for suffix, phase, stage, pct, nf, dur in state_specs:
            frames = [
                render_state_frame(mode, phase, stage, pct, f, bench_y=214, is_home=False)
                for f in range(nf)
            ]
            fp = out_assets_dir / f"chat-{mode}-{suffix}.webp"
            kb = save_webp(fp, frames, dur)
            total_kb += kb

        # Full story loop for Home (elevated bench_y=128) & fallback chat-{mode}.webp
        home_frames = []
        story_frames = []
        for f in range(48):
            if f < 8:
                ph, st, pc = "think", 1, 20
            elif f < 32:
                ph = "work"
                st = min(7, 2 + (f - 8) // 4)
                pc = min(95, 30 + (f - 8) * 3)
            elif f < 46:
                ph, st, pc = "done", 8, 100
            else:
                ph, st, pc = "think", 2, 20
            home_frames.append(render_state_frame(mode, ph, st, pc, f, bench_y=128, is_home=True))
            story_frames.append(render_state_frame(mode, ph, st, pc, f, bench_y=214, is_home=False))

        total_kb += save_webp(out_assets_dir / f"home-{mode}.webp", home_frames, 240)
        total_kb += save_webp(out_assets_dir / f"chat-{mode}.webp", story_frames, 240)

        if make_previews and out_previews_dir:
            out_previews_dir = Path(out_previews_dir)
            out_previews_dir.mkdir(parents=True, exist_ok=True)
            prev_frames = [fr.resize((W * 2, H * 2), Image.Resampling.NEAREST) for fr in story_frames]
            save_webp(out_previews_dir / f"preview-{mode}.webp", prev_frames, 240)

            # Export crisp 2x cropped animated workbench strips for every hook state!
            showcase_states = [
                ("think", "think", 2, 45, 8, 280),
                ("work", "work", 5, 80, 8, 200),
                ("error", "error", 3, 35, 8, 220),
                ("canceled", "canceled", 2, 25, 4, 500),
                ("done", "done", 8, 100, 12, 240),
            ]
            for sname, ph, st, pc, nf, dur in showcase_states:
                s_frames = [
                    render_state_frame(mode, ph, st, pc, f, bench_y=214, is_home=False)
                    .crop((0, 162, W, 248))
                    .resize((W * 2, 86 * 2), Image.Resampling.NEAREST)
                    for f in range(nf)
                ]
                save_webp(out_previews_dir / f"state-{sname}-{mode}.webp", s_frames, dur)

    print(f"Rendered all states for dark & light! Total assets size: {total_kb:.1f} KiB")


if __name__ == "__main__":
    render_all()
