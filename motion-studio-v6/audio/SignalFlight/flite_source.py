"""Optional Linux source preparation. Requires libflite1 (CMU Flite 2.2).
Use a single thread. No shared libraries are bundled or needed for cached takes.
"""

import ctypes as C
import itertools
import json
import os
import wave
from functools import lru_cache
from pathlib import Path

P, S, F, I = C.c_void_p, C.c_char_p, C.c_float, C.c_int


def _bind(lib, name, ret, *args):
    fn = getattr(lib, name)
    fn.argtypes = args
    fn.restype = ret
    return fn


@lru_cache(None)
def _load():
    lib = C.CDLL("libflite.so.1")
    _bind(lib, "flite_init", I)()
    return lib


@lru_cache(None)
def _voice(key):
    if key not in {"rms", "slt", "awb", "kal16", "kal"}:
        raise ValueError(f"Unknown Flite voice {key!r}")
    bank = C.CDLL("libflite_cmu_us_" + key + ".so.1")
    return _bind(bank, "register_cmu_us_" + key, P, S)(None)


def render(text, voice, stem):
    """Write stem.wav and stem.json, and return [[phone, end_seconds], ...].
    Times are the engine's Segment annotations. The terminal pause is adjusted
    to the file length because the waveform ends on a synthesis frame boundary.
    """
    if not text.strip():
        raise ValueError("Empty lyric line")
    wav, labels = Path(str(stem) + ".wav"), Path(str(stem) + ".json")
    wav.parent.mkdir(parents=True, exist_ok=True)
    lib = _load()
    u = _bind(lib, "flite_synth_text", P, S, P)(text.encode(), _voice(voice))
    if not u:
        raise RuntimeError("Flite could not render the input")
    try:
        audio = _bind(lib, "utt_wave", P, P)(u)
        if not audio or _bind(lib, "cst_wave_save_riff", I, P, S)(
            audio, os.fsencode(wav)
        ):
            raise OSError(f"Cannot save {wav}")
        relation = _bind(lib, "utt_relation", P, P, S)(u, b"Segment")
        i = _bind(lib, "relation_head", P, P)(relation)
        segments = []
        while i:
            name = _bind(lib, "item_feat_string", S, P, S)(i, b"name").decode()
            end = _bind(lib, "item_feat_float", F, P, S)(i, b"end")
            segments.append([name, round(end, 7)])
            i = _bind(lib, "item_next", P, P)(i)
        with wave.open(str(wav), "rb") as f:
            length = f.getnframes() / f.getframerate()
        if segments and segments[-1][0] == "pau":
            segments[-1][1] = length
        if not segments or any(b[1] <= a[1] for a, b in itertools.pairwise(segments)):
            raise RuntimeError(f"Invalid phoneme boundaries for {text!r}")
        labels.write_text(json.dumps(segments, indent=1) + "\n", encoding="utf-8")
        return segments
    finally:
        _bind(lib, "delete_utterance", None, P)(u)
