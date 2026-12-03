"""WHY DO GAMES HIDE LOOT BEHIND WATERFALLS? (Insert Disc 2, 3 Dec 2026) ~33.5 s final (x1.2 master), nightkit HD, 9:16.
Brief: briefs/waterfall_chests.md (story + camera plan: Claude). Assets + sets: examples/waterfall_assets.py, examples/waterfall_environment.py (Codex).
Rule: treasure chests are a salmon-like species: they leap up the falls and lay gold eggs behind the water (= the secret area);
the ones that never make it up become mimics. Deadpan nature-documentary narration (Enes clone, tools/tts/wf.py).
Build time = final x1.2; times below are BUILD seconds, voice lines set the clock.
Render: python tools/render_seq.py examples/waterfall_chests.py --prefix wf --seqs s1,s2,s3,s4,s5 --master ../renders/waterfall_chests/<name>.mp4
Stills: TEST=seq python examples/waterfall_chests.py -> test_wf.png (TEST=1.0,2.0 = build seconds; TEST=loop)"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font, fx, sfx, cta
from nightkit.audio import Sound, duck_envelope, soft_fire
import waterfall_assets as A
import waterfall_environment as E
import quest_egg_assets as QE

W, H, S = 270, 480, 4
PI = math.pi; V = np.array; FPS = 24; SPEED = 1.2
sm = motion.smooth
def F(x): return round(x * SPEED, 4)
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def ss(t, a, b): return sm(seg01(t, a, b))
def win(t, a, b, r=0.25): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def nz(v): v = V(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def lerp(a, b, u): return a + (b - a) * u
def lerp3(a, b, u): return V(a, float) + (V(b, float) - V(a, float)) * u
def alerp(a, b, u): d = (b - a + PI) % (2 * PI) - PI; return a + d * u
def ang_to(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])
def yfwd(yaw): return V((math.sin(yaw), 0.0, math.cos(yaw)))
def yright(yaw): return V((math.cos(yaw), 0.0, -math.sin(yaw)))
def hsh(i, s=0): return (math.sin(i * 12.9898 + s * 78.233) * 43758.5453) % 1.0
def arc(p0, p1, h, u):
    """parabolic hop from p0 to p1 with apex height h above the straight line"""
    return lerp3(p0, p1, u) + V((0, 4 * h * u * (1 - u), 0))
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'wf', 'script.json'), encoding='utf-8'))

# =====================================================================================================================
#                                                      TIMELINE (build seconds; master x1.2)
# =====================================================================================================================
T0 = {'00': 0.0, '01': 3.12, '02': 6.80, '03': 11.70, '04': 17.40, '05': 20.30, '06': 23.62, '07': 29.40, '08': 34.30, '09': 37.55}
KEYS = sorted(T0); LINES = [(k, T0[k]) for k in KEYS]
def tend(k): return T0[k] + SCR['dur'][k]
def ws(k, i): s_ = SCR['sent'][k]; return T0[k] + s_[min(i, len(s_) - 1)][0]
def wt(k, word, n=0):
    hits = [a for a, b, w in SCR.get('words', {}).get(k, []) if word.lower() in w.lower()]
    return T0[k] + hits[min(n, len(hits) - 1)] if hits else 0.5 * (T0[k] + tend(k))
# events
T_GRAB = 5.05; T_SLAP = 5.42; T_SLIP = 5.62             # STATE CHANGE (4.4 final): caught ... tail slap ... it squirts away
T_SHAKE = (6.75, 7.55)                                  # S2: shakes the water off like a dog
T_SWIPE = (8.55, 8.95)                                  # swipes at a passing chest, misses
T_HOOK = (8.85, 10.35)                                  # the fisherman's line lifts a baby chest ... drops it back
T_DUDJUMP = ws('03', 1) - 1.05; T_BONK = ws('03', 1) - 0.05   # the dud chest's big jump ... BONK on "Most do not"
T_DUDLAND = T_BONK + 1.05
T_SNEAK = (17.0, 18.55)                                 # along the ledge behind the curtain
T_ARRIVE_CAVE = 18.55
T_LAY = wt('04', 'lay') + 0.1                           # a chest lays an egg (plop)
T_SECRET = wt('05', 'secret') - 0.1                     # SECRET AREA FOUND popup
T_TOUCH = T0['06'] - 0.45                               # his hand is already on an egg when the narrator warns
T_TURN = (tend('06') + 0.15, tend('06') + 1.55)         # WORDLESS: all lids turn to him
T_WITHDRAW = (tend('06') + 0.9, tend('06') + 2.1)
T_FLEE = tend('06') + 2.2
T_BURST = T0['07'] - 0.95                               # bursts out through the curtain with a chest on his head
T_SPLASH = T_BURST + 0.85
T_COUNT = T0['07'] + 0.35                               # CAUGHT 0 -> 1
T_LIKE = tend('07') + 0.12
T_CREEP = (wt('08', 'falls') - 0.2, T0['09'] + 0.3)     # the mimic's lid creeps open
T_LUNGE = wt('09', 'mimics') - 0.08
DUR = round(tend('09') + 0.95, 3); N = int(round(DUR * FPS))
CUTS = [('leap', 0.0), ('knight', 6.62), ('climb', 11.5), ('curtain', 17.0), ('cave', T_ARRIVE_CAVE), ('touch', T0['06'] - 0.6),
        ('burst', T_BURST - 0.35), ('dungeon', T0['08'] - 0.25)]
_CT = dict(CUTS)
def fr(x): return int(round(x * FPS))
SEQS = [('s1', 0, fr(_CT['climb'])), ('s2', fr(_CT['climb']), fr(_CT['cave'])), ('s3', fr(_CT['cave']), fr(_CT['burst'])),
        ('s4', fr(_CT['burst']), fr(_CT['dungeon'])), ('s5', fr(_CT['dungeon']), N)]
_CN = [n for n, _ in CUTS]
def scene(t):
    nm = CUTS[0][0]
    for n_, a in CUTS:
        if t >= a: nm = n_
    return nm
def cut_end(nm): i = _CN.index(nm); return CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR
def setname(t):
    sc = scene(t)
    return 'cave' if sc in ('cave', 'touch') else ('dungeon' if sc == 'dungeon' else 'basin')

# =====================================================================================================================
#                                                      CHESTS
# =====================================================================================================================
POOL = E.POOL_Y
SUB = POOL - 0.46                                        # base y of a submerged chest (lid top just under the surface)
def chest(base, R, **kw):
    kw.setdefault('wet', 1.0)
    return A.treasure_chest(tuple(V(base, float)), R, **kw)
def face_dir(d, up=(0, 1, 0)):
    """rotation whose local +Z (the chest's nose) points along d"""
    z = nz(d); x = nz(np.cross(V(up, float), z))
    if np.linalg.norm(x) < 1e-6: x = V((1.0, 0, 0))
    y = np.cross(z, x); return np.column_stack((x, y, z))
def leap_pose(p0, p1, h, u, ph=0.0, t=0.0):
    """base point + rotation along a leap (nose along the motion, body flexing)"""
    p = arc(p0, p1, h, u); d = nz(arc(p0, p1, h, min(1, u + 0.02)) - arc(p0, p1, h, max(0, u - 0.02)))
    return p, face_dir(d), 0.7 * math.sin(t * 9 + ph)
# the school: chests leaping all over the pool between dives (upstream overall, a few spinning back at the lens)
SCHOOL = []
for i in range(9):
    x0 = -2.1 + 4.0 * hsh(i, 1); z0 = 3.6 * hsh(i, 2)
    SCHOOL.append(dict(x=x0, z=z0, per=1.55 + 0.5 * hsh(i, 3), off=hsh(i, 4) * 3, air=0.62 + 0.15 * hsh(i, 5),
                       dx=(hsh(i, 6) - 0.5) * 1.2, dz=-(0.7 + 0.9 * hsh(i, 7)), h=0.75 + 0.55 * hsh(i, 8), sc=0.85 + 0.2 * hsh(i, 9)))
def school_z(c, k): return 0.4 + ((c['z'] + k * c['dz']) % 3.6)               # z 0.4 .. 4.0: between the falls and the knight's front
def school_faces(t, exclude_near=None):
    q = []; cam = V(cam_shot(t)[0]) if setname(t) == 'basin' else None
    for i, c in enumerate(SCHOOL):
        k = math.floor((t + c['off']) / c['per']); u = ((t + c['off']) % c['per']) / c['per'] * c['per'] / c['air']
        if u > 1: continue                                   # underwater between leaps
        # each leap starts a bit further upstream, wrapping round the pool
        zz = school_z(c, k); xx = c['x'] + 0.4 * math.sin(k * 1.7 + i)
        p0 = V((xx, SUB, zz)); p1 = V((xx + c['dx'], SUB, zz + c['dz']))
        if exclude_near is not None:                                                    # never leap through the knight
            ab = (p1 - p0)[[0, 2]]; ap = (V(exclude_near) - p0)[[0, 2]]; w_ = max(0.0, min(1.0, float(ap @ ab) / max(1e-9, float(ab @ ab))))
            if np.linalg.norm(ap - ab * w_) < 0.95: continue
        if cam is not None and min(np.linalg.norm(p0 - cam), np.linalg.norm(p1 - cam)) < 2.8: continue   # never a blob next to the lens
        p, R, fl = leap_pose(p0, p1, c['h'], u, i, t)
        q += chest(p, R, lid=0.25 + 0.3 * abs(math.sin(t * 7 + i)), flex=fl, fin=t * 16 + i, scale=c['sc'], eyes=(0.3 * math.sin(i), 0.2))
    return q
def splash_events(t0, t1):
    """(time, point) of every water entry/exit of the school between t0 and t1 (for splashes + sound)"""
    ev = []
    for i, c in enumerate(SCHOOL):
        k0 = math.floor((t0 + c['off']) / c['per']); k1 = math.floor((t1 + c['off']) / c['per'])
        for k in range(k0, k1 + 1):
            ts = k * c['per'] - c['off']; zz = school_z(c, k); xx = c['x'] + 0.4 * math.sin(k * 1.7 + i)
            for tt, p in ((ts, (xx, POOL, zz)), (ts + c['air'], (xx + c['dx'], POOL, zz + c['dz']))):
                if t0 <= tt < t1: ev.append((tt, p))
    return ev
# the climbers: chests hopping up the ledges of the falls and over the lip
LEDGES = [V(p) for p in E.LEDGES]
def climber_faces(t, n=5, period=0.8, skip_dud=True):
    q = []
    for j in range(n):
        s_ = (t + j * 1.37) / period; k = int(s_) % (len(LEDGES) + 2); u = s_ % 1.0
        if k >= len(LEDGES) - 1:
            if k == len(LEDGES) - 1:                         # over the lip and gone behind the water
                p, R, fl = leap_pose(LEDGES[-1], LEDGES[-1] + V((0, 0.3, -0.9)), 0.4, u, j, t)
                if u < 0.6: q += chest(p, R, lid=0.3, flex=fl, fin=t * 15 + j, scale=0.8)
            continue
        p0 = LEDGES[k] + V((0, 0.05, 0)); p1 = LEDGES[k + 1] + V((0, 0.05, 0))
        if u < 0.35: p, R, fl = p0, face_dir(p1 - p0 + V((0, 1.2, 0))), 0.25 * math.sin(t * 12 + j)       # gathers on the ledge
        else: p, R, fl = leap_pose(p0, p1, 0.55, (u - 0.35) / 0.65, j, t)
        q += chest(p, R, lid=0.2 + 0.25 * abs(math.sin(t * 6 + j)), flex=fl, fin=t * 15 + j, scale=0.8)
    return q
# the dud: hops the lower ledges in S3, the big jump, BONK on the lip, tumbles into the pool
DUD_HOPS = [(T_DUDJUMP - 2.6, 1, 2), (T_DUDJUMP - 1.75, 2, 3), (T_DUDJUMP - 0.9, 3, 4)]
DUD_POOL = V((0.35, SUB, 0.4))
def dud_state(t):
    """(base, rotation, lid, flex) of the dented chest in the basin, or None"""
    if t < DUD_HOPS[0][0]: p = LEDGES[1] + V((0, 0.05, 0)); return p, face_dir(V((0, 0.8, -0.6))), 0.3, 0.3 * math.sin(t * 10)
    for a, i0, i1 in DUD_HOPS:
        if a <= t < a + 0.85:
            u = seg01(t, a, a + 0.6)
            if u >= 1: p = LEDGES[i1] + V((0, 0.05, 0)); return p, face_dir(V((0, 0.8, -0.6))), 0.35, 0.3 * math.sin(t * 10)
            p, R, fl = leap_pose(LEDGES[i0] + V((0, 0.05, 0)), LEDGES[i1] + V((0, 0.05, 0)), 0.5, u, 4, t); return p, R, 0.4, fl
    lip = V(E.FALLS_LIP) + V((0, -0.42, 0.28))                                       # just under the lip edge
    if t < T_BONK:
        u = seg01(t, T_DUDJUMP, T_BONK); p, R, fl = leap_pose(LEDGES[4] + V((0, 0.05, 0)), lip, 0.7, u, 4, t)
        return p, R, 0.5 + 0.3 * u, fl
    if t < T_DUDLAND:                                                                # tumbles back down the falls into the pool
        u = seg01(t, T_BONK, T_DUDLAND); p = lerp3(lip, DUD_POOL + V((0, 0.4, 0)), u * u) + V((0, 0.25 * math.sin(PI * u), 0.5 * u))
        R = hd.Rx(-7.0 * u) @ hd.Rz(1.3 * u); return p, R, 0.15, 0.0
    if t < T_DUDLAND + 0.6:
        u = seg01(t, T_DUDLAND, T_DUDLAND + 0.6); return DUD_POOL + V((0, 0.4 * (1 - u), 0)), hd.Rx(-7.0) @ hd.Rz(1.3), 0.1, 0.0
    return None
# the cave: 20 nesting chests
NESTS = [(V(p), yaw) for p, yaw in E.NESTS]
TOUCH_I = 16
def nest_chest_base(i, t):
    p, yaw = NESTS[i]; fwd = yfwd(yaw)
    lay = 0.0
    if i == LAY_I: lay = 0.22 * win(t, T_LAY - 0.5, T_LAY + 0.35, 0.2)               # stands up to lay
    return p + V((0, 0.136 + 0.02 * math.sin(t * 4.8 + i) + lay, 0)) - 0.072 * fwd
LAY_I = 10
K_CAVE_STOP = V((0.80, 0.0, -2.55))
def nest_faces(t, kb):
    q = []
    tn = ss(t, *T_TURN)
    for i, (p, yaw) in enumerate(NESTS):
        if i == TOUCH_I: continue                                                    # the touch nest is empty of a chest (its mother is the one beside)
        b = nest_chest_base(i, t)
        yaw_k = ang_to(b, kb)
        y_ = alerp(yaw + 0.2 * math.sin(t * 2.1 + i) * (1 - tn), yaw_k, tn * min(1.0, 0.6 + 0.4 * hsh(i, 11)))
        lid = 0.11 + 0.18 * (1 + math.sin(t * 4 + i)) / 2
        if tn > 0: lid = lerp(lid, 0.28 + 0.1 * hsh(i, 12), tn)
        if t > T_FLEE: lid = 0.45 + 0.35 * abs(math.sin(t * 9 + i))                   # snapping
        hop = 0.0
        if t > T_FLEE: hop = 0.12 * abs(math.sin((t - T_FLEE) * 11 + i))
        q += chest(b + V((0, hop, 0)), hd.Ry(y_), lid=lid, fin=t * 5.3 + i * 0.17, wet=0.4, eyes=(0.0, 0.1 if tn > 0.5 else 0.0),
                   blink=0.0 if tn > 0.2 else (1.0 if (t * 0.7 + hsh(i, 13)) % 1 < 0.06 else 0.0))
    return q
def egg_counts(t):
    c = {LAY_I: 2 if t < T_LAY else 3}
    if t >= T_FLEE: c[TOUCH_I] = 4
    return c

# =====================================================================================================================
#                                                      KNIGHT
# =====================================================================================================================
K_SPOT = V(E.KNIGHT_SPOT); K_YAW = -0.18
CP = [V(p) for p in E.CURTAIN_PATH]
CAVE_ENTRY = V(E.CAVE_ENTRY)
BURST_FROM = V((1.25, 0.82, -1.95)); BURST_TO = V((0.95, 0.0, 1.05))
# chest B: the one he catches (S1)
B0 = V((-1.35, SUB, 3.55))                                # leaps in from his left, across the frame; B_CATCH = V((0.0, 0.0, 0.0))
def k_hands_center(t):
    return K_SPOT + hd.Ry(K_YAW) @ V((0.0, 1.18, 0.58))
def chest_b(t):
    """(base, R, lid, flex, fin) of the caught chest, or None"""
    hc = k_hands_center(t)
    catch_base = hc - V((0, 0.2, 0))
    if t < T_GRAB - 0.75: return None
    if t < T_GRAB:
        u = seg01(t, T_GRAB - 0.75, T_GRAB); p, R, fl = leap_pose(B0, catch_base, 0.55, u, 1, t); return p, R, 0.35, fl, t * 18
    if t < T_SLIP:                                                                   # held: wriggles, the tail whips round into his face
        sl = win(t, T_SLAP - 0.12, T_SLAP + 0.12, 0.06)
        yaw = K_YAW + PI / 2 + 0.25 * math.sin(t * 30) + 1.1 * sl
        return catch_base + V((0.03 * math.sin(t * 40), 0, 0)), hd.Ry(yaw) @ hd.Rz(0.15 * math.sin(t * 25)), 0.2 + 0.3 * abs(math.sin(t * 20)), 0.9 * math.sin(t * 28), t * 40
    u = seg01(t, T_SLIP, T_SLIP + 0.95)                                             # squirts out of his hands, up and away to the falls
    if u >= 1: return None
    p, R, fl = leap_pose(catch_base + V((0.25, 0.1, 0.1)), V((2.35, SUB + 0.1, 1.7)), 1.2, u, 1, t); return p, R, 0.5, fl, t * 20   # out over his right shoulder
def knight_pose(t):
    sc = scene(t); st = setname(t)
    P = dict(eyes='open', mouth='grit', brow=0.4, cape_t=t, cape_sway=0.2 * math.sin(t * 2.0), lpalm_local=False, rpalm_local=False)
    breathe = 0.012 * math.sin(t * 2 * PI / 2.3)
    if st == 'basin' and sc in ('leap', 'knight', 'climb'):
        b = K_SPOT.copy(); yaw = K_YAW
        sway = 0.04 * math.sin(t * 1.9)
        P.update(base=tuple(b + V((sway, 0, 0))), yaw=yaw + 0.08 * math.sin(t * 1.3), crouch=0.17, lean=0.12 + breathe, lf=(-0.22, 0.08, 0.16), rf=(0.2, 0.08, -0.1))
        Wk = hd.Ry(yaw)
        ra = b + Wk @ V((0.42, 1.14 + 0.05 * math.sin(t * 2.9), 0.36)); la = b + Wk @ V((-0.40, 1.12 - 0.05 * math.sin(t * 2.9), 0.40))   # bear stance
        rp = Wk @ V((-0.3, -0.2, 1.0)); lp = Wk @ V((0.3, -0.2, 1.0))
        cb = chest_b(t)
        if cb is not None and T_GRAB - 0.15 <= t < T_SLIP + 0.5:                        # hands on the chest's sides, then back out
            g = ss(t, T_GRAB - 0.15, T_GRAB) * (1 - ss(t, T_SLIP, T_SLIP + 0.5))
            an = A.chest_anchors(tuple(cb[0]), cb[1], lid=cb[2], flex=cb[3], fin=cb[4])
            ra = lerp3(ra, V(an['right_grip']), g); la = lerp3(la, V(an['left_grip']), g)
        sl = win(t, T_SLAP, T_SLAP + 0.55, 0.08)                                       # the slap: head snaps back
        P['head'] = (0.35 * math.sin(t * 1.1) * (1 - sl) - 0.45 * sl, -0.1 + 0.25 * sl, 0.2 * sl)
        if sl > 0.1: P['eyes'] = 'closed' if sl > 0.5 else 'wide'; P['mouth'] = 'o'
        sh = win(t, *T_SHAKE, 0.1)                                                      # shakes the water off like a dog
        if sh > 0: P['head'] = (0.5 * math.sin((t - T_SHAKE[0]) * 26) * sh, -0.05, 0.25 * math.sin((t - T_SHAKE[0]) * 26 + 0.5) * sh); P['eyes'] = 'closed'; P['twist'] = 0.15 * math.sin((t - T_SHAKE[0]) * 26) * sh
        sw = win(t, *T_SWIPE, 0.16)                                                      # swipe ... and miss
        if sw > 0: ra = lerp3(ra, b + Wk @ V((-0.2, 1.35, 0.75)), sw); P['lean'] = P['lean'] + 0.15 * sw; P['mouth'] = 'grit'
        if sc == 'climb': P['head'] = (0.05, 0.35, 0.0); P['mouth'] = 'neutral'           # watching the chests climb
        if T_SLIP + 0.4 < t < 6.6: P['brow'] = 0.8; P['mouth'] = 'frown'
        P['rh_w'] = tuple(ra); P['lh_w'] = tuple(la); P['rpalm'] = tuple(nz(rp)); P['lpalm'] = tuple(nz(lp)); P['rgrip'] = 0.55; P['lgrip'] = 0.55
        P['rpole_c'] = (1.0, -0.4, -0.3); P['lpole_c'] = (-1.0, -0.4, -0.3)
        return P
    if sc == 'curtain':                                                                 # sneaks along the ledge behind the water
        u = seg01(t, *T_SNEAK); pts = CP[1:]; seg = min(len(pts) - 2, int(u * (len(pts) - 1))); v = u * (len(pts) - 1) - seg
        b = lerp3(pts[seg], pts[seg + 1], v); yaw = ang_to(pts[seg], pts[seg + 1])
        P.update(base=tuple(b), yaw=yaw, crouch=0.2, lean=0.25, walk=u * 9.0, stride=0.22, lift=0.08, head=(0.3 * math.sin(t * 2), 0.0, 0.0), mouth='neutral')
        Wk = hd.Ry(yaw); P['rh'] = (0.28, 0.95, 0.2); P['lh'] = (-0.3, 1.1, 0.25)
        return P
    if st == 'cave':
        u = seg01(t, T_ARRIVE_CAVE, T_TOUCH - 0.6); b = lerp3(CAVE_ENTRY + V((0, 0, -1.9)), K_CAVE_STOP, sm(u) if u < 1 else 1)
        tn = V(E.TOUCH_NEST); yaw = ang_to(CAVE_ENTRY, K_CAVE_STOP) if u < 0.9 else alerp(ang_to(CAVE_ENTRY, K_CAVE_STOP), ang_to(K_CAVE_STOP, tn), ss(t, T_TOUCH - 0.9, T_TOUCH - 0.4))
        if t > T_FLEE:                                                                  # runs for it
            v = seg01(t, T_FLEE, T_FLEE + 1.2); b = lerp3(K_CAVE_STOP, CAVE_ENTRY + V((0.2, 0, -0.3)), v); yaw = alerp(yaw, ang_to(K_CAVE_STOP, CAVE_ENTRY), ss(t, T_FLEE, T_FLEE + 0.25))
            P.update(walk=v * 18, stride=0.45, lift=0.17, lean=0.22, mouth='o', eyes='wide')
        elif u < 1:
            P.update(walk=u * 14, stride=0.3 * (1 - ss(u, 0.85, 1.0)), lift=0.1, lean=0.12)
        P.update(base=tuple(b), yaw=yaw, crouch=0.08 if t < T_FLEE else 0.0, lean=P.get('lean', 0.08) + breathe, mouth=P.get('mouth', 'neutral'))
        Wk = hd.Ry(yaw); look_ = 0.0
        P['head'] = (0.5 * math.sin(t * 0.9) * (1 - ss(t, T_TOUCH - 1.5, T_TOUCH - 1.0)), 0.0, 0.0)
        if t > T0['05'] and t < T_TOUCH - 1.0: P['eyes'] = 'wide'; P['mouth'] = 'o'
        reach = ss(t, T_TOUCH - 0.6, T_TOUCH) * (1 - ss(t, *T_WITHDRAW))
        egg = tn + V(A.NEST_EGG_SPOTS[2]) + V((0, 0.06, 0))
        if reach > 0 or (T_TOUCH - 0.6 < t < T_WITHDRAW[1] + 0.2):
            P['rh_w'] = tuple(lerp3(b + Wk @ V((0.3, 0.95, 0.2)), egg, reach)); P['rpalm'] = (0.0, -1.0, 0.0); P['rgrip'] = 0.3; P['rpole_c'] = (1.0, -0.3, -0.5)
            P['head'] = (0.0, -0.35 * reach, 0.0); P['lean'] = P['lean'] + 0.15 * reach; P['crouch'] = 0.08 + 0.12 * reach
            if t > T_TURN[0]:                                                            # freezes, eyes left/right, slowly back
                P['eyes'] = 'wide'; P['mouth'] = 'o'; P['head'] = (0.35 * math.sin((t - T_TURN[0]) * 2.2), -0.2 * reach, 0.0)
        if t > T_FLEE: P['rh'] = (0.3, 1.25 + 0.1 * math.sin(t * 18), 0.3); P['lh'] = (-0.3, 1.25 - 0.1 * math.sin(t * 18), 0.3); P.pop('rh_w', None)
        return P
    # burst: out through the curtain with a chest clamped on his head, into the pool, flailing
    u = seg01(t, T_BURST, T_SPLASH)
    if t < T_BURST: b = BURST_FROM.copy(); P['walk'] = t * 14; P.update(stride=0.4, lift=0.15)
    elif u < 1: b = arc(BURST_FROM, BURST_TO + V((0, 0.2, 0)), 0.45, u)
    else:
        v = seg01(t, T_SPLASH, T_SPLASH + 0.6); b = lerp3(BURST_TO + V((0, 0.2, 0)), BURST_TO + V((0, -0.05, 0.25)), sm(v)) + V((0, 0.05 * math.sin(t * 3), 0))
    yaw = ang_to(BURST_FROM, BURST_TO) + 0.25 * math.sin(t * 3.3)
    P.update(base=tuple(b), yaw=yaw, lean=0.15 + 0.1 * math.sin(t * 6), crouch=0.15 if t > T_SPLASH else 0.05, mouth='o', eyes='wide', side=0.1 * math.sin(t * 5))
    P['rh'] = (0.45, 1.75 + 0.15 * math.sin(t * 13), 0.1 + 0.15 * math.sin(t * 9)); P['lh'] = (-0.45, 1.7 + 0.15 * math.sin(t * 13 + 2), 0.12 + 0.12 * math.sin(t * 8))
    P['rpole_c'] = (1.0, -0.2, -0.4); P['lpole_c'] = (-1.0, -0.2, -0.4)
    P['head'] = (0.25 * math.sin(t * 4.1), 0.0, 0.15 * math.sin(t * 5.3))
    if t > T_SPLASH: P['lf'] = (-0.2, 0.08, 0.2); P['rf'] = (0.2, 0.08, -0.1)
    return P
_KP = {}
def knight_pose_cache(t):
    if t not in _KP:
        if len(_KP) > 64: _KP.pop(next(iter(_KP)))
        P = knight_pose(t); QE.knight(P); _KP[t] = P
    return _KP[t]
def head_chest(t):
    """the chest clamped on his head (S6): nose down over the helmet, tail up and wagging"""
    P = knight_pose_cache(t); RH = P['_RH']; hc = V(P['_head'])
    R = np.column_stack((RH[:, 0], RH[:, 2], -RH[:, 1]))                            # local +Z (mouth) -> down onto the head, lid -> his front
    R = R @ hd.Ry(0.25 * math.sin(t * 7)) @ hd.Rx(0.12 * math.sin(t * 9))
    lid = 0.55 + 0.12 * math.sin(t * 11)
    an = A.chest_anchors((0, 0, 0), R, lid=lid, flex=0.0)
    base = hc + V((0, 0.05, 0)) - V(an['head_socket'])
    return chest(base, R, lid=lid, flex=0.35 * math.sin(t * 8), fin=t * 22, eyes=(0.0, -0.4))

# =====================================================================================================================
#                                                      CAMERA
# =====================================================================================================================
def cam_shot(t):
    sc = scene(t); a, b_ = _CT[sc], cut_end(sc); u = ss(t, a, b_)
    if sc == 'leap':                                                                    # water level, slow push-in: chest at the lens, knight behind
        pos = lerp3((0.15, 1.10, 5.55), (0.32, 1.22, 5.05), u); tg = lerp3((0.25, 1.32, 2.4), (0.45, 1.35, 2.6), u)
        return pos, tg, lerp(60, 54, u)
    if sc == 'knight':                                                                  # medium close on him; the fisherman's dock in depth
        return lerp3((2.35, 1.45, 4.95), (2.15, 1.42, 4.75), u), lerp3((0.15, 1.22, 2.0), (0.05, 1.2, 1.95), u), 50
    if sc == 'climb':                                                                   # rises with the falls, tilts with the dud chest
        d = dud_state(t); dp = d[0] if d is not None else DUD_POOL
        w = ss(t, a, a + 2.0); follow = ss(t, T_DUDJUMP - 2.9, T_DUDJUMP - 2.2)
        pos = lerp3(V((-1.2, 1.7, 5.4)), V((-0.9, 2.2, 4.2)), w)                    # beside the knight, low, looking up the falls
        tg = lerp3(V((0.0, 3.2, -1.0)), V((dp[0] * 0.8, dp[1] + 0.15, dp[2])), follow)
        return pos, tg, lerp(58, 30, follow * (1 - ss(t, T_DUDLAND - 0.2, T_DUDLAND + 0.4)) + 0.0)
    if sc == 'curtain':                                                                 # behind him on the ledge, the water sheet beside
        kb = V(knight_pose_cache(t)['base']); return kb + V((1.25, 1.45, 2.6)), kb + V((-0.5, 0.95, -1.6)), 58
    if sc == 'cave':                                                                    # follows him in, pulls back + rises: the nests appear
        kb = V(knight_pose_cache(t)['base']); w = ss(t, T_ARRIVE_CAVE, T_ARRIVE_CAVE + 2.2)
        pos = lerp3(kb + V((0.85, 1.75, 2.15)), V((-0.55, 2.2, 3.4)), w); tg = lerp3(kb + V((-0.1, 1.2, -1.5)), V((0.5, 1.05, -2.6)), w)
        return pos, tg, lerp(54, 62, w)
    if sc == 'touch':                                                                   # low at the nest: eggs + his hand, then the whole cave
        tn = V(E.TOUCH_NEST); pb = ss(t, T_TURN[0] - 0.1, T_TURN[1] + 0.3)
        pos = lerp3(tn + V((0.5, 0.42, 0.28)), V((-0.6, 2.15, 1.6)), pb); tg = lerp3(V((1.15, 1.22, -2.5)), V((0.6, 1.0, -3.4)), pb)
        if t > T_FLEE: pos = pos + V((0, 0, 0.6)) * ss(t, T_FLEE, T_FLEE + 1.0)
        return pos, tg, lerp(46, 64, pb)
    if sc == 'burst':                                                                   # pool level facing the curtain; he bursts out at the lens
        return lerp3((0.75, 1.15, 4.6), (0.85, 1.25, 4.2), u), lerp3((1.05, 1.45, 0.0), (0.95, 1.3, 1.0), ss(t, T_BURST, T_SPLASH + 0.4)), 54
    if sc == 'dungeon':                                                                 # slow dolly-in to the corner chest; the lunge fills the lens
        w = ss(t, a, T_LUNGE)
        pos = lerp3((-0.24, 1.0, 1.2), (0.42, 0.62, -1.75), w); tg = lerp3((0.4, 0.55, -3.24), (0.75, 0.42, -3.28), w)
        return pos, tg, lerp(54, 46, w)
    return V((0, 2, 6)), V((0, 1, 0)), 50

# =====================================================================================================================
#                                                      RENDER
# =====================================================================================================================
def splash_layers(t):
    q = []
    if setname(t) != 'basin': return q
    cam = V(cam_shot(t)[0])
    for tt, p in splash_events(t - 0.5, t + 0.01):
        if np.linalg.norm(V(p) - cam) < 2.6: continue
        q += fx.puff(t, tt, p, life=0.45, n=6, r=0.3, col=(225, 242, 245), seed=int(tt * 31) % 97)
    for tt, p in ((T_SLIP + 0.95, (2.35, POOL, 1.7)), (T_HOOK[1] + 0.05, FISH_HOOK + V((0, -0.3, 0))), (T_DUDLAND, tuple(DUD_POOL + V((0, 0.4, 0)))),
                  (T_SPLASH, tuple(BURST_TO + V((0, POOL, 0)))), (T_BURST + 0.1, (1.2, 1.4, -1.1)), (T_GRAB - 0.75, tuple(B0 + V((0, 0.46, 0))))):
        if tt <= t < tt + 0.6 and np.linalg.norm(V(p) - cam) > 1.8: q += fx.puff(t, tt, tuple(p), life=0.55, n=10, r=0.45, col=(230, 245, 248), seed=int(tt * 13) % 97)
    return q
FISH_HOOK = V((-2.55, POOL + 0.9, 1.15))
def baby_on_hook(t):
    """the fisherman's catch (S2): the line lifts a baby chest, it wriggles, then drops back"""
    if not (T_HOOK[0] <= t < T_HOOK[1] + 0.3): return None, []
    u = ss(t, T_HOOK[0], T_HOOK[0] + 0.5); drop = seg01(t, T_HOOK[1], T_HOOK[1] + 0.3)
    p = lerp3(FISH_HOOK + V((0, -0.95, 0)), FISH_HOOK, u) + V((0.05 * math.sin(t * 17), 0, 0)) - V((0, 1.0 * drop * drop, 0))
    line = p + V((0, 0.12, 0)) if drop == 0 else None
    return line, chest(p - V((0, 0.13, 0)), hd.Ry(0.6 + 0.4 * math.sin(t * 13)) @ hd.Rx(-1.1), lid=0.4 + 0.3 * abs(math.sin(t * 15)), flex=0.8 * math.sin(t * 22), fin=t * 30, scale=0.45)
def world_layers(t):
    sc = scene(t); st = setname(t); L = []; X = []
    kp = knight_pose_cache(t) if sc != 'dungeon' else None
    if st == 'basin':
        line_to, baby = baby_on_hook(t)
        L += list(E.waterfall_environment(t, fisherman=False)); L += list(E.dock_fisherman(t, line_to=line_to))
        if baby: L.append(baby)
        L.append(school_faces(t, exclude_near=V(kp['base']) if kp is not None else None))
        L.append(climber_faces(t))
        if sc == 'leap':                                                                # frame 1: the chest leaping at the lens
            u = seg01(t, -0.6, 0.62)
            if u < 1:
                p, R, fl = leap_pose(V((0.02, SUB, 3.85)), V((0.08, SUB, 4.55)), 0.85, u, 0, t)
                L.append(chest(p, R, lid=0.32 + 0.12 * math.sin(t * 8), flex=fl, fin=t * 18, eyes=(0.0, 0.3)))
        cb = chest_b(t)
        if cb is not None and sc in ('leap', 'knight'): L.append(chest(cb[0], cb[1], lid=cb[2], flex=cb[3], fin=cb[4], eyes=(0.4, 0.2)))
        d = dud_state(t)
        if d is not None and sc in ('climb', 'knight', 'leap'): L.append(chest(d[0], d[1], lid=d[2], flex=d[3], fin=t * 15, dent=1.0, scale=0.82, eyes=(0.0, 0.5)))
        if kp is not None: L.append(QE.knight(kp))
        if sc == 'burst' and t >= T_BURST - 0.2: L.append(head_chest(t))
        X.append(splash_layers(t))
        if sc == 'burst' and T_BURST <= t < T_BURST + 0.5: X.append(fx.puff(t, T_BURST, (1.2, 1.5, -1.2), life=0.5, n=14, r=0.7, col=(225, 242, 245), seed=5))
    elif st == 'cave':
        L += list(E.cave_environment(t, egg_counts=egg_counts(t)))
        L.append(nest_faces(t, V(kp['base'])))
        if T_LAY - 0.3 <= t < T_LAY + 0.4:                                              # the new egg drops into the nest
            p, yaw = NESTS[LAY_I]; e = p + V(A.NEST_EGG_SPOTS[2]); u = seg01(t, T_LAY - 0.3, T_LAY)
            L.append(A.gold_egg(tuple(e + V((0, 0.35 * (1 - u * u), 0)))))
        L.append(QE.knight(kp))
        if T_LAY <= t < T_LAY + 0.5: X.append(fx.sparks(t, T_LAY, tuple(NESTS[LAY_I][0] + V((0, 0.2, 0))), life=0.45, n=8, r=0.3, hot=(255, 240, 160), cool=(240, 180, 60), seed=3))
        if T_SECRET <= t < T_SECRET + 0.8: X.append(fx.sparks(t, T_SECRET, tuple(V(E.TOUCH_NEST) + V((0, 0.4, 0))), life=0.7, n=14, r=0.8, hot=(255, 250, 200), cool=(255, 210, 90), gravity=0.0, seed=8))
    else:
        L += list(E.dungeon_corner(t, rat=False))
        cr = ss(t, *T_CREEP); lg = seg01(t, T_LUNGE, DUR + 0.05)
        base = V(E.CHEST_SPOT); R = hd.Ry(0.08)
        if lg > 0:
            pos, tg, _ = cam_shot(min(t, DUR - 1e-3)); cam = V(pos)
            to = cam + nz(V(E.CHEST_SPOT) - cam) * 1.05 - V((0, 0.32, 0))
            base = arc(V(E.CHEST_SPOT), to, 0.35, sm(lg) ** 0.8); R = face_dir(nz(cam - base) + V((0, 0.15, 0)))
        lid = 0.04 + 0.16 * cr + 0.8 * min(1.0, lg * 2.5) + 0.03 * math.sin(t * 3)
        L.append(chest(base, R, lid=lid, flex=0.1 * math.sin(t * 4) + 0.4 * lg, fin=t * 8, mimic=1.0, dent=1.0, wet=0.77, eyes=(0.0, 0.2), blink=0.0 if cr > 0.3 else 0.6, scale=0.85))
    L += X
    return [l for l in L if l]
def world(t, cam=None, fov=None): return world_layers(t), None
CAVE_LIGHTS = tuple((p, c, k * 0.62) for p, c, k in E.CAVE_LIGHTS)                # a touch dimmer: the steel knight blew out to white
LOOK = {'basin': (E.BASIN_LIGHTS, E.SKY, 0.67, 9, 44), 'cave': (CAVE_LIGHTS, E.CAVE_FOG, 0.32, 8, 22)}
SKY_TOP = V((124, 176, 222)); SKY_LOW = V(E.SKY)
def frame_low(t):
    pos, tgt, fov = cam_shot(t); cam = Camera.look(tuple(pos), tuple(tgt)); st = setname(t)
    if st == 'dungeon': lights, fog, amb, fs, fe = E.dungeon_lights(t), E.DUNGEON_FOG, 0.26, 5, 14
    else: lights, fog, amb, fs, fe = LOOK[st]
    R_ = Renderer(W, H, fog=fog)
    img, vi, zb = zrender(R_, cam, world_layers(t), list(lights), fov=fov, fog_start=fs, fog_end=fe, ambient=amb, return_z=True)
    arr = look.outline(np.asarray(img).astype(np.float32), zb, thr=0.13, dark=0.22, tint=(29, 35, 43))
    if st == 'basin':
        y = np.arange(H)[:, None, None] / H; sky = SKY_TOP * (1 - y) + SKY_LOW * y + np.zeros((1, W, 1)); arr[zb == 0] = sky[zb == 0]
    else: arr[zb == 0] = V(fog, np.float32)
    return post.ps1(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), levels=6), (R_, vi)

