"""Help Yourself v2 comic and action SFX. Original, deterministic synthesis.

Place individual sounds on picture anchors, or use the nominal scene preview.
The default event table is in 37.5-second final time. The mixer takes build time.
"""

import argparse
from dataclasses import dataclass
from pathlib import Path
import wave

import numpy as np

from nightkit import audio, sfx


SR = sfx.SR
SPEED = 1.2
FINAL_DURATION = 37.5
STEMS = ("comedy", "foley")


@dataclass(frozen=True)
class Cue:
    sound: str
    time: float
    gain: float
    pan: float = 0.0


def _time(duration):
    return np.arange(int(duration * SR)) / SR


def _noise(t, low, high, seed):
    noise = sfx.bandpass(np.random.default_rng(seed).normal(size=len(t)), low, high)
    return noise / max(1e-9, np.max(np.abs(noise)))


def _sine(freq, phase=0.0):
    return np.sin(2 * np.pi * np.cumsum(freq) / SR + phase)


def _finish(signal, peak=.72):
    # Raised-cosine ramps keep the one-shots spliceable at zero.
    n = round(.004 * SR)
    tail = round(.022 * SR)
    signal[:n] *= np.sin(np.linspace(0, np.pi / 2, n)) ** 2
    signal[-tail:] *= np.cos(np.linspace(0, np.pi / 2, tail)) ** 2
    signal[0] = signal[-1] = 0
    return (signal * (peak / np.max(np.abs(signal)))).astype(np.float32)


def _voice(t, pitch, formants):
    phase = 2 * np.pi * np.cumsum(pitch) / SR
    sound = np.zeros_like(t)
    for harmonic in range(1, 22):
        hz = pitch * harmonic
        gain = sum(
            weight * np.exp(-.5 * ((hz - centre) / width) ** 2)
            for centre, width, weight in formants
        )
        sound += gain * np.sin(harmonic * phase) / harmonic ** .67
    return sound


def _hiccup(pitch, seed):
    t = _time(.205)
    bend = pitch + 133 * np.exp(-((t - .047) / .028) ** 2) - 38 * t
    throat = _voice(t, bend, ((660, 250, .95), (1530, 315, .7), (2550, 430, .28)))
    puff = _noise(t, 600, 3600, seed)
    shut = 1 / (1 + np.exp((t - .112) * 83))
    return (throat + .21 * puff) * (1 - np.exp(-t * 106)) * np.exp(-t * 8.4) * shut


def _sneeze(pitch, seed):
    t = _time(.435)
    pitch_curve = pitch + 58 * np.sin(np.pi * t / .435) - 46 * t
    throat = _voice(t, pitch_curve, ((700, 220, .75), (1400, 400, .65), (2380, 500, .32)))
    inhale = _noise(t, 350, 1450, seed) * np.exp(-((t - .068) / .047) ** 2)
    expel = _noise(t, 720, 4200, seed + 1) * np.exp(-((t - .198) / .065) ** 2)
    voice_env = .34 * np.exp(-((t - .126) / .036) ** 2) + .45 * np.exp(-((t - .24) / .046) ** 2)
    return .17 * inhale + .78 * expel + voice_env * throat


def _chicken():
    t = _time(.40)
    out = np.zeros_like(t)
    for onset, centre, gain in ((0, 480, .95), (.135, 535, .76), (.244, 620, .58)):
        at = round(onset * SR)
        local = t[:len(t) - at]
        pitch = centre + 163 * np.sin(np.pi * np.minimum(1, local / .065)) - 2450 * local
        pitch = np.maximum(220, pitch)
        voice = _voice(local, pitch, ((960, 280, .9), (1700, 510, .8), (2850, 660, .5)))
        env = (1 - np.exp(-local * 140)) * np.exp(-local * 29)
        out[at:] += gain * voice * env
    return out + .10 * _noise(t, 1200, 4300, 25) * np.exp(-t * 20)


def _peck():
    t = _time(.15)
    tick = .58 * _noise(t, 700, 2800, 34) + .41 * np.sin(2 * np.pi * 995 * t)
    out = tick * np.exp(-t * 114)
    at = round(.067 * SR)
    out[at:] += .65 * tick[:len(t) - at] * np.exp(-t[:len(t) - at] * 128)
    return out


def _giggle():
    t = _time(.50)
    out = np.zeros_like(t)
    for onset, start, gain in ((0, 340, .84), (.126, 377, 1), (.257, 331, .76)):
        at = round(onset * SR)
        local = t[:len(t) - at]
        pitch = start + 62 * np.exp(-((local - .045) / .032) ** 2) - 280 * local
        voice = _voice(local, pitch, ((770, 245, .8), (1730, 300, .85), (2900, 440, .4)))
        env = (1 - np.exp(-local * 80)) * np.exp(-local * 22)
        out[at:] += gain * voice * env
    return out + .12 * _noise(t, 1200, 4400, 51) * np.exp(-t * 6)


