"""UNPICKED LOOT STORY - shared engine of the 16:9 comedy short film (Insert Disc 2, 28 Dec 2026). Brief: briefs/unpicked_loot_story.md (Gemini).
Acts: examples/uls_act1.py .. uls_act4.py, uls_outro.py. Look, cameras, cast, decals and QA come from dns_common (LOOK 'soft' = 480x270 x4, Enes's
choice of 11 Dec, instead of the brief's 320x180 x6). New here: voice-driven timing (tts/uls/script.json: length + word times of every line), mouths
that follow the real loudness of the voice, the boss acting helper, filtered audio stems (music < 4.5 kHz, room < 1.2 kHz, no hiss).
    LN = Lines({'L01': 0.08, ...})   LN.end('L01')  LN.word('L01', 'garbage')  LN.talk('BOSS', t) -> 0..1
    Aud(dur)  .song(...)  .save_raw(path)  -> out/<act>_mus.npy + _fx.npy (float32 stereo); voices are added by tools/uls_final.py"""
import dns_common as C
from dns_common import *
import soundfile as sf
from scipy.signal import butter, sosfiltfilt
from assets import loot_folk as LF, loot_pile as LP, uls_props as UP
from assets.loot_folk import Face
import nightkit.fx as fx
VD = os.path.join(ROOT, 'tts', 'uls'); SCR = json.load(open(os.path.join(VD, 'script.json'), encoding='utf-8'))
ULS_RENDERS = os.path.abspath(os.path.join(ROOT, '..', 'renders', 'unpicked_loot_story'))
CHORUS = ('L18s', 'L18g', 'L18h', 'L18a', 'L18b')
_ENV = {}
def env_of(l):
    """loudness of a line, 100 values/s, 0..1"""
    if l not in _ENV:
        y, sr = sf.read(os.path.join(VD, l + '.wav')); h = sr // 100; n = len(y) // h; e = np.sqrt((y[:n * h].reshape(n, h) ** 2).mean(1)); e = np.convolve(e, np.ones(5) / 5, 'same'); _ENV[l] = np.clip(e / (np.percentile(e, 92) + 1e-9), 0, 1)
    return _ENV[l]
class Lines:
    def __init__(self, at): self.at = dict(at); self.check()
    def end(self, l): return self.at[l] + SCR[l]['dur']
    def word(self, l, w, k=0):
        """start time of the k-th word that begins with w"""
        hits = [x[0] for x in SCR[l]['words'] if x[2].lower().strip('.,?!').startswith(w.lower())]; return self.at[l] + hits[k]
    def amp(self, l, t): e = env_of(l); i = int((t - self.at[l]) * 100); return float(e[i]) if 0 <= i < len(e) else 0.0
    def talk(self, spk, t): return max([self.amp(l, t) for l in self.at if SCR[l]['spk'] == spk] + [0.0])
    def on(self, spk, t, pad=0.0): return any(self.at[l] - pad <= t < self.end(l) + pad for l in self.at if SCR[l]['spk'] == spk)
    def check(self):
        L = sorted((a, l) for l, a in self.at.items() if l not in CHORUS)
        for (a, l), (b, m) in zip(L, L[1:]):
            if b - (a + SCR[l]['dur']) < 0.08: print(f'WARNING {l} ends {a + SCR[l]["dur"]:.2f}, {m} starts {b:.2f}')
class Act(Actor):
    """Actor whose mouth follows its voice; hop = (x, y-offset) function of t for steps over things"""
    def __init__(self, spec, keys, path, talk=None, lift=None, **k): super().__init__(spec, keys, path, **k); self.talk = talk; self.lift = lift
    def P(self, t):
        base, yaw, ph, ww = self.walk.state(t); P = self.perf.at(t, talk=self.talk(t) if self.talk else 0.0, walk=ph, stride=self.walk.stride, walk_w=ww)
        if self.lift: base = (base[0], base[1] + self.lift(t), base[2])
        P['base'] = base; P['yaw'] = yaw; return P
def keyed(keys, t):
    """keys = [(t, dict, blend)] of numbers / tuples -> the blended dict at t"""
    out = dict(keys[0][1])
    for k in keys:
        if t < k[0]: break
        u = sm(seg01(t, k[0], k[0] + (k[2] if len(k) > 2 else 0.5)))
        for n, v in k[1].items():
            a = out.get(n, v); out[n] = tuple(x + (y - x) * u for x, y in zip(a, v)) if isinstance(v, tuple) else (a + (v - a) * u if isinstance(v, (int, float)) else (v if u > 0.5 else a))
    return out
