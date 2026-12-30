"""Starcat Workshop 01. Original vector puppets, multiplane sets and frame animation."""

import os
import sys
from contextlib import contextmanager
from functools import lru_cache
from math import cos, degrees, exp, pi, sin
from pathlib import Path

import numpy as np
import skia as sk
from PIL import Image

TAU = 2 * pi
K = "201935"
W = "fff7db"
O = "ff873b"
Y = "ffcf42"
R = "ff4442"
T = "19c2bb"
D = "226281"
B = "574181"
P = "ff8872"
FACE = sk.Typeface.MakeFromFile(
    os.getenv("FONT", "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"), 2
)
OUT = Path("review/S01E01_最后一颗鱼丸")
OUT.mkdir(parents=True, exist_ok=True)


@lru_cache(None)
def col(h):
    return int(h, 16) + (0xFF000000 if len(h) == 6 else 0)


def mix(a, b, f):
    return a + (b - a) * f


def sat(q):
    return max(0, min(q, 1))


def ease(t, a, b):
    q = sat((t - a) / (b - a))
    return q * q * (3 - 2 * q)


def hit(t, a, rate=9):
    k = (t - a) * rate
    return 0 if k < 0 else sin(2.7 * k) * exp(-k)


def pop(t, a):
    return ease(t, a, a + 0.133) + 0.33 * hit(t, a + 0.133, 7)


@contextmanager
def at(x=0, y=0, s=1, r=0, h=None):
    c.save()
    c.translate(x, y)
    c.rotate(r)
    c.scale(s, h if h != None else s)
    yield
    c.restore()


def grad(y1, y2, *cols, x=0):
    return sk.GradientShader.MakeLinear([(0, y1), (x, y2)], list(map(col, cols)))


def paint(f, w=0):
    p = sk.Paint(AntiAlias=True)
    if type(f) == str:
        p.setColor(col(f))
    else:
        p.setShader(f)
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


def draw(obj, f, w=0, k=K):
    if f:
        c.drawPath(obj, paint(f))
    if w:
        c.drawPath(obj, paint(k, w))
    return obj


def oval(x, y, a, b, f, w=0, k=K):
    return draw(sk.Path.Oval(sk.Rect.MakeXYWH(x - a, y - b, a * 2, b * 2)), f, w, k)


def box(x, y, a, b, f, w=0, d=0, k=K):
    return draw(sk.Path().addRoundRect(sk.Rect.MakeXYWH(x, y, a, b), d, d), f, w, k)


def path(*pts):
    obj = sk.Path().moveTo(*pts[0])
    for pt in pts[1:]:
        if len(pt) == 2:
            obj.lineTo(*pt)
        elif len(pt) == 4:
            obj.quadTo(*pt)
        elif len(pt) == 6:
            obj.cubicTo(*pt)
        elif not pt:
            obj.close()
    return obj


def poly(f, *pts, w=0, k=K):
    return draw(path(*pts, ()), f, w, k)


def pen(f, w, *pts):
    draw(path(*pts), None, w, f)


@contextmanager
def inside(obj):
    c.save()
    c.clipPath(obj, doAntiAlias=True)
    yield
    c.restore()


def letter(st, x, y, size, f=W, w=0, k=K, angle=0, bold=1.4):
    with at(x, y, 1, angle):
        font = sk.Font(FACE, size)
        font.setSubpixel(True)
        xx = -font.measureText(st) / 2

        def write(fill, width=0, dy=0):
            c.drawString(st, xx, size * 0.36 + dy, font, paint(fill, width))

        if w:
            write(k, w + bold, w * 0.29)
            write(k, w + bold)
        if bold:
            write(f, bold)
        write(f)


def glint(x, y, s, f=W, r=0):
    if s <= 0:
        return
    with at(x, y, s, r):
        poly(
            f,
            (0, -1),
            (0.12, -0.15, 0.78, 0),
            (0.12, 0.12, 0, 1),
            (-0.12, 0.12, -0.78, 0),
            (-0.12, -0.15, 0, -1),
        )


def star(x, y, s, f=Y, w=5, r=-10):
    with at(x, y, s, r):
        poly(
            f,
            *[
                (sin(i * pi / 5) * (0.53 if i % 2 else 1), -cos(i * pi / 5) * (0.53 if i % 2 else 1))
                for i in range(10)
            ],
            w=w / s,
        )


def dots(x, y, a, b, f, step=21, rad=4):
    p = paint(f)
    for j in range(int(b / step)):
        for i in range(int(a / step)):
            c.drawCircle(x + (i + 0.5 * (j % 2)) * step, y + j * step, rad, p)


def bubble(x, y, st, t, src=0, sz=81, tip=0, f=W, r=-4):
    q = pop(t, src)
    if q < 0.01:
        return
    with at(x, y, q, r):
        a = sz * len(st) * 0.53 + 50
        b = sz * 0.94
        for dx, dy, fill, w in [(8, 13, K, 10), (0, 0, f, 11)]:
            with at(dx, dy):
                box(-a, -b, a * 2, b * 2, fill, w, b * 0.85)
                pen(K, 12, (tip - 41, b - 2), (tip - 72, b + 55), (tip + 38, b - 2))
                poly(fill, (tip - 43, b - 12), (tip - 72, b + 55), (tip + 43, b - 12))
        letter(st, 0, -5, sz, K, bold=4)


def sfx(st, x, y, sz, t, start, r=-10, f=Y):
    q = pop(t, start)
    if q < 0.01:
        return
    with at(x, y, q, r):
        letter(st, 9, 11, sz, R, 27, K, bold=9)
        letter(st, 0, 0, sz, f, 15, K, bold=7)


def speed(t, x, y, amount=1, f="bcfff7db", n=89):
    for i in range(n):
        a = i * TAU / n + 0.019 * sin(i * 5)
        d = (0.84 + 0.26 * sin(i * 71 + int(t * 14) * 4.1)) * amount
        with at(x, y, 1, degrees(a)):
            l = 490 * d
            poly(f, (l, 0), (2250, -(4 + i % 6 * 5)), (2200, 14 + i % 3 * 6))


