"""BINKS' SAKE - LUMI SINGS (30 Nov 2026, private fun video for Enes + Betul, NOT for posting). nightkit HD, 9:16, 37 s, 30 fps, no speed-up.
Song: 'binks sake/' (Enes's file), clip 31.0-68.0 s of the track (the first verse). Demucs (htdemucs_ft) split -> renders/binks_sake/
vocals_clip.wav + music_clip.wav; the vocal is converted to Betul's voice with Seed-VC (singing model, f0 kept, ref nightkit1/voice/betul_ref.wav)
-> renders/binks_sake/vc/*.wav. Lip-sync + beats come from renders/binks_sake/anim.json (vocal band envelope + spectral centroid at 30 fps,
librosa beats of the music, 112 BPM) - same timing as the converted vocal.
Scene: night, a ship's deck. Lumi (the heal fairy from levelup_fairy) sits on a barrel by the low bulwark, a sake bottle her size beside her,
a thimble cup in her right hand; behind her the sea, the moon and its glitter path, stars, the mast with a hanging lantern and its shrouds.
Constant camera on the ship; the ship rolls, so the sea / sky tilt (the world outside the ship is rotated about the lens axis).
  TEST=0,5,10 python examples/binks_lumi.py -> test_bl.png
  python tools/render_seq.py examples/binks_lumi.py --prefix bl --seqs s1,s2,s3 --project binks_sake
  python tools/render_seq.py examples/binks_lumi.py --prefix bl --project binks_sake --speed 1.0 --audio binks_lumi.wav --master ../renders/binks_sake/binks_sake_lumi.mp4"""
import os, sys, math, json, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera, refresh
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, face

