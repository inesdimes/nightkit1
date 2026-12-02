"""QUEST EGG / GOREV YUMURTASI - the full episode (Insert Disc 2, 1 Dec 2026). Horizontal 16:9 PS1, ~4:30.
Brief: briefs/quest_egg.md. Assets: examples/quest_egg_assets.py (A). The three approved preview pieces (open, gate, hatch) and the
shared helpers live in examples/quest_egg.py (Q); this file adds the rest of the story and builds the reel + sound.
No narrator: picture, PS1 HUD (quest cards, objective tracker) and RPG text boxes for the merchant. The knight is a silent hero.

  open     0:00  the egg snaps back (CANNOT DROP), the gate's brake lets go, a giant shadow, the title       (Q, approved)
  flash    0:10  EARLIER THAT DAY: he finds the egg on the bridge (RETURN TO OWNER), sets it down, it returns
               - back to now: two clicks from the shell
  merchant 0:50  the merchant claims the egg, locks it in his crate, it comes back: the lie is out; the shadow, he flees
  bird     1:40  the mother lands; shield up; two calls, two clicks; shield down; the bell scares her off
  gate     2:28  one person can still duck under; he turns back with the egg (one shot)                       (Q, approved)
  after    2:39  the gate is shut behind him; objective FAILED, RETURN TO OWNER
  span     2:51  the broken span: the shield bridges the gap
  give     3:27  hand, egg and beak in one frame; the egg stays put: QUEST COMPLETE; he takes off his helmet
  hatch    4:01  the chick, the helmet, BABYSIT, ACCEPT                                                      (Q, approved)
  end      4:16  pull back, night, the babysitting timer
Render: TEST=flash:3,merchant:10 python examples/quest_egg_episode.py  (stills)
        python tools/render_seq.py examples/quest_egg_episode.py --prefix qe --project quest_egg --speed 1.0 --seqs s1,s2,s3,s4,s5
"""
import os, sys, math, json, subprocess
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path[:0] = [ROOT, HERE]
import quest_egg as Q
import quest_egg_assets as A
from nightkit import hd, fx, sfx, font, look, motion, post
from nightkit.audio import Sound

Q.KNIGHT_SHIELD = True
PI, TAU, V, FPS, W, H, S = Q.PI, Q.TAU, Q.V, Q.FPS, Q.W, Q.H, Q.S
sm, seg01, ss, lerpv, keys, kf, yaw_to, xform = Q.sm, Q.seg01, Q.ss, Q.lerpv, Q.keys, Q.kf, Q.yaw_to, Q.xform
hold_pose, egg_hold_c, egg_at, walk_keys, to_screen, card, KN = Q.hold_pose, Q.egg_hold_c, Q.egg_at, Q.walk_keys, Q.to_screen, Q.card, Q.KN
OUT = Q.OUT; ROOT = Q.ROOT
WHT, GLD = Q.WHT, Q.GLD
RED = (232, 130, 111); GRY = (150, 150, 150)

# ------------------------------------------------------------------ pose smoothing (body_qa 1 Dec: hand / head targets snapped at state changes)
# frame_final renders the new pieces once per history sample with _CAP set (no faces, no render, poses only), then once for real:
# every character call averages its hand + head targets with the last 0.2 s in BODY-local coordinates, so walking never lags.
_CAP = None; _HIST = None; _IDX = [0]; _W = (0.30, 0.25, 0.20, 0.15, 0.10)
def _hand_local(P, key):
    base = V(P.get('base', (0, 0, 0)), float); yaw = P.get('yaw', 0.0)
    v = P.get(key + '_w')
    if v is None: v = rest_hands(base, yaw)[0 if key == 'rh' else 1]
    return hd.Ry(yaw).T @ (V(v, float) - base)
def _head(P):
    h = P.get('head', (0.0, 0.0, 0.0)); return V(h if isinstance(h, (tuple, list, np.ndarray)) else (h, 0.0, 0.0), float)
def SM(P):
    """record (capture pass) or smooth (real pass) one character pose; returns True on the capture pass"""
    if _CAP is not None:
        _CAP.append(dict(P)); RW = hd.Ry(P.get('yaw', 0.0)); b = V(P.get('base', (0, 0, 0)), float)
        P['_RW'] = RW; P['_chest'] = b + V((0, 1.3, 0)); P['_head'] = b + V((0, 1.7, 0)); P['_rpalm'] = V((0, 0, 1.0)); return True
    if _HIST:
        i = _IDX[0]; _IDX[0] += 1
        samples = [(w, h[i]) for w, h in zip(_W[1:], _HIST) if i < len(h)]
        if samples:
            tot = _W[0] + sum(w for w, _ in samples); base = V(P.get('base', (0, 0, 0)), float); R = hd.Ry(P.get('yaw', 0.0))
            for key in ('rh', 'lh'):
                acc = _hand_local(P, key) * _W[0] + sum(w * _hand_local(h, key) for w, h in samples)
                new = base + R @ (acc / tot)
                if P.get(key + '_w') is not None or float(np.linalg.norm(new - (base + R @ _hand_local(P, key)))) > 0.01: P[key + '_w'] = new
            P['head'] = tuple((_head(P) * _W[0] + sum(w * _head(h) for w, h in samples)) / tot)
    return False
def KNX(P, helmet_on=True, back=True):
    if SM(P): return []
    return (KN(P) if back else A.knight(P, helmet_on=helmet_on)) if helmet_on else A.knight(P, helmet_on=False)
def MER(P):
    if SM(P): return []
    return A.merchant(P)
def render(*a, **k):
    if _CAP is not None: return None, None
    return Q.render(*a, **k)
def shadow(P, r=0.34, y=0.006): return A.contact_shadow(P['base'][0], P['base'][2], r, r * 0.6, y=P['base'][1] + y)
def rest_hands(base, yaw):
    R = hd.Ry(yaw); return V(base, float) + R @ V((0.27, 0.86, 0.06)), V(base, float) + R @ V((-0.27, 0.86, 0.06))
def wide_hands(P, c, R, k):
    """hands on the outside of the shell (hold_pose's grip sits ~2 cm inside the egg's widest ring): for reaches and handoffs"""
    if k <= 0: return P
    P['rh_w'] = lerpv(V(P['rh_w'], float), c + R @ V((0.35, -0.06, -0.10)), k); P['lh_w'] = lerpv(V(P['lh_w'], float), c + R @ V((-0.35, -0.06, -0.10)), k)
    P['rpole_c'] = tuple(lerpv(V((0.5, -0.3, -1.0)), V((1.0, -0.5, -0.4)), k)); P['lpole_c'] = tuple(lerpv(V((-0.5, -0.3, -1.0)), V((-1.0, -0.5, -0.4)), k))
    return P
def carry(base, yaw, lift=0.0, **kw):
    c = egg_hold_c(base, yaw, lift); P = hold_pose(base, yaw, c, **kw); return P, c
def bird_fly(p, yaw, t, pitch=0.12, rate=1.6, bank=0.0):
    """the mother in flight: wings beating (A.rock_bird's wing spread), body pitched forward, centred on p"""
    w_ = 0.62 + 0.38 * math.sin(t * TAU * rate)
    Qb = A.rock_bird((0, 0, 0), 0.0, wings=w_, bow=0.15, call=0.0)
    c = V((0, 1.16, 0)); R = hd.Ry(yaw) @ hd.Rz(bank) @ hd.Rx(pitch)
    return xform(Qb, c, R, V(p, float) - c)
def straw(c, n=26, seed=3):
    """a scrap of nest: a few straws in a ring under the egg"""
    q = []; c = V(c, float)
    for i in range(n):
        a = i * 2.39996 + seed; r = 0.20 + 0.07 * ((i * 7) % 3)
        p = c + V((r * math.cos(a), 0.015 + 0.01 * (i % 3), r * math.sin(a)))
        e = p + V((0.16 * math.cos(a + 1.3), 0.02, 0.16 * math.sin(a + 1.3)))
        q += hd.limb(p, e, 0.014, 0.010, ((196, 168, 96), (170, 140, 80), (210, 186, 120))[i % 3], n=4, m=1)
    return q
def lying_feather(root, tip, col=None):
    q = []; A.feather(q, V(root, float), V(tip, float), 0.11, V((0, 1, 0)), col or A.FEATHERS[3]); return q

# ------------------------------------------------------------------ HUD: objective list + RPG text box
def objectives(d, t, t_in, rows, t_out=1e9):
    """top-left objective list; rows = [(text, colour, strike_from, sub)] - strike_from: time the row gets crossed out (or None)"""
    if not (t_in <= t < t_out): return
    k = ss(t, t_in, t_in + 0.25) * (1 - ss(t, t_out - 0.25, t_out)); x = int(-560 + 620 * k); y = 64; sc = 4
    wmax = max(max(font.width(r[0], sc), font.width(r[3], 3) if r[3] else 0) for r in rows) + 64; hgt = 20 + sum(44 + (36 if r[3] else 0) for r in rows)
    d.rectangle((x - 12, y - 14, x + wmax, y + hgt - 10), fill=(22, 28, 36), outline=GLD, width=3)
    yy = y
    for text, col, strike, sub in rows:
        on = strike is not None and t >= strike
        cc = GRY if on else col
        d.polygon([(x + 4, yy + 14), (x + 14, yy + 4), (x + 24, yy + 14), (x + 14, yy + 24)], fill=cc)
        font.text(d, text, x + 40, yy, cc, sc)
        if on:
            u = ss(t, strike, strike + 0.35); w_ = int(font.width(text, sc) * u)
            d.rectangle((x + 36, yy + 12, x + 40 + w_, yy + 17), fill=RED)
        yy += 44
        if sub:
            font.text(d, sub, x + 40, yy - 6, (232, 130, 111) if not on else GRY, 3); yy += 36
CPS = 26.0
def dialog(im, d, t, t0, t1, name, text):
    """PS1 RPG text box at the bottom: name tag, typed text (| = new line), a blinking arrow when done"""
    if not (t0 <= t < t1): return
    k = ss(t, t0, t0 + 0.12) * (1 - ss(t, t1 - 0.12, t1))
    if k < 0.05: return
    x0, x1, y0, y1 = 300, 1620, 806, 1010; mid = (y0 + y1) / 2; hh = (y1 - y0) / 2 * k
    a, b = int(mid - hh), int(mid + hh)
    d.rectangle((x0, a, x1, b), fill=(16, 22, 48), outline=(226, 220, 200), width=6)
    if b - a > 26: d.rectangle((x0 + 10, a + 10, x1 - 10, b - 10), outline=(90, 100, 150), width=2)
    if k < 0.95: return
    if name:
        nw = font.width(name, 4) + 40
        d.rectangle((x0 + 30, y0 - 46, x0 + 30 + nw, y0 + 4), fill=(16, 22, 48), outline=GLD, width=4)
        font.text(d, name, x0 + 50, y0 - 32, GLD, 4)
    n = int((t - t0 - 0.12) * CPS); lines = text.split('|'); shown = 0
    for i, ln in enumerate(lines):
        part = ln[:max(0, n - shown)]; shown += len(ln)
        if part: font.text(d, part, x0 + 50, y0 + 44 + i * 58, WHT, 6)
    if n >= len(text.replace('|', '')) and int(t * 3) % 2 == 0:
        d.polygon([(x1 - 70, y1 - 52), (x1 - 46, y1 - 52), (x1 - 58, y1 - 38)], fill=GLD)
def blip_times(t0, text):
    out = []; i = 0
    for ch in text.replace('|', ''):
        if ch not in ' .' and i % 2 == 0: out.append(t0 + 0.12 + i / CPS)
        if ch == '.': out.append(t0 + 0.12 + i / CPS)
        i += 1
    return out

def glitch(arr, k, seed=0):
    """VHS rewind look: rows shifted, scanlines, washed colours (k 0..1)"""
    if k <= 0: return arr
    a = arr.copy(); h_ = a.shape[0]; rng = np.random.default_rng(seed)
    for _ in range(int(14 * k)):
        y0 = int(rng.uniform(0, h_ - 40)); hh = int(rng.uniform(8, 60)); sh = int(rng.uniform(-90, 90) * k)
        a[y0:y0 + hh] = np.roll(a[y0:y0 + hh], sh, axis=1)
    a[::4] *= 1 - 0.35 * k
    a = a * (1 - 0.4 * k) + a.mean(axis=2, keepdims=True) * 0.4 * k + 30 * k
    return a
def vhs_label(d, txt, t, t0, t1):
    if t0 <= t < t1 and int((t - t0) * 2.5) % 2 == 0:
        font.text(d, txt, 90, 980, (250, 250, 250), 5)
for _s in ('EARLIER THAT DAY', 'REACH THE CITY GATE', 'BEFORE SUNSET', 'RETURN TO OWNER', 'OWNER: ???', 'GATE CLOSES AT SUNSET',
           'MERCHANT', 'FAILED', 'BABYSIT', 'DAY 1', 'INSERT DISC 2', 'NOW'):
    font.check(_s)

# ================================================================== FLASH: earlier that day, on the Thornwood bridge (0:10)
def deck(x): return Q._fp().deck_y(x)
EGG_F = V((-1.4, deck(-1.4) + 0.37, -0.74)); F_GRADE = (1.06, 1.0, 0.84)
F_STOP = 5.6; F_LOOK = (7.6, 10.8); F_STEP = (11.0, 12.2); F_CROUCH = (12.6, 13.6); F_LIFT = (14.0, 15.2); F_CARD = 15.8
F_PUT = (19.4, 20.4); F_REL = 20.6; F_UP = (21.0, 21.8); F_TURN = (21.8, 22.4); F_WALK = (22.4, 23.4); F_GONE = 23.0; F_BACK = (23.5, 23.95)
F_SHRUG = 26.0; F_ON = 27.2; F_FF = 31.0; F_NOW = 32.0
F_CLICK = (34.1, 34.45); F_EAR = (34.9, 35.6); F_EAR_DN = (37.0, 37.6); F_LOOKB = (37.8, 38.8); F_GO = 39.4; F_END = 40.6
F_B2 = V((-1.4, 0, -0.2))
def f_base(x, z): return V((x, deck(x), z))
def f_knight(t):
    """(P, egg faces) on the bridge"""
    if t < F_STEP[0]:
        x = kf(t, [(0.8, 4.0), (F_STOP, -0.95)], ease=lambda u: u); base = f_base(x, 0.05); yaw = -PI / 2
        walking = 0.8 < t < F_STOP
        hy = kf(t, [(F_STOP - 0.4, 0.0), (F_STOP, -0.9), (F_LOOK[0], -0.9), (F_LOOK[0] + 0.7, 1.0), (F_LOOK[0] + 1.6, 1.0), (F_LOOK[0] + 2.3, -1.2),
                    (F_LOOK[1] - 0.6, -1.2), (F_LOOK[1], -0.8)])
        P = dict(base=tuple(base), yaw=yaw, head=(hy, -0.35 * ss(t, F_STOP - 0.4, F_STOP), 0.0), eyes='open', mouth='smile' if t < F_STOP else 'o',
                 brow=-0.3 if t > F_STOP else 0.0)
        if walking: P.update(walk=(x - 4.0) * -8.0, stride=0.34, lift=0.1)
        return P, egg_at(EGG_F, 0.4)
    if t < F_PUT[0] - 0.01 or t >= F_PUT[0]:
        pass
    # step over to the egg, crouch, pick it up, stand; later put it back down
    b_ = keys(t, [(F_STEP[0], (-0.95, 0.05)), (F_STEP[1], (F_B2[0], F_B2[2]))]); base = f_base(b_[0], b_[1])
    yaw = kf(t, [(F_STEP[0], -PI / 2), (F_STEP[1], -PI), (F_UP[1], -PI), (F_TURN[1], -PI / 2)])
    R = hd.Ry(yaw)
    cr = ss(t, *F_CROUCH) * (1 - ss(t, F_LIFT[0] + 0.3, F_LIFT[1])) + ss(t, *F_PUT) * (1 - ss(t, *F_UP))
    hold = egg_hold_c(base, yaw)
    if t < F_TURN[1] or t < F_WALK[0]:
        if t < F_LIFT[0]:
            c = EGG_F; hands = ss(t, F_CROUCH[0] + 0.3, F_CROUCH[1] + 0.2)
        elif t < F_PUT[0]:
            c = lerpv(EGG_F, hold, ss(t, *F_LIFT)); hands = 1.0
        elif t < F_REL:
            c = lerpv(hold, EGG_F, ss(t, F_PUT[0], F_PUT[1])); hands = 1.0
        else:
            c = EGG_F; hands = 1 - ss(t, F_REL, F_REL + 0.4)
        P = hold_pose(base, yaw, c, crouch=0.48 * cr, lean=0.12 + 0.5 * cr, eyes='open', mouth='neutral', brow=-0.2,
                      head=(0.0, -0.6 * cr - 0.25 + 0.1 * ss(t, F_LIFT[1], F_CARD), 0.0))
        if hands < 1:
            rr, ll = rest_hands(base, yaw)
            P['rh_w'] = lerpv(rr, P['rh_w'], hands); P['lh_w'] = lerpv(ll, P['lh_w'], hands)
        if F_LIFT[1] < t < F_PUT[0]:                                     # holding it: puzzled look at the card, at the egg, around
            P['head'] = (kf(t, [(F_CARD + 1.5, 0.0), (F_CARD + 2.2, 0.6), (F_CARD + 3.0, 0.6), (F_PUT[0] - 0.4, 0.0)]), -0.25, 0.12 * ss(t, F_CARD, F_CARD + 0.5))
            P['mouth'] = 'o' if t < F_CARD + 1.2 else 'neutral'; P['brow'] = -0.4
        eg = egg_at(c, 0.4) if t < F_GONE else []
        if t >= F_REL: eg = Q.respawn_out(egg_at(EGG_F, 0.4), t, F_GONE, life=0.45)
        if t >= F_TURN[0] and t < F_WALK[0]:
            rr, ll = rest_hands(base, yaw); P['rh_w'], P['lh_w'] = rr, ll
        return P, eg
    # walk on two steps, the egg comes back into his hands; look down, look back, shrug, walk on
    x = kf(t, [(F_WALK[0], F_B2[0]), (F_WALK[1], -2.05), (F_ON, -2.05), (F_FF + 0.6, -6.6)], ease=lambda u: u)
    z = kf(t, [(F_WALK[0], F_B2[2]), (F_WALK[1], -0.05)])
    base = f_base(x, z); yaw = -PI / 2; hold = egg_hold_c(base, yaw)
    walking = t < F_WALK[1] or t > F_ON
    P = hold_pose(base, yaw, hold, eyes='wide' if t < F_SHRUG else 'open', mouth='o' if t < F_SHRUG else 'neutral', brow=-0.4,
                  head=(kf(t, [(F_BACK[1] + 0.6, 0.0), (F_BACK[1] + 1.0, 0.0), (F_BACK[1] + 1.6, 1.4), (F_SHRUG - 0.3, 1.4), (F_SHRUG, 0.0)]),
                        -0.45 * ss(t, F_BACK[1], F_BACK[1] + 0.3) * (1 - ss(t, F_BACK[1] + 1.0, F_BACK[1] + 1.4)), 0.22 * ss(t, F_SHRUG, F_SHRUG + 0.3) * (1 - ss(t, F_SHRUG + 0.8, F_SHRUG + 1.2))),
                  twist=0.35 * ss(t, F_BACK[1] + 1.0, F_BACK[1] + 1.6) * (1 - ss(t, F_SHRUG - 0.3, F_SHRUG)))
    if walking: P.update(walk=-(x - F_B2[0]) * 8.0, stride=0.34, lift=0.1)
    snap = ss(t, F_BACK[0] - 0.1, F_BACK[0])
    if snap < 1:
        rr, ll = rest_hands(base, yaw); P['rh_w'] = lerpv(rr, P['rh_w'], snap); P['lh_w'] = lerpv(ll, P['lh_w'], snap)
    eg = Q.respawn_out(egg_at(EGG_F, 0.4), t, F_GONE, life=0.45) + Q.respawn_in(egg_at(hold, yaw), t, *F_BACK)
    return P, eg
