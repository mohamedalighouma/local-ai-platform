"""Signal Flight • The Kubernetes Adventures. All musical positions in quarter notes."""

from pathlib import Path

import mido

BPM = 125
B = 60 / BPM
SR = 48000
T = 25
N = SR * T
TITLE = "The Kubernetes Adventures — Journey into the AI Cluster"
AUTHOR = "Mohamed Ali Ghouma"
CUES = [
    (0, "Signal"),
    (8, "Launch"),
    (16, "Cluster City"),
    (32, "Agents and pods"),
    (44, "Title"),
    (49, "Final hit"),
]
TEXT = [
    "Signals are calling, lights aglow,",
    "Into the cluster, off we go!",
    "Pods may wobble, systems sway,",
    "We find the answer, save the day!",
    "Code, clouds, agents on the ride,",
    "Come explore the future from inside!",
    "Kubernetes Adventures!",
]
SPOKEN = [s.replace(",", "").rstrip("!") for s in TEXT[:6]] + [
    "Koo Burr nay tees Adventures"
]
# syllables, onsets (including release boundary), melody MIDI numbers, choir part, stress
LINES = [
    (
        "Sig nals are call ing lights a glow",
        [1, 1.5, 2, 2.5, 3.5, 4.5, 5.5, 6, 7.6],
        [59, 55, 57, 62, 59, 64, 60, 62],
        [55, 52, 54, 59, 55, 60, 55, 57],
        [1, 0.77, 0.71, 1, 0.75, 1, 0.68, 1.05],
    ),
    (
        "In to the clus ter off we go",
        [8, 8.5, 9, 9.5, 10.5, 11.5, 12.5, 13, 14.95],
        [59, 55, 57, 62, 59, 67, 64, 62],
        [55, 52, 54, 59, 55, 62, 60, 57],
        [1, 0.78, 0.70, 1, 0.77, 1, 0.77, 1.08],
    ),
    (
        "Pods may wob ble sys tems sway",
        [16, 17, 17.5, 18.5, 19.5, 20.5, 21.5, 23.1],
        [64, 62, 59, 55, 60, 64, 62],
        [59, 57, 55, 52, 55, 60, 57],
        [1, 0.78, 1, 0.74, 1, 0.75, 1.04],
    ),
    (
        "We find the an swer save the day",
        [23.5, 24, 24.5, 25, 25.75, 26.5, 27.5, 28, 30.05],
        [57, 59, 62, 67, 64, 64, 60, 62],
        [54, 55, 59, 62, 60, 60, 55, 57],
        [0.76, 1, 0.73, 1, 0.8, 1, 0.74, 1.06],
    ),
    (
        "Code clouds a gents on the ride",
        [31, 32, 33, 33.5, 34.25, 34.75, 35, 36.78],
        [62, 64, 67, 64, 62, 60, 59],
        [59, 60, 64, 60, 57, 55, 55],
        [1, 1, 1, 0.8, 0.82, 0.67, 1.05],
    ),
    (
        "Come ex plore the fu ture from in side",
        [37, 37.5, 38, 38.75, 39.25, 39.85, 40.5, 41, 41.5, 43.58],
        [55, 57, 60, 59, 64, 62, 59, 57, 62],
        [52, 54, 55, 55, 60, 59, 55, 54, 57],
        [0.91, 0.73, 1, 0.68, 1, 0.79, 0.78, 0.8, 1.04],
    ),
    (
        "Ku ber ne tes Ad ven tures",
        [44, 44.5, 45, 46, 47, 48, 49, 51.25],
        [59, 55, 62, 64, 62, 69, 67],
        [55, 52, 59, 60, 57, 62, 62],
        [1, 0.83, 1.02, 1, 0.86, 1.1, 1.07],
    ),
]
# A bass line below a separate, close voicing for the string section.
CHORDS = [
    (0, 40, [55, 59, 62, 66]),
    (4, 36, [55, 59, 60, 64]),
    (6, 38, [54, 57, 62, 64]),
    (8, 31, [55, 59, 62, 69]),
    (12, 30, [54, 57, 62, 64]),
    (16, 28, [55, 59, 62, 64]),
    (19, 36, [55, 60, 64, 67]),
    (21.5, 38, [54, 57, 62, 69]),
    (24, 35, [55, 59, 62, 67]),
    (26, 36, [55, 60, 64, 67]),
    (28, 38, [54, 57, 62, 69]),
    (30, 31, [55, 59, 62, 67]),
    (32, 36, [55, 60, 64, 67]),
    (34, 38, [54, 57, 62, 69]),
    (35, 40, [55, 59, 62, 64]),
    (38, 36, [55, 60, 64, 67]),
    (40.5, 38, [55, 57, 62, 69]),
    (42, 38, [54, 57, 62, 69]),
    (44, 40, [55, 59, 62, 67]),
    (46, 36, [55, 60, 64, 67]),
    (47, 38, [54, 57, 62, 69]),
    (49, 31, [55, 59, 62, 67]),
    (51.5, 31, []),
]


def melody():
    for line, (words, beats, keys, choir, stress) in enumerate(LINES):
        assert (
            len(words.split())
            == len(beats) - 1
            == len(keys)
            == len(stress)
            == len(choir)
        )
        for i, syl in enumerate(words.split()):
            yield (
                line,
                i,
                syl,
                beats[i],
                beats[i + 1] - beats[i],
                keys[i],
                choir[i],
                stress[i],
            )


def midi(dest):
    midi = mido.MidiFile(type=1, ticks_per_beat=480)
    for title, prog in [
        ("Conductor", None),
        ("Signal Flight | lead", 73),
        ("Group response", 52),
    ]:
        track = midi.add_track(title)
        events = []

        def at(beat, ev, events=events):
            events.append((round(beat * 480), ev))

        if prog is None:
            at(0, mido.MetaMessage("set_tempo", tempo=round(60000000 / BPM)))
            at(0, mido.MetaMessage("time_signature", numerator=4, denominator=4))
            at(0, mido.MetaMessage("key_signature", key="G"))
            for beat, event in CUES:
                at(beat, mido.MetaMessage("marker", text=event))
        else:
            ch = 0 if prog == 73 else 1
            at(0, mido.Message("program_change", program=prog, channel=ch))
            for line, i, syl, beat, dur, key, h, velocity in melody():
                if ch and not chorus(line, i):
                    continue
                if not ch:
                    at(beat, mido.MetaMessage("lyrics", text=syl))
                at(
                    beat,
                    mido.Message(
                        "note_on",
                        channel=ch,
                        note=h if ch else key,
                        velocity=int(velocity * (75 if ch else 100)),
                    ),
                )
                at(
                    beat + dur - 0.045,
                    mido.Message(
                        "note_off", channel=ch, note=h if ch else key, velocity=0
                    ),
                )
        at(T / B, mido.MetaMessage("end_of_track"))
        prev = 0
        for tick, ev in sorted(events, key=lambda e: e[0]):
            track.append(ev.copy(time=tick - prev))
            prev = tick
    midi.save(str(dest))


def chorus(line, i):
    return line >= 4 or (line == 1 and i >= 5) or (line == 3 and i >= 5)


if __name__ == "__main__":
    midi(Path("Signal-Flight.mid"))
