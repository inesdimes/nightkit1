"""Original Marcel foley and game UI sounds. Times are in build seconds."""
import argparse
from dataclasses import dataclass
from functools import lru_cache
import math
import wave
from pathlib import Path

import numpy as np

from examples.lostfound_music import _fade
from examples.villageloot_sfx import Cue, _noise, _time, _voice
from nightkit import sfx

SR=sfx.SR
SPEED=1.2
DUR=37.*SPEED
PEAK=10**(-6/20)


def _tone(t,hz):
    return np.sin(math.tau*np.cumsum(np.broadcast_to(hz,t.shape))/SR)


def _modal(t,parts):
    return sum(gain*np.sin(math.tau*freq*t)*np.exp(-decay*t) for freq,gain,decay in parts)


def _grass():
    t=_time(.26)
    thump=sfx.impact(.26,114,49,seed=641,body=.72)
    grass=_noise(t,420,4050,147)*np.exp(-t*20.)
    return .54*thump+.72*grass


def _bonk():
    t=_time(.52)
    strike=sfx.impact(.52,251,113,seed=642)
    glass=_modal(t,((815,.68,11),(1529,.32,13),(2341,.18,23),(3808,.16,24)))
    helmet=_modal(t,((465,.78,21),(1132,.31,28),(2999,.13,32)))
    return .63*strike+.62*glass+.71*helmet


def _print():
    t=_time(.57)
    glint=_modal(t,((1125,.43,10),(1690,.34,8.1),(2251,.22,12.4),(3360,.11,19)))
    sigh=sfx.sweep_noise(.57,1650,3860,.78,952)*np.sin(np.pi*t/.57)**2
    return .88*glint+.32*sigh


def _scuff():
    t=_time(.255)
    contour=np.exp(-((t-.09)/.068)**2)*(.71+.29*np.sin(math.tau*31*t))
    return contour*(.67*_noise(t,225,3550,475)+.28*_tone(t,160-240*t))


def _boing():
    t=_time(.42)
    bend=179+635*np.exp(-t*5.2)+42*np.sin(t*90)*np.exp(-t*6)
    return (_tone(t,bend)+.21*_tone(t,bend*2.01))*np.exp(-t*9.2)


def _glitch():
    t=_time(.49)
    data=sfx.glitch(.49,seed=523)
    ker=np.hanning(17)
    data=np.convolve(data,ker/ker.sum(),mode="same")
    return .73*data+.21*_tone(t,530-880*t)*np.sin(np.pi*t/.49)**2


def _fuse():
    t=_time(.79)
    noise=_noise(t,920,5290,994)
    shimmer=.72+.28*np.sin(math.tau*17*t+.82*np.sin(t*29))
    return (noise*shimmer+.19*_tone(t,521+274*t))*np.sin(np.pi*t/.79)**.61


def _boxed():
    t=_time(.72)
    thud=sfx.impact(.72,133,34,seed=914,body=1.)
    box=_modal(t,((125,.63,13),(257,.28,15),(369,.14,20),(715,.08,38)))
    hush=_noise(t,108,585,388)*np.exp(-t*9)
    return .73*thud+.41*box+.63*hush


def _exhale(duration,seed,pitch,shape):
    t=_time(duration)
    u=t/duration
    env=np.sin(np.pi*u)**shape
    airy=_noise(t,240,2350,seed)
    voice=_voice(t,pitch+23*np.sin(np.pi*u)-15*u,((390,188,.67),(920,270,.44),(1780,420,.20)))
    return (.66*airy+.47*voice)*env


def _cough():
    t=_time(.68)
    spikes=.72*np.exp(-((t-.113)/.053)**2)+.91*np.exp(-((t-.38)/.071)**2)
    voice=_voice(t,88+72*np.sin(t*14)**2,((440,195,.75),(1120,330,.6),(2300,640,.21)))
    return (.58*_noise(t,420,3270,462)+.49*voice)*spikes


