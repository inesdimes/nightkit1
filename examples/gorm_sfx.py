"""Original one-shot foley for Not Past the Line. Place on picture anchors."""
import argparse
from pathlib import Path

import numpy as np

from examples.villageloot_sfx import Cue, _finish, _noise, _time, _voice, _wav
from nightkit import audio, sfx

SR = sfx.SR
SPEED = 1.2
FINAL_DURATION = 35.
STEMS = ("foley","gags")


def _step(mama=False,seed=12):
    d=.63 if mama else .38
    t=_time(d)
    mid=(.29 if mama else .36)*np.sin(2*np.pi*(167*t+3.9*(1-np.exp(-t*26))))*np.exp(-t*20)
    dirt=_noise(t,135 if mama else 195,1700,seed+11)*np.exp(-t*20)
    sub=sfx.impact(d,81 if mama else 126,40 if mama else 64,seed=seed,body=.88)
    return .68*sub+mid+.37*dirt


def _skid():
    t=_time(.52)
    scrape=sfx.sweep_noise(.52,1980,510,.87,44)
    bump=.18*np.sin(2*np.pi*133*t)*np.exp(-t*26)
    return (.63*scrape+bump)*np.exp(-t*4.9)


def _bonk():
    t=_time(.32)
    thud=sfx.impact(.32,155,71,body=.57,seed=57)
    ring=(np.sin(2*np.pi*913*t)+.39*np.sin(2*np.pi*1746*t))*np.exp(-t*17)
    return .69*thud+.39*ring


def _sword():
    t=_time(.49)
    metal=(np.sin(2*np.pi*1346*t)+.43*np.sin(2*np.pi*2219*t)+.28*np.sin(2*np.pi*3157*t))*np.exp(-t*11)
    turf=_noise(t,210,1850,61)*np.exp(-t*28)
    i=round(.073*SR)
    foam=np.exp(-t[:len(t)-i]*41)
    metal[i:]+=.30*np.sin(2*np.pi*1734*t[:len(t)-i])*foam*np.minimum(1.,t[:len(t)-i]/.004)
    return .68*metal+.37*turf


def _shield():
    t=_time(.43)
    wood=sfx.impact(.43,153,64,seed=22,body=.61)
    rim=(np.sin(2*np.pi*614*t)+.55*np.sin(2*np.pi*1260*t))*np.exp(-t*24)
    return .69*wood+.31*rim


def _slurp():
    t=_time(.46)
    bubble=sfx.sweep_noise(.46,290,1770,.88,43)
    wet=_noise(t,360,2800,76)
    wobble=.55+.26*np.sin(2*np.pi*19*t)+.18*np.sin(2*np.pi*32*t)
    gulp=np.exp(-((t-.344)/.052)**2)*np.sin(2*np.pi*(143*t-34*t*t))
    return (.80*bubble+.32*wet)*np.sin(np.pi*t/.46)**1.85*wobble+.37*gulp


def _kiss():
    t=_time(.29)
    bend=171+51*np.exp(-((t-.12)/.067)**2)-190*t
    voiced=_voice(t,bend,((560,235,.82),(1130,261,.81),(2230,400,.32)))
    env=np.exp(-((t-.102)/.059)**2)
    pop=_noise(t,500,3400,74)*np.exp(-((t-.174)/.017)**2)
    return .64*voiced*env+.35*pop


def _twinkle():
    t=_time(.35)
    out=np.sin(2*np.pi*1492*t)*np.exp(-t*13)
    i=round(.074*SR)
    tt=t[:len(t)-i]
    out[i:]+=.48*np.sin(2*np.pi*2257*tt)*np.exp(-tt*21)*np.minimum(1.,tt/.004)
    return out


def _fabric_grab():
    t=_time(.27)
    cloth=sfx.sweep_noise(.27,2300,680,.88,97)*np.sin(np.pi*t/.27)**2
    tg=np.exp(-((t-.074)/.026)**2)
    return cloth+.28*np.sin(2*np.pi*325*t)*tg


def _thump():
    t=_time(.56)
    body=sfx.impact(.56,143,60,seed=74)
    grass=_noise(t,110,1580,89)*np.exp(-t*21)
    follow=np.sin(2*np.pi*138*t)*np.exp(-((t-.14)/.043)**2)
    return .78*body+.24*grass+.18*follow


def _door():
    t=_time(.56)
    pitch=300+101*np.sin(2*np.pi*4.8*t)+74*np.sin(2*np.pi*12*t)
    phase=2*np.pi*np.cumsum(pitch)/SR
    creak=(np.sin(phase)+.31*np.sin(2*phase))*np.exp(-((t-.185)/.13)**2)
    tap=sfx.impact(.15,110,90,seed=50,body=.37)
    i=round(.370*SR)
    n=min(len(t)-i,len(tap))
    creak[i:i+n]+=.32*tap[:n]
    return creak


def _taunt():
    t=_time(.31)
    hz=224+39*np.sin(2*np.pi*4.2*t)+15*np.sin(2*np.pi*23*t)-41*t
    voice=_voice(t,hz,((880,370,.86),(1600,330,.78),(2680,500,.26)))
    raspberry=_noise(t,240,3050,44)*(.4+.6*np.sin(2*np.pi*25*t)**2)
    return (.61*voice+.44*raspberry)*np.sin(np.pi*t/.31)**1.4