BREST = dict(rh=(0.98, 1.5, 0.3), lh=(-0.98, 1.5, 0.3), lean=0.03, head=0.0, sit=0.0, fall=0.0, y=0.0)
_cross = np.cross
def _fast_cross(a, b, *k, **kw):
    """np.cross for two plain 3-vectors (same arithmetic, ~8x faster: the figures build tens of thousands of face normals per frame); anything else -> numpy"""
    if not k and not kw and os.environ.get('SLOWCROSS') is None:
        a_, b_ = np.asarray(a), np.asarray(b)
        if a_.shape == (3,) and b_.shape == (3,):
            t_ = np.result_type(a_, b_); x, y, z = a_.tolist(); u, v, w = b_.tolist()
            if t_ == np.float64 or t_.kind in 'iu': return np.array([y * w - z * v, z * u - x * w, x * v - y * u], t_)
    return _cross(a, b, *k, **kw)
np.cross = _fast_cross
import gc; gc.set_threshold(200000, 50, 50)                                               # the face lists are millions of short-lived dicts; refcounting frees them

class Boss:
    """the tired final boss: path like Walker, pose keys = [(t, dict(rh, lh, lean, head, sit, fall), blend)]; he nods and sways while he talks"""
    def __init__(self, path, keys, faces=(), talk=None, yaw0=0.0, stride=0.62, y=None): self.w = Walker(path, stride, 0.0, faces, yaw0); self.k = [(-9.0, BREST, 0.1)] + list(keys); self.talk = talk; self.yf = y
    def state(self, t):
        base, yaw, ph, ww = self.w.state(t); d = keyed(self.k, t); a = self.talk(t) if self.talk else 0.0; br = 0.014 * math.sin(t * 1.9)
        d['rh'] = tuple(V(d['rh']) + V((0.02 * math.sin(t * 1.3), 0.02 * math.sin(t * 1.9) + 0.07 * a * math.sin(t * 5.1), 0.03 * a))); d['lh'] = tuple(V(d['lh']) + V((0.02 * math.sin(t * 1.1 + 1), 0.02 * math.sin(t * 1.9) + 0.05 * a * math.sin(t * 4.3 + 1), 0.02 * a)))
        d['lean'] += br + 0.05 * a; d['head'] += 0.06 * math.sin(t * 0.9) + 0.09 * a * math.sin(t * 3.7)
        if self.yf: base = (base[0], self.yf(t), base[2])
        d.update(base=base, yaw=yaw, walk=ph or 0.0, walk_w=ww if ph is not None else 0.0, eyes=0.75 + 0.25 * a if d['fall'] < 0.6 else 0.35); return d
    def faces(self, t, floor=0.0):
        d = self.state(t); Q = boss_q(d['base'], d['yaw'], rh=d['rh'], lh=d['lh'], lean=d['lean'], head=d['head'], walk=d['walk'], walk_w=d['walk_w'], eyes=d['eyes'], sword=None, sit=d['sit'], floor=d['base'][1])
        hc = boss_head(d['base'], d['yaw'], d['lean'], d['head'], sit=d['sit'])
        if d['fall'] > 0.003:
            Rb = hd.Ry(d['yaw']); Rf = Rb @ hd.Rx(-1.5 * d['fall']) @ Rb.T; piv = V(d['base'], float) + Rb @ V((0, 0, -0.2)); P = [np.asarray(q['p'], float) @ np.eye(3) for q in Q]
            P = [(p - piv) @ Rf.T + piv for p in P]; cape = [tuple(q['col']) in (tuple(SS.CAPE_B), tuple(SS.CAPE_BD)) for q in Q]; lo = min(float(p[:, 1].min()) for p, k in zip(P, cape) if not k); dy = max(0.0, d['base'][1] + 0.01 - lo); hc = piv + Rf @ (hc - piv) + V((0, dy, 0))
            for q, p, k in zip(Q, P, cape):
                p = p + V((0, dy, 0))
                if k: p[:, 1] = np.maximum(p[:, 1], d['base'][1] + 0.015)                       # the cape lies on the floor, it does not lift him
                q['p'] = [tuple(v) for v in p]; q['n'] = Rf @ np.asarray(q['n'], float); q['c'] = np.mean(q['p'], axis=0)
        d['headc'] = hc; return Q, d
