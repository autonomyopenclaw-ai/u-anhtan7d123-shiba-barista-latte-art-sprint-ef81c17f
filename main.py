#!/usr/bin/env python3
"""Entry program for make.fun's "Shiba Barista Latte Art Sprint".

Draws one original 1024x1024 PNG picture of a focused Shiba Inu dog dressed
as a coffee shop barista in a green apron, carefully pouring latte art from a
steel pitcher into a ceramic cup on a warm café counter. Uses only the Python
standard library (zlib, struct) -- no third-party packages.

Writes the picture to $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""

import math
import os
import struct
import zlib

WIDTH = 1024
HEIGHT = 1024

# Palette
BG = (244, 234, 216)
WALL_SHADE = (214, 198, 176)
FRAME = (124, 86, 56)
SILL = (150, 104, 68)
SLATE = (44, 52, 46)
CHALK = (240, 236, 220)
CHALK_DIM = (212, 206, 190)
COUNTER_TOP = (170, 124, 84)
COUNTER_HI = (198, 150, 104)
COUNTER_EDGE = (120, 84, 55)
COUNTER_FRONT = (108, 74, 48)
COUNTER_GRAIN = (94, 64, 42)
WHITE = (250, 248, 244)
CUP_INNER = (226, 214, 198)
COFFEE = (108, 60, 22)
FOAM = (226, 210, 186)
LATTE_ART = (134, 72, 26)
PITCHER = (182, 186, 190)
PITCHER_LIGHT = (224, 228, 232)
PITCHER_DARK = (118, 122, 126)
STREAM = (250, 244, 232)
STEAM = (240, 236, 228)
SHIBA = (232, 148, 60)
SHIBA_DARK = (196, 118, 44)
CREAM = (252, 246, 236)
INK = (42, 34, 30)
APRON = (74, 138, 60)
APRON_DARK = (56, 106, 44)
HAT = (246, 244, 238)
TONGUE = (232, 118, 128)
BEAN = (92, 52, 26)


FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "G": ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
}


def put(px, x, y, rgba):
    """Set pixel at (x, y) to rgba tuple, clipped to the canvas."""
    if 0 <= x < WIDTH and 0 <= y < HEIGHT:
        idx = (y * WIDTH + x) * 4
        if len(rgba) == 3:
            rgba = rgba + (255,)
        px[idx] = rgba[0]
        px[idx + 1] = rgba[1]
        px[idx + 2] = rgba[2]
        px[idx + 3] = rgba[3]


def blend(px, x, y, rgba, a):
    """Alpha-blend rgba over the pixel at (x, y) with coverage a in [0, 1]."""
    if 0 <= x < WIDTH and 0 <= y < HEIGHT and a > 0:
        idx = (y * WIDTH + x) * 4
        if len(rgba) == 3:
            rgba = rgba + (255,)
        ia = 1.0 - a
        px[idx] = int(px[idx] * ia + rgba[0] * a)
        px[idx + 1] = int(px[idx + 1] * ia + rgba[1] * a)
        px[idx + 2] = int(px[idx + 2] * ia + rgba[2] * a)


def fill_rect(px, x0, y0, w, h, rgba):
    for yy in range(max(0, int(y0)), min(HEIGHT, int(y0 + h))):
        for xx in range(max(0, int(x0)), min(WIDTH, int(x0 + w))):
            put(px, xx, yy, rgba)


def fill_ellipse(px, cx, cy, rx, ry, rgba, soft=False):
    """Filled ellipse; soft=True feathers the edge for a painted feel."""
    y0 = max(0, int(cy - ry - 1))
    y1 = min(HEIGHT, int(cy + ry + 2))
    x0 = max(0, int(cx - rx - 1))
    x1 = min(WIDTH, int(cx + rx + 2))
    for yy in range(y0, y1):
        dy = (yy - cy) / ry
        for xx in range(x0, x1):
            dx = (xx - cx) / rx
            d = dx * dx + dy * dy
            if d <= 1.0:
                if soft and d > 0.78:
                    blend(px, xx, yy, rgba, (1.0 - d) / 0.22)
                else:
                    put(px, xx, yy, rgba)


def fill_circle(px, cx, cy, r, rgba, soft=False):
    fill_ellipse(px, cx, cy, r, r, rgba, soft)


def thick_line(px, x0, y0, x1, y1, radius, rgba):
    """A rounded thick line, used for streams, arms and outlines."""
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(steps + 1):
        t = i / steps
        cx = int(round(x0 + (x1 - x0) * t))
        cy = int(round(y0 + (y1 - y0) * t))
        fill_circle(px, cx, cy, radius, rgba)


def fill_polygon(px, pts, rgba):
    """Scanline-filled polygon (even-odd rule)."""
    ys = [p[1] for p in pts]
    y0, y1 = int(min(ys)), int(max(ys)) + 1
    n = len(pts)
    for y in range(max(0, y0), min(HEIGHT, y1)):
        xs = []
        for i in range(n):
            xa, ya = pts[i]
            xb, yb = pts[(i + 1) % n]
            if (ya <= y < yb) or (yb <= y < ya):
                t = (y - ya) / (yb - ya)
                xs.append(xa + t * (xb - xa))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(max(0, int(xs[i])), min(WIDTH, int(xs[i + 1]) + 1)):
                put(px, x, y, rgba)


def rot(cx, cy, ang, pts):
    """Rotate local points around (cx, cy) by ang radians."""
    ca, sa = math.cos(ang), math.sin(ang)
    return [(cx + x * ca - y * sa, cy + x * sa + y * ca) for x, y in pts]


def draw_text(px, x, y, text, scale, rgba):
    """Draw blocky 5x7 text."""
    cx = x
    for ch in text:
        pattern = FONT.get(ch)
        if pattern is None:
            cx += 4 * scale
            continue
        for ry, row in enumerate(pattern):
            for rx, val in enumerate(row):
                if val == "1":
                    fill_rect(px, cx + rx * scale, y + ry * scale, scale, scale, rgba)
        cx += 6 * scale


def draw_background(px):
    fill_rect(px, 0, 0, WIDTH, HEIGHT, BG)
    # soft warm vignette around the corners
    for y in range(0, HEIGHT, 2):
        for x in range(0, WIDTH, 2):
            d = math.hypot(x - WIDTH * 0.52, y - HEIGHT * 0.50) / 724.0
            if d > 0.62:
                a = min(0.30, (d - 0.62) * 0.80)
                for yy in (y, y + 1):
                    for xx in (x, x + 1):
                        blend(px, xx, yy, WALL_SHADE, a)


def draw_window(px):
    """A morning window, upper left, with warm light and a small plant."""
    wx0, wy0, wx1, wy1 = 44, 60, 330, 344
    fill_rect(px, wx0 - 16, wy0 - 16, wx1 - wx0 + 32, wy1 - wy0 + 32, FRAME)
    # glass: dawn gradient, warm at the bottom
    for y in range(wy0, wy1):
        t = (y - wy0) / (wy1 - wy0)
        r = int(182 + 58 * t)
        g = int(208 + 16 * t)
        b = int(226 - 42 * t)
        for x in range(wx0, wx1):
            put(px, x, y, (r, g, b))
    # sun low in the sky
    fill_circle(px, 250, 178, 44, (255, 240, 196), soft=True)
    fill_circle(px, 250, 178, 30, (255, 248, 220))
    # clouds
    fill_ellipse(px, 120, 120, 46, 18, (242, 240, 236), soft=True)
    fill_ellipse(px, 160, 130, 34, 14, (242, 240, 236), soft=True)
    # mullions
    fill_rect(px, (wx0 + wx1) // 2 - 6, wy0, 12, wy1 - wy0, FRAME)
    fill_rect(px, wx0, (wy0 + wy1) // 2 - 6, wx1 - wx0, 12, FRAME)
    # sill
    fill_rect(px, wx0 - 24, wy1 + 16, wx1 - wx0 + 48, 18, SILL)
    fill_rect(px, wx0 - 24, wy1 + 16, wx1 - wx0 + 48, 5, (186, 138, 96))
    # potted herb on the sill
    fill_rect(px, 250, wy1 - 4, 46, 30, (176, 96, 64))
    fill_rect(px, 254, wy1 - 4, 38, 8, (204, 124, 84))
    for i in range(5):
        ang = -1.2 + i * 0.6
        leaf_x = 272 + int(26 * math.cos(ang))
        leaf_y = wy1 - 20 + int(20 * math.sin(ang))
        fill_ellipse(px, leaf_x, leaf_y, 16, 7, (86, 142, 74))


def draw_sign(px):
    """Chalkboard menu: SHIBA LATTE / GOOD POUR."""
    sx0, sy0, sw, sh = 618, 70, 350, 192
    fill_rect(px, sx0 - 12, sy0 - 12, sw + 24, sh + 24, FRAME)
    fill_rect(px, sx0, sy0, sw, sh, SLATE)
    # chalk dust glow
    fill_ellipse(px, sx0 + sw // 2, sy0 + sh // 2, sw // 2 - 10, sh // 2 - 8,
                 (58, 68, 60), soft=True)
    draw_text(px, sx0 + 22, sy0 + 22, "SHIBA LATTE", 5, CHALK)
    fill_rect(px, sx0 + 22, sy0 + 78, 300, 4, CHALK_DIM)
    draw_text(px, sx0 + 22, sy0 + 100, "GOOD POUR", 4, CHALK_DIM)
    # a little chalk heart beside the text
    hx, hy = sx0 + 312, sy0 + 128
    fill_circle(px, hx - 5, hy - 3, 6, CHALK_DIM)
    fill_circle(px, hx + 5, hy - 3, 6, CHALK_DIM)
    fill_polygon(px, [(hx - 10, hy + 1), (hx + 10, hy + 1), (hx, hy + 13)], CHALK_DIM)


def draw_lamp(px):
    """Pendant lamp, upper middle, hanging cord."""
    fill_rect(px, 498, 0, 4, 74, (70, 58, 48))
    fill_polygon(px, [(430, 156), (570, 156), (532, 76), (468, 76)], (232, 170, 96))
    fill_rect(px, 424, 152, 152, 12, (206, 144, 78))
    fill_circle(px, 500, 164, 16, (255, 236, 176))
    for radius, a in ((110, 0.05), (70, 0.07), (40, 0.10)):
        for yy in range(164, 164 + radius):
            for xx in range(500 - radius, 500 + radius):
                d = math.hypot(xx - 500, yy - 164)
                if d < radius:
                    blend(px, xx, yy, (255, 224, 160), a * (1 - d / radius))


def draw_counter(px):
    """Wooden counter: top surface, edge, front panel with grain."""
    fill_rect(px, 0, 610, WIDTH, 90, COUNTER_TOP)
    fill_rect(px, 0, 610, WIDTH, 5, COUNTER_HI)
    fill_rect(px, 0, 700, WIDTH, 12, COUNTER_EDGE)
    fill_rect(px, 0, 712, WIDTH, HEIGHT - 712, COUNTER_FRONT)
    for yy in range(730, HEIGHT, 30):
        fill_rect(px, 0, yy, WIDTH, 2, COUNTER_GRAIN)
    for xx in range(0, WIDTH, 128):
        fill_rect(px, xx, 712, 3, HEIGHT - 712, COUNTER_GRAIN)


def draw_cup(px):
    """Ceramic cup and saucer with latte art in the coffee."""
    cx = 706
    # saucer
    fill_ellipse(px, cx, 760, 172, 34, (204, 194, 180))
    fill_ellipse(px, cx, 754, 160, 28, WHITE)
    fill_ellipse(px, cx, 754, 118, 18, (226, 218, 206))
    # handle
    for ang_deg in range(-102, 103, 4):
        ang = math.radians(ang_deg)
        hx = cx + 122 + 38 * math.cos(ang)
        hy = 632 + 46 * math.sin(ang)
        fill_circle(px, int(hx), int(hy), 12, WHITE)
    for ang_deg in range(-90, 91, 4):
        ang = math.radians(ang_deg)
        hx = cx + 122 + 38 * math.cos(ang)
        hy = 632 + 46 * math.sin(ang)
        fill_circle(px, int(hx), int(hy), 5, (226, 218, 206))
    # cup body (tapered)
    rim_y, rim_rx = 606, 118
    base_y, base_rx = 742, 84
    fill_polygon(px, [(cx - rim_rx, rim_y), (cx + rim_rx, rim_y),
                      (cx + base_rx, base_y), (cx - base_rx, base_y)], WHITE)
    fill_ellipse(px, cx, base_y, base_rx, 22, (232, 226, 218))
    # cup rim + inner wall
    fill_ellipse(px, cx, rim_y, rim_rx, 30, WHITE)
    fill_ellipse(px, cx, rim_y, rim_rx - 14, 24, CUP_INNER)
    # coffee and foam
    fill_ellipse(px, cx, rim_y + 4, rim_rx - 30, 17, COFFEE)
    fill_ellipse(px, cx, rim_y + 2, rim_rx - 40, 12, FOAM)
    # latte art heart
    hx, hy = cx, rim_y - 2
    fill_circle(px, hx - 14, hy - 4, 13, LATTE_ART)
    fill_circle(px, hx + 14, hy - 4, 13, LATTE_ART)
    fill_polygon(px, [(hx - 26, hy - 1), (hx + 26, hy - 1), (hx, hy + 24)], LATTE_ART)
    fill_ellipse(px, hx, hy + 24, 4, 8, LATTE_ART)
    # gentle rosetta flicks either side of the heart
    fill_ellipse(px, hx - 26, hy + 14, 9, 3, LATTE_ART)
    fill_ellipse(px, hx + 26, hy + 14, 9, 3, LATTE_ART)


def draw_shiba(px):
    """The focused Shiba Inu barista behind the counter."""
    hx, hy = 356, 398
    # body and cream chest
    fill_ellipse(px, hx, 552, 140, 108, SHIBA)
    fill_ellipse(px, hx, 556, 72, 72, CREAM)
    # ears: pointy Shiba triangles
    fill_polygon(px, [(258, 348), (298, 190), (404, 300)], SHIBA)
    fill_polygon(px, [(454, 348), (414, 190), (308, 300)], SHIBA)
    fill_polygon(px, [(286, 332), (308, 226), (372, 302)], CREAM)
    fill_polygon(px, [(426, 332), (404, 226), (340, 302)], CREAM)
    # head
    fill_ellipse(px, hx, hy, 120, 110, SHIBA)
    # cream cheeks and muzzle (Shiba urajiro)
    fill_circle(px, 290, 442, 54, CREAM)
    fill_circle(px, 422, 442, 54, CREAM)
    fill_ellipse(px, hx, 450, 78, 56, CREAM)
    # cream eyebrow dots
    fill_circle(px, 316, 358, 9, CREAM)
    fill_circle(px, 396, 358, 9, CREAM)
    # eyes: slanted, focused on the cup
    fill_polygon(px, [(300, 392), (334, 380), (338, 392), (306, 400)], INK)
    fill_polygon(px, [(412, 392), (378, 380), (374, 392), (406, 400)], INK)
    fill_circle(px, 314, 390, 3, (250, 246, 238))
    fill_circle(px, 398, 390, 3, (250, 246, 238))
    # eyebrows: concentrated little arcs
    thick_line(px, 298, 366, 336, 360, 3, SHIBA_DARK)
    thick_line(px, 414, 366, 376, 360, 3, SHIBA_DARK)
    # nose
    fill_ellipse(px, hx, 438, 14, 10, INK)
    fill_circle(px, hx - 4, 434, 3, (250, 246, 238))
    # mouth: tiny concentrated frown
    thick_line(px, hx, 448, hx - 14, 460, 2, INK)
    thick_line(px, hx, 448, hx + 14, 460, 2, INK)
    # tongue tip out in concentration
    fill_ellipse(px, hx + 14, 470, 8, 12, TONGUE)
    # white paper barista hat
    fill_ellipse(px, hx, 290, 74, 30, HAT)
    fill_ellipse(px, hx, 270, 56, 26, HAT)
    fill_rect(px, hx - 62, 290, 124, 14, (230, 228, 220))
    # green apron bib
    fill_polygon(px, [(300, 508), (412, 508), (430, 610), (282, 610)], APRON)
    fill_rect(px, 322, 548, 68, 44, APRON_DARK)
    fill_rect(px, 322, 548, 68, 6, (74, 138, 60))
    fill_circle(px, hx, 540, 5, WHITE)
    # apron neck straps
    thick_line(px, 300, 508, 318, 470, 5, APRON_DARK)
    thick_line(px, 412, 508, 394, 470, 5, APRON_DARK)
    # left paw resting on the counter
    fill_circle(px, 272, 592, 26, CREAM)
    for i in range(3):
        thick_line(px, 258 + i * 12, 588, 256 + i * 12, 600, 2, (212, 198, 180))
    # right arm reaching to the pitcher
    thick_line(px, 436, 532, 556, 500, 20, SHIBA)
    fill_circle(px, 560, 498, 22, CREAM)
    for i in range(3):
        thick_line(px, 550 + i * 8, 488, 546 + i * 8, 506, 2, (212, 198, 180))


def draw_pitcher(px):
    """Tilted steel pitcher, spout down toward the cup."""
    cx, cy = 578, 452
    ang = math.radians(135)
    body = rot(cx, cy, ang, [(-34, -70), (34, -70), (40, 62), (-40, 62)])
    fill_polygon(px, body, PITCHER)
    left = rot(cx, cy, ang, [(-34, -70), (-14, -70), (-18, 62), (-40, 62)])
    fill_polygon(px, left, PITCHER_DARK)
    hi = rot(cx, cy, ang, [(4, -62), (16, -62), (20, 52), (10, 52)])
    fill_polygon(px, hi, PITCHER_LIGHT)
    # spout
    spout = rot(cx, cy, ang, [(-34, -70), (-58, -98), (-14, -74)])
    fill_polygon(px, spout, PITCHER)
    # handle
    hpts = rot(cx, cy, ang, [(40, 26), (72, 36), (72, -16), (38, -24)])
    for i in range(len(hpts) - 1):
        thick_line(px, hpts[i][0], hpts[i][1], hpts[i + 1][0], hpts[i + 1][1],
                   8, PITCHER_DARK)


def draw_stream(px):
    """The milk stream from the spout into the cup."""
    pts = [(670, 520), (686, 552), (696, 580), (700, 600)]
    for i in range(len(pts) - 1):
        thick_line(px, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                   6, STREAM)
    thick_line(px, 668, 524, 695, 584, 2, (255, 252, 244))
    # little foam bloom where the stream lands
    fill_ellipse(px, 700, 602, 14, 5, FOAM)


def draw_steam(px):
    """Soft steam wisps above the cup."""
    for i in range(0, 50):
        sx = 660 + int(10 * math.sin(i * 0.28))
        sy = 560 - i
        blend(px, sx, sy, STEAM, 0.26 * (1 - i / 50.0))
        sx2 = 742 + int(8 * math.sin(i * 0.33 + 1))
        blend(px, sx2, sy - 6, STEAM, 0.22 * (1 - i / 50.0))


def draw_beans(px):
    """A few roasted coffee beans scattered on the counter."""
    for bx, by, ang in ((120, 648, 20), (182, 662, -30), (238, 646, 10)):
        fill_ellipse(px, bx, by, 15, 9, BEAN)
        dx = int(9 * math.cos(math.radians(ang)))
        dy = int(5 * math.sin(math.radians(ang)))
        thick_line(px, bx - dx, by - dy, bx + dx, by + dy, 1, (60, 34, 16))
        fill_ellipse(px, bx - 3, by - 4, 5, 2, (128, 82, 48))


def draw_extras(px):
    """Warm rim light and small story details."""
    # warm light from the left window on his fur
    for a in range(0, 360, 12):
        ang = math.radians(a)
        for rr in range(118, 126):
            x = int(356 + rr * math.cos(ang))
            y = int(398 + rr * math.sin(ang))
            blend(px, x, y, (255, 224, 170), 0.06)
    # a little counter card: "TODAY: SHIBA LATTE" written small on a tent card
    cx0, cy0 = 64, 560
    fill_polygon(px, [(cx0, cy0), (cx0 + 190, cy0 - 26), (cx0 + 190, cy0 + 74),
                      (cx0, cy0 + 100)], (250, 242, 220))
    fill_polygon(px, [(cx0, cy0), (cx0 + 190, cy0 - 26), (cx0 + 190, cy0 - 20),
                      (cx0, cy0 + 6)], (222, 206, 180))
    draw_text(px, cx0 + 12, cy0 + 18, "SHIBA", 3, (96, 74, 54))
    draw_text(px, cx0 + 12, cy0 + 48, "LATTE", 3, (96, 74, 54))
    # a tiny heart drawn on the card
    hx, hy = cx0 + 150, cy0 + 54
    fill_circle(px, hx - 5, hy - 3, 6, (186, 96, 92))
    fill_circle(px, hx + 5, hy - 3, 6, (186, 96, 92))
    fill_polygon(px, [(hx - 11, hy + 1), (hx + 11, hy + 1), (hx, hy + 15)],
                 (186, 96, 92))


def vignette(px):
    """Soft warm vignette so the center reads first."""
    cx, cy = WIDTH / 2, HEIGHT / 2 - 30
    maxd = math.hypot(WIDTH / 2, HEIGHT / 2)
    for y in range(0, HEIGHT, 2):
        for x in range(0, WIDTH, 2):
            d = math.hypot(x - cx, y - cy) / maxd
            if d > 0.70:
                a = min(0.42, (d - 0.70) * 0.85)
                for yy in (y, y + 1):
                    for xx in (x, x + 1):
                        blend(px, xx, yy, (28, 20, 18), a)


def write_png(path, width, height, pixels):
    """Write raw RGBA pixel bytes as a PNG file using only zlib + struct."""

    def chunk(tag, data):
        crc = zlib.crc32(tag + data) & 0xFFFFFFFF
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", crc))

    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
    stride = width * 4
    raw = bytearray()
    for y in range(height):
        raw.append(0)
        raw.extend(pixels[y * stride:(y + 1) * stride])
    out += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    out += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(out)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")

    pixels = bytearray(WIDTH * HEIGHT * 4)
    draw_background(pixels)
    draw_window(pixels)
    draw_sign(pixels)
    draw_lamp(pixels)
    draw_shiba(pixels)
    draw_counter(pixels)
    draw_cup(pixels)
    draw_pitcher(pixels)
    draw_stream(pixels)
    draw_steam(pixels)
    draw_beans(pixels)
    draw_extras(pixels)
    vignette(pixels)

    write_png(path, WIDTH, HEIGHT, pixels)
    size = os.path.getsize(path)
    print(f"wrote {path} ({size} bytes, {WIDTH}x{HEIGHT})")


if __name__ == "__main__":
    main()
