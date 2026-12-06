"""Original Hold Still game UI, bug loop and character foley. All times are build seconds."""
import argparse
from dataclasses import dataclass
from functools import lru_cache
import math
from pathlib import Path
import wave

import numpy as np

from examples.lostfound_music import _fade
from examples.villageloot_sfx import Cue, _noise, _time, _voice
from nightkit import sfx

SR = sfx.SR
SPEED = 1.2
DUR = 37.*SPEED
PEAK = 10**(-6/20)


def _pitch(t, hz):
    return np.sin(math.tau*np.cumsum(np.broadcast_to(hz,t.shape))/SR)


def _ui(duration, start, end, *, seed, bright=.19):
    t = _time(duration)
    rate = end+(start-end)*np.exp(-t*18)
    a = _pitch(t,rate)
    b = _pitch(t,rate*2.004)
    c = _noise(t,1300,4900,seed)
    return (a + bright*b + .10*c)*np.exp(-3.5*t/duration)


def _slide():
    t = _time(.29)
    hiss = sfx.sweep_noise(.29,840,3180,.78,64)
    return .5*hiss*np.sin(np.pi*t/.29)**2 + .48*_ui(.29,280,815,seed=18)*np.exp(-6*t)


def _brightness():
    t = _time(.49)
    out = .54*_pitch(t,435+710*t/.49)*np.sin(np.pi*t/.49)**2
    ping = _ui(.084,880,1310,seed=66)
    _fade(ping,SR,.004,.016)
    for i in range(6):
        j = round((.055+.066*i)*SR)
        stop = min(j+len(ping),len(out))
        out[j:stop] += (.12+i*.027)*ping[:stop-j]
    return out


def _page():
    t = _time(.39)
    soft = _noise(t,310,3410,19)
    motion = .46*np.exp(-((t-.12)/.06)**2)+.70*np.exp(-((t-.22)/.032)**2)
    return soft*motion + .08*_pitch(t,218-160*t)*np.exp(-((t-.23)/.08)**2)


def _pixel():
    t = _time(.74)
    out = .29*sfx.sweep_noise(.74,1340,440,.76,79)*np.sin(np.pi*t/.74)**2
    for i,at in enumerate((.041,.10,.168,.216,.252,.30,.38,.416,.52,.59)):
        clip = _ui(.09,370+i*120,625+i*168,seed=80+i,bright=.43)
        _fade(clip,SR,.005,.022)
        start = round(at*SR)
        out[start:start+len(clip)] += (.8-.058*i)*clip
    return out


def _drip():
    t = _time(.225)
    f = 790+570*(1.-np.exp(-39*t))
    return (.64*_pitch(t,f)+.24*_pitch(t,f*1.48))*np.exp(-t*34)+.093*_noise(t,500,2420,31)*np.exp(-t*75)


def _crunch():
    t = _time(.58)
    out = np.zeros_like(t)
    for i,at in enumerate((.022,.051,.074,.129,.214,.233,.295,.394,.411,.476)):
        burst = _noise(t,400+84*(i%3),5300+220*(i%4),92+i)
        env = np.exp(-((t-at)/(.009+.005*(i%3)))**2)
        out += (1.-.058*i)*env*burst
    return out+.19*sfx.impact(.58,238,145,seed=40)*np.exp(-t*8)


def _yawn():
    t = _time(1.15)
    u = t/1.15
    belly = np.sin(np.pi*u)**1.9
    pitch = 99+48*np.sin(np.pi*u)-16*u
    voice = _voice(t,pitch,((480,152,.75),(910,260,.58),(1850,540,.22)))
    breath = _noise(t,290,2260,808)
    return (.52*voice+.44*breath)*belly+.18*breath*np.exp(-((u-.23)/.12)**2)


def _held_breath():
    t = _time(1.15)
    u = t/1.15
    pressure = .57*np.exp(-((u-.23)/.16)**2)+.64*np.exp(-((u-.63)/.22)**2)
    hiss = _noise(t,330,2150,94)
    note = _voice(t,87+13*np.sin(math.tau*5.5*t),((430,160,.8),(920,230,.4)))
    return (.66*hiss+.34*note)*pressure*(.72+.28*np.sin(math.tau*7.2*t))


