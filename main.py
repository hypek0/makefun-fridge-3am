#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

A program that draws one picture, in code, with the Python standard
library only: a red soda can launches upward like a rocket from the
middle shelf of a dark fridge at 3 a.m., white fizz bursting from its
top like rocket exhaust, while two red cans on the shelf below watch
in alarm and a small milk carton waits in the corner. Warm fridge-bulb
glow from above against deep blue darkness. No image asset is shipped
or read; every pixel below is produced by this file, which encodes the
1024x1024 PNG itself with zlib and struct and writes /output/entry.png.
"""

import math
import os
import random
import struct
import zlib

W = 1024
H = 1024

buf = bytearray(W * H * 3)


# ---------- pixel helpers ----------

def set_px(x, y, r, g, b):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = r
        buf[i + 1] = g
        buf[i + 2] = b


def blend_px(x, y, r, g, b, a):
    if 0 <= x < W and 0 <= y < H and a > 0:
        i = (y * W + x) * 3
        if a >= 1:
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b
        else:
            buf[i] = int(buf[i] * (1 - a) + r * a)
            buf[i + 1] = int(buf[i + 1] * (1 - a) + g * a)
            buf[i + 2] = int(buf[i + 2] * (1 - a) + b * a)


def fill_rect(x0, y0, x1, y1, color, alpha=1.0):
    r, g, b = color
    x0 = max(0, int(x0))
    y0 = max(0, int(y0))
    x1 = min(W, int(x1))
    y1 = min(H, int(y1))
    for y in range(y0, y1):
        row = y * W * 3
        for x in range(x0, x1):
            i = row + x * 3
            if alpha >= 1:
                buf[i] = r
                buf[i + 1] = g
                buf[i + 2] = b
            else:
                buf[i] = int(buf[i] * (1 - alpha) + r * alpha)
                buf[i + 1] = int(buf[i + 1] * (1 - alpha) + g * alpha)
                buf[i + 2] = int(buf[i + 2] * (1 - alpha) + b * alpha)


def circle(cx, cy, rad, color, alpha=1.0):
    r, g, b = color
    x0 = max(0, int(cx - rad))
    x1 = min(W, int(cx + rad) + 1)
    y0 = max(0, int(cy - rad))
    y1 = min(H, int(cy + rad) + 1)
    rr = rad * rad
    for y in range(y0, y1):
        dy = y - cy
        for x in range(x0, x1):
            dx = x - cx
            if dx * dx + dy * dy <= rr:
                if alpha >= 1:
                    i = (y * W + x) * 3
                    buf[i] = r
                    buf[i + 1] = g
                    buf[i + 2] = b
                else:
                    blend_px(x, y, r, g, b, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    r, g, b = color
    x0 = max(0, int(cx - rx))
    x1 = min(W, int(cx + rx) + 1)
    y0 = max(0, int(cy - ry))
    y1 = min(H, int(cy + ry) + 1)
    for y in range(y0, y1):
        dy = (y - cy) / ry
        for x in range(x0, x1):
            dx = (x - cx) / rx
            if dx * dx + dy * dy <= 1:
                if alpha >= 1:
                    i = (y * W + x) * 3
                    buf[i] = r
                    buf[i + 1] = g
                    buf[i + 2] = b
                else:
                    blend_px(x, y, r, g, b, alpha)


def thick_line(x0, y0, x1, y1, color, width=3, alpha=1.0):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(1, int(dist))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color, alpha)


def rounded_rect_sdf(px, py, hw, hh, rad):
    qx = abs(px) - (hw - rad)
    qy = abs(py) - (hh - rad)
    ax = max(qx, 0.0)
    ay = max(qy, 0.0)
    return math.hypot(ax, ay) + min(max(qx, qy), 0.0) - rad


def rotated_rounded_rect(cx, cy, w, h, angle_deg, rad, color, alpha=1.0):
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    hw, hh = w / 2, h / 2
    ex = abs(hw * ca) + abs(hh * sa)
    ey = abs(hw * sa) + abs(hh * ca)
    x0 = max(0, int(cx - ex))
    x1 = min(W, int(cx + ex) + 1)
    y0 = max(0, int(cy - ey))
    y1 = min(H, int(cy + ey) + 1)
    r, g, b = color
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx = x - cx
            dy = y - cy
            lx = dx * ca + dy * sa
            ly = -dx * sa + dy * ca
            if rounded_rect_sdf(lx, ly, hw, hh, rad) <= 0:
                if alpha >= 1:
                    i = (y * W + x) * 3
                    buf[i] = r
                    buf[i + 1] = g
                    buf[i + 2] = b
                else:
                    blend_px(x, y, r, g, b, alpha)


def local_point(cx, cy, angle_deg, ox, oy):
    """World position of a point given in a rotated frame's local coords."""
    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)
    return (cx + ox * ca - oy * sa, cy + ox * sa + oy * ca)


