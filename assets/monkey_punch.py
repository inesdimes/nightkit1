"""PUNCH - articulated low-poly baby macaque (Insert Disc 2, 16 Dec 2026; punch_true_ending tribute).
Real Punch (Ichikawa City Zoo, Jul 2025 - 11 Dec 2026) was a Japanese macaque: warm brown baby fur, a pink-peach face, small pink ears,
a short stubby tail, big dark eyes. He carried an orange orangutan plush everywhere (assets/keepsake_prop.py).

    from assets.monkey_punch import punch, Track, pose, POSES
    Q, info = punch(P)                      # P = pose dict (POSES[...] blended by a Track) + base / yaw / root pitch / root roll
    info: head (centre), eyes (2 points), chest, hands, plush transform (when the plush is attached)

Local frame: origin on the ground between the feet, the monkey looks along +z, y up; sizes in metres (sitting height ~0.42 m).
Pose keys (all optional, defaults = SIT):
    hip (x, y, z)  sp / sr / sy = spine pitch (lean forward +) / roll / twist      hy / hp / hr = head yaw / pitch (down +) / roll
    rh, lh = hand targets (local)  re, le = elbow poles   rf, lf = ankle targets  rk, lk = knee poles   rfd, lfd = foot directions
    eye 0..1 (open)  shut = 'sleep' | 'happy' (shape when closed)  smile 0..1  mouth 0..1 (open)  brow 0..1 (worried)  ear 0..1 (droop)
    look (dx, dy) pupils   tail (lift, wag)   rp / rr = whole-body pitch / roll about the base (lying, tumbling)
    plush = None | 'hug' | 'chin' | 'back' | 'show' | 'side'   (hands follow the plush in hug / chin / show)
Colours can be overridden per call (companion monkeys): punch(P, palette=dict(fur=..., face=...), scale=1.0)."""
import math
import numpy as np
from nightkit import hd

PI = math.pi
FUR = (150, 106, 74); FUR_D = (110, 76, 52); FUR_L = (200, 164, 122); FACE = (236, 168, 150); FACE_L = (246, 190, 172)
EAR = (214, 136, 126); HAND = (112, 80, 68); EYE = (40, 24, 18); IRIS = (92, 58, 36); EYE_HI = (255, 250, 238); MOUTH = (120, 50, 52)
PALETTE = dict(fur=FUR, fur_d=FUR_D, fur_l=FUR_L, face=FACE, face_l=FACE_L, ear=EAR, hand=HAND)

L_ARM = (0.082, 0.082); L_LEG = (0.078, 0.074)

# ======================= poses =======================
DEF = dict(hip=(0.0, 0.075, -0.02), sp=0.08, sr=0.0, sy=0.0, hy=0.0, hp=0.05, hr=0.0,
           rh=(0.07, 0.07, 0.1), lh=(-0.07, 0.07, 0.1), re=(0.7, -0.4, -0.5), le=(-0.7, -0.4, -0.5),
           rf=(0.06, 0.022, 0.11), lf=(-0.06, 0.022, 0.11), rk=(0.4, 0.6, 1.0), lk=(-0.4, 0.6, 1.0), rfd=(0.15, 0.0, 1.0), lfd=(-0.15, 0.0, 1.0),
           eye=1.0, smile=0.15, mouth=0.0, brow=0.0, ear=0.0, look=(0.0, 0.0), tail=(0.9, 0.0), rp=0.0, rr=0.0, crouch=0.0, rfree=0.0, lfree=0.0)
