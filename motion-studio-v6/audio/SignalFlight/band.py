"""Signal Flight • small sample-free score renderer. One pass, seeded noise, 48 kHz stereo."""

import itertools

import numpy as np
from scipy import signal
from score import CHORDS, SR, B, N, melody

P = np.pi * 2
sin = np.sin
exp = np.exp


def hz(n):
    return 440 * 2 ** ((n - 69) / 12)


def clock(d):
    return np.arange(int(d * SR)) / SR


def ease(t, a, b):
    return np.clip((t - a) / (b - a), 0, 1)


def env(t, atk, hold, r):
    return (
        ease(t, 0, atk) ** 0.8
        * exp(-np.maximum(t - hold, 0) * 5 / r)
        * ease(t, t[-1], t[-1] - 0.006)
    )


def filt(x, cut, mode="low", order=2):
    return signal.sosfilt(
        signal.butter(order, cut, mode, fs=SR, output="sos"), x, axis=0
    )


def chord(b):
    return next(z for z in reversed(CHORDS[:-1]) if b >= z[0])


def room(x, decay=0.85):
    # Diffuse stereo tail with hard early reflections, high-frequency absorption.
    rng = np.random.default_rng(108)
    t = clock(decay)
    y = np.zeros_like(x)
    for k in range(2):
        ir = (
            filt(rng.normal(size=len(t)), [320, 6600], "band")
            * exp(-6 * t / decay)
            * ease(t, 0.019, 0.062)
        )
        ir /= np.linalg.norm(ir)
        for dt, g in [
            (0.029 + 0.004 * k, 0.48),
            (0.054 - 0.005 * k, 0.32),
            (0.086 + 0.003 * k, 0.18),
        ]:
            ir[round(SR * dt)] += g
        y[:, k] = signal.oaconvolve(
            0.85 * x[:, k] + 0.15 * x[:, 1 - k], ir, mode="full"
        )[:N]
    return y


def echo(x, beats=0.75, amt=0.14):
    y = x.copy()
    for i in range(1, 4):
        delay = round(beats * B * SR * i)
        y[delay:] += (
            filt(x[:-delay, :: (-1) ** i], [470, 5700], "band")
            * amt
            * (0.43 ** (i - 1))
        )
    return y