# ---------- palette ----------

BG_TOP = (9, 15, 32)
BG_BOTTOM = (26, 40, 68)
WALL = (36, 53, 82)
WALL_EDGE = (66, 92, 130)
STEEL = (112, 136, 166)
STEEL_DARK = (74, 97, 128)
GLOW = (255, 205, 105)
BULB = (255, 240, 180)
BULB_CORE = (255, 252, 232)
CAN_RED = (214, 38, 32)
CAN_DARK = (168, 22, 24)
CAN_LIGHT = (255, 110, 95)
SILVER = (198, 206, 214)
SILVER_DARK = (148, 158, 170)
FIZZ = (245, 248, 252)
FIZZ_SHADE = (208, 220, 234)
MILK = (236, 242, 248)
MILK_BLUE = (138, 174, 214)
BLACK = (20, 20, 24)


# ---------- scene ----------

def draw_background():
    for y in range(H):
        t = y / (H - 1)
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        row = y * W * 3
        for x in range(W):
            i = row + x * 3
            buf[i] = r
            buf[i + 1] = g
            buf[i + 2] = b
    # side walls and top strip of the fridge interior
    fill_rect(0, 0, 96, H, WALL)
    fill_rect(W - 96, 0, W, H, WALL)
    fill_rect(96, 0, W - 96, 34, (16, 24, 44))
    fill_rect(96, 0, 104, H, WALL_EDGE)
    fill_rect(W - 104, 0, W - 96, H, WALL_EDGE)
    # frost speckles on the walls
    rng = random.Random(3)
    for _ in range(70):
        side = rng.choice((0, 1))
        x = rng.uniform(8, 88) if side == 0 else rng.uniform(W - 88, W - 8)
        y = rng.uniform(40, H - 20)
        circle(x, y, rng.uniform(1.5, 3.5), (150, 180, 210), alpha=0.45)


def draw_bulb():
    cx, cy = 512, 118
    # smooth radial glow: per-pixel falloff, brightest at the bulb
    glow_r = 280
    x0 = max(0, cx - glow_r)
    x1 = min(W, cx + glow_r + 1)
    y0 = max(0, cy - glow_r)
    y1 = min(H, cy + glow_r + 1)
    for y in range(y0, y1):
        dy = y - cy
        for x in range(x0, x1):
            dx = x - cx
            d = math.sqrt(dx * dx + dy * dy)
            if d < glow_r:
                a = (1 - d / glow_r) * 0.32
                blend_px(x, y, GLOW[0], GLOW[1], GLOW[2], a)
    # no hard rays: the smooth glow alone carries the bulb's light
    # socket and bulb
    fill_rect(cx - 26, 28, cx + 26, 62, SILVER_DARK)
    fill_rect(cx - 20, 56, cx + 20, 74, (120, 128, 138))
    circle(cx, cy, 48, BULB)
    circle(cx, cy, 34, BULB_CORE)
    circle(cx - 12, cy - 12, 12, (255, 255, 255))


def draw_shelf(y):
    fill_rect(100, y, W - 100, y + 14, STEEL)
    fill_rect(100, y, W - 100, y + 3, (150, 172, 198))
    x = 116
    while x < W - 116:
        fill_rect(x, y + 14, x + 5, y + 38, STEEL_DARK)
        x += 36
    # side brackets
    fill_rect(100, y + 14, 118, y + 44, STEEL_DARK)
    fill_rect(W - 118, y + 14, W - 100, y + 44, STEEL_DARK)


def draw_rocket_can():
    cx, cy = 545, 505
    ang = 25
    w, h = 122, 252
    # dark outline, then the red body
    rotated_rounded_rect(cx, cy, w + 8, h + 8, ang, 26, CAN_DARK)
    rotated_rounded_rect(cx, cy, w, h, ang, 22, CAN_RED)
    # highlight stripe down the left side of the body
    hx, hy = local_point(cx, cy, ang, -34, 0)
    rotated_rounded_rect(hx, hy, 20, h - 48, ang, 10, CAN_LIGHT, alpha=0.55)
    # silver top and bottom rims
    tx, ty = local_point(cx, cy, ang, 0, -h / 2 + 11)
    rotated_rounded_rect(tx, ty, w - 6, 24, ang, 11, SILVER)
    bx, by = local_point(cx, cy, ang, 0, h / 2 - 11)
    rotated_rounded_rect(bx, by, w - 6, 24, ang, 11, SILVER_DARK)
    # pull tab on the top
    px, py = local_point(cx, cy, ang, 8, -h / 2 + 11)
    rotated_rounded_rect(px, py, 26, 10, ang, 5, (120, 128, 138))
    # motion lines trailing below the can
    for dx, dy, ln in ((-95, 95, 90), (-70, 120, 110), (-120, 70, 70),
                       (95, 110, 95), (70, 130, 80)):
        thick_line(cx + dx, cy + dy, cx + dx - 18, cy + dy + ln,
                   (220, 230, 240), width=4, alpha=0.35)