def impact(t, x=540, y=900, scheme=0):
    a, b, d = [(R, "ff9839", "ffe064"), ("2f2681", "684ac2", "bb84ee"), ("087895", T, "faffae")][scheme]
    c.clear(col(a))
    for j in range(26):
        with at(x, y, 1, j * 360 / 26 + t * 5):
            poly(b, (0, 0), (2150, -150), (2150, 133))
    dots(0, 0, 1100, 1950, "26180f39", 23, 5)
    speed(t, x, y, 1.03, "ce" + d, 63)


def steam(x, y, t, s=1, wind=0):
    with at(x, y, s):
        for i in range(3):
            pts = []
            for j in range(20):
                q = j / 19
                pts.append(
                    ((i - 1) * 43 + q * wind + sin(q * 6 - 5 * t + i) * 23, -q * (185 + i % 2 * 64))
                )
            pen(grad(0, -267, "effff8e0", "08ffffee"), 17, *pts)


def droplet(x, y, s, r, f="60f1ff"):
    with at(x, y, s, r):
        poly(
            f,
            (0, -45),
            (11, -19, 26, 2, 26, 14),
            (28, 51, -26, 51, -26, 14),
            (-26, -4, -11, -21, 0, -45),
            w=7,
        )
        oval(-9, 11, 6, 10, W)


def eyes(mode, t, side, gaze):
    blink = min((t + 0.031) % 3.53, 3.53 - (t + 0.031) % 3.53) < 0.052 and mode in (
        "smug",
        "want",
        "sad",
    )
    if mode in ("burn", "blow", "yay") or blink:
        sig = 1 if mode == "yay" else -1
        if mode in ("burn", "blow"):
            pen(K, 21, (-56 * side, -43), (42 * side, 0), (-56 * side, 34))
        else:
            pen(K, 18, (-60, 9), (0, -65 * sig, 60, 9))
        return
    if mode == "sad":
        oval(0, 0, 67, 81, "43284a", 11)
        oval(-24, -36, 26, 24, W)
        oval(19, -9, 13, 13, W)
        oval(0, 46, 47, 26, "5bddef")
        return
    if mode == "smug":
        pen(K, 18, (-48 * side, -8), (47 * side, 22))
        return
    if mode == "idea":
        oval(0, 0, 70, 84, K)
        star(0, 0, 65, Y, 0, 19 * sin(7 * t))
        glint(-41, -61, 30)
        return
    panic = mode in ("shock", "empty")
    oval(0, 0, 78 if panic else 65, 89 if panic else 77, "fffdf2", 10)
    if mode == "empty":
        oval(0, 0, 8, 13, K)
    else:
        with at(18 * gaze, 9 if not panic else 1):
            a = 17 if panic else 43
            oval(0, 0, a, a * 1.39, K)
            if not panic:
                oval(6, 24, 26, 23, D)
                oval(3, 11, 23, 33, K)
                oval(-12, -26, 15, 18, W)
                oval(15, -6, 6, 7, W)
                if mode == "want":
                    glint(-31, 26, 18, Y)
    if mode == "mad":
        pen(K, 18, (-58 * side, -91), (52 * side, -48))


def paw(x, y, s=1, r=0):
    with at(x, y, s, r):
        oval(0, 3, 69, 74, "ffbf75", 10)
        oval(0, -7, 65, 64, W)
        for i in [-1, 1]:
            pen("b9745a", 5, (i * 21, -67), (i * 28, -52, i * 19, -29))