W, H, S = 360, 640, 3; FPS = 30; PI = math.pi; V = np.array
OUT = os.path.join(ROOT, 'out'); os.makedirs(OUT, exist_ok=True)
SD = os.path.join(ROOT, '..', 'renders', 'binks_sake')
A = json.load(open(os.path.join(SD, 'anim.json')))
DUR = 37.0; N = int(round(DUR * FPS)); SEQS = [('s1', 0, 370), ('s2', 370, 740), ('s3', 740, N)]
sm = motion.smooth
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def hsh(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def lerp(a, b, u): return a + (b - a) * u
def lerp3(a, b, u): return tuple(a[i] + (b[i] - a[i]) * u for i in range(len(a)))
def mixc(a, b, u): return tuple(int(round(x + (y - x) * max(0.0, min(1.0, u)))) for x, y in zip(a, b))
def grip_pt(P, key, off=0.075, lift=0.03): return P['_' + key + 'wrist'] + P['_' + key + 'dir'] * off + P['_' + key + 'palm'] * lift

# ======================= audio-driven curves =======================
ENV = np.array(A['env']); CEN = np.array(A['cen']); BEATS = np.array(A['beats']); BP = 60.0 / A['tempo']
def _smooth(x, a_up=0.55, a_dn=0.35):
    y = np.zeros_like(x); v = 0.0
    for i, s_ in enumerate(x): v = v + (s_ - v) * (a_up if s_ > v else a_dn); y[i] = v
    return y
MO = np.clip((_smooth(ENV) - 0.12) / 0.75, 0, 1) ** 0.8                     # mouth opening 0..1
MW = np.clip((_smooth(CEN, 0.4, 0.4) - 1900) / 900, -1, 1)                   # bright vowel -> wide, dark -> round
def at_curve(c, t):
    i = t * FPS; i0 = int(max(0, min(len(c) - 1, math.floor(i)))); i1 = min(len(c) - 1, i0 + 1); u = i - math.floor(i)
    return float(c[i0] * (1 - u) + c[i1] * u)
def beat_pos(t):
    """continuous beat count (0 at the first beat; extrapolated outside)"""
    if t <= BEATS[0]: return (t - BEATS[0]) / BP
    if t >= BEATS[-1]: return len(BEATS) - 1 + (t - BEATS[-1]) / BP
    i = int(np.searchsorted(BEATS, t)) - 1; return i + (t - BEATS[i]) / (BEATS[i + 1] - BEATS[i])
V0 = 1.7; V1 = 36.0                                                            # the vocal: 32.7 -> 67.0 s of the track = 1.7 -> 36.0 here
TOASTS = [V0 + 8 * BP * j for j in range(1, 9) if V0 + 8 * BP * j < V1 - 1.0]    # every 2 bars: the cup goes up for a beat
END = V1 + 0.1                                                                 # after the last word: big toast, eyes closed, back to the start pose

# ======================= Lumi (copied from levelup_fairy: hd.human scaled 0.2 + four wings) =======================
LS = 0.2
# v2 (30 Nov night, Enes + Betul's photos): the fairy is now an ANIME BETUL - black hair pulled back, teal-dyed roots at the front parting,
# two long plaits over the shoulders, dark brown almond eyes, strong dark arched brows, full pink lips, warm skin, small silver hoops,
# a loose white blouse over black leggings. The face is the facerig performance face (big anime eyes, bold lashes, head x1.25).
LUMI = hd.spec(h=1.5, build=0.76, fem=1.0, skin=(230, 184, 152), hair=(30, 26, 32), hair_style='braids', hair_tint=(46, 156, 170), eye=(92, 52, 34),
               brow=(34, 26, 28), tunic=(246, 243, 236), tunic2=(222, 216, 206), sleeves='long', skirt=0.42, pants=(40, 38, 46), boots=(52, 44, 48),
               belt=(246, 243, 236), buckle=(246, 243, 236), lip=(226, 122, 132), collar=None, earrings=(214, 216, 226))
HEAD_SCALE = 1.25
WING = (196, 236, 255)
def lumi_canon(P, flap=0.0):
    Q = hd.human(LUMI, P); RW = P['_RW']; ch = P['_chest']
    for yy, sc_, ph in ((0.06, 1.0, 0.0), (-0.04, 0.62, 0.9)):
        for sd in (1, -1):
            a = flap * (1.0 if ph == 0.0 else -0.8) * sd
            def wp(x, y, z, sd=sd, a=a, sc_=sc_, yy=yy):
                x, y = x * sc_, y * sc_; xr = x * math.cos(a) - y * math.sin(a); yr = x * math.sin(a) + y * math.cos(a)
                return ch + RW @ V((sd * xr, yy + yr, z - 0.09))
            pts = [wp(0.02, 0.02, 0), wp(0.13, 0.17, -0.02), wp(0.29, 0.27, -0.05), wp(0.36, 0.12, -0.04), wp(0.22, -0.02, -0.02)]
            for side_ in (1, -1):
                q = hd.face(pts, mixc(WING, (255, 255, 255), 0.3), inside=ch + RW @ V((0, 0, -0.09 - 0.3 * side_)), closed=False)
                if q: Q.append(q)
    pel = P['_pel']; RP = P['_RP']
    Q += hd.ellip(pel + RP @ V((0.2, -0.02, -0.02)), RP, (0.06, 0.08, 0.05), 8, 4, (150, 100, 60))        # her satchel
    return [q for q in Q if q]
def to_world(Q, at, yaw=0.0, s=LS, pivot=V((0.0, 0.8, 0.0))):
    R = hd.Ry(yaw); out = []
    for q in Q:
        q2 = dict(q); q2['p'] = [tuple(V(at) + R @ ((V(p) - pivot) * s)) for p in q['p']]; refresh(q2); out.append(q2)
    return out

# ======================= the ship (metres, y up; camera looks toward -z) =======================
BAR = V((0.0, 0.0, 0.0)); BAR_H = 0.9; BAR_R = 0.26
SEAT_C = 0.5                                                   # Lumi's pelvis joint in her canonical frame (the backside ~0.12 lower)
AT = V((0.0, BAR_H - (SEAT_C - 0.12 - 0.8) * LS, BAR_R - 0.06))   # world point of her canonical (0, 0.8, 0)
def C2W(p): return AT + (V(p) - V((0.0, 0.8, 0.0))) * LS
def W2C(p): return tuple((V(p) - AT) / LS + V((0.0, 0.8, 0.0)))
BOT = V((-0.11, BAR_H, BAR_R - 0.12))                          # the sake bottle on the lid, at her left
CUP_R = 0.014
WOOD = (122, 78, 46); WOOD_D = (92, 58, 34); WOOD_L = (150, 100, 62); IRON = (70, 70, 78)
def barrel():
    R = np.eye(3); prof = [(BAR_R - 0.02, 0.0), (BAR_R + 0.03, BAR_H * 0.3), (BAR_R + 0.04, BAR_H * 0.5), (BAR_R + 0.03, BAR_H * 0.7), (BAR_R, BAR_H)]
    Q = hd.lathe(tuple(BAR), R, prof, 20, WOOD, colfn=lambda i, j: WOOD_D if j % 2 else WOOD, cap1=False)
    Q += hd.lathe(tuple(BAR + V((0.0, BAR_H - 0.004, 0.0))), R, [(BAR_R - 0.004, 0.0), (BAR_R - 0.004, 0.004)], 20, WOOD_L, cap0=False)
    for yy in (0.1, 0.32, 0.6, 0.83):
        r_ = np.interp(yy, [p[1] for p in prof], [p[0] for p in prof]) + 0.006
        Q += hd.lathe(tuple(BAR + V((0.0, yy, 0.0))), R, [(r_, 0.0), (r_, 0.035)], 20, IRON, cap0=False, cap1=False)
    return Q
def bottle():
    """tokkuri: white ceramic, blue band, a cork; as tall as Lumi sitting"""
    prof = [(0.035, 0.0), (0.05, 0.05), (0.052, 0.09), (0.04, 0.13), (0.016, 0.165), (0.014, 0.19), (0.02, 0.2)]
    Q = hd.lathe(tuple(BOT), np.eye(3), prof, 14, (236, 232, 220), colfn=lambda i, j: (70, 96, 160) if i == 2 else (236, 232, 220), cap1=False)
    Q += hd.lathe(tuple(BOT + V((0.0, 0.2, 0.0))), np.eye(3), [(0.013, 0.0), (0.011, 0.02)], 8, (170, 130, 80))
    return Q
def cup(c):
    return hd.lathe(tuple(c), np.eye(3), [(CUP_R * 0.5, 0.0), (CUP_R, CUP_R * 1.1)], 10, (250, 246, 236), cap1=False) + \
        hd.lathe(tuple(c + V((0.0, CUP_R * 0.9, 0.0))), np.eye(3), [(CUP_R * 0.92, 0.0), (CUP_R * 0.92, -0.001)], 10, (230, 220, 190), cap0=False)
def deck_rail():
    Q = []; z0 = -0.55
    for i in range(14):                                                        # deck planks
        x = -3.0 + i * 0.45; Q += hd.bx((x, -0.02, 0.4), np.eye(3), (0.22, 0.02, 2.2), WOOD if i % 2 else WOOD_D)
    for i in range(30):                                                        # bulwark planks + the cap rail
        x = -3.0 + i * 0.2; Q += hd.bx((x, 0.34, z0), np.eye(3), (0.098, 0.34, 0.03), WOOD_D if i % 3 else WOOD)
    Q += hd.bx((0.0, 0.71, z0 + 0.01), np.eye(3), (3.2, 0.035, 0.07), WOOD_L)
    for x in (-1.6, -0.7, 0.55, 1.5): Q += hd.bx((x, 0.4, z0 + 0.05), np.eye(3), (0.05, 0.36, 0.04), WOOD)   # stanchions
    # the mast (left, behind), a hook arm, ropes (shrouds) to the rail on the right
    M0 = V((-0.62, 0.0, -0.3)); Q += hd.limb(M0, M0 + V((0.0, 7.0, 0.0)), 0.11, 0.09, (110, 72, 44), n=12, m=1)
    for yy in (0.9, 2.2): Q += hd.lathe(tuple(M0 + V((0.0, yy, 0.0))), np.eye(3), [(0.118, 0.0), (0.118, 0.04)], 12, IRON, cap0=False, cap1=False)
    Q += hd.limb(M0 + V((0.08, 1.48, 0.0)), M0 + V((0.32, 1.48, 0.0)), 0.012, 0.012, IRON, n=5, m=1)
    for k_ in range(3):
        a_ = M0 + V((0.0, 5.2 + 0.4 * k_, 0.0)); b_ = V((1.2 + 0.35 * k_, 0.72, z0 + 0.02)); Q += hd.limb(a_, b_, 0.009, 0.009, (60, 48, 36), n=4, m=1)
    for k_ in range(6):                                                        # ratlines between them
        u = 0.55 + 0.06 * k_; a_ = M0 + V((0.0, 5.2, 0.0)) + (V((1.2, 0.72, z0 + 0.02)) - M0 - V((0.0, 5.2, 0.0))) * u
        b_ = M0 + V((0.0, 6.0, 0.0)) + (V((1.9, 0.72, z0 + 0.02)) - M0 - V((0.0, 6.0, 0.0))) * u; Q += hd.limb(a_, b_, 0.006, 0.006, (60, 48, 36), n=4, m=1)
    return Q
SHIP = deck_rail() + barrel() + bottle()
LANT0 = V((-0.62 + 0.3, 1.48, -0.3))
def lantern(t):
    sw = -0.6 * roll(t) + 0.04 * math.sin(t * 2.1)                            # swings against the roll
    Rl = hd.Rz(sw); top = LANT0; c = top + Rl @ V((0.0, -0.2, 0.0))
    Q = hd.limb(top, top + Rl @ V((0.0, -0.1, 0.0)), 0.004, 0.004, IRON, n=4, m=1)
    Q += hd.bx(tuple(c), Rl, (0.06, 0.085, 0.06), (255, 214, 120), emit=True)
    for sx in (1, -1):
        for sz in (1, -1): Q += hd.bx(tuple(c + Rl @ V((sx * 0.06, 0.0, sz * 0.06))), Rl, (0.008, 0.09, 0.008), (50, 40, 36))
    Q += hd.bx(tuple(c + Rl @ V((0.0, 0.095, 0.0))), Rl, (0.075, 0.012, 0.075), (50, 40, 36)); Q += hd.bx(tuple(c + Rl @ V((0.0, -0.095, 0.0))), Rl, (0.07, 0.01, 0.07), (50, 40, 36))
    return Q, c

# ======================= outside the ship: sea, moon, stars (tilted by the roll) =======================
def roll(t): return 0.04 * math.sin(2 * PI * t / 6.2) + 0.012 * math.sin(2 * PI * t / 2.9 + 1.0)
def heave(t): return 0.05 * math.sin(2 * PI * t / 6.2 + 1.3)
CAM = V((0.0, 1.01, 0.55)); TGT = V((0.0, 0.993, 0.19)); FOV = 34.0
SEA_Y = -1.6; MOON = V((4.2, 9.4, -48.0))
def outside_static():
    Q = hd.ellip(tuple(MOON), np.eye(3), (2.4, 2.4, 0.2), 16, 8, (250, 246, 226), keep=None)
    for c_, r_ in (((4.8, 9.9, -47.6), 0.45), ((3.6, 8.8, -47.6), 0.3), ((4.6, 8.4, -47.6), 0.22)):
        Q += hd.decal(c_, (0, 0, 1.0), (0, 1.0, 0), r_, r_, (226, 222, 204), lift=0.0)
    for i in range(140):                                                       # stars on a far dome
        az = -0.9 + 1.8 * hsh(i, 1); el = 0.02 + 0.75 * hsh(i, 2) ** 0.8; r_ = 90.0
        p = V((r_ * math.sin(az) * math.cos(el), SEA_Y + r_ * math.sin(el), -r_ * math.cos(az) * math.cos(el)))
        s_ = 0.12 + 0.2 * hsh(i, 3); Q += hd.bx(tuple(p), np.eye(3), (s_, s_, s_), (255, 250, 230) if hsh(i, 4) > 0.3 else (200, 220, 255), emit=True)
    return Q
OUTSIDE = None
def _sea_quads():
    Q = []
    for i in range(16):
        z0 = -0.6 - 2.0 * (1.45 ** i - 1); z1 = -0.6 - 2.0 * (1.45 ** (i + 1) - 1)
        f = hd.face([V((-400, SEA_Y, z0)), V((400, SEA_Y, z0)), V((400, SEA_Y, z1)), V((-400, SEA_Y, z1))], (26, 46, 82), closed=False)
        if f: Q.append(f)
    return Q
def waves(t):
    """moving pale wave crests + the moon's glitter path (flickers)"""
    Q = []
    for i in range(40):
        z = -3.0 - 60.0 * hsh(i, 5) ** 1.6; x = -30 + 60 * hsh(i, 6) + 0.6 * t; L_ = 0.6 + 2.5 * (-z / 60.0)
        f = hd.face([V((x, SEA_Y + 0.01, z)), V((x + L_, SEA_Y + 0.01, z)), V((x + L_, SEA_Y + 0.01, z - 0.15 - 0.02 * -z)), V((x, SEA_Y + 0.01, z - 0.15 - 0.02 * -z))], (60, 90, 130), closed=False)
        if f: Q.append(f)
    for i in range(70):                                                        # glitter: on the line camera -> under the moon
        u = 0.08 + 0.92 * hsh(i, 7); z = CAM[2] + (MOON[2] - CAM[2]) * u; x = CAM[0] + (MOON[0] - CAM[0]) * u + (hsh(i, 8) - 0.5) * (0.6 + 3.5 * u)
        on = math.sin(t * (3 + 4 * hsh(i, 9)) + 20 * hsh(i, 10)) > 0.2
        if not on: continue
        w_ = 0.08 + 0.35 * u
        f = hd.face([V((x - w_, SEA_Y + 0.02, z)), V((x + w_, SEA_Y + 0.02, z)), V((x + w_, SEA_Y + 0.02, z - 0.05 - 0.3 * u)), V((x - w_, SEA_Y + 0.02, z - 0.05 - 0.3 * u))], (220, 226, 236), emit=True, closed=False)
        if f: Q.append(f)
    return Q
def outside(t):
    """sea + moon + stars + waves, rotated about the lens axis by the roll (the camera rides the ship)"""
    global OUTSIDE
    if OUTSIDE is None: OUTSIDE = _sea_quads() + [q for q in outside_static() if q]
    a = -roll(t); dy = -heave(t); ax = CAM; Rr = hd.Rz(a); out = []
    for q in OUTSIDE + waves(t):
        q2 = dict(q); q2['p'] = [tuple(ax + Rr @ (V(p) - ax) + V((0.0, dy, 0.0))) for p in q['p']]; refresh(q2); out.append(q2)
    return out

# ======================= Lumi's performance =======================
def blink(t):
    for i in range(14):
        tb = 1.3 + 2.6 * i + 0.9 * hsh(i, 21)
        if 0 <= t - tb < 0.11: return True
    return False
def toast_u(t):
    """0..1: the cup goes up for one beat every two bars, and the big toast at the end"""
    u = 0.0
    for tt in TOASTS: u = max(u, sm(seg01(t, tt - 0.25, tt)) * (1 - sm(seg01(t, tt + BP, tt + BP + 0.3))))
    return u
def end_u(t): return sm(seg01(t, END, END + 0.45)) * (1 - sm(seg01(t, DUR - 0.55, DUR - 0.05)))    # back to the start pose for the loop
def lumi_pose(t):
    b = beat_pos(t); ph = PI * b                                                # two-beat sway
    mo = at_curve(MO, t) if V0 - 0.1 <= t <= V1 + 0.2 else 0.0; mw = at_curve(MW, t)
    eu = end_u(t); tu = toast_u(t); sing = min(1.0, seg01(t, V0 - 0.4, V0) * (1 - seg01(t, V1, V1 + 0.3)))
    P = dict(base=(0.0, 0.0, 0.0), yaw=0.0, head_scale=HEAD_SCALE)
    hip_h = 0.93 * LUMI['h'] / 1.78; P['crouch'] = hip_h - SEAT_C
    P['side'] = 0.1 * math.sin(ph) * (0.4 + 0.6 * sing); P['lean'] = 0.06 + 0.04 * mo - 0.1 * eu; P['twist'] = 0.05 * math.sin(ph * 0.5)
    P['head'] = (0.12 * math.sin(ph * 0.5 + 0.6), 0.08 + 0.1 * mo * sing + 0.28 * eu - 0.05 * tu, -0.16 * math.sin(ph + 0.4) * (0.4 + 0.6 * sing))
    k1 = math.sin(ph); k2 = math.sin(ph + PI)                                   # the dangling feet kick on the beat
    P['rf'] = (0.11, 0.06 + 0.06 * max(0.0, k1), 0.38 + 0.1 * max(0.0, k1)); P['lf'] = (-0.11, 0.06 + 0.06 * max(0.0, k2), 0.38 + 0.1 * max(0.0, k2))
    P['rkpole'] = (0.15, 0.3, 1.0); P['lkpole'] = (-0.15, 0.3, 1.0)
    # right hand: the cup on the knee -> up (toast) ; left hand: on the bottle's shoulder, pats the beat
    up = max(tu, eu)
    P['rh'] = lerp3((0.17, 0.62 + 0.02 * math.sin(ph * 2), 0.3), (0.2, 1.12 + 0.08 * eu, 0.42), up); P['rgrip'] = 0.7; P['rpalm'] = lerp3((0.0, 1.0, 0.0), (-0.7, 0.3, 0.2), up)
    bl = W2C(BOT + V((0.035, 0.12, 0.012)))
    P['lh'] = (bl[0] + 0.03, bl[1] + 0.03 * max(0.0, math.sin(ph * 2)), bl[2]); P['lgrip'] = 0.4; P['lpalm'] = (-1.0, -0.3, 0.0)
    # the face: dreamy half-lidded singing, eyes open on the loud notes, closed + big smile for the toasts; mouth from the vocal
    op = 1.0 - 0.12 * sing + 0.25 * max(0.0, mo - 0.55)
    E = face.expr('neutral', eye_size=1.8, bold=2.2, eyesR=op, eyesL=op, browR=0.12 + 0.35 * mo * sing, browL=0.12 + 0.35 * mo * sing,
                  smR=0.3 - 0.2 * mo, smL=0.3 - 0.2 * mo, cheekR=0.25, cheekL=0.25, look=(0.0, 0.05))
    if sing > 0.05 and mo > 0.02:
        E['open'] = 0.05 + 0.85 * mo; E['round'] = 0.75 * mo * max(0.0, -mw); E['wide'] = 0.55 * mo * max(0.0, mw); E['teeth'] = 0.6 * max(0.0, mo - 0.35)
        E['jaw'] = 0.3 * mo; E['press'] = 0.0
    cl = max(eu, tu if tu > 0.8 else 0.0)
    if cl > 0:
        for kk in ('eyesR', 'eyesL'): E[kk] = lerp(E[kk], 0.08, cl)
        for kk in ('smR', 'smL', 'cheekR', 'cheekL'): E[kk] = lerp(E[kk], 0.95, cl)
        for kk in ('squintR', 'squintL'): E[kk] = lerp(E[kk], 1.0, cl)
    if blink(t) and cl < 0.5: E['eyesR'] = E['eyesL'] = 0.05
    if t < V0 - 0.3 or t > END + 0.35: E['open'] = 0.0
    P['face'] = E; P['FX'] = ('blush',) if (cl > 0.5 or t < V0 - 0.3) else ()
    P['braid_sway'] = 0.5 * math.sin(ph + 0.8)
    return P
def lumi_world(t):
    P = lumi_pose(t); Q = lumi_canon(P, flap=0.22 * math.sin(t * 13) + 0.1)
    Qw = to_world(Q, AT)
    gp = grip_pt(P, 'r', 0.02, 0.025); cc = C2W(gp) - V((0.0, CUP_R * 0.45, 0.0))
    return Qw + cup(cc), P, cc

# ======================= frame =======================
def frame_low(t):
    cam = Camera.look(tuple(CAM), tuple(TGT))
    Ql, P, cc = lumi_world(t); Qn, lc = lantern(t)
    layers = [outside(t), SHIP, Qn, Ql]
    L = [(tuple(lc), (255, 196, 110), 1.15), ((MOON[0] * 0.2, 6.0, -10.0), (150, 170, 230), 1.3), ((0.6, 1.4, 1.2), (110, 120, 170), 0.45)]
    R = Renderer(W, H, fog=(16, 22, 44))
    img, vi, zb = zrender(R, cam, layers, L, fov=FOV, fog_start=25.0, fog_end=140.0, ambient=0.3, return_z=True)
    a = look.outline(np.asarray(img).astype(np.float32), zb)
    a = np.clip((a - 80) * 1.1 + 88, 0, 255); a = a * 0.86 + (a * np.array([0.88, 0.94, 1.14])) * 0.14
    return post.ps1(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), levels=6), vi, R, (P, lc, cc)
