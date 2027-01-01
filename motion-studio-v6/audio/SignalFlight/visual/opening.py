"""Signal Flight. Motion Studio V6.0 | Original opening, 25 s, 125 bpm.
Render an independent picture master. See README for the optional still path.
All geometry in this file is built from primitives in 1920 x 1080 screen units.
"""

import argparse
import functools
import math as m
import random
import subprocess
from math import cos, pi, sin, tau
from pathlib import Path

import numpy as np
import skia as sk

HERE = Path(__file__).resolve().parent
FPS = 24
BEAT = 0.48
W, H = 1920, 1080
FACE = sk.Typeface.MakeFromFile(str(HERE / "Montserrat_700Bold.ttf"))
INK = "101738"
VIOLET = "443588"
TEAL = "13e0dd"
GOLD = "ffd440"
SNOW = "fff7dc"
WHITE = "ffffff"
CORAL = "ff594a"
B = sk.Rect.MakeXYWH


def sat(x):
    return min(1.0, max(0.0, x))


def sm(x):
    x = sat(x)
    return x * x * (3 - 2 * x)


def ease(a, b, x):
    return sm((x - a) / (b - a))


def mix(a, b, u):
    return a + (b - a) * u


def kick(t):
    return (1 - (t / BEAT) % 1) ** 4


def bump(t, span):
    return sin(pi * sat(t / span))


def pop(t):
    x = 1 - sat(t)
    return 1 - 3 * x**3 + 2 * x * x


@functools.lru_cache(maxsize=4096)
def val(c):
    if isinstance(c, int):
        return c
    return (0xFF000000 | int(c, 16)) if len(c) == 6 else int(c, 16)


def al(c, a):
    return (val(c) & 0xFFFFFF) + (int(255 * sat(a)) << 24)


def grad(x, y, u, v, *cols):
    return sk.GradientShader.MakeLinear([(x, y), (u, v)], [val(c) for c in cols])


def vg(y, z, *cols):
    return grad(0, y, 0, z, *cols)


def rad(x, y, r, *cols):
    return sk.GradientShader.MakeRadial((x, y), r, [val(c) for c in cols])


def pen(c, w=0):
    p = sk.Paint(AntiAlias=True)
    if isinstance(c, sk.Shader):
        p.setShader(c)
    else:
        p.setColor(val(c))
    if w:
        p.setStyle(sk.Paint.kStroke_Style)
        p.setStrokeWidth(w)
        p.setStrokeCap(sk.Paint.kRound_Cap)
        p.setStrokeJoin(sk.Paint.kRound_Join)
    return p


def push(x=0, y=0, z=1, a=0, sy=None):
    g.save()
    g.translate(x, y)
    if a:
        g.rotate(a)
    if z != 1 or sy != None:
        g.scale(z, z if sy is None else sy)


def popg():
    g.restore()


def oval(x, y, w, h, c, s=0):
    g.drawOval(B(x - w, y - h, 2 * w, 2 * h), pen(c, s))


def dot(x, y, r, c, s=0):
    g.drawCircle(x, y, r, pen(c, s))


def line(x, y, u, v, c, w):
    g.drawLine(x, y, u, v, pen(c, w))


def rect(x, y, w, h, c, r=0, s=0):
    if r:
        g.drawRoundRect(B(x, y, w, h), r, r, pen(c, s))
    else:
        g.drawRect(B(x, y, w, h), pen(c, s))


def glow(x, y, r, c, a=0.65):
    dot(x, y, r, rad(x, y, r, al(c, a), al(c, 0.22 * a), al(c, 0)))


def path(pts, close=True):
    p = sk.Path()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        if len(q) == 2:
            p.lineTo(*q)
        elif len(q) == 4:
            p.quadTo(*q)
        else:
            p.cubicTo(*q)
    if close:
        p.close()
    return p


def shape(pts, c, b=None, w=4):
    p = path(pts)
    g.drawPath(p, pen(c))
    if b:
        g.drawPath(p, pen(b, w))
    return p


def stroke(pts, c, w):
    g.drawPath(path(pts, False), pen(c, w))


def star(x, y, r, c, a=0, sy=1):
    push(x, y, r, a, r * sy)
    shape([(0, -1), (0.1, -0.12, 1, 0), (0.1, 0.12, 0, 1), (-0.1, 0.12, -1, 0), (-0.1, -0.12, 0, -1)], c)
    popg()


def arc(x, y, r, a, b, c, w):
    g.drawArc(B(x - r, y - r, 2 * r, 2 * r), a, b - a, False, pen(c, w))


def label(txt, x, y, size, c, w=0, stretch=1, slant=0):
    f = sk.Font(FACE, size)
    f.setSubpixel(True)
    f.setLinearMetrics(True)
    push(x, y, stretch, 0, 1)
    if slant:
        g.skew(-slant, 0)
    g.drawString(txt, -f.measureText(txt) / 2, 0, f, pen(c, w))
    popg()


def blink(t, centers):
    return min(1, min(abs(t - q) / 0.075 for q in centers))


def signal(x, y, z, t):
    # A four-pointed packet, the clue carried from shot to shot
    push(x, y, z, 8 * sin(4 * t))
    glow(0, 0, 240, "ff9141", 0.7)
    for i in range(4):
        g.rotate(90)
        line(43, 43, 51, 51, "ffe842", 6)
        dot(71, 71, 3, "fffaa0")
    star(0, 0, 110, "fff5ab")
    star(0, 0, 100, vg(-90, 94, "ff8c43", "ffe231", "ff823c"))
    star(0, 0, 60, "fffdd3")
    star(-4, -7, 31, "ffffff")
    popg()


def bot(x, y, z, t, angle=0, mode="open", look=0, gesture=0):
    # Compact hover drone, separate antenna, paddles, faceplate and expressions
    push(x, y, z, angle)
    push(0, -65, 1, 12 * sin(7 * t) + 2 * angle)
    line(0, 0, 0, -53, INK, 10)
    line(0, 0, 0, -53, "c1eff1", 5)
    dot(0, -53, 14, INK)
    dot(0, -53, 11, "ff6443")
    dot(-3, -56, 5, GOLD)
    glow(0, -53, 43, "ffab35", 0.45 + 0.4 * kick(t))
    popg()
    oval(0, 102, 24 + 4 * sin(20 * t), 34 + 7 * sin(21 * t), vg(72, 144, "f6ffff", "52feff", "0015eeff"))
    glow(0, 105, 73, TEAL, 0.6)
    rect(-40, 63, 80, 30, INK, 14)
    rect(-32, 75, 64, 11, "23cfe9", 6)
    rect(-119, -27, 238, 68, INK, 23)
    rect(-114, -23, 228, 58, "3984cb", 20)
    rect(-112, -17, 224, 31, "76fbff", 14)
    for i in (-1, 1):
        turn = 25 + 20 * sin(7 * t + i) + gesture * 99
        push(78 * i, 31, 1, -i * turn)
        oval(0, 39, 19, 38, vg(0, 70, "8be9ff", "3b80de"), 0)
        oval(0, 39, 19, 38, INK, 5)
        oval(-4, 48, 5, 16, "8dfaef")
        popg()
    rect(-99, -77, 198, 157, vg(-77, 80, "ecffff", "49eef4", "159ed9", "2b469e"), 55)
    rect(-99, -77, 198, 157, INK, 55, 5)
    rect(-84, -64, 168, 122, "c7fdff", 46)
    push(look * 6, -1)
    rect(-84, -60, 168, 124, vg(-60, 64, "254070", "0a1333", "212454"), 46)
    rect(-84, -60, 168, 124, INK, 46, 5)
    stroke([(-73, -24), (-69, -50, -44, -50), (23, -50)], "6091b5", 4)
    shape([(-78, 9), (-76, -48, -43, -51), (37, -51), (-52, 33)], "18c5f8ff")
    e = blink(t, [2.64, 4.52, 6.7, 9.3, 12.6, 14.7, 16.9, 19.5, 23.5])
    for i in (-1, 1):
        a, b = i * 36 + look * 9, 0
        clr = "91ffff"
        glow(a, b, 42, "00ffff", 0.48)
        if mode == "sleep":
            line(a - 13, 5, a + 13, 5, clr, 6)
        elif mode == "joy":
            stroke([(a - 13, 5), (a, -24, a + 13, 5)], clr, 8)
        elif mode == "star":
            star(a, b, 24, "fff38a", 10, 1.3)
        else:
            oval(a, b, 11, 2 + e * 20, clr)
        for k in range(2):
            line(i * 51 + k * 9 - 5, 23, i * 51 + k * 9 - 2, 17, "ea9ea2", 4)
    if mode == "open":
        oval(0, 23, 7, 9, "8fffff")
    elif mode != "sleep":
        stroke([(-9, 21), (0, 34, 9, 21)], "91ffff", 5)
    popg()
    popg()


