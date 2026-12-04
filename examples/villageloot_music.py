"""Help Yourself v2 original procedural score. Cue times are build seconds."""
import argparse
import math
from pathlib import Path

import numpy as np

from examples.lostfound_music import _Cue, _fade, _wav

DUR = 45.0
STEMS = ("music", "stings")
PEAK = 10 ** (-6/20)
FINAL_CUES = (("sick_cottage",0.,4.5),("first_cure",4.5,8.),("open_doors",8.,14.5),
              ("second_cure",14.5,17.5),("third_cure",17.5,22.),("doll",22.,25.),
              ("refusal",25.,25.64),("former_heroes",28.,33.),("mirror",33.,37.5))
DEFAULT_CUES = tuple((k,round(a*1.2,6),round(b*1.2,6)) for k,a,b in FINAL_CUES)
MOTIF = (62,65,69,68,64,58,60,64,67,65,61,57)
HEALTHY = (62,66,69,71,69,66,64,67,71,74,73,69)
MARCH = (62,66,72,74,69,67,64,66,71,69,67,64)


def _waltz(c, duration, *, colors, bass, pulse, bright):
    for i in range(math.ceil(duration / pulse)):
        t = i*pulse
        pitch = colors[i%len(colors)]
        c.note(t,pitch,pulse*.83,.110 if i%3==0 else .082,"wood",
               pan=(-.22,.24,.11)[i%3])
        if i%3==0:
            c.note(t+.014,bass[(i//3)%len(bass)],pulse*1.42,.087,"wood",pan=-.21)
        if i%3==2:
            c.note(t+.049,pitch+12,pulse*1.21,bright,"bell",pan=.29)


def _cue(name,n,sr):
    c=_Cue(n,sr)
    d=n/sr
    if name in ("sick_cottage","mirror"):
        # The opening and return use the same motif and beat phase.
        _waltz(c,d,colors=MOTIF,bass=(38,45,46,43),pulse=.45,bright=.037)
        c.chord(.06,(50,57,65),d*.58,.030,"choir")
    elif name == "first_cure":
        _waltz(c,d,colors=HEALTHY,bass=(38,45,43),pulse=.42,bright=.064)
        c.note(.08,86,.63,.064,"bell",pan=.30,stem="stings")
        c.note(.21,90,.49,.051,"bell",pan=.05,stem="stings")
    elif name == "open_doors":
        colors=(65,67,64,67,69,65,62,65,69,70,67,64,65,68,64,62)
        _waltz(c,d,colors=colors,bass=(43,46,38,45),pulse=.46,bright=.057)
        c.chord(d*.46,(46,55,64),d*.47,.026,"strings")
    elif name in ("second_cure","third_cure"):
        _waltz(c,d,colors=HEALTHY[3:] if name=="third_cure" else HEALTHY[1:],
               bass=(43,45,46,50),pulse=.365 if name=="third_cure" else .415,
               bright=.068 if name=="third_cure" else .060)
        if name=="third_cure":
            c.run((74,69,76,67,72),.22,"wood",at=d*.44,amp=.070,length=.22)
        c.note(.0,86 if name=="second_cure" else 88,.51,.064,"bell",pan=-.31,stem="stings")
    elif name == "doll":
        c.run((79,76,73,67,70,64),.46,"bell",amp=.073,length=.55)
        c.chord(.0,(52,55,61),d*.91,.044,"strings",tremolo=5.3)
    elif name == "refusal":
        c.note(.0,38,.36,.212,"thud",target=26,stem="stings")
        c.note(.047,66,.46,.146,"brass",target=53,stem="stings")
    elif name == "former_heroes":
        c.run(MARCH,d/len(MARCH),"brass",amp=.113,length=.374)
        for i, notes in enumerate(((50,57,66),(43,52,64),(45,54,66),(48,55,64))):
            c.chord(d*i/4,notes,d*.223,.059,"strings")
        for i in range(8):
            c.note(i*d/8,37,.184,.099,"thud",target=32)
    for x in c.audio.values():
        _fade(x,sr,.012,.031)
    return c.audio


def score(cues=DEFAULT_CUES,dur=DUR,sr=48000):
    """Named (name,start,end) rows or a name:(start,end) mapping."""
    if not isinstance(sr,(int,np.integer)) or sr<8000 or not math.isfinite(dur) or dur<0:
        raise ValueError("Expected sample rate >= 8000 and a nonnegative duration")
    n=round(sr*dur)
    result={key:np.zeros((n,2),np.float32) for key in STEMS}
    rows=((k,*span) for k,span in cues.items()) if hasattr(cues,"items") else cues
    names={k for k,_,_ in DEFAULT_CUES}
    for k,start,end in rows:
        if k not in names or not 0<=start<end<=dur+1e-8:
            raise ValueError(f"Invalid Help Yourself cue {(k,start,end)!r}")
        first,last=round(start*sr),min(n,round(end*sr))
        if first==last:
            continue
        for key,x in _cue(k,last-first,sr).items():
            result[key][first:last]+=x
    for x in result.values():
        _fade(x,sr,.006,.013)
        peak=float(np.max(np.abs(x),initial=0))
        if peak>PEAK:
            x*=(PEAK-1e-5)/peak
    return result


def write_previews(path,sr=48000):
    path=Path(path)
    cues_dir=path/"cues"
    cues_dir.mkdir(parents=True,exist_ok=True)
    audio=score(sr=sr)
    for name,x in audio.items():
        _wav(path/(name+".wav"),x,sr)
    _wav(path/"score_build_preview.wav",audio["music"]+audio["stings"],sr)
    for i,(name,start,end) in enumerate(DEFAULT_CUES,1):
        x=_cue(name,round(end*sr)-round(start*sr),sr)
        _wav(cues_dir/f"{i:02d}_{name}.wav",x["music"]+x["stings"],sr)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    write_previews(parser.parse_args().output)

