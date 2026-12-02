"""WHY DO SKELETON ARCHERS NEVER RUN OUT OF ARROWS? (Insert Disc 2, 2 Dec 2026) ~32 s final (x1.2 after; v3 Enes 2 Dec: back to 1.2x, more air in the ending), nightkit HD, 9:16.
Brief: briefs/skeleton_archer.md (Enes approved; story + camera plan by GPT/Codex, assets by Codex: examples/skeleton_archer_assets.py).
v2 (Enes 2 Dec, "kurallardan saptik mi?"): the title question is spoken first (key 'q') under a WHY DO cover (rule: title in frame 1).
Rule: a skeleton can make arrows as long as it has bones it can spare. The empty quiver is the plant; the last bone it pulls is the leg
it stands on. The knight (1 HP, voice-over, Enes's clone) hides behind a wooden shield on a stone bridge.
Rib count (Enes 2 Dec): 6 ribs. Before the video 1 arrow is already in the shield and 1 is in the air at frame 0 (left ribs low+mid, the
side away from the main camera); S2 = left high (pulled small in the background of shot A, hits the stone pillar in B); S3 = right high
(on camera in C, it straightens into an arrow); S4/S5 = right mid/low in D. At E the chest is empty -> he pulls his right femur.
Loop: the flung femur lobs high and lands on the shield at the spot where frame 0's arrow lands -> cut to frame 0.
Screen: archer LEFT-back, knight centre (mirror of the brief: a right-handed archer facing the camera points his bow arm to screen-right).
Voice: tools/tts/sa.py.  Render: python tools/render_seq.py examples/skeleton_archer.py --prefix sa --seqs s1,s2,s3,s4,s5 --speed 1.2
Stills: TEST=seq python examples/skeleton_archer.py -> test_sa.png (TEST=1.0,2.0 = build seconds)"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font, fx, sfx, cta
from nightkit.audio import Sound, duck_envelope
import skeleton_archer_assets as A
import quest_egg_assets as QE
from quest_egg import xform

W, H, S = 270, 480, 4
PI = math.pi; V = np.array; FPS = 24; SPEED = 1.2
sm = motion.smooth
def F(x): return round(x * SPEED, 4)
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def win(t, a, b, r=0.25): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def nz(v): v = V(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def lerp(a, b, u): return a + (b - a) * u
def lerp3(a, b, u): return V(a, float) + (V(b, float) - V(a, float)) * u
def rot(axis, ang):
    k = nz(axis); K = V([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * K @ K
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'sa', 'script.json'), encoding='utf-8'))

# =====================================================================================================================
#                                                      TIMELINE (build seconds; the master is x1.2)
# =====================================================================================================================
KEYS = ['q'] + ['%02d' % i for i in range(7)]          # v2 (Enes 2 Dec): 'q' = the spoken title question, under the question cover
LEAD = {'q': 0.1}
GAP = {'q': 0.3, '00': 0.4, '01': 0.95, '02': 1.35, '03': 1.0, '04': 1.0, '05': 2.4, '06': 0.0}   # v3: '05' 1.4 -> 2.4 = longer wordless beat (collapse) before the punchline
def _lines():
    t = 0.0; out = []
    for k in KEYS:
        t += LEAD.get(k, 0.0); out.append((k, round(t, 3))); t += SCR['dur'][k] + GAP[k]
    return out
LINES = _lines(); T0 = dict(LINES)
def tend(k): return T0[k] + SCR['dur'][k]
def ws(k, i): s_ = SCR['sent'][k]; return T0[k] + s_[min(i, len(s_) - 1)][0]
def wt(k, word):
    for a, b, w in SCR.get('words', {}).get(k, []):
        if word.lower() in w.lower(): return T0[k] + a
    return 0.5 * (T0[k] + tend(k))
FLY = 0.36                                                   # arrow flight (5.6 m)
# shots
T_R = ws('00', 1) - 0.25                                     # v4: knight close-up - "what just hit my shield?" (he inspects the bone arrow)
T_B = T0['01'] - 0.25                                        # knight close: steps out
T_C = T0['02'] - 0.3                                         # archer close: quiver head fake -> rib
T_D = T0['03'] - 0.55                                        # side: the shield takes every shot
T_E = tend('03') + 0.45                                      # over the shoulder: empty chest -> the leg
T_F = tend('04') + 0.6                                       # back to frame 0's framing: collapse + femur lob
T_FLICK = tend('06') + 0.1                                   # v4: the pile's bony hand flicks the femur ("one last shot"), low visible lob
FLY_F = 0.85
T_HIT_END = T_FLICK + FLY_F                                  # the femur hits the shield -> hold a few frames -> cut to frame 0
DUR = round(T_HIT_END + 0.3, 3); N = int(round(DUR * FPS))
CUTS = [('open', 0.0), ('react', T_R), ('step', T_B), ('ribs', T_C), ('volley', T_D), ('leg', T_E), ('fall', T_F)]
def fr(x): return int(round(x * FPS))
SEQS = [('s1', 0, fr(T_B)), ('s2', fr(T_B), fr(T_C)), ('s3', fr(T_C), fr(T_D)), ('s4', fr(T_D), fr(T_E)), ('s5', fr(T_E), N)]
_CN = [n for n, _ in CUTS]
def scene(t):
    nm = CUTS[0][0]
    for n_, a in CUTS:
        if t >= a: nm = n_
    return nm
def cut_end(nm): i = _CN.index(nm); return CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR

# arrows: (name, rib, release time, target) - target 'shield' (x, y local) or 'pillar'
SHOTS = [dict(id='S1', rib='rib_l_mid', rel=0.5 - FLY, hit=0.5, at=(-0.15, 0.18)),
         dict(id='S2', rib='rib_l_high', rel=tend('01') - 0.05 - FLY, hit=tend('01') - 0.05, at='pillar'),
         dict(id='S3', rib='rib_r_high', rel=T_D + 0.3 - FLY, hit=T_D + 0.3, at=(0.10, 0.075)),
         dict(id='S4', rib='rib_r_mid', rel=wt('03', 'so') - 0.25 - FLY, hit=wt('03', 'so') - 0.25, at=(-0.035, -0.073)),
         dict(id='S5', rib='rib_r_low', rel=wt('03', 'shot') + 0.3 - FLY, hit=wt('03', 'shot') + 0.3, at=(0.21, -0.20))]
OLD_ARROW = (0.12, -0.25)                                    # in the shield before frame 0
RIB_GONE0 = ('rib_l_low',)                                   # spent before frame 0 (the old arrow); S1's rib is in the air at frame 0
def ribs_gone(t):
    g = list(RIB_GONE0) + ['rib_l_mid']
    for s in SHOTS[1:]:
        if t >= pull_window(s)[0] + 0.25: g.append(s['rib'])
    return g
# archer timing per shot after S1: pull (hand at rib .. rib out), straighten, nock, draw, release
def pull_window(s):
    r = s['rel']
    if s['id'] == 'S2': return (T_B - 1.0, T_B - 0.5)       # v4: off camera during the react close-up - the knight hears the crack
    if s['id'] == 'S3': return (wt('02', 'making') - 0.25, wt('02', 'making') + 0.3)
    return (r - 1.45, r - 1.05)
def cycle(s):
    """hand / rib / arrow phases of one shot (absolute times)"""
    p0, p1 = pull_window(s); r = s['rel']
    if s['id'] == 'S3':
        st = (wt('02', 'ribs') + 0.35, wt('02', 'ribs') + 0.55)     # inspect from p1 until the word 'ribs', then snap straight
        nk = (st[1] + 0.05, st[1] + 0.4); dr = (nk[1] + 0.05, r)
    else:
        st = (p1 + 0.03, p1 + 0.18); nk = (st[1] + 0.02, st[1] + 0.32); dr = (nk[1] + 0.03, r)
    return dict(reach=(p0 - 0.3, p0), pull=(p0, p1), straight=st, nock=nk, draw=dr, rel=r)
T_FAKE = (T0['02'] - 0.15, T0['02'] + 0.75)                  # hand to the empty quiver ... then down to the chest
T_PAT = (T_E + 0.15, T0['04'] + 0.9)                         # pats the empty rib slots
T_BEND = (wt('04', 'saw') - 0.35, wt('04', 'saw') + 0.05)    # sudden, decided bend (head fake: as if he found the next arrow)
T_GRAB = (T_BEND[1], wt('04', 'last') + 0.1)                 # hand to the weight-bearing (right) thigh
T_LOOSE = (T0['05'] + 0.2, tend('05') + 0.05)                # works the femur loose, bow coming up
T_YANK = tend('05') + 0.35                                   # wordless beat: the femur comes out
EB = 1.3                                                    # v3: the ending beats 30 % slower (Enes: the end felt rushed)
T_WOB = (T_YANK + 0.05 * EB, T_YANK + 0.5 * EB)              # wobble
T_FALL = (T_YANK + 0.45 * EB, T_YANK + 1.05 * EB)            # collapse
T_KRAISE = (T_YANK + 0.3 * EB, T_YANK + 0.75 * EB)                     # the knight raises the shield, expecting the last shot
DMG = [(0.0, 0.22), (0.5, 0.34), (SHOTS[2]['hit'], 0.5), (SHOTS[3]['hit'], 0.66), (SHOTS[4]['hit'], 0.84)]
def damage(t):
    d = DMG[0][1]
    for a, v in DMG:
        if t >= a: d = v
    return d
def per(t, cyc, ph=0.0): return math.sin(2 * PI * cyc * t / DUR + ph)

# =====================================================================================================================
#                                                      SET
# =====================================================================================================================
K0 = V((-2.75, 0.0, 0.12)); K_YAW = PI / 2 - 0.42           # knight faces the archer (+X) and a little towards the lens
A0 = V((2.95, 0.0, -0.22)); A_YAW = -0.42
K_OUT = V((-2.95, 0.0, -0.78))                               # B: steps out to his right (towards the far parapet)
PIL_X = (-3.55, 3.75); PIL_Z = A.BRIDGE_EDGE + 0.164
STONE = A.SLATE
def pillar(x, z):
    q = hd.bx((x, 0.56, z), np.eye(3), (0.17, 0.08, 0.2), STONE[2])
    q += hd.bx((x, 1.12, z), np.eye(3), (0.14, 0.52, 0.16), STONE[0])
    q += hd.bx((x, 1.70, z), np.eye(3), (0.18, 0.06, 0.2), STONE[3])
    q += hd.bx((x, 1.83, z), np.eye(3), (0.11, 0.07, 0.13), STONE[1])
    return q
PILLARS = [pillar(x, sd * PIL_Z) for x in PIL_X for sd in (-1, 1)]
PIL_HIT = V((PIL_X[0] + 0.14, 1.55, -PIL_Z + 0.05))         # S2 sticks in the far pillar on the knight's side (its +X face)
LAYERS_FULL = A.bridge_layers()
LAYERS_NO_NEAR = A.bridge_layers(near_parapet=False)

# =====================================================================================================================
#                                                      KNIGHT + SHIELD
# =====================================================================================================================
def kfwd(yaw): return V((math.sin(yaw), 0.0, math.cos(yaw)))
def archer_aim_pt(): return A0 + V((0, 1.45, 0))
# v4 (Enes 2 Dec: "bizimki sadece bekliyor" - the knight must never stand idle): from the volley on he drives the shield across the
# bridge in short shuffle steps; every hit kicks the shield back and costs him RECOIL metres, then he pushes on. Opening: hit kick + peeks.
ADIR = nz(V((A0[0] - K0[0], 0.0, A0[2] - K0[2])))
STEP_LEN = 0.24; RECOIL = 0.12
HITS_SH = [s['hit'] for s in SHOTS if s['at'] != 'pillar']
def _steps():
    out = []; t = T_D + 0.15
    while t < T_BEND[0] - 0.45:
        if any(h - 0.45 < t < h + 0.4 for h in HITS_SH): t += 0.05; continue
        out.append(round(t, 3)); t += 0.6 if t < T_E else 0.85
    return out
STEPS = _steps()
def prog(t, lag=0.0, dur=0.3):
    """metres advanced along ADIR (lag/dur: per-foot / body timing of each shuffle step)"""
    p = STEP_LEN * sum(sm(seg01(t, s + lag, s + lag + dur)) for s in STEPS)
    return p - RECOIL * sum(sm(seg01(t, h, h + 0.12)) for h in HITS_SH[1:])
def kick(t):
    """0..1 shield knock-back on every hit (fast in, slow out)"""
    k = 0.0
    for h in HITS_SH + [T_HIT_END]:
        if h - 0.02 <= t < h + 0.6: k = max(k, min(1.0, (t - h + 0.02) / 0.05) * math.exp(-(t - h) / 0.16))
    return k
PUSH = lambda t: sm(seg01(t, T_D, T_D + 0.35))             # shield-push stance from the volley on
def peek(t):
    """0..1: head + shoulders lean out past the shield edge (opening), 0 behind it"""
    return max(win(t, 1.45, 3.15, 0.35), win(t, 4.35, T_R + 0.02, 0.3)) if t < T_R else 0.0
T_INSP = (T_R + 0.1, T_B - 0.95)                             # tips the shield face up and looks at the bone arrow ...
T_SNAP = T_B - 0.86                                          # ... until the crack of a rib off camera: head snaps to the archer
def insp(t): return sm(seg01(t, T_INSP[0], T_INSP[0] + 0.45)) * (1 - sm(seg01(t, T_SNAP + 0.08, T_SNAP + 0.42))) if scene(t) == 'react' else 0.0
def knight_base(t):
    sc = scene(t)
    if sc == 'step':
        u_out = sm(seg01(t, ws('01', 1) - 0.25, ws('01', 1) + 0.55)); u_back = sm(seg01(t, SHOTS[1]['hit'] + 0.12, SHOTS[1]['hit'] + 0.55))
        return lerp3(K0, K_OUT, u_out * (1 - u_back)), u_out, u_back
    return K0 + ADIR * prog(t, 0.06), 0.0, 0.0
K_END = K0 + ADIR * prog(DUR, 0.06)                          # where the push ends (the fall shot follows him there)
def shield_state(t):
    """(centre, rotation, knight pose extras): raised in front / lowered at his left side in B"""
    base, u_out, u_back = knight_base(t); yaw = K_YAW; Wk = hd.Ry(yaw)
    to_a = nz(archer_aim_pt() - (base + V((0, 1.1, 0)))); fwd = kfwd(yaw)
    up_n = nz(0.6 * to_a + 0.4 * fwd + V((0, 0.06, 0)))
    raise_ = 1.0; crouch = 0.06
    sc = scene(t)
    if sc == 'open': raise_ = 0.75 + 0.25 * sm(seg01(t, 0.0, 0.3))
    if sc == 'step':
        raise_ = 1 - sm(seg01(t, T0['01'] + 0.3, T0['01'] + 0.9)) * (1 - sm(seg01(t, SHOTS[1]['hit'] + 0.1, SHOTS[1]['hit'] + 0.45)))
    pu = PUSH(t); crouch = 0.06 + 0.06 * pu
    if sc == 'leg': raise_ = 1 - 0.35 * win(t, T0['04'] + 0.2, T_E + 99, 0.5)
    if sc == 'fall': raise_ = 0.75 + 0.25 * sm(seg01(t, *T_KRAISE)); crouch = 0.12
    hi_c = base + Wk @ V((-0.12, 1.06 - crouch * 0.6, 0.46 + 0.05 * pu)); lo_c = base + Wk @ V((-0.36, 0.86, 0.22))
    c = lerp3(lo_c, hi_c, raise_)
    lo_n = nz(Wk @ V((-0.45, 0.05, 1.0))); n = nz(lerp3(lo_n, up_n, raise_))
    ui = insp(t)                                                                  # v4: turned out to his left like a plate (he reads the arrow)
    if ui > 0:
        c = c + Wk @ V((-0.06, -0.06, -0.06)) * ui; n = nz(lerp3(n, nz(Wk @ V((-0.8, 0.12, 0.6))), ui))
    k = kick(t)                                                                   # v4: every hit knocks the shield back + tips it
    if k > 0:
        c = c - fwd * 0.10 * k; n = nz(n + V((0, 0.35 * k, 0)))
    R = A.axis_frame(n)
    return c, R, dict(base=base, yaw=yaw, crouch=crouch, raise_=raise_, out=u_out * (1 - u_back))
def knight_pose(t):
    c, R, st = shield_state(t); yaw = st['yaw']; Wk = hd.Ry(yaw); normal = R[:, 2]
    lh = c + R @ V((-0.16, 0, -0.112)); rh = c + R @ V((0.16, 0, -0.112))
    P = dict(base=tuple(st['base']), yaw=yaw, lean=0.08, crouch=st['crouch'], eyes='open', mouth='grit', brow=0.4,
             lh_w=lh, lpalm=tuple(-normal), lpalm_local=False, lgrip=0.55, cape_sway=0.3 * per(t, 9), cape_t=t)
    u = st['raise_']
    rest = st['base'] + Wk @ V((0.27, 0.86, 0.08))
    P['rh_w'] = lerp3(rest, rh, sm(seg01(u, 0.55, 1.0))); P['rpalm'] = tuple(nz(lerp3(Wk @ V((-1, 0, 0.2)), -normal, sm(seg01(u, 0.55, 1.0)))))
    P['rpalm_local'] = False; P['rgrip'] = 0.35 + 0.35 * u
    P['rpole_c'] = (1.0, -0.25, -0.15); P['lpole_c'] = (-1.0, -0.3, -0.3)       # elbows out: the right arm crosses to the far grip
    look_a = nz(archer_aim_pt() - (st['base'] + V((0, 1.6, 0))))
    hy = math.atan2(look_a[0], look_a[2]) - yaw; P['head'] = (max(-0.5, min(0.5, hy)), -0.05, 0.0)
    # v4: never idle - push stance, hit flinches, peeks past the shield edge, reading the arrow, a breath
    pu = PUSH(t); k = kick(t); pk = peek(t); ui = insp(t)
    P['lean'] = 0.08 + 0.16 * pu - 0.22 * k + 0.012 * math.sin(t * 2 * PI / 2.6)
    P['side'] = -0.16 * pk; P['twist'] = -0.12 * pk + 0.05 * pu
    P['head'] = (P['head'][0] + 0.15 * pk - 0.2 * k, P['head'][1] + 0.12 * pk - 0.18 * k, 0.0)
    if k > 0.25: P['brow'] = 0.8; P['mouth'] = 'o'
    if scene(t) == 'react':
        sc_, sR, _ = shield_state(t); pt = A.shield_socket(sc_, sR, *SHOTS[0]['at']) + sR[:, 2] * 0.3       # the S1 arrow's shaft
        dv = nz(pt - (st['base'] + V((0, 1.62, 0)))); ly = math.atan2(dv[0], dv[2]) - yaw; lp = math.asin(max(-1.0, min(1.0, dv[1])))
        P['head'] = (lerp(P['head'][0], max(-0.9, min(0.9, ly)), ui), lerp(P['head'][1], lp, ui), 0.0)
        P['side'] = 0.12 * ui; P['lean'] = P['lean'] + 0.06 * ui
        snap = win(t, T_SNAP, T_B + 0.5, 0.12)                                    # the crack: eyes wide at the archer
        if ui > 0.5: P['brow'] = 0.1; P['mouth'] = 'grit'
        if snap > 0.3: P['brow'] = 0.9; P['mouth'] = 'o'
    if scene(t) == 'step':
        flinch = win(t, SHOTS[1]['hit'] - 0.05, SHOTS[1]['hit'] + 0.6, 0.12)
        P['lean'] = 0.08 - 0.18 * flinch; P['brow'] = 0.6; P['mouth'] = 'o' if flinch > 0.3 else 'grit'
        P['head'] = (P['head'][0] - 0.25 * flinch, -0.1 * flinch, 0.0)
    if scene(t) == 'fall' and t > T_FALL[1] + 0.3: P['mouth'] = 'o'; P['brow'] = -0.2
    # feet: planted; B steps out / back with lifted feet
    b = st['base']
    for sd, key, lag in ((1, 'r', 0.16), (-1, 'l', 0.0)):                      # v4: left (shield side) foot leads each shuffle step
        off = lerp3(V((sd * 0.13, 0.078, 0.02 - sd * 0.06)), V((sd * 0.15, 0.078, 0.01 - sd * 0.16)), pu)
        lift = sum(0.07 * math.sin(PI * seg01(t, s + lag, s + lag + 0.25)) for s in STEPS if s + lag < t < s + lag + 0.25)
        P[key + 'f_w'] = K0 + ADIR * prog(t, lag, 0.25) + Wk @ off + V((0, lift, 0))
    if scene(t) == 'step':                                                      # each foot: planted at K0 -> step -> planted at K_OUT -> step back
        for sd, key, dt in ((1, 'r', 0.0), (-1, 'l', 0.22)):
            off = Wk @ V((sd * 0.16, 0.078, 0.02 - sd * 0.06)); w1 = (ws('01', 1) - 0.25 + dt, ws('01', 1) + 0.25 + dt)
            w2 = (SHOTS[1]['hit'] + 0.12 + dt, SHOTS[1]['hit'] + 0.45 + dt); u1 = seg01(t, *w1); u2 = seg01(t, *w2)
            pos = lerp3(lerp3(K0, K_OUT, sm(u1)), K0, sm(u2)) + off
            lift = 0.09 * (math.sin(PI * u1) if 0 < u1 < 1 else 0) + 0.09 * (math.sin(PI * u2) if 0 < u2 < 1 else 0)
            P[key + 'f_w'] = pos + V((0, lift, 0))
    return P
def lodged(t):
    """arrows (and the final femur) stuck in the shield, in shield-local coordinates -> world"""
    c, R, _ = shield_state(t); out = []
    hits = [dict(at=OLD_ARROW, d=nz(V((0.08, -0.06, -1.0))))]
    for s in SHOTS:
        if s['at'] != 'pillar' and t >= s['hit']:
            hits.append(dict(at=s['at'], d=s.get('_dl', nz(V((0.0, -0.04, -1.0))))))
    for h in hits:
        tip = A.shield_socket(c, R, *h['at']); out.append(A.bone_arrow(tip, R @ h['d']))
    return out

# =====================================================================================================================
#                                                      ARCHER
# =====================================================================================================================
def aim_dir(t):
    c, R, _ = shield_state(t); return nz(c - (A0 + V((0, 1.5, 0))))
def aim_grip(rig0, aim, draw_full=0.92):
    """bow grip so that full draw puts the nock under the right side of the jaw"""
    Fm = A.axis_frame(aim); anchor = rig0['head'] + rig0['head_frame'] @ V((0.05, -0.095, 0.06))
    return anchor - Fm @ V((0, 0.055, -0.16 - 0.40 * draw_full)), anchor
def cur_shot(t):
    """the shot whose cycle the archer is in at time t (S2..S5); None in between"""
    for s in SHOTS[1:]:
        cy = cycle(s)
        if cy['reach'][0] <= t < cy['rel'] + 0.45: return s, cy
    return None, None
def archer_state(t):
    """returns dict(rig kwargs, bow=(grip, aim, draw) or None, held=('rib', pts)|('arrow', tail, dir)|('femur', a, b), removed, jaw)"""
    sc = scene(t); yaw = A_YAW; lean = 0.05; crouch = 0.0; hy = -0.55; hp_ = 0.05
    jaw = 0.06 + 0.03 * max(0.0, per(t, 11)); removed = list(ribs_gone(t)); held = None
    aim = aim_dir(t); kw = dict(base=A0, yaw=yaw)
    rig0 = A.archer_rig(A0, yaw, lean=lean, crouch=crouch, head_yaw=hy, head_pitch=hp_)
    grip, anchor = aim_grip(rig0, aim)
    bow_up = 1.0; draw = 0.0; rh = None
    # S1 follow-through at frame 0 (released at -0.14 s)
    if t < 0.6: rh = lerp3(anchor + V((0.04, 0.02, 0.06)), anchor + rig0['root'] @ V((0.10, -0.12, -0.10)), sm(seg01(t, 0.0, 0.6)))
    s, cy = cur_shot(t)
    if s is not None:
        rig_now = A.archer_rig(A0, yaw, lean=lean, crouch=crouch, head_yaw=hy, head_pitch=hp_)
        pts = A.rib_points(rig_now, s['rib']); grab = pts[2]
        rest = anchor + rig0['root'] @ V((0.10, -0.12, -0.10))
        out_dir = nz(rig0['root'] @ V((0.7 if 'r_' in s['rib'] else -0.7, 0.1, 0.7)))
        pulled = grab + out_dir * 0.30 + V((0, 0.06, 0))
        if s['id'] == 'S3': pulled = grab + out_dir * 0.08 + V((0, 0.08, 0)) + rig0['root'] @ V((0, 0, 0.30))   # v4 (Codex): held up in front of the chest, in frame
        nock0 = A.bow_nock(grip, aim, 0.0)
        if t < cy['reach'][1]:
            u = sm(seg01(t, *cy['reach'])); rh = lerp3(rest, grab, u)
            if s['id'] == 'S3':                                              # head fake: up to the empty quiver first
                qa, qd = A._quiver_anchor(rig0); mouth = qa + qd * 0.62 + rig0['root'] @ V((-0.02, 0.06, 0.12))
                uq = sm(seg01(t, T_FAKE[0], T_FAKE[0] + 0.45)); ud = sm(seg01(t, T_FAKE[1] - 0.2, cy['reach'][1]))
                rh = lerp3(lerp3(rest, mouth, uq), grab, ud); hy = -0.55 + 0.75 * win(t, T_FAKE[0], T_FAKE[1], 0.3); hp_ = 0.05 + 0.2 * win(t, T_FAKE[0], T_FAKE[1], 0.3)
                hp_ += 0.35 * sm(seg01(t, T_FAKE[1] - 0.15, cy['reach'][1]))
        elif t < cy['pull'][1]:
            u = sm(seg01(t, *cy['pull'])); rh = lerp3(grab, pulled, u); removed.append(s['rib'])
            held = ('rib', [p + (rh - grab) for p in pts])
            if s['id'] == 'S3': hp_ = 0.4 - 0.2 * u; hy = -0.2 + 0.5 * u
        elif t < cy['nock'][0]:
            rh = pulled; removed.append(s['rib']); u = sm(seg01(t, *cy['straight']))
            if s['id'] == 'S3': hy = 0.3 - 0.3 * u; hp_ = 0.2
            base_pts = [p + (pulled - grab) for p in pts]; mid = pulled
            straight_dir = nz(aim + V((0, 0.15, 0)))
            line = [mid + straight_dir * (i / 3 - 0.35) * 0.68 for i in range(4)]
            held = ('rib', [lerp3(b_, l_, u) for b_, l_ in zip(base_pts, line)]) if u < 1 else ('arrow', mid - straight_dir * 0.35 * 0.68 * 1.0 + straight_dir * 0.0, straight_dir)
            if u >= 1: held = ('arrow', line[0], straight_dir)
        elif t < cy['draw'][0]:
            u = sm(seg01(t, *cy['nock'])); straight_dir = nz(aim + V((0, 0.15, 0)))
            tail0 = pulled - straight_dir * 0.35 * 0.68; rh = lerp3(pulled, nock0, u); removed.append(s['rib'])
            d_ = nz(lerp3(straight_dir, aim, u)); held = ('arrow', lerp3(tail0, nock0, u), d_)
        elif t < cy['rel']:
            draw = sm(seg01(t, *cy['draw'])); rh = A.bow_nock(grip, aim, draw); removed.append(s['rib'])
            held = ('arrow', rh, aim); hy = -0.55 - 0.15 * draw
        else:
            u = sm(seg01(t, cy['rel'], cy['rel'] + 0.45)); rh = lerp3(anchor + rig0['root'] @ V((0.05, 0.0, -0.06)), rest, u); removed.append(s['rib'])
    # E: pats the empty chest, bends, grabs the thigh; F: loosens, yanks, falls
    if sc == 'leg' or sc == 'fall':
        bow_up = 1 - 0.7 * sm(seg01(t, T_E, T_E + 0.6))
        chest_pt = rig0['hip'] + rig0['chest'] @ V((0.05, 0.34, 0.16))
        rest = anchor + rig0['root'] @ V((0.10, -0.25, -0.05))
        if t < T_BEND[0]:
            u = sm(seg01(t, T_PAT[0], T_PAT[0] + 0.35)); tap = 0.03 * max(0.0, math.sin((t - T_PAT[0]) * 16)) * win(t, T_PAT[0] + 0.35, T_PAT[1], 0.1)
            rh = lerp3(rest, chest_pt + rig0['chest'] @ V((0, 0, tap)), u * (1 - sm(seg01(t, T_PAT[1], T_PAT[1] + 0.3))))
            if t >= T_PAT[1]: rh = lerp3(chest_pt, rest, sm(seg01(t, T_PAT[1], T_PAT[1] + 0.3)))
            hp_ = 0.05 + 0.45 * win(t, T_PAT[0], T_PAT[1] + 0.2, 0.3); hy = -0.55 + 0.4 * win(t, T_PAT[0], T_PAT[1] + 0.2, 0.3)
        else:
            ub = sm(seg01(t, *T_BEND)); lean = 0.05 + 0.45 * ub; crouch = 0.08 * ub; hp_ = 0.05 + 0.35 * ub; hy = -0.3
            rig_b = A.archer_rig(A0, yaw, lean=lean, crouch=crouch)
            thigh = lerp3(rig_b['r']['leg_root'], rig_b['r']['knee'], 0.5) + rig_b['root'] @ V((0.07, 0, 0.04))
            rh = lerp3(rest, thigh, sm(seg01(t, *T_GRAB)))
            if sc == 'fall':
                ul = sm(seg01(t, T_LOOSE[0], T_LOOSE[1])); lean = 0.5 - 0.3 * ul; hp_ = 0.4 - 0.25 * ul; bow_up = 0.3 + 0.7 * sm(seg01(t, T_LOOSE[0], T_LOOSE[0] + 0.8))
                rig_b = A.archer_rig(A0, yaw, lean=lean, crouch=crouch)
                thigh = lerp3(rig_b['r']['leg_root'], rig_b['r']['knee'], 0.5) + rig_b['root'] @ V((0.07, 0, 0.04))
                rh = thigh + V((0.012 * math.sin(t * 40), 0.01 * math.sin(t * 33), 0)) * (ul > 0) * (1 - seg01(t, T_YANK - 0.1, T_YANK))
                if t >= T_YANK:
                    uy = sm(seg01(t, T_YANK, T_YANK + 0.18)); rh = thigh + rig_b['root'] @ V((0.30, 0.25, 0.25)) * uy
                    removed.append('thigh_r'); held = ('femur', rh, nz(V((0.2, -1.0, 0.1))))
        kw['lean'] = lean; kw['crouch'] = crouch
    if t >= T_YANK: removed = list(set(removed) | {'thigh_r'})
    kw.update(lean=lean, crouch=crouch, head_yaw=hy, head_pitch=hp_)
    rig0 = A.archer_rig(A0, yaw, lean=lean, crouch=crouch, head_yaw=hy, head_pitch=hp_)
    grip, anchor = aim_grip(rig0, aim)
    if bow_up < 1:
        low_grip = rig0['hip'] + rig0['root'] @ V((-0.30, 0.05, 0.22)); grip = lerp3(low_grip, grip, bow_up)
        aim = nz(lerp3(nz(rig0['root'] @ V((-0.3, -0.2, 1.0))), aim, bow_up))
    if rh is None: rh = lerp3(A.bow_nock(grip, aim, 0.0), anchor + rig0['root'] @ V((0.10, -0.12, -0.10)), 1.0)
    if s is not None and held is not None and held[0] == 'arrow' and t >= cycle(s)['draw'][0]: rh = A.bow_nock(grip, aim, draw); held = ('arrow', rh, aim)
    kw.update(right_hand=rh, left_hand=grip)
    return dict(kw=kw, bow=(grip, aim, draw), held=held, removed=sorted(set(removed)), jaw=jaw)
def archer_faces(t):
    st = archer_state(t); rig = A.archer_rig(**st['kw'])
    if scene(t) == 'fall' and t >= T_FALL[0]: return collapse(t, st)
    parts = A.archer_parts(rig, removed=st['removed'], jaw=st['jaw'])
    if scene(t) == 'fall' and T_WOB[0] <= t < T_FALL[0]:                   # wobble: the whole body tips about the left foot
        u = seg01(t, *T_WOB); ang = 0.10 * math.sin(u * PI * 3) * (1 - u) + 0.16 * sm(u)
        piv = rig['l']['ankle']; R = rot(V((0.3, 0, 1.0)), -ang)
        parts = {k: xform(v, piv, R) for k, v in parts.items()}
    q = [f for v in parts.values() for f in v]
    grip, aim, draw = st['bow']; q += A.bow(grip, aim, draw)
    h = st['held']
    if h is not None:
        if h[0] == 'rib': q += A.rib_faces(h[1])
        elif h[0] == 'arrow': q += A.bone_arrow(h[1] + nz(h[2]) * 0.68, h[2])
        elif h[0] == 'femur': q += A.bone_segment(h[1] - h[2] * 0.06, h[1] + h[2] * 0.40, 0.047)
    return q
# collapse: every part tips and drops into a pile; seeded rest poses
_COL = {}
def collapse_plan():
    if 'plan' in _COL: return _COL['plan']
    st = archer_state(T_FALL[0] - 1e-3); rig = A.archer_rig(**st['kw'])
    parts = A.archer_parts(rig, removed=st['removed'], jaw=0.12)
    grip, aim, _ = st['bow']; parts['bow'] = A.bow(grip, aim, 0.0)
    rng = np.random.default_rng(7); plan = []
    for j, (name, faces) in enumerate(parts.items()):
        piv = np.mean([f['c'] for f in faces], axis=0)
        ang = rng.uniform(-0.4, 0.4); Rf = hd.Ry(j * 1.47 + 0.3) @ hd.Rz(PI / 2 + ang)
        if name == 'head': Rf = hd.Ry(-0.6) @ hd.Rx(-0.3)
        if name in ('torso', 'pelvis', 'quiver', 'pauldron'): Rf = hd.Ry(0.4 + j) @ hd.Rx(PI / 2 * 0.9)
        p = xform(faces, piv, Rf); low = min(v_[1] for f in p for v_ in f['p'])
        r_ = 0.12 + 0.33 * rng.random(); a_ = rng.uniform(0, 2 * PI)
        dest = V((A0[0] - 0.1 + r_ * math.cos(a_), piv[1] - low + 0.015, A0[2] - 0.1 + 0.8 * r_ * math.sin(a_)))
        if name == 'head': dest = V((A0[0] - 0.55, piv[1] - low + 0.02, A0[2] + 0.05))
        if name == 'bow': dest = V((A0[0] - 0.35, piv[1] - low + 0.01, A0[2] - 0.35))
        delay = 0.12 * rng.random() + (0.18 if name == 'head' else 0.0) + (0.1 if name in ('arm_l', 'hand_l', 'bow') else 0.0)
        plan.append((name, faces, piv, Rf, dest, delay))
    _COL['plan'] = plan; return plan
def piece_xf(name, t):
    """(pivot, rotation, translation) of one collapse piece at time t"""
    for nm, faces, piv, Rf, dest, delay in collapse_plan():
        if nm != name: continue
        u = seg01(t, T_FALL[0] + delay, T_FALL[1] + delay); ue = u * u                 # falls (accelerates)
        bounce = 0.05 * math.sin(PI * seg01(t, T_FALL[1] + delay, T_FALL[1] + delay + 0.18)) if u >= 1 else 0.0
        Rt = np.eye(3)
        cosang = max(-1.0, min(1.0, (np.trace(Rf) - 1) / 2)); th = math.acos(cosang)    # interpolate rotation via axis-angle of Rf
        if th > 1e-6:
            ax = V((Rf[2, 1] - Rf[1, 2], Rf[0, 2] - Rf[2, 0], Rf[1, 0] - Rf[0, 1])) / (2 * math.sin(th)); Rt = rot(ax, th * sm(u))
        pos = lerp3(piv, V((dest[0], piv[1], dest[2])), sm(u)); pos[1] = lerp(piv[1], dest[1], ue) + bounce
        if name == 'hand_r':                                                       # v4: the bony hand twitches, then flicks the femur
            fl = math.sin(PI * seg01(t, T_FLICK - 0.3, T_FLICK + 0.1)) + 0.4 * win(t, T_FLICK - 0.9, T_FLICK - 0.55, 0.1) * math.sin(t * 40)
            Rt = rot(V((0, 0, 1.0)), 0.6 * fl) @ Rt; pos = pos + V((0, 0.06 * max(0.0, fl), 0))
        return piv, Rt, pos - piv
    return V((0, 0, 0.0)), np.eye(3), V((0, 0, 0.0))
def collapse(t, st):
    q = []
    for name, faces, piv, Rf, dest, delay in collapse_plan():
        c_, R_, d_ = piece_xf(name, t); q += xform(faces, c_, R_, d_)
    return q
def femur_held_pts():
    """femur ends in the hand just before the collapse (it rides the hand piece into the pile)"""
    if 'fem' not in _COL:
        h = archer_state(T_FALL[0] - 1e-3)['held']; _COL['fem'] = (V(h[1], float) - h[2] * 0.06, V(h[1], float) + h[2] * 0.40)
    return _COL['fem']
def femur_in_pile(t):
    a, b = femur_held_pts(); c_, R_, d_ = piece_xf('hand_r', t)
    return c_ + R_ @ (a - c_) + d_, c_ + R_ @ (b - c_) + d_
# v4: low lob from the pile's hand to the shield spot of S1 (Codex v3: the old high lob was off screen for 2.75 s)
LOB_H = 0.75
def femur_flight(t):
    a, b = femur_in_pile(T_FLICK); p0 = 0.5 * (a + b); d0 = nz(b - a)
    c, R, _ = shield_state(T_HIT_END); p1 = A.shield_socket(c, R, *SHOTS[0]['at']) + R[:, 2] * 0.06
    u = seg01(t, T_FLICK, T_HIT_END); p = lerp3(p0, p1, u) + V((0, 4 * LOB_H * u * (1 - u), 0))
    d_end = nz(V((0, 1.0, 0)) + 0.3 * R[:, 0]); axis = nz(np.cross(d_end, -R[:, 2]))
    d = nz(lerp3(d0, rot(axis, 1.75 * 2 * PI * (u - 1)) @ d_end, sm(min(1.0, u / 0.15))))
    if t > T_HIT_END:                                                           # bounces off the oak, drops a little (the held frames)
        v = seg01(t, T_HIT_END, T_HIT_END + 0.3); p = p1 + R[:, 2] * 0.22 * math.sin(PI * 0.5 * v) + V((0, -0.35 * v * v, 0)); d = rot(axis, 2.5 * v) @ d_end
    return p, d
def femur_faces(t):
    if t < T_FALL[0]: return []
    if t < T_FLICK: a, b = femur_in_pile(t); return A.bone_segment(a, b, 0.047)
    p, d = femur_flight(t); return A.bone_segment(p - d * 0.23, p + d * 0.23, 0.047)

# arrows in flight
def flight(s, t):
    if not (s['rel'] <= t < s['hit']): return None
    st = archer_state(s['rel'] - 1e-3); grip, aim, _ = st['bow']; nock = A.bow_nock(grip, aim, 0.92)
    p0 = nock + aim * 0.68
    if s['at'] == 'pillar': p1 = PIL_HIT
    else:
        c, R, _ = shield_state(s['hit']); p1 = A.shield_socket(c, R, *s['at'])
        s['_dl'] = R.T @ nz(p1 - p0)
    u = seg01(t, s['rel'], s['hit']); p = lerp3(p0, p1, u) + V((0, 0.12 * math.sin(PI * u), 0))
    return A.bone_arrow(p, nz(p1 - p0 + V((0, 0.25 * math.cos(PI * u), 0))))
def _prime_dirs():
    for s in SHOTS:
        if s['at'] != 'pillar': flight(s, 0.5 * (s['rel'] + s['hit']))
_prime_dirs()
def pillar_arrow(t):
    s = SHOTS[1]
    if t < s['hit']: return []
    st = archer_state(s['rel'] - 1e-3); grip, aim, _ = st['bow']; p0 = A.bow_nock(grip, aim, 0.92) + aim * 0.68
    return A.bone_arrow(PIL_HIT, nz(PIL_HIT - p0))

# =====================================================================================================================
#                                                      CAMERA
# =====================================================================================================================
# (shot, t-start pos, target, fov) -> (end pos, target, fov); positions are filled by eye on TEST stills
CAM = {
    'open':   (((8.50, 1.80, 0.60), (-1.20, 0.95, -0.05), 16), ((8.25, 1.80, 0.62), (-1.20, 0.97, -0.05), 15.5)),
    'react':  (((-1.70, 1.48, 1.62), (-2.62, 1.36, 0.05), 46), ((-1.78, 1.46, 1.52), (-2.64, 1.36, 0.05), 41)),
    'step':   (((-0.70, 1.62, 1.85), (-2.80, 1.42, -0.35), 46), ((-0.95, 1.60, 1.55), (-2.85, 1.45, -0.45), 44)),
    'ribs':   (((1.65, 1.62, 1.35), (2.85, 1.30, -0.05), 52), ((1.95, 1.55, 1.05), (2.90, 1.40, 0.02), 47)),   # v4 (Codex): aimed left so the pulling hand + rib stay in
    'volley': (((-1.05, 1.40, 2.35), (-2.70, 1.12, 0.05), 50), ((-1.25, 1.42, 2.20), (-2.72, 1.12, 0.05), 47)),
    'leg':    (((-3.75, 1.90, -0.03), (2.90, 1.28, -0.20), 24), ((-3.72, 1.88, -0.03), (2.90, 1.22, -0.20), 23)),   # v4: right behind his helmet
    'fall':   (((8.40, 1.80, 0.60), (-1.20, 0.95, -0.05), 16), ((8.25, 1.80, 0.62), (-1.20, 0.95, -0.05), 15.5)),
}
def cam_shot(t):
    sc = scene(t); (p0, g0, f0), (p1, g1, f1) = CAM[sc]; a, b = [x for n_, x in CUTS if n_ == sc][0], cut_end(sc)
    u = sm(seg01(t, a, b)); pos = lerp3(p0, p1, u); tgt = lerp3(g0, g1, u); fov = lerp(f0, f1, u)
    if sc == 'leg':                                                             # the lens follows the hand down to the thigh
        k = sm(seg01(t, T_BEND[0], T_GRAB[1] + 0.2)); tgt = tgt + V((0, -0.45 * k, 0)); fov = fov + 2 * k
    if sc == 'volley': d = ADIR * prog(t, 0.1, 0.45); pos = pos + d; tgt = tgt + d    # v4: tracks the push (smoothed body timing)
    if sc == 'leg': pos = pos + ADIR * prog(t, 0.1, 0.45)                       # v4: over his shoulder as he creeps closer
    if sc == 'fall':                                                            # v4: he is closer now -> widen the lens so knight + shield keep
        d0 = np.linalg.norm((K0 - V(pos))[[0, 2]]); d1 = np.linalg.norm((K_END - V(pos))[[0, 2]])     # frame 0's size + spot (loop)
        fov = math.degrees(2 * math.atan(math.tan(math.radians(fov) / 2) * d0 / d1))
    return pos, tgt, fov
    return pos, tgt, fov

# =====================================================================================================================
#                                                      RENDER
# =====================================================================================================================
SKY_TOP = V((104, 150, 190)); SKY_LOW = V((218, 214, 178)); FOG = (150, 168, 176)
def world_layers(t):
    sc = scene(t)
    base = LAYERS_NO_NEAR if sc in ('volley',) else LAYERS_FULL
    layers = list(base) + PILLARS
    kb = knight_pose(t)
    layers.append(QE.contact_shadow(kb['base'][0], kb['base'][2], 0.34, 0.24))
    layers.append(QE.knight(kb))
    c, R, _ = shield_state(t); layers.append(A.shield(c, R, damage=damage(t)))
    layers += lodged(t)
    if not (sc == 'fall' and t >= T_FALL[1] + 0.3): layers.append(QE.contact_shadow(A0[0], A0[2], 0.30, 0.22))
    else: layers.append(QE.contact_shadow(A0[0] + 0.1, A0[2] + 0.1, 0.75, 0.45))
    layers.append(archer_faces(t))
    for s in SHOTS:
        f_ = flight(s, t)
        if f_: layers.append(f_)
    layers.append(pillar_arrow(t)); layers.append(femur_faces(t))
    if sc in ('volley', 'open', 'fall', 'step'):
        for s in SHOTS:
            if s['at'] != 'pillar' and s['hit'] <= t < s['hit'] + 0.35:
                p = A.shield_socket(c, R, *s['at']); layers.append(fx.sparks(t, s['hit'], tuple(p + R[:, 2] * 0.05), life=0.3, n=8, r=0.25, hot=(255, 240, 200), cool=(200, 150, 90), seed=3))
    if sc == 'fall' and T_FALL[1] - 0.1 <= t < T_FALL[1] + 0.8:
        layers.append(fx.dust(t, T_FALL[1] - 0.1, (A0[0], 0.02, A0[2]), life=0.8, n=10, r0=0.2, r1=0.9, size=0.12))
    return [l for l in layers if l]
def world(t, cam=None, fov=None): return world_layers(t), None          # tools/qa/overlap_qa.py signature
def frame_low(t):
    pos, tgt, fov = cam_shot(t); cam = Camera.look(tuple(pos), tuple(tgt))
    g = V(tgt); key = g + V((3.0, 4.2, 4.0)); rim = g + V((-2.2, 2.8, -2.6))
    lights = ((tuple(key), (255, 232, 196), 1.45), (tuple(rim), (176, 212, 245), 0.85))
    R_ = Renderer(W, H, fog=FOG)
    img, vi, zb = zrender(R_, cam, world_layers(t), lights, fov=fov, fog_start=11, fog_end=36, ambient=0.6, return_z=True)
    arr = look.outline(np.asarray(img).astype(np.float32), zb, thr=0.13, dark=0.22, tint=(29, 35, 43))
    y = np.arange(H)[:, None, None] / H
    sky = SKY_TOP * (1 - y) + SKY_LOW * y + np.zeros((1, W, 1))
    arr[zb == 0] = sky[zb == 0]
    return post.ps1(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), levels=6), (R_, vi)

# =====================================================================================================================
#                                                      OVERLAYS (1080 x 1920)
# =====================================================================================================================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else x
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(cov=('WHY DO SKELETONS', 'NEVER RUN OUT', 'OF ARROWS?'), hp='1 HP')
for _s in [*TX['cov'], TX['hp']]: font.check(_s)
WHT = (246, 242, 230); RED = (232, 58, 52); BONE_C = (238, 228, 196)
def heart(d, x, y, s=7, col=RED):
    rows = [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == 'X': d.rectangle([x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1], fill=col)
def hud(d, t):
    sc = scene(t)
    if sc == 'ribs': return
    x0, y0 = 70, 150; blink = (int(t * 3) % 2 == 0)
    d.rectangle([x0 - 16, y0 - 16, x0 + 300, y0 + 70], fill=(18, 16, 24))
    heart(d, x0, y0 + 4, 8, RED if blink else (150, 30, 30))
    ctext(d, TX['hp'], y0 + 4, 7, WHT, x=x0 + 80)
def cover(d, t):
    if not (0 <= t < tend('q') + 0.15): return                                  # the question cover while the question is spoken
    sc = [min(c_, max(6, int(1000 / (len(l_) * 6 - 1)))) for l_, c_ in zip(TX['cov'], (10, 11, 13))]; y = 300
    for s, c, col in zip(TX['cov'], sc, (BONE_C, BONE_C, (255, 222, 96))): ctext(d, s, y, c, col, o=6); y += 8 * c + 24
def overlays(d, t):
    cover(d, t); hud(d, t)
SUBS = look.WordPop(SCR, [x for x in LINES if x[0] != 'q'], W, H, S, {'K': (244, 240, 58)}, sub_y=0.76,
                    hil={'EMPTY', 'RIBS', 'EVERY', 'LAST', 'LOAD-BEARING', 'SHIELD', 'QUIVER'}) if 'words' in SCR else None
CTA = cta.Achievement(t0=cta.default_time(DUR / SPEED) * SPEED, lang='en', dur=F(0.5), y=330)
CTA.x = 1080 - CTA.card[0].size[0] - 36                                        # v4 (Codex): right-aligned, never slides over the 1 HP box
def frame_final(t):
    if t >= DUR: t = t - DUR
    sc = scene(t); img, cf = frame_low(t); arr = post.upscale(img, S)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); overlays(d, t); arr = np.asarray(im).astype(np.float32)
    for s in SHOTS:                                                             # every hit: a short shake
        if s['hit'] <= t < s['hit'] + 0.3 and sc != 'ribs': arr = fx.shake(arr, t, s['hit'], 0.25, 10 if s['at'] != 'pillar' else 7)
    if sc == 'fall' and t >= T_HIT_END: arr = fx.shake(arr, t, T_HIT_END, 0.12, 16); arr = fx.flash(arr, t, T_HIT_END, 0.08, (255, 240, 210), 0.25)
    if sc == 'step' and SHOTS[1]['hit'] - 0.2 <= t < SHOTS[1]['hit'] + 0.1: arr = fx.speed_lines(arr, t, 0.35, 0.5, 0.4)
    if sc == 'step': arr = fx.zoom_punch(arr, t, SHOTS[1]['hit'] - 0.12, 0.5, 0.12, 0.5, 0.33)
    if sc == 'open': arr = fx.zoom_punch(arr, t, wt('00', 'empty') - 0.05, 0.6, 0.14, 0.15, 0.40)   # v2 re-hook in the longer opening: the empty quiver
    if sc == 'fall' and T_YANK <= t < T_YANK + 0.1: arr = fx.flash(arr, t, T_YANK, 0.08, (255, 250, 230), 0.18)
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = sorted(set([round(a + (cut_end(n_) - a) * f, 2) for n_, a in CUTS for f in (0.1, 0.4, 0.7, 0.95)]))
    elif TEST == 'loop': ts = [0.0, round(DUR - 1 / FPS, 3), round(DUR - 0.3, 3)]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)) for x in ts]
    if os.environ.get('SZ') == 'full':
        for x, im in zip(ts, ims): im.save(f'test_sa_{x:.2f}.png')
    ims = [im.resize((tw_, th), Image.LANCZOS) for im in ims]
    per_ = int(os.environ.get('PER', '8')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / SPEED:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_sa.png')); print('test written', DUR, round(DUR / SPEED, 2), SEQS); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=cut_end(nm), action=nm) for nm, a in CUTS],
          texts=lambda: [('hud', s, 10) for s in TX['cov']])

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def build_audio(path):
    import soundfile as _sf
    s = Sound(DUR, loop=False, seed=83); sr = s.sr; n = s.n; t = s.t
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
    def knock(t0, f=420, v=0.2, seed=0):                                       # wood/bone knock: short resonant tone + a click of noise
        tt = s.T(0.12); r = np.random.default_rng(seed)
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 55) + 0.6 * np.sin(2 * np.pi * f * 2.7 * tt) * np.exp(-tt * 80)
        nn = r.normal(0, 1, len(tt)) * np.exp(-tt * 160) * 0.5; put(FX, (x + sfx.bandpass(nn, 1500, 6000)), t0, v)
    def twang(t0, v=0.2):
        tt = s.T(0.45); x = sum(a * np.sin(2 * np.pi * 98 * (k + 1) * tt * (1 + 0.02 * np.exp(-tt * 30))) for k, a in enumerate((1.0, 0.6, 0.4, 0.25)))
        put(FX, x * np.minimum(1, tt / 0.002) * np.exp(-tt * 9), t0, v)
    def crack(t0, v=0.25, seed=1):
        r = np.random.default_rng(seed); tt = s.T(0.09); nn = r.normal(0, 1, len(tt)) * np.exp(-tt * 70)
        put(FX, sfx.bandpass(nn, 900, 5000), t0, v); knock(t0 + 0.01, 700, v * 0.5, seed)
    # bed: wind + the river under the bridge (smooth noise, no sample gates)
    BED += s.filt(s.rng.normal(0, 1, n), lo=80, hi=600) * 0.012 * (0.75 + 0.25 * np.sin(2 * np.pi * t / DUR * 3))
    BED += s.filt(s.rng.normal(0, 1, n), lo=400, hi=2400) * 0.005
    # music: a dry drum pulse + low drone (tension), stops for the wordless beat, back under the last line
    def pulse(a, b, bpm=96, v=1.0):
        bt = 60 / bpm; x = a; k = 0; bass = [38, 38, 41, 38, 36, 36, 38, 43]
        while x < b:
            thud(x, 55, 0.08 * v, 0.25, buf=MUS)
            if k % 2 == 1: knock(x, 300, 0.015 * v, k)
            tone(x, bass[k % 8], bt * 0.9, 0.022 * v, dec=4, harm=(1.0, 0.5, 0.3), buf=MUS); x += bt; k += 1
    pulse(0.0, T_YANK - 0.1)
    tt = s.T(T_YANK - 0.1); put(MUS, (np.sin(2 * np.pi * 55 * tt) + 0.4 * np.sin(2 * np.pi * 82.4 * tt)) * np.minimum(1, tt / 0.5) * np.minimum(1, (T_YANK - 0.1 - tt) / 0.3), 0.0, 0.025)
    pulse(T0['06'] - 0.05, DUR + 0.5, bpm=96, v=0.6)
    # FX per shot
    for s_ in SHOTS:
        if s_['rel'] >= 0: twang(s_['rel'], 0.18)
        put(FX, sfx.whoosh(FLY + 0.05, 900, 3800, 2), max(0.0, s_['rel']), 0.16)
        if s_['at'] == 'pillar': knock(s_['hit'], 900, 0.28, 5); crack(s_['hit'] + 0.02, 0.12, 6)
        else: put(FX, sfx.impact(0.35, 170, 80, 3, 0.5), s_['hit'], 0.3); knock(s_['hit'], 260, 0.3, 7)
        if s_['id'] != 'S1':
            cy = cycle(s_); crack(cy['pull'][0] + 0.12, 0.22 if s_['id'] == 'S3' else 0.12, 9)
            knock(cy['straight'][1] - 0.03, 1300, 0.12, 10); knock(cy['straight'][1] + 0.03, 1600, 0.08, 11)     # "click-click": the rib snaps straight
    put(FX, sfx.whoosh(0.3, 500, 1800, 12), T_FAKE[0], 0.08)
    for k_ in range(5): knock(T_PAT[0] + 0.4 + k_ * 0.2, 520, 0.05, 20 + k_)                               # taps on an empty ribcage
    crack(T_YANK, 0.35, 30); knock(T_YANK + 0.04, 380, 0.2, 31)
    rr = np.random.default_rng(40)
    for k_ in range(14): knock(T_FALL[0] + 0.15 + 0.6 * rr.random(), 300 + 900 * rr.random(), 0.06 + 0.06 * rr.random(), 41 + k_)
    for k_ in range(5): knock(T_FALL[1] + 0.25 + 0.2 * k_ + 0.03 * k_ * k_, 340 + 60 * k_, 0.11 * 0.72 ** k_, 70 + k_)   # v3: the skull rolls to a stop
    tt = s.T(T0['06'] - T_FALL[1]); dd = len(tt) / sr                                                   # v3: low swell through the wordless beat (no dead air)
    put(MUS, (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 41.2 * tt)) * np.minimum(1, tt / 0.4) * np.minimum(1, (dd - tt) / 0.25), T_FALL[1], 0.035)
    # v4: the knight never idles - shuffle steps (boot scrape + plate clink), shield creak when he tips it, the pile's hand twitch + flick
    def scrape(t0, v=0.05, seed=0):
        tt = s.T(0.22); r = np.random.default_rng(seed); put(FX, sfx.bandpass(r.normal(0, 1, len(tt)), 250, 1800) * np.sin(np.pi * tt / 0.22) ** 2, t0, v)
    for i_, st_ in enumerate(STEPS):
        scrape(st_ + 0.02, 0.06, 100 + i_); thud(st_ + 0.24, 70, 0.05, 0.2); knock(st_ + 0.12, 2400, 0.025, 120 + i_)
        if i_ % 2 == 0: knock(st_ + 0.16, 3100, 0.018, 140 + i_)
    for h_ in HITS_SH[1:]: scrape(h_ + 0.01, 0.08, 160 + int(h_))                                            # boots skid back on each hit
    for a_, v_ in ((1.45, 0.03), (4.35, 0.03)): knock(a_ + 0.05, 2200, v_, 170 + int(a_)); scrape(a_, 0.025, 175 + int(a_))   # peeks
    tt = s.T(0.5); put(FX, sfx.bandpass(np.random.default_rng(180).normal(0, 1, len(tt)), 300, 900) * np.sin(np.pi * tt / 0.5) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt)), T_INSP[0], 0.05)   # wood creak
    for k_ in range(4): knock(T_FLICK - 0.9 + 0.09 * k_, 900 + 150 * k_, 0.05, 190 + k_)                   # the bony fingers twitch
    put(FX, sfx.whoosh(0.5, 400, 2000, 13), T_FLICK - 0.05, 0.14)
    tt = s.T(FLY_F); spin = 0.5 + 0.5 * np.sin(2 * np.pi * 9 * tt)                                         # the spinning femur
    put(FX, sfx.bandpass(np.random.default_rng(50).normal(0, 1, len(tt)), 600, 2500) * spin * np.minimum(1, tt / 0.1), T_FLICK, 0.03)
    put(FX, sfx.impact(0.3, 170, 80, 4, 0.6), T_HIT_END, 0.35); knock(T_HIT_END, 260, 0.35, 60); knock(T_HIT_END + 0.27, 600, 0.08, 61)
    if CTA.on: put(FX, cta.chime(sr), CTA.t0, 1.0)
    # voice
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        f_ = os.path.join(TTS_DIR, 'sa', f'{k_}.wav')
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
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'skeleton_archer.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'sa')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