def cat(x, y, t, mode="want", scale=1, angle=0, gaze=0, wind=0):
    """Pivot at head centre. Goggle lenses, facial features and scarf move independently."""
    with at(x, y, scale):
        # Tail flicks, scarf snaps and overalls compress under the chin.
        with at(-133, 486, 1, -9 + 12 * sin(4 * t)):
            pts = [(0, 0), (-172, 12, -195, -111, -178, -218), (-168, -308, -235, -325, -257, -267)]
            pen(K, 104, *pts)
            pen(O, 82, *pts)
            pen(W, 76, (-178, -224), (-168, -308, -235, -325, -257, -267))
            for u in range(3):
                pen("ad422e", 21, (-215, -190 + 48 * u), (-147, -177 + 45 * u))
        oval(0, 398, 220, 259, O, 14)
        oval(0, 368, 143, 189, W, 8)
        for sign in (-1, 1):
            with at(0, 0, sign, 0, 1):
                pen(K, 65, (155, 262), (101, 418))
                pen(T, 47, (155, 262), (101, 418))
        box(-162, 367, 324, 256, D, 13, 39)
        for j in [-1, 1]:
            oval(109 * j, 403, 19, 19, Y, 8)
        box(-90, 449, 180, 96, T, 8, 21)
        star(0, 488, 32, Y, 6)
        for j in [-1, 1]:
            with at(-131, 239, 1, 11 * j + 8 * sin(8 * t) + wind * 16):
                poly(R, (0, 0), (-198, -52, -283, 15), (-199, 30), (-259, 102), (-62, 93, 0, 46), w=11)
        oval(0, 234, 224, 88, "ce2b40", 14)
        pen(R, 35, (-172, 230), (-42, 301, 152, 250))
        bob = sin(5.1 * t) * 6
        squash = 0.027 * sin(6 * t) + (0.055 * sin(44 * t) if mode == "burn" else 0)
        with at(0, bob, 1 - squash, angle, 1 + squash):
            for side in (-1, 1):
                with at(
                    side * 194,
                    -114,
                    side,
                    6 * side * (sin(3 * t) + wind) + (32 * side if mode == "sad" else 0),
                    1,
                ):
                    poly(
                        O,
                        (-153, -34),
                        (-87, -129, 67, -234, 105, -212),
                        (145, -190, 142, -38, 105, 71),
                        w=15,
                    )
                    poly(P, (-35, -72), (3, -124, 66, -168, 77, -159), (96, -132, 88, -58, 75, 6), w=9)
                    pen(W, 11, (75, -202), (98, -213, 112, -161))
            head = poly(
                grad(-210, 236, "ffbe55", O, "e44f30"),
                (-313, -27),
                (-297, -219, -165, -239, 0, -232),
                (237, -241, 312, -110, 313, 27),
                (353, 84),
                (311, 80),
                (333, 143),
                (292, 128),
                (254, 239, 56, 264, -76, 243),
                (-211, 235, -282, 173, -297, 129),
                (-340, 143),
                (-317, 84),
                (-353, 86),
                (-309, 26),
                w=16,
            )
            with inside(head):
                for side in (-1, 1):
                    with at(0, 0, side, 0, 1):
                        for i in range(2):
                            poly(
                                "b64229", (332, -78 + i * 63), (214, -42 + i * 64), (337, -21 + i * 61)
                            )
                oval(0, 179, 323, 113, W)
                oval(0, 95, 113, 105, W)
                oval(-58, 83, 89, 65, W)
                oval(58, 83, 89, 65, W)
                pen("ffcc88", 23, (-298, -118), (-350, 245, -33, 245), (250, 260, 329, 141))
                if mode in ("empty", "sad"):
                    box(-325, -270, 650, 360, grad(-94, 89, "bd42325c", "0042325c"))
            draw(head, None, 13)
            for j in [-1, 1]:
                with at(0, 0, j, 0, 1):
                    oval(221, 90, 41, 24, "ff6558")
                    for k in range(3):
                        pen("ffc38b", 5, (203 + 14 * k, 94), (209 + 14 * k, 80))
                    for k in range(2):
                        pen(K, 8, (254, 111 + 21 * k), (377 - 13 * k, 96 + k * 72))
            with at(gaze * 22, 0):
                for j in (-1, 1):
                    with at(j * 139, 10):
                        eyes(mode, t, -j, gaze)
                if mode == "blow":
                    oval(21, 139, 39, 30, K)
                    oval(30, 143, 18, 9, P)
                elif mode in ("burn", "shock", "want", "yay", "idea"):
                    a = {"want": 63, "shock": 41, "burn": 99, "idea": 45, "yay": 71}[mode]
                    b = (81 if mode == "burn" else a * 0.69) + sin(9 * t) * 6
                    mouth = oval(0, 97 + b, a, b, "64203b", 10)
                    with inside(mouth):
                        oval(6, 93 + b * 1.92, a * 0.86, b * 0.65, "ff7274")
                        for side in [-1, 1]:
                            poly(W, (side * 23, 85), (side * 38, 130), (side * 54, 84))
                    if mode == "burn":
                        with at(0, 196, 1, sin(t * 26) * 13):
                            box(-50, 0, 100, 150 + sin(t * 18) * 25, P, 9, 47)
                            pen("dd3952", 6, (0, 6), (0, 71))
                    if mode == "want":
                        droplet(57, 198 + 8 * sin(t * 7), 0.52, 2)
                elif mode in ("empty", "sad"):
                    pen(K, 10, (-50, 170), (-15, 137, 2, 168), (30, 138, 55, 172))
                else:
                    pen(K, 11, (-71, 102), (-50, 154, 0, 105), (36, 147, 77, 95))
                poly("582133", (-28, 69), (0, 52, 28, 69), (18, 103, 0, 105), (-20, 100, -28, 69), w=5)
                oval(-7, 72, 9, 5, W)
            # Teal brass goggles with an asymmetric star rivet.
            with at(0, -163 + 5 * sin(4 * t), 1, -6):
                pen(K, 68, (-273, 37), (-120, -65, 279, 39))
                pen("754332", 45, (-273, 37), (-120, -65, 279, 39))
                for j in [-1, 1]:
                    with at(119 * j, 0, 1, j * 11):
                        oval(0, 3, 113, 89, Y, 14)
                        oval(0, 3, 91, 71, grad(-76, 66, "13183c", D, T, x=64), 10)
                        pen("9cffff", 13, (-66, -14), (-44, -64, 17, -49))
                        pen("90bafafa", 17, (-34, 35), (10, -22))
                        pen("acffffff", 6, (-9, 40), (30, -11))
                        oval(47, -28, 11, 8, W)
                star(0, 3, 51, Y, 9)
                glint(-187, -53, 27 + 10 * sin(6 * t))
            if mode == "sad":
                for i in (-1, 1):
                    pen("89e0fd", 28, (i * 141, 64), (i * 172, 133, i * 182, 196))
                    droplet(i * 182, 213 + ((t * 244) % 115), 0.56, 0)
            if mode in ("blow", "shock"):
                droplet(-265, -59 + 14 * sin(t * 21), 0.93, 23)


def duck(x, y, t, mode="idle", s=1, r=0, cap=T, gulp=0):
    with at(x, y + 7 * sin(7 * t), s, r):
        oval(0, 213, 180, 190, grad(30, 380, "fff299", Y), 14)
        oval(0, 239, 135, 124, W)
        for j in (-1, 1):
            with at(153 * j, 188, j, 15 * j * sin(5 * t), 1):
                oval(0, 0, 54, 93, Y, 11)
                pen("e98932", 8, (-14, 67), (-29, 34))
                pen("e98932", 8, (10, 67), (-4, 35))
        with at(0, 0, 1 + 0.27 * gulp, 0, 1 - 0.19 * gulp):
            oval(0, 0, 218, 191, grad(-205, 185, "fff587", Y), 14)
            pen(W, 12, (-173, -71), (-134, -145, -68, -149))
            for i in [-1, 1]:
                oval(149 * i, 66, 42, 24, "ff9664")
                if mode in ("yum", "call", "yawn"):
                    pen(K, 15, (i * 99 - 32, 0), (i * 99, -39, i * 99 + 32, 0))
                elif mode == "star":
                    oval(i * 95, -7, 43, 55, K)
                    star(i * 95, -7, 41, W, 0, t * 61)
                else:
                    oval(i * 98, 0, 24, 37, K)
                    oval(i * 98 - 6, -16, 9, 9, W)
            wide = {"yawn": 1, "yum": 0.11, "call": 0.33 + 0.26 * sin(20 * t), "star": 0.43}.get(
                mode, 0.05
            )
            with at(0, 67):
                oval(0, wide * 22, 109, 29 + wide * 80, "ed6127", 10)
                if wide > 0.14:
                    m = oval(0, wide * 22, 88, wide * 82, "561632", 6)
                    with inside(m):
                        oval(0, wide * 103, 68, wide * 38, P)
                pen("ffad3a", 12, (-72, -12 - 70 * wide), (0, -36 - 70 * wide, 71, -12 - 70 * wide))
                if wide < 0.14:
                    pen(K, 7, (-92, 0), (1, 17, 92, 0))
            with at(-17, -159, 1, -12 + 3 * sin(5 * t)):
                poly(cap, (-136, 29), (-12, -131), (148, 28), w=12)
                poly("6cffffff", (-10, -122), (-49, 6), (104, 2))
                pen(K, 7, (-7, -120), (-54, 8))
                box(-158, -6, 316, 63, cap, 11, 8)
                pen("95ffffff", 9, (-132, 11), (105, 11))
                star(41, 26, 23, W, 4)


