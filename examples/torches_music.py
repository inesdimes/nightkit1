"""Original Tibs score. Input cue times are build seconds, stereo float32.

Uses NightKit's existing synthesizer from lostfound_music. All sequences,
intervals, stings and arrangements are new for Tibs.
"""
import argparse
import math
from pathlib import Path

import numpy as np

from examples.lostfound_music import _Cue, _fade, _wav

STEMS = ("music", "stings")
PEAK = 10 ** (-6 / 20)
DUR = 42.0
FINAL_CUES = (("sneak", 0., 8.), ("light_run", 8., 16.), ("chase", 16., 25.5),
              ("heartbeat", 25.8, 27.2), ("blind_sting", 27.32, 28.62),
              ("whoomp", 29.28, 30.06), ("reset", 30.45, 35.))
DEFAULT_CUES = tuple((k, round(a * 1.2, 6), round(b * 1.2, 6)) for k, a, b in FINAL_CUES)
SNEAK = (50, 57, 53, 56, 50, 48, 55, 52, 51, 57, 53, 59, 52, 55, 49, 56)
WORK = (67, 72, 74, 72, 65, 69, 74, 77, 71, 67, 69, 73, 71, 76, 75, 67)
SCRAMBLE = (62, 65, 69, 71, 70, 69, 65, 67, 63, 67, 71, 74, 73, 71, 68, 64, 69, 72, 70)
TENSION_BASS = (38, 38, 45, 45, 37, 40, 36, 43)


def _music(name, n, sr):
    cue = _Cue(n, sr)
    d = n / sr
    if name == "sneak":
        pulse = .64
        for i in range(math.ceil(d / pulse)):
            at = i * pulse
            note = SNEAK[i % len(SNEAK)]
            cue.note(at, note, .34, .135 if i % 4 == 0 else .101, "wood",
                     pan=(-.19, .23, .06)[i % 3])
            if i % 4 in (0, 2):
                cue.note(at + .016, TENSION_BASS[(i // 2) % 8], .71, .076, "strings")
            if i % 4 == 3:
                cue.note(at + .26, note + 12, .24, .044, "wood", pan=.32)
        cue.chord(d * .68, (42, 49, 57), d * .26, .029, "strings", tremolo=5.9)
    elif name == "light_run":
        pulse = .36
        for i in range(math.ceil(d / pulse)):
            at = i * pulse
            cue.note(at, WORK[i % len(WORK)], .27, .094 + .024 * (i % 3 == 0), "wood",
                     pan=(-.28, .12, .28)[i % 3])
            if i % 2 == 0:
                cue.note(at, (43, 50, 45, 48, 43, 46, 48, 50)[(i // 2) % 8], .39, .083, "wood")
            if i % 4 == 2:
                cue.note(at + .117, 79 + i % 3, .32, .065, "bell", pan=.34)
        # Three lift notes support the reach without making the first two hops sound like ignitions.
        for j, note in enumerate((58, 62, 67)):
            cue.note(d * (.66 + j * .071), note, .21, .080 + .019 * j, "brass")
    elif name == "chase":
        pulse = .187
        for i in range(math.ceil(d / pulse)):
            at = i * pulse
            pitch = SCRAMBLE[i % len(SCRAMBLE)] + (2 if (i // 19) % 2 else 0)
            cue.note(at, pitch, .177, .109, "strings", pan=(-.22, .18, -.08, .25)[i % 4])
            if i % 4 in (0, 2):
                cue.note(at, (38, 45, 43, 40, 41)[(i // 4) % 5], .26, .10, "wood")
            if i % 4 in (0, 3):
                cue.note(at + .014, 35 + i % 2, .137, .111, "thud", target=28)
    elif name == "heartbeat":
        for start in (.018, .48 * d):
            cue.note(start, 34, .212, .276, "thud", target=30, stem="stings")
            cue.note(start + .137, 33, .17, .169, "thud", target=28, stem="stings")
    elif name == "blind_sting":
        cue.note(0, 69, d * .57, .126, "brass", target=55, tremolo=5.4, pan=-.22, stem="stings")
        cue.note(d * .53, 53, .39, .110, "wood", pan=.23, stem="stings")
    elif name == "whoomp":
        cue.note(0, 36, d * .72, .284, "thud", target=23, stem="stings")
        for note in (47, 56, 61):
            cue.note(.018, note, d * .78, .099, "brass", stem="stings")
        cue.note(.086, 79, d * .77, .082, "bell", pan=.18, stem="stings")
    elif name == "reset":
        cue.run((58, 63, 65, 63, 58, 60, 62, 57, 55, 57, 53, 56), d / 12,
                "wood", amp=.096, length=.32)
        for j, notes in enumerate(((46, 53, 58), (43, 50, 55), (45, 52, 56))):
            cue.chord(d * j / 3, notes, d * .315, .045, "strings")
    for x in cue.audio.values():
        _fade(x, sr, .011, .037)
    return cue.audio


def score(cues=DEFAULT_CUES, dur=DUR, sr=48000):
    """Accept (name,start,end) rows or name:(start,end). Missing cues leave silence."""
    if not isinstance(sr, (int, np.integer)) or sr < 8000 or not math.isfinite(dur) or dur < 0:
        raise ValueError("Expected sample rate >= 8000 and a nonnegative duration")
    n = round(dur * sr)
    result = {key: np.zeros((n, 2), dtype=np.float32) for key in STEMS}
    schedule = ((key, *span) for key, span in cues.items()) if hasattr(cues, "items") else cues
    names = {name for name, _, _ in DEFAULT_CUES}
    for name, start, end in schedule:
        if name not in names or not 0 <= start < end <= dur + 1e-8:
            raise ValueError(f"Invalid Tibs cue {(name, start, end)!r}")
        first, last = round(start * sr), min(n, round(end * sr))
        if last <= first:
            continue
        for stem, audio in _music(name, last - first, sr).items():
            result[stem][first:last] += audio
    for audio in result.values():
        _fade(audio, sr, .007, .012)
        peak = float(np.max(np.abs(audio), initial=0))
        if peak > PEAK:
            audio *= (PEAK - 1e-5) / peak
    return result


def write_previews(folder, sr=48000):
    folder = Path(folder)
    cue_folder = folder / "cues"
    cue_folder.mkdir(exist_ok=True, parents=True)
    tracks = score(sr=sr)
    for key, audio in tracks.items():
        _wav(folder / (key + ".wav"), audio, sr)
    _wav(folder / "score_build_preview.wav", tracks["music"] + tracks["stings"], sr)
    for i, (name, start, end) in enumerate(DEFAULT_CUES, 1):
        audio = _music(name, round(end * sr) - round(start * sr), sr)
        _wav(cue_folder / f"{i:02d}_{name}.wav", audio["music"] + audio["stings"], sr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    write_previews(parser.parse_args().output)

