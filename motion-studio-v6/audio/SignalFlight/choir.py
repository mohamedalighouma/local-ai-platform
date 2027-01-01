"""Sing a note sequence with phoneme-aware time stretching, using local CMU Flite source vowels."""

import json
from pathlib import Path

import numpy as np
import pyworld as pw
from scipy import ndimage, signal
from scipy.io import wavfile
from score import LINES, SPOKEN, SR, B, N, chorus

HERE = Path(__file__).resolve().parent
ONSETS = [
    [1, 1, 0, 1, 1, 1, 0, 2],
    [0, 1, 1, 2, 1, 0, 1, 1],
    [1, 1, 1, 1, 1, 1, 2],
    [1, 1, 1, 0, 1, 1, 1, 1],
    [1, 2, 0, 1, 0, 1, 1],
    [1, 0, 2, 1, 2, 1, 2, 0, 1],
    [1, 1, 1, 1, 0, 1, 1],
]
VOWELS = {
    "ih",
    "ax",
    "aa",
    "ao",
    "ay",
    "ow",
    "uw",
    "ah",
    "er",
    "iy",
    "ey",
    "ae",
    "aw",
    "eh",
}


def prepare():
    from flite_source import render

    for v in ["rms", "awb"]:
        for n, line in enumerate(SPOKEN):
            render(line, v, HERE / "phones" / f"{v}{n}")


def shape(t, start, end):
    return np.clip((t - start) / (end - start), 0, 1)


def analyze(line, v):
    stem = HERE / "phones" / f"{v}{line}"
    fs, x = wavfile.read(stem.with_suffix(".wav"))
    ph, ends = zip(*json.loads(stem.with_suffix(".json").read_text()))
    x = x.astype(np.float64) / 32768
    f, t = pw.dio(x, fs, f0_floor=62, f0_ceil=430, frame_period=5, allowed_range=0.18)
    f = pw.stonemask(x, f, t, fs)
    sp = pw.cheaptrick(x, f, t, fs, f0_floor=60)
    ap = pw.d4c(x, f, t, fs, fft_size=(sp.shape[1] - 1) * 2, threshold=0.2)
    return ph, np.array([0, *ends]), fs, f, sp, ap


