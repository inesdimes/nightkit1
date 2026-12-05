"""Ten Potions foley, in build seconds. Original procedural effects."""
import argparse
from functools import lru_cache
from pathlib import Path
import wave

import numpy as np
from examples.lostfound_music import _fade
from examples.villageloot_sfx import Cue, _noise, _time, _voice
from nightkit import sfx

SR=sfx.SR
SPEED=1.2
DUR=42.
PEAK=10**(-6/20)


def _modal(duration, partials):
    t=_time(duration)
    return sum(gain*np.sin(2*np.pi*freq*t)*np.exp(-decay*t) for freq,gain,decay in partials)


def _bell():
    return _modal(.67,((935,.60,6),(1750,.38,8),(2910,.25,12),(4592,.13,18)))


def _coin(seed=73):
    tone=_modal(.31,((992,.53,26),(1656,.35,19),(3241,.26,44),(4921,.11,62)))
    t=_time(.31)
    return tone+.20*_noise(t,2000,8500,seed)*np.exp(-65*t)


def _pour():
    t=_time(.86)
    out=.30*sfx.impact(.86,102,56,seed=50,body=.68)
    rng=np.random.default_rng(952)
    for i in range(17):
        at=round((.026*i+rng.uniform(0,.036))*SR)
        ping=_coin(73+i)
        _fade(ping,SR,.004,.018)
        out[at:at+len(ping)]+=ping*rng.uniform(.19,.44)
    return out


def _gulp():
    t=_time(.50)
    pitch=194-158*t+47*np.exp(-((t-.16)/.066)**2)
    wet=_voice(t,pitch,((520,226,.75),(1260,320,.72),(2360,490,.25)))
    return (wet+.31*_noise(t,312,2840,91))*(.66*np.exp(-((t-.13)/.066)**2)+.79*np.exp(-((t-.31)/.057)**2))


def _jar():
    t=_time(.67)
    out=.61*_noise(t,1850,10900,74)*np.exp(-53*t)+.39*sfx.impact(.67,325,131,seed=56)
    for i,at in enumerate((.021,.052,.074,.113,.164,.217,.275,.387)):
        ring=_modal(.16,((2200+i*133,.48,28),(3426+i*79,.22,43),(5934-i*149,.18,60)))
        _fade(ring,SR,.004,.018)
        j=round(at*SR)
        out[j:j+len(ring)]+=ring*(1-i*.105)
    return out


def _door():
    t=_time(1.04)
    pitch=138+61*np.sin(2*np.pi*3.1*t)+29*np.sin(2*np.pi*11.6*t)
    phase=2*np.pi*np.cumsum(pitch)/SR
    groan=np.sin(phase)+.26*np.sin(phase*2.02)+.12*np.sin(phase*4.01)
    env=np.exp(-((t-.38)/.266)**2)
    return .67*groan*env+.23*_noise(t,160,1900,114)*env+.25*sfx.impact(1.04,142,77,seed=8)


def _roar():
    t=_time(.92)
    pitch=111+155*np.sin(np.pi*t/.92)**2-39*t
    voice=_voice(t,pitch,((460,200,.9),(950,310,.65),(1850,525,.51)))
    return (.68*voice+.34*_noise(t,130,3150,93))*np.sin(np.pi*t/.92)**1.85*(.79+.21*np.cos(t*2*np.pi*24))


def _claw():
    t=_time(.29)
    toe=_modal(.29,((1007,.39,44),(1850,.18,54),(352,.22,24)))
    return .67*sfx.impact(.29,154,67,seed=91)+.48*_noise(t,245,3360,22)*np.exp(-27*t)+.34*toe


def _pant():
    t=_time(.71)
    return (.49*_noise(t,320,1700,78)*np.exp(-((t-.187)/.105)**2)
            +.77*_noise(t,565,2390,123)*np.exp(-((t-.465)/.135)**2))


def _record_stop():
    t=_time(.46)
    phase=2*np.pi*(465*t+430*(1-np.exp(-t*7.4))/7.4-430*t)
    return (.54*(np.sin(phase)+.27*np.sin(phase*2.001))*np.exp(-9*t)
            +.32*sfx.sweep_noise(.46,3300,260,.86,313)*np.exp(-6.5*t))