def fox(x, y, z, t, angle, mode="happy", look=0):
    push(x, y, z, angle)
    # Flying jacket and streaming scarf
    oval(-3, 151, 92, 81, "e53835")
    oval(-3, 151, 92, 81, INK, 6)
    shape(
        [
            (-30, 109),
            (-120, 65 + 20 * sin(t * 16), -183, 151, -257, 105 + 29 * sin(19 * t)),
            (-220, 150),
            (-250, 172 + 17 * cos(18 * t)),
            (-144, 182, -95, 131 + 20 * cos(t * 16), -20, 137),
        ],
        vg(106, 171, "3ff8ec", "009bbe"),
        INK,
        6,
    )
    rect(-88, 75, 165, 57, "0eacc9", 26)
    rect(-88, 75, 165, 57, INK, 26, 6)
    stroke([(-73, 99), (-23, 134, 61, 100)], "2df7da", 9)
    for i in (-1, 1):
        push(i * 72, -52, i, 5 * sin(9 * t + i) + 6 * i, 1)
        shape(
            [(-45, -21), (31, -129, 44, -105), (67, -39, 36, 47)], vg(-105, 10, "ffbc44", "ff7234"), INK, 6
        )
        shape([(0, -26), (28, -80, 32, -71), (44, -47, 30, 13)], "a03938")
        shape([(6, -27), (20, -44), (24, -34), (32, -49), (29, -12)], "fff1cc")
        popg()
    shape(
        [
            (-114, -14),
            (-108, -123, 91, -141, 111, -11),
            (117, 20),
            (134, 28),
            (118, 35),
            (132, 50),
            (88, 89, 22, 107, 0, 104),
            (-65, 98, -111, 69, -132, 50),
            (-117, 37),
            (-132, 26),
            (-113, 17),
        ],
        vg(-90, 104, "ffcd4d", "ff8628", "e13c34"),
        INK,
        6,
    )
    shape(
        [
            (-120, 49),
            (-68, 40, -81, -35, -16, 26),
            (1, 39, 16, 25),
            (90, -33, 64, 53, 120, 49),
            (39, 118, -40, 112, -120, 49),
        ],
        vg(21, 101, "fffdec", "ffdaaa"),
    )
    # Aviator goggles over forehead
    stroke([(-106, -35), (-5, -87, 102, -46)], INK, 21)
    for i in [-1, 1]:
        push(45 * i, -74, 1, i * 15)
        rect(-41, -27, 82, 54, "eb8732", 23)
        rect(-41, -27, 82, 54, INK, 23, 6)
        rect(-33, -21, 66, 40, vg(-20, 21, "3686c7", "45eaf2"), 18)
        rect(-33, -21, 66, 40, INK, 18, 4)
        line(-18, 10, 1, -15, "a5ffff", 7)
        line(-3, 11, 17, -15, "a5ffff", 3)
        popg()
    # gaze
    push(look * 10, 3)
    e = blink(t, [4.18, 5.88, 8.48, 10.36, 12.37, 14.34, 18.3, 22.94, 24.51])
    for i in [-1, 1]:
        a = 43 * i
        if mode == "joy" or e < 0.2:
            stroke([(a - 17, 16), (a, 0, a + 17, 16)], INK, 7)
        else:
            oval(a, 10, 23, 31 * e, "fffcef")
            oval(a + 5 * look, 10, 16, 26 * e, INK)
            oval(a + 5 * look, 22 * e, 10, 9 * e, "754047")
            dot(a + 5 * look - 4, -1 * e, 6 * e, WHITE)
            dot(a + 5 * look + 6, 10, 3 * e, WHITE)
        stroke([(a - 14, -26 + i * 4), (a, -35, a + 14, -26 - i * 4)], INK, 6)
        oval(i * 76, 41, 12, 6, "ffa282")
    shape([(-13, 31), (-12, 23, 12, 23, 13, 31), (10, 46, -7, 46, -13, 31)], INK)
    oval(-5, 29, 4, 2, "ffd9aa")
    if mode in ("happy", "joy"):
        shape([(-26, 54), (1, 62, 29, 49), (15, 93, -16, 91, -26, 54)], "5b2047", INK, 4)
        shape([(-15, 69), (-1, 58, 14, 69), (5, 83, -8, 81, -15, 69)], "ff7776")
    elif mode == "wow":
        oval(2, 64, 12, 16, INK)
    else:
        stroke([(-18, 58), (-5, 69, 26, 50)], INK, 5)
    popg()
    popg()


def ship(x, y, z, t, ang, boost=1, hero="happy", passenger="joy"):
    # A banked air-sled with two thrust stages
    push(x, y, z, ang)
    for offset, scale in [(-62, 0.50), (68, 0.75)]:
        push(-256, offset, scale)
        n = 200 + boost * (490 + 50 * sin(32 * t))
        shape(
            [
                (0, -51),
                (-n, -22 - 12 * sin(t * 19)),
                (-0.74 * n, 5),
                (-n * 1.25, 22 + 10 * cos(t * 13)),
                (0, 50),
            ],
            grad(-1.25 * n, 0, 0, 0, "0021fff7", "57a4ffff", "28ffff"),
        )
        shape([(0, -36), (-0.72 * n, 7), (0, 31)], "ffffba")
        glow(0, 0, 145, "43fcff")
        rect(-38, -60, 110, 120, "385686", 23)
        rect(-38, -60, 110, 120, INK, 23, 6)
        rect(-47, -54, 23, 108, "96ffff", 10)
        rect(-47, -54, 23, 108, INK, 10, 5)
        popg()
    shape(
        [(-185, -10), (-307, -183), (-237, -179), (-51, -43)],
        vg(-182, -20, "ffb838", "ff5739", "ad3158"),
        INK,
        7,
    )
    shape([(-275, -130), (-264, -110), (-139, -102), (-164, -124)], SNOW)
    shape(
        [(-214, -29), (-207, -198, -81, -249, 30, -239), (136, -237, 237, -125, 232, -15)],
        vg(-237, -20, "caefff", "56acd3", "363f83"),
        INK,
        7,
    )
    shape([(-120, -200), (-49, -240, 46, -224, 114, -186), (66, -218, -24, -212, -109, -174)], "c8ffff")
    oval(6, 1, 221, 89, INK)
    bot(-109, -104 + 5 * sin(11 * t), 0.75, t, -7 + 6 * sin(8 * t), passenger, 0.5, 0)
    fox(76, -110 + 4 * cos(11 * t), 0.78, t, 1 + 6 * cos(9 * t), hero, 0.8)
    shape(
        [
            (-254, -86),
            (-90, -16, 56, 19, 204, -82),
            (313, -72, 379, 11, 308, 61),
            (181, 149, -131, 152, -242, 67),
            (-264, -35),
        ],
        vg(-76, 140, "fffff3", "fff5cc", "9eabbd", "4d5e98"),
        INK,
        8,
    )
    shape(
        [(-247, 0), (-57, 86, 111, 59, 256, -2), (244, 28), (62, 120, -158, 96, -232, 60)],
        vg(5, 115, "ffae33", "fe4230", "b52542"),
    )
    shape(
        [(221, -76), (337, -55, 350, 18, 318, 46), (277, 78, 211, 89, 185, 92), (262, 8, 221, -76)],
        vg(-78, 70, "ffab47", "ff593e", "a3203c"),
        INK,
        4,
    )
    stroke([(248, -56), (287, -43, 302, -20)], "ffe292", 9)
    oval(307, 15, 16, 25, INK)
    oval(307, 15, 11, 18, "a2fffe")
    glow(307, 15, 38, "7affff")
    # fairing highlights
    stroke([(-203, -82), (-160, -174, -87, -199)], "bffffa", 7)
    shape(
        [(173, -173), (233, -120, 230, -52, 207, -42), (169, -17, 93, -1), (152, -39, 203, -65, 173, -173)],
        "6877f9ff",
    )
    stroke([(-199, -58), (-58, 4, 100, 8, 202, -72)], INK, 7)
    stroke([(-198, -50), (-58, 13, 100, 17, 202, -64)], "86fcff", 4)
    for j in range(3):
        line(101 + j * 21, 38 - j * 5, 110 + j * 21, 21 - j * 5, INK, 7)
    # layered swept wing
    shape(
        [(-14, 31), (-284, 147), (-335, 141), (-200, 36)], vg(40, 158, "ffdc4c", "ff4d35", "be3256"), INK, 6
    )
    shape([(-247, 78), (-283, 105), (-170, 98), (-90, 64)], SNOW)
    shape([(-298, 117), (-327, 66), (-358, 65), (-337, 140), (-284, 144)], CORAL, INK, 6)
    rect(-267, 14, 269, 68, vg(14, 79, "fffffa", "ffe5a7", "ea6739"), 34)
    rect(-267, 14, 269, 68, INK, 34, 6)
    rect(-275, 19, 29, 58, "37bddd", 8)
    rect(-275, 19, 29, 58, INK, 8, 5)
    for j in range(3):
        line(-219 + j * 17, 35, -227 + j * 17, 59, INK, 6)
    dot(-31, 46, 30, INK)
    dot(-31, 46, 23, "144d81")
    star(-31, 46, 23, GOLD, 14)
    popg()