def flash_frame(t):
    if t < F_NOW:
        P, eg = f_knight(t)
        lay = [Q._fp().bridge_set() if hasattr(Q._fp(), 'bridge_set') else A.stone_bridge(), KNX(P), eg, shadow(P)]
        egg_there = t < F_LIFT[0] or (F_REL <= t < F_GONE + 0.5)
        lay += [straw(V((EGG_F[0], EGG_F[1] - 0.37, EGG_F[2]))), lying_feather(EGG_F + V((0.35, -0.355, 0.10)), EGG_F + V((0.95, -0.36, 0.28)))]
        if t < F_LOOK[0]:                                              # wide: over the hump of the bridge, morning
            pos = V((-5.8, 4.3, 4.6)) + V((0.4, -0.2, -0.4)) * seg01(t, 0, F_LOOK[0]); tgt = V((0.6, 2.2, 0.0)); fov = 50
        elif t < F_CROUCH[0]:                                          # low by the egg: he looks around, nobody
            pos = V((-4.7, deck(-4.7) + 1.35, 1.0)); tgt = V((-1.1, deck(-1.1) + 0.85, -0.3)); fov = 50
        elif t < F_TURN[0]:                                            # medium: pick up, card, put down
            pos = V((-4.3, deck(-4.3) + 1.45, 0.7)); tgt = V((-1.55, deck(-1.55) + 0.75, -0.45)); fov = 50
        elif t < F_ON:                                                 # side: two steps on, it comes back; the empty straw behind him
            pos = V((-2.3, deck(-2.3) + 1.45, 3.9)); tgt = V((-1.75, deck(-1.75) + 0.85, -0.4)); fov = 54
        else:                                                          # he walks on toward the road
            pos = V((-10.0, 2.5, 2.6)); tgt = V((-3.4, 1.9, 0.0)); fov = 50
        img, cf = render(lay, pos, tgt, fov, sun_x=0.62, grade=F_GRADE)
        def ov(im, d):
            vhs_label(d, '<< EARLIER THAT DAY', t, 0.0, 3.0)
            rows = [('REACH THE CITY GATE', WHT, None, 'BEFORE SUNSET')]
            if t >= F_CARD + 0.6: rows.append(('RETURN TO OWNER', GLD, None, 'OWNER: ???'))
            objectives(d, t, 0.8, rows)
            card(im, 'return', t, F_CARD, F_PUT[0] - 0.3)
        return img, cf, ov
    # NOW: the road to the gate at sunset; two clicks from inside the shell
    yaw = PI + 0.12
    bz = kf(t, [(F_NOW, 4.55), (F_NOW + 1.6, 3.45), (F_GO, 3.45), (F_END, 2.55)], ease=lambda u: u); base = V((-0.08, 0, bz))
    running = t < F_NOW + 1.6 or t > F_GO
    ear = ss(t, *F_EAR) * (1 - ss(t, *F_EAR_DN)); R = hd.Ry(yaw)
    c = lerpv(egg_hold_c(base, yaw), base + R @ V((0.30, 1.50, 0.32)), ear)
    lb = ss(t, *F_LOOKB) * (1 - ss(t, F_GO - 0.4, F_GO))
    P = hold_pose(base, yaw, c, eyes='wide' if t > F_CLICK[0] else 'open', mouth='o' if F_CLICK[0] < t < F_EAR[1] else ('grit' if running else 'neutral'),
                  head=(-0.35 * ear + 1.1 * lb, -0.1 * ear - 0.35 * ss(t, F_CLICK[0], F_CLICK[0] + 0.2) * (1 - ss(t, *F_EAR)), -0.35 * ear),
                  twist=0.35 * lb, brow=-0.4 if t > F_CLICK[0] else 0.3, lean=0.18 if running else 0.08)
    if running: P.update(walk=-bz * 7.0, stride=0.5, lift=0.18)
    # v2: listening, the left hand goes under the shell and the left elbow out to the side (v1 folded the arm into his chest)
    P['lh_w'] = lerpv(P['lh_w'], c + R @ V((-0.08, -0.30, 0.10)), ear); P['lpalm'] = tuple(R @ lerpv(V((1, 0.25, 0)), V((0.3, 1, 0)), ear))
    P['lpole_c'] = tuple(lerpv(V((-0.5, -0.3, -1.0)), V((-1.0, -0.3, 0.4)), ear))
    ew = Q.wobble(t, F_CLICK[0], 0.10) @ Q.wobble(t, F_CLICK[1], 0.10)
    lay = Q.gate_layers(0.83, 1.0) + [KNX(P), egg_at(c, yaw, tumble=ew), shadow(P)]
    if t < F_EAR[0]:
        pos = V((3.2, 1.6, 1.0)); tgt = V((-0.1, 1.2, 3.5)); fov = 50
    else:
        pos = V((1.6, 1.75, 1.35)); tgt = V((-0.12, 1.5, 3.3)); fov = 40
    img, cf = render(lay, pos, tgt, fov, sun_x=0.86)
    def ov(im, d):
        objectives(d, t, F_NOW, [('REACH THE CITY GATE', WHT, None, 'GATE CLOSES AT SUNSET'), ('RETURN TO OWNER', GLD, None, 'OWNER: ???')])
    return img, cf, ov
def flash_post(arr, t):
    if t < F_NOW:                                                      # a memory: sepia, soft vignette
        lum = arr.mean(axis=2, keepdims=True); arr = arr * 0.45 + lum * 0.55 * V((1.12, 1.0, 0.78), np.float32)
        yy, xx = np.mgrid[0:arr.shape[0], 0:arr.shape[1]]; r = ((xx / arr.shape[1] - 0.5) ** 2 + (yy / arr.shape[0] - 0.5) ** 2)
        arr = arr * (1 - 0.55 * np.clip(r * 2.2 - 0.12, 0, 1))[..., None]
    if t < 0.9: arr = glitch(arr, 1 - ss(t, 0.0, 0.9), seed=int(t * 24))
    if F_FF <= t < F_NOW: arr = glitch(arr, ss(t, F_FF, F_FF + 0.4), seed=int(t * 24) + 5)
    if F_NOW <= t < F_NOW + 0.4: arr = glitch(arr, 1 - ss(t, F_NOW, F_NOW + 0.4), seed=int(t * 24) + 9)
    return arr
def flash_ov2(d, t):
    if F_FF <= t < F_NOW: font.text(d, '>> NOW', 90, 980, (250, 250, 250), 5)

# ================================================================== MERCHANT: the egg is "his" (0:50)
DZ = 2.6                                                              # the merchant's spot: on the road, a little way out from the gate
M_POS = V((1.95, 0.0, 1.45 + DZ)); CRATE = V((3.0, 0.0, 1.05 + DZ)); CRATE_YAW = -0.35; K_M = V((0.35, 0.0, 2.05 + DZ)); CRATE_SC = 1.35
M_ARRIVE = 4.0; M_NOTICE = 3.0; M_WALK = (6.0, 7.2); M_MEET = V((1.18, 0.0, 1.85 + DZ))
M_TURN_P = V((2.25, 0.0, 1.55 + DZ)); M_BACK_P = V((1.75, 0.0, 1.6 + DZ))
M_HAND = (21.6, 23.0); M_TAKE = 0.6; M_KYAW = yaw_to(K_M, M_MEET) - 0.3; M_GIVE_END = K_M + hd.Ry(M_KYAW) @ V((0.0, 1.22, 0.75)); M_TURN = (23.4, 24.2); M_PUT = (25.0, 26.4); M_LID = (26.6, 27.2); M_PAT = (27.6, 28.0)
M_BACK = (28.4, 29.0); M_KGO = (31.6, 32.6); M_GONE = 34.6; M_RET = (35.1, 35.6)
M_CTURN = (36.9, 37.8); M_OPEN = (37.9, 38.6); M_CBACK = (39.1, 39.7); M_CARD = 38.7; M_SCREECH = 45.2; M_SHADOW = (45.5, 46.7); M_PASS = (45.35, 46.9); M_FLEE = (47.2, 49.6); M_END = 50.0
M_LINES = [(7.3, 11.4, 'MERCHANT', 'AH, THERE IT IS! MY EGG!'), (11.6, 16.4, 'MERCHANT', 'IT ROLLED OFF MY CART|THIS MORNING.'),
           (16.8, 21.2, 'MERCHANT', "I'LL TAKE IT FROM HERE, SIR."), (28.9, 31.1, 'MERCHANT', 'PLEASURE DOING BUSINESS!'),
           (39.6, 43.4, 'MERCHANT', "...IT'S A VERY LOYAL EGG."), (43.5, 45.0, 'KNIGHT', '...'), (46.9, 48.3, 'MERCHANT', 'NOPE!')]
EGG_CRATE = CRATE + V((0.0, 0.41, 0.0)); EGG_SIDE = hd.Ry(CRATE_YAW) @ hd.Rz(PI / 2)       # lying on its side in the crate
def scaled(Qf, c, s_):
    c = V(c, float); out = []
    for q in Qf:
        g = dict(q); g['p'] = [tuple(c + (V(p) - c) * s_) for p in q['p']]; g['c'] = c + (V(q['c']) - c) * s_; out.append(g)
    return out
def crate_faces(opening): return scaled(A.crate(CRATE, CRATE_YAW, opening=opening), CRATE, CRATE_SC)
def egg_in_crate(): return egg_at(EGG_CRATE, 0.0, tumble=EGG_SIDE)
def m_gate(t): return 0.82 - 0.08 * seg01(t, 0, M_END)
def m_knight(t):
    if t < M_ARRIVE + 0.2:
        bz = kf(t, [(0.0, 8.6), (M_ARRIVE, K_M[2])], ease=lambda u: u); bx = kf(t, [(0.0, 0.0), (M_ARRIVE, K_M[0])], ease=lambda u: u)
        base = V((bx, 0, bz)); yaw = PI + 0.05
        P, c = carry(base, yaw, walk=-bz * 7.0, stride=0.46, lift=0.16, lean=0.16, mouth='grit', eyes='open')
        return P, egg_at(c, yaw), c
    yaw = kf(t, [(M_ARRIVE, PI + 0.05), (M_ARRIVE + 0.8, yaw_to(K_M, M_MEET) - 0.3), (M_KGO[0], yaw_to(K_M, M_MEET) - 0.3), (M_KGO[1], PI + 0.1),
                 (M_RET[1] + 0.8, PI + 0.1), (M_RET[1] + 2.4, yaw_to(K_M, M_MEET) - 0.3), (M_SCREECH, yaw_to(K_M, M_MEET) - 0.3), (M_SCREECH + 0.5, 0.4)])
    bpos = keys(t, [(M_KGO[1], (K_M[0], K_M[2])), (M_GONE + 0.4, (0.15, 1.25 + DZ)), (M_RET[1] + 0.6, (0.15, 1.25 + DZ))], ease=lambda u: u)
    base = V((bpos[0], 0, bpos[1])); R = hd.Ry(yaw)
    walking = M_KGO[1] < t < M_GONE + 0.4
    hold = egg_hold_c(base, yaw)
    hand_u = ss(t, *M_HAND)
    has_egg = t < M_HAND[1] or t >= M_RET[0]
    kw = dict(eyes='open', mouth='neutral', brow=-0.1)
    hy = 0.0
    if t < M_HAND[0]:
        hy = kf(t, [(M_LINES[0][0], 0.0), (M_LINES[1][0] + 0.8, 0.0), (M_LINES[1][0] + 1.4, 0.0)])
        kw['head'] = (0.0, -0.45 * ss(t, M_LINES[1][0] + 1.2, M_LINES[1][0] + 1.7) * (1 - ss(t, M_LINES[2][0], M_LINES[2][0] + 0.5)), 0.0)
        kw['brow'] = -0.35
    if t < M_HAND[1]:
        give = base + R @ V((0.0, 1.22, 0.75))
        c = lerpv(hold, give, hand_u)
        P = hold_pose(base, yaw, c, lean=0.10 + 0.12 * hand_u, **kw)
        wide_hands(P, c, R, ss(t, M_HAND[0] - 0.6, M_HAND[0] + 0.3))
        return P, egg_at(c, yaw), c
    if t < M_RET[0]:                                                   # empty hands
        rr, ll = rest_hands(base, yaw); give = base + R @ V((0.0, 1.22, 0.75))
        u = ss(t, M_HAND[1], M_HAND[1] + 0.5)
        P = hold_pose(base, yaw, give, **kw); wide_hands(P, give, R, 1.0)
        P['rh_w'] = lerpv(P['rh_w'] + R @ V((0, 0, -0.12)) * u, rr, u); P['lh_w'] = lerpv(P['lh_w'] + R @ V((0, 0, -0.12)) * u, ll, u)
        if u < 1: P['rpole_c'] = tuple(lerpv(V(P['rpole_c']), V((0.5, -0.3, -1.0)), u)); P['lpole_c'] = tuple(lerpv(V(P['lpole_c']), V((-0.5, -0.3, -1.0)), u))
        else: P.pop('rpole_c'); P.pop('lpole_c')
        P['mouth'] = 'smile' if t > M_BACK[1] else 'neutral'
        if walking: P.update(walk=-(bpos[1] - K_M[2]) * 8.0 + (bpos[0] - K_M[0]) * 3.0, stride=0.34, lift=0.1)
        return P, [], None
    snap = ss(t, M_RET[0] - 0.1, M_RET[0])
    P = hold_pose(base, yaw, hold, eyes='wide' if t < M_OPEN[1] else 'half', mouth='o' if t < M_RET[1] + 1.0 else 'neutral',
                  brow=-0.4 if t < M_RET[1] + 1.4 else 0.7, head=(0.0, -0.5 * ss(t, M_RET[1], M_RET[1] + 0.3) * (1 - ss(t, M_RET[1] + 1.2, M_RET[1] + 1.8)), 0.0))
    if t >= M_SCREECH:
        P['head'] = (0.0, 0.5 * ss(t, M_SCREECH, M_SCREECH + 0.3), 0.0); P['eyes'] = 'wide'; P['mouth'] = 'o'; P['brow'] = -0.4
    if snap < 1:
        rr, ll = rest_hands(base, yaw); P['rh_w'] = lerpv(rr, P['rh_w'], snap); P['lh_w'] = lerpv(ll, P['lh_w'], snap)
    return P, Q.respawn_in(egg_at(hold, yaw), t, *M_RET), hold