def setroom(t, off=0):
    # Layered city, wood frame, shelf, pegboard and desk lamp.
    box(-900, -500, 3000, 3200, grad(0, 1700, "2c2257", "955275", "f99654"))
    with at(off * 0.23 + 6 * sin(t), 0):
        box(245, -250, 802, 1120, grad(-190, 774, "111433", "313787", "ed7692"), 25, 10)
        oval(886, 206, 82, 82, "ffdc80")
        oval(854, 179, 69, 69, "212364")
        for j in range(35):
            glint(283 + j * 83 % 700, 86 + j * 171 % 435, 5 + 4 * sin(t * 4 + j), "ffdf98")
        for i in range(13):
            with at(252 + i * 59, 536 + 88 * sin(i * 11)):
                box(0, 0, 65, 361, "282451")
                for j in range(6):
                    box(12 if j % 2 else 39, 10 + j * 32, 15, 22, "ffaa63" if (j + i) % 3 else D)
    with at(off * 0.53, 0):
        for j in (248, 675, 1030):
            box(j - 15, -76, 30, 894, "943c43", 11)
        box(242, 384, 816, 27, "943c43", 11)
        box(225, 782, 843, 59, "bc6050", 13, 5)
        box(-370, -205, 577, 1275, "673652", 15, 14)
        dots(-285, -100, 468, 1140, "38214a", 36, 6)
        for i in range(4):
            with at(29 + i * 109, 366 + i * 95, 0.59, -18 + i * 37):
                pen(K, 55, (0, -96), (0, 114))
                pen("919fc2", 37, (0, -96), (0, 114))
                oval(0, -100, 47, 49, "abbfd5", 9)
                box(-19, -164, 38, 71, "3e284d", 8, 5)
                oval(0, 110, 25, 25, "915677", 8)
        for j in range(-1, 3):
            box(-12 + j * 52, 711 + j % 2 * 55, 51, 198, [R, D, Y, T][j], 8, 3)
            box(-12 + j * 52, 787, 51, 12, W)
        box(-295, 901, 595, 47, "d6764f", 14, 6)
        box(766, 675, 224, 100, "2b1b3f", 10, 13)
        letter("00:03", 877, 721, 52, "ff906d")
        for j in range(5):
            pen("593254", 6, (384, 751), (391 + j * 14, 609 + j % 2 * 41))
            with at(377 + j * 18, 626 + (j % 2) * 41, 1, -23 + j * 10):
                oval(0, 0, 16, 67, "4ec0a6", 5)
        poly("f29054", (342, 679), (446, 679), (428, 775), (355, 775), w=9)
    # A diagonal pendant cable with bouncing incandescent highlights.
    pen(K, 11, (-130, 72), (570, 332, 1180, 40))
    for j in range(10):
        x = 8 + 129 * j
        y = 186 - 110 * ((x - 524) / 604) ** 2
        with at(x, y, 1, 7 * sin(t * 3 + j)):
            pen(K, 9, (0, -19), (0, 36))
            oval(0, 55, 48, 48, "28fffabe")
            oval(0, 55, 23, 29, "ffe093", 7)
            oval(-5, 52, 10, 14, W)
    box(-500, 850, 2500, 535, grad(840, 1350, "3b254c", "ba6654"))
    for i in range(-1, 10):
        box(i * 161, 867, 142, 98, "69354a", 11, 11)
        box(i * 161 + 33, 893, 75, 20, "e18d59", 8, 6)


def desk(t, y=1225):
    with at(0, y):
        box(-690, 0, 2600, 1250, grad(0, 778, "ffbb65", "c2623a", "753451"), 16)
        for j in range(5):
            pen("9a4344", 6, (-800, 29 + j * j * 51), (2100, 33 + j * j * 51))
        for i in range(27):
            x = i * 547 % 1360 - 100
            pen("52ffde9f", 6, (x, 44 + (i * 123) % 910), (x + 93 + 41 * sin(i), 42 + (i * 123) % 910))
        with at(530, 286, 1, -7):
            box(-465, -166, 930, 384, "923b41", 9, 10)
            box(-465, -195, 930, 376, "ee5644", 8, 9)
            for i in range(-5, 6):
                box(i * 87 - 17, -191, 34, 367, "5fffecbd")
            for j in range(-2, 2):
                box(-461, j * 87 + 10, 920, 35, "76fff4ca")
            for i in range(30):
                pen(W, 5, (-451 + i * 30, 164), (-438 + i * 30, 164))


def bowl(x, y, s=1, t=0, empty=False):
    with at(x, y, s):
        oval(0, 187, 228, 50, "582f1941")
        box(-103, 141, 206, 63, "4598ae", 12, 19)
        poly(grad(0, 181, "fbf7e5", "b8e0de", "5292b9"), (-247, 0), (-206, 244, 207, 244, 247, 0), w=13)
        oval(0, 0, 249, 70, W, 13)
        oval(0, -1, 219, 48, "a2c2ca" if empty else "a25842", 6)
        if not empty:
            oval(0, 7, 202, 37, "ef9b41")
            for j in range(9):
                oval(j * 34 - 143, 13 * sin(78 * j), 9 + 4 * cos(j), 4, "ffdc73")
        else:
            oval(0, 14, 159, 24, "dcf2e8")
        for side in [-1, 1]:
            pen(D, 11, (side * 205, 86), (side * 158, 105, side * 79, 109))
            pen(D, 8, (side * 184, 113), (side * 159, 124, side * 83, 133))
        star(0, 122, 41, R, 7, 0)