def pose(**kw): d = dict(DEF); d.update(kw); return d
POSES = {
    'sit': pose(),
    # hugging the plush tight, knees up, head down a little, ears drooped
    'sit_hug': pose(hip=(0.0, 0.07, -0.03), sp=0.18, hp=0.22, brow=0.55, ear=0.5, smile=0.0, plush='hug',
                    rf=(0.055, 0.022, 0.085), lf=(-0.055, 0.022, 0.085), rk=(0.3, 1.0, 0.6), lk=(-0.3, 1.0, 0.6)),
    'sit_hug_up': pose(hip=(0.0, 0.07, -0.03), sp=0.1, hp=-0.05, brow=0.35, ear=0.35, smile=0.0, plush='hug',
                       rf=(0.055, 0.022, 0.085), lf=(-0.055, 0.022, 0.085), rk=(0.3, 1.0, 0.6), lk=(-0.3, 1.0, 0.6)),
    'sit_free': pose(hip=(0.0, 0.07, -0.02), sp=0.05, hp=0.0, smile=0.4),
    'eat': pose(hip=(0.0, 0.07, -0.02), sp=0.12, hp=0.12, rh=(0.022, 0.25, 0.115), lh=(-0.022, 0.245, 0.115), re=(0.8, -0.6, 0.2), le=(-0.8, -0.6, 0.2), smile=0.5),
    'stand': pose(hip=(0.0, 0.15, 0.0), sp=0.22, hp=-0.12, rh=(0.08, 0.13, 0.06), lh=(-0.08, 0.13, 0.06),
                  rf=(0.05, 0.02, 0.01), lf=(-0.05, 0.02, -0.01), rk=(0.2, 0.0, 1.0), lk=(-0.2, 0.0, 1.0), rfd=(0.2, 0, 1), lfd=(-0.2, 0, 1), smile=0.4),
    'stand_hug': pose(hip=(0.0, 0.15, 0.0), sp=0.18, hp=0.0, plush='hug', rf=(0.05, 0.02, 0.01), lf=(-0.05, 0.02, -0.01),
                      rk=(0.2, 0.0, 1.0), lk=(-0.2, 0.0, 1.0), smile=0.2),
    'wave_r': pose(hip=(0.0, 0.15, 0.0), sp=0.1, hp=-0.2, rh=(0.13, 0.39, 0.05), lh=(-0.08, 0.14, 0.07), re=(1.0, -0.6, 0.0),
                   rf=(0.05, 0.02, 0.01), lf=(-0.05, 0.02, -0.01), rk=(0.2, 0.0, 1.0), lk=(-0.2, 0.0, 1.0), smile=0.9, mouth=0.3),
    'wave_both': pose(hip=(0.0, 0.15, 0.0), sp=0.05, hp=-0.28, rh=(0.12, 0.4, 0.04), lh=(-0.12, 0.4, 0.04), re=(1.0, -0.6, 0.0), le=(-1.0, -0.6, 0.0),
                      rf=(0.05, 0.02, 0.01), lf=(-0.05, 0.02, -0.01), rk=(0.2, 0.0, 1.0), lk=(-0.2, 0.0, 1.0), smile=1.0, mouth=0.5),
    'show': pose(hip=(0.0, 0.15, 0.0), sp=0.02, hp=-0.3, plush='show', rf=(0.05, 0.02, 0.01), lf=(-0.05, 0.02, -0.01),
                 rk=(0.2, 0.0, 1.0), lk=(-0.2, 0.0, 1.0), smile=1.0, mouth=0.45),
    # lying on the back in the grass (rp = -90 deg about the base: the body's 'up' becomes +z... see lie())
    'lie_back': pose(hip=(0.0, 0.07, 0.0), sp=0.0, hp=-0.05, rh=(0.17, 0.2, 0.0), lh=(-0.17, 0.2, 0.0), re=(1, 0.3, 0.3), le=(-1, 0.3, 0.3),
                     rf=(0.07, 0.0, 0.12), lf=(-0.07, 0.0, 0.12), rk=(0.5, 0.0, 1.0), lk=(-0.5, 0.0, 1.0), rp=-PI / 2, eye=0.35, smile=0.85, shut='happy'),
    # curled up on the side, plush under the chin (Act 3)
    'curl': pose(hip=(0.0, 0.07, -0.02), sp=0.55, hp=0.45, plush='chin', rf=(0.05, 0.03, 0.06), lf=(-0.05, 0.03, 0.06),
                 rk=(0.2, 1.0, 0.6), lk=(-0.2, 1.0, 0.6), rr=PI / 2 * 0.92, eye=1.0, smile=0.3, brow=0.0, ear=0.2, tail=(0.0, 0.3)),
    # climbing: hands up on a branch, feet gripping the trunk (target positions set by the act)
    'climb': pose(hip=(0.0, 0.15, 0.0), sp=-0.05, hp=-0.35, rh=(0.06, 0.4, 0.06), lh=(-0.06, 0.38, 0.06), re=(0.9, -0.2, -0.2), le=(-0.9, -0.2, -0.2),
                  rf=(0.07, 0.07, 0.07), lf=(-0.07, 0.04, 0.07), rk=(0.8, 0.2, 0.8), lk=(-0.8, 0.2, 0.8), smile=0.7),
}

