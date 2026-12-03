"""Original synth score for Lost and Found. All cue times are build seconds."""
import argparse
import math
from pathlib import Path
import wave

import numpy as np


FINAL_CUES = (
    ("boss_hit", 0.0, 2.3), ("sword_glory", 2.3, 4.0),
    ("walk", 4.0, 8.1), ("drop", 8.1, 9.8), ("chase", 10.6, 15.5),
    ("edge", 15.5, 19.2), ("jump", 19.2, 21.2), ("after_flop", 21.2, 23.0),
    ("secret", 25.0, 28.8), ("realisation", 28.8, 34.0), ("outro", 34.0, 40.0),
)
DEFAULT_CUES = tuple((name, round(start * 1.2, 6), round(end * 1.2, 6))
                     for name, start, end in FINAL_CUES)
STEMS = ("music", "stings")
PEAK = 10 ** (-6 / 20)
# Build beat of .6 -> .5 seconds after the master speed change.
BEAT = .6
VOICES = {
    "brass": ((1, .65), (2, .24), (3, .11), (4, .035)),
    "strings": ((1, .72), (2, .21), (3, .13), (5, .04)),
    "choir": ((1, .70), (2, .22), (3, .06)),
    "wood": ((1, .76), (2, .19), (3.01, .08)),
    "bell": ((1, .62), (2, .21), (2.73, .12), (4.07, .05)),
    "whistle": ((1, .86), (2, .11), (3, .04)),
    "thud": ((1, .9), (1.68, .15), (2.22, .05)),
}
# Tuples carry offset, MIDI pitch, duration and amplitude, in beats and linear gain.
FANFARE = (
    (0, 62, .48, .105), (.5, 69, .41, .12), (1, 73, .5, .145),
    (1.5, 76, .48, .145), (2, 74, 1.65, .145), (2, 66, 1.65, .045),
)
WALK = (62, 66, 69, 71, 69, 66, 64, 67, 71, 69, 66, 61, 64, 62)
CHASE = (57, 64, 60, 69, 64, 67, 60, 63, 64, 72, 69, 67, 66, 69, 70, 73)
TREASURE = (74, 78, 81, 85, 86, 85, 81, 78, 76, 79, 83, 88)
OUTRO = (66, 69, 71, 69, 64, 67, 69, 67, 66, 62, 64, 69)