def sing(line, material, which, detune, formant, pace, phase):
    ph, edge, fs, f, spec, noise = material
    _syll, beats, keys, choir, stress = LINES[line]
    ids = [k for k, p in enumerate(ph) if p in VOWELS]
    assert len(ids) == len(keys)
    starts = [k - a for k, a in zip(ids, ONSETS[line])] + [len(ph) - 1]
    # Anticipate consonants. Keep stops brief and stretch vowel nuclei.
    on = np.array(beats) * B
    on[:-1] -= [min(0.10, (edge[k] - edge[s]) * 0.72) for k, s in zip(ids, starts)]
    on += pace * np.sin(np.arange(len(on)) * 2.151 + phase)
    new = [on[0] - 0.04]
    old = [edge[1] - 0.04]
    nuc = []
    for i, k in enumerate(ids):
        a, b = starts[i : i + 2]
        dur = on[i + 1] - on[i]
        pre = (edge[k] - edge[a]) * 0.82
        post = (edge[b] - edge[k + 1]) * 0.82
        r = min(1.0, 0.61 * dur / max(0.001, pre + post))
        A = on[i] + pre * r
        Z = on[i + 1] - post * r
        nuc.append(A)
        if k > a:
            new.append(on[i])
            old.append(edge[a])
        new.extend([A, A + 0.21 * (Z - A), A + 0.75 * (Z - A), Z])
        old.extend([edge[k] + q * (edge[k + 1] - edge[k]) for q in (0, 0.285, 0.65, 1)])
        if k + 1 < b:
            new.append(on[i + 1])
            old.append(edge[b])
    new.append(on[-1] + 0.05)
    old.append(edge[-2] + 0.05)
    time = np.arange(new[0], new[-1], 0.005)
    ix = np.clip(np.interp(time, new, old) * 200, 0, len(f) - 1.001)
    rows = ix.astype(int)
    weight = (ix - rows)[:, None]
    sp = spec[rows] * (1 - weight) + spec[rows + 1] * weight
    ap = noise[rows] * (1 - weight) + noise[rows + 1] * weight
    # Slightly different resonant tract for each robot.
    if formant != 1:
        X = np.clip(np.arange(sp.shape[1]) / formant, 0, sp.shape[1] - 1.001)
        lo = X.astype(int)
        frac = X - lo
        sp = sp[:, lo] * (1 - frac) + sp[:, lo + 1] * frac
    phon = np.array(ph)[np.minimum(len(ph) - 1, np.searchsorted(edge[1:], ix * 0.005))]
    vowel = np.isin(phon, list(VOWELS))
    voiced = (f[rows] > 0) | vowel | np.isin(phon, ["m", "n", "ng", "l", "r", "w", "y"])
    voiced &= ~np.isin(phon, ["s", "sh", "f", "ch", "k", "t", "p", "pau"])
    voiced = ndimage.median_filter(voiced.astype(np.int16), size=3) > 0
    # Smoother sustained tone than raw speech, with a little top-end air.
    hz = np.linspace(0, fs // 2, sp.shape[1])
    ap[voiced] = np.clip(0.76 * ap[voiced] + 0.17 * (hz / 8000) ** 0.85, 0.003, 0.996)
    ap[~voiced] = 1 - 1.0e-8
    idx = np.clip(np.searchsorted(np.array(nuc) - 0.026, time) - 1, 0, len(keys) - 1)
    target = np.array(keys if which != "third" else choir, dtype=float)[idx] + detune
    if which == "low":
        target -= 12
    age = np.maximum(0, time - np.array(nuc)[idx])
    target = ndimage.gaussian_filter1d(target, 3.8)
    target -= 0.56 * np.exp(-age / 0.038)
    target += (
        0.11
        * np.sin(2 * np.pi * (5.32 + detune) * time + phase)
        * shape(age, 0.07, 0.29)
    )
    target += 0.058 * np.sin(2 * np.pi * 2.9 * time + phase) + 0.025 * np.sin(81 * time)
    target -= 0.46 * shape(time, on[-1] - 0.08, on[-1])
    pitch = np.ascontiguousarray(np.where(voiced, 440 * 2 ** ((target - 69) / 12), 0.0))
    # Preserve consonants on stressed beats. Balance phonemes before group summing.
    sp *= 1 + 0.82 * np.exp(-(((hz - 3150) / 1700) ** 2))
    x = pw.synthesize(pitch, np.ascontiguousarray(sp), np.ascontiguousarray(ap), fs)
    tt = new[0] + np.arange(len(x)) / fs
    env = np.sqrt(np.maximum(0, ndimage.uniform_filter1d(x * x, size=1250)))
    x = x * (0.10 / (0.029 + env)) ** 0.81
    mask = np.array(stress)[idx] * np.exp(-0.17 * age)
    if which in ["third", "low", "group"]:
        mask *= np.array([chorus(line, k) for k in idx])
    mask *= np.where(np.isin(phon, ["k", "t", "p", "b", "d", "f", "ch"]), 1.34, 1.0)
    mask *= shape(time, on[0] - 0.028, on[0] + 0.006) * shape(
        time, on[-1] + 0.023, on[-1] - 0.048
    )
    x *= np.interp(tt, time, ndimage.gaussian_filter1d(mask, 1.9))
    x = signal.sosfilt(signal.butter(2, 98, btype="high", fs=fs, output="sos"), x)
    ref = np.quantile(np.abs(x), 0.90)
    if ref > 0.003:
        x = 0.145 * x / ref
    x = np.tanh(2 * x) * 0.5
    return new[0], signal.resample_poly(x, SR, fs)


def choir_track():
    y = np.zeros((N, 2))
    parts = [
        ("rms", "lead", 0, 1.055, 0.002, 0, 0.0, 1, 0.0),
        ("awb", "double", -0.085, 1.085, 0.009, 1.5, 0.018, 0.29, -0.46),
        ("rms", "group", 0.075, 1.125, 0.011, 0.9, -0.009, 0.47, 0.65),
        ("awb", "third", 0.025, 0.99, 0.012, 3, 0.023, 0.49, -0.63),
        ("rms", "low", -0.045, 1.00, 0.008, 2, 0.014, 0.34, 0.19),
    ]
    for line in range(len(LINES)):
        material = {v: analyze(line, v) for v in ("rms", "awb")}
        for v, which, tune, formant, pace, phase, delay, level, pan in parts:
            if which not in ("lead", "double") and line in (0, 2):
                continue
            t, x = sing(line, material[v], which, tune, formant, pace, phase)
            a = round((t + delay) * SR)
            y[a : a + len(x)] += (
                x[:, None]
                * (level * (0.856 if line >= 4 else 1))
                * np.sqrt([1 - pan, 1 + pan])
            )
    return y


if __name__ == "__main__":
    y = choir_track()
    print(np.max(abs(y)), np.std(y))
    wavfile.write("dry.wav", SR, (y * 0.87 / np.max(abs(y)) * 32767).astype("<i2"))