def _lerp(a, b, u):
    if isinstance(a, str) or isinstance(b, str) or a is None or b is None: return b if u >= 0.5 else a
    if isinstance(a, (tuple, list)): return tuple(x + (y - x) * u for x, y in zip(a, b))
    return a + (b - a) * u
def blend(A, B, u):
    u = max(0.0, min(1.0, u)); keys = set(A) | set(B); out = {}
    for k in keys:
        a = A.get(k, DEF.get(k)); b = B.get(k, DEF.get(k)); out[k] = _lerp(a, b, u)
    return out
def sm(u): u = max(0.0, min(1.0, u)); return u * u * (3 - 2 * u)
class Track:
    """keys = [(t, pose_dict_or_name, blend_seconds)]: from t the pose blends in over blend_seconds (smooth)"""
    def __init__(self, keys):
        self.k = [(t, POSES[p] if isinstance(p, str) else p, d) for t, p, d in keys]
    def at(self, t):
        cur = dict(self.k[0][1])
        for i, (tk, p, d) in enumerate(self.k[1:], 1):
            if t < tk: break
            cur = blend(cur, p, sm((t - tk) / max(1e-3, d)))
        return cur

# ======================= procedural life on top of a pose =======================
def blink_amt(t, seed=0, period=3.7):
    """0..1 lid closure: a quick blink every ~period s (jittered)"""
    k = math.floor((t + seed * 1.3) / period); r = (math.sin(k * 91.7 + seed * 13.1) * 43758.5) % 1.0
    tb = k * period + 0.4 + r * (period - 1.2) - seed * 1.3; d = abs(t - tb)
    return max(0.0, 1.0 - d / 0.075) if d < 0.075 else 0.0
def alive(P, t, seed=0, breath=1.0, blink=True, sway=1.0):
    """breathing, auto blink, a small head drift and tail flick so no pose is ever still"""
    P = dict(P); b = math.sin(t * 2 * PI * 0.32 + seed)
    hx, hy, hz = P.get('hip', DEF['hip']); P['hip'] = (hx, hy + 0.003 * b * breath, hz)
    P['sp'] = P.get('sp', DEF['sp']) + 0.012 * b * breath
    P['hy'] = P.get('hy', 0.0) + 0.05 * sway * math.sin(t * 0.47 + seed * 2.0) + 0.02 * sway * math.sin(t * 1.3 + seed)
    P['hr'] = P.get('hr', 0.0) + 0.03 * sway * math.sin(t * 0.61 + seed * 3.1)
    tl = P.get('tail', DEF['tail']); P['tail'] = (tl[0], tl[1] + 0.25 * sway * math.sin(t * 1.7 + seed))
    if blink and P.get('eye', 1.0) > 0.6: P['eye'] = P.get('eye', 1.0) * (1.0 - blink_amt(t, seed))
    return P