def field(t, x=960, y=540, speed=1, warm=False):
    # Perspective star field. The offset is measured in beats.
    if warm:
        cols = "1c669c", "253e85", "2c245f", "160e40"
    else:
        cols = "1d5e92", "133165", "191a48", "0a0c29"
    rect(0, 0, W, H, rad(x, y, 1250, *cols))
    r = random.Random(301)
    for i in range(220):
        a = r.random() * tau
        progress = (r.random() + t * 0.142 * speed) % 1
        radius = 48 + 1220 * (progress**1.9)
        u, v = x + radius * cos(a), y + radius * sin(a)
        length = 0.7 + progress * progress * (speed * 6)
        c = r.choice(["86fafa", "ffef9f", "84b9ff", "ffb1e6", WHITE, "8efff7"])
        opacity = sat(sin(progress * pi) * 1.8) * (0.65 + 0.25 * sin(5 * t + i))
        if i % 15 == 0:
            star(u, v, 13 * progress + 3, al(c, opacity), 13, 1.3)
        else:
            line(u, v, u + cos(a) * length, v + sin(a) * length, al(c, opacity), 0.8 + 3 * progress)


def streaks(t, v=1, n=42):
    r = random.Random(431)
    for i in range(n):
        y = r.uniform(-220, 1400)
        s = r.uniform(200, 670) * v
        x = (r.uniform(0, 2950) - s * 9 * t) % 3200 - 700
        if not 210 < y < 858 or i % 5 == 1:
            line(
                x,
                y,
                x + s,
                y,
                al(r.choice([SNOW, WHITE, "b0faff"]), r.uniform(0.12, 0.48)),
                r.uniform(2, 7),
            )


def rings(t, x, y, size, c):
    push(x, y, size, t * 16)
    for j in range(3):
        q = (t / 1.44 + j / 3) % 1
        dot(0, 0, 50 + 450 * q, al(c, (1 - q) ** 1.4 * 0.7), 2 + q * 7)
    for j in range(2):
        for i in range(8):
            a = 45 * i + (j * 63) * (1 - t)
            arc(0, 0, 308 + j * 17, a, a + 27, al(c, 0.5 - j * 0.28), 6 + j * 2)
    for i in range(72):
        g.rotate(5)
        line(349, 0, 364 if i % 3 else 380, 0, al(c, 0.35 if i % 3 else 0.8), 2.5)
    popg()


def lightning(x1, y1, x2, y2, t, c, scale=1):
    points = [(x1, y1)]
    for j in range(1, 11):
        u = j / 11
        points.append(
            (
                mix(x1, x2, u) + scale * 13 * sin(t * 34 + 11 * j),
                mix(y1, y2, u) + scale * 32 * sin(j * 22.3 + t * 36),
            )
        )
    points.append((x2, y2))
    stroke(points, al(c, 0.21), 21 * scale)
    stroke(points, c, 8 * scale)
    stroke(points, "fffdd2", 3 * scale)


def intro(t):
    field(t, speed=1.5)
    x, y = 960, 532 - 21 * sin(t * 3)
    z = 0.68 + t * 0.28 + 1.5 * ease(1.69, 2.01, t)
    push(x, y, z, -8 + sin(t * 3) * 6)
    # Isometric detector grid
    push(0, 0, 1, -29, 0.61)
    for i in range(-14, 15):
        line(110 * i, -1300, 110 * i, 1300, "1811e4ff", 2.5)
        line(-1300, 110 * i, 1300, 110 * i, "1811e4ff", 2.5)
    popg()
    rings(t, 0, 0, 0.98, "24ffea")
    rings(t, 0, 0, 1.81, "7181ff")
    for j in range(2):
        push(0, 0, 1, 180 * j)
        for i in range(3):
            y = (i - 1) * 154
            p = [(-1600, y * 1.8), (-680, y * 1.8), (-520, y), (-438, y)]
            stroke(p, "599baaff", 3)
            dot(-429, y, 8, TEAL)
            phase = sm((t - 0.05 * i) / (0.74 + 0.09 * i))
            dot(mix(-1110, -430, phase), mix(y * 1.8, y, phase), 9, "c5ffff")
        popg()
    # Incoming digital oscillation
    a = 1 - ease(0.68, 1.16, t)
    for j in range(-36, 37):
        h = (
            3
            + sin(t * 9 + j * 0.21) ** 2 * a * (146 * (1 - abs(j / 37)) ** 0.45)
            + a * 53 * cos(9 * t + j * 2) ** 6
        )
        line(j * 11, -h, j * 11, h, al("98ffff", 0.46 + 0.47 * a), 6)
    for j in range(3):
        q = sat((t - 0.48 * j) / 0.9)
        oval(0, 0, 160 + 510 * q, 59 + 159 * q, al("feff9f", 0.68 * (1 - q)), 6)
    signal(0, 0, 0.45 + 1.2 * pop((t - 0.65) / 0.49) + 0.24 * kick(t), t)
    for i in range(8):
        g.rotate(45)
        u = 150 + 35 * sin(t * 2 + i * 3)
        star(u, 82, 9 + 4 * sin(8 * t + i * 13), "ffda70", -i * 45)
    popg()


def dash(y, t):
    # Cockpit flange and instrument panel
    shape(
        [
            (-100, y + 19),
            (440, y - 80, 840, y + 57),
            (1400, y + 130, 2050, y - 76),
            (2050, 1300),
            (-100, 1300),
        ],
        vg(y - 81, y + 141, "78ddff", "2362b0", "18275f", "0b1038"),
        INK,
        11,
    )
    stroke([(-100, y + 33), (440, y - 66, 840, y + 71), (1400, y + 144, 2050, y - 62)], "69eaff", 6)
    for x, b, a in [(260, y + 21, -2), (1640, y + 79, -8)]:
        push(x, b, 1, a)
        rect(-252, -58, 500, 174, "39397a", 54)
        rect(-252, -58, 500, 174, INK, 54, 10)
        rect(-234, -39, 466, 140, INK, 39)
        for j in range(11):
            h = 10 + 23 * sin(12 * t + j * 25) ** 2
            line(-198 + j * 21, 30 - h, -198 + j * 21, 30 + h, TEAL if j < 8 else GOLD, 11)
        for i, c in enumerate([CORAL, GOLD, TEAL]):
            dot(64 + 61 * i, 28, 21, c)
            dot(58 + 61 * i, 22, 6, WHITE)
            glow(64 + 61 * i, 28, 63, c, 0.24 + 0.31 * kick(t + i * 0.24))
        popg()