def m_merchant(t, k_egg):
    """(faces, egg faces in his hands / crate)"""
    if t < M_WALK[0]:                                                  # packing up at his crate, then he spots the egg
        yaw = kf(t, [(0.0, yaw_to(M_POS, CRATE)), (M_NOTICE, yaw_to(M_POS, CRATE)), (M_NOTICE + 0.6, yaw_to(M_POS, K_M))])
        base = M_POS
        P = dict(base=tuple(base), yaw=yaw, lean=0.25 * (1 - ss(t, M_NOTICE, M_NOTICE + 0.5)), mouth='smile' if t > M_NOTICE + 1.0 else 'neutral',
                 eyes='wide' if t > M_NOTICE + 0.6 else 'half', brow=-0.4 if t > M_NOTICE + 0.6 else 0.0, head=(0.0, -0.3 * (1 - ss(t, M_NOTICE, M_NOTICE + 0.4)), 0.0))
        if t < M_NOTICE + 0.3:
            P['rh_w'] = CRATE + V((-0.25, 0.56, 0.1)); P['lh_w'] = CRATE + V((-0.15, 0.56, -0.2))
        return MER(P), []
    bp = keys(t, [(M_WALK[0], (M_POS[0], M_POS[2])), (M_WALK[1], (M_MEET[0], M_MEET[2])), (M_TURN[0], (M_MEET[0], M_MEET[2])),
                  (M_TURN[1], (M_TURN_P[0], M_TURN_P[2])), (M_BACK[0], (M_TURN_P[0], M_TURN_P[2])), (M_BACK[1], (M_BACK_P[0], M_BACK_P[2])),
                  (M_CTURN[0], (M_BACK_P[0], M_BACK_P[2])), (M_CTURN[1], (M_TURN_P[0], M_TURN_P[2])), (M_CBACK[0], (M_TURN_P[0], M_TURN_P[2])),
                  (M_CBACK[1], (M_BACK_P[0], M_BACK_P[2])), (M_FLEE[0], (M_BACK_P[0], M_BACK_P[2])),
                  (M_FLEE[0] + 0.6, (1.2, 2.2)), (M_FLEE[1], (0.55, -2.4))], ease=lambda u: u)
    base = V((bp[0], 0, bp[1]))
    yaw = kf(t, [(M_WALK[0], yaw_to(M_POS, M_MEET)), (M_WALK[1], yaw_to(M_MEET, K_M)), (M_HAND[1], yaw_to(M_MEET, K_M)), (M_TURN[1], yaw_to(M_TURN_P, CRATE)),
                 (M_BACK[0], yaw_to(M_TURN_P, CRATE)), (M_BACK[1], yaw_to(M_BACK_P, K_M)), (M_CTURN[0], yaw_to(M_BACK_P, K_M)), (M_CTURN[1], yaw_to(M_TURN_P, CRATE)),
                 (M_CBACK[0], yaw_to(M_TURN_P, CRATE)), (M_CBACK[1], yaw_to(M_BACK_P, K_M)), (M_FLEE[0], yaw_to(M_BACK_P, K_M)),
                 (M_FLEE[0] + 0.4, PI + 0.5), (M_FLEE[0] + 0.8, PI + 0.15)])
    walking = (M_WALK[0] < t < M_WALK[1]) or (M_TURN[0] < t < M_TURN[1]) or (M_BACK[0] < t < M_BACK[1]) or t > M_FLEE[0]         or (M_CTURN[0] < t < M_CTURN[1]) or (M_CBACK[0] < t < M_CBACK[1])
    R = hd.Ry(yaw)
    P = dict(base=tuple(base), yaw=yaw, mouth='smile', eyes='half', brow=0.0, head=(0.0, 0.0, 0.0))
    if walking:
        if t > M_FLEE[0]: g_ = ss(t, M_FLEE[0], M_FLEE[0] + 0.35); P.update(walk=t * 9.0, stride=0.12 + 0.38 * g_, lift=0.04 + 0.11 * g_)   # run ramps up, no arm pop
        else: P.update(walk=t * 5.5, stride=0.3, lift=0.08)
    eg = []
    # talking hands: open palms forward while selling the story
    talk = ss(t, M_LINES[0][0], M_LINES[0][0] + 0.4) * (1 - ss(t, M_LINES[2][1] - 0.6, M_LINES[2][1]))
    if t < M_HAND[0] - 0.2:
        g = math.sin(t * 5.0) * 0.04
        P['rh_w'] = base + R @ V((0.30, 1.02 + g, 0.30)); P['lh_w'] = base + R @ V((-0.30, 1.02 - g, 0.30))
        P['rpalm'] = tuple(R @ V((0, 1, 0.3))); P['lpalm'] = tuple(R @ V((0, 1, 0.3))); P['rpalm_local'] = P['lpalm_local'] = False
        if talk < 1:
            rr, ll = rest_hands(base, yaw); P['rh_w'] = lerpv(rr, P['rh_w'], talk); P['lh_w'] = lerpv(ll, P['lh_w'], talk)
        P['eyes'] = 'open' if t < M_LINES[1][0] else 'half'
    elif t < M_PUT[1]:                                                  # receives the egg, carries it to the crate, puts it in
        # one continuous egg path: the knight's give point -> the merchant's carry (v1 jumped ~40 cm at M_HAND[1])
        take = ss(t, M_HAND[1], M_HAND[1] + M_TAKE)
        if t < M_HAND[1]: c = k_egg
        elif t < M_PUT[0]: c = lerpv(M_GIVE_END, egg_hold_c(base, yaw), take)
        else: c = lerpv(egg_hold_c(base, yaw), EGG_CRATE, ss(t, *M_PUT))
        tum = hd.Ry(CRATE_YAW) @ hd.Rz(PI / 2 * ss(t, *M_PUT)) if t >= M_PUT[0] else None
        R = hd.Ry(yaw)
        cup_r = c + R @ V((0.25, -0.24, -0.19)); cup_l = c + R @ V((-0.25, -0.24, -0.19))     # under the shell on his side, clear of it
        if t < M_HAND[1]:
            u = ss(t, M_HAND[0] - 0.2, M_HAND[1] - 0.4)
            rr, ll = rest_hands(base, yaw)
            P.update(rgrip=0.35, lgrip=0.35, rpalm=tuple(R @ V((-0.4, 1, 0))), lpalm=tuple(R @ V((0.4, 1, 0))), rpalm_local=False, lpalm_local=False)
            P['rh_w'] = lerpv(rr, cup_r, u); P['lh_w'] = lerpv(ll, cup_l, u)
        else:
            P2 = hold_pose(base, yaw, c, lean=0.1 + 0.45 * ss(t, *M_PUT), crouch=0.15 * ss(t, *M_PUT))
            P.update({k: v for k, v in P2.items() if k not in ('base', 'yaw')}); P['mouth'] = 'smile'
            wide_hands(P, c, R, 1 - ss(t, M_PUT[1] - 0.4, M_PUT[1]))
            if take < 1:
                P['rh_w'] = lerpv(cup_r, P['rh_w'], take); P['lh_w'] = lerpv(cup_l, P['lh_w'], take)
            ey = M_KYAW + take * (((yaw - M_KYAW + PI) % TAU) - PI)               # the shell turns with the hands, no spin
            eg = egg_at(c, ey) if tum is None else egg_at(c, 0.0, tumble=tum)
    elif t < M_BACK[0]:                                                 # shuts the lid, two pats
        lean = 0.45 * (1 - ss(t, M_PAT[1], M_BACK[0]))
        pat = 0.06 * abs(math.sin(PI * seg01(t, M_PAT[0], M_PAT[1]) * 2))
        P.update(lean=lean, crouch=0.12 * (1 - ss(t, M_PAT[1], M_BACK[0])))
        P['rh_w'] = CRATE + V((-0.3, 0.72 + pat, 0.15)) if t > M_LID[0] else base + R @ V((0.2, 0.9, 0.35))
        P['lh_w'] = CRATE + V((-0.35, 0.74, -0.15)) if t > M_LID[0] else base + R @ V((-0.2, 0.9, 0.35))
        eg = egg_in_crate()
    elif t < M_OPEN[0]:
        eg = egg_in_crate() if t < M_GONE else []
        g = math.sin(t * 5.0) * 0.04 * ss(t, M_LINES[3][0], M_LINES[3][0] + 0.3) * (1 - ss(t, M_LINES[3][1] - 0.4, M_LINES[3][1]))
        if t < M_CTURN[0]:
            P['rh_w'] = base + R @ V((0.32, 1.05 + g, 0.28)); P['rpalm'] = tuple(R @ V((0, 1, 0.3))); P['rpalm_local'] = False
        if t > M_GONE: P['mouth'] = 'smile'
    else:                                                              # opens the lid: empty. sweats, excuses, runs
        P['eyes'] = 'wide'; P['mouth'] = 'o' if t < M_LINES[4][0] else 'grit'; P['brow'] = -0.6
        if t < M_SCREECH:
            # both hands lift the lid's front edge (facing the crate), let it swing over, then he turns back to the knight
            u_hold = min(m_crate_open(t), LID_HAND); rel = ss(t, M_OPEN[0] + 0.40, M_OPEN[0] + 0.75)
            rr, ll = rest_hands(base, yaw); lean = 0.32 * (1 - ss(t, M_CBACK[0] - 0.2, M_CBACK[0] + 0.3))
            if t < M_CBACK[0] + 0.1:
                P['rh_w'] = lerpv(lid_edge(u_hold, 0.26), lerpv(rr, lid_edge(0.0, 0.30) + V((0, -0.03, 0)), 0.6), rel)
                P['lh_w'] = lerpv(lid_edge(u_hold, -0.26), lerpv(ll, lid_edge(0.0, -0.30) + V((0, -0.03, 0)), 0.6), rel)
                P['rpalm'] = tuple(R @ V((0, -0.3, 1))); P['lpalm'] = tuple(R @ V((0, -0.3, 1))); P['rpalm_local'] = P['lpalm_local'] = False
                if t < M_OPEN[0] - 0.05:                                      # hands come up from the walk
                    k_ = ss(t, M_CTURN[1] - 0.2, M_OPEN[0] - 0.05); P['rh_w'] = lerpv(rr, P['rh_w'], k_); P['lh_w'] = lerpv(ll, P['lh_w'], k_)
                b_ = ss(t, M_CBACK[0] - 0.3, M_CBACK[0] + 0.1); P['rh_w'] = lerpv(P['rh_w'], rr, b_); P['lh_w'] = lerpv(P['lh_w'], ll, b_)
            elif t < M_LINES[4][0]:
                P['rh_w'] = rr; P['lh_w'] = ll
            else:
                P['rh_w'] = lerpv(rr, base + R @ V((0.26, 1.42, 0.22)), ss(t, M_LINES[4][0], M_LINES[4][0] + 0.4))
            P['lean'] = lean; P['head'] = (0.0, -0.45 * ss(t, M_OPEN[0], M_OPEN[1]) * (1 - ss(t, M_CBACK[0] - 0.1, M_CBACK[0] + 0.3)), 0.0)
        else:
            P['head'] = (0.0, 0.4 * ss(t, M_SCREECH, M_SCREECH + 0.3) * (1 - ss(t, M_FLEE[0], M_FLEE[0] + 0.3)), 0.0)
            if t > M_FLEE[0]: P['crouch'] = 0.25 * ss(t, M_FLEE[1] - 1.6, M_FLEE[1] - 1.0); P['lean'] = 0.35
    return MER(P), eg
LID_HAND = 0.42
def m_crate_open(t):
    if t < M_LID[0]: return 1.0
    if t < M_OPEN[0]: return 1 - ss(t, *M_LID)
    return LID_HAND * ss(t, M_OPEN[0], M_OPEN[0] + 0.45) + (1 - LID_HAND) * ss(t, M_OPEN[0] + 0.40, M_OPEN[1])
def lid_edge(opening, xl):
    """world point on the front edge of the (scaled) crate lid at lid-local x = xl"""
    r = hd.Ry(CRATE_YAW); hinge = V((0, 0.505, -0.371)); p = hinge + hd.Rx(-1.72 * opening) @ V((xl, 0.05, 0.75))
    return CRATE + CRATE_SC * (r @ p)
def merchant_frame(t):
    Pk, keg, kc = m_knight(t)
    mq, meg = m_merchant(t, kc)
    op = m_gate(t)
    lay = Q.gate_layers(op, 1.0) + [KNX(Pk), keg, shadow(Pk), mq, meg, crate_faces(m_crate_open(t)),
                                    A.contact_shadow(CRATE[0], CRATE[2], 0.8, 0.65, y=0.005)]
    if M_GONE <= t < M_GONE + 0.6:                                     # the egg leaks out of the shut crate as light
        lay.append(Q.respawn_out(egg_at(EGG_CRATE + V((0, 0.3, 0)), 0.0, tumble=EGG_SIDE), t, M_GONE, life=0.5))
    if M_SHADOW[0] <= t < M_SHADOW[1]:
        lay.append(Q.bird_shadow(t, *M_SHADOW, V((-6.0, 0, 2.6)), V((6.5, 0, 6.4)), lambda x, z: 0.0))
    if M_PASS[0] <= t < M_PASS[1]:                                     # v4: she sweeps low over the road, big slow wingbeats
        u = seg01(t, *M_PASS); p0, p1, p2 = V((-4.9, 3.1, 1.9)), V((0.2, 2.6, 3.6)), V((5.3, 3.3, 5.7))
        p = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * p1 + u ** 2 * p2
        lay.append(bird_fly(p, yaw_to(p0, p2), t, pitch=0.05, rate=1.25, bank=-0.25 * math.sin(PI * u)))
    if t < 6.5:                                                        # A: the road, the knight runs in, the merchant at his crate
        pos = V((-2.6, 2.1, 9.8)) + V((0.4, 0, -0.6)) * seg01(t, 0, 6.5); tgt = V((1.4, 1.1, 3.6)); fov = 50
    elif t < M_TURN[0]:                                                # B/C: two-shot in profile, the gate behind them
        pos = V((0.55, 1.5, 8.6)); tgt = V((0.85, 1.25, 4.3)); fov = 40
    elif t < M_BACK[1]:                                                # D: over the crate: his face as he locks the egg away
        pos = V((4.9, 1.65, 6.3)); tgt = V((2.55, 0.85, 4.0)); fov = 48
    elif t < M_KGO[0] - 0.4:                                           # B again: pleasure doing business
        pos = V((0.9, 1.55, 8.9)); tgt = V((1.2, 1.15, 4.1)); fov = 42
    elif t < M_OPEN[0] - 0.5:                                          # E: in front of the knight walking to the gap; the crate leaks light behind him
        pos = V((-0.9, 1.55, 0.9)); tgt = V((0.9, 1.05, 4.0)); fov = 52
    elif t < M_SCREECH:                                                # F: the empty crate, the excuse
        pos = V((0.9, 1.55, 8.9)); tgt = V((1.2, 1.15, 4.1)); fov = 42
    else:                                                              # G: she sweeps over the road, he flees under the gate
        pos = V((-1.9, 1.8, 9.4)); tgt = V((0.9, 1.4 + 0.5 * ss(t, M_PASS[0], M_PASS[0] + 0.4) * (1 - ss(t, M_PASS[1] - 0.3, M_PASS[1] + 0.2)), 2.0)); fov = 58
    img, cf = render(lay, pos, tgt, fov, sun_x=0.86)
    def ov(im, d):
        objectives(d, t, 0.0, [('REACH THE CITY GATE', WHT, None, 'GATE CLOSES AT SUNSET'), ('RETURN TO OWNER', GLD, None, 'OWNER: ???')], t_out=M_LINES[0][0])
        card(im, 'return', t, M_CARD, M_CARD + 2.6)
        for a_, b_, n_, s_ in M_LINES: dialog(im, d, t, a_, b_, n_, s_)
    return img, cf, ov

# ================================================================== BIRD: the mother lands on the road (1:40)
B_LAND_P = V((0.35, 0.0, 6.4)); B_STEP_P = V((0.35, 0.0, 5.55)); K_B = V((0.35, 0.0, 2.75))
B_FLY = (0.0, 4.4); B_LAND = 4.4; B_KBACK = (5.0, 5.8); B_SWAP = (9.2, 10.0); B_REACH = (10.0, 10.6); B_DRAW = (10.6, 11.4); B_STEPS = (12.0, 13.4)
B_CALLS = (17.0, 17.6); B_CUT_EGG = 18.6; B_CLICKS = (19.3, 19.6); B_LOWER = (23.4, 25.4); B_SOFT = 26.4; B_STOW = (27.0, 28.2)
B_OFFER = (28.6, 30.0); B_BOW = (30.0, 31.4); B_BELL = 31.6; B_TAKEOFF = (32.7, 36.2); B_RUN = (35.8, 37.4); B_END = 43.2
B_TRACK = 38.4; B_GO = 41.6
B_LEFT = B_TAKEOFF[0] + 1.3                                            # v4: 'THE OWNER LEFT THE AREA' (Enes: the refusal + the closing gate must read)
# after the bell she hops back off the egg, then turns round on the ground (v1 flipped 180 deg in one frame, tail through the egg)
B_HOP = (B_BELL + 0.15, B_BELL + 0.7); B_SPIN = (B_BELL + 0.35, B_TAKEOFF[0]); B_HOP_P = B_STEP_P + V((0.3, 0.0, 1.05))
B_FLY_P = (V((0.8, 3.5, 9.5)), V((4.0, 7.5, 22.0))); B_FLY_YAW = yaw_to(B_HOP_P, B_FLY_P[1])
K_OFFER = V((0.35, 0.0, 3.8))
def bird_state(t):
    """(faces, head point) of the mother"""
    if t < B_LAND:
        u = seg01(t, *B_FLY)
        p0, p1, p2 = V((-7.0, 6.5, 20.0)), V((2.5, 4.2, 11.0)), B_LAND_P + V((0, 1.16, 0))
        p = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * p1 + u ** 2 * p2
        yaw = yaw_to(p0, p2) * (1 - u) + PI * u
        return bird_fly(p, yaw, t, pitch=0.25 * (1 - u) - 0.25 * ss(t, B_LAND - 0.8, B_LAND), rate=1.2 + 1.6 * u, bank=0.2 * math.sin(u * PI)), p
    if t < B_TAKEOFF[0]:
        pos = keys(t, [(B_STEPS[0], B_LAND_P), (B_STEPS[1], B_STEP_P), (B_HOP[0], B_STEP_P), (B_HOP[1], B_HOP_P)], ease=lambda u: u if t < B_HOP[0] else sm(u))
        step = None if not (B_STEPS[0] < t < B_STEPS[1]) else seg01(t, *B_STEPS) * TAU * 1.5
        if B_HOP[0] < t < B_TAKEOFF[0]: step = seg01(t, B_HOP[0], B_TAKEOFF[0]) * TAU * 2.0
        byaw = PI + ((((B_FLY_YAW - PI) + PI) % TAU) - PI) * ss(t, *B_SPIN)
        wings = kf(t, [(B_LAND, 1.0), (B_LAND + 1.0, 0.15), (B_BELL, 0.15), (B_BELL + 0.3, 0.8)])
        bow = kf(t, [(B_LAND, 0.1), (B_LAND + 1.0, 0.0), (B_STEPS[0], 0.0), (B_STEPS[1], 0.35), (B_CALLS[0] - 0.4, 0.45), (B_LOWER[1], 0.3),
                     (B_SOFT, 0.15), (B_BOW[0], 0.15), (B_BOW[1], 0.32), (B_BELL, 0.32), (B_BELL + 0.25, 0.0)])
        turn = kf(t, [(B_LAND + 0.6, 0.0), (B_LAND + 1.4, 0.35), (B_LAND + 2.6, 0.35), (B_LAND + 3.2, 0.0), (B_SOFT - 0.6, 0.0), (B_SOFT - 0.2, 0.25), (B_SOFT + 0.8, 0.25),
                     (B_SOFT + 1.4, 0.0), (B_BELL, 0.0), (B_BELL + 0.3, -0.6), (B_TAKEOFF[0] - 0.1, 0.0)])
        call = 0.0
        for c0 in B_CALLS: call = max(call, 0.6 * math.sin(PI * seg01(t, c0, c0 + 0.3)))
        call = max(call, 0.35 * math.sin(PI * seg01(t, B_SOFT, B_SOFT + 0.35)), 0.8 * math.sin(PI * seg01(t, B_BELL + 0.2, B_BELL + 0.7)))
        return A.rock_bird(pos, byaw, turn=turn, bow=bow, call=call, wings=wings, step=step), pos
    u = seg01(t, *B_TAKEOFF)
    p0 = B_HOP_P + V((0, 1.16, 0)); p1, p2 = B_FLY_P
    p = (1 - u) ** 2 * p0 + 2 * u * (1 - u) * p1 + u ** 2 * p2
    return bird_fly(p, B_FLY_YAW, t, pitch=0.35 * ss(t, B_TAKEOFF[0], B_TAKEOFF[0] + 0.5), rate=2.4, bank=-0.15 * math.sin(u * PI)), p
def b_knight(t):
    """(P, egg faces, shield faces)"""
    base = keys(t, [(B_KBACK[0], K_B), (B_KBACK[1], K_B + V((0, 0, -0.35))), (B_OFFER[0], K_B + V((0, 0, -0.35))), (B_OFFER[1], K_OFFER),
                    (B_RUN[0], K_OFFER), (B_RUN[1], V((0.55, 0, 6.0))), (B_GO, V((0.55, 0, 6.0))), (B_END, V((0.6, 0, 5.0)))], ease=lambda u: u if t > B_RUN[0] else sm(u))
    yaw = kf(t, [(B_RUN[1], 0.0), (B_TRACK + 0.5, 0.0), (B_TRACK + 1.3, PI + 0.1)])
    if t < B_TRACK + 0.5: yaw = 0.0
    R = hd.Ry(yaw)
    hold = egg_hold_c(base, yaw)
    look_up = ss(t, 0.5, 1.2) * (1 - ss(t, B_LAND - 0.3, B_LAND + 0.3))
    kw = dict(eyes='wide' if t > 0.5 else 'open', mouth='o' if t < B_LAND + 1.5 else 'grit', brow=0.5 if t > B_DRAW[0] else -0.4,
              head=(0.0, 0.55 * look_up + 0.15 * ss(t, B_LAND, B_LAND + 0.5), 0.0))
    if B_KBACK[0] < t < B_KBACK[1] or (B_OFFER[0] < t < B_OFFER[1]) or t > B_RUN[0] and t < B_RUN[1] + 0.3:
        kw.update(walk=t * 6.0 * (1.6 if t > B_RUN[0] else 1.0), stride=0.45 if t > B_RUN[0] else 0.25, lift=0.14)
    if t > B_RUN[1] and t < B_TRACK + 1.4 and B_TRACK < t: kw.update(walk=t * 3.0, stride=0.12, lift=0.06)
    if t > B_GO: kw.update(walk=t * 10.0, stride=0.5, lift=0.18)
    sh_front_c = base + R @ V((0.10, 1.18, 0.55)); sh_back = None
    draw = ss(t, *B_DRAW) * (1 - ss(t, *B_STOW))
    low = ss(t, *B_LOWER)
    if t < B_SWAP[0] or t >= B_STOW[1]:
        if t < B_OFFER[0] or t >= B_STOW[1] and t < B_OFFER[0]:
            P, c = carry(base, yaw, **kw)
        else:
            give = base + R @ V((0.0, 1.30, 0.70)); off = ss(t, *B_OFFER) * (1 - ss(t, B_TAKEOFF[0] + 1.6, B_TAKEOFF[0] + 2.4))
            c = lerpv(hold, give, off); P = hold_pose(base, yaw, c, lean=0.10 + 0.15 * off, **kw)
        if t >= B_BELL: P['head'] = (0.0, 0.45 * ss(t, B_BELL + 0.3, B_BELL + 0.9) * (1 - ss(t, B_RUN[1], B_RUN[1] + 0.8)), 0.0)
        if t > B_TRACK:
            P['head'] = (kf(t, [(B_TRACK, 0.0), (B_TRACK + 0.4, 0.0)]), 0.05, 0.0); P['mouth'] = 'grit'; P['brow'] = 0.3
        q = KNX(P); return P, egg_at(c, yaw), q
    # the egg moves to the crook of his left arm; the right hand takes the shield off his back and holds it up, then lowers it
    sw = ss(t, *B_SWAP) * (1 - ss(t, B_STOW[1] - 0.4, B_STOW[1]))
    c_left = base + R @ V((-0.20, 1.06, 0.26))
    c = lerpv(hold, c_left, sw)
    P = hold_pose(base, yaw, c, crouch=0.12 * draw * (1 - low), lean=0.08 + 0.1 * draw * (1 - low), **kw)
    P['lh_w'] = c + R @ V((-0.10, -0.14, -0.02)); P['lpalm'] = tuple(R @ V((0.3, 1, 0))); P['lgrip'] = 0.3
    rr, _ = rest_hands(base, yaw)
    grab = base + R @ V((0.30, 1.50, -0.02))                            # over the right shoulder, at the shield's rim
    if t < B_REACH[0]: rh = lerpv(P['rh_w'], rr, sw)
    elif t < B_DRAW[0]: rh = lerpv(rr, grab, ss(t, *B_REACH))
    else:
        if t < B_STOW[0]:
            front = lerpv(sh_front_c, base + R @ V((0.30, 0.78, 0.30)), low)
            rh = lerpv(grab, front - R @ V((0, 0, 0.08)), ss(t, *B_DRAW))
        else:
            rh = lerpv(base + R @ V((0.30, 0.78, 0.30)) - R @ V((0, 0, 0.08)), grab, ss(t, B_STOW[0], B_STOW[1] - 0.4))
    P['rh_w'] = rh; P['rpalm'] = tuple(R @ V((0, 0, 1))); P['rgrip'] = 0.6
    if t > B_CLICKS[0] - 0.1:                                          # looks down at the egg in his arm
        dn = ss(t, B_CLICKS[0] - 0.1, B_CLICKS[0] + 0.3) * (1 - ss(t, B_LOWER[0] + 1.0, B_LOWER[1]))
        P['head'] = (-0.45 * dn, -0.5 * dn, 0.0); P['brow'] = 0.5 * (1 - dn) - 0.4 * dn; P['mouth'] = 'o' if dn > 0.5 else P['mouth']
    if t > B_LOWER[0] + 1.0: P['brow'] = -0.3; P['mouth'] = 'neutral'; P['eyes'] = 'open'
    q = KNX(P, back=False)
    # the shield: on the back until the draw, in the right hand (face front) after it, lowered, back onto the back
    RW, ch = P['_RW'], P['_chest']
    back_c = ch + RW @ V((0.0, -0.12, -0.20)); back_r = RW @ hd.Ry(PI) @ hd.Rz(0.08) @ hd.Rx(-0.10)
    if t < B_DRAW[0] or t >= B_STOW[1] - 0.4:
        sq = Q.shield_full(back_c, back_r)
    else:
        u = ss(t, *B_DRAW) if t < B_STOW[0] else 1 - ss(t, B_STOW[0], B_STOW[1] - 0.4)
        sc_ = P['_rpalm'] if False else rh + R @ V((0, 0, 0.08))
        rot = R @ hd.Ry(PI * (1 - u)) @ hd.Rx(0.12 * low)
        sq = Q.shield_full(lerpv(back_c, sc_, u), rot)
    return P, egg_at(c, yaw), q + sq