def score():
    rng = np.random.default_rng(4267)
    buses = {
        k: np.zeros((N, 2)) for k in ("kick", "kit", "bass", "pit", "pad", "fx", "lead")
    }

    def put(bus, b, x, amp=1, pan=0):
        s = round(b * SR * B)
        m = min(N - s, len(x))
        if m <= 0:
            return
        pan = np.asarray(pan)
        gains = np.sqrt(np.clip(np.array([1 - pan, 1 + pan]), 0, 2)).T
        if pan.ndim:
            gains = gains[:m]
        buses[bus][s : s + m] += x[:m, None] * amp * gains

    def noise(t, cut, typ="high"):
        a = filt(rng.standard_normal(len(t)), cut, typ)
        return a / (np.std(a) + 1.0e-10)

    def tone(b, n, d, v, pan, kind="bell", bus="pit"):
        F = hz(n)
        d *= B
        if kind == "bell":
            t = clock(d + 0.65)
            q = P * t * F
            y = (
                (
                    sin(q + 0.77 * sin(3 * q) * exp(-17 * t))
                    + 0.34 * sin(q * 2.002) * exp(-5 * t)
                    + 0.21 * sin(q * 4.01) * exp(-12 * t)
                )
                * exp(-4.3 * t)
                * env(t, 0.003, d, 0.56)
            )
        if kind == "pluck":
            t = clock(d + 0.23)
            q = P * t * F + sin(35 * t) * 0.04
            y = (
                (
                    sin(q)
                    + 0.45 * sin(2.006 * q) * exp(-12 * t)
                    + 0.39 * sin(3 * q) * exp(-10 * t)
                    + 0.2 * sin(4.01 * q) * exp(-28 * t)
                    + 0.075 * noise(t, [880, 4600], "band") * exp(-84 * t)
                )
                * exp(-6 * t)
                * env(t, 0.004, d, 0.21)
            )
        if kind == "brass":
            t = clock(d + 0.16)
            q = P * F * (t - 0.0007 * (1 - exp(-68 * t))) + 0.24 * sin(33 * t)
            push = ease(t, 0, 0.052) * (0.66 + 0.34 * exp(-5 * t))
            y = (
                sin(q)
                + 0.67 * push * sin(2 * q)
                + 0.51 * push * sin(3 * q)
                + 0.39 * push**2 * sin(4 * q)
                + 0.24 * push * sin(5 * q)
                + 0.1 * push * sin(6 * q)
            ) * env(t, 0.02, d, 0.16)
            y = np.tanh(y * 1.12)
        if kind == "puff":
            t = clock(d + 0.18)
            q = P * t * F + sin(35 * t) * 0.07
            y = (
                (
                    sin(q + 0.4 * exp(-75 * t) * sin(q * 2))
                    + 0.24 * sin(q * 2)
                    + 0.18 * sin(3 * q)
                    + 0.056 * noise(t, [F * 1.8, F * 3.1], "band")
                )
                * env(t, 0.023, d, 0.18)
                * (0.68 + 0.32 * exp(-7 * t))
            )
        if kind == "reed":
            t = clock(d + 0.21)
            q = P * F * (t - 0.00064 * (1 - exp(-45 * t))) + 0.22 * sin(32 * t) * ease(
                t, 0.06, 0.24
            )
            y = (
                (
                    sin(q + 0.44 * exp(-9 * t) * sin(q * 2))
                    + 0.21 * sin(q * 2.003)
                    + 0.25 * sin(q * 3)
                    + 0.09 * sin(q * 5)
                    + 0.07 * sin(q * 4.024)
                    + 0.025 * noise(t, [1600, 4500], "band")
                )
                * env(t, 0.015, d, 0.19)
                * (0.77 + 0.23 * exp(-8 * t))
            )
        if kind == "bass":
            t = clock(d + 0.09)
            q = P * F * (t + 0.0011 * (1 - exp(-90 * t)))
            y = (
                (
                    sin(q)
                    + 0.51 * sin(2 * q)
                    + 0.3 * sin(3 * q) * exp(-5 * t)
                    + 0.24 * sin(4 * q) * exp(-13 * t)
                    + 0.15 * sin(6 * q) * exp(-19 * t)
                )
                * env(t, 0.005, d, 0.082)
                * (0.68 + 0.32 * exp(-9 * t))
            )
            y = np.tanh(1.48 * y)
        if kind == "strings":
            t = clock(d + 0.39)
            q = P * F * t
            y = 0
            for spread in [-0.0055, 0.001, 0.0059]:
                u = (
                    q * (1 + spread)
                    + rng.uniform(0, P)
                    + 0.35 * sin(t * rng.uniform(29, 35) + rng.uniform(0, P))
                )
                y += (
                    sin(u)
                    + 0.42 * sin(u * 2)
                    + 0.32 * sin(u * 3)
                    + 0.20 * sin(u * 4)
                    + 0.15 * sin(u * 5)
                    + 0.09 * sin(u * 7)
                    + 0.07 * sin(u * 8)
                )
            y = (
                y
                * 0.51
                * env(t, min(d * 0.35, 0.155), d, 0.39)
                * (0.79 + 0.21 * sin(np.pi * t / d))
            )
        put(bus, b, y, v, pan)

    def kick(b, v=1):
        t = clock(0.48)
        q = P * (51 * t + 1.93 * (1 - exp(-31 * t)) + 0.92 * (1 - exp(-160 * t)))
        thump = np.tanh(1.9 * sin(q) * exp(-9.8 * t)) + 0.13 * sin(2 * q) * exp(-16 * t)
        click = 0.29 * noise(t, [1300, 5200], "band") * exp(-205 * t)
        put("kick", b, (thump + click) * env(t, 0.0009, 0.25, 0.23), 0.57 * v)

    def snare(b, v):
        t = clock(0.36)
        q = P * (185 * t + 0.74 * (1 - exp(-82 * t)))
        a = (sin(q) + 0.49 * sin(q * 1.84)) * exp(-23 * t)
        wire = noise(t, [1400, 11600], "band") * (
            0.43 * exp(-15 * t) + 0.30 * exp(-63 * t)
        )
        clap = 0
        for s in [0.008, 0.019, 0.034]:
            clap += noise(t, [860, 3500], "band") * exp(-135 * np.abs(t - s))
        put(
            "kit",
            b,
            (0.64 * a + wire + 0.34 * clap) * env(t, 0.001, 0.19, 0.15),
            v * 0.32,
            0.025,
        )

    def cym(b, v, d=0.095, pan=-0.3):
        t = clock(d)
        metal = (
            sum(
                sin(P * f * t + sin(P * 411 * t) * 1.75)
                for f in [3920, 6351, 8165, 10159, 11849]
            )
            * 0.105
        )
        y = (
            (metal + noise(t, 7110))
            * (0.55 * exp(-6 * t / d) + 0.45 * exp(-95 * t))
            * env(t, 0.0008, d * 0.4, d * 0.6)
        )
        put("kit", b, y, v, pan)

    def tom(b, key, v):
        t = clock(0.49)
        q = P * (hz(key) * t + 0.83 * (1 - exp(-39 * t)))
        y = (sin(q) + 0.4 * sin(q * 1.55) + 0.18 * sin(q * 2.17)) * exp(
            -9.7 * t
        ) + 0.26 * noise(t, [620, 3800], "band") * exp(-72 * t)
        put("kit", b, y * env(t, 0.001, 0.22, 0.26), v, (key - 47) / 17)

    def wash(b, d, v, pan, reverse=False):
        t = clock(d)
        u = t / d
        x = (
            (noise(t, 4100) + 0.55 * noise(t, [890, 3200], "band"))
            * exp(-5 * u)
            * env(t, 0.009, d * 0.62, d * 0.38)
        )
        put("fx", b, x[::-1] if reverse else x, v, pan)

    def sweep(b, d, v, direction):
        t = clock(d)
        u = t / d
        y = (
            noise(t, [500, 2200], "band") * 0.48
            + noise(t, 6400) * 0.62
            + noise(t, [125, 380], "band") * 0.85
        ) * sin(u * np.pi) ** 2
        y += 0.3 * sin(P * 430 * t - 245 * t * t) * sin(np.pi * u) ** 3
        put("fx", b, y, v, direction * (u * 1.94 - 0.97))

    # Radar call, the hero motif in miniature, answered across the stereo field.
    for j, (b, n, v) in enumerate(
        [
            (0, 83, 0.145),
            (0.25, 79, 0.105),
            (0.5, 86, 0.12),
            (0.75, 88, 0.105),
            (1.5, 83, 0.049),
            (2, 91, 0.038),
        ]
    ):
        tone(b, n, 0.48, v, 0.45 * (-1) ** j, "bell", "fx")
    for b, n in [
        (3.75, 79),
        (4, 84),
        (4.25, 88),
        (5.75, 86),
        (6, 90),
        (6.25, 93),
        (7, 86),
        (7.25, 90),
        (7.5, 93),
        (7.75, 98),
    ]:
        tone(b, n, 0.22, 0.064, np.sin(b * 5) * 0.51, "bell", "fx")
    for a, z in itertools.pairwise(CHORDS):
        b, root, notes = a
        d = z[0] - b
        for i, k in enumerate(notes):
            tone(
                b,
                k,
                d,
                0.066 if b >= 8 else 0.049,
                [-0.65, 0.3, -0.25, 0.78][i],
                "strings",
                "pad",
            )
            if b in [8, 16, 24, 32, 44, 49]:
                tone(
                    b,
                    k - 12 if i < 2 else k,
                    [0.69, 0.67, 0.67, 1.3][i] if b != 49 else 2.08,
                    0.098 if i != 3 else 0.069,
                    (i - 1.6) * 0.36,
                    "brass",
                )
        if b < 8:
            tone(b, root, d - 0.14, 0.22, 0, "bass", "bass")
        else:
            for j in np.arange(0, d - 0.07, 0.5):
                if b + j >= 49:
                    break
                if b + j >= 43.5 and b + j < 44:
                    continue
                offs = (
                    0
                    if j % 2 == 0
                    else (12 if j % 2 == 1.5 else 7 if j % 2 == 1 else 0)
                )
                amt = [1, 0.56, 0.81, 0.74][int(2 * j) % 4]
                tone(
                    b + j,
                    root + offs,
                    0.42 if j % 1 == 0 else 0.30,
                    0.385 * amt,
                    0,
                    "bass",
                    "bass",
                )
        if b == 49:
            tone(b, root, 2.1, 0.42, 0, "bass", "bass")
    # Bouncing pizzicato ostinato and short orchestral answers.
    for i in range(8, 98):
        b = i / 2
        if 43.25 < b < 44:
            continue
        _, root, ks = chord(b)
        k = ks[[0, 2, 1, 3, 2, 1, 0, 2][i % 8]]
        pan = 0.57 * (-1) ** i
        tone(
            b + rng.uniform(0, 0.01),
            k + 12,
            0.32,
            0.115 if i % 2 else 0.081,
            pan,
            "pluck",
        )
        if b < 7 or b >= 32:
            tone(b + 0.25, ks[(i + 2) % 4] + 12, 0.22, 0.051, -pan, "bell")
        if b >= 8 and i % 2:
            for j, key in enumerate(ks[:3]):
                tone(b + j * 0.007, key, 0.21, 0.066, 0.36 * (j - 1), "pluck")
    for b, keys in [
        (10.5, [74, 79, 78]),
        (14, [69, 71, 74, 78, 79, 78]),
        (18, [67, 71, 74]),
        (22, [69, 71, 74, 76, 78]),
        (29, [71, 74, 79, 83, 81, 79]),
        (36, [71, 74, 76]),
        (42, [69, 74, 78, 81, 86]),
        (49, [79, 83, 86, 91]),
    ]:
        for j, k in enumerate(keys):
            tone(
                b + 0.25 * j,
                k,
                0.23,
                0.09 if b != 49 else 0.128,
                -0.39 + 0.135 * j,
                "puff",
            )
            tone(b + 0.25 * j, k + 12, 0.27, 0.044, 0.4 - 0.11 * j, "bell")
    for b in [
        11.5,
        15,
        19.5,
        23,
        26.5,
        29.5,
        31,
        34,
        37,
        40.5,
        43,
        44.75,
        46,
        47,
        48,
        49,
    ]:
        for i, k in enumerate(chord(b)[2][:3]):
            tone(
                b,
                k if i != 1 else k - 12,
                0.39 if b != 49 else 1.65,
                0.071 if b < 43 else 0.105,
                (i - 1) * 0.52,
                "brass",
            )
    for line, i, syl, b, d, k, h, v in melody():
        tone(b, k + 12, d - 0.05, v * 0.191, -0.07, "reed", "lead")
        tone(b + 0.012, k + 12, d * 0.83, v * 0.078, 0.27, "puff", "lead")
        tone(b, k + 24, 0.48, v * 0.045, 0.34 * (-1) ** i, "bell", "lead")
        if line >= 4 or i >= 5:
            tone(b + 0.014, h + 12, d * 0.85, v * 0.07, -0.37, "brass", "lead")
    # Drum build, launch, fly-by, half-beat stops at the logo.
    for b in [0, 4, 6, 7]:
        kick(b, 0.53 if b < 6 else 0.76)
    for j, b in enumerate([6.5, 7, 7.25, 7.5, 7.75]):
        tom(b, 53 - j * 3, 0.16 + j * 0.05)
    for b in range(8, 44, 4):
        for j, v in [(0, 1), (1.5, 0.75), (2, 0.99), (2.75, 0.63)]:
            if j == 2.75 and b % 8 == 0:
                continue
            kick(b + j, v)
        for j in (1, 3):
            snare(b + j + 0.008, 0.96 if j == 1 else 1)
        if b in [12, 20, 28, 36]:
            snare(b + 3.75, 0.48)
            tom(b + 3.5, 43, 0.26)
        for i in range(8):
            if b + i / 2 >= 43.5:
                break
            cym(
                b + i * 0.5 + 0.004,
                (0.078 if i % 2 else 0.045),
                0.23 if i in (3, 7) else 0.095,
            )
            if i % 2 and b >= 16:
                cym(b + i * 0.5 + 0.253, 0.036, 0.061, 0.46)
    for j, b in enumerate(
        [
            30,
            30.5,
            30.75,
            31,
            31.25,
            31.5,
            31.75,
            42,
            42.5,
            43,
            43.25,
            44,
            45,
            46,
            47,
            47.5,
            48,
            48.5,
            49,
        ]
    ):
        tom(b, [53, 50, 48, 43, 41, 38, 36][j % 7], 0.31 if b < 44 else 0.38)
    for b in [44, 45, 46, 47, 48, 49]:
        kick(b, 1)
    for b in [45, 47, 48.5, 49]:
        snare(b, 0.84)
    for b in [8, 16, 24, 32, 44, 49]:
        wash(b, 1.44, 0.074, 0.37)
        cym(b, 0.071, 1.35, -0.67)
        d = 1.28 if b in (8, 44) else 0.57
        wash(b - d / B, d, 0.058, -0.52, True)
        if b in [8, 44, 49]:
            t = clock(1.22)
            put(
                "fx",
                b,
                sin(P * (42 * t + 5.9 * (1 - exp(-8 * t)))) * env(t, 0.008, 0.0, 1.2),
                0.34,
            )
    for b, direction in [
        (7.35, 1),
        (15.45, -1),
        (20.8, 1),
        (31.45, -1),
        (43.32, 1),
        (48.45, -1),
    ]:
        sweep(b, 0.74, 0.075, direction)
    for i, b in enumerate([32.5, 34.5, 36, 38, 40]):
        for j in range(2):
            tone(
                b + 0.14 * j,
                [84, 86, 88, 91, 93][i] + j * 7,
                0.28,
                0.072,
                0.63 * (-1) ** i,
                "bell",
                "fx",
            )
    # Tiny response from the robot, a flight squeak and a descending warning.
    for beat, key, span, shift, pan in [
        (3.5, 88, 0.13, -6, -0.6),
        (3.8, 86, 0.12, 4, 0.5),
        (12, 74, 0.32, 13, 0.4),
        (27.88, 79, 0.14, -4, 0.56),
        (28.42, 77, 0.14, -4, 0.56),
        (31.16, 83, 0.096, 3, -0.56),
        (31.42, 88, 0.14, 4, -0.49),
    ]:
        t = clock(span)
        q = P * np.cumsum(hz(key + shift * (t / span) ** 1.85)) / SR
        put(
            "fx",
            beat,
            (sin(q) + 0.12 * sin(2 * q)) * env(t, 0.007, span * 0.48, span * 0.52),
            0.067,
            pan,
        )
    # A quiet sixteenth-note light chase through the tunnel and over the skyline.
    for step in range(12 * 4, 24 * 4):
        b = step / 4
        if b % 1 in (0.25, 0.75):
            tone(
                b,
                chord(b)[2][(step // 2) % 4] + 12,
                0.22,
                0.044,
                0.66 * sin(step * 0.21),
                "pluck",
            )
    hit = buses["kick"]
    duck = 1 - 0.41 * np.clip(
        signal.lfilter([0.001], [1, -0.999], abs(hit[:, 0])) * 3.6, 0, 1
    )
    kit = buses["kit"]
    pit = buses["pit"]
    pad = buses["pad"]
    fx = buses["fx"]
    lead = buses["lead"]
    for k, x in buses.items():
        print(k, round(np.std(x), 3), round(np.max(abs(x)), 3))
    bed = (
        1.09 * hit
        + 1.07 * kit
        + 0.16 * room(kit, 0.59)
        + 0.93 * buses["bass"] * duck[:, None]
    )
    bed += (1.08 * pit + 0.20 * room(pit, 1.02) + pad + 0.27 * room(pad, 1.46)) * duck[
        :, None
    ]
    bed += fx + 0.22 * room(fx, 1.05)
    return bed, echo(lead + 0.23 * room(lead, 1.06), amt=0.11)


if __name__ == "__main__":
    from scipy.io import wavfile

    bed, lead = score()
    for label, x in [("bed", bed), ("lead", lead), ("instrument", bed + lead)]:
        print(label, np.max(abs(x)), np.std(x))
        wavfile.write(label + ".wav", SR, x.astype("float32"))