def _armour():
    t=_time(.59)
    clank=_modal(t,((372,.69,23),(760,.60,26),(1841,.20,41),(3090,.13,55)))
    lip=np.exp(-((t-.139)/.057)**2)
    return .50*sfx.impact(.59,124,53,seed=582)+.67*clank+.32*lip*_noise(t,510,3250,76)


def _tumble():
    t=_time(.72)
    air=sfx.sweep_noise(.72,1400,370,.77,793)*np.exp(-((t-.19)/.10)**2)
    impact=sfx.impact(.39,127,44,seed=156)
    i=round(.29*SR)
    out=.47*air
    out[i:i+len(impact)]+=.83*impact
    return out


def _cardboard():
    t=_time(1.09)
    rub=sfx.sweep_noise(1.09,1487,216,.98,879)*np.exp(-((t-.22)/.16)**2)
    out=.58*rub
    for i,(at,length) in enumerate(((.16,.48),(.29,.43),(.47,.40),(.59,.39),(.67,.36))):
        clip=sfx.impact(length,186+18*i,63,seed=145+i,body=.73)
        _fade(clip,SR,.004,.038)
        j=round(at*SR)
        out[j:j+len(clip)]+=(.46+i*.072)*clip
    ring=_modal(t,((106,.17,12),(164,.21,13),(312,.15,16)))
    return out+.51*ring*np.exp(-((t-.44)/.22)**2)


SOUNDS={
    "grass_step":_grass, "helmet_bonk":_bonk, "glove_shimmer":_print,
    "side_scuff":_scuff, "jump_boing":_boing, "forum_glitch":_glitch,
    "fuse":_fuse, "boxed_blast":_boxed,
    "mime_breath":lambda:_exhale(.82,151,85.,1.58),
    "mime_hmph":lambda:_exhale(.38,152,131.,2.41),
    "mime_sigh":lambda:_exhale(1.04,153,103.,1.80),
    "mime_cough":_cough,
    "knight_sigh":lambda:_exhale(.92,154,77.,1.74),
    "armour_sit":_armour, "mime_topple":_tumble, "cardboard_fall":_cardboard,
    "card_pop":lambda:.63*sfx.impact(.28,174,80,seed=761)+.51*_modal(_time(.28),((510,.45,13),(952,.31,33))),
}


def _normalise(x):
    return (x*(PEAK/max(1e-9,float(np.max(np.abs(x),initial=0.))))).astype(np.float32)


@lru_cache(maxsize=None)
def _cached(name):
    x=SOUNDS[name]().copy()
    _fade(x,SR,.007,.026)
    return _normalise(x)


def one_shot(name):
    """Fresh 48 kHz mono float32 effect, tapered to zero at both ends."""
    return _cached(name).copy()


def void_drone_loop(duration=2.4):
    """Original wrapped, low ambience below the map."""
    n=round(SR*duration)
    if n<SR*.12:
        raise ValueError("Void loop must last at least .12 s")
    u=np.arange(n)/n
    x=np.zeros(n)
    for freq,gain,phase in ((43,.58,.0),(63,.27,1.02),(89,.21,.45),(111,.12,.28),(145,.062,1.7)):
        x+=gain*np.sin(math.tau*round(freq*n/SR)*u+phase+.28*np.sin(math.tau*u))
    clip=_normalise(x*(.75+.25*np.cos(math.tau*u-.46)))
    return np.roll(clip,-int(np.argmin(np.abs(clip-np.roll(clip,1)))))


@dataclass(frozen=True)
class Drone:
    start: float
    end: float
    gain: float
    pan: float=0.


def _b(t):
    return round(t*SPEED,6)


