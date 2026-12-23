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
BG = (242, 234, 218)            # warm cream walls
WALL_SHADE = (218, 205, 190)
COUNTER = (150, 108, 72)        # warm wood counter
COUNTER_DARK = (122, 86, 56)
WHITE = (248, 246, 242)         # ceramic cup
CUP_SHADOW = (200, 196, 190)
COFFEE = (110, 62, 24)          # coffee in cup
FOAM = (224, 208, 186)          # latte foam
LATTE_ART = (136, 74, 28)       # coffee latte-art pattern
STEAM = (236, 232, 224)
PITCHER = (180, 184, 188)       # stainless pitcher
PITCHER_LIGHT = (216, 220, 224)
PITCHER_DARK = (120, 124, 128)
STREAM = (238, 230, 214)        # pouring milk stream
SHIBA = (232, 148, 60)          # shiba fur orange
SHIBA_DARK = (194, 116, 44)
CREAM = (250, 246, 240)         # shiba cream markings
INK = (40, 32, 30)              # shiba nose/eyes
APRON = (76, 140, 60)           # barista apron green
APRON_DARK = (58, 108, 46)
HAT = (244, 244, 240)           # paper barista hat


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
    for yy in range(max(0, y0), min(HEIGHT, y0 + h)):
        for xx in range(max(0, x0), min(WIDTH, x0 + w)):
            put(px, xx, yy, rgba)


def fill_ellipse(px, cx, cy, rx, ry, rgba, soft=False):
    """Filled ellipse; soft=True feathers the edge for a painted feel."""
    y0 = max(0, cy - ry - 1)
    y1 = min(HEIGHT, cy + ry + 2)
    x0 = max(0, cx - rx - 1)
    x1 = min(WIDTH, cx + rx + 2)
    for yy in range(y0, y1):
        dy = (yy - cy) / ry
        for xx in range(x0, x1):
            dx = (xx - cx) / rx
            d = dx * dx + dy * dy
            if d <= 1.0:
                if soft and d > 0.80:
                    blend(px, xx, yy, rgba, (1.0 - d) / 0.20)
                else:
                    put(px, xx, yy, rgba)


def fill_circle(px, cx, cy, r, rgba, soft=False):
    fill_ellipse(px, cx, cy, r, r, rgba, soft)


def thick_line(px, x0, y0, x1, y1, radius, rgba):
    """A rounded thick line, used for streams and the pitcher handle."""
    steps = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(steps + 1):
        t = i / steps
        cx = int(round(x0 + (x1 - x0) * t))
        cy = int(round(y0 + (y1 - y0) * t))
        fill_circle(px, cx, cy, radius, rgba)