def ball(x, y, t, s=1, r=0, hot=0):
    with at(x, y, s, r):
        oval(0, 0, 85, 83, grad(-84, 68, W, "ffebb0", "e58648", x=30), 10)
        pen(W, 12, (-64, -23), (-53, -54, -24, -61))
        for j in range(30):
            lat = 1.05 * sin(j * 7.19)
            lon = j * 3.719 + r * 0.013
            if cos(lon) < 0:
                continue
            with at(sin(lon) * cos(lat) * 77, sin(lat) * 75, 0.3 + 0.7 * cos(lon), j * 69):
                oval(0, 0, 5, 3, "c3653a" if j % 4 else "319969")
        for i in (-1, 1):
            with at(10 * i, -74, 1, 28 * i):
                box(-10, -6, 28, 17, "68e98a", 5, 3)
        if hot:
            steam(0, -85, t, hot)
        if s > 1.2:
            glint(-51, -37, 14 + 7 * sin(15 * t), W)
            pen("a6fff6c7", 3, (-46, 57), (1, 86, 55, 47))


def spoon(x, y, t, s=1, r=0, load=True, hot=1):
    with at(x, y, s, r):
        pen(K, 58, (-39, 37), (-258, 21, -420, -79))
        pen("93c6d1", 36, (-39, 37), (-258, 21, -420, -79))
        pen(K, 74, (-245, -2), (-402, -78))
        pen(R, 53, (-245, -2), (-402, -78))
        oval(0, 17, 158, 52, D, 11)
        oval(0, 10, 145, 40, "224262", 6)
        if load:
            ball(0, -49, t, 1, 2, hot)
        poly("d0f3ec", (-156, 17), (-118, 55, 97, 69, 158, 14), (114, 121, -115, 118, -156, 17), w=10)
        pen(W, 9, (-97, 58), (-75, 72, -17, 75))
        paw(-344, -45, 0.93, -70)


def fan(x, y, t, s=1, r=0, spd=0, assembly=1):
    with at(x, y, s, r):
        oval(0, 348, 254, 51, "5820153f")
        with at(0, 200 * (1 - assembly)):
            box(-64, 18, 128, 248, D, 13, 21)
            box(-40, 27, 29, 224, T)
            box(-215, 242, 430, 112, "19657c", 14, 32)
            box(-207, 237, 414, 94, T, 10, 31)
            for a in range(-2, 3):
                box(-16 + a * 58, 269, 32, 32, Y if spd * 5 > a + 2 else D, 6, 7)
        # Rotor plane slants in perspective to show the direction of travel.
        with at(0, -336 * (1 - assembly), 1, 0, 1):
            box(-203, -105, 230, 210, D, 13, 70)
            for i in range(3):
                pen(K, 13, (-163 + 25 * i, -50), (-163 + 25 * i, 46))
            with at(25, 0, 0.94 - 0.31 * ease(assembly, 0.73, 1), 0, 1):
                oval(0, 0, 256, 256, T, 19)
                oval(0, 0, 224, 224, "114467", 13)
                for i in range(8):
                    with at(0, 0, 1, 45 * i):
                        pen("143357", 16, (0, 0), (0, 218))
                if assembly > 0.22:
                    with at(0, -440 * sat((0.62 - assembly) / 0.4), 1, t * 35 + spd * 175):
                        for i in range(5):
                            with at(0, 0, 1, i * 72):
                                poly(
                                    grad(-190, 0, "ffde54", "ff7941"),
                                    (-33, -12),
                                    (-175, -107, -50, -215, 17, -207),
                                    (116, -190, 52, -130, 34, -11),
                                    w=8,
                                )
                                pen(W, 7, (-77, -133), (-56, -189, 9, -185))
                if assembly > 0.55:
                    with at(530 * sat((0.94 - assembly) / 0.39), 0):
                        oval(0, 0, 220, 220, None, 12, K)
                        for j in range(8):
                            with at(0, 0, 1, 45 * j):
                                pen("9cd1fffb", 7, (0, -207), (0, -56))
                        oval(0, 0, 70, 70, R, 11)
                        star(0, 0, 52, W, 7)
                pen("84ffffff", 11, (-225, -64), (-216, -204, -46, -232))


def airflow(x, y, t, length, power):
    for i in range(11):
        v = (t * (1.3 + power * 1.4) + i * 0.39) % 1
        offset = (i - 5) * 32
        with at(x + v * length, y + offset * (1 + 0.38 * v) + 11 * sin(t * 6 + i), 1):
            if i % 3:
                pen("defffcea", 4 + 5 * power, (0, 2), (60, 9 * cos(i + t * 3), length * 0.23, 0))
            else:
                pen(
                    "a0b9ffff",
                    9,
                    (0, 8),
                    (107, 3, 148, -4, 131, -25),
                    (111, -47, 95, 1, 142, 7),
                    (193, 14),
                )


def phone(x, y, t):
    with at(x, y, 0.83, -28 + 6 * sin(9 * t)):
        box(-67, -177, 141, 333, T, 15, 33)
        box(-39, -143, 68, 64, K, 0, 15)
        for j in (-1, 1):
            oval(-5 + j * 15, -109, 9, 9, "a3ddeb")
        star(3, 22, 41, Y, 7)
        oval(77, 62, 64, 86, Y, 11)


def brand():
    with at(68, 92):
        box(0, 0, 346, 69, K, 0, 19)
        star(39, 33, 23, Y, 0)
        letter("星猫造物局", 158, 31, 34, W)
        box(263, 11, 70, 46, Y, 0, 10)
        letter("01", 298, 31, 34, K)
    with at(825, 123):
        box(-125, -30, 250, 60, "dd201935", 0, 12)
        letter("AI 原创漫画", 0, -3, 34, W)


def caption(st, accent=Y):
    a, b = (st.split("|") + [""])[:2]
    sz = min(95, int(867 / max(len(a), len(b), 1)))
    if b:
        letter(a, 515, 1360, sz, W, 21, K, bold=5)
        letter(b, 515, 1484, sz, accent, 21, K, bold=5)
    elif a:
        letter(a, 515, 1431, sz, W, 21, K, bold=5)