def _creak():
    t = _time(.48)
    growl = _pitch(t,93+45*t+.90*np.sin(math.tau*20*t))
    twinge = _pitch(t,328+78*np.sin(math.tau*2.4*t))
    return (.57*growl+.23*twinge+.32*_noise(t,175,1980,127))*np.sin(np.pi*t/.48)**2


def _whoosh():
    t = _time(.71)
    return (.77*sfx.sweep_noise(.71,680,3030,.94,614)
            + .59*_pitch(t,172*np.exp(-t*4.0)+31))*np.sin(np.pi*t/.71)**2


def _squeak():
    t = _time(.195)
    pitch = 588+420*np.exp(-((t-.055)/.062)**2)-138*t
    return (_pitch(t,pitch)+.24*_pitch(t,pitch*2.06))*np.sin(np.pi*t/.195)**2*np.exp(-8*t)


SOUNDS = {
    "pause_blip": lambda: _ui(.21,680,410,seed=52),
    "menu_tick": lambda: _ui(.095,1090,730,seed=53),
    "inventory_slide": _slide,
    "inventory_tick": lambda: _ui(.135,450,714,seed=55,bright=.1),
    "brightness_slider": _brightness,
    "page_turn": _page,
    "deleted_glitch": lambda: .68*sfx.glitch(.34,seed=99)+.32*_ui(.34,306,175,seed=59),
    "pixel_dissolve": _pixel,
    "tremble_creak": _creak,
    "sweat_drip": _drip,
    "time_whoosh": _whoosh,
    "snack_crunch": _crunch,
    "knight_yawn": _yawn,
    "nose_squeak": _squeak,
    "held_breath": _held_breath,
    "card_pop": lambda: .59*sfx.impact(.27,223,123,seed=65)+.41*_ui(.27,622,1045,seed=61),
}


def _normalise(signal):
    peak = float(np.max(np.abs(signal),initial=0.))
    return (signal*(PEAK/max(peak,1e-9))).astype(np.float32)


@lru_cache(maxsize=None)
def _one_shot(name):
    sample = SOUNDS[name]().copy()
    _fade(sample,SR,.005,.028)
    return _normalise(sample)


def one_shot(name):
    """Fresh mono 48 kHz float32 samples with shaped starts and ends."""
    return _one_shot(name).copy()


def fly_buzz_loop(duration=1.60, *, perched=False):
    """Wrap-safe bug loop. Pitch modulation and flutter repeat on the buffer seam."""
    n = round(SR*duration)
    if n < round(.035*SR):
        raise ValueError("Fly loop must be at least 35 ms")
    progress = np.arange(n)/n
    rate = n/SR
    phase = math.tau*round((116 if perched else 162)*rate)*progress
    phase += 1.47*np.sin(math.tau*round(2.5*rate)*progress)
    phase += .32*np.sin(math.tau*round(9.2*rate)*progress)
    flutter = .84+.16*np.cos(math.tau*round((26 if perched else 31)*rate)*progress)
    sample = sum(weight*np.sin(phase*i+.038*i*i) for i,weight in
                 enumerate((.63,.27,.24,.12,.09,.07,.05),1))
    loop = _normalise(sample*flutter)
    seam = int(np.argmin(np.abs(loop-np.roll(loop,1))))
    return np.roll(loop,-seam)


@dataclass(frozen=True)
class Buzz:
    start: float
    end: float
    gain: float
    pan: float | tuple = 0.
    perched: bool = False


def _at(value):
    return round(value*SPEED,6)


