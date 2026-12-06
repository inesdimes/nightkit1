"""Original pause-menu bossa, tape decay and choice tag. Cue times are build seconds."""
import argparse
import math
from pathlib import Path

import numpy as np

from examples.lostfound_music import _Cue, _fade, _wav

SPEED = 1.2
FINAL_DURATION = 37.
DUR = FINAL_DURATION*SPEED
FINAL_CUES = (("menu", 0., 27.), ("tape_slow", 27., 31.), ("choice", 33.5, FINAL_DURATION))
DEFAULT_CUES = tuple((name, round(a*SPEED, 6), round(b*SPEED, 6)) for name, a, b in FINAL_CUES)
PEAK = 10**(-6/20)
BEAT = .60
BARS = 4
BEATS = 4*BARS
CHORDS = ((48, (64, 67, 71, 74)), (45, (61, 67, 71, 76)),
          (50, (60, 64, 65, 69)), (43, (59, 65, 69, 76)))
MELODY = ((.50, 76), (1.38, 74), (2.27, 71), (3.13, 67),
          (4.50, 69), (5.46, 73), (6.35, 76), (7.32, 71),
          (8.47, 72), (9.38, 74), (10.25, 77), (11.13, 76),
          (12.51, 74), (13.59, 71), (14.40, 69), (15.22, 67))


def menu_loop(sr=48000):
    """One seamless cycle of the menu bed, stereo float32."""
    n = round(sr*BEAT*BEATS)
    beat = n/(sr*BEATS)
    cue = _Cue(3*n, sr)
    for lap in (0., BEATS, 2*BEATS):
        for bar, (root, notes) in enumerate(CHORDS):
            base = lap+4*bar
            for offset, gain in ((.0,.043), (.78,.068), (1.70,.044), (2.52,.058), (3.35,.036)):
                at = (base+offset)*beat
                cue.note(at, 91, .086, gain, "wood", pan=.30, target=85)
            for offset, gain in ((.0,.095), (1.81,.062), (2.60,.081)):
                cue.note((base+offset)*beat, root + (7 if offset==1.81 else 0),
                         beat*.83, gain, "wood", pan=-.08)
                cue.note((base+offset)*beat, 32, .14, gain*.42, "thud", target=27)
            for offset, gain, length in ((.46,.044,.95), (1.39,.031,.75), (2.26,.039,.85), (3.37,.040,.95)):
                for i,pitch in enumerate(notes):
                    cue.note((base+offset+.027*i)*beat, pitch, length*beat, gain, "wood",
                             pan=(-.46,-.15,.14,.38)[i])
            for i,pitch in enumerate(notes[1:]):
                cue.note((base+.48)*beat, pitch, 3.72*beat, .018, "strings", pan=(-.28,0.,.30)[i])
        for i,(offset,pitch) in enumerate(MELODY):
            at = (lap+offset)*beat
            cue.note(at,pitch,.47,.103 if i%4==0 else .076,"wood",pan=-.20)
            cue.note(at,pitch,.31,.032,"bell",pan=.14)
            cue.note(at+.23,pitch,.34,.015,"wood",pan=.42)
    return cue.audio["music"][n:2*n].copy()


def _read_loop(loop, phase):
    lower = np.floor(phase).astype(np.int64)
    frac = (phase-lower)[:,None]
    return loop[lower%len(loop)]*(1-frac)+loop[(lower+1)%len(loop)]*frac


def _tape(loop, offset, n, sr):
    t = np.arange(n)/sr
    u = t / max(n/sr, 1/sr)
    rate = .31+.69*np.exp(-3.5*u)
    wow = 1.-np.exp(-5.4*u)
    rate *= 1.+wow*(.051*np.sin(math.tau*1.41*t)+.021*np.sin(math.tau*5.18*t))
    phase = offset+np.concatenate(([0.], np.cumsum(rate[:-1])))
    dry = _read_loop(loop, phase)
    # Summing weighted taps takes the edge off the increasingly unstable tape.
    smooth = (.44*dry + .20*(_read_loop(loop,phase+6.)+_read_loop(loop,phase-6.))
              + .08*(_read_loop(loop,phase+15.)+_read_loop(loop,phase-15.)))
    blend = np.clip(wow*.92,0.,1.)[:,None]
    return (dry*(1.-blend) + smooth*blend)*(1.-.22*u[:,None])


def _choice(n, sr):
    cue = _Cue(n,sr)
    dur = n/sr
    for frac,pitch,pan in ((.02,67,-.26),(.14,71,.26),(.29,74,-.17),(.50,76,.20),(.77,71,-.17)):
        at = frac*dur
        cue.note(at, pitch, min(.69,dur-at), .119,"bell",pan=pan,stem="stings")
        cue.note(at+.04,pitch-12,min(.49,dur-at),.046,"wood",pan=-pan,stem="stings")
    for i,pitch in enumerate((48, 64, 67, 71, 74)):
        cue.note(.52*dur,pitch,dur*.48,.030,"choir",pan=(i-2)*.15,stem="stings")
    result = cue.audio["stings"]
    _fade(result,sr,.016,.112)
    return result


def score(cues=DEFAULT_CUES, dur=DUR, sr=48000):
    """Return music/stings stems. Accepts (name, start, end) or name -> (start,end)."""
    if not isinstance(sr,(int,np.integer)) or sr<8000 or not math.isfinite(dur) or dur<=0:
        raise ValueError("Expected a sample rate >=8000 and a positive duration")
    source = ((name,*span) for name,span in cues.items()) if hasattr(cues,"items") else cues
    rows = []
    n = round(dur*sr)
    for name,a,b in source:
        if name not in ("menu","tape_slow","choice") or not 0<=a<b<=dur+1e-8:
            raise ValueError(f"Invalid Hold Still cue {(name,a,b)!r}")
        start,end = round(a*sr), min(n,round(b*sr))
        if end>start:
            rows.append((start,end,name))
    rows.sort()
    result = {key:np.zeros((n,2),np.float32) for key in ("music","stings")}
    loop = menu_loop(sr)
    prior = (None, None, 0)
    for i,(a,b,name) in enumerate(rows):
        count = b-a
        if name == "choice":
            result["stings"][a:b] += _choice(count,sr)
        elif name == "menu":
            clip = loop[np.arange(count)%len(loop)].copy()
            joined = i+1 < len(rows) and rows[i+1][0] == b and rows[i+1][2] == "tape_slow"
            _fade(clip,sr,.018,0. if joined else .083)
            result["music"][a:b] += clip
        else:
            joined = prior[:2] == ("menu",a)
            offset = prior[2] if joined else 0
            clip = _tape(loop,offset,count,sr)
            _fade(clip,sr,0. if joined else .018,.093)
            result["music"][a:b] += clip
        prior = (name,b,count)
    peak = float(np.max(np.abs(result["music"]+result["stings"]),initial=0.))
    for stem in result.values():
        _fade(stem,sr,.006,.012)
        stem *= min(1.,PEAK/max(peak,1e-9))
    return result


def write_previews(path, sr=48000):
    path = Path(path)
    path.mkdir(parents=True,exist_ok=True)
    result=score(sr=sr)
    for name,signal in result.items():
        _wav(path/f"{name}.wav",signal,sr)
    for name,a,b in DEFAULT_CUES:
        stem = result["stings" if name=="choice" else "music"]
        clip = stem[round(a*sr):round(b*sr)].copy()
        _fade(clip,sr,.009,.014)
        _wav(path/f"{name}.wav",clip,sr)
    _wav(path/"menu_loop.wav",menu_loop(sr),sr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    write_previews(parser.parse_args().output)