def wrench(x, y, r, s=1):
    with at(x, y, s, r):
        box(-42, -253, 84, 443, "a3bdd7", 12, 26)
        box(-24, -96, 48, 236, D, 8, 19)
        poly(
            "a7cfdd",
            (-34, -189),
            (-120, -209, -127, -329, -54, -362),
            (-58, -267),
            (45, -261),
            (59, -363),
            (149, -320, 109, -202, 34, -186),
            w=12,
        )
        pen(W, 7, (-70, -328), (-94, -287, -74, -248))
        paw(0, 80, 1.25, 0)


def dial(t):
    impact(t, 520, 885, 1)
    u = ease(t, 12.26, 13.02)
    with at(520 + 8 * hit(t, 13.02), 918, 1 + 0.1 * ease(t, 11.8, 13.18), -6):
        box(-428, -393, 856, 788, D, 21, 91)
        box(-428, -438, 856, 784, T, 18, 91)
        for i in (-1, 1):
            for j in (-1, 1):
                oval(i * 362, j * 312 - 47, 28, 28, W, 9)
                pen(K, 8, (i * 362 - 10, j * 312 - 57), (i * 362 + 10, j * 312 - 37))
        oval(0, 0, 278, 278, "1e4161", 14)
        for j in range(15):
            with at(0, 0, 1, -105 + j * 15):
                pen(W if j < 10 else R, 11, (0, -215), (0, -251))
        for a, st, color in [(-1, "微风", W), (1, "台风", Y)]:
            box(a * 188 - 97, -376, 194, 96, R if a == 1 else K, 9, 16)
            letter(st, a * 188, -334, 65, color, bold=3)
        with at(0, 0, 1, -39 + 78 * u + 16 * hit(t, 13.02)):
            oval(0, 40, 200, 200, "7e2c4d", 14)
            oval(0, 0, 194, 194, R, 14)
            pen("ffab65", 12, (-160, -47), (-74, -202, 90, -144))
            poly(Y, (0, -248), (-48, -128), (47, -128), w=11)
            box(-52, -143, 104, 288, "ff8343", 10, 30)
            pen(K, 152, (0, 38), (-28, 183, -21, 452), (0, 796, 114, 1251))
            pen(O, 130, (0, 38), (-28, 183, -21, 452), (0, 796, 114, 1251))
            paw(0, 44, 1.66)
    if t < 12.92:
        bubble(500, 321, "再拧一点点…", t, 11.8, 83)
    else:
        sfx("咔哒！", 530, 333, 145, t, 12.92, 6)


def launch(t):
    u = ease(t, 13.43, 14.19)

    v = ease(t, 14.35, 15.48)
    x = 617 + 522 * v
    y = 1068 - 348 * v - 116 * sin(v * pi)
    with at(9 * sin(83 * t) * u, 9 * sin(53 * t) * u):
        setroom(t, -37)
        cat(469, 704, t, "shock", 0.99, -8 * u, 0.89, 1)
        duck(
            944 + 445 * ease(t, 13.64, 14.33),
            1069 + sin(18 * t) * 9 - 80 * ease(t, 13.64, 14.33),
            t,
            "idle",
            0.60,
            -10 + 35 * ease(t, 13.64, 14.33),
        )
        desk(t, 1190)
        bowl(666, 1427, 0.81)
        spoon(615 + 4 * sin(54 * t), 1119 + 9 * sin(t * 31), t, 0.91, -5 * u, False)
        fan(175, 1034, t, 0.89, -7, t * 3.59)
        airflow(283, 990, t, 761, 1)
        ball(x, y, t, 1 + v * 0.34, 336 * v, 0)
        speed(t, 629, 965, 1.04, "a8fff5ca", 62)
    sfx("呼——", 442, 346, 135, t, 13.43, -10)
    if t > 14.16:
        caption("等、等一下！")


def flight(t):
    u = (t - 15.33) / 1.63
    impact(t, 75, 963, 2)
    for i in range(49):
        y = (139 * i + 52) % 1960
        x = 1080 - ((t * (2330 + i % 5 * 95) + i * 73) % 1780)
        pen(
            ["3afafff4", "88fffbb2", "9e094884"][i % 3],
            5 + i % 5 * 2,
            (x, y),
            (x + 200 + i % 13 * 28, y),
        )
    x = -245 + 1580 * u + 138 * sin(TAU * u)
    y = 1053 - sin(pi * u) * 214
    with at(x, y, 1, -14 + 24 * u):
        for j in (-1, 1):
            poly(
                "cafff8c6", (-71, j * 131), (-863, j * 141), (-146, j * 84), (-1081, j * 4), (8, j * 39)
            )
        ball(0, 0, t, 1.2 + 1.44 * sin(pi * u), u * 644)
        for j in range(5):
            with at(0, 0, 1, 81 * j - 357 * t):
                pen(W, 10, (203, 0), (207, 77, 156, 137))
    sfx("咻！", 459, 367, 178, t, 15.37, 10)
    caption("鱼丸飞了！")


def swallow(t):
    v = ease(t, 17.14, 17.92)
    u = hit(t, 17.92, 5)
    chew = 0.09 * sin((t - 18.4) * 27) if t > 18.4 else 0
    with at(0, 0):
        setroom(t, -327)
        duck(
            629 + 174 * u,
            928 - 66 * u,
            t,
            "yawn" if t < 17.92 else "yum" if t < 18.53 else "star",
            1.71 + u * 0.32 + chew,
            -12 + 17 * u,
            T,
            max(0, 1 - ease(t, 18.13, 18.64)) + 2 * abs(chew) if t >= 17.92 else 0,
        )
        if t < 17.92:
            x = -143 + 820 * v
            y = 940 + 135 * v - 83 * sin(pi * v)
            airflow(x - 810, y, t, 541, 0.5)
            ball(x, y, t, 1.31 - 0.81 * ease(t, 17.67, 17.92), v * 231)
            bubble(500, 293, "哈啊——", t, 16.92, 88)
        else:
            speed(t, 650, 991, 1.06, "eaffde60", 49)
            sfx("啊呜！", 478, 318, 159, t, 17.92)
            for j in range(7):
                glint(
                    536 + 417 * cos(0.91 * j),
                    913 + 430 * sin(0.91 * j),
                    43 + 27 * sin(t * 15 + j),
                    Y,
                    t * 96,
                )
        desk(t, 1414)
        if t >= 18.41:
            caption("嚼嚼嚼…")