def draw_scene(px):
    # --- walls ---
    fill_rect(px, 0, 0, WIDTH, HEIGHT, BG)
    for x in range(0, WIDTH, 2):
        for y in range(0, HEIGHT, 2):
            d = math.hypot(x - WIDTH * 0.5, y - HEIGHT * 0.55)
            mx = math.hypot(WIDTH, HEIGHT)
            if d / mx > 0.72:
                a = min(0.25, (d / mx - 0.72) * 0.9)
                for yy in (y, y + 1):
                    for xx in (x, x + 1):
                        blend(px, xx, yy, WALL_SHADE, a)

    # --- wooden counter across the lower third ---
    fill_rect(px, 0, 690, WIDTH, 70, COUNTER)
    fill_rect(px, 0, 760, WIDTH, HEIGHT - 760, COUNTER_DARK)
    for x in range(0, WIDTH, 96):
        fill_rect(px, x, 690, 4, 70, COUNTER_DARK)
    # counter top edge highlight
    fill_rect(px, 0, 690, WIDTH, 6, (172, 124, 84))

    # --- ceramic cup on the counter, front-right ---
    cup_cx, cup_cy = 640, 700
    cup_r = 106
    fill_circle(px, cup_cx + 6, cup_cy + 6, cup_r, CUP_SHADOW)
    fill_circle(px, cup_cx, cup_cy, cup_r, WHITE)
    # cup rim
    fill_ellipse(px, cup_cx, cup_cy - 4, cup_r - 8, 28, WHITE)
    # coffee surface inside the cup
    fill_ellipse(px, cup_cx, cup_cy - 42, cup_r - 24, 24, COFFEE)
    # latte foam top
    fill_ellipse(px, cup_cx, cup_cy - 50, cup_r - 26, 20, FOAM)

    # --- latte art pattern in the foam: heart + leaf ---
    la_cx, la_cy = cup_cx - 8, cup_cy - 48
    fill_ellipse(px, la_cx - 22, la_cy, 14, 16, LATTE_ART)
    fill_ellipse(px, la_cx + 20, la_cy, 14, 16, LATTE_ART)
    fill_ellipse(px, la_cx, la_cy - 26, 20, 26, LATTE_ART)
    fill_circle(px, la_cx - 6, la_cy - 34, 6, LATTE_ART)
    fill_circle(px, la_cx + 12, la_cy - 34, 6, LATTE_ART)
    fill_ellipse(px, la_cx, la_cy + 6, 10, 18, LATTE_ART)  # stem down

    # --- copper-ish rim band on cup ---
    fill_ellipse(px, cup_cx, cup_cy - 10, cup_r - 12, 26, (210, 174, 140))

    # --- pouring milk stream from the pitcher into the cup ---
    thick_line(px, 510, 200, 592, 548, 7, STREAM)
    thick_line(px, 500, 196, 604, 552, 6, STREAM)
    # splash where stream hits coffee
    for sx in range(576, 612):
        fill_circle(px, sx, 558 + (sx % 5) - 2, 4, FOAM)

    # --- steel pitcher held above-left of the cup ---
    fill_rect(px, 386, 116, 96, 164, PITCHER_DARK)
    fill_rect(px, 392, 122, 84, 152, PITCHER)
    fill_ellipse(px, 434, 128, 44, 24, PITCHER_LIGHT)   # pitcher mouth
    # pouring spout toward cup
    fill_rect(px, 476, 170, 42, 22, PITCHER)
    fill_rect(px, 476, 174, 44, 18, PITCHER_LIGHT)
    # handle
    fill_rect(px, 380, 200, 16, 62, PITCHER_DARK)
    fill_rect(px, 380, 220, 22, 32, PITCHER)
    # shine on pitcher
    fill_rect(px, 404, 140, 12, 90, PITCHER_LIGHT)

    # --- Shiba Inu barista behind the counter ---
    shiba_cx, shiba_cy = 400, 640
    # body behind counter
    fill_ellipse(px, shiba_cx, shiba_cy + 10, 118, 84, SHIBA)
    # cream chest
    fill_ellipse(px, shiba_cx, shiba_cy + 30, 62, 44, CREAM)
    # head
    fill_circle(px, shiba_cx + 4, shiba_cy - 50, 66, SHIBA)
    # ears (pointy, curled tips)
    fill_ellipse(px, shiba_cx - 38, shiba_cy - 78, 20, 34, SHIBA)
    fill_ellipse(px, shiba_cx + 46, shiba_cy - 78, 20, 34, SHIBA)
    fill_ellipse(px, shiba_cx - 44, shiba_cy - 84, 8, 20, CREAM)
    fill_ellipse(px, shiba_cx + 52, shiba_cy - 84, 8, 20, CREAM)
    # cheeks
    fill_circle(px, shiba_cx - 26, shiba_cy - 32, 30, CREAM)
    fill_circle(px, shiba_cx + 34, shiba_cy - 32, 30, CREAM)
    # muzzle
    fill_ellipse(px, shiba_cx + 4, shiba_cy - 30, 24, 20, CREAM)
    # nose
    fill_circle(px, shiba_cx + 10, shiba_cy - 28, 6, INK)
    # eyes: focused intent on the cup
    fill_circle(px, shiba_cx - 12, shiba_cy - 48, 9, (240, 236, 228))
    fill_circle(px, shiba_cx + 20, shiba_cy - 48, 9, (240, 236, 228))
    fill_circle(px, shiba_cx - 12, shiba_cy - 46, 4, INK)
    fill_circle(px, shiba_cx + 20, shiba_cy - 46, 4, INK)
    fill_circle(px, shiba_cx - 16, shiba_cy - 52, 3, WHITE)  # catchlight
    fill_circle(px, shiba_cx + 16, shiba_cy - 52, 3, WHITE)
    # apron
    fill_rect(px, shiba_cx - 42, shiba_cy + 44, 84, 78, APRON)
    fill_rect(px, shiba_cx - 38, shiba_cy + 112, 76, 26, APRON_DARK)
    fill_circle(px, shiba_cx, shiba_cy + 70, 5, WHITE)  # pocket snap
    # green apron tie
    fill_rect(px, shiba_cx - 6, shiba_cy - 60, 12, 14, APRON_DARK)
    # little paws resting on counter
    fill_circle(px, shiba_cx - 28, shiba_cy + 56, 14, CREAM)
    fill_circle(px, shiba_cx + 28, shiba_cy + 56, 14, CREAM)

    # --- steam rising from the cup ---
    for i in range(0, 60):
        sx = cup_cx - 16 + int(10 * math.sin(i * 0.35))
        sy = cup_cy - 110 - i
        blend(px, sx, sy, STEAM, 0.30 * (1 - i / 60.0))

    # --- wall sconce / light glow from upper right ---
    for radius, a in ((180, 0.06), (120, 0.09), (60, 0.14)):
        blend(px, 860, 130, (255, 214, 164), a)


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
    draw_scene(pixels)

    write_png(path, WIDTH, HEIGHT, pixels)
    size = os.path.getsize(path)
    print(f"wrote {path} ({size} bytes, {WIDTH}x{HEIGHT})")


if __name__ == "__main__":
    main()