DEFAULT_CUES = tuple(Cue(name,_at(t),gain,pan) for name,t,gain,pan in (
    ("pause_blip",.04,.44,0.), ("sweat_drip",3.47,.34,-.14),
    ("tremble_creak",3.16,.23,-.17), ("held_breath",4.33,.16,-.16),
    ("deleted_glitch",9.,.57,-.41), ("pixel_dissolve",9.12,.43,-.41),
    ("menu_tick",13.,.45,0.), ("inventory_slide",13.36,.32,.08),
    ("inventory_tick",13.70,.29,.12), ("inventory_slide",14.13,.30,-.09),
    ("inventory_tick",14.55,.30,-.09), ("tremble_creak",14.54,.15,-.24),
    ("inventory_slide",15.31,.30,.14), ("inventory_tick",15.73,.31,.16),
    ("inventory_slide",16.51,.29,-.14), ("inventory_tick",16.95,.31,-.16),
    ("inventory_tick",17.69,.27,.16), ("menu_tick",18.50,.43,0.),
    ("page_turn",19.02,.34,.07), ("page_turn",19.64,.25,-.07),
    ("brightness_slider",20.40,.36,.13), ("inventory_tick",21.51,.25,-.11),
    ("sweat_drip",21.94,.27,-.21), ("tremble_creak",23.74,.20,-.16),
    ("knight_yawn",23.74,.34,.35), ("snack_crunch",24.39,.33,-.39),
    ("snack_crunch",25.42,.19,-.36), ("time_whoosh",27.,.54,0.),
    ("tremble_creak",28.45,.25,-.13), ("held_breath",29.22,.18,-.10),
    ("tremble_creak",30.38,.27,-.10), ("nose_squeak",31.17,.35,-.09),
    ("held_breath",31.58,.25,-.09), ("tremble_creak",32.55,.25,-.08),
    ("nose_squeak",33.14,.26,-.09), ("card_pop",33.50,.46,0.),
    ("nose_squeak",35.48,.22,-.08),
))
DEFAULT_BUZZ = (
    Buzz(0.,_at(13.),.126,((0.,-.24),(.18,.22),(.33,-.20),(.58,.32),(.76,.12),(1.,-.24))),
    Buzz(_at(13.),_at(30.96),.098,((0.,-.25),(.16,.12),(.37,-.27),(.55,.17),(.74,-.36),(1.,.10))),
    Buzz(_at(30.96),DUR,.156,.10,True),
)


def _pans(pan, u):
    if np.isscalar(pan):
        return float(np.clip(pan,-1.,1.))
    points, values = zip(*pan)
    if any(b<=a for a,b in zip(points,points[1:])):
        raise ValueError("Pan fractions must be strictly increasing")
    return np.interp(u,points,np.clip(values,-1.,1.))


def mix(cues=DEFAULT_CUES, dur=DUR, *, buzz=DEFAULT_BUZZ):
    """Stereo foley. Supply Cue rows and Buzz rows with camera-based pan.

    Pan is -1 left to 1 right, or for Buzz a sequence of (fraction, pan).
    Use an empty buzz sequence to place the loop separately.
    """
    if not math.isfinite(dur) or dur<=0.:
        raise ValueError("Duration must be positive")
    n = round(dur*SR)
    out = np.zeros((n,2),np.float32)
    for cue in cues:
        index = round(cue.time*SR)
        sample = _one_shot(cue.sound)[max(0,-index):max(0,n-index)]
        if len(sample):
            index=max(0,index)
            pan=_pans(cue.pan,0.)
            out[index:index+len(sample)] += sample[:,None]*cue.gain*np.sqrt(np.array((1-pan,1+pan))*.5)
    for loop in buzz:
        start,end = max(0,round(loop.start*SR)),min(n,round(loop.end*SR))
        if end<=start:
            continue
        offset = np.arange(end-start)
        period = fly_buzz_loop(perched=loop.perched)
        clip = period[(offset+start-round(loop.start*SR))%len(period)].copy()
        _fade(clip,SR,.041,.079)
        pan = np.broadcast_to(_pans(loop.pan,offset/max(1,end-start-1)),clip.shape)
        out[start:end] += clip[:,None]*loop.gain*np.sqrt(np.column_stack((1-pan,1+pan))*.5)
    _fade(out,SR,.008,.014)
    peak = float(np.max(np.abs(out),initial=0.))
    return out*min(1.,PEAK/max(peak,1e-9))


def _wav(path, signal):
    with wave.open(str(path),"wb") as writer:
        writer.setparams((signal.shape[1] if signal.ndim==2 else 1,2,SR,0,"NONE","not compressed"))
        writer.writeframes(np.round(signal*32767).astype("<i2").tobytes())


def write_previews(path):
    path = Path(path)
    path.mkdir(parents=True,exist_ok=True)
    for name in SOUNDS:
        _wav(path/f"{name}.wav",one_shot(name))
    _wav(path/"fly_buzz_loop.wav",fly_buzz_loop())
    _wav(path/"fly_perched_loop.wav",fly_buzz_loop(perched=True))
    _wav(path/"foley.wav",mix())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    write_previews(parser.parse_args().output)