# =====================================================================================================================
#                                                      OVERLAYS (1080 x 1920)
# =====================================================================================================================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else x
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(cov=('WHY DO GAMES', 'HIDE LOOT BEHIND', 'WATERFALLS?'), c0='CAUGHT: 0', c1='CAUGHT: 1', sec='SECRET AREA FOUND')
for _s in [*TX['cov'], TX['c0'], TX['c1'], TX['sec']]: font.check(_s)
WHT = (246, 242, 230); GOLD = (255, 214, 90); RED = (232, 58, 52); AQUA = (130, 230, 240)
def cover(d, t):
    if not (0 <= t < tend('00') + 0.1): return
    y = 120
    for s, c, col in zip(TX['cov'], (10, 10, 12), (WHT, WHT, AQUA)):
        c = min(c, int(1000 / (len(s) * 6 - 1))); ctext(d, s, y, c, col, o=6); y += 8 * c + 24
def counter(d, t):
    if setname(t) == 'dungeon' or t < tend('00') + 0.1: return
    one = t >= T_COUNT; s = TX['c1'] if one else TX['c0']; sc = 6
    pop = 1.0 + 0.35 * max(0.0, 1 - (t - T_COUNT) / 0.3) if one else 1.0
    col = GOLD if one else WHT
    if T_SLIP <= t < T_SLIP + 0.9 and int((t - T_SLIP) * 8) % 2 == 0: col = RED
    sc = int(round(sc * pop)); x0, y0 = 56, 150
    d.rectangle([x0 - 16, y0 - 14, x0 + tw(s, sc) + 16, y0 + 7 * sc + 14], fill=(20, 26, 34))
    ctext(d, s, y0, sc, col, o=3, x=x0)
