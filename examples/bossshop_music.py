"""Ten Potions score. Cue times are build seconds, default 42 s at 1.2x."""
import argparse
import math
from pathlib import Path

import numpy as np
from examples.lostfound_music import _Cue, _fade, _wav
from . import bossshop_sfx as foley

SPEED=1.2
DUR=42.
PEAK=10**(-6/20)
STEMS=("music","stings")
FINAL_CUES=(("shop",0,8),("empty_throne",8,11),("boss",11,14.6),
            ("you_died",14.6,15.49),("shop",17,21),("whisper",21,25),
            ("montage",26.5,31),("record_stop",31.2,31.64),("outro",33,35))
DEFAULT_CUES=tuple((name,round(a*SPEED,6),round(b*SPEED,6)) for name,a,b in FINAL_CUES)
MOTIF=(69,72,71,67,64,67,66,62,60,64,67,69,71,67,65,64)
BASS=(45,45,43,43,48,48,40,40)


class _ShopCue(_Cue):
    """Reed and organ stops local to this original score."""
    def reed(self, at, midi, duration, amp, *, pan=0., organ=False):
        start=round(at*self.sr)
        out=self.audio["music"]
        n=min(round(duration*self.sr),len(out)-start)
        if n<4 or start<0:
            return
        t=np.arange(n)/self.sr
        freq=440*2**((midi-69)/12)
        phase=2*math.pi*freq*t
        partials=(((.5,.20),(1,.76),(2,.33),(3,.146),(4,.11),(6,.043)) if organ
                  else ((1,.68),(2,.19),(3,.17),(4,.074),(5,.055)))
        wave=np.zeros(n)
        for harmonic,gain in partials:
            if freq*harmonic<.44*self.sr:
                wave+=gain*np.sin(harmonic*phase)
        if not organ:
            wave+=.138*np.sin(phase*1.004)+.092*np.sin(phase*.995)
        wave*=1+.085*np.sin(2*math.pi*5.2*t)
        _fade(wave,self.sr,.028,.046)
        out[start:start+n]+=wave[:,None]*amp*np.sqrt(np.array((1-pan,1+pan))/2)


def _shop(c, duration, *, phase=0):
    beat=.30
    for ix in range(math.ceil(duration/beat)):
        i=ix+phase
        at=ix*beat
        p=MOTIF[i%len(MOTIF)]
        c.note(at,p,.225,.106,"wood",pan=.20)
        if i%2==0:
            c.note(at,BASS[(i//2)%8],.31,.105,"wood",pan=-.24)
            c.reed(at+.019,p-12,.42,.063,pan=-.22)
        else:
            c.reed(at,p,.211,.087,pan=.16)
            c.note(at+.033,p+12,.18,.025,"bell",pan=.28)


def _montage(c,duration):
    lengths=np.geomspace(1.,.59,7)
    lengths*=duration/lengths.sum()
    at=0.
    for ix,length in enumerate(lengths):
        div=length/4
        gain=.76+ix*.062
        for j,p in enumerate(MOTIF[:4]):
            c.note(at+j*div,p,.90*div,.119*gain,"wood",pan=.21)
            c.reed(at+j*div,p-12,div*.92,.085*gain,pan=-.16)
        c.note(at,45,.41*length,.085*gain,"thud",target=33)
        c.note(at+length*.79,78,.17,.039*gain,"bell",pan=.24)
        at+=length


def _render(name,n,sr):
    c=_ShopCue(n,sr)
    d=n/sr
    if name=="shop":
        _shop(c,d)
    elif name=="outro":
        _shop(c,d,phase=8)
    elif name=="empty_throne":
        c.reed(0,38,d,.097,organ=True)
        c.reed(.05,50,d*.79,.058,organ=True,pan=-.29)
        c.reed(d*.34,56,d*.66,.045,organ=True,pan=.27)
        c.reed(d*.74,51,d*.26,.077,organ=True,pan=.12)
        c.note(d*.83,71,.32,.035,"bell")
    elif name=="boss":
        beat=.54
        for ix in range(math.ceil(d/beat)):
            at=ix*beat
            p=(38,38,41,40,38,44,43,38,37)[ix%9]
            c.reed(at,p,beat*.97,.118,organ=True)
            c.reed(at,p+19,beat*.87,.057,organ=True,pan=.26)
            c.reed(at,p+25,beat*.82,.047,organ=True,pan=-.29)
            c.note(at,38,.32,.181,"thud",target=27)
            c.note(at+beat*.67,44,.11,.064,"thud",target=29)
    elif name=="whisper":
        c.reed(.02,53,d*.6,.021,pan=-.22)
        c.note(d*.72,69,.47,.028,"wood",pan=.18)
    elif name in ("you_died","record_stop"):
        x=foley.one_shot(name)
        if sr!=foley.SR:
            x=np.interp(np.arange(round(len(x)*sr/foley.SR))*foley.SR/sr,np.arange(len(x)),x)
        count=min(len(x),n)
        c.audio["stings"][:count]=x[:count,None]*.78
    elif name=="montage":
        _montage(c,d)
    else:
        raise ValueError(f"Unknown Ten Potions cue {name!r}")
    for x in c.audio.values():
        _fade(x,sr,.010,.035)
    return c.audio


def score(cues=DEFAULT_CUES,dur=DUR,sr=48000):
    """Float32 stereo music/stings. Pass (name,start,end), with repeats allowed."""
    if not isinstance(sr,(int,np.integer)) or sr<8000 or not math.isfinite(dur) or dur<=0:
        raise ValueError("Expected a sample rate >=8000 and positive duration")
    rows=((name,*span) for name,span in cues.items()) if hasattr(cues,"items") else cues
    n=round(sr*dur)
    result={key:np.zeros((n,2),np.float32) for key in STEMS}
    for name,start,end in rows:
        if not 0<=start<end<=dur+1e-8:
            raise ValueError(f"Invalid score cue {(name,start,end)!r}")
        a,b=round(start*sr),min(n,round(end*sr))
        if b>a:
            for stem,clip in _render(name,b-a,sr).items():
                result[stem][a:b]+=clip
    peak=float(np.abs(result["music"]+result["stings"]).max(initial=0.))
    gain=min(1.,PEAK/max(peak,1e-12))
    for x in result.values():
        _fade(x,sr,.006,.012)
        x*=gain
    return result


def write_previews(output,sr=48000):
    path=Path(output)
    path.mkdir(parents=True,exist_ok=True)
    for name,x in score(sr=sr).items():
        _wav(path/(name+".wav"),x,sr)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    write_previews(parser.parse_args().output)