def draw_fizz():
    rng = random.Random(11)
    # jet of spray from the can's open top up into the cloud
    for _ in range(16):
        x0 = rng.uniform(560, 620)
        y0 = rng.uniform(360, 400)
        x1 = x0 + rng.uniform(-30, 60)
        y1 = y0 - rng.uniform(40, 110)
        thick_line(x0, y0, x1, y1, FIZZ, width=rng.uniform(4, 9),
                   alpha=rng.uniform(0.6, 0.95))
    # the big cloud: many overlapping white circles
    for _ in range(52):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0, 95)
        x = 640 + math.cos(a) * d * 1.15
        y = 285 + math.sin(a) * d * 0.85
        circle(x, y, rng.uniform(10, 44), FIZZ)
    # shaded underside of the cloud
    for _ in range(18):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(40, 95)
        x = 640 + math.cos(a) * d * 1.1
        y = 300 + abs(math.sin(a)) * d * 0.7
        circle(x, y, rng.uniform(8, 20), FIZZ_SHADE, alpha=0.7)
    # stray droplets around the cloud
    for _ in range(34):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(110, 210)
        x = 640 + math.cos(a) * d
        y = 285 + math.sin(a) * d * 0.85
        circle(x, y, rng.uniform(3, 9), FIZZ)


def draw_watcher_can(cx, cy):
    w, h = 116, 216
    # dark outline, then the red body
    fill_rect(cx - w // 2 - 3, cy - h // 2 - 3, cx + w // 2 + 3,
              cy + h // 2 + 3, CAN_DARK)
    fill_rect(cx - w // 2, cy - h // 2, cx + w // 2, cy + h // 2, CAN_RED)
    # highlight stripe
    fill_rect(cx - w // 2 + 12, cy - h // 2 + 14, cx - w // 2 + 28,
              cy + h // 2 - 14, CAN_LIGHT, alpha=0.5)
    # silver top with a pull tab
    ellipse(cx, cy - h // 2 + 10, w // 2 - 2, 12, SILVER)
    ellipse(cx, cy - h // 2 + 10, w // 2 - 10, 7, SILVER_DARK)
    fill_rect(cx - 4, cy - h // 2 + 2, cx + 14, cy - h // 2 + 12,
              (120, 128, 138))
    # worried face: eyes looking up, raised brows, frown
    for ex in (cx - 26, cx + 26):
        circle(ex, cy - 18, 13, (255, 255, 255))
        circle(ex, cy - 23, 6, BLACK)
        thick_line(ex - 11, cy - 42, ex + 9, cy - 50, BLACK, width=4)
    for i in range(21):
        t = i / 20 * 2 - 1
        x = cx + t * 17
        y = cy + 22 - (1 - t * t) * 9
        circle(x, y, 3.5, BLACK)


def draw_milk_carton():
    x0, y0, x1, y1 = 800, 806, 928, 936
    # gabled top
    for i in range(y0 - 46, y0):
        t = (i - (y0 - 46)) / 46
        wdt = (x1 - x0) * (0.25 + 0.75 * t) / 2
        cxm = (x0 + x1) / 2
        fill_rect(cxm - wdt, i, cxm + wdt, i + 1, MILK)
    fill_rect(x0 + 46, y0 - 52, x1 - 46, y0 - 44, MILK_BLUE)
    # body with a shaded right side
    fill_rect(x0, y0, x1, y1, MILK)
    fill_rect(x1 - 26, y0, x1, y1, (200, 216, 230))
    fill_rect(x0, y0, x0 + 10, y1, (255, 255, 255))
    # blue label band
    fill_rect(x0, y0 + 58, x1, y0 + 96, MILK_BLUE)
    fill_rect(x0, y0 + 58, x1, y0 + 64, (110, 150, 195))


def draw_scene():
    draw_background()
    draw_bulb()
    draw_shelf(330)
    draw_shelf(640)
    draw_shelf(930)
    draw_rocket_can()
    draw_fizz()
    draw_watcher_can(352, 820)
    draw_watcher_can(508, 820)
    draw_milk_carton()


# ---------- PNG encoding (stdlib only) ----------

def png_bytes(rgb, w, h):
    raw = b"".join(b"\x00" + bytes(rgb[y * w * 3:(y + 1) * w * 3])
                   for y in range(h))

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)

    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 6))
            + chunk(b"IEND", b""))


def main():
    draw_scene()
    data = png_bytes(buf, W, H)
    os.umask(0o022)
    os.makedirs("/output", exist_ok=True)
    path = "/output/entry.png"
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