def walk_legs(P, phase, stride=0.06, lift=0.03, width=0.05, upright=True):
    """bipedal toddle: overwrite foot targets + a hip bob from the walk phase (radians)"""
    P = dict(P)
    for side, sx, ph in (('r', 1, 0.0), ('l', -1, PI)):
        s = math.sin(phase + ph); c = math.cos(phase + ph)
        P[side + 'f'] = (sx * width, 0.02 + lift * max(0.0, c), stride * s)
    hx, hy, hz = P.get('hip', DEF['hip']); P['hip'] = (hx + 0.008 * math.sin(phase), hy + 0.008 * abs(math.cos(phase)), hz)
    P['sr'] = P.get('sr', 0.0) + 0.05 * math.sin(phase)
    return P
def gallop(P, phase, amp=1.0):
    """quadruped bound: spine near horizontal, hands + feet cycle (phase radians); returns the pose"""
    P = dict(P); s = math.sin(phase); c = math.cos(phase)
    P.update(hip=(0.0, 0.12 + 0.025 * abs(s) * amp, -0.04), sp=1.15 + 0.12 * s * amp, hp=-0.95 - 0.1 * s * amp, rp=0.0, rr=0.0)
    for side, sx in (('r', 1), ('l', -1)):
        P[side + 'h'] = (sx * 0.05, 0.02 + 0.05 * max(0.0, -s) * amp, 0.19 + 0.08 * c * amp)
        P[side + 'e'] = (sx * 0.5, 0.2, -1.0)
        P[side + 'f'] = (sx * 0.055, 0.02 + 0.045 * max(0.0, s) * amp, -0.03 - 0.08 * c * amp)
        P[side + 'k'] = (sx * 0.3, 0.3, 1.0)
    P['tail'] = (0.9, 0.2 * s)
    return P

# ======================= plush placement =======================
def plush_xf(mode, chest, Rs, Rh, hc, base_R, s):
    """where the plush sits for each attach mode: (centre, rotation, arm targets (l, r) or None)"""
    if mode in ('hug', 'chin'):
        # lap hug: the plush sits in his lap facing out, its head just under his chin, his arms round its belly
        R = Rs @ hd.Rx(-0.08 if mode == 'hug' else 0.1)
        c = chest + Rs @ np.array([0.0, -0.112, 0.068]) * s
        return c, R, None
    if mode == 'back':
        R = Rs @ hd.Rx(0.15)
        c = chest + Rs @ np.array([0.0, -0.035, -0.085]) * s
        arms = (chest + Rs @ np.array([-0.05, 0.02, 0.07]) * s, chest + Rs @ np.array([0.05, 0.02, 0.07]) * s)
        return c, R, arms
    if mode == 'show':
        R = base_R @ hd.Rz(-0.3)                                        # held up high beside him in the right paw (the left one waves)
        c = chest + base_R @ np.array([0.2, 0.17, 0.06]) * s
        return c, R, None
    return None

# ======================= the model =======================
def _ellip(c, R, rad, nu, nv, col, colfn=None, mat='fur'):
    Q = hd.ellip(c, R, rad, nu, nv, col, colfn=colfn)
    for f in Q: f['mat'] = mat
    return Q
def _limb(a, b, ra, rb, col, n=6, m=2, mat='fur'):
    Q = hd.limb(tuple(a), tuple(b), ra, rb, col, n=n, m=m)
    for f in Q: f['mat'] = mat
    return Q
def _poly(Q, pts, col, emit=False):
    f = hd.face([tuple(map(float, p)) for p in pts], col, emit=emit)
    if f is not None: f['wind'] = None; f['mat'] = None; Q.append(f)