def cockpit(t, alarm=False):
    # Camera pullback into the cockpit, then a later warning and departure
    u = t - (13.44 if alarm else 1.92)
    if alarm:
        sky(t, True)
        buildings(t, 1, 2.4)
        streaks(t, 2.5)
    else:
        field(t, speed=0.45)
        for i in range(5):
            y = i * 250 - 40
            line(0, y, 1920, y, "572371c0", 77)
            for x in range(-150, 2200, 320):
                line(x, y - 38, x + 123, y - 38, "7956ffff", 13)
    for i in (-1, 1):
        push(960, 0, i, 0, 1)
        stroke([(765, 1170), (1170, 64, 279, -167)], INK, 112)
        stroke([(765, 1170), (1170, 64, 279, -167)], "275295", 89)
        stroke([(738, 1170), (1135, 84, 310, -142)], "79deff", 9)
        popg()
    zoom = 1 if alarm else 1 + 1.67 * (1 - ease(0.1, 1.17, u))
    push(960, 540, zoom, 2.3 * sin(6 * t) if alarm else 0)
    if alarm:
        rise = ease(1.02, 1.81, u)
        bx = 490 + 1050 * rise
        by = 97 - 735 * rise + 36 * sin(7 * t)
        xf = -299 + 21 * cos(t * 5)
    else:
        pull = ease(0.13, 1.16, u)
        bx = 478 * pull
        by = 34 + 31 * sin(6 * t)
        xf = -329 - 187 * (1 - pull)
    mode = (
        "wow"
        if (alarm and u < 1.17) or (not alarm and u < 1.2)
        else ("joy" if not alarm and u < 1.58 else "smirk")
    )
    fox(
        xf,
        7 + 14 * sin(t * 9) + 40 * sin(t * 8) * int(alarm),
        3.06,
        t,
        -8 + 6 * sin(8 * t) + 9 * sm((u - 1.1) * 3),
        mode,
        1,
    )
    bot(
        bx,
        by,
        2.56 if alarm else 2.92,
        t,
        -11 * sin(4 * t) + 8,
        ("open" if u < 0.74 else "joy")
        if alarm
        else ("sleep" if u < 0.16 else "star" if u < 0.92 else "joy"),
        -1,
        sm((u - 0.71) / 0.45),
    )
    if alarm:
        push(138, -233 + sin(t * 14) * 13, pop(u / 0.25) * (1 - sm((u - 1.04) / 0.28)), 3 * sin(8 * t))
        glow(0, 0, 270, CORAL, 0.78)
        shape([(0, -130), (144, 111), (-144, 111)], "cf203d", INK, 11)
        shape([(0, -111), (126, 101), (-126, 101)], "ee3442", SNOW, 9)
        line(0, -38, 0, 23, WHITE, 23)
        dot(0, 62, 14, WHITE)
        popg()
        if u > 1.16:
            for j in range(7):
                x = 440 + j * 46 + 1200 * ease(1.1, 1.95, u)
                line(
                    x, 88 - j * 41, x + 170, -56 - j * 41, al("b7ffff", 0.7 * (1 - ease(1.5, 1.82, u))), 11
                )
    if not alarm and u > 1:
        for i in range(4):
            q = bump(u - 1 - 0.08 * i, 0.52)
            star(156 + 123 * i, -179 - 61 * i, 45 * q, "fff28c", 9 * t, 1.16)
    popg()
    if alarm or u > 0.67:
        dash(972 + 15 * sin(8 * t) + 210 * (1 - ease(0.64, 1.12, u)) * (not alarm), t)


def station(t):
    u = t - 3.84
    rect(0, 0, W, H, vg(0, H, "13183d", "34579e", "7b63bd", "243267"))
    push(960, 540, 1, -5 - 4 * u)
    g.translate(-960, -540)
    speed = u * u * 560 + u * 100
    for i in range(-1, 8):
        x = i * 480 - (speed * 0.39) % 480
        rect(x, -200, 422, 1320, "28376f", 23)
        rect(x + 22, 50, 383, 593, vg(50, 643, "0f2c60", "00a6c1"), 72)
        for j in range(8):
            line(x + 70, j * 57 + 155, x + 351, j * 57 + 155, "45156496", 25)
        rect(x + 97, 680, 246, 21, "89fffa", 10)
    for y in [10, 893]:
        rect(-600, y - 35, 3400, 95, "0b1842")
        line(-400, y - 29, 2580, y - 29, "969cff", 7)
        for i in range(-1, 6):
            x = i * 680 - (speed * 2.9) % 680
            line(x, y + 5, x + 510, y + 5, "ffc84c", 23)
            line(x, y + 5, x + 510, y + 5, "fffac2", 9)
    for j in range(-1, 4):
        x = j * 1100 - (speed * 1.15) % 1100
        rect(x, -400, 212, 1820, grad(x, 0, x + 212, 0, "121e49", "494c95", "37347d", "1b2656"))
        line(x + 176, 87, x + 176, 797, "43ffff", 14)
        line(x + 176, 87, x + 176, 797, "eeffff", 5)
        for k in range(3):
            push(x + 85, 316 + k * 102, 1)
            stroke([(0, 0), (44, 40), (0, 80)], GOLD, 21)
            popg()
    for j in range(7):
        line(-400, 990 + 51 * j, 2500, 990 + 51 * j, "6631aada", 13)
    popg()
    # Expanding clouds of launch vapor
    r = random.Random(73)
    for i in range(26):
        v = (u + r.random() * 0.54) % 1.3
        px = 626 - v * 984 + r.uniform(-96, 54) + 312 * u
        py = 691 + v * r.uniform(-248, 351)
        oval(px, py, 33 + 123 * v, 32 + 140 * v, al("beeaff", 0.46 * sat(1 - v * 0.8)))
    lift = sm(u * 0.59)
    if u > 0.6:
        streaks(t, 2 * lift, 33)
    ship(
        938 + u * 76 + 713 * ease(1.33, 2.07, u),
        728 - 242 * lift + 17 * sin(11 * t) - 73 * ease(1.3, 1.93, u),
        1.85 - 0.66 * lift,
        t,
        -3 - 10 * lift - 8 * ease(1.33, 2, u),
        1 + lift,
        "smirk",
        "joy",
    )
    # Close pillars flash across the lens
    for i in range(2):
        x = (2280 * i + 1820 - speed * 3.13) % 4800 - 90
        if x > 2100 or x < 0:
            continue
        rect(x, -120, 106, 1400, grad(x, 0, x + 106, 0, "00061c45", "c3090e2e", "f6090e2e"))
        line(x + 106, 0, x + 106, 1080, "8074ffea", 11)


def tunnel(t):
    u = t - 5.76
    field(t, 1464, 427, 4.87)
    push(1498, 405, 1, 6 * sin(t * 4), 0.84)
    r = random.Random(711)
    for i in range(61):
        a = r.random() * tau
        d = (r.random() + t * 0.72) % 1
        dis = 200 + 1830 * d**2
        n = 100 + d * 390
        c = r.choice(["cdeaff", "abccff", "5bcdfe", "25fcf4", "e994e7", "ffbd7d"])
        line(
            cos(a) * dis,
            sin(a) * dis,
            cos(a) * (dis + n),
            sin(a) * (dis + n),
            al(c, d),
            r.uniform(1, 5) + d * 7,
        )
    for j in range(6):
        q = (j * 0.16 + u * 0.88) % 1
        d = 100 + 1740 * q**3
        dot(0, 0, d, al("abfaff", 0.08 + 0.22 * q), 3 + 9 * q)
        for k in range(8):
            a = k * 45 + t * 21
            arc(0, 0, d - 8, a, a + 28, al("7aeafa" if k % 4 else "ffb154", 0.86 * q), 9 + 29 * q)
    popg()
    glow(1498, 405, 530, "76fdff", 0.92)
    signal(1498, 405, 0.72, t)
    q = sm(u / 1.86)
    ship(
        265 + 1142 * q,
        805 - 351 * q + 65 * sin(4 * t),
        1.68 - 1.29 * q,
        t,
        -14 - 9 * sin(6 * u),
        1.4,
        "happy",
        "star",
    )
    if u > 1.56:
        glow(1498, 405, 160 + 2700 * ease(1.56, 1.99, u), "99edff", 1)