def cover_first(d, t):
    if not (0 <= t < tend('00') + 0.1): return
    x0, y0 = 56, 560; ctext(d, TX['c0'], y0, 6, WHT, o=3, x=x0)
def secret(d, t):
    if not (T_SECRET <= t < T_SECRET + 2.2): return
    u = t - T_SECRET; k = min(1.0, u / 0.15); fade = 1 - ss(t, T_SECRET + 1.9, T_SECRET + 2.2)
    if fade <= 0.02: return
    sc = int(round(8 * (0.7 + 0.3 * k))); w = tw(TX['sec'], sc); y0 = 330
    d.rectangle([540 - w // 2 - 30, y0 - 24, 540 + w // 2 + 30, y0 + 7 * sc + 24], fill=(40, 28, 10))
    d.rectangle([540 - w // 2 - 30, y0 - 24, 540 + w // 2 + 30, y0 - 18], fill=GOLD)
    ctext(d, TX['sec'], y0, sc, GOLD, o=4)
def overlays(d, t):
    cover(d, t); counter(d, t); secret(d, t)
SUBS = look.WordPop(SCR, [x for x in LINES if x[0] != '00'], W, H, S, {'N': (244, 240, 58)}, sub_y=0.70,
                    hil={'SPAWN', 'TWELVE', 'STRONGEST', 'NOT', 'GOLD', 'SECRET', 'NEVER', 'EGGS', 'HIM', 'MIMICS'}) if 'words' in SCR else None
CTA = cta.Achievement(t0=T_LIKE, lang='en', dur=F(1.5), y=330)
CTA.x = 1080 - CTA.card[0].size[0] - 36
def frame_final(t):
    if t >= DUR: t = t - DUR
    sc = scene(t); img, cf = frame_low(t); arr = post.upscale(img, S)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); overlays(d, t); arr = np.asarray(im).astype(np.float32)
    if T_SLAP <= t < T_SLAP + 0.3: arr = fx.shake(arr, t, T_SLAP, 0.25, 14); arr = fx.flash(arr, t, T_SLAP, 0.05, (255, 255, 255), 0.25)
    if T_BONK <= t < T_BONK + 0.3: arr = fx.shake(arr, t, T_BONK, 0.25, 10)
    if sc == 'climb': arr = fx.zoom_punch(arr, t, T_BONK, 0.35, 0.07, 0.5, 0.25)
    if T_SPLASH <= t < T_SPLASH + 0.3: arr = fx.shake(arr, t, T_SPLASH, 0.25, 12)
    if T_LUNGE <= t: arr = fx.zoom_punch(arr, t, T_LUNGE, 0.5, 0.06, 0.5, 0.5)
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = sorted(set([round(a + (cut_end(n_) - a) * f, 2) for n_, a in CUTS for f in (0.05, 0.4, 0.75, 0.97)]))
    elif TEST == 'loop': ts = [0.0, round(DUR - 1 / FPS, 3), round(DUR - 0.4, 3)]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)) for x in ts]
    ims = [im.resize((tw_, th), Image.LANCZOS) for im in ims]
    per_ = int(os.environ.get('PER', '8')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / SPEED:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_wf.png')); print('test written', DUR, round(DUR / SPEED, 2), SEQS); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=cut_end(nm), action=nm) for nm, a in CUTS],
          texts=lambda: [('hud', s, 10) for s in TX['cov']])

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def build_audio(path):
    import soundfile as _sf
    s = Sound(DUR, loop=False, seed=57); sr = s.sr; n = s.n; t = s.t
    BED = np.zeros(n); FX = np.zeros(n); MUS = np.zeros(n)
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    def tone(t0, m, d, v, dec=3.0, att=0.005, buf=None, harm=(1.0,)):
        f = 440 * 2 ** ((m - 69) / 12); tt = s.T(d); x = sum(a * np.sin(2 * np.pi * f * (k + 1) * tt) for k, a in enumerate(harm))
        put(FX if buf is None else buf, x * np.minimum(1, tt / att) * np.exp(-tt * dec), t0, v)
    def thud(t0, f=60, v=0.1, d=0.3): tt = s.T(d); put(FX, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 14), t0, v)
    def knock(t0, f=420, v=0.2, seed=0):
        tt = s.T(0.12); r = np.random.default_rng(seed)
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 55) + 0.6 * np.sin(2 * np.pi * f * 2.7 * tt) * np.exp(-tt * 80)
        nn = r.normal(0, 1, len(tt)) * np.exp(-tt * 160) * 0.5; put(FX, (x + sfx.bandpass(nn, 1500, 6000)), t0, v)
    def splash(t0, v=0.06, seed=0, d=0.6):
        tt = s.T(d); r = np.random.default_rng(seed); put(FX, sfx.bandpass(r.normal(0, 1, len(tt)), 400, 6000) * np.minimum(1, tt / 0.008) * np.exp(-tt * 7), t0, v)
    def creak(t0, d=0.6, v=0.04, seed=0, f=300):
        tt = s.T(d); r = np.random.default_rng(seed); put(FX, sfx.bandpass(r.normal(0, 1, len(tt)), f, f * 3) * np.sin(np.pi * tt / d) * (0.6 + 0.4 * np.sin(2 * np.pi * 27 * tt)), t0, v)
    vil = lambda a, b: np.clip((t - a) / 0.05, 0, 1) * np.clip((b - t) / 0.05, 0, 1)
    bas = np.zeros(n)
    for nm, a in CUTS:
        if nm in ('leap', 'knight', 'climb', 'curtain', 'burst'): bas = np.maximum(bas, vil(a, cut_end(nm)))
    cav = vil(_CT['cave'], _CT['burst']); dun = vil(_CT['dungeon'], DUR + 1)
    # beds: the falls roaring (basin), muffled roar + drips (cave), torch + drips (dungeon); smooth noise only
    BED += s.filt(s.rng.normal(0, 1, n), lo=120, hi=2600) * 0.05 * bas
    BED += s.filt(s.rng.normal(0, 1, n), lo=2000, hi=7000) * 0.012 * bas
    BED += s.filt(s.rng.normal(0, 1, n), lo=80, hi=500) * 0.05 * cav
    BED += s.filt(s.rng.normal(0, 1, n), lo=60, hi=300) * 0.03 * dun
    for k_ in range(9):                                                                      # birds in the basin
        tb_ = 0.8 + k_ * 3.1 + 0.7 * (k_ % 2)
        if bas[min(n - 1, int(tb_ * sr))] > 0.5:
            for j in range(3): tone(tb_ + j * 0.08, 95 + (j * 4 + k_) % 6, 0.06, 0.01, dec=30)
    for k_ in range(12):                                                                     # cave / dungeon drips
        for a_, b_, base_f in ((_CT['cave'], _CT['burst'], 1800), (_CT['dungeon'], DUR, 1500)):
            td = a_ + 0.3 + k_ * (b_ - a_) / 12 + 0.15 * (k_ % 3)
            if td < b_: tone(td, 88 + (k_ * 5) % 9, 0.12, 0.02, dec=25)
    # music: a serious nature-documentary score (soft plucked strings + held pad), stops for the wordless beat
    def pad(a, b, notes, v, buf=MUS):
        tt = s.T(b - a); d_ = b - a; env = np.minimum(1, tt / 0.8) * np.minimum(1, (d_ - tt) / 0.6)
        put(buf, sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.25 * tt + m)) for m in notes) * env / len(notes), a, v)
    pad(0.0, 6.6, (62, 66, 69), 0.09); pad(6.6, 11.5, (60, 64, 67), 0.09); pad(11.5, 17.0, (62, 65, 69), 0.09); pad(17.0, tend('06'), (57, 62, 66, 69), 0.09)
    pad(T_FLEE, _CT['dungeon'], (62, 66, 69, 74), 0.08); pad(_CT['dungeon'], DUR + 0.2, (50, 53, 56), 0.1)
    plk = [74, 71, 69, 71, 74, 76, 74, 71]
    for k_, x in enumerate(np.arange(0.2, tend('06'), 0.62)): tone(x, plk[k_ % 8] - (0 if x < 11.5 else 2), 0.5, 0.02, dec=6, buf=MUS, harm=(1.0, 0.4, 0.2))
    for k_, x in enumerate(np.arange(T_FLEE, _CT['dungeon'], 0.21)): tone(x, (74, 76, 78, 76)[k_ % 4], 0.18, 0.016, dec=12, buf=MUS, harm=(1.0, 0.5))   # the chase: plucks double up
    # FX
    for tt, p in splash_events(0, _CT['curtain']):
        if bas[min(n - 1, int(tt * sr))] > 0.5: splash(tt, 0.02 + 0.015 * hsh(int(tt * 10)), int(tt * 77) % 999, 0.35)
    splash(T_GRAB - 0.75, 0.05, 1); knock(T_GRAB, 500, 0.12, 2)
    for k_ in range(6): knock(T_GRAB + 0.06 + k_ * 0.06, 700 + 90 * k_, 0.05, 3 + k_)                # wriggling planks
    put(FX, sfx.slash(0.2, 4), T_SLAP - 0.05, 0.12); thud(T_SLAP, 140, 0.22, 0.2); knock(T_SLAP, 260, 0.25, 5)     # WHAP
    put(FX, sfx.whoosh(0.4, 500, 2500, 6), T_SLIP, 0.08); splash(T_SLIP + 0.95, 0.08, 7)
    tone(T_SLIP, 50, 0.35, 0.05, dec=6, harm=(1.0, 0.5)); tone(T_SLIP + 0.12, 46, 0.45, 0.05, dec=5, harm=(1.0, 0.5))   # the counter "nope"
    for k_ in range(6): splash(T_SHAKE[0] + k_ * 0.12, 0.025, 20 + k_, 0.15)                     # shaking off the water
    put(FX, sfx.whoosh(0.3, 400, 1800, 8), T_SWIPE[0], 0.07); splash(T_SWIPE[1], 0.05, 9)
    splash(T_HOOK[0], 0.03, 10); tone(T_HOOK[0] + 0.1, 86, 0.08, 0.01, dec=20); splash(T_HOOK[1] + 0.3, 0.04, 11)
    for a_, i0, i1 in DUD_HOPS: knock(a_ + 0.6, 600, 0.05, 30 + i0)
    knock(T_BONK, 330, 0.35, 40); thud(T_BONK, 90, 0.2, 0.25)                                           # BONK
    tt = s.T(0.5); put(FX, np.sin(2 * np.pi * (520 * np.exp(-tt * 3) + 120) * tt) * np.exp(-tt * 4), T_BONK + 0.05, 0.05)   # boing
    splash(T_DUDLAND, 0.1, 41)
    for k_ in range(5): splash(T_SNEAK[0] + 0.3 * k_, 0.02, 50 + k_, 0.2)
    splash(T_SNEAK[0] + 0.8, 0.06, 55, 0.5)
    tone(T_LAY, 79, 0.25, 0.05, dec=10, harm=(1.0, 0.3)); knock(T_LAY + 0.02, 1500, 0.04, 60)            # plop
    for k_, m in enumerate((72, 76, 79, 84)): tone(T_SECRET + k_ * 0.09, m, 0.5, 0.035, dec=5, harm=(1.0, 0.4, 0.2))   # secret-area jingle
    tone(T_TOUCH, 88, 0.2, 0.012, dec=15)
    for i in range(20): creak(T_TURN[0] + 0.07 * i, 0.5, 0.03, 70 + i, 220 + 15 * (i % 6))              # 20 lids creak round
    pad(tend('06') - 0.2, T_FLEE + 0.3, (45, 46, 52), 0.14)                                              # the wordless beat: a held, uneasy low chord
    for k_ in range(14): knock(T_FLEE + 0.09 * k_, 400 + 60 * (k_ % 5), 0.05, 90 + k_)                  # snapping lids
    splash(T_BURST + 0.1, 0.12, 100, 0.8); splash(T_SPLASH, 0.15, 101, 0.9)
    for k_ in range(8): knock(T_BURST + 0.2 + 0.18 * k_, 300 + 40 * (k_ % 3), 0.06, 110 + k_)          # the chest chomping on his helmet
    put(FX, sfx.coin(3, 1.2), T_COUNT, 0.08)
    if CTA.on: put(FX, cta.chime(sr), CTA.t0, 1.0)
    fire = soft_fire(s, level=0.012, crackles_per_s=4.0, mask=dun, seed=7)
    if fire is not None: BED += fire
    creak(T_CREEP[0], T_CREEP[1] - T_CREEP[0], 0.03, 120, 160)
    tt = s.T(1.0); put(FX, sfx.bandpass(np.random.default_rng(130).normal(0, 1, len(tt)), 60, 400) * np.minimum(1, tt / 0.3) * np.exp(-tt * 1.5), T_LUNGE - 0.5, 0.12)   # growl
    knock(T_LUNGE, 200, 0.3, 131); put(FX, sfx.whoosh(0.4, 200, 1500, 132), T_LUNGE, 0.12)
    # voice
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        f_ = os.path.join(TTS_DIR, 'wf', f'{k_}.wav')
        if not os.path.exists(f_): continue
        a_, ar = _sf.read(f_); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_); act = np.abs(a_) > 0.02 * np.abs(a_).max()
        a_ = a_ * (0.12 / np.sqrt((a_[act] ** 2).mean())); put(NB, a_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -8.0, 0.05, 0.25) if wins else np.ones(n)
    bed = BED * gd + MUS * (0.55 + 0.45 * gd); fxx = FX * (0.65 + 0.35 * gd)
    L = bed + fxx; R_ = np.roll(bed, 700) + np.roll(fxx, 200)
    pk = max(np.abs(L).max(), np.abs(R_).max()); gv = (pk * 1.6 / np.abs(NB).max()) if np.abs(NB).max() > 0 else 0.0
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.12, length=1.2, decay=3.0)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'waterfall_chests.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'wf')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
