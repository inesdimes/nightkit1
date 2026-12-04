"""Original score for Not Past the Line. Cue times are in build seconds."""
import argparse
import math
from pathlib import Path

import numpy as np

from examples.lostfound_music import _Cue, _fade, _wav

SPEED = 1.2
DUR = 42.
STEMS = ("music", "stings")
PEAK = 10 ** (-6/20)
FINAL_CUES = (
    ("chase",0.,4.10), ("record_stop",4.10,4.49), ("sulk",5.15,8.),
    ("curiosity",8.,11.80), ("taunt",11.80,13.80), ("tension",14.,16.20),
    ("mama",17.90,25.90), ("toss",28.85,30.36), ("reprise",31.80,35.),
)
DEFAULT_CUES = tuple((name,round(start*SPEED,6),round(end*SPEED,6)) for name,start,end in FINAL_CUES)
CHASE = (41,48,43,50,42,48,44,51,43,50,45,52,44,51,43,46)
MAMA = (65,67,70,69,65,62,65,67,72,70,67,65,62,65,69,67)


def _gallop(c, duration, *, beat=.48, reprise=False):
    # Tuba line in the low mids so it is still audible on a phone speaker.
    for i in range(math.ceil(duration/(beat*.5))):
        hit=i*beat*.5
        if i%2==0:
            c.note(hit,34 if i%4 else 32,.21,.152 if i%4 else .205,"thud",target=27)
        c.note(hit+.014,CHASE[(i+(8 if reprise else 0))%len(CHASE)],.23,.126,"brass",pan=-.16)
        if i%2:
            c.note(hit+.031,69+(i%3),.095,.053,"wood",pan=.25)
            c.note(hit+beat*.26,32,.108,.074,"thud",target=27)
    if reprise:
        c.note(duration-.38,57,.34,.10,"wood",pan=.21)


def _render(name,n,sr):
    c=_Cue(n,sr)
    dur=n/sr
    if name in ("chase","reprise"):
        _gallop(c,dur,reprise=name=="reprise")
    elif name=="record_stop":
        c.note(.008,62,.28,.107,"wood",target=40,stem="stings")
        c.note(.023,58,.29,.119,"brass",target=31,tremolo=25,stem="stings")
    elif name=="sulk":
        c.note(.02,49,.402,.126,"brass",target=42,stem="stings")
        c.note(.51,47,.52,.118,"brass",target=36,tremolo=5,stem="stings")
        for i,p in enumerate((47,50,46,44)):
            c.note(.84+.52*i,p,.42,.073,"wood",pan=(.12,-.2)[i%2])
    elif name=="curiosity":
        c.run((67,70,69,63,66,62,58,65,64,62,66,72),.34,"wood",amp=.105,length=.255)
        c.run((50,45,48,43,48),.81,"wood",amp=.075,length=.32)
        c.note(dur*.44,80,.42,.041,"bell",pan=.26)
    elif name=="taunt":
        c.run((78,72,80,74,77,72,79,70,78),.22,"wood",amp=.099,length=.135)
        for i in range(6):
            c.note(i*.39+.106,35,.16,.123,"thud",target=33)
    elif name=="tension":
        c.chord(.04,(43,50,56),dur*.86,.086,"strings",tremolo=5.2)
        c.run((61,62,63,67,69,70,74),dur*.126,"wood",amp=.068,length=.26)
    elif name=="mama":
        for i in range(4):
            at=i*dur/4
            bass=(39,43,40,41)[i]
            c.note(at,bass,.89,.101,"brass",pan=-.24)
            c.chord(at-.03 if i else 0,(bass+12,bass+19,bass+22),dur*.24,.058,"strings")
        for i,p in enumerate(MAMA):
            at=.18+i*(dur-.28)/len(MAMA)
            c.note(at,p,.52,.094,"wood",pan=.20)
            if i%3==1:
                c.note(at+.035,p+12,.57,.043,"bell",pan=.29)
        kiss=2.77*SPEED
        c.note(kiss,88,.54,.090,"bell",pan=.18,stem="stings")
        c.note(kiss+.09,93,.45,.073,"bell",pan=-.14,stem="stings")
    elif name=="toss":
        c.note(.16,49,.61,.106,"whistle",target=72,stem="stings")
        c.note(min(1.15,dur*.75),46,.34,.118,"brass",target=33,stem="stings")
    else:
        raise ValueError(f"Unknown Gorm cue {name!r}")
    for x in c.audio.values():
        _fade(x,sr,.010,.040)
    return c.audio


def score(cues=DEFAULT_CUES,dur=DUR,sr=48000):
    """Named (name,start,end) rows or a name:(start,end) mapping. Float32 stereo."""
    if not isinstance(sr,(int,np.integer)) or sr<8000 or not math.isfinite(dur) or dur<=0:
        raise ValueError("Expected sample rate >= 8000 and a positive duration")
    n=round(sr*dur)
    result={key:np.zeros((n,2),np.float32) for key in STEMS}
    rows=((name,*span) for name,span in cues.items()) if hasattr(cues,"items") else cues
    valid={name for name,_,_ in DEFAULT_CUES}
    for name,start,end in rows:
        if name not in valid or not 0<=start<end<=dur+1e-8:
            raise ValueError(f"Invalid score cue {(name,start,end)!r}")
        first,last=round(start*sr),min(n,round(end*sr))
        if first==last:
            continue
        for stem,x in _render(name,last-first,sr).items():
            result[stem][first:last]+=x
    for x in result.values():
        _fade(x,sr,.006,.012)
        peak=float(np.abs(x).max(initial=0))
        if peak>PEAK:
            x*=PEAK/peak
    return result


def write_previews(path,sr=48000):
    path=Path(path)
    cue_dir=path/"cues"
    cue_dir.mkdir(exist_ok=True,parents=True)
    data=score(sr=sr)
    for name,x in data.items():
        _wav(path/(name+".wav"),x,sr)
    _wav(path/"score_build.wav",data["music"]+data["stings"],sr)
    for i,(name,a,b) in enumerate(DEFAULT_CUES,1):
        x=_render(name,round(b*sr)-round(a*sr),sr)
        _wav(cue_dir/f"{i:02d}_{name}.wav",x["music"]+x["stings"],sr)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    write_previews(parser.parse_args().output)