def cloud(x, y, z, seed=13, bright=False):
    push(x, y, z)
    c1, c2, c3 = ("ffffeb", "ffdbb0", "ffa492") if bright else ("fff6d8", "ffcab8", "c98ab2")
    r = random.Random(seed)
    for i in range(-3, 4):
        h = r.uniform(41, 81) * (2.1 - 0.4 * abs(i))
        a = i * 85 + r.uniform(-21, 21)
        oval(a, 0, h * 1.15, h, vg(-h, h, c1, c2, c3))
    shape(
        [(-336, 2), (-201, -28, -41, -11), (201, -32, 333, 3), (323, 133, 30, 179), (-267, 136, -336, 2)],
        vg(-5, 135, c2, c3),
    )
    oval(0, 83, 275, 37, c3)
    popg()


def sky(t, quick=False):
    tt = t - 7.68
    rect(0, 0, W, H, vg(0, 1170, "294ca1", "588fea", "ffad96", "ffd78a", "fc8b93"))
    x, y = 1340 - 41 * tt, 431 + 19 * sin(0.8 * tt)
    glow(x, y, 946, "ffcf7e", 0.8)
    dot(x, y, 177, vg(y - 177, y + 160, "ffffe5", "fff295", "ffd6ad"))
    oval(x, y + 104, 366, 14, "70fffbe0")
    oval(x + 89, y + 144, 340, 6, "a0fffbe0")
    for j in range(10):
        y = 100 + 82 * j + 23 * sin(4 * j)
        x = (741 * j - 42 * tt) % 2850 - 500
        oval(x, y, 94 + j * 28, 2 + j, al("fffde3", 0.24))
    for j in range(5):
        x = (j * 571 - 57 * tt) % 2855 - 480
        cloud(x, 565 + 64 * sin(j * 6.23 + 1.3) + 106 * sin(7 * j + 0.6), 1.46, 33 + j)
    for j in range(7):
        x = (j * 459 - 19 * tt) % 3213 - 230
        y = 47 + 144 * cos(j * 22)
        shape([(x, y), (x + 307, y - 70), (x + 12, y + 7)], "68fafacc")
        shape([(x + 76, y + 8), (x + 401, y - 85), (x + 57, y + 19)], "83f8ecdd")
    for j in range(18):
        x = (j * 731 + 622 - 18 * tt) % 2120 - 100
        star(x, (88 * j + 367) % 478, 3 + 6 * sin(8 * t + j) ** 2, "a0fff8d5", 9, 1.3)


def wheel(x, y, z, s, c):
    push(x, y, z, s)
    dot(0, 0, 66, c, 10)
    dot(0, 0, 18, c)
    for i in range(7):
        g.rotate(360 / 7)
        line(0, 0, 0, -87, c, 8)
        oval(0, -86, 7, 10, c)
    popg()


def tower(x, y, z, i, t, kind, far=False):
    push(x, y, z)
    cl = ["535bc0", "298cd2", "5969c7", "3173b0", "3a56a9"][i % 5]
    lt = ["f9eff5", "aee7ff", "ffc5ac", "c2eaff", "ffd382"][i % 5]
    win = ["79f7ff", "ffe8a6", "ffd66b", "7afffe", "ffd1d6"][i % 5]
    dark = "444987" if far else "243d78"
    if far:
        cl = "786bbe"
        lt = "f2abba"
    wd = 90
    if kind == 1:
        # Split spire, animated status beacon
        for p, q in [(-59, 144), (-12, 233), (40, 120)]:
            line(p, 14, p, -q, dark, 7)
            line(p, 14, p, -q, lt, 2)
            dot(p, -q, 9, "ffb471")
            glow(p, -q, 45, "ff9660", 0.29 + 0.6 * kick(t + i * 0.2 + p))
        rect(-55, -114, 113, 193, cl, 14)
        rect(-42, -81, 62, 185, lt, 7)
    if kind == 2:
        rect(-19, -190, 38, 235, dark, 14)
        oval(0, -180, 47, 37, grad(-42, 0, 47, 0, lt, cl, dark))
        oval(-3, -183, 74, 16, SNOW, 5)
        glow(0, -195, 90, win, 0.28 + 0.4 * kick(t))
    # Glass and shaded brass
    rect(-wd, 0, wd * 2, 1920, grad(-wd, 0, wd, 0, lt, cl, cl, dark), 45)
    rect(-51, 16, 92, 1902, dark, 34)
    for j in range(0, 730, 45):
        if kind == 1:
            for a in range(3):
                rect(-37 + a * 26, 51 + j, 20, 21, al(win, 0.93 if (i + j * 2 + a) % 4 else 0.18), 4)
        else:
            rect(-35, 43 + j, 67, 13, al(win, 0.87 if (j * 5 + i) % 7 < 5 else 0.22), 8)
    rect(-69, 34, 8, 1896, "9affffd9", 4)
    rect(64, 58, 8, 1872, "6fcfffff", 4)
    if kind == 0:
        # Disk-shaped observatory with a pilot wheel motif
        oval(0, 0, 91, 138, grad(-74, 8, 79, 8, lt, cl, dark))
        line(0, -119, 0, -219, dark, 7)
        dot(0, -213, 12, GOLD)
        glow(0, -213, 51, "ff7831", 0.66 + 0.3 * kick(t + i * 0.23))
        for j in [226, 83, -24]:
            oval(0, j, 133, 38, dark)
            oval(0, j - 14, 142, 36, grad(-119, j, 144, j, lt, lt, cl))
            oval(0, j - 20, 122, 25, grad(-105, j, 112, j, win, cl, dark))
        dot(-10, 138, 74, cl)
        dot(-10, 138, 66, dark)
        wheel(-10, 138, 0.58, 9 * t, win)
    elif kind == 3:
        for j in range(3):
            rect(-113, 21 + 46 * j, 226, 36, grad(-113, 0, 113, 0, lt, cl, dark), 18)
            rect(-105, 27 + 46 * j, 181, 9, win, 5)
    elif kind == 2:
        rect(-132, 59, 264, 139, grad(-109, 0, 130, 0, lt, cl, dark), 34)
        rect(-128, 74, 252, 95, dark, 37)
        for j in range(8):
            line(j * 29 - 104, 99, j * 29 - 104, 143, win, 8)
        line(-98, 191, 91, 191, lt, 7)
    popg()


def buildings(t, layer, factor=1):
    u = t - 7.68
    speed = [120, 277, 569, 1594][layer] * factor
    spacing = [122, 266, 363, 1270][layer]
    depth = [0.65, 0.91, 1.37, 2.4][layer]
    ybase = [641, 529, 839, 863][layer]
    span = [184, 249, 258, 345][layer]
    for i in range(m.floor(speed * u / spacing) - 4, m.ceil((speed * u + 2100) / spacing) + 1):
        r = random.Random(1373 + 314 * i + 724 * layer)
        x = i * spacing - speed * u + layer * 51 + r.uniform(-34, 34)
        y = ybase + span * r.uniform(-1, 1)
        if x < -442 or x > 2410:
            continue
        if layer == 0:
            w = r.uniform(103, 161)
            rect(x, y, w, 1061, "8f84d1", 21)
            rect(x + 15, y - 35, w * 0.7, 1051, "9391df", 14)
            line(x + 39, y, x + 39, y - 112, "9196dc", 5)
            for j in range(5):
                rect(x + 29, y + 21 + j * 30, w * 0.44, 11, "c1addc", 3)
        else:
            tower(x, y, depth * r.uniform(0.8, 1.18), i + layer * 2, t, r.randrange(4), layer == 1)