def _eye(Q, c, n, up, rx, ry, open_, shut, look, mirror, hi=EYE_HI):
    """big soulful eye: dark iris + pupil + two highlights; closed = a curved lash line ('sleep' = soft smile curve, 'happy' = arch)"""
    n = hd.nz(n); u = hd.nz(np.cross(np.asarray(up, float), n)); v = np.cross(n, u); c = np.asarray(c, float)
    P2 = lambda a, b, lift=0.0015: c + u * a + v * b + n * lift
    if open_ > 0.22:
        ry_ = ry * min(1.0, open_); m = 10
        ring = [P2(rx * math.cos(2 * PI * k / m), ry_ * math.sin(2 * PI * k / m)) for k in range(m)]
        _poly(Q, ring, IRIS)
        lx, ly = look[0] * rx * 0.25, look[1] * ry_ * 0.25
        pup = [P2(lx + rx * 0.68 * math.cos(2 * PI * k / m), ly + ry_ * 0.72 * math.sin(2 * PI * k / m), 0.0025) for k in range(m)]
        _poly(Q, pup, EYE)
        hs = rx * 0.32; hx, hy = lx - rx * 0.28, ly + ry_ * 0.34
        _poly(Q, [P2(hx - hs, hy - hs, 0.0035), P2(hx + hs, hy - hs, 0.0035), P2(hx + hs, hy + hs, 0.0035), P2(hx - hs, hy + hs, 0.0035)], hi, emit=True)
        hs2 = rx * 0.14; hx2, hy2 = lx + rx * 0.3, ly - ry_ * 0.3
        _poly(Q, [P2(hx2 - hs2, hy2 - hs2, 0.0035), P2(hx2 + hs2, hy2 - hs2, 0.0035), P2(hx2 + hs2, hy2 + hs2, 0.0035), P2(hx2 - hs2, hy2 + hs2, 0.0035)], EYE_HI, emit=True)
    else:
        k = 1.0 if shut == 'happy' else -0.55; w = ry * 0.22; m = 7
        top = [P2(rx * (2 * i / m - 1), k * ry * 0.45 * (1 - (2 * i / m - 1) ** 2) - 0.2 * ry) for i in range(m + 1)]
        bot = [p - v * w for p in top]
        for a0, a1, b0, b1 in zip(top, top[1:], bot, bot[1:]): _poly(Q, [a0, a1, b1, b0], EYE)