def _proj(R, vi, p):
    q = R.project(tuple(p), vi); return None if q is None else (q[0] * S, q[1] * S, q[2])
def glow(arr, R, vi, p, rad_m, col, k):
    q = _proj(R, vi, p)
    if q is None: return arr
    r = max(6.0, rad_m * vi[7] * S / max(0.2, q[2])); x0, x1 = int(max(0, q[0] - r)), int(min(W * S, q[0] + r)); y0, y1 = int(max(0, q[1] - r)), int(min(H * S, q[1] + r))
    if x1 <= x0 or y1 <= y0: return arr
    yy, xx = np.mgrid[y0:y1, x0:x1]; d = np.sqrt((xx - q[0]) ** 2 + (yy - q[1]) ** 2) / r
    m = np.clip(1 - d, 0, 1) ** 2.2 * k; arr[y0:y1, x0:x1] += m[..., None] * np.array(col, np.float32)
    return arr
def frame_final(t):
    t = t % DUR
    img, vi, R, (P, lc, cc) = frame_low(t); arr = post.upscale(img, S)
    a = -roll(t); mo_w = CAM + hd.Rz(a) @ (MOON - CAM) + V((0.0, -heave(t), 0.0))
    arr = glow(arr, R, vi, mo_w, 9.0, (190, 200, 230), 0.35)
    fl = 0.9 + 0.1 * math.sin(t * 17) * math.sin(t * 5.3)
    arr = glow(arr, R, vi, lc, 0.55, (255, 190, 100), 0.55 * fl)
    arr = glow(arr, R, vi, C2W(P['_head']) + V((0.0, 0.0, 0.0)), 0.12, (255, 244, 200), 0.18)          # her own soft fairy glow
    for i in range(8):                                                                                 # a few fireflies of light around her (fairy dust)
        u = (t * 0.25 + hsh(i, 31)) % 1.0; p = AT + V((0.25 * math.sin(i * 2.1 + t * 0.7), -0.1 + 0.35 * u, 0.12 * math.cos(i * 1.7 + t)))
        arr = glow(arr, R, vi, p, 0.012, (255, 236, 170), 0.8 * math.sin(PI * u))
    return arr

