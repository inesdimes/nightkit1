"""Original Marcel underscore. The score API takes build seconds."""
import argparse
import math
from pathlib import Path

import numpy as np

from examples.lostfound_music import _Cue, _fade, _wav

SPEED = 1.2
FINAL_DURATION = 37.
DUR = FINAL_DURATION*SPEED
FINAL_CUES = (("meadow",0.,7.),("behind_wall",7.,12.),("gap",12.,16.),
              ("jump",16.,19.5),("glitch",19.5,22.5),("box",22.5,26.5),
              ("exhausted",26.5,30.),("choice",34.,37.))
DEFAULT_CUES = tuple((name,round(a*SPEED,6),round(b*SPEED,6)) for name,a,b in FINAL_CUES)
PEAK = 10**(-6/20)
MEADOW_BEAT = .62
HARMONY = ((43,(55,59,62)),(50,(57,60,66)),(40,(55,59,64)),(48,(55,60,64)))
TUNE = ((.25,67),(.74,71),(1.25,74),(2.0,76),(2.65,74),(3.37,71),
        (4.19,69),(4.88,66),(5.45,69),(6.14,72),(6.72,71),(7.42,69),
        (8.20,67),(8.70,71),(9.34,76),(9.90,79),(10.55,76),(11.39,71),
        (12.20,72),(12.80,76),(13.34,74),(13.98,72),(14.81,69),(15.49,66))
PIANO = {
    "gap": (.585,(67,70,71,74,72,69,67,64),.104),
    "jump": (.521,(74,78,81,78,76,79,83,79),.113),
    "glitch": (.453,(70,73,71,76,70,75,72,78),.112),
    "box": (.390,(71,74,77,80,77,74,71,67),.117),
    "exhausted": (.658,(71,69,67,64,62,59,57,55),.081),
}


def meadow_loop(sr=48000):
    """One wrap-safe stereo meadow loop, with no truncation of backing tails."""
    n=round(sr*MEADOW_BEAT*16)
    beat=n/(16*sr)
    cue=_Cue(n*3,sr)
    for lap in (0,16,32):
        for j,(root,chord) in enumerate(HARMONY):
            at=(lap+4*j)*beat
            for i,offset in enumerate((0.,1.56,2.9)):
                cue.note(at+offset*beat,root+(7 if i==1 else 0),beat*.88,.117,"wood",pan=-.14)
            for offset in (.52,1.42,2.32,3.53):
                for i,note in enumerate(chord):
                    cue.note(at+(offset+.023*i)*beat,note,.42,.051,"wood",pan=.25*(i-1))
            cue.note(at+beat*.81,root+19,beat*3.48,.019,"strings",pan=.19)
        for i,(offset,note) in enumerate(TUNE):
            level=.108*(1. if i%6 in (0,3) else .83)
            cue.note((lap+offset)*beat,note,beat*(.80 if i%6==3 else .60),
                     level,"whistle",pan=-.23,tremolo=4.3)
            cue.note((lap+offset+.045)*beat,note+12,beat*.29,level*.17,"bell",pan=.19)
    return cue.audio["music"][n:2*n].copy()


def _filtered(loop,start,count,sr):
    cutoff=405.
    length=round(sr*.019)
    x=loop[(np.arange(-length,count)+start)%len(loop)]
    pole=math.exp(-math.tau*cutoff/sr)
    kernel=pole**np.arange(length+1)
    kernel/=kernel.sum()
    result=np.column_stack([np.convolve(x[:,i],kernel,mode="valid") for i in range(2)])
    t=np.arange(count)/sr
    blend=(1.-np.exp(-t/.31))[:,None]
    return x[length:]*(1.-blend)+result*blend*.79