def _flutter():
    t=_time(.62)
    wind=_noise(t,650,4200,1)
    pulses=sum(np.exp(-((t-d)/.034)**2) for d in (.062,.141,.202,.303,.396,.463))
    return wind*pulses*np.exp(-t*2.7)


SOUNDS = {
    "gorm_step_a": ("foley",lambda:_step(False,23)),
    "gorm_step_b": ("foley",lambda:_step(False,31)),
    "mama_step": ("foley",lambda:_step(True,32)),
    "skid_dust": ("foley",_skid),
    "nose_bonk": ("gags",_bonk),
    "sword_grass": ("foley",_sword),
    "shield_thud": ("foley",_shield),
    "slurp": ("gags",_slurp),
    "kiss_mwah": ("gags",_kiss),
    "kiss_sparkle": ("gags",_twinkle),
    "collar_grab": ("foley",_fabric_grab),
    "toss_whoosh": ("foley",lambda:sfx.whoosh(.65,470,3330,seed=60)),
    "body_thump": ("foley",_thump),
    "return_sword_clank": ("foley",lambda:_sword()*.72),
    "return_shield_clank": ("foley",lambda:_shield()*.69),
    "cave_door": ("foley",_door),
    "taunt_raspberry": ("gags",_taunt),
    "birds_flutter": ("foley",_flutter),
}
FINAL_CUES=(
    Cue("gorm_step_a",.18,.23,.19),Cue("gorm_step_b",.82,.22,-.16),
    Cue("gorm_step_a",1.46,.24,.16),Cue("gorm_step_b",2.12,.26,-.12),
    Cue("gorm_step_a",2.83,.25,.13),Cue("gorm_step_b",3.50,.28,-.09),
    Cue("skid_dust",4.09,.27,.10),Cue("slurp",9.30,.34,-.09),
    Cue("taunt_raspberry",11.84,.31,.17),Cue("gorm_step_a",12.99,.25,-.18),
    Cue("gorm_step_b",13.37,.27,.14),Cue("skid_dust",13.68,.37,-.10),
    Cue("nose_bonk",13.90,.47,.04),Cue("mama_step",16.22,.38,-.18),
    Cue("birds_flutter",16.24,.21,-.16),Cue("mama_step",16.63,.42,.13),
    Cue("sword_grass",16.90,.35,.14),Cue("shield_thud",17.30,.42,.18),
    Cue("kiss_mwah",20.60,.31,.02),Cue("kiss_sparkle",20.65,.21,.11),
    Cue("collar_grab",26.25,.31,.10),Cue("toss_whoosh",28.82,.36,-.02),
    Cue("body_thump",30.35,.44,.13),Cue("return_sword_clank",30.72,.33,.11),
    Cue("return_shield_clank",31.02,.33,-.12),Cue("cave_door",33.12,.22,-.21),
    Cue("gorm_step_b",32.43,.22,.12),Cue("gorm_step_a",33.02,.24,-.13),
    Cue("gorm_step_b",33.72,.24,.15),Cue("gorm_step_a",34.44,.24,-.13),
)
DEFAULT_CUES=tuple(Cue(x.sound,round(x.time*SPEED,6),x.gain,x.pan) for x in FINAL_CUES)


def one_shot(name):
    """PCM-ready deterministic mono float32 data at 48 kHz."""
    x=_finish(SOUNDS[name][1](),peak=.72)
    if name.startswith("return_"):
        x=x*.84
    return x


def mix(cues=DEFAULT_CUES,duration=FINAL_DURATION*SPEED):
    """Named Cue rows in build seconds. Returns separate stereo foley and gag stems."""
    if not np.isfinite(duration) or duration<=0:
        raise ValueError("duration must be positive and finite")
    buses={name:audio.Sound(duration,SR,loop=False) for name in STEMS}
    cached={}
    for cue in cues:
        if cue.sound not in SOUNDS or not (0<=cue.time<duration and 0<=cue.gain<=1 and -1<=cue.pan<=1):
            raise ValueError(f"Invalid Gorm cue {cue!r}")
        if cue.sound not in cached:
            cached[cue.sound]=one_shot(cue.sound)
        buses[SOUNDS[cue.sound][0]].place(cached[cue.sound],cue.time,v=cue.gain,pan=cue.pan)
    result={}
    for name,b in buses.items():
        x=np.stack((b.L,b.R),axis=1).astype(np.float32)
        n=min(len(x),round(.02*SR))
        if n:
            x[-n:]*=np.linspace(1,0,n+1)[1:,None]
        result[name]=x
    return result


def write_previews(path):
    path=Path(path)
    folder=path/"one_shots"
    folder.mkdir(exist_ok=True,parents=True)
    for key in SOUNDS:
        _wav(folder/(key+".wav"),one_shot(key))
    for key,x in mix().items():
        _wav(path/(key+"_build.wav"),x)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    write_previews(parser.parse_args().output)