SOUNDS={
    "shop_bell":_bell,"coin_clink":_coin,"coin_pour":_pour,"potion_gulp":_gulp,
    "heal_fwoosh":lambda:sfx.heal(.88,seed=73),
    "tail_swish":lambda:sfx.whoosh(.43,460,2800,seed=73),"jar_smash":_jar,"door_creak":_door,
    "throne_land":lambda:sfx.impact(.59,144,43,seed=179,body=.95)
                        +.25*_modal(.59,((251,.56,17),(382,.34,22))),
    "mustache_rip":lambda:sfx.sweep_noise(.28,1360,4350,.93,32)*np.sin(np.pi*_time(.28)/.28)**2,
    "roar":_roar,
    "tail_wham":lambda:sfx.impact(.65,191,42,seed=193,body=.94)+.30*sfx.whoosh(.65,2730,190,seed=63),
    "you_died":lambda:_modal(.88,((392,.62,3.6),(604,.38,4.4),(807,.23,7.4),(1520,.11,9.))),
    "respawn_chime":lambda:sfx.level_up(.92,seed=120),"claw_step":_claw,
    "counter_slide":lambda:sfx.sweep_noise(.63,2300,365,.78,57)*np.sin(np.pi*_time(.63)/.63)**2
                           +.31*sfx.impact(.63,122,66,seed=86),
    "pant":_pant,"record_stop":_record_stop,
}
FINAL_CUES=(
    Cue("shop_bell",2.72,.66),Cue("coin_clink",4.43,.68),Cue("potion_gulp",4.44,.53),
    Cue("heal_fwoosh",4.61,.53),Cue("tail_swish",4.86,.29,.24),Cue("jar_smash",5.11,.64,.22),
    Cue("coin_pour",5.49,.56),Cue("door_creak",8.10,.69),Cue("throne_land",11.18,.64),
    Cue("pant",11.21,.45),Cue("mustache_rip",13.77,.66),Cue("roar",14.03,.69),
    Cue("tail_swish",14.26,.51),Cue("tail_wham",14.52,.78),Cue("you_died",14.60,.60),
    Cue("claw_step",15.66,.45,-.23),Cue("claw_step",15.90,.51,-.07),Cue("claw_step",16.12,.55,.08),
    Cue("claw_step",16.36,.54,.21),Cue("pant",15.86,.32),Cue("counter_slide",16.53,.52,.19),
    Cue("respawn_chime",17.,.58,-.21),Cue("pant",17.16,.33),Cue("coin_clink",19.44,.42),
    Cue("potion_gulp",19.49,.42),Cue("heal_fwoosh",19.55,.37),Cue("coin_pour",30.66,.45),
    Cue("record_stop",31.20,.65),Cue("tail_swish",34.43,.19,.22),
)
DEFAULT_CUES=tuple(Cue(c.sound,round(c.time*SPEED,6),c.gain,c.pan) for c in FINAL_CUES)


@lru_cache(maxsize=len(SOUNDS))
def _cached(name):
    wave=np.asarray(SOUNDS[name](),dtype=np.float64).copy()
    _fade(wave,SR,.006,.028)
    wave*=PEAK/max(1e-12,float(np.abs(wave).max(initial=0)))
    return wave.astype(np.float32)


def one_shot(name):
    """Independent float32 mono event at 48 kHz."""
    return _cached(name).copy()


def tail_swish_loop(duration=1.2, *, rate=2.):
    """Phase-continuous swish texture. Fade once at the outer edit points."""
    if duration<=.02 or rate<=0:
        raise ValueError("Expected positive loop duration and rate")
    n=round(duration*SR)
    cycle=2*np.pi*np.arange(n)/n
    rng=np.random.default_rng(531)
    bands=np.arange(max(1,int(290*duration)),int(2700*duration))
    harmonics=rng.choice(bands,size=min(96,len(bands)),replace=False)
    wave=sum(np.sin(h*cycle+phase) for h,phase in
             zip(harmonics,rng.uniform(0,2*np.pi,len(harmonics))))
    wave*=.19+.81*np.sin(cycle*max(1,round(duration*rate))/2)**4
    wave*=.29/max(1e-12,float(np.abs(wave).max()))
    return wave.astype(np.float32)


def mix(cues=DEFAULT_CUES,dur=DUR,*,include_stings=False):
    """Stereo SFX. The score owns death/record-stop by default."""
    out=np.zeros((round(dur*SR),2),np.float32)
    for cue in cues:
        if not 0<=cue.time<dur or not -1<=cue.pan<=1:
            raise ValueError(f"Invalid SFX cue {cue!r}")
        if cue.sound in ("you_died","record_stop") and not include_stings:
            continue
        wave=one_shot(cue.sound)
        a=round(cue.time*SR)
        n=min(len(wave),len(out)-a)
        if n<=0:
            continue
        if n<len(wave):
            _fade(wave[:n],SR,0,.018)
        stereo=cue.gain*np.sqrt(np.array((1-cue.pan,1+cue.pan))/2)
        out[a:a+n]+=wave[:n,None]*stereo
    peak=float(np.abs(out).max(initial=0))
    if peak>PEAK:
        out*=PEAK/peak
    return out


def _write(path,x):
    with wave.open(str(path),"wb") as file:
        file.setnchannels(1 if x.ndim==1 else x.shape[1])
        file.setsampwidth(2)
        file.setframerate(SR)
        file.writeframes(np.rint(x*32767).astype("<i2").tobytes())


def write_previews(output):
    path=Path(output)
    path.mkdir(parents=True,exist_ok=True)
    for name in SOUNDS:
        _write(path/(name+".wav"),one_shot(name))
    _write(path/"tail_swish_loop.wav",tail_swish_loop())
    _write(path/"foley_build.wav",mix())


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    write_previews(parser.parse_args().output)