def smug_mug(P, key='r', t=0.0, s=1.0):
    from assets.tavern_keeper import coffee_mug
    g = grip_pt(P, key, 0.05, 0.0); return coffee_mug(g, hd.Ry(P['yaw'] + (0.6 if key == 'r' else -0.6)), t, True, s)
def hop(t, amp, h=0.05): return h * amp * abs(math.sin(t * 8.5))
def bob_q(P, clip=True):
    Q = goblin_q(LT.BOB, P, hat=LT.HAT_Y)
    if clip:
        cq = clip_in_hand(P, 'l')
        if cq is not None: Q += tag(LT.clipboard(*cq), 'wood')
    return Q
A_ = body.arm; CL = LT.CLIP_L
B_IDLE = dict(r=body.REST, l=CL, face=('deadpan', dict(press=0.5)))
B_TALK = dict(r=A_(0.27, -0.02, 0.32, palm=(0, 0.4, 1), pole=(1, -0.8, -0.3), fingers='open'), l=CL, head=(0.0, -0.1, 0.05), face=('deadpan', dict(eyesR=0.62, eyesL=0.62)), osc=[('rhc', 1, 0.035, 1.3)])
B_POINT = dict(r=A_(0.3, 0.12, 0.42, palm=(0, -1, 0), pole=(1, -0.8, -0.2), fingers='point'), l=CL, head=(0.0, -0.1, 0.0), face=('deadpan', dict(eyesR=0.62, eyesL=0.62)), osc=[('rhc', 1, 0.03, 1.5)])
B_SHRUG = dict(body.GESTURES['shrug'], l=dict(CL, shrug=(0.05, 0.0)), r=A_(0.3, -0.24, 0.24, palm=(0.25, 1, 0.15), pole=(1, -1, -0.5), fingers='open', shrug=(0.055, 0.0)))
B_READ = dict(r=A_(0.06, -0.12, 0.38, palm=(0, -0.5, 1), pole=(1, -1, -0.3), fingers='point'), l=dict(CL, hc=(-0.08, -0.12, 0.32)), head=(0.05, 0.32, 0.0), face=('deadpan', dict(eyesR=0.55, eyesL=0.55, look=(0.0, -0.6))))
B_SIGH = dict(r=body.REST, l=CL, lean=0.1, head=(0.0, 0.22, 0.0), face=('deadpan', dict(eyesR=0.2, eyesL=0.2, smR=-0.4, smL=-0.4)))
B_UP = dict(B_TALK, head=(0.0, -0.45, 0.0))
def draw_decals(arr, fr, D, skip=()):
    for i, d in enumerate(D):
        if i in skip: continue
        if not hasattr(d, '_tex'): d._tex = d.tex()
        arr = decal(arr, fr, d.corners, d._tex, light=d.lit)
    return arr