def _ceramic_drop():
    t = _time(.29)
    shell = (
        np.sin(2 * np.pi * 879 * t) + .64 * np.sin(2 * np.pi * 1746 * t)
        + .25 * np.sin(2 * np.pi * 3102 * t)
    ) * np.exp(-t * 31)
    grit = _noise(t, 730, 4700, 70) * np.exp(-t * 46)
    tap = sfx.impact(.29, 174, 88, seed=72, body=.60)
    return .48 * tap + .34 * shell + .35 * grit


def _pot_break():
    t = _time(.47)
    out = .48 * sfx.impact(.47, 160, 68, seed=7) + .48 * _noise(t, 1100, 6200, 21) * np.exp(-t * 35)
    for onset, freq, gain in ((.03, 1100, .31), (.075, 1670, .39), (.139, 1480, .26), (.202, 2300, .19)):
        at = round(onset * SR)
        local = t[:len(t) - at]
        ring = np.sin(2 * np.pi * freq * local) + .29 * np.sin(2 * np.pi * freq * 1.77 * local)
        out[at:] += gain * ring * (1 - np.exp(-local * 280)) * np.exp(-local * 41)
    return out


def _exchange(step):
    t = _time(.32)
    up = (590 + step * 45) * (1 + .35 * (1 - np.exp(-t * 17)))
    down = (368 - step * 44) * (.57 + .43 * np.exp(-t * 16))
    cure = (_sine(up) + .35 * _sine(up * 2)) * np.exp(-t * 12)
    depletion = (_sine(down) + .32 * _sine(down * 3)) * np.exp(-t * (9 - .7 * step))
    # A simultaneous high CURED blip and a sagging STR blip.
    return .48 * cure + .65 * depletion


def _zap_helmet():
    t = _time(.31)
    zap = sfx.zap(.31, seed=63)
    steel = (np.sin(2 * np.pi * 1453 * t) + .45 * np.sin(2 * np.pi * 2281 * t)) * np.exp(-t * 21)
    return .70 * zap + .32 * steel


def _doll_turn():
    t = _time(.49)
    pitch = 560 + 102 * np.sin(t * 38) - t * 205
    squeak = (_sine(pitch) + .45 * _sine(pitch * 2.1)) * (np.sin(np.pi * t / .49) ** 2)
    grit = _noise(t, 1200, 3100, 48) * np.sin(np.pi * t / .49) ** 4
    return .58 * squeak + .30 * grit + .12 * np.sin(2 * np.pi * 228 * t) * np.sin(np.pi * t / .49) ** 2


def _denied():
    t = _time(.29)
    signal = np.zeros_like(t)
    for onset, pitch in ((0, 262), (.105, 196)):
        at = round(onset * SR)
        local = t[:len(t) - at]
        base = 2 * np.pi * pitch * local
        env = np.minimum(local / .008, 1) * np.exp(-local * 28)
        signal[at:] += (np.sin(base) + .43 * np.sin(3 * base) + .19 * np.sin(5 * base)) * env
    return signal


def _rebound():
    t = _time(.37)
    springs = 260 + 570 * np.sin(np.pi * np.minimum(t / .37, .97)) ** .82
    springs += 110 * np.sin(t * 125) * np.exp(-t * 8)
    body = (_sine(springs) + .21 * _sine(springs * 2)) * np.exp(-t * 8)
    at = round(.265 * SR)
    tt = t[:len(t) - at]
    body[at:] += .51 * np.sin(2 * np.pi * 116 * tt) * (1 - np.exp(-tt * 175)) * np.exp(-tt * 40)
    return body


def _needles():
    t = _time(.26)
    tick = _noise(t, 1150, 3200, 192) * np.exp(-t * 120) + .4 * np.sin(2 * np.pi * 1510 * t) * np.exp(-t * 67)
    tick *= np.minimum(1, t / .003)
    out = tick.copy()
    at = round(.11 * SR)
    out[at:] += .64 * tick[:len(t) - at]
    return out