def bird_frame(t):
    bq, bp = bird_state(t)
    P, eg, kq = b_knight(t)
    op = kf(t, [(0.0, 0.74), (B_BELL, 0.72), (B_END, 0.66)], ease=lambda u: u)     # after the bell the gate comes down for real (the gate piece starts at 0.66)
    lay = Q.gate_layers(op, 1.0) + [kq, eg, shadow(P), bq]
    if t >= B_LAND: lay.append(A.contact_shadow(bp[0], bp[2], 0.75, 0.6, y=0.007) if t < B_TAKEOFF[0] else [])
    if t < B_LAND: lay.append(Q.bird_shadow(t, 0.0, B_LAND + 0.01, V((-3.0, 0, 13.0)), V((B_LAND_P[0], 0, B_LAND_P[2] + 0.6)), lambda x, z: 0.0))
    if t >= B_LAND: lay.append(fx.puff(t, B_LAND, (B_LAND_P[0], 0.1, B_LAND_P[2]), life=0.9, n=14, r=1.0, col=(196, 184, 160)))
    if t >= B_TAKEOFF[0]: lay.append(fx.puff(t, B_TAKEOFF[0] + 0.2, (B_HOP_P[0], 0.1, B_HOP_P[2]), life=0.9, n=14, r=1.1, col=(196, 184, 160)))
    if t < B_LAND:                                                     # A: low behind him, looking up: she comes in out of the sun
        pos = V((1.45, 1.15, 1.7)); tgt = lerpv(V((-1.5, 4.5, 14.0)), V((0.3, 1.6, 6.4)), ss(t, 1.0, B_LAND)); fov = 60
    elif t < B_SWAP[0]:                                                # B: side wide, she lands, he steps back
        pos = V((6.4, 2.0, 4.9)); tgt = V((0.4, 1.4, 4.6)); fov = 56
    elif t < B_CALLS[0] - 0.5:                                         # C: over her shoulder: shield up
        pos = V((2.3, 2.6, 8.6)); tgt = V((0.15, 1.25, 3.0)); fov = 48
    elif t < B_CUT_EGG:                                                # D: side two-shot: two calls
        pos = V((6.2, 1.6, 4.0)); tgt = V((0.35, 1.35, 3.95)); fov = 46
    elif t < B_LOWER[0]:                                               # E: close on the egg in his arm, shield edge: two clicks
        pos = V((-1.75, 1.95, 2.85)); tgt = V((0.12, 1.3, 2.5)); fov = 40
    elif t < B_TAKEOFF[0] + 0.3:                                       # F: two-shot, shield down, the offer, the bell
        pos = V((6.3, 1.7, 4.5)); tgt = V((0.35, 1.3, 4.0)); fov = 48
    elif t < B_TRACK:                                                  # G: low, she takes off over him toward the bridge
        pos = V((1.6, 0.8, 2.6)); tgt = lerpv(V((0.4, 2.2, 6.0)), V((2.5, 5.5, 16.0)), ss(t, B_TAKEOFF[0], B_TAKEOFF[1])); fov = 58
    else:                                                              # H: from the gate: he turns to the closing gate
        pos = V((3.0, 1.75, 9.2)); tgt = V((0.4, 1.5, 3.5)); fov = 50
    img, cf = render(lay, pos, tgt, fov, sun_x=0.12 if t < B_LAND else 0.86)
    def ov(im, d):
        cast_bar(d, t)
        if B_LEFT <= t < B_TRACK - 0.2:                                  # the owner flew off: system message, centre
            k_ = ss(t, B_LEFT, B_LEFT + 0.15) * (1 - ss(t, B_TRACK - 0.5, B_TRACK - 0.2))
            if k_ > 0.5: sysmsg(d, 'THE OWNER LEFT THE AREA', 'QUEST NOT COMPLETE', 330)
        if t >= B_TRACK:
            blink = RED if int((t - B_TRACK) * 3) % 2 == 0 else WHT
            objectives(d, t, B_TRACK, [('REACH THE CITY GATE', WHT, None, 'GATE CLOSING!'), ('RETURN TO OWNER', GLD, None, 'OWNER LEFT THE AREA')])
    return img, cf, ov