def _rag(name,n,sr):
    beat,motif,gain = PIANO[name]
    cue=_Cue(n,sr)
    duration=n/sr
    chords=((55,59,62),(53,57,60),(55,60,64),(54,57,62))
    for i in range(math.ceil(duration/beat)):
        at=i*beat
        cue.note(at,(43,50,41,48,43,47,50,38)[i%8],beat*.80,gain*.83,"wood",pan=-.21)
        for k,note in enumerate(chords[(i//2)%len(chords)]):
            cue.note(at+beat*.53+k*.015,note,beat*.53,gain*.49,"wood",pan=.12*(k-1))
        for j in range(2):
            pitch=motif[(2*i+j)%len(motif)]
            when=at+j*beat*.56
            cue.note(when,pitch,beat*.82,gain,"wood",pan=.20)
            cue.note(when+.007,pitch+12,beat*.38,gain*.24,"bell",pan=.28)
    return cue.audio["music"]


def _choice(n,sr):
    cue=_Cue(n,sr)
    d=n/sr
    for frac,pitch,pan in ((.00,62,-.29),(.13,67,-.12),(.27,71,.26),
                          (.45,74,.20),(.65,69,-.18),(.81,67,.06)):
        at=frac*d
        cue.note(at,pitch,min(.61,d-at),.115,"bell",pan=pan,stem="stings")
        cue.note(at,pitch-12,min(.49,d-at),.061,"wood",pan=-pan,stem="stings")
    for i,pitch in enumerate((43,55,59,62)):
        cue.note(d*.55,pitch,d*.43,.04,"strings",pan=(i-1.5)*.19,stem="stings")
    return cue.audio["stings"]


def score(cues=DEFAULT_CUES,dur=DUR,sr=48000):
    """Float32 stereo music and stings. Cue rows or a mapping of name to span."""
    if not isinstance(sr,(int,np.integer)) or sr<8000 or not math.isfinite(dur) or dur<=0.:
        raise ValueError("Sample rate must be at least 8000 and duration must be positive")
    source=((name,*span) for name,span in cues.items()) if hasattr(cues,"items") else cues
    n=round(dur*sr)
    rows=[]
    for name,a,b in source:
        if name not in ("meadow","behind_wall","choice",*PIANO) or not 0<=a<b<=dur+1e-8:
            raise ValueError(f"Invalid cue {(name,a,b)!r}")
        i,j=round(a*sr),min(n,round(b*sr))
        if j>i:
            rows.append((i,j,name))
    rows.sort()
    stems={key:np.zeros((n,2),np.float32) for key in ("music","stings")}
    loop=meadow_loop(sr)
    last=(None,None,0)
    for k,(a,b,name) in enumerate(rows):
        attack,release,stem=.023,.093,"music"
        if name=="meadow":
            clip=loop[np.arange(b-a)%len(loop)].copy()
            if k+1<len(rows) and rows[k+1][0]==b and rows[k+1][2]=="behind_wall":
                release=0.
        elif name=="behind_wall":
            joined=last[:2]==("meadow",a)
            attack=0. if joined else attack
            clip=_filtered(loop,last[2] if joined else 0,b-a,sr)
        elif name=="choice":
            stem="stings"
            clip=_choice(b-a,sr)
        else:
            clip=_rag(name,b-a,sr)
        _fade(clip,sr,attack,release)
        stems[stem][a:b] += clip
        last=(name,b,b-a)
    peak=float(np.max(np.abs(stems["music"]+stems["stings"]),initial=0.))
    for value in stems.values():
        _fade(value,sr,.008,.012)
        value *= min(1.,PEAK/max(peak,1e-10))
    return stems


def write_previews(folder,sr=48000):
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    stems=score(sr=sr)
    for name,data in stems.items():
        _wav(folder/f"{name}.wav",data,sr)
    for name,a,b in DEFAULT_CUES:
        clip=stems["stings" if name=="choice" else "music"][round(a*sr):round(b*sr)].copy()
        _fade(clip,sr,.008,.019)
        _wav(folder/f"{name}.wav",clip,sr)
    _wav(folder/"meadow_loop.wav",meadow_loop(sr),sr)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    write_previews(parser.parse_args().output)