def _fade(x, sr, attack, release):
    a = min(len(x) // 2, round(sr * attack))
    b = min(len(x) // 2, round(sr * release))
    if a:
        x[:a] *= (.5 - .5 * np.cos(np.linspace(0, math.pi, a))).reshape(
            (-1,) + (1,) * (x.ndim - 1))
    if b:
        x[-b:] *= (.5 + .5 * np.cos(np.linspace(0, math.pi, b))).reshape(
            (-1,) + (1,) * (x.ndim - 1))


class _Cue:
    def __init__(self, n, sr):
        self.sr = sr
        self.audio = {name: np.zeros((n, 2), np.float32) for name in STEMS}

    def note(self, at, midi, dur, amp, voice, *, pan=0.0, target=None,
             tremolo=0.0, stem="music"):
        start = round(at * self.sr)
        buf = self.audio[stem]
        n = min(round(dur * self.sr), len(buf) - start)
        if n < 4:
            return
        t = np.arange(n) / self.sr
        freq = 440 * 2 ** ((midi - 69) / 12)
        end = freq if target is None else 440 * 2 ** ((target - 69) / 12)
        # Integrate frequency so the glissando stays phase-continuous.
        phase = 2 * np.pi * (freq * t + (end - freq) * t * t / (2 * dur))
        if voice in ("choir", "strings", "whistle"):
            phase += .13 * np.sin(2 * np.pi * 4.9 * t)
        x = np.zeros(n)
        for partial, gain in VOICES[voice]:
            if partial * max(freq, end) < self.sr * .45:
                x += gain * np.sin(partial * phase)
        if voice in ("wood", "bell", "thud"):
            x *= np.exp(-3.6 * t / dur)
        if tremolo:
            x *= .68 + .32 * np.cos(2 * np.pi * tremolo * t)
        attack = .007 if voice in ("wood", "bell", "thud") else .034
        _fade(x, self.sr, attack, .08)
        gains = amp * np.sqrt(np.array([1 - pan, 1 + pan]) / 2)
        buf[start:start + n] += x[:, None] * gains

    def run(self, notes, spacing, voice, *, at=0.0, amp=.09, length=.46):
        for i, pitch in enumerate(notes):
            self.note(at + i * spacing, pitch, length, amp, voice,
                      pan=(-.27, .21, .08, -.10)[i % 4])

    def chord(self, start, notes, duration, amp, voice, **kwargs):
        for i, pitch in enumerate(notes):
            self.note(start, pitch, duration, amp, voice, pan=(i - 1) * .32, **kwargs)


def _perform(name, n, sr):
    c = _Cue(n, sr)
    duration = n / sr
    if name == "boss_hit":
        c.note(0, 40, .49, .42, "thud", target=27, stem="stings")
        c.note(.025, 77, .48, .105, "bell", pan=.25, stem="stings")
        for offset, pitch, d, amp in FANFARE:
            c.note(offset * BEAT, pitch, d * BEAT, amp, "brass")
        c.chord(1.16, (50, 57, 62), 1.3, .041, "strings")
    elif name == "sword_glory":
        c.chord(0, (62, 69, 73), duration * .97, .069, "choir")
        c.run((81, 85, 88, 93, 90), .26, "bell", at=.05, amp=.098, length=.83)
    elif name == "walk":
        c.run(WALK, BEAT / 2, "wood", amp=.122)
        c.run((38, 45, 38, 43, 45, 40, 45), BEAT, "wood", amp=.096, length=.45)
        for i in range(7):
            c.note((i + .55) * BEAT, 31, .15, .080, "thud", target=26)
    elif name == "drop":
        c.note(0, 72, .46, .16, "brass", target=53, stem="stings")
        c.note(.32, 57, .76, .2, "brass", target=39, tremolo=6.8, stem="stings")
        c.note(min(.81, duration * .48), 40, .66, .46, "thud",
               target=25, stem="stings")
    elif name == "chase":
        for start in (0, 2.88):
            c.run(CHASE, .18, "strings", at=start, amp=.086, length=.206)
        for i in range(math.ceil(duration / .36)):
            at = i * .36
            c.note(at, (41, 45, 48, 45, 43, 46, 40, 45)[i % 8], .32, .102, "wood")
            c.note(at + .22, 36, .17, .112, "thud", target=30)
    elif name == "edge":
        for offset, fraction, notes in ((0, .37, (45, 57, 60)), (.58, .23, (46, 57, 61))):
            c.chord(duration * offset, notes, duration * fraction, .055, "strings", tremolo=8.9)
        for i, pitch in enumerate((77, 68, 77, 68)):
            c.note(duration * (.61 + i * .10), pitch, .17, .058, "wood",
                   pan=.24 * (-1) ** i, stem="stings")
    elif name == "jump":
        for i, pitch in enumerate((57, 62, 66, 69, 74)):
            at = duration * i * .14
            c.note(at, pitch, duration - at, .033 + i * .018, "brass")
        c.note(.10 * duration, 53, .90 * duration, .075, "strings", target=74)
    elif name == "after_flop":
        c.note(duration * .067, 88, min(1.14, duration * .63), .17, "whistle",
               target=53, stem="stings")
        c.run((82, 76, 73), .24, "wood", at=duration * .61, amp=.059, length=.34)
    elif name == "secret":
        c.chord(0, (50, 62, 69), 1.1, .075, "brass")
        c.chord(.87, (52, 64, 73), .88, .055, "brass")
        c.chord(1.72, (50, 66, 74), 1.16, .074, "brass")
        c.run(TREASURE, .265, "bell", at=.12, amp=.100, length=.80)
        c.run((50, 57, 52, 59, 50, 57), BEAT, "wood", amp=.075)
    elif name == "realisation":
        for i, pitch in enumerate((74, 70, 66, 63)):
            c.note(i * .57, pitch, .64, .107 - i * .014, "wood")
        c.chord(duration * .42, (50, 57, 65), duration * .39, .033, "choir")
        c.run((74, 77, 81, 84, 81, 77, 76, 74), duration * .069,
              "bell", at=duration * .42, amp=.064, length=.67)
    elif name == "outro":
        c.run(OUTRO, duration / len(OUTRO), "wood", amp=.099, length=.58)
        for i, pitches in enumerate(((50, 57, 66), (47, 54, 62), (43, 50, 59), (45, 52, 61))):
            c.chord(i * duration / 4, pitches, duration * .245, .036, "choir")
        c.note(duration * .83, 57, duration * .17, .052, "bell")
    for x in c.audio.values():
        _fade(x, sr, .012, .030)
    return c.audio


def score(cues=DEFAULT_CUES, dur=48.0, sr=48000):
    """Mix named (name, start, end) rows or a name: (start, end) mapping.

    Each result is a float32 (round(dur * sr), 2) stereo stem. Caller can
    omit cues, leave gaps, or overlap them. Cue placement is sample-accurate.
    """
    if not isinstance(sr, (int, np.integer)) or sr < 8000 or not math.isfinite(dur) or dur < 0:
        raise ValueError("Expected a nonnegative duration and an integer sample rate of at least 8000")
    n = round(dur * sr)
    result = {stem: np.zeros((n, 2), dtype=np.float32) for stem in STEMS}
    rows = ((name, *span) for name, span in cues.items()) if hasattr(cues, "items") else cues
    names = {row[0] for row in FINAL_CUES}
    for name, start, end in rows:
        if name not in names or not (0 <= start < end <= dur + 1e-8):
            raise ValueError(f"Invalid score cue {(name, start, end)!r} for duration {dur}")
        first, last = round(start * sr), min(round(end * sr), n)
        if last <= first:
            continue
        for stem, audio in _perform(name, last - first, sr).items():
            result[stem][first:last] += audio
    for audio in result.values():
        _fade(audio, sr, .007, .012)
        peak = float(np.max(np.abs(audio), initial=0))
        if peak > PEAK:
            audio *= (PEAK - 1e-5) / peak
    return result


def _wav(path, audio, sr):
    with wave.open(str(path), "wb") as dst:
        dst.setnchannels(2)
        dst.setsampwidth(2)
        dst.setframerate(sr)
        dst.writeframes(np.rint(np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes())


def write_previews(output, sr=48000):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    cues_dir = output / "cues"
    cues_dir.mkdir(exist_ok=True)
    stems = score(sr=sr)
    for name, audio in stems.items():
        _wav(output / (name + ".wav"), audio, sr)
    for i, (name, start, end) in enumerate(DEFAULT_CUES, 1):
        length = round(end * sr) - round(start * sr)
        isolated = _perform(name, length, sr)
        _wav(cues_dir / f"{i:02d}_{name}.wav", isolated["music"] + isolated["stings"], sr)
    _wav(output / "score_build_preview.wav", stems["music"] + stems["stings"], sr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Write build-time WAV stems and isolated cues")
    write_previews(parser.parse_args().output)