def train(t, h, spd, sign=1):
    push(960, h, sign, 0, 1)
    stroke([(-1700, -224), (80, 111, 1854, -34)], "282958", 66)
    stroke([(-1700, -229), (80, 106, 1854, -39)], "c27cb3", 28)
    stroke([(-1700, -226), (80, 109, 1854, -36)], "ffe8a7", 9)
    for j in range(6):
        x = (t * spd) % 4912 - 1600 - j * 247
        u = (x + 1700) / 3554
        y = (1 - u) ** 2 * (-224) + 2 * (1 - u) * u * 111 + u * u * (-34)
        push(x, y - 55, 1, (670 - 960 * u) * 0.016)
        if j == 0:
            shape(
                [(-118, 33), (-109, -44), (66, -44), (184, -31, 192, 33)],
                vg(-50, 30, "fff8df", "e482aa", "644697"),
                "323a78",
                5,
            )
        else:
            rect(-118, -44, 237, 79, vg(-49, 34, "fff8df", "e482aa", "644697"), 18)
        rect(-103, -29, 194, 41, "262954", 12)
        for k in range(6):
            rect(-98 + k * 31, -24, 24, 29, "ffd481", 8)
        popg()
    popg()


def signpost(x, y, t):
    push(x, y, 1, -5)
    for i in (-1, 1):
        rect(i * 212 - 13, 42, 27, 1054, "302954")
        rect(i * 212 - 11, 42, 4, 1054, "8ebcfb")
    rect(-337, -104, 674, 208, "203575", 64)
    rect(-337, -104, 674, 208, INK, 64, 8)
    rect(-324, -90, 648, 180, GOLD, 54, 10)
    rect(-321, -87, 642, 174, "ffffb4", 54, 3)
    label("CLUSTER CITY", -38, 25, 72, "fffcdf", 0, 0.95, 0.1)
    for i in range(2):
        x = 227 + i * 36
        stroke([(x, -33), (x + 26, 0), (x, 33)], GOLD if (i + t * 5) % 2 < 1 else "ff8745", 15)
    for j in range(3):
        star(-248 + 216 * j, -92, 21 * sin(5 * t + j) ** 2, "ffffa4", 11)
    popg()


def city(t):
    u = t - 7.68
    sky(t)
    push(960, 540, 1, 3 * sin(u * 1.9) - 4 * ease(3.84, 5.75, u))
    g.translate(-960, -540)
    buildings(t, 0)
    buildings(t, 1)
    rect(-160, 470, 2310, 710, vg(470, 1160, "00ff8eac", "b4fa979e", "b07b5794"))
    train(t - 6, 745, 756, -1)
    buildings(t, 2)
    signpost(1375 - 380 * u - 541 * ease(3, 4.14, u), 869 - 14 * u, t)
    if u > 3.38:
        train(u - 2.27, 1057, 1248, 1)
    popg()
    # Our lost signal darts back into the skyline
    if u < 4.18:
        x = 705 + 302 * u
        y = 368 + 144 * sin(3.45 * u)
        for j in reversed(range(12)):
            star(
                x - 27 * j, 368 + 144 * sin(3.45 * (u - 0.042 * j)), 21 - 1.6 * j, al("fffc9b", 1 - j / 12)
            )
        signal(x, y, 0.88 + 0.1 * kick(t), t)
    a = sm(u / 2.30)
    b = sm((u - 2.45) / 1.82)
    c = sm((u - 3.98) / 1.78)
    x = -185 + 928 * sm(u / 1.26) + 424 * b - 258 * c + 37 * sin(5 * u)
    y = 477 + 95 * sin(3.52 * u) + 175 * b - 133 * c + 89 * c * sin(8 * u)
    z = 0.84 + 0.27 * a + 0.26 * b + 0.66 * c
    streaks(t, 1.05, 22)
    ship(
        x,
        y,
        z,
        t,
        -9 + 11 * sin(3.52 * u + 0.7) + 9 * c * sin(7.5 * u),
        0.88,
        "happy" if u < 4.9 else "wow",
        "joy" if u < 3.96 else "open",
    )
    # A close fly-by creates speed and hides the city set boundary
    for i in range(3):
        sx = 2450 - (u - 0.65 - 1.85 * i) * 2930
        if -764 < sx < 2785:
            tower(sx, 1078 + 150 * cos(i * 11), 2.32, i + 1, t, i)
    for i in range(4):
        x = (1267 * i - 1265 * u) % 4230 - 1080
        cloud(x, 1344 + 111 * cos(i * 12.3), 2.42, 179 + i, True)


def pod(x, y, z, t, num, trigger, spin):
    q = sat((t - trigger) / 0.28)
    on = t >= trigger
    tilt = sin(t * 12 + spin) * (1 - ease(trigger, trigger + 0.27, t)) * 7 + sin(t * 3 + spin) * 2
    push(x, y, z * (1 + 0.11 * bump(t - trigger, 0.38)), tilt)
    dark = "163674"
    if on:
        c1, c2, c3, c4, c5 = "aefff1", "1ee2da", "18a3d8", "3070cc", "0dffd0"
    else:
        c1, c2, c3, c4, c5 = "ffb080", "ff6653", "e8405c", "862953", "ff4d50"
    pulse = kick(t + num * 0.023)
    glow(0, 0, 320, c5, 0.46 + 0.32 * pulse)
    oval(0, 144, 148, 37, al(c5, 0.17))
    oval(0, 146, 153, 39, al(c5, 0.48), 5)
    oval(0, 147, 129, 28, al(c5, 0.68), 3)
    # Isometric capsule, bevels and latches
    shape([(-139, -89), (0, -160), (139, -89), (139, 83), (0, 158), (-139, 83)], INK, INK, 10)
    shape([(-139, -89), (0, -160), (139, -89), (0, -17)], grad(-141, -79, 81, -79, c1, c2), INK, 6)
    shape([(-139, -89), (0, -17), (0, 158), (-139, 83)], vg(-89, 155, c2, c3, c4), INK, 5)
    shape([(139, -89), (0, -17), (0, 158), (139, 83)], vg(-89, 159, c3, c4, dark), INK, 5)
    stroke([(-128, -87), (0, -149), (126, -87)], c1, 6)
    stroke([(-129, -72), (-7, -10), (-7, 140)], c1, 5)
    stroke([(127, -72), (8, -10), (8, 138)], c2, 4)
    for i in (-1, 1):
        for j in range(3):
            line(i * (17 + j * 43), 123 - j * 22, i * (46 + j * 43), 108 - j * 22, INK, 9)
            line(i * (17 + j * 43), 123 - j * 22, i * (46 + j * 43), 108 - j * 22, c1, 4)
    for i in range(-1, 2):
        line(60 + i * 26, -45 - i * 13, 60 + i * 26, -17 - i * 13, c1, 7)
    push(0, -89, 1, 0, 0.49)
    wheel(0, 0, 0.84, t * 24, INK)
    popg()
    push(-73, 2)
    g.skew(0, 0.52)
    rect(-49, -42, 102, 115, INK, 14)
    label("POD", 2, -3, 34, WHITE, 0.0, 0.93)
    label(f"0{num}", 0, 52, 55, c1)
    popg()
    push(71, 26)
    g.skew(0, -0.52)
    dot(0, 0, 47, INK)
    dot(0, 0, 39, c5, 5)
    if on:
        stroke([(-20, -2), (-4, 15), (21, -15)], "b3ffdb", 11)
    else:
        line(0, -18, 0, 5, "ffd971", 11)
        dot(0, 20, 6, "ffd971")
        glow(0, 0, 66, CORAL, 0.39 + 0.38 * pulse)
    popg()
    if not on:
        for i in (-1, 1):
            stroke([(103 * i, -129), (106 * i, -155), (122 * i, -143), (129 * i, -172)], GOLD, 7)
    if 0 < q < 1:
        dot(0, 0, 193 + 169 * q, al("fffeda", 1 - q), 4 + 11 * (1 - q))
        glow(0, 0, 500, WHITE, (1 - q))
    if on:
        for i in range(7):
            a = 2 * pi * i / 7 + t * 0.71
            star(189 * cos(a), 182 * sin(a), 14 + 11 * sin(8 * t + i * 14), SNOW, t * 14)
    popg()