DEFAULT_DRONE=(Drone(_b(7.),_b(30.),.090,.14),Drone(_b(31.9),DUR,.097,.11))
DEFAULT_CUES=tuple(Cue(name,_b(t),gain,pan) for name,t,gain,pan in (
    ("grass_step",.02,.32,-.35),("grass_step",.21,.30,-.32),
    ("helmet_bonk",.41,.57,-.12),("glove_shimmer",.44,.36,.00),
    ("grass_step",1.11,.24,-.26),("grass_step",2.33,.31,-.35),("grass_step",2.61,.25,-.27),
    ("helmet_bonk",3.02,.60,-.07),("glove_shimmer",3.07,.33,.01),("mime_hmph",3.22,.24,.18),
    ("mime_breath",7.32,.22,.22),("helmet_bonk",8.34,.29,-.15),
    ("side_scuff",12.55,.32,-.29),("side_scuff",12.94,.29,.18),("side_scuff",13.28,.31,-.17),
    ("mime_breath",13.77,.21,.18),("side_scuff",14.65,.26,.13),("side_scuff",15.13,.28,-.19),
    ("jump_boing",16.39,.34,-.24),("jump_boing",16.86,.33,-.24),("jump_boing",17.19,.25,-.25),
    ("jump_boing",17.49,.33,-.23),("jump_boing",17.78,.27,-.25),("jump_boing",18.17,.24,-.21),
    ("mime_hmph",18.17,.24,.17),("jump_boing",18.61,.26,-.24),
    ("forum_glitch",19.92,.46,.05),("forum_glitch",20.42,.29,.13),("forum_glitch",21.38,.36,.03),
    ("fuse",22.94,.36,-.12),("boxed_blast",23.62,.59,.14),("mime_cough",24.06,.25,.22),
    ("mime_breath",25.19,.16,.20),("knight_sigh",26.84,.39,-.23),
    ("armour_sit",27.41,.37,-.22),("mime_sigh",28.45,.22,.14),
    ("mime_topple",31.12,.43,.12),("cardboard_fall",31.64,.58,.28),("card_pop",34.,.48,0.),
))


def _pan(pan):
    p=float(np.clip(pan,-1.,1.))
    return np.sqrt(V((1-p,1+p))*.5)


V=np.array


def mix(cues=DEFAULT_CUES,dur=DUR,*,drone=DEFAULT_DRONE):
    """Default scratch foley stereo, with optional timed and panned drone rows."""
    if not math.isfinite(dur) or dur<=0.:
        raise ValueError("Duration must be positive")
    n=round(SR*dur)
    result=np.zeros((n,2),np.float32)
    for cue in cues:
        at=round(cue.time*SR)
        x=_cached(cue.sound)[max(0,-at):max(0,n-at)]
        at=max(0,at)
        if len(x):
            result[at:at+len(x)]+=x[:,None]*cue.gain*_pan(cue.pan)
    unit=void_drone_loop()
    for cue in drone:
        a,b=max(0,round(cue.start*SR)),min(n,round(cue.end*SR))
        if b>a:
            x=unit[np.arange(b-a)%len(unit)].copy()
            _fade(x,SR,.14,.24)
            result[a:b]+=x[:,None]*cue.gain*_pan(cue.pan)
    _fade(result,SR,.007,.019)
    peak=float(np.max(np.abs(result),initial=0.))
    return result*min(1.,PEAK/max(peak,1e-9))


def _wav(path, signal, sr):
    channels = 1 if signal.ndim == 1 else signal.shape[1]
    with wave.open(str(path),"wb") as out:
        out.setparams((channels,2,sr,0,"NONE","not compressed"))
        out.writeframes(np.rint(np.clip(signal,-1,1)*32767).astype("<i2").tobytes())


def write_previews(folder):
    path=Path(folder)
    path.mkdir(parents=True,exist_ok=True)
    for name in SOUNDS:
        _wav(path/f"{name}.wav",one_shot(name),SR)
    _wav(path/"void_drone_loop.wav",void_drone_loop(),SR)
    _wav(path/"foley.wav",mix(),SR)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    write_previews(parser.parse_args().output)