AUDIO_NAME = os.environ.get('AUDIO_NAME', 'binks_lumi.wav')
def vc_vocal():
    if os.environ.get('VOCAL'): return os.environ['VOCAL']                    # v2: pick a fixed variant (renders/binks_sake/fixed/<A|B|C>.wav)
    f = sorted(glob.glob(os.path.join(SD, 'vc', '*.wav')), key=os.path.getmtime)
    return f[-1] if f else None
def build_audio(path):
    import soundfile as sf
    from scipy.signal import resample_poly
    mu, sr = sf.read(os.path.join(SD, 'music_clip.wav')); mu = mu if mu.ndim == 2 else np.stack([mu, mu], 1)
    vf = vc_vocal() or os.path.join(SD, 'vocals_clip.wav'); print('vocal:', vf)
    vo, sv = sf.read(vf); vo = vo if vo.ndim == 1 else vo.mean(1)
    if sv != sr: vo = resample_poly(vo, sr, sv)
    n = len(mu); vo = np.pad(vo, (0, max(0, n - len(vo))))[:n]
    # a small room on the vocal (two short taps + a decaying tail), then a mild mix
    tail = np.zeros(int(0.6 * sr)); tail[::997] = 1; tail *= np.exp(-np.arange(len(tail)) / (0.18 * sr)); tail[0] = 0
    wet = np.convolve(vo, tail)[:n] * 0.12; vv = vo + wet
    rv = np.sqrt((vv ** 2).mean()); rm = np.sqrt((mu ** 2).mean()); vv = vv * (rm * 1.15 / max(rv, 1e-9))
    out = mu + vv[:, None]; fi = np.minimum(1.0, np.arange(n) / (0.02 * sr))[:, None]; fo = np.minimum(1.0, (n - np.arange(n)) / (0.6 * sr))[:, None]
    out = out * fi * fo; out = out / np.abs(out).max() * 0.89
    sf.write(path, out, sr); return path
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, AUDIO_NAME))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'bl')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.5, grain=1.4, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(np.clip(frame_final(f / FPS), 0, 255), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    ts = [float(x) for x in TEST.split(',')]; tw_ = int(os.environ.get('TW', '270')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)) for x in ts]
    if os.environ.get('SZ') == 'full':
        for x, im in zip(ts, ims): im.save(f'test_bl_{x:.2f}.png')
    ims = [im.resize((tw_, th), Image.LANCZOS) for im in ims]
    per = int(os.environ.get('PER', '8')); rows = (len(ims) + per - 1) // per; shp = Image.new('RGB', (min(per, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30)); dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per) * (tw_ + 2), (i // per) * (th + 18))); dd.text(((i % per) * (tw_ + 2) + 4, (i // per) * (th + 18) + th + 3), f'{x:.2f}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_bl.png')); print('test written'); sys.exit()