def flock(t, ending=False):
    setroom(t, -224)
    for n, (x, y, s, delay) in enumerate(
        [
            (131, 721, 0.7, 0.31),
            (957, 650, 0.78, 0.46),
            (497, 628, 0.68, 0.54),
            (736, 832, 0.83, 0.17),
            (301, 918, 0.94, 0),
            (996, 1020, 0.84, 0.61),
            (586, 1092, 0.97, 0.28),
            (46, 1150, 0.68, 0.68),
        ]
    ):
        k = 1 - ease(t, 23.48 + delay, 23.85 + delay)
        a = sin(t * 8 + n * 1.6)
        y += k * 1600 + 24 * a
        duck(
            x,
            y,
            t,
            "call" if n % 3 else "star",
            s,
            7 * a,
            [R, T, "ae7ef0", "72b96a", R, "ea84af", "76ddf4", T][n],
        )
        bowl(x, y + 164 * s, 0.58 * s, empty=True)
    if not ending:
        desk(t, 1428)
        bubble(515, 298, "老板，来十份！", t, 23.65, 91, 128, Y, 3)
        if t >= 24.62:
            with at(0, 1740 - 371 * pop(t, 24.66), 1, -7):
                panel = poly("453665", (-100, 0), (1260, 0), (1260, 823), (-100, 823), w=22)
                with inside(panel):
                    speed(t, 486, 137, 0.63, "ac9987ac", 44)
                    cat(344, 252, t, "empty", 1.03, 3, 0.33)
                    sfx("啊？", 777, 142, 141, t, 24.78, -8, W)
    else:
        desk(t, 1310)
        cat(
            492,
            977,
            t,
            "shock" if t < 27.38 else "mad",
            1.22,
            -7 + 4 * sin(5 * t),
            0.7 if t < 27.38 else -0.76,
        )
        wrench(832, 1162, 20 + 5 * sin(t * 6), 0.93)
        paw(179, 1256, 1.26, 18)
        bubble(501, 309, "下集，阿铆该…", t, 26.07, 78, 57, W, -2)
        for i, (st, shade) in enumerate([("A  做防鸭罩", T), ("B  开鱼丸店", Y)]):
            k = pop(t, 26.32 + i * 0.51)
            if k > 0.01:
                with at(494, 1374 + i * 154, k, (-3 if not i else 2)):
                    box(-357, -65, 730, 145, K, 10, 31)
                    box(-366, -78, 730, 145, shade, 10, 31)
                    letter(st, 0, -14, 87, K, bold=5)


def opening(t):
    if t < 1.75:
        u = ease(t, 0.22, 1.67)
        x = 624 - 156 * u
        y = 1249 - 282 * u
        setroom(t)
        cat(436, 777 + 29 * u, t, "want", 1.12 + 0.055 * u, 7 - 9 * u, 0.91 - 0.56 * u)
        desk(t, 1225)
        bowl(584, 1418, 1.15)
        spoon(x, y, t, 1.02 + u * 0.08, 3 - 5 * u, True, 0.81 - 0.51 * u)
        for j in range(3):
            glint(
                x + sin(2.2 * j) * 155,
                y - 88 + 118 * cos(2.2 * j),
                29 + 15 * sin(t * 11 + j),
                Y,
                t * 50,
            )
        bubble(503, 296, "最后一颗鱼丸！", t, -0.16, 81, 0)
        caption("加班到半夜|就盼这一口！")
    elif t < 3.32:
        u = hit(t, 1.75, 5)
        impact(t)
        cat(510 + 34 * sin(t * 40), 770 + 147 * u, t, "burn", 1.24 + 0.33 * u, 7 * sin(t * 27), 0)
        for i in (-1, 1):
            for j in range(3):
                q = (t * 2.65 + 0.33 * j) % 1
                droplet(522 + i * (321 + 159 * q), 815 - 255 * q + 93 * j, 0.64, i * 53)
        spoon(752 + 80 * u, 1279 + 130 * u, t, 0.92, 18 + 12 * sin(t * 15), True, 0.74)
        sfx("烫！！", 512, 320, 190, t, 1.75, -9)
        caption("舌头要熟了！")
    elif t < 5.7:
        u = (t - 3.32) / 2.38
        setroom(t, 22)
        x = 351 + 21 * sin(t * 13)
        y = 754 + 62 * u
        cat(x, y, t, "blow" if t < 5 else "sad", 1.02 - 0.09 * u, -6, 0.7)
        desk(t, 1230)
        bowl(656, 1458, 1)
        spoon(749, 1086 + 14 * sin(t * 9), t, 1.02, -6, True, 0.93)
        if t < 5.04:
            airflow(x + 67, y + 123, t, 274, 0)
            sfx("呼…", 421, 333, 132, t, 3.32)
        else:
            sfx("哈…", 365, 324, 132, t, 5.04, 6, W)
        caption("吹到缺氧了…" if t < 5 else "还烫？！")
    elif t < 6.92:
        impact(t, 533, 853, 2)
        q = pop(t, 5.72)
        cat(480, 907, t, "idea", 1.13, -7 * q, 0.5)
        wrench(823, 1131, 10 + 7 * q, 0.92)
        paw(191, 1223, 1.21, 31)
        if q > 0.01:
            with at(512, 349, q, -9):
                for i in range(9):
                    with at(0, 0, 1, i * 40 + t * 17):
                        pen(Y, 19, (0, -134), (0, -177))
                oval(0, 0, 109, 113, Y, 12)
                pen(W, 17, (-83, -11), (-77, -68, -28, -76))
                pen(K, 9, (-22, 84), (-35, 0), (0, 27), (35, 0), (22, 84))
                box(-48, 79, 96, 58, T, 10, 10)
        caption("我阿铆可是工程师！")