_TAGS = {}
def name_tag_tex(name):
    if name not in _TAGS:
        w = max(66, font.width(name, 1) + 10); im = Image.new('RGBA', (w * 2, int(w * 1.24)), (248, 248, 250, 255)); d = ImageDraw.Draw(im); d.rectangle([0, 0, w * 2, int(w * 0.5)], fill=(214, 50, 50, 255))
        font.text(d, 'HELLO', w - font.width('HELLO', 2) // 2, 4, (255, 255, 255, 255), 2, None); font.text(d, 'MY NAME IS', w - font.width('MY NAME IS', 1) // 2, int(w * 0.5) - 11, (255, 255, 255, 255), 1, None)
        sc = 2; font.text(d, name, w - font.width(name, sc) // 2, int(w * 0.87) - 7, (30, 30, 50, 255), sc, None); _TAGS[name] = im
    return _TAGS[name]
def panel(cv, x0, y0, rows, w=None, border=(236, 236, 248), bg=((26, 34, 92), (10, 12, 50))):
    """small PS1 card at (x0, y0) on the 640x360 canvas; rows = [(text, col, scale)]"""
    hs = [7 * s + 6 for _, _, s in rows]; w = w or max(font.width(r[0], r[2]) for r in rows) + 24; y1 = y0 + sum(hs) + 14
    for y in range(y0, y1 + 1): u = (y - y0) / max(1, y1 - y0); cv.d.line([(x0, y), (x0 + w, y)], fill=tuple(int(lerp(a, b, u)) for a, b in zip(*bg)) + (235,))
    cv.d.rectangle([x0, y0, x0 + w, y1], outline=(0, 0, 0, 255)); cv.d.rectangle([x0 + 2, y0 + 2, x0 + w - 2, y1 - 2], outline=border + (255,), width=2); y = y0 + 9
    for (s, c, sc), h in zip(rows, hs): cv.ot(s, x0 + 12, y, c, sc, o=1); y += h
    cv.used = True; cv.boxes.append(('card', (x0 / CW, y0 / C.CH, (x0 + w) / CW, y1 / C.CH)))
# ======================= audio =======================
class Aud(C.Mix):
    def __init__(self, dur, seed=1): super().__init__(dur, (), seed)
    def lp(self, x, f): return sosfiltfilt(butter(2, f, 'lp', fs=SR, output='sos'), x)
    def room(self, v=0.010, f0=55.0, seed=3, hum=0.0):
        """soft room tone: strongly low-passed noise (< 300 Hz) that breathes + an optional mains hum; no hiss"""
        x = np.random.default_rng(seed).normal(0, 1, self.n); x = sosfiltfilt(butter(2, [40, 260], 'bp', fs=SR, output='sos'), x); x /= np.sqrt((x ** 2).mean()); self.bed += x * v * (0.8 + 0.2 * np.sin(2 * np.pi * 0.11 * self.t))
        if hum: self.bed += (np.sin(2 * np.pi * 100 * self.t) + 0.4 * np.sin(2 * np.pi * 200 * self.t)) * hum
    def note(self, t0, m, d, v, kind='pluck', buf='mus'):
        """warm instruments: pluck (harp / pizz), bell (music box), bass, reed (clarinet), horn"""
        f = 440 * 2 ** ((m - 69) / 12); tt = self.T(d + 0.25); p = 2 * np.pi * f * tt; a = np.minimum(1, tt / 0.006)
        if kind == 'pluck': x = (np.sin(p) + 0.45 * np.sin(2 * p) * np.exp(-tt * 5) + 0.2 * np.sin(3 * p) * np.exp(-tt * 9)) * np.exp(-tt * 4.2)
        elif kind == 'bell': x = (np.sin(p) + 0.35 * np.sin(3.0 * p) * np.exp(-tt * 6) + 0.15 * np.sin(5.4 * p) * np.exp(-tt * 14)) * np.exp(-tt * 2.6)
        elif kind == 'bass': x = (np.sin(p) + 0.5 * np.sin(2 * p) + 0.2 * np.sin(3 * p)) * np.exp(-tt * 2.6)
        elif kind == 'reed': a = np.minimum(1, tt / 0.04); x = (np.sin(p + 0.12 * np.sin(2 * np.pi * 5 * tt)) + 0.32 * np.sin(3 * p) + 0.14 * np.sin(5 * p)) * np.minimum(1, np.maximum(0, (d + 0.12 - tt) / 0.12))
        else: a = np.minimum(1, tt / 0.06); x = (np.sin(p) + 0.6 * np.sin(2 * p) + 0.35 * np.sin(3 * p) + 0.15 * np.sin(4 * p)) * np.minimum(1, np.maximum(0, (d + 0.15 - tt) / 0.15))
        r = np.minimum(1, np.maximum(0, (d + 0.25 - tt) / 0.1)); self.put(buf, x * a * r, t0, v)
    def song(self, a, b, bpm, chords, mel, v=0.03, lead='pluck', swing=0.0, bass=True, comp='pluck', every=8):
        """chords = [[midi...]] one per bar of 8 eighths; mel = list of midi / None per eighth (loops)"""
        st = 60 / bpm / 2; k = 0
        while a + k * st < b - 0.15:
            t0 = a + k * st + (swing * st if k % 2 else 0); ch = chords[(k // 8) % len(chords)]; e = min(1.0, (t0 - a) / 1.0 + 0.4, (b - t0) / 1.2)
            if bass and k % 4 == 0: self.note(t0, ch[0] - 12 + (7 if k % 8 == 4 else 0), st * 3, v * 1.25 * e, 'bass')
            if comp and k % 4 == 2:
                for m in ch[1:]: self.note(t0, m, st * 1.2, v * 0.42 * e, comp)
            m = mel[k % len(mel)]
            if m: self.note(t0, m, st * 1.7, v * e, lead)
            k += 1
    def thunder_pad(self, a, b, notes, v=0.02): self.pad(a, b, notes, v)
    def steps(self, act, t0, t1, v=0.05, seed=1, lo=200, hi=1800, heavy=False):
        last = None
        for f in range(int(t0 * 60), int(t1 * 60)):
            t = f / 60; w = act.w if hasattr(act, 'w') else act.walk; _, _, ph, ww = w.state(t)
            if ph is None or ww < 0.25: last = None; continue
            st = int(ph / PI + 0.5)
            if last is not None and st != last:
                if heavy: self.thud(t, 62, v, 0.3, seed + f)
                else: self.nb(t, 0.06, lo, hi, v, seed * 1000 + f, shape=1)
            last = st
    def squeak(self, t0, f=1500, d=0.16, v=0.02): tt = self.T(d); self.put('fx', np.sin(2 * np.pi * np.cumsum(f * (1 + 0.25 * np.sin(np.pi * tt / d))) / SR) * np.sin(np.pi * tt / d) ** 2, t0, v)
    def hydraulic(self, t0, d=1.4, v=0.06): tt = self.T(d); self.put('fx', self.bp(self.noise(d, 91), 300, 2600) * np.exp(-tt * 2.4) * np.minimum(1, tt / 0.03), t0, v); self.put('fx', np.sin(2 * np.pi * (48 + 10 * tt / d) * tt) * np.sin(np.pi * tt / d), t0, v * 1.4)
    def slam(self, t0, v=0.5): self.thud(t0, 44, v, 0.9, 5); self.clank(t0, v * 0.4, 7, 0.45); self.nb(t0, 0.35, 80, 900, v * 0.5, 33, shape=1)
    def boom(self, t0, v=0.5): tt = self.T(1.6); self.put('fx', np.sin(2 * np.pi * (70 * np.exp(-tt * 3) + 30) * tt) * np.exp(-tt * 3.2) + self.bp(self.noise(1.6, 12), 50, 900) * np.exp(-tt * 5) * 0.7, t0, v)
    def sparkle(self, t0, n=22, d=1.6, v=0.03, seed=4, base=84):
        r = np.random.default_rng(seed); S = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24]
        for i in range(n): self.note(t0 + d * (i / n) ** 1.2 + r.uniform(0, 0.03), base + S[r.integers(0, len(S))], 0.5, v * r.uniform(0.5, 1.0) * (1 - 0.4 * i / n), 'bell', 'fx')
    def coin(self, t0, v=0.05): self.note(t0, 95, 0.08, v, 'bell', 'fx'); self.note(t0 + 0.07, 100, 0.45, v, 'bell', 'fx')
    def groan(self, t0, d=0.9, v=0.1, f0=78):
        """a tired boss groan made of a filtered saw (no speech)"""
        tt = self.T(d); f = f0 * (1 + 0.22 * np.sin(np.pi * tt / d) - 0.18 * tt / d + 0.012 * np.sin(2 * np.pi * 6 * tt)); ph = np.cumsum(f) / SR % 1; x = 2 * ph - 1
        y = self.bp(x, 180, 620) + 0.6 * self.bp(x, 60, 180) + 0.25 * self.bp(x, 900, 1300); self.put('fx', y * np.sin(np.pi * tt / d) ** 0.8, t0, v)
    def save_raw(self, path):
        """<prefix>_mus.npy (music + room, ducked later) and <prefix>_fx.npy; every stem band-limited, so no static floor"""
        mus = self.lp(self.mus, 4500) + self.lp(self.bed, 1200); f_ = sosfiltfilt(butter(2, 28, 'hp', fs=SR, output='sos'), self.lp(self.fx + self.ui, 9000)); p = path.replace('.wav', '')
        st = lambda x, a: np.stack([x, np.roll(x, a)], 1).astype(np.float32)
        np.save(p + '_mus.npy', st(mus, 260)); np.save(p + '_fx.npy', st(f_, 70)); print('mus rms', round(20 * np.log10(np.sqrt((mus ** 2).mean()) + 1e-9), 1), 'fx peak', round(float(np.abs(f_).max()), 2)); return p