def sysmsg(d, a, b, y):
    """a centred RPG system message: dark band, red headline, small white line"""
    wa = font.width(a, 6); wb = font.width(b, 4); w_ = max(wa, wb) + 80
    d.rectangle((960 - w_ // 2, y - 24, 960 + w_ // 2, y + 128), fill=(18, 20, 28), outline=RED, width=4)
    font.text(d, a, 960 - wa // 2, y, RED, 6); font.text(d, b, 960 - wb // 2, y + 72, WHT, 4)
B_CAST = (B_OFFER[0] + 0.3, B_BELL)
def cast_bar(d, t):
    """v4: handing the egg over is a channelled action - the bar fills while she bows, the bell interrupts it at 90 %"""
    if not (B_CAST[0] <= t < B_BELL + 1.6): return
    k_ = ss(t, B_CAST[0], B_CAST[0] + 0.2) * (1 - ss(t, B_BELL + 1.3, B_BELL + 1.6))
    if k_ < 0.3: return
    fill = 0.9 * seg01(t, *B_CAST) ** 0.8; hit = t >= B_BELL
    x0, x1, y0 = 610, 1310, 200
    label = 'INTERRUPTED!' if hit else 'RETURNING ITEM...'
    col = RED if hit else GLD
    if hit and int((t - B_BELL) * 6) % 2 == 1: col = WHT
    font.text(d, label, 960 - font.width(label, 4) // 2, y0 - 48, col, 4)
    d.rectangle((x0, y0, x1, y0 + 34), fill=(18, 20, 28), outline=(226, 220, 200), width=4)
    d.rectangle((x0 + 8, y0 + 8, x0 + 8 + int((x1 - x0 - 16) * fill), y0 + 26), fill=RED if hit else GLD)
for _s in ('THE OWNER LEFT THE AREA', 'QUEST NOT COMPLETE', 'GATE CLOSING!', 'OWNER LEFT THE AREA', 'INTERRUPTED!', 'RETURNING ITEM...'): font.check(_s)

# ================================================================== AFTER: the gate is shut (2:39)
A_END = 12.0; A_FAIL = 1.4; A_NEW = 3.2; A_LINE = (6.0, 9.6); A_CALL = 9.9
def after_frame(t):
    base = keys(t, [(0.0, (1.55, 4.15)), (A_END, (1.05, 9.3))], ease=lambda u: u); base = V((base[0], 0, base[1])); yaw = yaw_to(V((1.55, 0, 4.15)), V((1.05, 0, 9.3)))
    look = ss(t, A_LINE[0] + 0.3, A_LINE[0] + 0.9) * (1 - ss(t, A_LINE[1] - 0.6, A_LINE[1]))
    up = ss(t, A_CALL + 0.2, A_CALL + 0.7)
    P, c = carry(base, yaw, walk=t * 5.5, stride=0.34, lift=0.1, head=(PI * 0.0 + 1.25 * look, 0.35 * up, 0.0), twist=0.3 * look,
                 mouth='neutral' if look < 0.5 else 'smile', brow=-0.1, eyes='open')
    lay = Q.gate_layers(0.0, 0.0) + [KNX(P), egg_at(c, yaw), shadow(P)]
    pos = V((1.6, 1.7, 11.6)) + V((-0.1, 0, 0.6)) * seg01(t, 0, A_END); tgt = V((0.9, 1.6, 4.0)) + V((0.1, 0, 2.5)) * seg01(t, 0, A_END)
    img, cf = render(lay, pos, tgt, 50, sun_x=0.52, grade=(0.95, 0.9, 0.95))
    def ov(im, d):
        rows = [('REACH THE CITY GATE', WHT, A_FAIL, 'GATE CLOSES AT SUNSET')]
        if t >= A_NEW: rows.append(('RETURN TO OWNER', GLD, None, 'OWNER: THE MOTHER'))
        objectives(d, t, 0.0, rows)
        if A_FAIL + 0.4 <= t < A_FAIL + 2.0: font.text(d, 'FAILED', 640, 108, RED, 5)
        dialog(im, d, t, A_LINE[0], A_LINE[1], 'MERCHANT', '...THE GATE OPENS AT DAWN, SIR!')
    return img, cf, ov
font.check('OWNER: THE MOTHER'); font.check('...THE GATE OPENS AT DAWN, SIR!')

# ================================================================== SPAN: the broken bridge, the shield (2:51)
SB_P = V((4.75, 0.0, 0.25)); S_GAP_X = -0.78
S_ARRIVE = 5.6; S_TEST = (6.8, 7.6); S_FALL = (7.6, 8.8); S_BACK = (8.8, 9.6); S_LOOKSH = (12.4, 13.4); S_REACH = (13.5, 14.2); S_DRAW = (14.2, 15.0)
S_CROUCH = (15.2, 16.4); S_LAY = (16.4, 17.6); S_UP = (18.0, 19.0); S_CROSS = (22.4, 25.2); S_FAR = (25.2, 29.4); S_LEAD = 30.0; S_END = 36.0
SH_LAID_C = V((-0.02, 0.012, 0.0)); SH_LAID_R = hd.Ry(PI / 2) @ hd.Rx(-PI / 2)
def s_knight(t):
    yaw = PI / 2; R = hd.Ry(yaw)
    x = kf(t, [(0.0, -5.0), (S_ARRIVE, S_GAP_X), (S_TEST[0], S_GAP_X), (S_TEST[1], S_GAP_X + 0.14), (S_BACK[0], S_GAP_X + 0.14), (S_BACK[1], S_GAP_X - 0.12),
               (S_CROSS[0], S_GAP_X - 0.12), (S_CROSS[1], 0.95), (S_FAR[1], 2.6), (S_LEAD + 1.0, 2.6), (S_END, 4.6)], ease=lambda u: u)
    dip = 0.025 * math.sin(PI * seg01(x, -0.45, 0.45)) if S_CROSS[0] < t < S_CROSS[1] else 0.0
    base = V((x, -dip, 0.05)); hold = egg_hold_c(base, yaw)
    walking = t < S_ARRIVE or S_TEST[0] < t < S_TEST[1] or S_BACK[0] < t < S_BACK[1] or t > S_CROSS[0]
    kw = dict(eyes='open', mouth='neutral', brow=-0.2)
    if walking: kw.update(walk=x * 8.0, stride=0.36 if t < S_ARRIVE or t > S_FAR[0] else 0.2, lift=0.1)
    look_dn = ss(t, S_ARRIVE - 0.4, S_ARRIVE + 0.3) * (1 - ss(t, S_LOOKSH[0], S_LOOKSH[1]))
    lsh = ss(t, *S_LOOKSH) * (1 - ss(t, S_REACH[1], S_DRAW[1]))
    kw['head'] = (1.1 * lsh, -0.55 * look_dn - 0.2 * lsh, 0.0); kw['twist'] = 0.35 * lsh
    if S_FALL[0] < t < S_BACK[1] + 0.6: kw.update(eyes='wide', mouth='o', brow=-0.5)
    if t < S_LOOKSH[1] or t >= S_UP[1]:
        P, c = carry(base, yaw, **kw)
        if t > S_CROSS[0]: P['head'] = (0.0, -0.45 * (1 - ss(t, S_CROSS[1] - 0.4, S_CROSS[1])), 0.0); P['lean'] = 0.14
        q = KNX(P) if t < S_LAY[0] else KNX(P, back=False)
        return P, egg_at(c, yaw), q, (Q.shield_full(SH_LAID_C - V((0, dip * 0.6, 0)), SH_LAID_R) if t >= S_LAY[0] else [])
    # egg into the crook of the left arm, shield off the back, crouch, lay it over the gap
    sw = ss(t, S_LOOKSH[1], S_REACH[0]) * (1 - ss(t, S_UP[0], S_UP[1]))
    cr = ss(t, *S_CROUCH) * (1 - ss(t, *S_UP))
    c_left = base + R @ V((-0.20, 1.06 - 0.35 * cr, 0.26 + 0.1 * cr))
    c = lerpv(hold, c_left, sw)
    P = hold_pose(base, yaw, c, crouch=0.5 * cr, lean=0.1 + 0.55 * cr, **kw)
    P['lh_w'] = c + R @ V((-0.10, -0.14, -0.02)); P['lpalm'] = tuple(R @ V((0.3, 1, 0))); P['lgrip'] = 0.3
    rr, _ = rest_hands(base, yaw); grab = base + R @ V((0.30, 1.50, -0.02))
    front = base + R @ V((0.25, 1.0, 0.5)); lay_hand = SH_LAID_C + V((-0.05, 0.10, 0.20))
    if t < S_REACH[0]: rh = lerpv(P['rh_w'], rr, sw)
    elif t < S_DRAW[0]: rh = lerpv(rr, grab, ss(t, *S_REACH))
    elif t < S_LAY[0]: rh = lerpv(grab, front, ss(t, *S_DRAW)) if t < S_CROUCH[0] else lerpv(front, lay_hand + V((0, 0.25, 0)), ss(t, *S_CROUCH))
    elif t < S_LAY[1]: rh = lerpv(lay_hand + V((0, 0.25, 0)), lay_hand, ss(t, *S_LAY))
    else: rh = lerpv(lay_hand, rr, ss(t, S_LAY[1] + 0.1, S_UP[0] + 0.4))
    P['rh_w'] = rh; P['rgrip'] = 0.6
    P['head'] = (0.0, -0.55 * ss(t, S_DRAW[1], S_CROUCH[1]), 0.0)
    q = KNX(P, back=False)
    RW, ch = P['_RW'], P['_chest']
    back_c = ch + RW @ V((0.0, -0.12, -0.20)); back_r = RW @ hd.Ry(PI) @ hd.Rz(0.08) @ hd.Rx(-0.10)
    if t < S_DRAW[0]: sq = Q.shield_full(back_c, back_r)
    elif t < S_LAY[0]:
        u = ss(t, *S_DRAW); held = rh + R @ V((0, 0, 0.08))
        tilt = ss(t, *S_CROUCH)
        sq = Q.shield_full(lerpv(back_c, held, u) if u < 1 else held, R @ hd.Ry(PI * (1 - u)) @ hd.Rx(-PI / 2 * 0.5 * tilt))
    elif t < S_LAY[1]:
        u = ss(t, *S_LAY); held = rh + R @ V((0, 0, 0.08))
        cc = lerpv(held, SH_LAID_C, u)
        sq = Q.shield_full(cc, SH_LAID_R if u > 0.95 else (R @ hd.Rx(-PI / 2 * (0.5 + 0.5 * u))))
    else: sq = Q.shield_full(SH_LAID_C, SH_LAID_R)
    return P, egg_at(c, yaw), q, sq
SB_P2 = SB_P + V((0.85, 0.0, 0.0)); S_BBACK = (S_FAR[0] + 1.0, S_FAR[0] + 2.6); S_BTURN = (S_LEAD - 1.3, S_LEAD)
def s_bird(t):
    # v2: she backs off as he arrives (her beak crowded the egg), then turns on the spot facing the camera (v1 flipped in one frame)
    if t < S_LEAD:
        call = max(0.6 * math.sin(PI * seg01(t, 1.2, 1.5)), 0.6 * math.sin(PI * seg01(t, 1.7, 2.0)), 0.4 * math.sin(PI * seg01(t, 20.0, 20.4)))
        pos = keys(t, [(S_BBACK[0], SB_P), (S_BBACK[1], SB_P2)])
        yaw = -PI / 2 + PI * ss(t, *S_BTURN)
        step = None
        if S_BBACK[0] < t < S_BBACK[1]: step = seg01(t, *S_BBACK) * TAU * 1.0
        if S_BTURN[0] < t < S_BTURN[1]: step = seg01(t, *S_BTURN) * TAU * 1.5
        bow = (0.2 + 0.25 * ss(t, S_CROSS[0], S_CROSS[1])) * (1 - 0.6 * ss(t, *S_BBACK))
        return A.rock_bird(pos, yaw, turn=0.15 * math.sin(t * 0.7) * (1 - ss(t, *S_BBACK)), bow=bow, call=call, wings=0.15, step=step), pos
    tt = t - S_LEAD; d = 1.1 * (tt * tt / 0.8 if tt < 0.4 else tt - 0.2)          # she eases into her walk
    p = V((min(SB_P2[0] + d, SB_P2[0] + 2.2), 0, SB_P[2]))
    return A.rock_bird(p, PI / 2, step=TAU * 1.5 + tt * 5.0, bow=0.18, turn=-0.9 * ss(t, S_LEAD + 1.5, S_LEAD + 2.2), wings=0.15), p
def span_frame(t):
    P, eg, kq, sq = s_knight(t)
    bq, bp = s_bird(t)
    planks = A.bridge_span(True)
    if t >= S_FALL[0]:                                                  # the near stub board breaks off and drops into the stream
        planks = [f for f in planks if not (abs(f['c'][0] + 0.435) < 0.1 and f['c'][1] > -0.2)]
        u = seg01(t, *S_FALL); y = -0.081 - 0.85 * u * u
        if u < 1: planks = planks + hd.bx((-0.435 + 0.1 * u, y, 0.1 * u), hd.Rz(1.2 * u) @ hd.Rx(0.6 * u), (.068, .075, .62), A.WOOD[2])
    lay = [A.stream_banks(), planks, kq, eg, sq, bq, A.contact_shadow(bp[0], bp[2], 0.7, 0.55, y=0.002), shadow(P, y=0.004)]
    if t >= S_FALL[1]: lay.append(fx.puff(t, S_FALL[1], (-0.3, -0.88, 0.1), life=1.0, n=16, r=0.7, col=(200, 220, 230)))
    if t < S_ARRIVE + 0.6:                                             # A: wide, the gap, the mother waiting on the far bank
        pos = V((-1.5, 2.7, 6.4)); tgt = V((0.3, 0.1, 0.0)); fov = 60
    elif t < S_LOOKSH[0]:                                              # B: low on the gap, the water below, a board drops
        pos = V((0.35, 1.55, 4.1)); tgt = V((-0.6, 0.55, 0.0)); fov = 54
    elif t < S_CROSS[0]:                                               # C: side medium: the shield comes off and goes down
        pos = V((-0.55, 1.55, 4.3)); tgt = V((-0.5, 0.65, 0.0)); fov = 52
    elif t < S_FAR[0]:                                                 # D: low under the deck edge: he crosses on the shield
        pos = V((0.35, 0.45, 3.7)); tgt = V((0.1, 0.8, 0.0)); fov = 56
    else:                                                              # E: from the far side: she turns and leads the way
        pos = V((2.9, 1.7, 5.2)); tgt = V((3.7, 1.0, 0.0)); fov = 56
    img, cf = render(lay, pos, tgt, fov, sun_x=0.28, grade=(0.9, 0.86, 0.95))
    def ov(im, d):
        objectives(d, t, 0.0, [('RETURN TO OWNER', GLD, None, 'OWNER: THE MOTHER')], t_out=4.0)
    return img, cf, ov

# ------------------------------------------------------------------ v4: the nest's world (Enes 2 Dec: "where the nest is isn't clear, a half-made platform")
# the nest sits on a clifftop meadow: the old terrace + a meadow that runs on into the haze, a rock rim and a cliff behind the nest,
# the valley and the river far below, mountains on the horizon, pines round the edge, a rock spire behind her (her lookout), feathers.
from functools import lru_cache
from nightkit.engine import tiled_plane
def _lift(Qf, dy): return [dict(q, p=[(x, y + dy, z) for x, y, z in q['p']], c=V(q['c']) + V((0, dy, 0))) for q in Qf]
@lru_cache(maxsize=1)
def nest_world():
    q = []; I3 = np.eye(3); ST = A.STONE
    grass = lambda i, j: ((122, 119, 97), (124, 125, 102), (117, 119, 94))[(2 * i + j) % 3]
    edge = -3.6                                                         # the cliff edge behind the rim
    q += tiled_plane(-6, 6, edge, 5, -0.014, 0.99, grass)
    q += tiled_plane(-40, -6, edge, 40, -0.014, 3.0, grass) + tiled_plane(6, 40, edge, 40, -0.014, 3.0, grass) + tiled_plane(-6, 6, 5, 40, -0.014, 3.0, grass)
    for i in range(13):                                                # the terrace rim (as A.ridge)
        x = (i - 6) * 0.97
        q += hd.ellip((x, 0.21, -2.0 - 0.35 * math.sin(i)), hd.Ry(i * 0.8), (0.78 + 0.14 * (i % 3), 0.65 + 0.23 * (i % 4), 0.69), 8, 6,
                      ST[i % 4], colfn=lambda j, k, p: ST[(j + 2 * k) % 4])
    for i in range(22):                                                # the rim runs on along the cliff
        x = (-7.0 - 1.5 * (i // 2)) * (1 if i % 2 else -1)
        q += hd.ellip((x, 0.15, -2.7 - 0.3 * math.sin(i * 1.7)), hd.Ry(i * 0.9), (0.8 + 0.2 * (i % 3), 0.5 + 0.25 * (i % 4), 0.7), 7, 5, ST[(i + 1) % 4])
    for i in range(20):                                                # the cliff face
        x = -38 + 4.0 * i
        q += hd.bx((x, -2.6, edge - 1.0 - 0.35 * (1 + math.sin(i * 2.3))), I3, (2.1, 2.55, 1.0), ST[i % 4])
    dark = lambda i, j: ((86, 104, 78), (92, 110, 82), (80, 98, 76))[(i + 2 * j) % 3]
    q += tiled_plane(-60, 60, -70, edge - 1.5, -5.0, 3.0, dark)         # the valley floor (inside the fog range from the cameras)
    for k in range(13):                                                # the river, winding along the valley
        x = -60 + 10 * k; z = -12.5 + 3 * math.sin(k * 0.7); a_ = math.atan2(3 * 0.7 * math.cos(k * 0.7), 10)
        q += hd.bx((x, -4.97, z), hd.Ry(-a_), (5.6, 0.02, 1.5), (92, 140, 156))
    for i in range(16):                                                # valley pines
        x = -50 + 6.6 * i + 2.0 * math.sin(i * 3.1); z = -6.5 - 4.5 * ((i * 7) % 5) / 4.0
        if abs(z + 12.5 - 3 * math.sin((x + 60) / 10 * 0.7)) < 2.5: z += 3.5
        q += _lift(A.tree(x, z, 3.0 + (i % 3), (74, 104, 88)), -5.0)
    for x, z, rx, ry in ((-46, -78, 18, 13), (-18, -84, 20, 16), (8, -80, 16, 12), (34, -82, 22, 15), (58, -74, 16, 11)):   # mountains (haze)
        q += hd.ellip((x, -5.0, z), hd.Ry(0.4), (rx, ry, 10), 7, 4, (128, 136, 150))
    for x, z, h in ((-4.6, -2.9, 3.5), (4.6, -2.9, 3.4), (-6.8, -1.2, 4.4), (7.2, 0.6, 3.9), (-9.0, 3.4, 4.8), (9.8, 4.2, 4.2), (-12.5, -2.2, 5.0),
                    (12.8, -2.0, 4.6), (-8.0, 9.5, 4.0), (15.0, 9.0, 4.4), (-16, 4.0, 5.2), (18, 2.0, 4.8)):
        q += A.tree(x, z, h, (80, 112, 99))
    sp = V((-2.75, 0.0, -2.55))                                        # her lookout: a rock spire behind the nest
    for k, (dx, dz, hh, w_, lean) in enumerate(((0.0, 0.0, 1.45, 0.42, 0.08), (0.55, 0.25, 1.0, 0.36, -0.14), (-0.5, 0.3, 0.75, 0.34, 0.18), (0.2, -0.45, 1.2, 0.3, -0.06))):
        q += hd.bx(sp + V((dx, hh - 0.05, dz)), hd.Ry(0.5 + k * 0.8) @ hd.Rz(lean), (w_, hh, w_ * 0.9), ST[(k + 1) % 4])   # basalt pillars
    for i in range(18):                                                # grass tufts (as A.ridge)
        x = math.sin(4.3 * i) * 4.4; z = -0.65 + math.cos(2.8 * i) * 2.1
        if abs(x) + abs(z) < 1.8: continue
        for blade in (-1, 0, 1):
            p = (x + 0.032 * blade, 0.002, z); end = (p[0] + 0.10 * blade, 0.20 + 0.038 * (i % 4), p[2] + 0.073)
            q += hd.limb(p, end, 0.023, 0.004, (122, 127, 80), n=3, m=1)
    for a_, b_ in (((1.25, 0.0, 1.05), (1.75, 0.0, 1.35)), ((-1.45, 0.0, 0.9), (-1.9, 0.0, 1.35)), ((0.35, 0.0, 1.55), (0.85, 0.0, 1.85)),
                   ((-2.3, 0.0, -1.4), (-2.6, 0.0, -0.95)), ((2.2, 0.0, -1.6), (2.65, 0.0, -1.95))):
        q += lying_feather(V(a_) + V((0, 0.012, 0)), V(b_) + V((0, 0.012, 0)))
    return q
A.ridge = nest_world                                                   # the hatch piece (quest_egg.py) draws A.ridge() too

# ================================================================== GIVE: the handoff at the nest (3:27)
NEST, EGG_N, BIRD_P, BIRD_YAW, K_BASE, K_YAW_NEST, HELM = Q.NEST, Q.EGG_N, Q.BIRD_P, Q.BIRD_YAW, Q.K_BASE, Q.K_YAW_NEST, Q.HELM
P1 = V((0.42, 0.44, -0.06))                                            # the near side of the nest floor: where he sets the egg down
K_RIM = V((0.95, 0.0, -0.40)); K_YAW_RIM = yaw_to(K_RIM, P1); BIRD_P2 = V((-1.13, 0.0, -0.26)); BIRD_YAW2 = yaw_to(BIRD_P2, P1)
GV_ARRIVE = 4.6; GV_RIM = (5.4, 6.8); GV_BSTEP = (6.0, 7.6); GV_OUT = (7.2, 8.8); GV_REL = (8.9, 9.5); GV_BOW = (9.2, 10.6); GV_PULL = (11.8, 12.8)
GV_NUDGE = (12.6, 14.0); GV_UP = (12.0, 13.2); GV_STEPBACK = (16.2, 17.4); GV_BBACK = (16.6, 18.2); GV_CARD = 18.8
GV_HELM_UP = (22.4, 23.6); GV_HELM_DN = (24.0, 25.8); GV_KNEEL = (25.2, 26.8); GV_STAND = (27.2, 28.2); GV_WIPE = (28.6, 29.8); GV_END = 32.4
def gv_egg(t):
    if t < GV_OUT[1]: return None
    u = ss(t, *GV_NUDGE); c = lerpv(P1, EGG_N, u)
    roll = hd.Rx(0.5 * math.sin(PI * u)) if 0 < u < 1 else np.eye(3)
    return egg_at(c, kf(t, [(GV_NUDGE[0], 0.4), (GV_NUDGE[1], Q.EGG_YAW)]), tumble=roll)
def gv_knight(t):
    """(P, egg faces, knight faces incl. helmet)"""
    if t < GV_ARRIVE:
        bp = keys(t, [(0.0, (3.4, 1.3)), (GV_ARRIVE, (K_BASE[0], K_BASE[2]))], ease=lambda u: u); base = V((bp[0], 0, bp[1]))
        yaw = yaw_to(V((3.4, 0, 1.3)), K_BASE); P, c = carry(base, yaw, walk=t * 6.0, stride=0.34, lift=0.1, eyes='open', mouth='neutral')
        return P, egg_at(c, yaw), KNX(P, back=False)
    bp = keys(t, [(GV_RIM[0], (K_BASE[0], K_BASE[2])), (GV_RIM[1], (K_RIM[0], K_RIM[2])), (GV_STEPBACK[0], (K_RIM[0], K_RIM[2])), (GV_STEPBACK[1], (K_BASE[0], K_BASE[2]))])
    base = V((bp[0], 0, bp[1]))
    yaw = kf(t, [(GV_ARRIVE, yaw_to(V((3.4, 0, 1.3)), K_BASE)), (GV_RIM[0], K_YAW_NEST), (GV_RIM[1], K_YAW_RIM), (GV_STEPBACK[0], K_YAW_RIM), (GV_STEPBACK[1], K_YAW_NEST)])
    R = hd.Ry(yaw)
    walking = GV_ARRIVE - 0.1 < t < GV_ARRIVE + 0.3 or GV_RIM[0] < t < GV_RIM[1] or GV_STEPBACK[0] < t < GV_STEPBACK[1]
    kw = dict(eyes='open', mouth='neutral', brow=-0.2)
    if walking: kw.update(walk=t * 5.0, stride=0.22, lift=0.08)
    hold = egg_hold_c(base, yaw)
    out = ss(t, *GV_OUT); up = ss(t, *GV_UP)
    bend = out * (1 - up)
    if t < GV_OUT[1]:
        c = lerpv(hold, P1, out)
        P = hold_pose(base, yaw, c, lean=0.10 + 0.5 * bend, crouch=0.42 * bend, head=(0.0, -0.35 - 0.3 * bend, 0.0), **kw)
        return P, egg_at(c, kf(t, [(GV_OUT[0], yaw), (GV_OUT[1], 0.4)])), KNX(P, back=False)
    # he lets go but keeps his hands round it; the beak comes down; he draws back and straightens; looks at his empty hands
    P = hold_pose(base, yaw, P1, lean=0.10 + 0.5 * bend, crouch=0.42 * bend, head=(0.0, -0.65 + 0.2 * up, 0.0), **kw)
    rel = ss(t, *GV_REL)
    P['rh_w'] = lerpv(P['rh_w'], P1 + R @ V((0.33, -0.08, -0.12)), rel); P['lh_w'] = lerpv(P['lh_w'], P1 + R @ V((-0.33, -0.08, -0.12)), rel)
    P['rgrip'] = P['lgrip'] = 0.35 - 0.3 * rel
    if GV_BOW[1] - 0.4 < t < GV_PULL[0]: P['mouth'] = 'o'; P['eyes'] = 'wide'
    pull = ss(t, *GV_PULL)
    if pull > 0:
        palms_r = base + R @ V((0.16, 1.02, 0.36)); palms_l = base + R @ V((-0.16, 1.02, 0.36))
        P['rh_w'] = lerpv(P['rh_w'], palms_r, pull); P['lh_w'] = lerpv(P['lh_w'], palms_l, pull)
        P['rpalm'] = tuple(R @ V((0, 1, 0.2))); P['lpalm'] = tuple(R @ V((0, 1, 0.2)))
        P['head'] = (0.0, kf(t, [(GV_PULL[0], -0.6), (GV_PULL[1], -0.7), (GV_NUDGE[1], -0.7), (GV_NUDGE[1] + 0.6, -0.45), (GV_STEPBACK[0] - 0.6, -0.45),
                                 (GV_STEPBACK[0], -0.7)]), 0.0)
        P['mouth'] = 'neutral'; P['eyes'] = 'open'; P['brow'] = -0.45
    if t >= GV_STEPBACK[0]:
        rr, ll = rest_hands(base, yaw); u = ss(t, GV_CARD - 0.6, GV_CARD + 0.2)
        P['rh_w'] = lerpv(P['rh_w'], rr, u); P['lh_w'] = lerpv(P['lh_w'], ll, u)
        P['head'] = (0.0, kf(t, [(GV_STEPBACK[0], -0.7), (GV_CARD - 0.3, -0.55), (GV_CARD + 0.4, 0.25), (GV_CARD + 2.6, 0.25), (GV_HELM_UP[0], -0.1)]), 0.0)
        P['mouth'] = 'smile' if t > GV_CARD else 'neutral'; P['eyes'] = 'wide' if GV_CARD < t < GV_CARD + 1.5 else 'open'; P['brow'] = -0.4 if t > GV_CARD else -0.3
    if t < GV_HELM_UP[0]: return P, [], KNX(P, back=False)
    # helmet off with both hands, down to the ground beside him (crown first, opening up)
    u_up = ss(t, GV_HELM_UP[0] + 0.45, GV_HELM_UP[1]); u_dn = ss(t, *GV_HELM_DN); reach = ss(t, GV_HELM_UP[0], GV_HELM_UP[0] + 0.45); kn = ss(t, *GV_KNEEL) * (1 - ss(t, *GV_STAND))
    P['crouch'] = 0.45 * kn; P['lean'] = 0.1 + 0.45 * kn
    head_c = base + R @ V((0.0, 1.70, 0.04)); top = head_c + V((0, 0.30, 0)) + R @ V((0, 0, 0.12)); chest = base + R @ V((0.0, 1.15, 0.42))
    c_h = lerpv(lerpv(head_c, top, u_up), chest, ss(t, GV_HELM_UP[1], GV_HELM_DN[0] + 0.3))
    if t >= GV_HELM_DN[0]: c_h = lerpv(c_h, HELM, u_dn)
    flip = ss(t, GV_HELM_DN[0], GV_HELM_DN[1] - 0.3)
    if u_dn < 1 or t < GV_STAND[0]:
        rr0, ll0 = rest_hands(base, yaw)
        arc = math.sin(PI * reach)                                    # hands swing up in front (a straight line ran through the shoulder)
        P['rh_w'] = lerpv(rr0, c_h + R @ V((0.17, -0.02, 0.02)), reach) + R @ V((0.20, 0.0, 0.22)) * arc
        P['lh_w'] = lerpv(ll0, c_h + R @ V((-0.17, -0.02, 0.02)), reach) + R @ V((-0.20, 0.0, 0.22)) * arc
        el = reach * (1 - u_dn)                                       # elbows out to the sides while the helmet comes off
        P['rpole_c'] = tuple(lerpv(V((0.5, -0.3, -1.0)), V((1.0, -0.4, -0.2)), el)); P['lpole_c'] = tuple(lerpv(V((-0.5, -0.3, -1.0)), V((-1.0, -0.4, -0.2)), el))
        P['rpalm'] = tuple(R @ V((-1, 0.2, 0))); P['lpalm'] = tuple(R @ V((1, 0.2, 0))); P['rgrip'] = P['lgrip'] = 0.4
        if u_dn >= 1:
            rr, ll = rest_hands(base, yaw); v = ss(t, GV_HELM_DN[1], GV_STAND[0])
            P['rh_w'] = lerpv(P['rh_w'], rr, v); P['lh_w'] = lerpv(P['lh_w'], ll, v)
    else:
        rr, ll = rest_hands(base, yaw); P['rh_w'], P['lh_w'] = rr, ll
    wipe = ss(t, GV_WIPE[0], GV_WIPE[0] + 0.4) * (1 - ss(t, GV_WIPE[1] - 0.3, GV_WIPE[1]))
    if wipe > 0:
        P['rh_w'] = lerpv(P['rh_w'], base + R @ V((0.16 + 0.06 * math.sin(t * 9), 1.80, 0.22)), wipe); P['rpalm'] = tuple(R @ V((0, 0, -1)))
    if t > GV_HELM_UP[1]: P['head'] = (0.0, -0.45 * kn + 0.15 * wipe - 0.5 * ss(t, GV_WIPE[1], GV_END - 1.0), 0.0)
    q = KNX(P, helmet_on=False)
    if flip < 0.5:
        hq = A.knight_assets().knight_helmet({'_head': c_h if t > GV_HELM_UP[0] + 0.05 else P['_head'], '_RH': R @ hd.Rz(PI * flip)})
    else:
        hq = A.helmet(c_h, yaw=-0.3)
    return P, [], q + hq
def gv_bird(t):
    """steps into the nest, bows until her beak touches the egg, draws it into the middle, steps back to her place"""
    pos = keys(t, [(GV_BSTEP[0], BIRD_P), (GV_BSTEP[1], BIRD_P2), (GV_BBACK[0], BIRD_P2), (GV_BBACK[1], BIRD_P)], ease=lambda u: u)
    yaw = kf(t, [(GV_BSTEP[0], BIRD_YAW), (GV_BSTEP[1], BIRD_YAW2), (GV_BBACK[0], BIRD_YAW2), (GV_BBACK[1], BIRD_YAW)])
    step = None
    if GV_BSTEP[0] < t < GV_BSTEP[1]: step = seg01(t, *GV_BSTEP) * TAU
    if GV_BBACK[0] < t < GV_BBACK[1]: step = seg01(t, *GV_BBACK) * TAU
    bow = kf(t, [(0.0, 0.25), (GV_BOW[0], 0.35), (GV_BOW[1], 1.3), (GV_NUDGE[0], 1.3), (GV_NUDGE[1], 1.15), (GV_NUDGE[1] + 0.8, 0.7), (GV_BBACK[1], 0.55),
                 (GV_CARD, 0.5), (GV_END, 0.55)])
    turn = kf(t, [(GV_NUDGE[1], 0.0), (GV_NUDGE[1] + 1.0, 0.2), (GV_END, 0.25)])
    call = 0.3 * math.sin(PI * seg01(t, GV_BOW[1] + 0.2, GV_BOW[1] + 0.5)) + 0.45 * math.sin(PI * seg01(t, GV_CARD + 0.2, GV_CARD + 0.6))
    wings = 0.15 + 0.3 * math.sin(PI * seg01(t, GV_CARD + 0.1, GV_CARD + 1.2))
    return A.rock_bird(pos, yaw, turn=turn, bow=bow, call=call, wings=wings, step=step), pos
def give_frame(t):
    P, eg, kq = gv_knight(t)
    bq, bp = gv_bird(t)
    e2 = gv_egg(t)
    lay = [A.ridge(), A.nest(NEST), bq, kq, eg, e2 or [], shadow(P, y=0.004)]
    if t < GV_RIM[0]:                                                  # A: v4 crane down from high (the clifftop, the valley below) to the wide
        u = sm(seg01(t, 0.0, 3.4))
        pos = lerpv(V((7.2, 5.4, 9.8)), V((4.9, 2.5, 4.4)), u); tgt = lerpv(V((-0.8, -0.2, -3.6)), V((0.4, 0.8, -0.4)), u); fov = 60 - 4 * u
    elif GV_REL[0] - 0.2 <= t < GV_PULL[0] + 0.3:                      # B2: insert, low and close: hands, egg and beak in one frame
        pos = V((0.95, 1.1, 2.25)); tgt = V((0.25, 0.66, -0.12)); fov = 50
    elif t < GV_NUDGE[1] + 0.4:                                        # B: the handoff, two-shot
        pos = V((-0.05, 1.15, 2.8)); tgt = V((-0.1, 0.78, -0.15)); fov = 56
    elif t < GV_HELM_UP[0] - 0.6:                                      # C: his empty hands; nothing comes back. QUEST COMPLETE
        pos = V((2.85, 1.55, 0.9)); tgt = V((1.0, 1.25, -0.45)); fov = 48
    else:                                                              # D: wide: helmet off, set down by the nest
        pos = V((3.6, 1.5, 3.1)); tgt = V((0.9, 0.85, -0.3)); fov = 52
    img, cf = render(lay, pos, tgt, fov, sun_x=0.42)
    def ov(im, d):
        card(im, 'complete', t, GV_CARD, GV_CARD + 3.4)
        if t < GV_RIM[0] - 0.3:                                       # the quest marker: this is the owner's nest
            xy = to_screen(cf, NEST + V((0, 2.6 + 0.12 * math.sin(t * 5.0), 0)))
            if xy:
                x, y = int(xy[0]), int(xy[1]); k_ = 1 - ss(t, GV_RIM[0] - 0.6, GV_RIM[0] - 0.3)
                if k_ > 0.5:
                    d.polygon([(x - 34, y - 40), (x + 34, y - 40), (x, y + 8)], fill=(24, 20, 16)); d.polygon([(x - 24, y - 34), (x + 24, y - 34), (x, y - 2)], fill=GLD)
                    lab = "OWNER'S NEST"; w_ = font.width(lab, 4)
                    for ox in (-4, 0, 4):
                        for oy in (-4, 0, 4): font.text(d, lab, x - w_ // 2 + ox, y - 92 + oy, (0, 0, 0), 4, None)
                    font.text(d, lab, x - w_ // 2, y - 92, GLD, 4, None)
    return img, cf, ov
font.check("OWNER'S NEST")

# ================================================================== END (v4): the mirror of the cold open, so the reel loops (Enes 2 Dec)
# the same road, camera and walk as frame 0 - helmet off, the chick in the upturned helmet; he sets it down by the road, walks on,
# it snaps back into his hands: CANNOT DROP. The cut back to frame 0 (the egg) closes the loop.
E_PUT = (0.75, 1.55); E_REL = 1.6; E_UP = (1.7, 2.3); E_WALK2 = (2.3, 3.4); E_GONE = 2.85; E_BACK = (3.0, 3.45); E_CARD = 3.45; E_END = 5.4
E_B0 = V((-0.05, 0.0, 6.55)); E_SPOT = E_B0 + hd.Ry(Q.O_YAW) @ V((0.42, 0.19, 0.45))
E_CHICK_YAW = 2.25                                                     # facing the camera
def e_helm_faces(c, yaw, t):
    return A.helmet(c, yaw=-0.3 + (yaw - K_YAW_NEST)) + A.chick(c + V((0, -0.099, -0.012)), E_CHICK_YAW, tilt=0.15 * math.sin(t * 3),
                                                                 call=0.35 * math.sin(PI * seg01(t, E_BACK[1] + 0.5, E_BACK[1] + 0.8)))
def e_knight(t):
    yaw = Q.O_YAW; R = hd.Ry(yaw)
    bp, dist = walk_keys(t, [(0.0, (0.05, 7.45)), (0.62, (-0.05, 6.55)), (E_WALK2[0], (-0.05, 6.55)), (E_WALK2[1], (-0.25, 5.62))])
    walking = t < 0.62 or E_WALK2[0] < t < E_WALK2[1]
    held = bp + R @ V((0.0, 1.12, 0.36)); rr, ll = rest_hands(bp, yaw)
    cr = ss(t, *E_PUT) * (1 - ss(t, *E_UP))
    P = dict(base=tuple(bp), yaw=yaw, crouch=0.45 * cr, lean=0.1 + 0.5 * cr, mouth='smile', eyes='open', brow=-0.1,
             head=(0.0, -0.3 - 0.3 * cr, 0.0), rgrip=0.4, lgrip=0.4, rpalm_local=False, lpalm_local=False)
    if walking: P.update(walk=dist * 9.0, stride=0.38, lift=0.12)
    if t < E_PUT[0]: helm = held
    elif t < E_GONE: helm = lerpv(held, E_SPOT, ss(t, *E_PUT)) if t < E_PUT[1] else E_SPOT
    else: helm = held
    on_hands = t < E_REL or t >= E_BACK[0] - 0.06
    hr = helm + R @ V((0.15, -0.02, -0.02)); hl = helm + R @ V((-0.15, -0.02, -0.02))
    if t < E_BACK[0] - 0.06:
        u = ss(t, E_REL, E_REL + 0.45)
        P['rh_w'] = lerpv(hr, rr, u); P['lh_w'] = lerpv(hl, ll, u)
    else:                                                              # the game takes his arms back up (as O_SNAP)
        u = ss(t, E_BACK[0] - 0.06, E_BACK[0] + 0.03)
        P['rh_w'] = lerpv(rr, hr, u); P['lh_w'] = lerpv(ll, hl, u)
        P['eyes'] = 'wide'; P['mouth'] = 'o' if t < E_CARD + 0.6 else 'neutral'; P['brow'] = -0.35
        P['head'] = (0.0, kf(t, [(E_BACK[0], -0.3), (E_BACK[1], -0.5), (E_END, -0.4)]), 0.0)
    P['rpalm'] = tuple(R @ V((-1, 0.3, 0))); P['lpalm'] = tuple(R @ V((1, 0.3, 0)))
    if t < E_GONE: hq = e_helm_faces(helm, yaw, t) if t < E_GONE else []
    else: hq = Q.respawn_out(e_helm_faces(E_SPOT, Q.O_YAW, t), t, E_GONE, life=0.45) + Q.respawn_in(e_helm_faces(held, yaw, t), t, *E_BACK)
    return P, hq
def end_frame(t):
    P, hq = e_knight(t)
    lay = Q.gate_layers(1.0, 0.0) + [KNX(P, helmet_on=False), hq, A.contact_shadow(P['base'][0], P['base'][2], 0.34, 0.2, y=0.006)]
    if E_PUT[1] - 0.1 <= t < E_GONE + 0.45: lay.append(A.contact_shadow(E_SPOT[0], E_SPOT[2], 0.2, 0.18, y=0.007))
    pos = V((3.45, 1.55, 4.15)); tgt = V((-0.75, 1.0, 6.55))               # the cold open's shot A, exactly
    pos = tgt + (pos - tgt) * (1 - 0.07 * ss(t, E_BACK[0], E_END))
    img, cf = render(lay, pos, tgt, 54, sun_x=0.12)
    def ov(im, d):
        secs = int(max(0, t) + 3)
        objectives(d, t, 0.0, [('BABYSIT', (125, 182, 233), None, f'DAY 1   00:00:{secs:02d}')])
        card(im, 'cannot_drop', t, E_CARD, E_END + 5)
    return img, cf, ov
for _i in range(10): font.check(f'DAY 1   00:00:0{_i}')

# ================================================================== the reel
PIECES = [('open', Q.O_END, Q.open_frame), ('flash', F_END, flash_frame), ('merchant', M_END, merchant_frame), ('bird', B_END, bird_frame),
          ('gate', Q.G_END, Q.gate_frame), ('after', A_END, after_frame), ('span', S_END, span_frame), ('give', GV_END, give_frame),
          ('hatch', Q.H_END, Q.hatch_frame), ('end', E_END, end_frame)]
T0S = {}; _a = 0.0                                                     # SOURCE timeline (v1/v2 cut, 4:19): the animation clocks
for _n, _d, _f in PIECES: T0S[_n] = _a; _a += _d
DUR_S = round(_a, 3)

# ---- v3 (2 Dec, Enes: "too slow", add voices): voice lines + an edit list of kept source spans per piece (no re-timing of the animation)
# VO: (key, piece, source-local start). Narrator N = Betul clone, merchant M = Enes clone (tools/tts/qe.py, briefs/quest_egg_voice_sheet.md)
VO_DIR = os.path.join(ROOT, 'tts', 'qe')
try: _VJ = json.load(open(os.path.join(VO_DIR, 'script.json'), encoding='utf-8'))
except Exception: _VJ = None
VO_TEXT = ["You can't drop a quest item. Every player knows that rule.", "But this one is an egg. And the city gate closes at sunset.",
           "He found it on a bridge.", "So he set it down and walked away. It didn't take the hint.",
           "...and it's knocking.", "Ah, there it is! My egg!", "It rolled off my cart this morning.", "I'll take it from here, sir.",
           "Quest items only stay with their real owner.", "It's... a very loyal egg.", "Nope!", "The real owner had come looking.",
           "She called twice. The egg answered twice.", "One step from finishing the quest... and then the sunset bell rang.",
           "He could still make it inside. Alone.", "Quest failed. But now he knew the owner.", "Her nest was across the old bridge. Half of it was gone.",
           "Good thing a knight's shield is basically a plank.", "You can't drop a quest item...", "...but you can give it back.",
           "Of course, in an RPG, every finished quest starts a new one.",
           # v4 (Enes 2 Dec): EARLIER / NOW spoken, the title spoken, the card lines apart, the merchant's two silent boxes voiced, the refusal said
           "Earlier that day.", "Back to now.", "Return to owner.", "Owner... unknown.", "Why can't you drop quest items?",
           "Pleasure doing business!", "The owner flew off... and the gate was closing.", "The gate opens at dawn, sir!"]
VO_SPK = 'NNNNNMMMNMMNNNNNNNNNN' + 'NNNNNMNM'
VO_PLAN = [3.4, 3.4, 1.5, 3.6, 1.3, 1.8, 2.0, 1.6, 2.6, 1.8, 0.6, 2.0, 2.8, 4.0, 2.4, 2.6, 3.4, 2.8, 1.8, 1.8, 3.6, 1.2, 1.0, 1.1, 1.4, 1.8, 1.5, 2.8, 1.7]
def vo_dur(i):
    k = f'{i:02d}'
    return float(_VJ['dur'][k]) if _VJ and k in _VJ.get('dur', {}) else VO_PLAN[i]
_BELL_END = B_BELL + 0.25                                              # line 13 ends on the bell
VO = [(0, 'open', 0.05), (1, 'open', 4.4), (25, 'open', Q.O_TITLE + 0.5),
      (21, 'flash', 0.45), (2, 'flash', 12.75), (23, 'flash', F_CARD + 0.15), (24, 'flash', 17.75), (3, 'flash', 20.4), (22, 'flash', F_FF + 0.1), (4, 'flash', 34.7),
      (5, 'merchant', M_LINES[0][0] + 0.15), (6, 'merchant', M_LINES[1][0] + 0.15), (7, 'merchant', M_LINES[2][0] + 0.15), (26, 'merchant', M_LINES[3][0] + 0.15),
      (8, 'merchant', 35.3), (9, 'merchant', M_LINES[4][0] + 0.55), (10, 'merchant', M_LINES[6][0] + 0.05),
      (11, 'bird', 5.0), (12, 'bird', B_CLICKS[1] + 0.3), (13, 'bird', _BELL_END - vo_dur(13)), (27, 'bird', B_LEFT - 0.2),
      (14, 'gate', 0.5), (15, 'after', A_FAIL + 0.1), (28, 'after', A_LINE[0] + 0.2), (16, 'span', 2.0), (17, 'span', S_LAY[1] + 0.2),
      (18, 'give', GV_OUT[0] + 0.1), (19, 'give', GV_CARD - 0.15 - vo_dur(19)), (20, 'hatch', Q.H_CARD + 0.05)]
_VI = dict((k, i) for i, (k, _, _) in enumerate(VO))
def _vend(k, pad=0.3):                                                  # a span that holds line k runs until the line is over
    _, p, s0 = VO[_VI[k]]; return s0 + vo_dur(k) + pad
KEEP = {
    'flash': [(0.0, max(2.0, _vend(21))), (F_CROUCH[0] + 0.1, max(24.6, _vend(3))), (30.8, F_END)],
    'merchant': [(2.6, M_LINES[0][0] + 0.1), (M_LINES[0][0] + 0.1, max(M_LINES[0][0] + 2.1, _vend(5))), (M_LINES[1][0] - 0.1, max(M_LINES[1][0] + 2.2, _vend(6))),
                 (M_LINES[2][0] - 0.1, max(M_LINES[2][0] + 1.9, _vend(7))), (M_HAND[0] - 0.2, _vend(26, 0.25)), (31.8, max(41.8, _vend(9))), (M_LINES[5][0] - 0.1, 49.4)],
    'bird': [(1.4, max(7.0, _vend(11, 0.2))), (9.4, 11.6), (16.6, 18.4), (19.0, max(22.6, _vend(12, 0.2))), (min(27.6, VO[_VI[13]][2] - 0.3), max(37.0, _vend(27, 0.2))),
             (39.4, B_END)],
    'after': [(0.8, max(4.6, _vend(15, 0.2))), (A_LINE[0] - 0.1, max(A_LINE[0] + 2.4, _vend(28)))],
    'span': [(1.6, max(6.2, _vend(16, 0.2))), (6.6, 9.8), (13.2, 19.2), (S_CROSS[0], S_FAR[0]), (27.0, 32.4)],
    'give': [(0.0, 14.4), (15.8, 21.6), (22.2, 29.4)]}
def _merge(sp):
    out = []
    for a, b in sp:
        if out and a <= out[-1][1] + 1e-6: out[-1] = (out[-1][0], max(out[-1][1], b))
        else: out.append((a, b))
    return out
_D_S = dict((n, d) for n, d, _ in PIECES)
for _n in _D_S: KEEP[_n] = _merge(KEEP.get(_n, [(0.0, _D_S[_n])]))
T0 = {}; _a = 0.0                                                      # NEW (cut) timeline
for _n, _d, _f in PIECES: T0[_n] = _a; _a += sum(b - a for a, b in KEEP[_n])
DUR = round(_a, 3); N = int(round(DUR * FPS))
_D = dict((n, sum(b - a for a, b in KEEP[n])) for n, _, _ in PIECES)
def new2src(n, nl):
    x = nl
    for a, b in KEEP[n]:
        if x < b - a: return a + x
        x -= b - a
    a, b = KEEP[n][-1]; return b - 1e-3
def src2new(n, sl):
    x = 0.0
    for a, b in KEEP[n]:
        if a - 1e-6 <= sl < b: return T0[n] + x + (sl - a)
        x += b - a
    raise ValueError(f'{n} {sl:.2f} is cut')
VO_T = [(k, src2new(p, s0)) for k, p, s0 in VO]                         # line key, start on the new timeline
def fr(x): return int(round(x * FPS))
GROUPS = [('s1', 'open', 'flash'), ('s2', 'merchant', 'merchant'), ('s3', 'bird', 'after'), ('s4', 'span', 'give'), ('s5', 'hatch', 'end')]
SEQS = [(g, fr(T0[a]), fr(T0[b] + _D[b])) for g, a, b in GROUPS]
def _qa_frame(t):
    n_, lt, f_ = piece(t)
    smoothed(f_, lt) if n_ in NEW else f_(lt)
QA = dict(fps=FPS, dur=DUR, frame=_qa_frame, scenes=[dict(id=n_, t0=T0[n_]) for n_, _, _ in PIECES])
def piece(t):
    """new time -> (piece, SOURCE local time, frame function)"""
    for n, d, f in PIECES:
        if t < T0[n] + _D[n]: return n, new2src(n, t - T0[n]), f
    n, d, f = PIECES[-1]; return n, d - 1e-3, f
NO_SUB = (21, 22, 23, 25)                                             # already on screen: EARLIER THAT DAY / >> NOW / the card / the title
def subtitle(d, t):
    """the narrator's line, plain outlined pixel text at the bottom (the merchant has his RPG box)"""
    cur = [(t0, k) for k, t0 in VO_T if VO_SPK[k] == 'N' and t0 - 0.05 <= t < t0 + vo_dur(k) + 0.25]
    for t0, k in sorted(cur)[-1:]:                                     # only the newest line (no two rows on top of each other)
        if k in NO_SUB: continue
        words = VO_TEXT[k].upper().split(); rows = [' '.join(words)]
        if font.width(rows[0], 4) > 1500:                              # two balanced rows (no orphan word)
            i = min(range(1, len(words)), key=lambda i: max(font.width(' '.join(words[:i]), 4), font.width(' '.join(words[i:]), 4)))
            rows = [' '.join(words[:i]), ' '.join(words[i:])]
        y0 = 1000 - 40 * len(rows)
        n_, lt_, _ = piece(t)                                          # an RPG box is up (v4: 1:04 overlap): sit above its name tag
        boxes = [(a_, b_) for a_, b_, _, _ in M_LINES] if n_ == 'merchant' else ([A_LINE] if n_ == 'after' else [])
        if any(a_ - 0.05 <= lt_ < b_ for a_, b_ in boxes): y0 = 740 - 40 * len(rows)
        for j, r in enumerate(rows):
            x = (1920 - font.width(r, 4)) // 2; y = y0 + 40 * j
            for ox in (-4, 0, 4):
                for oy in (-4, 0, 4): font.text(d, r, x + ox, y + oy, (0, 0, 0), 4, None)
            font.text(d, r, x, y, (255, 255, 255), 4, None)
for _s in VO_TEXT: font.check(_s)
NEW = ('flash', 'merchant', 'bird', 'after', 'span', 'give', 'end')
def smoothed(f, lt):
    global _CAP, _HIST
    hist = []
    for k in range(1, len(_W)):
        _CAP = []; f(max(0.0, lt - 0.05 * k)); hist.append(_CAP)
    _CAP = None; _HIST = hist; _IDX[0] = 0
    try: return f(lt)
    finally: _HIST = None
def frame_final(t):
    Q.CUR_T = t
    n, lt, f = piece(t)
    img, cf, ov = smoothed(f, lt) if n in NEW else f(lt)
    im = Image.fromarray(np.clip(post.upscale(img, S), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    ov(im, d)
    if n == 'open': im = Q.title(im, lt, Q.O_TITLE, Q.O_END)
    arr = np.asarray(im).astype(np.float32)
    if n == 'open':
        arr = fx.flash(arr, lt, Q.O_BACK[1], 0.08, (200, 236, 255), 0.35)
        if Q.O_D <= lt: arr = fx.shake(arr, lt, Q.O_D + 0.45, 0.4, 10)
        if Q.O_B <= lt < Q.O_C: arr = fx.shake(arr, lt, Q.O_B + 0.12, 0.25, 8)
    if n == 'gate': arr = fx.shake(arr, lt, Q.G_DROP[1], 0.4, 16)
    if n == 'flash':
        arr = fx.flash(arr, lt, F_BACK[1], 0.08, (200, 236, 255), 0.35); arr = flash_post(arr, lt)
    if n == 'merchant':
        arr = fx.flash(arr, lt, M_RET[1], 0.08, (200, 236, 255), 0.35)
        if lt >= M_PASS[0] + 0.6: arr = fx.shake(arr, lt, M_PASS[0] + 0.6, 0.45, 6)
    if n == 'bird':
        arr = fx.shake(arr, lt, B_LAND, 0.35, 10)
        if lt >= B_BELL: arr = fx.shake(arr, lt, B_BELL, 0.25, 5)
    if n == 'give': arr = fx.flash(arr, lt, GV_CARD, 0.1, (220, 255, 230), 0.25)
    if n == 'end': arr = fx.flash(arr, lt, E_BACK[1], 0.08, (200, 236, 255), 0.35)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    if n == 'flash': flash_ov2(d, lt)
    if VERT: return np.asarray(vertical(im, t)).astype(np.float32)
    subtitle(d, t)
    return np.asarray(im).astype(np.float32)
# ------------------------------------------------------------------ 9:16 cut for Shorts / Reels / TikTok (Enes 2 Dec: VERT=1, mastered at 1.1x)
# the 16:9 picture full width in the middle over a blurred, darkened copy of itself; the title on top; big subtitles below (all spoken lines)
VERT = bool(os.environ.get('VERT')); VW, VH = 1080, 1920; V_Y0 = (VH - 608) // 2
def _outlined(d, txt, x, y, col, sc, o=5):
    for ox in (-o, 0, o):
        for oy in (-o, 0, o): font.text(d, txt, x + ox, y + oy, (0, 0, 0), sc, None)
    font.text(d, txt, x, y, col, sc, None)
def _rows(text, sc, wmax):
    rows = [[]]
    for w in text.split():
        if rows[-1] and font.width(' '.join(rows[-1] + [w]), sc) > wmax: rows.append([])
        rows[-1].append(w)
    return [' '.join(r) for r in rows]
def vertical(im, t):
    from PIL import ImageFilter
    sm_ = im.resize((240, 135), Image.BILINEAR); cw = int(135 * VW / VH)
    bg = sm_.crop(((240 - cw) // 2, 0, (240 + cw) // 2, 135)).filter(ImageFilter.GaussianBlur(3)).resize((VW, VH), Image.BILINEAR)
    bg = Image.fromarray((np.asarray(bg).astype(np.float32) * 0.42).astype(np.uint8))
    bg.paste(im.resize((VW, 608), Image.LANCZOS), (0, V_Y0)); d = ImageDraw.Draw(bg)
    d.rectangle((0, V_Y0 - 4, VW, V_Y0 - 1), fill=GLD); d.rectangle((0, V_Y0 + 608, VW, V_Y0 + 611), fill=GLD)
    for txt, y, col in (("WHY CAN'T YOU", V_Y0 - 250, WHT), ('DROP QUEST ITEMS?', V_Y0 - 160, (255, 214, 96))):
        _outlined(d, txt, (VW - font.width(txt, 9)) // 2, y, col, 9, 6)
    cur = [(t0, k) for k, t0 in VO_T if k != 25 and t0 - 0.05 <= t < t0 + vo_dur(k) + 0.25]
    for t0, k in sorted(cur)[-1:]:
        col = WHT if VO_SPK[k] == 'N' else (255, 214, 96)
        for j, r in enumerate(_rows(VO_TEXT[k].upper(), 7, 1000)):
            _outlined(d, r, (VW - font.width(r, 7)) // 2, V_Y0 + 608 + 70 + j * 74, col, 7)
    return bg

# ================================================================== sound (no voices: footsteps, wings, bell, chains, clicks, calls, RPG text blips, a small chiptune)
def build_audio(path):
    import soundfile as sf_
    T0 = T0S                                                           # every sound below is placed on the SOURCE clock, then cut (KEEP)
    s = Sound(DUR_S + 0.5, loop=False, seed=17); sr = s.sr; n = s.n
    def _fshort(x, lo=None, hi=None):                                  # Sound.filt_short pads every short sound to the whole 4-min buffer
        N_ = 1 << int(np.ceil(np.log2(2 * len(x) + 1))); X = np.fft.rfft(np.concatenate([x, np.zeros(N_ - len(x))])); fr = np.fft.rfftfreq(N_, 1 / sr); m_ = np.ones_like(fr)
        if lo: m_ *= 1 / (1 + (lo / np.maximum(fr, 1e-3)) ** 4)
        if hi: m_ *= 1 / (1 + (fr / hi) ** 4)
        return np.fft.irfft(X * m_, N_)[:len(x)]
    s.filt_short = _fshort
    BED = np.zeros(n); FX = np.zeros(n); MUS = np.zeros(n)
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    def tone(t0, m, d, v, dec=3.0, att=0.005, buf=None, harm=(1.0,)):
        f = 440 * 2 ** ((m - 69) / 12); tt = s.T(d); x = sum(a * np.sin(2 * np.pi * f * (k + 1) * tt) for k, a in enumerate(harm))
        put(FX if buf is None else buf, x * np.minimum(1, tt / att) * np.exp(-tt * dec), t0, v)
    def thud(t0, f=60, v=0.1, d=0.3, buf=None): tt = s.T(d); put(FX if buf is None else buf, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 14), t0, v)
    def step(t0, v=0.035, seed=0, hi=1400):
        x = s.filt_short(s.noise(0.09, 900 + seed), lo=120, hi=hi) * np.exp(-s.T(0.09) * 45); put(FX, x, t0, v); thud(t0, 70, v * 1.4, 0.12)
    def steps(a, b, every, v=0.035, seed=0, hi=1400):
        k = 0; x = a
        while x < b: step(x, v, seed + k, hi); x += every; k += 1
    def click(t0, v=0.09):
        tt = s.T(0.03); x = (np.sin(2 * np.pi * 2900 * tt) + 0.6 * np.sin(2 * np.pi * 4700 * tt)) * np.exp(-tt * 260)
        x += s.filt_short(s.noise(0.03, int(t0 * 100)), lo=2500, hi=9000) * np.exp(-tt * 300) * 0.5; put(FX, x, t0, v)
    def call(t0, v=0.10, f0=1250, f1=720, d=0.24):
        tt = s.T(d); f = f0 + (f1 - f0) * (tt / d) ** 0.7; ph = 2 * np.pi * np.cumsum(f) / sr
        x = (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.sin(np.pi * tt / d) ** 0.6 * (1 + 0.25 * np.sin(2 * np.pi * 38 * tt))
        put(FX, x, t0, v)
    def screech(t0, v=0.16): call(t0, v, 1500, 600, 0.55)
    def peep(t0, v=0.06, f0=2600, f1=3400, d=0.12):
        tt = s.T(d); f = f0 + (f1 - f0) * tt / d; ph = 2 * np.pi * np.cumsum(f) / sr; put(FX, np.sin(ph) * np.sin(np.pi * tt / d), t0, v)
    def bell(t0, v=0.09):
        tt = s.T(3.5); x = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * dk) for f, a, dk in ((220, 1, 1.0), (440, 0.6, 1.6), (587, 0.45, 2.2), (880, 0.3, 3.0), (1174, 0.2, 4)))
        put(FX, x * np.minimum(1, tt / 0.004), t0, v)
    def chains(t0, t1, rate=14, v=0.035, seed=3):
        x = t0; k = 0
        while x < t1:
            tt = s.T(0.04); f = 1800 + 900 * fx.hsh(k, seed)
            put(FX, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 120) + s.filt_short(s.noise(0.04, k + seed), lo=2000, hi=7000) * np.exp(-tt * 160) * 0.6, x, v)
            x += 1.0 / rate * (0.7 + 0.6 * fx.hsh(k, seed + 1)); k += 1
    def crack(t0, v=0.08, seed=0):
        x = s.filt_short(s.noise(0.06, 300 + seed), lo=1500, hi=8000) * np.exp(-s.T(0.06) * 70); put(FX, x, t0, v)
    def rustle(t0, d=0.5, v=0.04, seed=0):
        tt = s.T(d); put(FX, s.filt_short(s.noise(d, 500 + seed), lo=1200, hi=6000) * np.sin(np.pi * tt / d) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 9 * tt))), t0, v)
    def clank(t0, v=0.07, f=620, seed=0):
        tt = s.T(0.5); x = sum(a * np.sin(2 * np.pi * f * m_ * tt) * np.exp(-tt * dk) for m_, a, dk in ((1, 1, 9), (2.76, 0.5, 14), (5.4, 0.25, 20)))
        put(FX, x + s.filt_short(s.noise(0.5, 40 + seed), lo=2000, hi=8000) * np.exp(-tt * 60) * 0.4, t0, v)
    def scrape(t0, d=0.5, v=0.04, seed=0):
        tt = s.T(d); put(FX, s.filt_short(s.noise(d, 70 + seed), lo=1800, hi=5000) * np.sin(np.pi * tt / d) * (1 + 0.5 * np.sin(2 * np.pi * 31 * tt)), t0, v)
    def creak(t0, v=0.035, f0=420, d=0.35):
        tt = s.T(d); f = f0 * (1 + 0.15 * np.sin(2 * np.pi * 3 * tt)); ph = 2 * np.pi * np.cumsum(f) / sr
        put(FX, np.sign(np.sin(ph)) * 0.4 * np.sin(np.pi * tt / d) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 23 * tt))), t0, v)
    def splash(t0, v=0.10):
        tt = s.T(0.9); put(FX, s.filt_short(s.noise(0.9, 88), lo=400, hi=7000) * np.exp(-tt * 5) * np.minimum(1, tt / 0.01), t0, v); thud(t0, 90, v * 0.8, 0.2)
    def bloop(t0, v=0.08):
        tt = s.T(0.25); put(FX, np.sin(2 * np.pi * (500 + 1400 * tt / 0.25) * tt) * np.exp(-tt * 10), t0 - 0.12, v)
    def buzz(t0, v=0.06):
        for i, m in enumerate((50, 47)): tone(t0 + i * 0.13, m, 0.12, v, dec=6, harm=(1, 0, 0.5, 0, 0.3))
    def chime(t0, v=0.06):
        for i, m in enumerate((79, 84, 88)): tone(t0 + i * 0.09, m, 0.5, v, dec=5, harm=(1, 0, 0.3))
    def wings(a, b, rate, v=0.08, seed=20):
        x = a; k = 0
        while x < b: put(FX, sfx.whoosh(0.22, 120, 500, seed=seed + k), x, v); x += 1.0 / rate; k += 1
    def speak(t0, text, f0=190, v=0.05, seed=0, muffle=False):
        """RPG text blips: one short voiced 'bip' per typed letter pair, pitch wandering by speaker"""
        for i, tb in enumerate(blip_times(t0, text)):
            f = f0 * (1 + 0.22 * (fx.hsh(i, seed) - 0.5)); tt = s.T(0.055)
            x = (np.sin(2 * np.pi * f * tt) + 0.5 * np.sign(np.sin(2 * np.pi * f * tt)) * 0.5 + 0.3 * np.sin(2 * np.pi * 2.02 * f * tt))
            x = x * np.minimum(1, tt / 0.004) * np.exp(-tt * 38)
            if muffle: x = s.filt_short(x, lo=None, hi=700)
            put(FX, x, tb, v * (0.6 if muffle else 1.0))
    def music(a, b, v=1.0, bpm=96, mel=(72, 74, 76, 79, 76, 74, 72, 67), bass=(48, 43, 45, 41), harm=(1.0, 0.0, 0.3), dec=5):
        bt = 60 / bpm; x = a; k = 0
        while x < b - bt:
            tone(x, mel[k % len(mel)], bt * 0.95, 0.013 * v, dec=dec, harm=harm, buf=MUS)
            if k % 2 == 0 and bass: tone(x, bass[(k // 2) % len(bass)], bt * 1.9, 0.02 * v, dec=2.5, harm=(1.0, 0.5, 0.25), buf=MUS)
            x += bt; k += 1
    def pad(a, d, notes, v=0.03, att=0.6):
        for m in notes: tone(a, m, d, v, dec=0.6, att=att, buf=MUS, harm=(1.0, 0.4, 0.2))
    def wind(a, b, v=0.05, seed=77):
        d = b - a; tt = s.T(d); env_ = np.minimum(1, tt / 0.6) * np.minimum(1, (tt[-1] - tt) / 0.6)
        put(BED, s.filt_short(s.noise(d, seed), lo=150, hi=1200) * env_ * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * tt)), a, v)
    dips = []
    BED += s.filt(s.rng.normal(0, 1, n), lo=90, hi=900) * 0.016                       # outdoor air under everything

    # ---- open (as in the approved preview)
    o = T0['open']
    for i in range(3): step(o + 0.05 + i * 0.21, seed=i)
    put(FX, sfx.whoosh(0.35, 300, 1800, seed=1), o + Q.O_TOSS - 0.12, 0.10)
    thud(o + Q.O_LAND, 85, 0.12, 0.2); thud(o + Q.O_LAND + 0.3, 95, 0.05, 0.15)
    put(FX, sfx.dissolve(0.6, 4), o + Q.O_GONE, 0.18); bloop(o + Q.O_BACK[1]); buzz(o + Q.O_CARD + 0.02)
    bell(o + Q.O_B); put(FX, sfx.impact(0.4, 220, 90, seed=5, body=0.6), o + Q.O_B + 0.12, 0.12)
    chains(o + Q.O_B + 0.25, o + Q.O_D, rate=16)
    music(o + Q.O_C, o + Q.O_SCREECH, v=1.0, bpm=150, mel=(76, 79, 81, 79, 76, 74, 76, 79))
    for i in range(int((Q.O_SCREECH - Q.O_RUN) / 0.19)): step(o + Q.O_RUN + 0.05 + i * 0.19, 0.04, seed=10 + i)
    screech(o + Q.O_SCREECH)
    put(FX, sfx.whoosh(0.9, 160, 900, seed=7), o + Q.O_D + 0.15, 0.22); wings(o + Q.O_D + 0.2, o + Q.O_D + 1.0, 3.6)
    wind(o + Q.O_D, o + Q.O_TITLE + 0.3)
    tone(o + Q.O_D2 - 0.2, 45, 2.6, 0.05, dec=0.8, att=0.4, buf=MUS, harm=(1.0, 0.5, 0.25))
    put(MUS, sfx.riser(1.0, 12) * 0.5, o + Q.O_TITLE - 0.9, 0.06); thud(o + Q.O_TITLE, 55, 0.18, 0.5)
    music(o + Q.O_TITLE, o + Q.O_END, v=1.1, bpm=96)

    # ---- flash: rewind, a soft memory tune, the find, the first return; fast-forward; two clicks
    f = T0['flash']
    put(FX, sfx.rewind(0.8, 16), f, 0.12)
    music(f + 0.8, f + F_LIFT[1], v=0.7, bpm=80, mel=(79, 76, 72, 76, 79, 84, 83, 79), bass=(48, 52), harm=(1.0, 0.0, 0.15, 0.0, 0.1), dec=3)
    steps(f + 0.85, f + F_STOP, 0.48, 0.03, seed=100, hi=2200)
    rustle(f + F_CROUCH[1] + 0.2, 0.5, 0.04); rustle(f + F_LIFT[0], 0.7, 0.05, 3)
    chime(f + F_CARD)
    music(f + F_CARD + 1.0, f + F_PUT[0], v=0.6, bpm=80, mel=(79, 81, 79, 76), bass=(48,), harm=(1.0, 0.0, 0.15), dec=3)
    rustle(f + F_PUT[1] - 0.2, 0.5, 0.04, 5); thud(f + F_REL - 0.1, 110, 0.03, 0.1)
    steps(f + F_WALK[0], f + F_WALK[1], 0.48, 0.03, seed=120, hi=2200)
    put(FX, sfx.dissolve(0.6, 4), f + F_GONE, 0.16); bloop(f + F_BACK[1])
    tone(f + F_SHRUG, 67, 0.3, 0.03, dec=6); tone(f + F_SHRUG + 0.18, 64, 0.4, 0.03, dec=5)                    # a shrug "hm"
    music(f + F_ON, f + F_FF, v=0.6, bpm=96, mel=(72, 76, 79, 76), bass=(48, 43), harm=(1.0, 0.0, 0.15), dec=3)
    steps(f + F_ON, f + F_FF, 0.45, 0.03, seed=140, hi=2200)
    put(FX, sfx.rewind(0.8, 16)[::-1].copy(), f + F_FF + 0.1, 0.06); put(FX, sfx.glitch(0.4, 15), f + F_NOW - 0.2, 0.04)   # v4: under 'Back to now'
    chains(f + F_NOW, f + F_END, rate=5, v=0.015, seed=31)
    steps(f + F_NOW, f + F_NOW + 1.6, 0.2, 0.04, seed=160)
    click(f + F_CLICK[0]); click(f + F_CLICK[1]); dips.append(f + F_CLICK[0])
    tone(f + F_EAR[0], 40, 3.2, 0.04, dec=0.5, att=0.5, buf=MUS, harm=(1.0, 0.5))
    steps(f + F_GO, f + F_END, 0.2, 0.04, seed=180)
    music(f + F_GO, f + F_END + 0.2, v=0.9, bpm=150, mel=(76, 79, 81, 79, 76, 74, 76, 79))

    # ---- merchant
    m = T0['merchant']
    steps(m, m + M_ARRIVE, 0.2, 0.04, seed=200)
    music(m + 5.0, m + M_GONE - 0.3, v=0.75, bpm=116, mel=(72, 76, 79, 76, 74, 77, 79, 77), bass=(48, 55, 53, 55), harm=(1.0, 0.0, 0.4, 0.0, 0.2), dec=6)
    for a_, b_, nm, tx in M_LINES:
        if nm == 'MERCHANT': continue                                                  # v3/v4: all his lines are voiced (Enes clone)
        if nm == 'MERCHANT': speak(m + a_, tx, f0=165, v=0.045, seed=int(a_))
        else:
            for k_ in range(3): tone(m + a_ + 0.12 + k_ / CPS, 76, 0.05, 0.02, dec=30)
    put(FX, sfx.whoosh(0.3, 300, 1400, seed=3), m + M_HAND[0] + 0.4, 0.05)
    rustle(m + M_PUT[1] - 0.3, 0.4, 0.04, 9); creak(m + M_LID[0], 0.03, 300, 0.4); thud(m + M_LID[1], 75, 0.10, 0.25); clank(m + M_LID[1], 0.02, 300)
    thud(m + M_PAT[0] + 0.1, 120, 0.04, 0.1); thud(m + M_PAT[0] + 0.3, 120, 0.04, 0.1)
    steps(m + M_KGO[1], m + M_GONE + 0.4, 0.42, 0.03, seed=220)
    put(FX, sfx.dissolve(0.7, 4), m + M_GONE, 0.16); bloop(m + M_RET[1])
    for i, mm in enumerate((67, 66, 65, 64)): tone(m + M_RET[1] + 0.35 + i * 0.22, mm, 0.3 if i < 3 else 0.8, 0.035, dec=4 if i < 3 else 1.5, harm=(1, 0.5, 0.3))   # wah-wah
    creak(m + M_OPEN[0], 0.03, 340, 0.5); chime(m + M_CARD, 0.04)
    music(m + M_LINES[4][0] + 0.2, m + M_SCREECH, v=0.5, bpm=70, mel=(67, 66), bass=(43,), dec=4)
    screech(m + M_SCREECH, 0.15); put(FX, sfx.whoosh(1.0, 160, 900, seed=9), m + M_SHADOW[0], 0.22)
    for k_ in range(3):                                                # v4: three big slow wingbeats - a low WHUMP + air each, the ground shakes
        tb_ = m + M_PASS[0] + 0.15 + k_ * 0.55
        thud(tb_, 42, 0.30, 0.6); thud(tb_ + 0.02, 70, 0.12, 0.3); put(FX, sfx.whoosh(0.5, 70, 420, seed=60 + k_), tb_ - 0.12, 0.20)
    put(FX, sfx.impact(0.8, 60, 30, seed=8, body=1.2), m + M_PASS[0] + 0.6, 0.16)
    dips.append(m + M_PASS[0] + 0.3)
    wind(m + M_SHADOW[0], m + M_END + 0.2, 0.04, 81)
    steps(m + M_FLEE[0], m + M_FLEE[1], 0.16, 0.035, seed=240)

    # ---- bird: landing, shield, two calls / two clicks, the bell
    b = T0['bird']
    wings(b + 0.3, b + B_LAND, 1.4 + 0.6, 0.10, 30); screech(b + 1.0, 0.12)
    put(FX, sfx.impact(0.6, 70, 40, seed=6, body=1.0), b + B_LAND, 0.2); rustle(b + B_LAND, 0.8, 0.05, 11)
    steps(b + B_KBACK[0], b + B_KBACK[1], 0.3, 0.035, seed=260)
    pad(b + B_LAND + 0.8, B_CALLS[0] - B_LAND - 1.0, (38, 45), 0.035, 1.0)
    scrape(b + B_DRAW[0], 0.6, 0.06); clank(b + B_DRAW[1] - 0.05, 0.04, 520)
    for k_ in range(3): thud(b + B_STEPS[0] + 0.1 + k_ * 0.45, 55, 0.12, 0.3)
    call(b + B_CALLS[0], 0.10); call(b + B_CALLS[1], 0.10)
    click(b + B_CLICKS[0]); click(b + B_CLICKS[1]); dips.append(b + B_CLICKS[0])
    pad(b + B_LOWER[0], 6.0, (60, 64, 67), 0.02, 1.2)
    call(b + B_SOFT, 0.06, 900, 700, 0.3); scrape(b + B_STOW[0], 0.6, 0.04, 2)
    tt_ = s.T(B_BELL - B_CAST[0]); put(FX, np.sin(2 * np.pi * (330 + 160 * tt_ / tt_[-1]) * tt_) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * tt_)) * np.minimum(1, tt_ / 0.2), b + B_CAST[0], 0.012)
    bell(b + B_BELL); chains(b + B_BELL + 0.2, b + B_END, rate=14, v=0.03, seed=41)
    buzz(b + B_BELL + 0.08, 0.05)                                      # INTERRUPTED
    for i, mm in enumerate((64, 60, 55)): tone(b + B_LEFT + i * 0.16, mm, 0.3 if i < 2 else 0.7, 0.03, dec=4 if i < 2 else 1.8, harm=(1, 0.5, 0.3))   # the owner left
    tone(b + B_TRACK + 0.1, 52, 1.4, 0.03, dec=1.2, att=0.05, harm=(1, 0.5, 0.25, 0.12))      # GATE CLOSING alarm drone
    screech(b + B_BELL + 0.2, 0.14); wings(b + B_TAKEOFF[0], b + B_TAKEOFF[1], 2.4, 0.10, 50); rustle(b + B_TAKEOFF[0], 0.8, 0.05, 13)
    steps(b + B_RUN[0], b + B_RUN[1], 0.2, 0.04, seed=280)
    tone(b + B_TRACK, 81, 0.08, 0.04, dec=20); tone(b + B_TRACK + 0.08, 86, 0.12, 0.04, dec=15)
    steps(b + B_GO, b + B_END, 0.19, 0.04, seed=300)
    music(b + B_GO - 0.3, b + B_END + 0.1, v=1.0, bpm=150, mel=(76, 79, 81, 79, 76, 74, 76, 79))

    # ---- gate (as in the approved preview)
    g = T0['gate']
    for i in range(int(Q.G_ARRIVE / 0.2)): step(g + 0.05 + i * 0.2, 0.04, seed=40 + i)
    chains(g, g + Q.G_DROP[1], rate=9, v=0.025, seed=9)
    music(g + Q.G_PEEK[0], g + Q.G_CALLS[0] - 0.1, v=0.8, bpm=84, mel=(79, 81, 83, 86, 83, 81), bass=(55, 52))
    call(g + Q.G_CALLS[0], 0.10); call(g + Q.G_CALLS[1], 0.10)
    click(g + Q.G_CLICKS[0]); click(g + Q.G_CLICKS[1]); dips.append(g + Q.G_CLICKS[0])
    for i in range(int((Q.G_END - Q.G_TURN[1]) / 0.34)): step(g + Q.G_TURN[1] + i * 0.34, 0.035, seed=60 + i)
    put(FX, sfx.impact(1.0, 80, 35, seed=2, body=1.2), g + Q.G_DROP[1], 0.30); chains(g + Q.G_DROP[0], g + Q.G_DROP[1], rate=40, v=0.04)
    music(g + Q.G_DROP[1] + 0.4, g + Q.G_END, v=0.9, bpm=72, mel=(67, 72, 74, 76, 74, 72))

    # ---- after
    a = T0['after']
    steps(a, a + A_END, 0.36, 0.03, seed=320)
    buzz(a + A_FAIL + 0.4, 0.05); chime(a + A_NEW, 0.05)
    call(a + A_CALL, 0.05, 1100, 700, 0.3)
    music(a + 0.3, a + A_END + 0.2, v=0.8, bpm=72, mel=(67, 72, 74, 76, 74, 72, 71, 67), bass=(48, 43), harm=(1.0, 0.0, 0.2), dec=3)

    # ---- span: water, the board falls, the shield goes down
    sp = T0['span']
    d_ = S_END; tt = s.T(d_); put(BED, s.filt_short(s.noise(d_, 501), lo=200, hi=2500) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.4 * tt)) * np.minimum(1, tt / 0.5) * np.minimum(1, (tt[-1] - tt) / 0.5), sp, 0.035)
    call(sp + 1.2, 0.07); call(sp + 1.7, 0.07)
    for k_ in range(int(S_ARRIVE / 0.45)): step(sp + 0.1 + k_ * 0.45, 0.03, seed=340 + k_, hi=900); creak(sp + 0.3 + k_ * 0.9, 0.012, 380 + 30 * (k_ % 3), 0.25)
    creak(sp + S_TEST[0] + 0.2, 0.03, 300, 0.5); crack(sp + S_FALL[0], 0.08, 3); crack(sp + S_FALL[0] + 0.08, 0.05, 4); splash(sp + S_FALL[1], 0.09)
    scrape(sp + S_DRAW[0], 0.6, 0.05, 4); clank(sp + S_LAY[1] - 0.05, 0.05, 480); thud(sp + S_LAY[1] - 0.05, 90, 0.06, 0.2)
    for k_ in range(4): creak(sp + S_CROSS[0] + 0.3 + k_ * 0.6, 0.03, 260 + 20 * k_, 0.35); step(sp + S_CROSS[0] + 0.3 + k_ * 0.6, 0.03, seed=360 + k_, hi=900)
    steps(sp + S_FAR[0], sp + S_END, 0.45, 0.03, seed=380, hi=900)
    call(sp + 20.0, 0.06, 1000, 760, 0.3)
    music(sp + 0.5, sp + S_LOOKSH[0], v=0.7, bpm=72, mel=(72, 74, 76, 79, 76, 74), bass=(45, 41), harm=(1.0, 0.0, 0.2), dec=3)
    music(sp + S_UP[1], sp + S_END + 0.1, v=0.8, bpm=84, mel=(72, 76, 79, 81, 79, 76), bass=(45, 41, 43, 48), harm=(1.0, 0.0, 0.2), dec=3)

    # ---- give: the touch, the wait, QUEST COMPLETE, the helmet
    gv = T0['give']
    steps(gv, gv + GV_ARRIVE, 0.45, 0.03, seed=400); steps(gv + GV_RIM[0], gv + GV_RIM[1], 0.5, 0.025, seed=420)
    for k_ in range(3): thud(gv + GV_BSTEP[0] + 0.2 + k_ * 0.5, 55, 0.08, 0.25)
    music(gv + 0.3, gv + GV_BOW[0], v=0.7, bpm=66, mel=(76, 79, 84, 83, 79, 76), bass=(48, 45), harm=(1.0, 0.0, 0.2), dec=2.5)
    rustle(gv + GV_OUT[1] - 0.3, 0.5, 0.035, 21)
    tone(gv + GV_BOW[1], 88, 0.05, 0.03, dec=60); crack(gv + GV_BOW[1], 0.02, 9)                                   # the beak taps the shell
    call(gv + GV_BOW[1] + 0.2, 0.05, 900, 760, 0.3)
    rustle(gv + GV_NUDGE[0], GV_NUDGE[1] - GV_NUDGE[0], 0.045, 23)
    for k_ in range(3): put(FX, sfx.heartbeat(60, 1), gv + GV_NUDGE[1] + 0.3 + k_ * 1.0, 0.10)
    put(FX, sfx.level_up(1.4, 9), gv + GV_CARD, 0.09); pad(gv + GV_CARD + 0.1, 3.5, (72, 76, 79, 84), 0.018, 0.05)
    call(gv + GV_CARD + 0.2, 0.07, 1000, 800, 0.35)
    for k_ in range(3): thud(gv + GV_BBACK[0] + 0.2 + k_ * 0.5, 55, 0.07, 0.25)
    music(gv + GV_CARD + 3.0, gv + GV_END, v=0.75, bpm=72, mel=(72, 76, 79, 76, 77, 74, 72), bass=(48, 41, 43), harm=(1.0, 0.0, 0.2), dec=3)
    clank(gv + GV_HELM_UP[0] + 0.2, 0.03, 700); clank(gv + GV_HELM_DN[1] - 0.05, 0.05, 560); thud(gv + GV_HELM_DN[1] - 0.05, 120, 0.04, 0.12)
    put(FX, s.filt_short(s.noise(0.9, 99), lo=300, hi=2500) * np.sin(np.pi * s.T(0.9) / 0.9) ** 2, gv + GV_WIPE[0], 0.05)       # a long breath out

    # ---- hatch (as in the approved preview)
    h = T0['hatch']
    click(h + Q.H_CLICK[0]); click(h + Q.H_CLICK[1]); dips.append(h + Q.H_CLICK[0])
    for i, x in enumerate((0.0, 0.5, 1.6, 2.1, 2.6)): crack(h + Q.H_CRACK[0] + x, 0.07 + 0.02 * (i % 2), seed=i)
    peep(h + Q.H_CRACK[1] - 0.3); peep(h + Q.H_CRACK[1] + 0.2); call(h + Q.H_CRACK[1] + 0.25, 0.06, 900, 700, 0.3)
    for a_, b_ in Q.H_HOPS: peep(h + a_, 0.04, 2800, 3600, 0.08); thud(h + b_, 160, 0.03, 0.08)
    peep(h + Q.H_HOPS[-1][1] + 0.1, 0.06)
    put(FX, sfx.level_up(1.2, 9), h + Q.H_CARD, 0.08)
    tone(h + Q.H_PRESS, 84, 0.08, 0.06, dec=20); tone(h + Q.H_PRESS + 0.07, 91, 0.25, 0.05, dec=6, harm=(1, 0, 0.3))
    peep(h + Q.H_PRESS + 0.5, 0.06)
    music(h + Q.H_CRACK[1] - 0.5, h + Q.H_END, v=1.0, bpm=88, mel=(72, 76, 79, 84, 79, 76, 74, 77))

    # ---- end: the timer ticks, night, the last chord
    e = T0['end']                                                      # v4: the mirror of the cold open (loops to 0:00)
    music(e, e + E_GONE, v=0.8, bpm=88, mel=(72, 76, 79, 84, 79, 76, 74, 77))
    for i in range(3): step(e + 0.05 + i * 0.21, seed=500 + i)
    clank(e + E_PUT[1] - 0.05, 0.04, 560); thud(e + E_PUT[1] - 0.05, 120, 0.03, 0.1); peep(e + E_PUT[1] + 0.2, 0.05)
    steps(e + E_WALK2[0], e + E_WALK2[1], 0.36, 0.035, seed=520)
    put(FX, sfx.dissolve(0.6, 4), e + E_GONE, 0.18); bloop(e + E_BACK[1]); buzz(e + E_CARD + 0.02)
    peep(e + E_BACK[1] + 0.55, 0.06); peep(e + E_BACK[1] + 0.75, 0.05)

    # music ducks under every pair of clicks (brief: pull the music down at the two clicks)
    env = np.ones(n); tt = s.t
    for c0 in dips:
        env *= 1 - 0.85 * np.clip(np.minimum((tt - (c0 - 0.35)) / 0.2, ((c0 + 0.9) - tt) / 0.3), 0, 1)
    MUS = MUS * env
    # cut every stem with the edit list (20 ms crossfade at each join)
    nn = int((DUR + 0.5) * sr); xf = int(0.02 * sr); ramp = np.linspace(0, 1, xf)
    def cut(buf):
        o_ = np.zeros(nn + xf); pos = 0
        for name, _, _ in PIECES:
            for a_, b_ in KEEP[name]:
                i0 = int(round((T0S[name] + a_) * sr)); i1 = int(round((T0S[name] + b_) * sr)); seg = buf[i0:min(n, i1 + xf)].copy()
                if len(seg) > xf: seg[:xf] *= ramp; seg[-xf:] *= ramp[::-1]
                j0 = int(round(pos * sr)); o_[j0:j0 + len(seg)] += seg[:len(o_) - j0]; pos += b_ - a_
        return o_[:nn]
    BED, FX, MUS = cut(BED), cut(FX), cut(MUS); n = nn
    # voices on the new clock; music, air and effects duck under them
    VOX = np.zeros(n); act = np.zeros(n)
    for k, t0 in VO_T:
        y, ysr = sf_.read(os.path.join(VO_DIR, f'{k:02d}.wav'))
        if y.ndim > 1: y = y.mean(1)
        if ysr != sr: y = np.interp(np.arange(int(len(y) * sr / ysr)) / sr, np.arange(len(y)) / ysr, y)
        if k == 28:                                                    # behind the shut gate: muffled, a little further away
            y = s.filt_short(y, lo=150, hi=900) * 0.8; y = y + 0.25 * np.concatenate([np.zeros(int(0.06 * sr)), y])[:len(y)]
        y = y / max(1e-9, np.abs(y).max()) * (0.70 if VO_SPK[k] == 'N' else (0.60 if k == 28 else 0.72))
        i = int(round(t0 * sr)); j = min(n, i + len(y)); VOX[i:j] += y[:j - i]; act[i:j] = 1.0
    w_ = int(0.15 * sr); act = np.convolve(act, np.ones(2 * w_) / (2 * w_), mode='same')
    mix = BED * (1 - 0.6 * act) + FX * (1 - 0.5 * act) + MUS * (1 - 0.75 * act)
    o_end = int((globals()['T0']['open'] + _D['open']) * sr); mix[:o_end] *= 1 - 0.55 * act[:o_end]                # the open is dense (bell, chains, screech): duck more
    mix = mix / max(1e-9, np.abs(mix).max()) * 0.75; mix = np.tanh(mix * 2.2) / np.tanh(2.2) * 0.62
    mix = mix + VOX
    g_ = 0.85 / max(1e-9, np.abs(mix).max()); st = np.stack([mix, mix], 1) * g_
    if os.environ.get('STEMS'):                                        # voice / background stems at the final gain (level checks; Claude can't listen)
        sf_.write(os.path.join(OUT, 'qe_stem_vox.wav'), VOX * g_, sr); sf_.write(os.path.join(OUT, 'qe_stem_bg.wav'), (mix - VOX) * g_, sr)
    sf_.write(path, st, sr); return path

# ================================================================== thumbnails (16:9, 1920x1080): a clean frame + big outlined pixel text
def thumbnail(out, lines, piece_t=('bird', 31.2)):
    n_, lt = piece_t; f = dict((k, fn) for k, _, fn in PIECES)[n_]
    img, cf, _ = f(lt)
    im = Image.fromarray(np.clip(post.upscale(img, S), 0, 255).astype(np.uint8))
    arr = np.asarray(im).astype(np.float32); yy = np.arange(1080)[:, None, None]
    arr = arr * (1 - 0.45 * np.clip((360 - yy) / 360, 0, 1))                           # darken the top for the text
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for txt, y, col, sc in lines:
        sc = min(sc, (1920 - 80) // (len(txt) * 6 - 1)); x = (1920 - font.width(txt, sc)) // 2; o = max(5, sc // 3)
        for ox in range(-o, o + 1, 3):
            for oy in range(-o, o + 1, 3): font.text(d, txt, x + ox, y + oy, (0, 0, 0), sc, None)
        font.text(d, txt, x, y, col, sc, None)
    im.save(out); print(out)
if __name__ == '__main__' and os.environ.get('THUMB'):
    R_ = os.path.join(ROOT, '..', 'renders', 'quest_egg')
    thumbnail(os.path.join(R_, 'thumbnail_en.png'), [("WHY CAN'T YOU", 60, (255, 255, 255), 16), ('DROP QUEST ITEMS?', 190, (255, 214, 40), 16)])
    thumbnail(os.path.join(R_, 'thumbnail_tr.png'), [('GÖREV EŞYASI', 60, (255, 255, 255), 16), ('NEDEN ATILAMAZ?', 190, (255, 214, 40), 16)])
    sys.exit()

# ================================================================== entry points
TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    ts = []
    for tok in TEST.split(','):
        n_, x = tok.split(':'); ts.append(src2new(n_, float(x)))                 # piece:source-local time
    tw_ = int(os.environ.get('TW', '480')); th = tw_ * 9 // 16
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)).resize((tw_, th), Image.LANCZOS) for x in ts]
    per_ = int(os.environ.get('PER', '4')); rows = (len(ims) + per_ - 1) // per_
    shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30)); dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)):
        shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18)))
        n_, lt, _ = piece(x); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{n_} {lt:.2f}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_qe.png')); print('test written', DUR, SEQS); sys.exit()
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'quest_egg.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{VW}x{VH}' if VERT else f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                          os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'qe')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(np.clip(frame_final(i / FPS), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); sys.exit()