def trail(start, end, q, c):
    x, y = start
    u, v = end
    line(x, y, u, v, "253772", 40)
    line(x, y, u, v, "6853ac", 20)
    if q <= 0:
        return
    q = sat(q)
    x1, y1 = mix(x, u, q), mix(y, v, q)
    line(x, y, x1, y1, c, 19)
    line(x, y, x1, y1, "e6ffff", 6)
    if q < 1:
        signal(x1, y1, 0.87, q * 3)


def repair(t):
    u = t - 15.36
    field(t, 967, 601, 1.3, True)
    # Animated underlying network
    r = random.Random(921)
    for j in range(6):
        x = (j * 619 - u * 183) % 2823 - 452
        y = r.uniform(61, 958)
        for k in range(3):
            x1, y1 = x + r.choice([-1, 1]) * 212, y + r.choice([-1, 1]) * 196
            line(x, y, x1, y1, "367597ff", 8)
            dot(x1, y1, 11, "996590fc")
            line(x1, y1, x1 + 373, y1, "2c75afed", 7)
            x, y = x1 + 373, y1
    # Camera pulls back after first rescue to reveal the rest of the cluster
    pan = ease(1.81, 2.77, u)
    closer = ease(4.31, 5.64, u)
    push(
        mix(1350, 960, pan),
        mix(529, 321, pan) + 64 * closer,
        1.82 - 0.86 * pan + 0.16 * closer,
        3 * sin(t * 4),
    )
    a = (0, 22 * sin(t * 5))
    b = (-589, 422 + 27 * sin(t * 5 + 2))
    c = (589, 422 + 24 * sin(t * 5 + 3))
    rings(t, 0, 194, 1.29, "398bee")
    trail(a, b, (u - 2.27) / 0.61, "47faff")
    trail(a, c, (u - 3.00) / 0.84, "47faff")
    trail(b, c, (u - 3.84) / 0.51, "47faff")
    if u > 1.82:
        pod(*b, 0.92, t, 2, 18.24, 2)
        pod(*c, 0.92, t, 3, 19.2, 5)
    pod(*a, 1, t, 1, 17.28, 1)
    popg()
    # Scout robot enters at speed and launches the original packet
    bx = -226 + 733 * ease(-0.06, 0.81, u) + 451 * pan
    by = 805 - 221 * ease(0, 0.65, u) + 155 * pan - 248 * closer + 29 * sin(7 * t)
    mode = "open" if u < 0.66 else "star" if u < 1.92 else "joy"
    if 0.52 < u < 2.1:
        phase = ease(1.03, 1.92, u)
        x = mix(bx + 202, 1361, phase)
        y = mix(by - 54, 543, phase) - 108 * bump(u - 1.09, 0.83)
        lightning(bx + 124, by + 31, x, y, t, "63ffec", 0.7 + 0.3 * kick(t))
        signal(x, y, pop((u - 0.52) / 0.38) * 1.13 * (1 - ease(1.91, 2.1, u)), t)
    if u < 0.82:
        for j in range(7):
            line(bx - 820, by + 325 + j * 22, bx - 87, by - 73 + j * 26, "9a7afff9", 7)
    if u > 2.25:
        for i in (-1, 1):
            r = ease(2.26 + (i + 1) * 0.19, 2.98 + (i + 1) * 0.19, u)
            x = 960 + i * (1170 - 604 * r) + i * 31 * cos(6 * t) - i * 112 * closer
            y = 321 + 46 * sin(t * 5 + i) - 47 * closer
            if (i < 0 and 2.4 < u < 2.89) or (i > 0 and 3.2 < u < 3.86):
                lightning(x, y + 100, 960 + i * 559, 671, t, "86ffff", 0.78)
            bot(
                x,
                y,
                1.11 + 0.45 * r + 0.22 * closer,
                t,
                8 * i + 6 * cos(t * 5),
                "joy" if u > 3.88 else "star",
                -i,
                0.76 + 0.14 * sin(16 * t + i),
            )
    if u > 3.84:
        q = ease(3.84, 4.84, u)
        for i in range(23):
            p = sin(pi * sat((u - 3.84 - i % 3 * 0.065) / 1.21))
            a = i * 2.39
            x = 960 + (197 + 721 * q) * cos(a)
            y = 504 + (77 + 536 * q) * sin(a)
            star(x, y, (29 + i % 7 * 3) * p, "ffdd84" if i % 2 else "b1ffff", t * 41)
    z = 2.06 - 0.7 * pan + 1.01 * closer + 5.9 * ease(5.43, 5.87, u)
    bot(
        bx,
        by,
        z,
        t,
        18 * sin(u * 3.43) - 6 + 15 * closer,
        mode,
        1 - pan,
        0.12 + 0.71 * ease(0.24, 0.95, u) + 0.13 * sin(t * 8),
    )
    if u > 5.33:
        signal(bx, by, (u - 5.33) ** 3 * 144, t)


@functools.lru_cache(maxsize=3)
def logotype(word, width, height, bend):
    # Build individual vector glyphs on a shallow upward curve.
    font = sk.Font(FACE, 200)
    font.setLinearMetrics(True)
    glyphs = font.textToGlyphs(word)
    widths = font.getWidths(glyphs)
    tracking = 7
    scale = (width - tracking * (len(glyphs) - 1)) / sum(widths)
    p = sk.Path()
    x = -width / 2
    for glyph, w in zip(glyphs, widths):
        v = w * scale
        q = (x + 0.5 * v) / (width / 2)
        y = bend * q * q
        slope = 4 * bend * q / width
        M = sk.Matrix.MakeAll(scale, -0.187, x, slope * scale, height / 140, y - slope * v / 2, 0, 0, 1)
        p.addPath(font.getPath(glyph), M)
        x += v + tracking
    return p


def inkword(word, x, y, width, height, bend, z, blue=True):
    if z < 0.01:
        return
    push(x, y - height / 2, z)
    g.translate(-13, height / 2)
    p = logotype(word, width, height, bend)
    if blue:
        edge, dark, hi, mid, lo = "54eaff", "0057ab", "ffffff", "fdffeb", "60e7f6"
    else:
        edge, dark, hi, mid, lo = "ffbe34", "bc3b2e", "fff79c", "ffdb43", "ff791a"
    for k, color, border in [
        (27, "080f32", 49),
        (19, edge, 43),
        (16, INK, 38),
        (11, dark, 22),
        (0, INK, 23),
        (0, hi, 10),
    ]:
        push(-0.21 * k, k)
        g.drawPath(p, pen(color, border))
        g.drawPath(p, pen(color))
        popg()
    pp = vg(-height, 23, hi, mid, lo)
    push(0, 4)
    g.drawPath(p, pen(pp, 8))
    g.drawPath(p, pen(pp))
    popg()
    popg()


def badge(t):
    push(0, 0, 1, 7 * t)
    dot(0, 0, 392, INK)
    dot(0, 0, 381, vg(-390, 390, "fffca0", "ff9015", "ffc447"), 11)
    dot(0, 0, 361, rad(0, -201, 583, "338acc", "126398", "212956"))
    dot(0, 0, 350, "65faff", 5)
    for i in range(72):
        g.rotate(5)
        line(0, 331, 0, 312 if i % 3 else 282, "518efffb", 7 if i % 3 == 0 else 3)
    popg()
    for i in (-1, 1):
        push(0, 0, i, 0, 1)
        for j in range(3):
            y = 59 - j * 104
            x = 709 + j * 68
            shape(
                [(90, 53 + j * 12), (x + 31, y - 32), (x - 99, y + 100), (123, 148 + 26 * j)],
                vg(y - 15, y + 78, "ffeb89", "fe8a13", "e14429"),
                INK,
                10,
            )
            line(x - 132, y + 67, x - 50, y + 3, "fff9ae", 10)
        popg()