def machine(t):
    if t < 9.19:
        impact(t, 540, 900, 1)
        a = 0.14 + 0.36 * ease(t, 7.1, 7.53) + 0.22 * ease(t, 7.66, 8.07) + 0.28 * ease(t, 8.09, 8.42)
        with at(hit(t, 7.53) * 48, hit(t, 8.42) * 87):
            fan(536, 840, t, 1.24, -7 + 7 * a, 0, a)
        if t > 8.35:
            wrench(1111 - 299 * ease(t, 8.35, 8.62), 1151, -50 + 23 * ease(t, 8.62, 8.93), 1.14)
            glint(655, 888, 85 * max(0, 1 - abs(t - 8.81) * 6), W)
        for j, (label, start) in enumerate([("咔！", 6.98), ("嚓！", 7.56), ("搞定！", 8.38)]):
            if t >= start and t < start + (0.81 if j == 2 else 0.58):
                sfx(label, 511, 321, 149, t, start, 9 if j == 1 else -9)
        caption("造个鱼丸专用风扇！")
    elif t < 11.8:
        setroom(t)
        cat(431, 675, t, "smug" if t < 10.53 else "mad", 0.87, 4, 0.94)
        duck(935, 1375 - 334 * ease(t, 9.57, 10.91), t, "idle", 0.65, -11)
        desk(t, 1190)
        bowl(623, 1440, 0.93)
        spoon(611, 1105, t, 0.87, -9, True, 0.91)
        fan(193, 1020, t, 0.84, -6, t * 1.7)
        airflow(302, 1034, t, 205, 0)
        if t < 10.53:
            bubble(478, 290, "微风，启动！", t, 9.19, 76)
        else:
            bubble(475, 294, "还冒热气？", t, 10.53, 82)
    elif t < 13.43:
        dial(t)
    elif t < 15.33:
        launch(t)
    elif t < 16.96:
        flight(t)
    elif t < 19.17:
        swallow(t)


def punch(t):
    if t < 21.06:
        u = ease(t, 19.17, 21.06)
        setroom(t, -75)
        cat(484, 735, t, "empty" if t < 19.91 else "sad", 1 + 0.22 * u, -5, 0.41)
        desk(t, 1222)
        bowl(592, 1410, 1)
        spoon(537, 1143 + sin(t * 15) * 8, t, 1.23, 7 * sin(t * 19), False)
        if t < 19.91:
            sfx("…", 534, 279, 156, t, 19.17, 0, W)
        else:
            bubble(498, 293, "我的夜宵…", t, 19.91, 86)
            caption("一口都没吃上")
    elif t < 23.47:
        setroom(t, -181)
        duck(539, 959, t, "call", 1.58, 6 * sin(t * 7))
        phone(276, 984 + 22 * sin(t * 11), t)
        desk(t, 1314)
        bowl(771, 1494, 0.85, empty=True)
        if t < 21.82:
            bubble(491, 302, "喂？", t, 21.06, 103, 49)
        else:
            bubble(498, 309, "快来这家！", t, 21.82, 93, 67)
            caption("外卖直接送进嘴！")
    else:
        flock(t, t >= 26.07)


def cover():
    impact(2, 526, 914, 1)
    cat(462, 714, 2.74, "shock", 1.10, -9, 0.6)
    fan(160, 1061, 4, 0.76, -12, 3.3)
    airflow(272, 1022, 0.73, 368, 0.68)
    duck(837, 1017, 1, "yawn", 1.01, 17)
    ball(538, 991, 0.92, 1.42, -19)
    for j in range(6):
        glint(552 + 162 * sin(1.05 * j), 985 + 146 * cos(1.05 * j), 27, Y)
    sfx("我的鱼丸", 488, 281, 148, 1, 0, -5, W)
    sfx("飞进谁嘴了？", 498, 1394, 136, 1, 0, -6, Y)
    with at(455, 1636, 1, -5):
        box(-300, -58, 600, 116, K, 0, 23)
        letter("星猫造物局  /  第 01 集", 0, -4, 48, W)
    letter("AI 原创漫画", 484, 1760, 35, W, 7)


@lru_cache(2)
def stock(width, h):
    # Fixed paper tooth, no flickering digital noise.
    rng = np.random.default_rng(71)
    v = rng.integers(0, 256, (h, width), dtype=np.uint8)
    rgba = np.zeros((h, width, 4), dtype=np.uint8)
    rgba[:, :, :3] = (v[:, :, None] > 127) * 255
    rgba[:, :, 3] = np.abs(v.astype(np.int16) - 127) // 20
    return sk.Image.fromarray(rgba, colorType=sk.ColorType.kRGBA_8888_ColorType)


def render(index, width):
    global c
    h = width * 16 // 9
    surf = sk.Surface(width, h)
    c = surf.getCanvas()
    c.scale(width / 1080, width / 1080)
    t = index / 24
    if index < 0:
        cover()
    else:
        with at(540, 960, 1.025 + 0.009 * sin(5 * t)), at(-540, -960):
            if t < 6.92:
                opening(t)
            elif t < 19.17:
                machine(t)
            else:
                punch(t)
        brand()
    c.drawImage(stock(width, h), 0, 0)
    return surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)[:, :, :3]


def sample(times, width, columns=5, dest="build/comic/proof.jpg"):
    a = [render(round(t * 24), width) for t in times]
    while len(a) % columns:
        a.append(np.zeros_like(a[0]))
    Image.fromarray(np.vstack([np.hstack(a[i : i + columns]) for i in range(0, len(a), columns)])).save(
        dest, quality=94
    )


if __name__ == "__main__":
    if "proof" in sys.argv:
        sample(
            [
                0.1,
                1.58,
                2.5,
                3.83,
                5.45,
                6.34,
                7.3,
                8.84,
                9.92,
                11.53,
                12.33,
                13.12,
                14.04,
                15.14,
                15.96,
                17.28,
                17.82,
                18.66,
                19.7,
                20.73,
                21.6,
                22.65,
                24.42,
                25.64,
                27.85,
            ],
            234,
        )
        sample([-1], 540, 1, "build/comic/cover.jpg")
    else:
        Image.fromarray(render(-1, 1080)).save(OUT / "cover.jpg", quality=97, subsampling=0)
        for i in range(29 * 24):
            sys.stdout.buffer.write(render(i, 1080).tobytes())