# The two stems keep UI gags independent of the in-world comedy in the dry beat.
SOUNDS = {
    "sneeze_elder": ("foley", lambda: _sneeze(195, 9)),
    "sneeze_knight": ("foley", lambda: _sneeze(139, 13)),
    "pot_break": ("foley", _pot_break),
    "exchange_ring": ("comedy", lambda: _exchange(0)),
    "cloud_pass": ("foley", lambda: sfx.whoosh(.77, 900, 370, seed=43)),
    "hiccup_man": ("foley", lambda: _hiccup(119, 10)),
    "hiccup_knight": ("foley", lambda: _hiccup(165, 11)),
    "exchange_amulet": ("comedy", lambda: _exchange(1)),
    "exchange_cheese": ("comedy", lambda: _exchange(2)),
    "chicken_cluck": ("foley", _chicken),
    "chicken_peck": ("foley", _peck),
    "helmet_zap": ("foley", _zap_helmet),
    "exchange_doll": ("comedy", lambda: _exchange(3)),
    "doll_turn": ("foley", _doll_turn),
    "child_giggle": ("foley", _giggle),
    "porcelain_tap": ("foley", _ceramic_drop),
    "cannot_drop": ("comedy", _denied),
    "doll_rebound": ("comedy", _rebound),
    "cloud_drizzle": ("foley", lambda: sfx.rain_bed(2.33, seed=40, drops_per_s=34)),
    "knitting_ticks": ("foley", _needles),
}

FINAL_CUES = (
    Cue("sneeze_elder", 2.94, .26, -.28),
    Cue("pot_break", 4.16, .42, .06),
    Cue("exchange_ring", 4.50, .25, .01),
    Cue("cloud_pass", 5.76, .17, -.12),
    Cue("sneeze_knight", 7.20, .34, .11),
    Cue("hiccup_man", 10.20, .18, -.36),
    Cue("exchange_amulet", 14.50, .26),
    Cue("hiccup_knight", 14.90, .38, .10),
    Cue("exchange_cheese", 17.50, .25),
    Cue("chicken_cluck", 17.87, .34, -.23),
    Cue("chicken_peck", 18.48, .20, -.12),
    Cue("helmet_zap", 19.00, .46, .07),
    Cue("exchange_doll", 22.00, .28),
    Cue("doll_turn", 22.22, .28, .07),
    Cue("child_giggle", 22.77, .22, -.30),
    Cue("porcelain_tap", 24.81, .33, .05),
    Cue("cannot_drop", 25.00, .48),
    Cue("doll_rebound", 25.27, .41, .05),
    Cue("cloud_drizzle", 25.46, .073, .03),
    Cue("chicken_peck", 26.08, .26, -.23),
    Cue("hiccup_knight", 26.69, .42, .05),
    Cue("knitting_ticks", 32.39, .25, -.10),
    Cue("cloud_pass", 33.00, .105),
    Cue("knitting_ticks", 34.15, .18, -.21),
    Cue("hiccup_knight", 35.17, .29, -.16),
    Cue("chicken_peck", 36.36, .14, -.29),
)
DEFAULT_CUES = tuple(
    Cue(cue.sound, round(cue.time * SPEED, 6), cue.gain, cue.pan)
    for cue in FINAL_CUES
)


def one_shot(name):
    """Return a 48 kHz mono float32 one-shot with a silent first and last sample."""
    return _finish(SOUNDS[name][1]())


def mix(cues=DEFAULT_CUES, duration=FINAL_DURATION * SPEED):
    """Return comedy and foley stereo float32 buffers. Cue times are build seconds."""
    if not np.isfinite(duration) or duration <= 0:
        raise ValueError("duration must be positive and finite")
    buses = {name: audio.Sound(duration, SR, loop=False) for name in STEMS}
    samples = {}
    for cue in cues:
        if cue.sound not in SOUNDS:
            raise ValueError(f"Unknown sound {cue.sound!r}")
        if not (0 <= cue.time < duration and 0 <= cue.gain <= 1 and -1 <= cue.pan <= 1):
            raise ValueError(f"Invalid cue {cue!r}")
        if cue.sound not in samples:
            samples[cue.sound] = one_shot(cue.sound)
        bus = buses[SOUNDS[cue.sound][0]]
        bus.place(samples[cue.sound], cue.time, v=cue.gain, pan=cue.pan)
    stems = {}
    for name, sound in buses.items():
        stereo = np.stack((sound.L, sound.R), axis=1)
        fade = min(len(stereo), round(.018 * SR))
        if fade:
            stereo[-fade:] *= np.linspace(1, 0, fade + 1)[1:, None]
        stems[name] = stereo.astype(np.float32)
    return stems


def _wav(path, samples):
    with wave.open(str(path), "wb") as wav:
        wav.setparams((1 if samples.ndim == 1 else 2, 2, SR, 0, "NONE", "not compressed"))
        wav.writeframes(np.rint(np.clip(samples, -1, 1) * 32767).astype("<i2").tobytes())


def write_previews(path):
    path = Path(path)
    ones = path / "one_shots"
    ones.mkdir(parents=True, exist_ok=True)
    for name in SOUNDS:
        _wav(ones / f"{name}.wav", one_shot(name))
    for stem, data in mix().items():
        _wav(path / f"{stem}_build.wav", data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    write_previews(parser.parse_args().output)