def title(t):
    u = t - 21.12
    field(t, 965, 503, 1.9, True)
    glow(960, 490, 932, "1767eb", 0.71)
    push(960, 508, 1, 0.95 * t)
    for i in range(36):
        g.rotate(10)
        shape([(0, 0), (1320, -43), (1320, 21)], grad(0, 0, 1280, 0, "4083fdf2", "1885ffff", "00147cfe"))
    for i in range(3):
        q = (u / 2.1 + i * 0.333) % 1
        dot(0, 0, 380 + 763 * q, al("99ffff", 0.41 * (1 - q)), 4)
    popg()
    # Animated orbital trail and the two cast members
    push(
        960,
        503 + 6 * sin(3 * u) + 29 * bump(u, 0.81),
        0.83 + 0.15 * pop(u / 0.43) + 0.018 * sm((u - 2.37) / 0.38),
    )
    badge(t)
    push(0, 0, 1, -17)
    oval(0, 0, 878, 233, "596afcff", 7)
    for j in range(13):
        a = 2.61 * t - 0.145 * j
        x = 878 * cos(a)
        y = 233 * sin(a)
        star(x, y, 31 - j * 2, al("fffc8e", 1 - j / 13), 16)
    popg()
    # Uplifting crew pose
    push()
    g.clipRect(B(-840, -780, 1680, 718))
    fox(
        -301,
        -248 + 7 * sin(6 * t) + 341 * (1 - pop((u - 0.126) / 0.52)),
        1.08,
        t,
        -8 + 3 * cos(6 * t),
        "joy" if 0.69 < u < 1.17 or 2.4 < u < 2.77 else "happy",
        0.27,
    )
    bot(
        288,
        -251 + 14 * sin(5 * t) + 350 * (1 - pop((u - 0.158) / 0.57)),
        1.14,
        t,
        9 + 4 * sin(7 * t),
        "joy" if u < 2.37 else "star",
        -0.18,
        0.81 + 0.13 * sin(t * 9),
    )
    popg()
    # Winged THE cartouche
    v = pop((u - 0.11) / 0.34)
    if v > 0.001:
        push(-4, -233, v, -4)
        shape(
            [(-154, -42), (158, -42), (116, 50), (-136, 50)],
            vg(-42, 52, "ff8b38", "fa4231", "c41e3e"),
            INK,
            11,
        )
        line(-128, -34, 129, -34, "ffb83b", 6)
        label("THE", 0, 25, 75, "fffaba", 0, 1, 0.12)
        popg()
    inkword("KUBERNETES", 0, -12, 1329, 140, 38, pop((u - 0.025) / 0.42), True)
    inkword("ADVENTURES", 0, 169, 1411, 155, 35, pop((u - 0.21) / 0.43), False)
    v = pop((u - 0.59) / 0.35)
    if v > 0.001:
        push(0, 290, v)
        shape([(-678, -38), (-475, -38), (-475, 74), (-678, 74), (-623, 16)], "1b7c9d", INK, 8)
        shape([(678, -38), (475, -38), (475, 74), (678, 74), (623, 16)], "1b7c9d", INK, 8)
        rect(-548, -60, 1096, 116, vg(-60, 56, "2656a8", "132a68"), 32)
        rect(-548, -60, 1096, 116, INK, 32, 12)
        rect(-537, -49, 1074, 95, "79f7ff", 23, 4)
        label("JOURNEY INTO THE AI CLUSTER", 0, 18, 56, SNOW, 0, 1, 0.083)
        popg()
    popg()
    # Sparkle sweep across the enamel lettering
    for i, (x, y) in enumerate([(366, 359), (1552, 394), (606, 538), (1485, 665), (212, 611), (1676, 514)]):
        q = bump(u - 0.31 - i * 0.092, 0.57) + bump(u - 2.22 - i * 0.098, 0.60)
        if q > 0:
            glow(x, y, 108, "ffffc4", q * 0.8)
            star(x, y, 47 * q, WHITE, 14, 1.4)
    if u > 0.95:
        q = ease(0.95, 1.29, u)
        push(960, 982 + 64 * (1 - q))
        label("Created by Mohamed Ali Ghouma", 0, 0, 53, al(INK, q), 10)
        label("Created by Mohamed Ali Ghouma", 0, 0, 53, al(SNOW, q))
        for i in (-1, 1):
            star(i * 509, -18, 17 + 5 * sin(5 * t), GOLD, 12)
        popg()
    if u >= 2.4:
        # Last accent
        for i in range(43):
            a = 2.4 * i
            age = u - 2.4
            d = 402 + (343 + i % 8 * 76) * sm(age / 0.86)
            x = 960 + d * cos(a)
            y = 512 + 0.63 * d * sin(a) + 106 * age * age
            if (x < 242 or x > 1678 or y < 185 or y > 894) and not (y > 884 and 413 < x < 1507):
                star(x, y, (16 + (i % 6) * 3) * bump(age, 1.45), GOLD if i % 3 else TEAL, 43 * t)


def render(t):
    if t < 1.92:
        intro(t)
    elif t < 3.84:
        cockpit(t)
    elif t < 5.76:
        station(t)
    elif t < 7.68:
        tunnel(t)
    elif t < 13.44:
        city(t)
    elif t < 15.36:
        cockpit(t, True)
    elif t < 21.12:
        repair(t)
    else:
        title(t)
    # A few motivated wipe flashes, well separated
    for cut, duration, color, strength in [
        (1.92, 0.17, "fff8c0", 0.41),
        (3.84, 0.14, "ffe7ac", 0.6),
        (5.76, 0.11, "65e1ff", 0.38),
        (7.68, 0.27, "fffad2", 0.98),
        (15.36, 0.16, "88dafa", 0.63),
        (21.12, 0.28, "fff3b0", 0.96),
    ]:
        q = abs(t - cut) / duration
        if q < 1:
            rect(0, 0, W, H, al(color, strength * (1 - q) ** 1.5))


def main():
    import os

    parser = argparse.ArgumentParser(
        description="Signal Flight | Animated picture master, 600 frames, silent."
    )
    parser.add_argument(
        "--out",
        type=Path,
        default=HERE / "silent.mp4",
        help="New picture filename, or use .png with --still.",
    )
    parser.add_argument(
        "--still", type=float, help="Render one PNG at a time in seconds, from 0 to 24.999."
    )
    parser.add_argument("--ffmpeg", default=os.getenv("FFMPEG", "ffmpeg"), help="FFmpeg executable.")
    args = parser.parse_args()
    dst = args.out.resolve()
    if dst.exists():
        parser.error("That output already exists. Please choose a new filename with --out.")
    dst.parent.mkdir(parents=True, exist_ok=True)
    pixels = np.empty((H, W, 4), dtype=np.uint8)
    info = sk.ImageInfo.Make(W, H, sk.kBGRA_8888_ColorType, sk.kPremul_AlphaType)
    surface = sk.Surface.MakeRasterDirect(info, pixels)
    global g
    g = surface.getCanvas()
    if args.still is not None:
        if not (0 <= args.still < 25 and dst.suffix.lower() == ".png"):
            parser.error("Use --still TIME and --out NAME.png with a time from 0 to 24.999 seconds.")
        render(args.still)
        surface.makeImageSnapshot().save(str(dst), sk.kPNG)
        return
    if dst.suffix.lower() != ".mp4":
        parser.error("Use --out NAME.mp4 for a movie.")
    args_ffmpeg = [
        args.ffmpeg,
        "-hide_banner",
        "-loglevel",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "bgra",
        "-s",
        "1920x1080",
        "-r",
        str(FPS),
        "-i",
        "pipe:0",
        "-an",
        "-filter_threads",
        "1",
        "-vf",
        "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p",
        "-colorspace",
        "bt709",
        "-color_primaries",
        "bt709",
        "-color_trc",
        "bt709",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-threads",
        "2",
        "-crf",
        "15",
        "-tune",
        "animation",
        "-bsf:v",
        "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
        "-movflags",
        "+faststart",
        "-metadata",
        "title=The Kubernetes Adventures - Journey into the AI Cluster",
        "-metadata",
        "artist=Mohamed Ali Ghouma",
        str(dst),
    ]
    with subprocess.Popen(args_ffmpeg, stdin=subprocess.PIPE) as encoder:
        for i in range(25 * FPS):
            render(i / FPS)
            encoder.stdin.write(pixels)
            if (i + 1) % FPS == 0:
                print(f"Picture {i + 1}/600", flush=True)
        encoder.stdin.close()
        if encoder.wait():
            raise SystemExit("Video encoding failed")


if __name__ == "__main__":
    main()