def punch(P, scale=1.0, palette=None, detail=1.0):
    pal = dict(PALETTE); pal.update(palette or {}); s = scale
    g = lambda k: P.get(k, DEF[k])
    base = np.asarray(P.get('base', (0.0, 0.0, 0.0)), float)
    R0 = hd.Ry(P.get('yaw', 0.0)) @ hd.Rx(g('rp')) @ hd.Rz(g('rr'))
    L = lambda p: base + R0 @ (np.asarray(p, float) * s)
    Rs = R0 @ hd.Ry(g('sy')) @ hd.Rx(g('sp')) @ hd.Rz(g('sr'))
    hip = L(g('hip')); chest = hip + Rs @ np.array([0.0, 0.125, 0.0]) * s
    Rh = Rs @ hd.Ry(g('hy')) @ hd.Rx(g('hp')) @ hd.Rz(g('hr'))
    hc = chest + Rs @ np.array([0.0, 0.055, 0.012]) * s + Rh @ np.array([0.0, 0.035, 0.0]) * s
    Q = []; nu = 10 if detail >= 1 else 8
    fur, fur_d, fur_l = pal['fur'], pal['fur_d'], pal['fur_l']
    # torso (belly lighter in front) + pelvis
    def belly(i, j, cl): return fur_l if (cl[2] > 0.035 and abs(cl[0]) < 0.05 and cl[1] < 0.06) else fur
    Q += _ellip(hip + Rs @ np.array([0.0, 0.065, 0.0]) * s, Rs, (0.075 * s, 0.098 * s, 0.068 * s), nu, 7, fur, colfn=belly)
    Q += _ellip(hip + Rs @ np.array([0.0, 0.01, -0.005]) * s, Rs, (0.07 * s, 0.055 * s, 0.07 * s), nu, 5, fur)
    # head: fur ball, pink heart-ish face plate, muzzle, cheek fluff, crest
    Q += _ellip(hc, Rh, (0.08 * s, 0.075 * s, 0.076 * s), nu + 2, 8, fur,
                colfn=lambda i, j, cl: fur_l if (cl[2] > 0.02 and abs(cl[0]) > 0.045 and cl[1] < 0.0) else fur)
    Q += _ellip(hc + Rh @ np.array([0.0, -0.006, 0.047]) * s, Rh, (0.058 * s, 0.06 * s, 0.036 * s), nu, 6, pal['face'], mat='skin')
    Q += _ellip(hc + Rh @ np.array([0.0, -0.032, 0.074]) * s, Rh, (0.032 * s, 0.024 * s, 0.022 * s), 8, 5, pal['face_l'], mat='skin')
    for sx in (-1, 1):                                                       # brow ridge (worried = inner ends up)
        a = hc + Rh @ np.array([sx * 0.012, 0.033 + 0.009 * g('brow'), 0.079]) * s; b = hc + Rh @ np.array([sx * 0.042, 0.029 - 0.004 * g('brow'), 0.071]) * s
        Q += _limb(a, b, 0.006 * s, 0.005 * s, hd.shade(pal['face'], 0.82), n=4, m=1, mat='skin')
    Q += _ellip(hc + Rh @ np.array([0.0, 0.062, -0.012]) * s, Rh @ hd.Rx(-0.3), (0.036 * s, 0.022 * s, 0.03 * s), 8, 4, fur)      # soft fluffy tuft on top
    Q += _limb(hc + Rh @ np.array([0.0, 0.072, 0.0]) * s, hc + Rh @ np.array([0.004, 0.094, 0.018]) * s, 0.012 * s, 0.004 * s, fur, n=5, m=1)
    # ears (pink, droop rotates them down and back)
    for sx in (-1, 1):
        Re = Rh @ hd.Rz(sx * (0.25 + 0.7 * g('ear'))) @ hd.Ry(-sx * 0.35)
        Q += _ellip(hc + Rh @ np.array([sx * 0.079, 0.012 - 0.01 * g('ear'), 0.0]) * s, Re, (0.011 * s, 0.022 * s, 0.019 * s), 7, 4, pal['ear'], mat='skin')
    # eyes, nose, mouth (flat decals on the face plate)
    fn = lambda sx: Rh @ hd.nz(np.array([sx * 0.32, 0.08, 1.0]))
    eyes = []
    for sx in (-1, 1):
        ec = hc + Rh @ np.array([sx * 0.025, 0.011, 0.0815]) * s; eyes.append(ec)
        _eye(Q, ec, fn(sx), Rh @ np.array([0, 1.0, 0]), 0.0135 * s, 0.0155 * s, g('eye'), P.get('shut', 'sleep'), g('look'), sx, pal.get('hi', EYE_HI))
    nzv = Rh @ np.array([0, 0.15, 1.0])
    for sx in (-1, 1): Q += hd.decal(hc + Rh @ np.array([sx * 0.0065, -0.024, 0.0955]) * s, nzv, Rh @ np.array([0, 1.0, 0]), 0.004 * s, 0.003 * s, (90, 40, 40))
    mc = hc + Rh @ np.array([0.0, -0.046, 0.088]) * s; mn = Rh @ hd.nz(np.array([0, -0.4, 1.0])); mu = Rh @ np.array([1.0, 0, 0]); mv = hd.nz(np.cross(mn, mu))
    sml = g('smile'); op = g('mouth')
    if op > 0.08:
        m = 8; pts = [mc + mu * 0.011 * s * math.cos(2 * PI * k / m) + mv * (0.004 + 0.008 * op) * s * (math.sin(2 * PI * k / m) - 0.4 * sml) + mn * 0.002 for k in range(m)]
        _poly(Q, pts, MOUTH)
    else:
        m = 6; w = 0.0016 * s
        top = [mc + mu * 0.012 * s * (2 * i / m - 1) + mv * (0.006 * s * sml * ((2 * i / m - 1) ** 2) - 0.002 * s * sml) + mn * 0.002 for i in range(m + 1)]
        for a0, a1 in zip(top, top[1:]): _poly(Q, [a0, a1, a1 - mv * w, a0 - mv * w], MOUTH)
    # plush attach (decides the hand targets for hug / chin / show)
    px = None; mode = P.get('plush')
    if mode: px = plush_xf(mode, chest, Rs, Rh, hc, R0, s)
    hands = {}
    for side, sx in (('r', 1), ('l', -1)):
        sh = chest + Rs @ np.array([sx * 0.066, -0.005, -0.004]) * s
        tgt = L(g(side + 'h'))
        if px is not None and mode in ('hug', 'chin'):
            fr_ = P.get(side + 'free', 0.0)                                  # 0 = round the plush, 1 = at its own target (reach, touch the floor)
            tgt = px[0] + Rs @ np.array([sx * 0.042, 0.012, 0.042]) * s
            if fr_ > 0: tgt = tgt + (L(g(side + 'h')) - tgt) * fr_
        if px is not None and mode == 'show' and sx > 0:
            tgt = px[0] + px[1] @ np.array([-0.06, -0.045, 0.0]) * s
        pole = R0 @ np.asarray(g(side + 'e'), float) if not (px is not None and mode in ('hug', 'chin') and P.get(side + 'free', 0.0) < 0.5) else Rs @ np.array([sx * 1.0, -0.3, -0.2])
        el, wr = hd.ik2(sh, tgt, L_ARM[0] * s, L_ARM[1] * s, pole)
        Q += _ellip(sh, Rs, (0.026 * s, 0.026 * s, 0.026 * s), 7, 4, fur)
        Q += _limb(sh, el, 0.022 * s, 0.019 * s, fur); Q += _limb(el, wr, 0.019 * s, 0.016 * s, fur)
        d = hd.nz(wr - el); u_, v_ = hd.frame_for(d, Rs @ np.array([0, 0, 1.0]))
        Rhand = np.stack([u_, d, v_], 1)
        Q += _ellip(wr + d * 0.016 * s, Rhand, (0.017 * s, 0.022 * s, 0.013 * s), 7, 4, pal['hand'], mat='skin')
        hands[side] = wr + d * 0.016 * s
    # legs
    for side, sx in (('r', 1), ('l', -1)):
        hj = hip + R0 @ hd.Ry(g('sy')) @ np.array([sx * 0.045, -0.005, 0.01]) * s
        an = L(g(side + 'f')); pole = R0 @ np.asarray(g(side + 'k'), float)
        kn, an2 = hd.ik2(hj, an, L_LEG[0] * s, L_LEG[1] * s, pole)
        Q += _limb(hj, kn, 0.027 * s, 0.021 * s, fur); Q += _limb(kn, an2, 0.02 * s, 0.016 * s, fur)
        fd = R0 @ hd.nz(np.asarray(g(side + 'fd'), float)); u_, v_ = hd.frame_for(fd, R0 @ np.array([0, 1.0, 0]))
        Rf = np.stack([np.cross(u_, fd), u_, fd], 1)
        Q += _ellip(an2 + fd * 0.022 * s - R0 @ np.array([0, 0.008, 0]) * s, Rf, (0.017 * s, 0.012 * s, 0.033 * s), 7, 4, pal['hand'], mat='skin')
    # short stubby macaque tail
    lift, wag = g('tail'); tb = hip + Rs @ np.array([0.0, 0.0, -0.066]) * s; pts = [tb]
    for k in range(3):
        a = lift * (k + 1) / 3; d = Rs @ hd.Ry(wag * (k + 1) / 3) @ np.array([0.0, math.sin(a), -math.cos(a)])
        pts.append(pts[-1] + d * 0.014 * s)
    for k, (a, b) in enumerate(zip(pts, pts[1:])): Q += _limb(a, b, (0.014 - 0.003 * k) * s, (0.011 - 0.003 * k) * s, fur_d, n=5, m=1)
    info = dict(head=hc, eyes=eyes, chest=chest, hands=hands, plush=px, R0=R0, Rs=Rs, Rh=Rh, hip=hip, head_r=0.1 * s)
    return Q, info
