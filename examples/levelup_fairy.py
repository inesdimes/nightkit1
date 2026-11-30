"""WHY DO YOU HEAL WHEN YOU LEVEL UP? (Insert Disc 2, 29 Nov 2026) ~34 s final (x1.2 after), nightkit HD, 9:16. CHAOTIC COMEDY.
Brief: briefs/levelup_fairy.md (v3). Every level-up heal is delivered BY HAND by Lumi, a palm-sized overworked fairy ("First come, first healed!").
The boss levelled up first, so his heal comes first; the knight's heal is overtime. The axe that falls in frame 1 sinks into the knight's shield
at stopwatch 0.00 and later carries the boss out of the gate. Voice: tools/tts/lf.py (N/K/B = Enes clone, L = Lumi = clone of Betul's takes, stopgap).
Reuses: dragon_taxes knight + helmet, red_glow shield (copied), boss_wanted boss (copied, axe instead of a sword), final_boss arena + torches.
New: Lumi (hd.human scaled 0.2 + four wings), the heal office on a cloud, the sky dive set, the axe, tickets, heal stars, banners / HUD.
Assets:  ASSET=lumi|office|axe|cast python examples/levelup_fairy.py -> test_lf_<asset>.png
Stills:  TEST=seq | TEST=1.0,2.0 (build s) | TESTF=... (final s) python examples/levelup_fairy.py -> test_lf.png
Render:  python tools/render_seq.py examples/levelup_fairy.py --prefix lf --seqs s1,s2,s3,s4,s5 / --master <out>"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from nightkit.engine import Renderer, Camera, refresh
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font
import dragon_taxes as dtx
import final_boss as FB

W, H, S = 270, 480, 4
PI = math.pi; V = np.array; FPS = 24
sm = motion.smooth
hsh, lerp, lerp3, mixc = dtx.hsh, dtx.lerp, dtx.lerp3, dtx.mixc
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def win(t, a, b, r=0.25): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def nz(v): v = V(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def F(x): return round(x * 1.2, 4)
def grip_pt(P, key, off=0.075, lift=0.03): return P['_' + key + 'wrist'] + P['_' + key + 'dir'] * off + P['_' + key + 'palm'] * lift
def angd(a, b, u): return a + ((b - a + PI) % (2 * PI) - PI) * u
SUB_LANG = os.environ.get('SUB_LANG', 'en'); TRL = SUB_LANG == 'tr'; JAL = SUB_LANG == 'ja'   # ja: Japanese version (30 Nov 2026, TrueType text)

# ======================= voice timing =======================
from nightkit.audio import Sound, duck_envelope
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tts'))
def _load_scr():
    f = os.path.join(TTS_DIR, 'lf', 'script.json')
    if os.path.exists(f): return json.load(open(f, encoding='utf-8'))
    import importlib.util as _iu                                         # no voice yet: planned lengths (asset work / stills)
    sp_ = _iu.spec_from_file_location('lf_tts', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'tts', 'lf.py'))
    m_ = _iu.module_from_spec(sp_); sp_.loader.exec_module(m_)
    dur = {}; sent = {}; spk = {}
    for k, s_, ss in m_.D:
        x = 0.0; sent[k] = []; spk[k] = s_
        for (tx, *_), pl in zip(ss, m_.PLAN[k]): sent[k].append([round(x, 3), round(x + pl, 3), tx.upper()]); x += pl + 0.25
        dur[k] = round(x - 0.25, 2)
    return dict(dur=dur, sent=sent, spk=spk)
SCR = _load_scr()
KEYS = ['%02d' % i for i in range(0, 11)]

# ======================= timeline (BUILD seconds; final = build / 1.2) =======================
T0 = {}
def tend(k): return T0[k] + SCR['dur'][k]
T0['00'] = 0.12                                    # N: the hook, frame 1: slow-mo axe + LEVEL UP!
S_KN = tend('00') + 0.12;  T0['01'] = S_KN + 0.1   # K: "Heal me!" (close-up, the axe shadow slides over his face)
S_OFF = tend('01') + 0.12; T0['02'] = S_OFF + 0.25 # L: the heal office, 300 bells
S_DIVE = tend('02') + 0.2; T0['03'] = S_DIVE + 0.12 # N: "Because every heal is delivered by hand." (she dives, stopwatch 1.00 s)
S_BIRD = tend('03') + 0.1; T0['04'] = S_BIRD + 0.08 # L: "First come, first healed! Out of my way, bird!" (bird, tower)
S_BUL = tend('04') + 0.15; T0['05'] = S_BUL + 0.1   # L: "Sorry! Ticket three hundred! Two tickets?" (bullet time, the two tickets blink IN ORDER)
S_WRONG = tend('05') + 0.15; T0['06'] = S_WRONG + 0.05   # L (hushed): "Oh. It's you." -> the star goes to the BOSS
S_BOSS = T0['06'] + SCR['sent']['06'][1][0] - 0.05        # the boss glows, swells, roars
T0['07'] = tend('06') + 0.2                                # B: "Ahh. Much better."
S_BEAT = tend('07') + 0.2                                  # WORDLESS BEAT: stopwatch 0.00, slow-mo ends, shield up, axe sinks in
T_ZERO = S_BEAT + 0.45; T_HIT = T_ZERO + 0.3
S_OVER = T_HIT + 0.85; T0['08'] = S_OVER + 0.1             # L: "Overtime! Overtime!" -> every star into the knight
T0['09'] = tend('08') + 0.2                                # K: "Is this... legal?"
T0['10'] = tend('09') + 0.15                               # L: "I just deliver!"
S_COMP = tend('10') + 0.2                                  # WORDLESS: both are full; the boss hangs on the stuck axe and gulps
S_YANK = S_COMP + 0.55                                     # the boss yanks the axe out of the shield; the knight lowers the shield and winds up
S_SWING = S_COMP + 1.3                                     # ONE big sword slash: the boss flies out of the gate
S_FLY = S_SWING + 0.5
S_END = S_SWING + 3.1                                      # BOSS DEFEATED, then back in the office: Lumi finally drinks her coffee -> loops to frame 1
DUR = round(S_END + 2.7, 3); N = int(round(DUR * FPS))
T_COVER = (0.0, F(1.8))
LINES = [(k, T0[k]) for k in KEYS]
def fr(x): return int(round(x * FPS))
CUTS = [('open', 0.0), ('knight', S_KN), ('office', S_OFF), ('dive', S_DIVE), ('bird', S_BIRD), ('bullet', S_BUL), ('wrong', S_WRONG), ('bossup', S_BOSS),
        ('beat', S_BEAT), ('hit', T_ZERO), ('over', S_OVER), ('comp', S_COMP), ('swing', S_SWING), ('fly', S_FLY), ('end', S_END)]
SEQS = [('s1', 0, fr(S_DIVE)), ('s2', fr(S_DIVE), fr(S_BUL)), ('s3', fr(S_BUL), fr(S_BEAT)), ('s4', fr(S_BEAT), fr(S_COMP)), ('s5', fr(S_COMP), N)]
def scene(t):
    nm = CUTS[0][0]
    for n_, a in CUTS:
        if t >= a: nm = n_
    return nm
def talking(t, key):
    if key not in T0: return 0.0
    for a, b, _ in SCR['sent'][key]:
        if T0[key] + a <= t < T0[key] + b: return 0.5 + 0.5 * math.sin((t - T0[key]) * 17.0)
    return 0.0
def sent_t(key, i): return T0[key] + SCR['sent'][key][min(i, len(SCR['sent'][key]) - 1)][0]
T_TICK_B = sent_t('05', 1) + 0.15                  # the boss's ticket blinks first ...
T_TICK_K = T_TICK_B + 0.45                          # ... the knight's right after
T_SPIN = sent_t('05', 2) + 0.1                    # Lumi sees which blinked first and spins to the boss
TB = sent_t('04', 1) + 0.2                        # the bird crosses her path on "Out of my way, bird!"
TT = S_BUL - 0.35                                  # then the castle tower spire
T_STAR = sent_t('06', 1) + 0.3                     # the star leaves her hand
T_FULL = T_STAR + 0.35                             # boss HP full
T_SWELL = (T_FULL, T_FULL + 0.7)
T_RAISE = T_ZERO - 0.25                            # the knight's shield comes up
T_FIRE = (S_OVER + 0.1, S_OVER + 1.5)              # every star into the knight
T_OVERFILL = T_FIRE[0] + 0.9
T_BOOM = T_OVERFILL + 0.45                         # the HP bar cracks and bursts, the knight shines
T_SW = (S_SWING, S_SWING + 0.42)                   # the shield swing
T_FLY = (S_SWING + 0.3, S_SWING + 1.8)            # the boss's flight out of the gate
def sw_time(t):
    """the stopwatch: counts DOWN smoothly 1.00 -> 0.00 (never frozen) and vanishes with the axe hit; None = hidden"""
    if t < S_DIVE or t > T_ZERO + 0.35: return None
    return max(0.0, 1.0 - seg01(t, S_DIVE, T_ZERO))

# ======================= cast =======================
KN = dtx.KNIGHT
SH_COL = (52, 70, 120); SH_RIM = (178, 186, 200); SUN = (228, 220, 192)
def sun_emblem(c, n, up, r, col=SUN):
    n = nz(n); Q = hd.poly_decal(tuple(c), tuple(n), tuple(up), [(0.38 * r * math.cos(a), 0.38 * r * math.sin(a)) for a in np.linspace(0, 2 * PI, 14)[:-1]], col, lift=0.0)
    for i in range(8):
        a = 2 * PI * i / 8; w = 0.085 * r; ca, sa = math.cos(a), math.sin(a)
        pts = [(0.48 * r * ca - w * sa, 0.48 * r * sa + w * ca), (r * ca, r * sa), (0.48 * r * ca + w * sa, 0.48 * r * sa - w * ca)]
        Q += hd.poly_decal(tuple(c), tuple(n), tuple(up), pts, col, lift=0.0)
    return Q
def shield(c, n, up, r=0.3):
    """round shield with the white sun (the same shield as red_glow): c = centre of the front face, n = front normal"""
    c = V(c, float); n = nz(n); up = nz(V(up, float) - n * float(V(up, float) @ n)); sd = np.cross(up, n)
    R = np.column_stack([sd, n, -up])
    Q = hd.lathe(tuple(c - n * 0.05), R, [(r * 0.98, 0.0), (r, 0.02), (r * 0.9, 0.05)], 20, SH_COL)
    Q += hd.lathe(tuple(c - n * 0.004), R, [(r * 1.02, 0.0), (r * 0.96, 0.012)], 20, SH_RIM, cap0=False, cap1=False)
    Q += hd.lathe(tuple(c - n * 0.004), R, [(r * 0.94, 0.0), (r * 0.94, 0.003)], 20, SH_COL, cap0=False)
    Q += hd.lathe(tuple(c - n * 0.06), R, [(r * 0.95, 0.0), (r * 0.6, -0.02)], 16, hd.shade(SH_COL, 0.7))
    Q += sun_emblem(c + n * 0.004, n, up, r * 0.62)
    return [q for q in Q if q]
def knight(P):
    Q = dtx.knight(P); st = P.get('_shield')
    if st is not None: Q += shield(*st)
    return Q
def knight_shield(P):
    wr = V(P['_rwrist']); el = V(P['_rel']); d = nz(wr - el); palm = V(P['_rpalm']); out_ = nz(-palm)
    return wr * 0.62 + el * 0.38 + out_ * 0.17, out_, d
BOSS_H = 2.3
BOSS = hd.spec(h=BOSS_H, build=1.22, skin=(132, 116, 138), hair=(120, 104, 126), hair_style='bald', eye=(232, 70, 54), brow=(34, 26, 36),
               lip=(84, 56, 76), tunic=(34, 28, 40), tunic2=(26, 22, 32), skirt=0.5, pants=(30, 26, 36), boots=(22, 18, 26),
               belt=(92, 28, 34), buckle=(214, 190, 120), gloves=(40, 32, 46), cloak=(78, 34, 74), cloak_len=1.12, collar=(120, 34, 40))
PLUM = (78, 34, 74); PLUM_D = (58, 24, 56); BLK = (30, 26, 36); PGOLD = (214, 190, 120); HORN = (186, 172, 150); HORN_D = (140, 128, 110)
def boss(P, glow=0.0):
    """HD final boss (the boss_wanted model): near-black armour, plum cloak, horned crown, spiked pauldrons. glow 0..1: the heal glow (emissive tint)"""
    Q = hd.human(BOSS, P); RW = P['_RW']; ch = P['_chest']; RH = P['_RH']; hc = P['_head']; k = BOSS_H / 1.78; bw = BOSS['build']
    for sd in (1, -1):
        c = ch + RW @ V((sd * 0.2 * bw, 0.07 * k, -0.01))
        Q += hd.ellip(c, RW @ hd.Rz(-sd * 0.3), (0.12 * bw, 0.085, 0.12), 10, 5, PLUM, v1=PI * 0.6, colfn=lambda i, j, cl: PLUM_D if i == 2 else PLUM)
        Q += hd.ellip(c + RW @ V((sd * 0.02, -0.02, 0)), RW @ hd.Rz(-sd * 0.3), (0.125 * bw, 0.03, 0.125), 10, 2, PGOLD, v0=PI * 0.5, v1=PI * 0.62)
        Q += hd.limb(c + RW @ V((sd * 0.04, 0.05, 0)), c + RW @ V((sd * 0.13, 0.2, -0.02)), 0.035, 0.004, HORN_D, n=6, m=1)
    Q += hd.ellip(ch + RW @ V((0, -0.03, 0.04)), RW, (0.19 * bw, 0.19, 0.11 * bw), 12, 6, BLK, keep=lambda c: c[2] > 0.0,
                  colfn=lambda i, j, cl: (52, 44, 58) if (j % 6 == 0) else BLK)
    Q += hd.decal(ch + RW @ V((0, 0.0, 0.11 * bw + 0.045)), RW @ V((0, 0, 1.0)), RW @ V((0, 1.0, 0)), 0.035, 0.05, (220, 40, 46), emit=True, lift=0.004)
    rx, ry, rz = 0.09 * k, 0.116 * k, 0.103 * k
    def L(x, y, z): return hc + RH @ V((x, y, z))
    Q += hd.limb(L(0, 0.062 * k, -0.006 * k), L(0, 0.082 * k, -0.01 * k), rz * 1.0, rz * 0.96, PGOLD, n=16, m=1, ref=RH @ V((0, 0, 1.0)), flat=0.9)
    for a in (-0.9, -0.45, 0.0, 0.45, 0.9):
        p = L(rx * 1.0 * math.sin(a), 0.082 * k, rz * 0.98 * math.cos(a)); Q += hd.limb(p, p + RH @ V((0, 0.035 * k, 0)), 0.012 * k, 0.002, PGOLD, n=4, m=1)
    for sd in (1, -1):
        pts = [L(sd * rx * 0.85, 0.06 * k, -0.01 * k), L(sd * rx * 1.35, 0.1 * k, -0.04 * k), L(sd * rx * 1.6, 0.17 * k, -0.08 * k), L(sd * rx * 1.5, 0.25 * k, -0.11 * k)]
        rr = [0.03 * k, 0.024 * k, 0.016 * k, 0.004]
        for i in range(3): Q += hd.limb(pts[i], pts[i + 1], rr[i], rr[i + 1], HORN if i % 2 == 0 else HORN_D, n=7, m=1)
    return [q for q in Q if q]
IRON = (34, 36, 48); IRON_D = (24, 26, 34); IRON_L = (74, 78, 96); WOOD = (104, 70, 44); TRIM = (214, 190, 120)
def axe(g, d, f, L_h=1.5):
    """the boss's axe: g = grip centre, d = handle direction (grip -> head), f = cutting direction (the edge faces f). Handle 1.15 m, a flat crescent blade."""
    d = nz(d); f = nz(V(f, float) - d * float(V(f, float) @ d)); s_ = np.cross(d, f); g = V(g, float); Q = []
    Q += hd.limb(g - d * 0.35, g + d * L_h, 0.06, 0.05, WOOD, n=8, m=2, ref=f)
    Q += hd.ellip(g - d * 0.37, np.column_stack([s_, d, f]), (0.04, 0.04, 0.04), 7, 4, TRIM)
    hc_ = g + d * (L_h + 0.02); R3 = np.column_stack([s_, d, f])
    Q += hd.ellip(hc_ + f * 0.1, R3, (0.04, 0.24, 0.36), 10, 6, IRON, colfn=lambda i, j, cl: IRON_L if (j >= 5) else IRON)          # the blade
    Q += hd.bx(hc_ - f * 0.08, R3, (0.06, 0.14, 0.1), IRON_D)                                                                      # the eye
    Q += hd.limb(hc_ - f * 0.14, hc_ - f * 0.5, 0.05, 0.01, IRON_D, n=6, m=1)                                                     # the back spike
    return [q for q in Q if q]

# ----------------------- Lumi: a palm-sized heal fairy (hd.human scaled 0.2) -----------------------
LS = 0.2
LUMI = hd.spec(h=1.5, build=0.78, fem=1.0, skin=(240, 208, 184), hair=(236, 178, 96), hair_style='bun', eye=(80, 120, 160), brow=(150, 100, 60),
               tunic=(120, 214, 200), tunic2=(88, 176, 168), sleeves='long', skirt=0.5, pants=(88, 176, 168), boots=(236, 226, 190), belt=(222, 184, 92),
               buckle=(250, 230, 120), lip=(214, 120, 120), collar=(250, 244, 226))
WING = (196, 236, 255)
def lumi_canon(P, flap=0.0, glow=1.0):
    """Lumi at canonical scale (base at the origin, facing +z): human + 4 wings + satchel + ticket stub + dark circles under the eyes"""
    Q = hd.human(LUMI, P); RW = P['_RW']; ch = P['_chest']; k = LUMI['h'] / 1.78
    for yy, sc_, ph in ((0.06, 1.0, 0.0), (-0.04, 0.62, 0.9)):
        for sd in (1, -1):
            a = flap * (1.0 if ph == 0.0 else -0.8) * sd
            def wp(x, y, z, sd=sd, a=a, sc_=sc_, yy=yy):
                x, y = x * sc_, y * sc_; xr = x * math.cos(a) - y * math.sin(a); yr = x * math.sin(a) + y * math.cos(a)
                return ch + RW @ V((sd * xr, yy + yr, z - 0.09))
            pts = [wp(0.02, 0.02, 0), wp(0.13, 0.17, -0.02), wp(0.29, 0.27, -0.05), wp(0.36, 0.12, -0.04), wp(0.22, -0.02, -0.02)]
            col = mixc(WING, (255, 255, 255), 0.3 * glow)
            for side_ in (1, -1):
                q = hd.face(pts, col, inside=ch + RW @ V((0, 0, -0.09 - 0.3 * side_)), closed=False)
                if q: Q.append(q)
    pel = P['_pel']; RP = P['_RP']
    Q += hd.ellip(pel + RP @ V((0.2, -0.02, -0.02)), RP, (0.06, 0.08, 0.05), 8, 4, (150, 100, 60))                    # the satchel of heal stars
    Q += hd.ellip(pel + RP @ V((0.22, 0.05, -0.02)), RP, (0.03, 0.03, 0.03), 6, 3, (255, 224, 90), v1=PI)
    gr = grip_pt(P, 'l', 0.0, 0.0) if '_lwrist' in P else None
    if gr is not None: Q += hd.bx(P['_lwrist'] + P['_ldir'] * -0.06 + P['_lpalm'] * 0.03, RW, (0.025, 0.04, 0.003), (250, 250, 240))   # the ticket stub on her wrist
    hc = P['_head']; RH = P['_RH']
    for sd in (1, -1):                                                                                                   # tired eyes: dark circles
        c_ = hc + RH @ V((sd * 0.034 * k, -0.002 * k, 0.108 * k))
        Q += hd.decal(tuple(c_), tuple(RH @ V((0, 0, 1.0))), tuple(RH @ V((0, 1.0, 0))), 0.02 * k, 0.007 * k, (112, 84, 120), lift=0.002)
    return [q for q in Q if q]
def to_world(Q, at, yaw=0.0, pitch=0.0, roll=0.0, s=LS, pivot=V((0.0, 0.8, 0.0))):
    R = hd.Ry(yaw) @ hd.Rx(pitch) @ hd.Rz(roll); out = []
    for q in Q:
        q2 = dict(q); q2['p'] = [tuple(V(at) + R @ ((V(p) - pivot) * s)) for p in q['p']]; refresh(q2); out.append(q2)
    return out
def lumi_layers(P, at, yaw=0.0, pitch=0.0, roll=0.0, flap=0.0, glow=1.0, s=LS):
    return to_world(lumi_canon(P, flap, glow), at, yaw, pitch, roll, s)
def lumi_p(**kw):
    P = dict(base=(0.0, 0.0, 0.0), yaw=0.0, eyes='open', mouth='neutral', brow=0.0, head=(0.0, 0.0, 0.0))
    P.update(kw); return P

# ======================= layout =======================
B0 = V((0.45, 0.0, 9.0)); H0 = V((-0.5, 0.0, 7.6))                              # the same stage as red_glow: both cheated 3/4 toward the lens
BYAW0 = math.atan2(-0.6, -1.0); HYAW0 = math.atan2(1.0, -0.35)
SW_DIR = nz(V(H0) - V(B0)); SW_DIR[1] = 0; SW_DIR = nz(SW_DIR)                  # boss -> knight on the floor plane
GRIP0 = V(B0) + V((0.0, 1.95, 0.0)) + SW_DIR * 0.45                              # the boss's two-hand grip (shoulder height, in front)
TH_UP = math.radians(45); TH_FROZEN = math.radians(108); TH_HIT = math.radians(118)
def axe_theta(t):
    """the axe's angle from straight up: slow-mo fall in frame 1, FROZEN from the bullet time on, then the real hit at stopwatch 0.00"""
    if t >= S_YANK: return lerp(TH_HIT, TH_UP + 0.6, sm(seg01(t, S_YANK, S_YANK + 0.45)))
    if t < S_BUL: return TH_UP + (TH_FROZEN - TH_UP) * (1 - (1 - t / S_BUL) ** 2)
    if t < T_ZERO: return TH_FROZEN + 0.004 * math.sin(t * 9)
    return TH_FROZEN + (TH_HIT - TH_FROZEN) * sm(seg01(t, T_ZERO, T_HIT))
def axe_frame(th, base=None):
    """(grip, d, f): the axe in the swing plane (up and SW_DIR)"""
    up = V((0, 1.0, 0)); d = up * math.cos(th) + SW_DIR * math.sin(th); f = SW_DIR * math.cos(th) - up * math.sin(th)
    g = (V(B0) if base is None else V(base)) + V((0.0, 2.2, 0.0)) + SW_DIR * 0.7
    return g, d, f
def ang_to(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])
def loop_t(t): return 0.0 if scene(t) == 'loop' else t

# ======================= the heroes =======================
def kneel(base, yaw, t):
    P = dict(base=tuple(base), yaw=yaw, eyes='open', mouth='neutral', brow=-0.2, lean=0.12, crouch=0.5, cape_sway=0.15 * math.sin(t * 1.3), head=(0.0, 0.25, 0.0))
    P['rh'] = (0.06, 1.0, 0.4); P['rpalm'] = (0.0, 0.0, -1.0); P['rgrip'] = 0.85; P['lh'] = (-0.3, 0.8, 0.3); P['lgrip'] = 0.9; P['lpalm'] = (1.0, 0.0, 0.0)
    P['rf'] = (0.14, 0.075, -0.3); P['lf'] = (-0.13, 0.075, 0.25); P['_blade'] = (-0.55, -0.8, 0.35)
    return P
def swing_u(t): return sm(seg01(t, *T_SW))
def strike(P, t):
    """after the yank: the shield comes down, he stands, winds up and slashes ONCE through the boss (contact at ~S_SWING + 0.28), then follows through"""
    yank = sm(seg01(t, S_YANK, S_YANK + 0.3)); st = sm(seg01(t, S_YANK + 0.2, S_SWING)); lunge = sm(seg01(t, S_SWING, S_SWING + 0.3)); u2 = sm(seg01(t, S_SWING + 0.1, S_SWING + 0.45))
    P['crouch'] = lerp(0.5, 0.12, st); P['lean'] = lerp(0.12, 0.22, st); P['yaw'] = angd(HYAW0, ang_to(H0, V(B0)), st)
    base = V(H0) + nz(V(B0) - V(H0)) * 0.8 * lunge; P['base'] = tuple(base)
    P['rf'] = (0.14, 0.075, lerp(-0.3, -0.1, st)); P['lf'] = (-0.13, 0.075, lerp(0.25, 0.2, st))
    sc_pt = V(H0) + V((0, 1.5, 0)); low = base + V((0, 0.95, 0)) + SW_DIR * 0.15
    P.pop('rh', None); P['rh_w'] = tuple(lerp3(tuple(sc_pt), tuple(low), yank)); P['rpalm'] = tuple(SW_DIR * 0.8 + V((0, -0.3, 0))); P['rpalm_local'] = False
    lh0 = lerp3((-0.3, 0.8, 0.3), (0.3, 1.35, -0.1), st); bl0 = lerp3((-0.55, -0.8, 0.35), (0.9, 0.5, -0.3), st)
    if u2 <= 0.0: P['lh'] = tuple(lh0); P['_blade'] = tuple(bl0)
    elif u2 < 0.5: P['lh'] = tuple(lerp3((0.3, 1.35, -0.1), (0.0, 1.15, 0.65), u2 * 2)); P['_blade'] = tuple(lerp3((0.9, 0.5, -0.3), (0.0, 0.1, 1.0), u2 * 2))
    else: P['lh'] = tuple(lerp3((0.0, 1.15, 0.65), (-0.5, 1.1, 0.35), (u2 - 0.5) * 2)); P['_blade'] = tuple(lerp3((0.0, 0.1, 1.0), (-0.9, 0.1, 0.3), (u2 - 0.5) * 2))
    P['eyes'] = 'wide'; P['brow'] = 0.7; P['mouth'] = 'open' if u2 > 0.3 else 'grit'; P['head'] = (0.0, 0.1, 0.0); P['look'] = (0.0, 0.2)
    return P
def hero_pose(t):
    sc = scene(t); tt = loop_t(t); P = kneel(H0, HYAW0, tt)
    if sc in ('open', 'loop'):                                                 # frame 1: kneels, eyes UP at the axe, braced
        P['head'] = (0.0, 0.55, 0.0); P['look'] = (0.0, 0.7); P['eyes'] = 'wide'; P['brow'] = 0.7; P['mouth'] = 'grit'
        return P
    if sc == 'knight':
        P['head'] = (0.0, 0.5, 0.0); P['look'] = (0.0, 0.7); P['eyes'] = 'wide'; P['brow'] = 0.8; P['mouth'] = 'open' if talking(t, '01') > 0.4 else 'grit'
        if t > T0['01'] + 0.5: P['head'] = (0.0, 0.3, 0.0); P['look'] = (0.2, 0.6)                    # ... then to the sky: where is the fairy
        return P
    if sc in ('bullet', 'wrong', 'bossup'):                                    # frozen, tiny tremble; the eyes follow the fairy then the boss
        P['eyes'] = 'wide'; P['brow'] = 0.6; P['head'] = (0.2, 0.35, 0.0); P['look'] = (0.3, 0.4)
        P['rh'] = (0.06 + 0.004 * math.sin(t * 29), 1.0, 0.4)
        if sc == 'bossup': P['head'] = (0.0, 0.5, 0.0); P['look'] = (-0.3, 0.7); P['mouth'] = 'grit'
        return P
    if sc in ('beat', 'hit', 'over', 'comp'):
        sh = sm(seg01(t, T_RAISE, T_ZERO + 0.05))                              # the shield rises over his head, the sun faces the boss
        P['head'] = (0.0, 0.55 * (1 - 0.4 * sh), 0.0); P['look'] = (0.0, 0.7); P['eyes'] = 'wide'; P['brow'] = 0.7; P['mouth'] = 'grit'
        if sc == 'beat' and t < T_RAISE: P['head'] = (0.2, 0.3, 0.0); P['look'] = lerp3((-0.4, 0.6, 0.0), (0.4, 0.2, 0.0), seg01(t, S_BEAT, T_RAISE))[:2]
        g, d, f = axe_frame(TH_HIT); sc_pt = V(H0) + V((0, 1.5, 0)) + SW_DIR * -0.0
        rh_w = lerp3(tuple(V(H0) + V((0.05, 1.0, 0.0))), tuple(sc_pt), sh)
        P.pop('rh', None); P['rh_w'] = tuple(rh_w); P['rpalm'] = tuple(SW_DIR * 0.8 + V((0, -0.3, 0))); P['rpalm_local'] = False
        if sc in ('over', 'comp'):
            P['mouth'] = 'open' if talking(t, '09') > 0.4 else 'o'; P['eyes'] = 'open'; P['brow'] = 0.3
            if sc == 'comp': P['mouth'] = 'grit'; P['brow'] = 0.0; P['head'] = (0.0, 0.1, 0.0); P['look'] = (0.0, 0.3); P = strike(P, t) if t >= S_YANK else P
        return P
    if sc in ('swing', 'fly'):
        P = strike(P, t); return P
    return P
    return P
def hero_sword(P):
    g = grip_pt(P, 'l', 0.06, 0.0); d = hd.Ry(P['yaw']) @ V(P.get('_blade', (0.05, 0.55, 1.0)))
    return hd.sword(tuple(g), tuple(nz(d)), P['_lpalm'], length=0.85)
def hero_state(t):
    """the knight's HP bar: (fraction 0..1.0+, overfill flag)"""
    if t < T_FIRE[0]: return 0.04
    return min(1.0, 0.04 + 0.96 * sm(seg01(t, T_FIRE[0], T_OVERFILL)))
HEAD_REL = axe_frame(TH_HIT, V((0.0, 0.0, 0.0)))[0] + axe_frame(TH_HIT, V((0.0, 0.0, 0.0)))[1] * 1.52          # the axe head's centre relative to the boss's base
_SHC = {}
def shield_c(t):
    """the knight's shield centre at t (cached)"""
    k = round(t, 3)
    if k not in _SHC:
        if len(_SHC) > 60: _SHC.clear()
        P = smooth_pose(hero_pose, t); hd.human(KN, P); _SHC[k] = V(knight_shield(P)[0])
    return _SHC[k]
def boss_att_base(t): return shield_c(t) - HEAD_REL                                                     # the base that puts the axe head INTO the shield
GATE_P = V((0.0, 0.0, -7.0))
def boss_base(t):
    base = V(B0)
    if t < T_HIT - 0.12: return base
    if t < S_YANK:
        u = sm(seg01(t, T_HIT - 0.12, T_HIT + 0.1)); ab = boss_att_base(t)
        return base + (ab - base) * u + V((0.0, (0.16 + 0.05 * math.sin(t * 5.0)) * u, 0.0))                 # dangling from the stuck axe, toes off the floor
    if t < T_FLY[0]:
        ab = boss_att_base(S_YANK) + V((0.0, 0.16, 0.0)); u = sm(seg01(t, S_YANK, S_YANK + 0.45))
        return ab + (base - ab) * u + V((0.0, 0.0, 0.0)) + nz(V(B0) - V(H0)) * 0.12 * math.sin(PI * u)         # he yanks the axe free and staggers back to his own spot
    u = seg01(t, *T_FLY)
    return base + (GATE_P - base) * u + V((0.9 * math.sin(PI * u), 3.0 * math.sin(PI * min(1.0, u * 1.05)), 0.0))   # flung: over the knight's head (a side arc) and out of the gate
def boss_pose(t):
    sc = scene(t); P = dict(base=tuple(B0), yaw=BYAW0, eyes='open', mouth='grit', brow=-0.5, lean=0.1, head=(0.0, 0.0, 0.0), crouch=0.0)
    P['rf'] = (0.2, 0.075, -0.05); P['lf'] = (-0.2, 0.075, 0.1)
    th = axe_theta(t) if sc != 'loop' else TH_UP + 0.03
    base = boss_base(t); P['base'] = tuple(base)
    P['lean'] = 0.1 + 0.25 * (min(th, TH_HIT) - TH_UP) / (TH_HIT - TH_UP)
    if sc == 'fly': P['pitch'] = -0.9 * seg01(t, *T_FLY); P['lean'] = 0.0
    g, d, f = axe_frame(th, base)
    P['lh_w'] = tuple(g - d * 0.1); P['rh_w'] = tuple(g + d * 0.22); P['lpalm'] = tuple(f); P['rpalm'] = tuple(f); P['lpalm_local'] = False; P['rpalm_local'] = False
    P['lgrip'] = 1.0; P['rgrip'] = 1.0; P['axe'] = (g, d, f)
    if sc in ('bullet',): P['eyes'] = 'open'; P['mouth'] = 'grit'; P['brow'] = -0.7
    if sc in ('wrong',): P['eyes'] = 'open'; P['mouth'] = 'grit'
    if sc in ('bossup', 'beat', 'hit', 'over'):
        P['mouth'] = 'open' if (sc == 'bossup' and t < T_FULL + 0.9) or talking(t, '07') > 0.4 else 'grit'; P['eyes'] = 'wide' if sc == 'bossup' else 'open'; P['brow'] = -0.8
    if sc in ('comp',): P['mouth'] = 'o' if (int(t * 4) % 2 == 0 and t < S_YANK) else 'grit'; P['eyes'] = 'wide'; P['brow'] = 0.8
    if sc in ('swing', 'fly'): P['mouth'] = 'open'; P['eyes'] = 'wide'; P['brow'] = 0.8
    return P
def smooth_pose(fn, t, span=0.06):
    P0 = fn(t)
    if P0 is None: return None
    sc = scene(t); S_ = []
    for dt, w in ((-span, 1), (-span / 2, 2), (0.0, 3), (span / 2, 2), (span, 1)):
        ts = t + dt
        if ts < 0 or ts >= DUR or scene(ts) != sc: continue
        P = P0 if dt == 0 else fn(ts)
        if P is not None: S_.append((P, w))
    out = dict(P0)
    for k, v in P0.items():
        if k.startswith('_') or isinstance(v, (str, bool)) or v is None or k == 'axe': continue
        vals = [(P.get(k), w) for P, w in S_]
        if any(x is None or type(x) != type(v) for x, _ in vals): continue
        wt = sum(w for _, w in vals)
        if isinstance(v, (int, float)): out[k] = sum(float(x) * w for x, w in vals) / wt
        elif isinstance(v, (tuple, list)) and all(len(x) == len(v) for x, _ in vals):
            out[k] = tuple(sum(float(x[i]) * w for x, w in vals) / wt for i in range(len(v)))
    return out

# ======================= Lumi's life =======================
OFF_C = V((0.0, 0.0, 0.0))                                                      # the heal office is built around the origin at Lumi scale (metres)
def lumi_flight(t):
    """the arena part of her path (world): the dive ends in the arena at the bullet time; (pos, yaw, pitch, roll)"""
    hov = V(H0) + V((0.45, 1.55, -0.55))
    if t < S_BUL: return hov, 0.0, 0.0, 0.0
    if t < T_SPIN - 0.4: return hov + V((0.0, 0.03 * math.sin(t * 3.0), 0.0)), ang_to(hov, V(B0) + V((0, 1.2, 0))) - 0.5, 0.0, 0.0
    return hov, 0.0, 0.0, 0.0
def lumi_arena_state(t):
    """returns (pos, yaw, pitch, roll, star_pos or None) for the arena scenes"""
    hov = V(H0) + V((0.35, 1.55, 0.0)); kn_t = V(H0) + V((0.0, 1.0, 0.0)); bs_t = V(B0) + V((0.0, 1.2, 0.0)) + SW_DIR * 0.3
    pos = hov + V((0.0, 0.025 * math.sin(t * 3.1), 0.0)); yaw = ang_to(pos, kn_t); roll = 0.0
    if t < T_TICK_B: yaw = ang_to(pos, kn_t) + 0.0
    if T_TICK_B <= t < T_SPIN: yaw = ang_to(pos, kn_t)                                             # she swings toward the knight ...
    if t >= T_SPIN:
        u = sm(seg01(t, T_SPIN, T_SPIN + 0.35)); yaw = angd(ang_to(pos, kn_t), ang_to(pos, bs_t), u); roll = 6.0 * math.sin(PI * u)         # ... then spins hard in the air to the boss
    if t >= S_OVER - 0.3:
        pos = V(H0) + V((0.55, 1.5, -0.35)) + V((0.0, 0.05 * math.sin(t * 7.0), 0.0)); yaw = ang_to(pos, kn_t)
    if t >= S_COMP: pos = V(H0) + V((0.6, 1.75, -0.4)) + V((0.0, 0.04 * math.sin(t * 6.0), 0.0)); yaw = ang_to(pos, V(B0))
    return pos, yaw, 0.0, roll
STAR_HEAL = None
def heal_stars(t):
    """3D stars: one to the boss (T_STAR), then a stream to the knight (T_FIRE). Returns [(pos, size, col)]"""
    out = []; pos, yaw, _, _ = lumi_arena_state(t); hand = pos + V((0.0, -0.02, 0.0)) + hd.Ry(yaw) @ V((0.05, 0.0, 0.05))
    if T_STAR <= t < T_FULL + 0.05:
        u = seg01(t, T_STAR, T_FULL); tgt = V(B0) + V((0.0, 1.35, 0.0)) + SW_DIR * 0.3
        out.append((lerp3(tuple(hand), tuple(tgt), sm(u)), 0.07, (255, 230, 110)))
    if T_FIRE[0] <= t < T_FIRE[1] + 0.4:
        for i in range(14):
            t0 = T_FIRE[0] + i * 0.065; u = seg01(t, t0, t0 + 0.38)
            if 0 < u < 1: out.append((lerp3(tuple(hand), tuple(V(H0) + V((0.0, 1.0, 0.0))), sm(u)) + V((0, 0.2 * math.sin(PI * u), 0)), 0.06, (255, 236, 130)))
    return out
def star_quad(p, r, col, ang=0.0):
    Q = []
    for k_ in range(4):
        a = ang + PI / 2 * k_; q = hd.face([tuple(V(p) + V((r * math.cos(a), r * math.sin(a), 0))), tuple(V(p) + V((r * 0.3 * math.cos(a + PI / 4), r * 0.3 * math.sin(a + PI / 4), 0))), tuple(V(p))], col, emit=True)
        if q: Q.append(q)
        q = hd.face([tuple(V(p) + V((r * math.cos(a), r * math.sin(a), 0))), tuple(V(p)), tuple(V(p) + V((r * 0.3 * math.cos(a - PI / 4), r * 0.3 * math.sin(a - PI / 4), 0)))], col, emit=True)
        if q: Q.append(q)
    return Q
def lumi_pose_arena(t):
    sc = scene(t); P = lumi_p(brow=-0.3)
    P['lh'] = (-0.12, 1.0, 0.3); P['rh'] = (0.12, 1.0, 0.3); P['lgrip'] = 0.6; P['rgrip'] = 0.6
    if sc in ('bullet',): P['eyes'] = 'wide'; P['mouth'] = 'open' if talking(t, '05') > 0.4 else 'neutral'; P['brow'] = 0.2
    if sc in ('wrong', 'bossup'):
        P['eyes'] = 'half'; P['brow'] = -0.4; P['mouth'] = 'open' if talking(t, '06') > 0.4 else 'neutral'; P['rh'] = (0.12, 1.0, lerp(0.3, 0.5, seg01(t, T_STAR - 0.3, T_STAR)))
    if sc in ('beat', 'hit'): P['eyes'] = 'wide'; P['brow'] = 0.6; P['mouth'] = 'o'
    if sc in ('over', 'comp'):
        P['eyes'] = 'wide'; P['brow'] = 0.8; P['mouth'] = 'open' if (talking(t, '08') > 0.4 or talking(t, '10') > 0.4) else 'o'
        a = math.sin(t * 22.0); P['rh'] = (0.14 + 0.1 * a, 1.1 + 0.15 * a, 0.35); P['lh'] = (-0.14 - 0.1 * a, 1.1 - 0.15 * a, 0.35)
    if sc in ('swing', 'fly'): P['eyes'] = 'wide'; P['mouth'] = 'o'
    return P

# ======================= the heal office (Lumi scale, metres) =======================
CLOUD = (226, 233, 247); CLOUD_D = (188, 202, 230); DESK = (126, 86, 54); DESK_D = (96, 64, 40); BELL = (244, 200, 72); BELL_D = (190, 146, 40)
def cloud_blobs(c, rx, ry, rz, n=7, seed=1, col=CLOUD):
    """one flat puff (overlapping ellipsoids made black outline noise)"""
    return hd.ellip(c, np.eye(3), (rx, ry * 1.6, rz), 14, 6, col, colfn=lambda i_, j, cl: CLOUD_D if j >= 4 else cl)
def bell(c, sway=0.0, col=BELL):
    c = V(c, float); R = hd.Rz(sway)
    return hd.lathe(tuple(c), R, [(0.036, 0.0), (0.033, 0.024), (0.024, 0.052), (0.012, 0.072), (0.006, 0.08)], 8, col, cap0=False) + hd.ellip(c + R @ V((0, -0.006, 0)), np.eye(3), (0.01, 0.01, 0.01), 5, 3, BELL_D)
def office_static():
    Q = []
    Q += hd.ellip((0, -0.32, 0.3), np.eye(3), (2.3, 0.3, 2.0), 18, 6, CLOUD, colfn=lambda i_, j, cl: CLOUD_D if j >= 4 else CLOUD)                   # the cloud floor
    for i, (x, z, r) in enumerate(((-1.9, 0.9, 0.55), (1.8, 0.6, 0.6), (-1.5, -0.3, 0.45), (1.6, -0.5, 0.5), (0.2, 1.5, 0.7))):
        Q += hd.ellip((x, -0.05, z), np.eye(3), (r, r * 0.55, r), 10, 5, CLOUD, colfn=lambda i_, j, cl: CLOUD_D if j >= 4 else CLOUD)
    DY = 0.19
    Q += hd.bx((0, DY, 0.04), np.eye(3), (0.34, 0.012, 0.17), DESK) + hd.bx((0, DY - 0.014, 0.04), np.eye(3), (0.31, 0.014, 0.15), DESK_D)            # the desk top
    for sx in (-1, 1):
        for sz in (-1, 1): Q += hd.bx((sx * 0.3, DY / 2 - 0.01, 0.04 + sz * 0.13), np.eye(3), (0.012, DY / 2, 0.012), DESK_D)
    Q += hd.bx((0, 0.4, 0.42), np.eye(3), (0.78, 0.46, 0.02), (176, 146, 110))                                                                      # the bell wall (a board)
    for r in range(5):
        Q += hd.bx((0, 0.08 + r * 0.17, 0.4), np.eye(3), (0.76, 0.008, 0.025), DESK_D)
    Q += hd.bx((-0.22, DY + 0.028, 0.0), np.eye(3), (0.05, 0.02, 0.035), (250, 250, 240)) + hd.bx((-0.22, DY + 0.05, 0.0), np.eye(3), (0.05, 0.002, 0.035), (230, 230, 220))  # the ticket pile
    return Q
OFFICE = office_static()
def bells(t, ringing=True):
    Q = []
    for r in range(5):
        for c in range(11):
            x = -0.68 + c * 0.136; y = 0.088 + r * 0.17; ph = hsh(r * 11 + c, 5) * 6.28
            sway = (0.5 * math.sin(t * 25 + ph) * max(0.0, math.sin(t * (2.2 + 0.9 * hsh(c, r)) + ph)) ** 2) if ringing else 0.0
            Q += bell((x, y, 0.37), sway)
    return Q
def stamp_z(t):
    """the stamp hand: ~3.4 stamps per second"""
    return max(0.0, math.sin(t * 11.0)) ** 2
DY_C = 0.2; CUP0 = V((-0.2, DY_C, 0.16))
def coffee(t, c=None):
    c = CUP0 if c is None else V(c)
    Q = hd.lathe(tuple(c), np.eye(3), [(0.032, 0.0), (0.036, 0.05)], 10, (240, 236, 226), cap1=False) + hd.lathe(tuple(c + V((0.0, 0.05, 0.0))), np.eye(3), [(0.03, 0.0), (0.03, -0.004)], 10, (70, 44, 30), cap0=False)
    return Q
def steam(t, base=(-0.2, 0.31, 0.16)):
    Q = []
    for i in range(4):
        u = (t * 0.8 + i * 0.25) % 1.0; p = V(base) + V((0.012 * math.sin(u * 9 + i), 0.12 * u, 0.0))
        Q += hd.ellip(p, np.eye(3), (0.012 * (1 + u), 0.012 * (1 + u), 0.012 * (1 + u)), 6, 3, (255, 255, 255), v1=PI)
    return Q
def lumi_pose_office(t):
    sc = scene(t); P = lumi_p(brow=-0.3, eyes='half')
    P['lean'] = 0.28; P['crouch'] = 0.0
    z = stamp_z(t); P['rh'] = (0.12, 0.62 + 0.0 * z, 0.45 + 0.05 * z); P['lh'] = (-0.12, 0.6 - 0.03 * z, 0.42)
    P['rh'] = (0.14, 0.7 - 0.12 * z, 0.36); P['lh'] = (-0.14, 0.7 - 0.12 * (1 - z), 0.36)
    if sc == 'office':
        P['mouth'] = 'open' if talking(t, '02') > 0.4 else 'neutral'; P['eyes'] = 'half'
        if t > T0['02'] + sent_t('02', 2) - T0['02'] - 0.3: P['eyes'] = 'open'
    if sc == 'end':                                                            # at last: the coffee (reach, lift, sip, eyes closed, relief)
        te = t - S_END; reach = sm(seg01(te, 0.35, 0.95)); lift = sm(seg01(te, 0.95, 1.6)); sip = sm(seg01(te, 1.6, 2.0))
        hand = lerp3((0.14, 0.7, 0.36), (0.66, 0.7, 0.22), reach); hand = lerp3(hand, (0.06, 1.2, 0.32), lift)
        P['rh'] = tuple(hand); P['lh'] = (-0.14, 0.7, 0.36); P['lean'] = lerp(0.28, 0.1, lift); P['head'] = (0.0, 0.25 * lift, 0.0)
        P['eyes'] = 'half' if lift < 0.6 else 'closed'; P['brow'] = lerp(-0.4, 0.2, sip); P['mouth'] = 'neutral'
    return P
def office_world(t):
    sc = scene(t); P = smooth_pose(lumi_pose_office, t); Q = list(OFFICE)
    ringing = True; Q += bells(t, ringing)
    base = V((0.0, 0.03, -0.2)); Pw = dict(P); Pw['base'] = (0.0, 0.0, 0.0)
    cup_c = CUP0
    flap = 0.3 * math.sin(t * 26)
    Ql = lumi_canon(Pw, flap=flap)
    sit = 0.0
    Q += to_world(Ql, V((0.0, 0.0 + 0.8 * 0.3, 0.22)), yaw=PI, pitch=0.0, s=0.3)                                    # behind her desk, facing the lens (the office is Lumi-scale)
    if sc == 'end' and t - S_END > 0.8:                                          # the cup rides in her hand
        gp = grip_pt(Pw, 'r', 0.04, 0.02); cup_c = V((0.0, 0.24, 0.22)) + hd.Ry(PI) @ ((V(gp) - V((0.0, 0.8, 0.0))) * 0.3) - V((0.0, 0.025, 0.0))
    Q += coffee(t, cup_c) + steam(t, tuple(cup_c + V((0.0, 0.11, 0.0))))
    if sc == 'office':
        zz = stamp_z(t)
        for i in range(3):
            Q += hd.bx((0.0 + 0.06 * i, 0.205 + 0.001 * i, 0.04 + 0.03 * i), hd.Ry(0.4 * i), (0.04, 0.001, 0.03), (250, 250, 240))
    return Q, P

# ======================= the sky dive (world = metres, Lumi scale grows with distance from the camera) =======================
def sky_static():
    Q = []
    for i in range(14):
        Q += cloud_blobs(V((-14 + 28 * hsh(i, 1), 10 + 60 * hsh(i, 2), 14 + 22 * hsh(i, 3))), 4.5 + 3 * hsh(i, 4), 1.2, 3.0 + 2 * hsh(i, 5), 6, i)
    # the castle tower: a stone cylinder with a cone roof, its spire the bonk
    R = np.eye(3)
    Q += hd.lathe((2.3, -30.0, 8.6), R, [(1.7, 0.0), (1.6, 36.0), (1.9, 36.4), (1.9, 38.0)], 14, (176, 168, 158))
    Q += hd.lathe((2.3, 8.0, 8.6), R, [(2.1, 0.0), (0.0 + 0.001, 8.5)], 14, (150, 54, 60), cap1=False)
    Q += hd.limb(V((2.3, 16.4, 8.6)), V((2.3, 17.0, 8.6)), 0.05, 0.02, (210, 200, 120), n=5, m=1)
    return Q
SKY = sky_static()
BEAMS = [(S_DIVE + 0.7, 0.9, 8.3), (S_DIVE + 1.6, -0.9, 8.5), (S_DIVE + 2.6, 0.8, 8.2)]   # other heroes level up below: golden beams shoot up
WZ_T = S_BIRD + 0.9                                                                          # a wizard on a broom crosses her path
def bump(t, t0, w=0.22): return math.exp(-((t - t0) / w) ** 2)
def lumi_dive_path(t):
    """the dive in sky coordinates: down to the tower tip (TT), the bird bounce at TB, the tower bonk at TT, then to the arena hover"""
    if t < TT: y = lerp(66.0, 17.2, seg01(t, S_DIVE, TT) ** 1.1)
    else: y = lerp(17.2, 12.0, sm(seg01(t, TT, S_BUL)))
    x = 0.0; z = 8.0; roll = 0.0
    for tb_, bx_, bz_ in BEAMS: x += -0.8 * (1 if bx_ > 0 else -1) * bump(t, tb_); roll += 0.5 * bump(t, tb_) * (1 if bx_ > 0 else -1)
    x += -0.6 * bump(t, WZ_T, 0.3); roll += 1.2 * bump(t, WZ_T, 0.3)
    if t > TB: x += 2.0 * sm(seg01(t, TB, TB + 0.3)); roll += 6.28 * sm(seg01(t, TB, TB + 0.6))
    if t > TT: x += -2.4 * sm(seg01(t, TT, TT + 0.3)); roll += -9.4 * sm(seg01(t, TT, TT + 0.7))
    return V((x, y, z)), 0.0, -1.2, roll, 0.0
def bird_pos(t):
    yL = lumi_dive_path(t)[0]; return V((0.3 + (t - TB) * 3.0, yL[1], 7.8))
def wizard(c, t):
    """a wizard on a broom flying toward -x"""
    c = V(c, float); Q = []
    Q += hd.limb(c + V((-0.8, -0.28, 0.0)), c + V((0.8, -0.22, 0.0)), 0.05, 0.05, (120, 80, 48), n=6, m=1)
    Q += hd.limb(c + V((0.8, -0.22, 0.0)), c + V((1.35, -0.12, 0.0)), 0.02, 0.17, (214, 180, 90), n=6, m=1)
    Q += hd.ellip(c + V((0.0, 0.1, 0.0)), np.eye(3), (0.24, 0.4, 0.24), 8, 5, (76, 62, 176))
    Q += hd.ellip(c + V((-0.03, 0.56, 0.0)), np.eye(3), (0.14, 0.14, 0.14), 8, 5, (232, 192, 162))
    Q += hd.ellip(c + V((-0.08, 0.38, 0.0)), np.eye(3), (0.11, 0.17, 0.1), 6, 4, (240, 240, 240))
    Q += hd.lathe(tuple(c + V((-0.03, 0.64, 0.0))), np.eye(3), [(0.28, 0.0), (0.15, 0.05), (0.0001, 0.52)], 10, (76, 62, 176), cap1=False)
    Q += hd.ellip(c + V((-0.16, 0.58, 0.12)), np.eye(3), (0.03, 0.03, 0.02), 4, 3, (255, 255, 255))
    return [q for q in Q if q]
def beam_faces(t):
    Q = []
    for tb_, bx_, bz_ in BEAMS:
        if t < tb_ - 0.02: continue
        gr = sm(seg01(t, tb_, tb_ + 0.12)); fd = 1.0 - seg01(t, tb_ + 0.5, tb_ + 0.9)
        if gr * fd <= 0.01: continue
        yc = lumi_dive_path(tb_)[0][1]
        for r_, col in ((0.38, (255, 226, 110)), (0.62, (255, 246, 200))):
            for q in hd.limb(V((bx_, yc - 14.0, bz_)), V((bx_, yc - 14.0 + 30.0 * gr, bz_)), r_ * fd, r_ * fd, col, n=8, m=1):
                if q: q['emit'] = True; Q.append(q)
    return Q
def bird(c, t):
    """a cartoon bird flying toward +x, seen from the side: red-brown body, white belly, yellow beak, flapping wings drawn in the view plane"""
    c = V(c, float); fl = math.sin(t * 22); Q = []
    Q += hd.ellip(c, np.eye(3), (0.55, 0.3, 0.32), 10, 6, (196, 84, 60))
    Q += hd.ellip(c + V((0.05, -0.1, 0.0)), np.eye(3), (0.42, 0.18, 0.28), 8, 4, (246, 236, 220))
    Q += hd.ellip(c + V((0.55, 0.14, 0.0)), np.eye(3), (0.2, 0.2, 0.2), 8, 5, (196, 84, 60))
    Q += hd.limb(c + V((0.72, 0.12, 0.0)), c + V((0.98, 0.08, 0.0)), 0.07, 0.01, (250, 200, 60), n=6, m=1)
    Q += hd.limb(c + V((-0.5, 0.0, 0.0)), c + V((-0.95, 0.1, 0.0)), 0.1, 0.02, (150, 60, 44), n=6, m=1)
    Q += hd.ellip(c + V((0.62, 0.2, 0.17)), np.eye(3), (0.045, 0.045, 0.02), 5, 3, (255, 255, 255))
    for sd, ph in ((1, 0.0), (-1, PI)):
        a_ = 0.5 * math.sin(t * 22 + ph); Q += hd.ellip(c + V((-0.05, sd * (0.36 + 0.1 * a_), 0.0)), hd.Rz(sd * 0.35 * a_), (0.42, 0.26, 0.05), 8, 5, (170, 66, 48))
    return [q for q in Q if q]
def speed_lines(arr, t, a=0.5):
    rng = np.random.RandomState(int(t * 24) % 997 + 3); im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    for i in range(26):
        x = rng.randint(0, 1080); y0 = rng.randint(-400, 1900); L_ = rng.randint(260, 640)
        d.line([(x, y0), (x + rng.randint(-6, 6), y0 + L_)], fill=(255, 255, 255, int(150 * a)), width=rng.randint(2, 6))
    return np.asarray(im).astype(np.float32)

# ======================= camera =======================
O_POS = V((0.75, 0.5, 5.6)); O_TGT = V((0.0, 1.9, 8.2)); O_FOV = 54.0
def cam_shot(t):
    sc = scene(t); idx = [n for n, _ in CUTS].index(sc); a = CUTS[idx][1]; b = CUTS[idx + 1][1] if idx + 1 < len(CUTS) else DUR; u = sm(seg01(t, a, b))
    if sc == 'open':
        k = motion.creep(t, 0.0, 0.0035); return V(motion.dolly(tuple(O_POS), tuple(O_TGT), k)), O_TGT, O_FOV
    if sc == 'loop':
        k = motion.creep(t - S_LOOP, 0.0, 0.0035); return V(motion.dolly(tuple(O_POS), tuple(O_TGT), k)), O_TGT, O_FOV
    if sc == 'knight':
        KP = smooth_pose(hero_pose, t); hd.human(KN, KP); hh = V(KP['_head'])
        tg = hh + V((0.0, 0.02, 0.0)); p = tg + nz(V((0.25, -0.05, -1.0))) * lerp(1.15, 0.9, u); return p, tg, 36.0
    if sc in ('office', 'end'):
        tg = V((0.0, 0.3, 0.2)); p = V((0.4, 0.4, -0.62)) + (V(tg) - V((0.4, 0.4, -0.62))) * (0.12 * u if sc == 'office' else 0.3)
        if sc == 'office' and t < S_OFF + 0.4:                                    # whip pan: the camera swings in from the left
            w = 1 - sm(seg01(t, S_OFF, S_OFF + 0.4)); tg = tg + V((-2.5 * w, 0.0, 0.0)); p = p + V((0.0, 0.0, -0.1 * w))
        return p, tg, 38.0
    if sc in ('dive', 'bird'):
        lp, _, _, _, _ = lumi_dive_path(t)
        if sc == 'dive' and t < S_DIVE + 2.2: p = lp + V((1.7, 0.2, -2.5)); tg = lp + V((-0.2, -0.3, 0.0)); return p, tg, 50.0                  # side, the beams erupt
        if sc == 'dive': p = lp + V((-1.5, -1.9, -2.7)); tg = lp + V((0.0, 0.3, 0.0)); return p, tg, 50.0                                       # from below, looking up
        p = lp + V((0.3, 0.25, -2.7)); tg = lp + V((0.0, 0.0, 0.0)); return p, tg, 50.0                                                        # the bird + tower: from the front
    if sc == 'bullet':
        pos, yaw, _, _ = lumi_arena_state(t); tg = (V(H0) + V(B0)) / 2 + V((0.1, 1.3, 0.0)); ang = lerp(-0.9, 0.5, u) + 0.0
        mid = tg; r = 2.5; p = mid + V((math.sin(ang + 2.6) * r, 0.15, math.cos(ang + 2.6) * r)); p[1] = 1.45; return p, mid, 40.0
    if sc == 'wrong':
        pos, yaw, _, _ = lumi_arena_state(t); tg = pos + V((0.0, 0.0, 0.0)); p = tg + hd.Ry(yaw + 0.95) @ V((0.0, 0.03, 0.62)); return p, tg, 34.0
    if sc == 'bossup':
        BP = smooth_pose(boss_pose, t); boss(BP); hh = V(BP['_head']); tg = hh * 0.55 + (V(B0) + V((0, 1.1, 0))) * 0.45
        p = tg + nz(V((0.5, -0.15, -1.0))) * lerp(3.0, 2.5, u); return p, tg, 42.0
    if sc == 'beat':
        KP = smooth_pose(hero_pose, t); hd.human(KN, KP); hh = V(KP['_head']); tg = hh + V((0.0, 0.35, 0.0)); p = tg + nz(V((0.9, 0.0, -0.85))) * lerp(2.5, 2.2, u); return p, tg, 38.0
    if sc == 'hit':
        c = V(H0) + V((0.0, 1.5, 0.0)); tg = c + V((0.0, -0.1, 0.0)); p = c + nz(V((0.9, 0.1, -0.7))) * lerp(2.4, 2.1, u); return p, tg, 40.0
    if sc == 'over':
        tg = V(H0) + V((0.15, 1.1, 0.0)); p = V(H0) + V((1.4, 1.15, -2.4)) + (tg - (V(H0) + V((1.4, 1.15, -2.4)))) * 0.1 * u; return p, tg, 42.0
    if sc in ('comp', 'swing'):                                                # side view: the boss hangs on the axe, the knight hits him; he flies over the knight toward the gate
        tg = V((0.0, 1.55, 8.4)); p = V((4.3 - 0.2 * u, 1.3, 8.2)); return p, tg, 50.0
    if sc == 'fly':                                                            # from BEHIND the boss, down the arena's long axis: he flies away through the gate
        p = V((0.25, 1.75, 11.8 - 0.8 * sm(seg01(t, S_FLY + 0.2, S_FLY + 1.3)))); tg = V((0.0, 1.9, 0.0)); return p, tg, 52.0
    if sc == 'thanks':
        tg = V(H0) + V((0.25, 1.35, -0.2)); p = tg + V((1.5, -0.1, -2.0)) * lerp(1.0, 0.9, u); return p, tg, 40.0
    return O_POS, O_TGT, O_FOV

# ======================= world =======================
def dust(t):
    Q = []
    for i in range(46):
        p = V((-1.3 + 3.2 * hsh(i, 11), 0.2 + 2.4 * hsh(i, 12), 6.4 + 3.4 * hsh(i, 13))); Q += hd.ellip(p, np.eye(3), (0.012, 0.012, 0.012), 4, 3, (255, 244, 220), v1=PI)
    return Q
def tickets(t):
    """the two glowing tickets: the boss's on his belt (blinks first), the knight's on his belt (right after)"""
    Q = []; BP = V(B0) + V((0.0, 1.0, 0.0)) + SW_DIR * 0.2; KPp = V(H0) + V((0.0, 0.62, 0.0))
    bb = 0.4 + 0.6 * (win(t, T_TICK_B, T_TICK_B + 0.35, 0.08)); kk = 0.3 + 0.7 * (win(t, T_TICK_K, T_TICK_K + 0.35, 0.08))
    if t < S_BEAT and S_KN > 0:
        Q += hd.bx(tuple(BP), hd.Ry(BYAW0), (0.06, 0.08, 0.004), mixc((120, 90, 60), (255, 220, 120), bb), emit=True)
        Q += hd.bx(tuple(KPp + V((0.12, 0.0, 0.0))), hd.Ry(HYAW0), (0.05, 0.065, 0.004), mixc((60, 90, 130), (170, 220, 255), kk), emit=True)
    return Q, BP, KPp, bb, kk
def arena_world(t):
    pos, tgt, fov = cam_shot(t); sc = scene(t)
    BP = smooth_pose(boss_pose, t); QB = boss(BP, glow=0.0); g, d, f = BP['axe']
    KP = smooth_pose(hero_pose, t); KP['_shield'] = None
    if 'rh_w' in KP or sc in ('beat', 'hit', 'over', 'comp', 'swing', 'fly', 'thanks'): hd.human(KN, KP); KP['_shield'] = knight_shield(KP)
    QK = knight(KP)
    layers = [FB.ARENA, FB.torches(t), QB, QK]
    layers.append(axe(g, d, f)); layers.append(hero_sword(KP))
    tq, BPt, KPt, bb, kk = tickets(t); layers.append(tq)
    if sc in ('bullet', 'wrong', 'bossup', 'beat', 'hit'): layers.append(dust(t))
    lp, ly, lpi, lro = lumi_arena_state(t)[:4]
    LP = smooth_pose(lumi_pose_arena, t); LP = dict(LP)
    if sc in ('bullet', 'wrong', 'bossup', 'beat', 'hit', 'over', 'comp', 'swing', 'fly', 'thanks'):
        layers.append(lumi_layers(LP, lp, yaw=ly, roll=lro, flap=0.5 * math.sin(t * 38)))
    for sp_, sz_, col_ in heal_stars(t): layers.append(star_quad(sp_, sz_, col_, t * 9))
    L = [((-4.0, 8.0, 3.0), (200, 200, 235), 2.5), ((2.0, 2.5, 4.0), (170, 170, 215), 1.0)] + FB.torch_lights(t, dim=0.6)
    gl = 0.0
    if t >= T_FULL: gl = sm(seg01(t, T_FULL, T_FULL + 0.3)) * (1.0 - 0.5 * sm(seg01(t, T_FULL + 1.2, T_FULL + 2.4)))
    if gl > 0: L.append((tuple(V(B0) + V((0.0, 1.5, 0.0)) + SW_DIR * 0.4), (255, 220, 120), 1.6 * gl))
    L.append((tuple(lp + V((0.0, 0.05, 0.0))), (255, 244, 190), 0.3))
    if t >= T_BOOM: L.append((tuple(V(H0) + V((0.0, 1.5, -0.8))), (255, 230, 150), 0.5 * (0.6 + 0.4 * sm(seg01(t, T_BOOM, T_BOOM + 0.4)))))
    return layers, L, (BP, KP, lp, gl, bb, kk, BPt, KPt)
def office_layers(t):
    Q, P = office_world(t); L = [((0.5, 1.2, -1.2), (255, 244, 220), 1.6), ((-1.0, 0.8, -0.6), (170, 200, 255), 0.7), ((0.0, 0.6, 0.0), (255, 230, 170), 0.6)]
    return [Q], L, (P,)
def sky_layers(t):
    sc = scene(t); lp, ly, lpi, lro, sp = lumi_dive_path(t); P = lumi_p(brow=0.2, eyes='wide', mouth='o'); P['lh'] = (-0.1, 1.45, 0.55); P['rh'] = (0.1, 1.45, 0.55)
    P['lean'] = 0.0
    Ql = lumi_layers(P, lp, yaw=PI / 2, pitch=1.35, roll=lro, flap=0.4 * math.sin(t * 40), s=LS * 3.4)
    layers = [SKY, Ql, beam_faces(t)]
    if sc == 'bird' and TB - 0.7 < t < TB + 0.7: layers.append(bird(bird_pos(t), t))
    if sc == 'bird' and abs(t - WZ_T) < 0.7: layers.append(wizard(V((lp[0] + (WZ_T - t) * 6.0, lp[1] + 0.1, 7.7)), t))
    for i in range(10):                                                         # the sparkle trail
        tp = t - 0.05 * i; lp2 = lumi_dive_path(tp)[0]
        layers.append(star_quad(lp2 + V((0.0, 0.5 + 0.0, 0.0)), 0.06 * (1 - i / 10), (255, 240, 170), tp * 8))
    L = [((10.0, lp[1] + 6, -6.0), (255, 248, 230), 2.6), ((-6.0, lp[1] - 3, -3.0), (170, 200, 255), 1.0)]
    return layers, L, (lp,)
def world(t):
    sc = scene(t)
    if sc in ('office', 'end'): return office_layers(t) + ('office',)
    if sc in ('dive', 'bird'): return sky_layers(t) + ('sky',)
    return arena_world(t) + ('arena',)
def frame_low(t):
    pos, tgt, fov = cam_shot(t)
    sh = motion.kick(t, T_HIT, amp=0.07, frames=9) + motion.kick(t, T_BOOM, amp=0.05, frames=8) + motion.kick(t, T_FLY[0], amp=0.12, frames=9)
    pos = V(pos) + V((0.0, sh, 0.0)); cam = Camera.look(tuple(pos), tuple(tgt))
    layers, L, poses, kind = world(t)
    sky = kind in ('office', 'sky')
    R = Renderer(W, H, fog=(150, 196, 238) if sky else (10, 12, 22))
    if kind == 'office': fs, fe = 40.0, 90.0
    elif kind == 'sky': fs, fe = 30.0, 130.0
    else: fs, fe = 9.0, 30.0
    img, vi, zb = zrender(R, cam, layers, L, fov=fov, fog_start=fs, fog_end=fe, ambient=(0.85 if kind == 'sky' else 0.55) if sky else 0.36, return_z=True)
    a = look.outline(np.asarray(img).astype(np.float32), zb) if not sky else np.asarray(img).astype(np.float32)
    a = np.clip((a - 80) * 1.1 + 88, 0, 255)
    if not sky: a = a * 0.86 + (a * np.array([0.9, 0.94, 1.12])) * 0.14
    return post.ps1(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), levels=6), vi, R, poses, zb, kind

# ======================= 2D light =======================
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
def lights2d(arr, t, vi, R, poses, kind):
    sc = scene(t)
    if kind == 'office':
        arr = glow(arr, R, vi, V((0.0, 0.3, -0.1)), 0.35, (255, 236, 170), 0.18)
        for k_ in range(10): arr = glow(arr, R, vi, V((-0.55 + 0.12 * k_, 0.13 + 0.09 * (k_ % 5), 0.3)), 0.05, (255, 220, 100), 0.35 * max(0.0, math.sin(t * 7 + k_ * 1.7)))
        return arr
    if kind == 'sky':
        lp = poses[0]; arr = glow(arr, R, vi, lp, 0.55, (255, 244, 190), 0.3)
        for tb_, bx_, bz_ in BEAMS:
            if 0 <= t - tb_ < 0.15: arr = glow(arr, R, vi, lp, 1.2, (255, 240, 170), 0.5)
        if sc == 'bird' and abs(t - WZ_T) < 0.1: arr = glow(arr, R, vi, lp, 0.9, (200, 190, 255), 0.35)
        if sc == 'bird' and abs(t - TB) < 0.12: arr = glow(arr, R, vi, lp, 0.9, (255, 255, 255), 0.35)
        if sc == 'bird' and abs(t - TT) < 0.1: arr = glow(arr, R, vi, lp + V((-0.4, 0.2, 0)), 0.8, (255, 255, 200), 0.35)
        return arr
    BP, KP, lp, gl, bb, kk, BPt, KPt = poses
    for k_, (x, y, z) in enumerate(FB.TORCHES): arr = glow(arr, R, vi, V((x, y + 0.2, z)), 0.5, (255, 140, 60), 0.3)
    arr = glow(arr, R, vi, lp, 0.35, (255, 244, 190), 0.65)
    if t < S_BEAT:
        arr = glow(arr, R, vi, BPt, 0.4, (255, 190, 90), 0.9 * bb); arr = glow(arr, R, vi, KPt + V((0.12, 0, 0)), 0.35, (130, 200, 255), 0.9 * kk)
    if gl > 0: arr = glow(arr, R, vi, V(B0) + V((0.0, 1.3, 0.0)), 1.6, (255, 220, 110), 0.55 * gl)
    for sp_, sz_, col_ in heal_stars(t): arr = glow(arr, R, vi, sp_, 0.28, (255, 230, 120), 0.9)
    if t >= T_BOOM:
        u = seg01(t, T_BOOM, T_BOOM + 1.2); arr = glow(arr, R, vi, V(H0) + V((0.0, 1.2, 0.0)), 1.1, (255, 236, 150), 0.3 * (1 - 0.35 * u))
    if 0 <= t - T_FLY[0] < 0.3: arr = glow(arr, R, vi, BP['base'] + V((0.0, 1.4, 0.0)), 1.6, (255, 250, 220), 1.0 * (1 - (t - T_FLY[0]) / 0.3))
    if abs(t - T_HIT) < 0.1 or (T_HIT < t < T_HIT + 0.3): arr = glow(arr, R, vi, V(H0) + V((0.0, 1.5, 0.0)), 0.8, (255, 220, 160), 0.8 * max(0.0, 1 - (t - T_HIT) / 0.3))
    return arr

# ======================= overlays =======================
def tw(s, sc): return font.jp_width(s, font.jp_px(sc), max(3, sc // 2)) if JAL else font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else x
    if JAL: font.jp_text(d, s, x, y, col, font.jp_px(sc), max(3, sc // 2), h=7 * sc); return
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(defeated='PATRON YENILDI!' if TRL else 'BOSS DEFEATED!', over='FAZLA MESAI' if TRL else 'OVERTIME', stars='YILDIZ' if TRL else 'STARS', cov=('NEDEN SEVIYE', 'ATLAYINCA 1 SN', 'DE CAN DOLAR?') if TRL else ('WHY DO YOU', 'HEAL IN 1 SEC', 'ON LEVEL UP?'),
          lvl='SEVIYE ATLADIN!' if TRL else 'LEVEL UP!', queue='SIRA' if TRL else 'QUEUE', boss='PATRON CANI DOLU' if TRL else 'BOSS HP FULL', hp='CAN' if TRL else 'HP',
          bosslbl='BOSS', pow='POW!')
if JAL: TX.update(defeated='ボス撃破！', over='残業', stars='スター', cov=('なぜレベルアップで', '1秒で全回復', 'するのか？'), lvl='レベルアップ！',
                  queue='順番待ち', boss='ボスHP全回復！', hp='HP', bosslbl='ボス', pow='ドカッ！')
for _s in [] if JAL else ['POW!', *TX['cov'], TX['lvl'], TX['boss'], TX['queue'] + ' 301', 'BOSS', 'HP 999', '1.00 s', TX['defeated'], TX['over'] + ' +0.00 s', TX['stars'] + ' 14', TX['stars'] + ' 1']: font.check(_s)
WHT = (240, 236, 226); GOLD = (255, 214, 90)
def banner(d, t):
    """LEVEL UP! bursts over the knight at 0.0 (the loop restarts it; the last shot has none)"""
    if not (0.0 <= t < 1.7): return
    u = seg01(t, 0.0, 0.18); sc = int(lerp(26, 14, sm(u)) if u < 1 else 14); w = tw(TX['lvl'], sc); y = 920
    if sc < 6: return
    a = 1.0 - seg01(t, 1.3, 1.7)
    d.rectangle([540 - w / 2 - 30, y - 22, 540 + w / 2 + 30, y + 7 * sc + 22], fill=(70, 40, 6))
    ctext(d, TX['lvl'], y, sc, mixc((70, 40, 6), GOLD, a), o=6)
def queue_hud(d, t):
    if not (S_OFF <= t < S_DIVE): return
    n_ = 300
    s = f"{TX['queue']} {n_}"; d.rectangle([48, 48, 48 + tw(s, 7) + 40, 48 + 7 * 7 + 40], fill=(8, 8, 14)); ctext(d, s, 68, 7, GOLD if n_ == 300 else (255, 120, 90), x=68)
def stopwatch(d, t):
    v = sw_time(t)
    if v is None: return
    if v >= 0: s_ = f'{v:0.2f} s'; col = (255, 70, 60) if v < 0.25 else (255, 230, 200)
    else:
        s_ = f"{TX['over']} +{-v:0.2f} s"; col = (255, 70, 60) if int(t * 8) % 2 == 0 else (255, 200, 120)
    sc_ = 9 if v >= 0 else 5; w = tw(s_, sc_); x1 = 1040; x0 = x1 - w - 48
    d.rectangle([x0, 52, x1, 52 + 7 * sc_ + 44], fill=(8, 8, 14)); ctext(d, s_, 74, sc_, col, x=x0 + 24)
def hp_bars(d, t):
    if not (S_BUL - 0.1 <= t < S_END): return
    # the knight's HP bar (left): a red sliver, blinking "1" in the beat, overfill later
    x0, y0, x1, y1 = 48, 1470, 520, 1520; fr_ = hero_state(t)
    d.rectangle([x0 - 6, y0 - 6, x1 + 6, y1 + 6], fill=(0, 0, 0)); d.rectangle([x0, y0, x1, y1], fill=(40, 20, 22))
    col = (255, 60, 60) if fr_ < 0.3 else (90, 220, 110)
    if t >= T_BOOM: col = GOLD
    d.rectangle([x0, y0, x0 + int((x1 - x0) * min(1.0, fr_)), y1], fill=col)
    if fr_ >= 1.0 and T_OVERFILL <= t < T_BOOM:
        cx = (x0 + x1) // 2
        for k_ in range(6): d.line([(cx + (k_ - 3) * 60, y0 - 6), (cx + (k_ - 3) * 60 + (12 if k_ % 2 else -12), y1 + 6)], fill=(255, 255, 255), width=4)
    ctext(d, 'HP 999' if t >= T_BOOM else (f"{TX['hp']} 1" if (S_BEAT <= t < T_FIRE[0] and int(t * 6) % 2 == 0) else TX['hp']), y0 - 70, 7, WHT if t < T_BOOM else GOLD, x=x0)
    # the boss HP bar (right)
    bx0, bx1 = 560, 1032; bf = 0.18 if t < T_STAR else min(1.0, 0.18 + 0.82 * sm(seg01(t, T_STAR + 0.1, T_FULL)))
    d.rectangle([bx0 - 6, y0 - 6, bx1 + 6, y1 + 6], fill=(0, 0, 0)); d.rectangle([bx0, y0, bx1, y1], fill=(40, 20, 40)); d.rectangle([bx0, y0, bx0 + int((bx1 - bx0) * bf), y1], fill=(196, 36, 40))
    ctext(d, TX['bosslbl'], y0 - 70, 7, (255, 214, 190), x=bx0)
    if T_FULL <= t < T_FULL + 1.3 and int(t * 10) % 2 == 0: ctext(d, TX['boss'], 1330, 7, GOLD, o=5)
def defeated(d, t):
    a0 = T_FLY[1] - 0.5
    if not (a0 <= t < S_END - 0.05): return
    u = seg01(t, a0, a0 + 0.2); sc = int(lerp(13, 9, sm(u))); w = tw(TX['defeated'], sc); y = 760
    d.rectangle([540 - w / 2 - 30, y - 22, 540 + w / 2 + 30, y + 7 * sc + 22], fill=(70, 40, 6)); ctext(d, TX['defeated'], y, sc, GOLD, o=6)
def floaters(d, t, R, vi, kind, poses):
    """LEVEL UP! over the boss (his ticket blinks first) and right after over the knight: both levelled up"""
    if kind != 'arena' or scene(t) != 'bullet': return
    for t0, key in ((T_TICK_B, 'b'), (T_TICK_K, 'k')):
        if not (t0 <= t < t0 + 1.1): continue
        BP, KP, lp, gl, bb, kk, BPt, KPt = poses; hp = V(BP['_head']) + V((0, 0.35, 0)) if key == 'b' else V(KP['_head']) + V((0, 0.4, 0))
        q = _proj(R, vi, hp)
        if q is None: continue
        u = seg01(t, t0, t0 + 0.2); sc = 6; w = tw(TX['lvl'], sc); x = int(min(1060 - w, max(20, q[0] - w / 2))); y = int(q[1] - 60 * u - 40)
        d.rectangle([x - 16, y - 12, x + w + 16, y + 7 * sc + 12], fill=(70, 40, 6)); ctext(d, TX['lvl'], y, sc, GOLD, o=4, x=x)
def pow_text(d, t, R, vi, kind, poses):
    if kind != 'arena' or not (0 <= t - T_FLY[0] < 0.45): return
    q = _proj(R, vi, V(poses[0]['base']) + V((0.0, 1.6, 0.0)))
    if q is None: return
    u = seg01(t, T_FLY[0], T_FLY[0] + 0.1); sc = int(lerp(16, 10, sm(u))); w = tw(TX['pow'], sc); x = int(min(1060 - w, max(20, q[0] - w / 2))); y = int(q[1] - 40)
    d.rectangle([x - 18, y - 14, x + w + 18, y + 7 * sc + 14], fill=(70, 40, 6)); ctext(d, TX['pow'], y, sc, GOLD, o=6, x=x)
def shadow_sweep(d, t):
    """frame-1 hint: the axe's shadow slides over the knight's face in the close-up"""
    if scene(t) != 'knight': return
    u = seg01(t, S_KN, S_OFF); x = int(lerp(1300, -400, u)); d.polygon([(x, 0), (x + 380, 0), (x + 120, 1920), (x - 260, 1920)], fill=(0, 0, 0, 90))
def cover(d, t):
    if not (T_COVER[0] <= t < T_COVER[1]): return
    lines = TX['cov']; scs = [next((c for c in range(12, 5, -1) if tw(l_, c) <= 1000), 6) for l_ in lines]
    y = 250; w = max(tw(s, sc) for s, sc in zip(lines, scs)); yy = y
    for i, (s, sc) in enumerate(zip(lines, scs)):
        if i == 1: d.rectangle([540 - w / 2 - 30, yy - 18, 540 + w / 2 + 30, yy + 7 * sc + 18], fill=(150, 90, 16))
        ctext(d, s, yy, sc, GOLD if i == 1 else WHT, o=6); yy += 7 * sc + 30
COL = {'N': (242, 238, 226), 'K': (150, 200, 255), 'L': (150, 255, 214), 'B': (255, 170, 150)}
def _sub_scr():
    if not (TRL or JAL): return SCR
    import importlib.util as _iu
    sp_ = _iu.spec_from_file_location('lf_tts', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'tts', 'lf.py'))
    m_ = _iu.module_from_spec(sp_); sp_.loader.exec_module(m_); TRS = m_.JA_SUB if JAL else m_.TR_SUB
    out = dict(SCR); sent = {}
    for k, v in SCR['sent'].items():
        if len(v) == len(TRS[k]): sent[k] = [[a, b, tx] for (a, b, _), tx in zip(v, TRS[k])]
        else: sent[k] = [[v[0][0], v[-1][1], ('' if JAL else ' ').join(TRS[k])]]
    out['sent'] = sent
    return out
SUBS = look.JpSubtitles(_sub_scr(), [x for x in LINES if x[0] != '00'], W, H, S, COL) if JAL else look.Subtitles(_sub_scr(), [x for x in LINES if x[0] != '00'], W, H, S, COL, title_key='none', n=17,
                      hil=({'BİR', 'ÖNCE', 'KAHVE', 'MESAİ!', 'YASAL'} if TRL else {'FIRST', 'ONE', 'OVERTIME!', 'LEGAL?', 'FAIRY?', 'TICKETS.'}))
from nightkit import cta
CTA = cta.Achievement(t0=T0['10'] + 0.3, lang=SUB_LANG, dur=F(1.5), y=300)
def frame_final(t):
    if t >= DUR: t = t - DUR
    img, vi, R, poses, zb, kind = frame_low(t); arr = post.upscale(img, S)
    arr = lights2d(arr, t, vi, R, poses, kind)
    if kind == 'sky': arr = speed_lines(arr, t)
    if kind == 'arena' and abs(t - T_HIT) < 0.05: arr = arr + (np.array([255, 240, 200], np.float32) - arr) * 0.35
    if kind == 'arena' and abs(t - T_FULL) < 0.06: arr = arr + (np.array([255, 240, 160], np.float32) - arr) * 0.3
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im, 'RGBA')
    shadow_sweep(d, t); banner(d, t); queue_hud(d, t); stopwatch(d, t); hp_bars(d, t); floaters(d, t, R, vi, kind, poses); pow_text(d, t, R, vi, kind, poses); defeated(d, t); cover(d, t)
    arr = np.asarray(im.convert('RGB')).astype(np.float32)
    arr = SUBS.apply(arr, t); arr = CTA.apply(arr, t)
    return arr

TEST = os.environ.get('TEST') or os.environ.get('TESTF')
if TEST and __name__ == '__main__':
    k_ = 1.2 if os.environ.get('TESTF') else 1.0
    if TEST == 'seq': ts = sorted(set([round(a + (b - a) * f, 2) for i, (n_, a) in enumerate(CUTS) for b in [CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR] for f in (0.15, 0.6)]))
    else: ts = [round(float(x) * k_, 4) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)) for x in ts]
    if os.environ.get('SZ') == 'full':
        for x, im in zip(ts, ims): im.save(f'test_lf_{x:.2f}.png')
    ims = [im.resize((tw_, th), Image.LANCZOS) for im in ims]
    per = int(os.environ.get('PER', '10')); rows = (len(ims) + per - 1) // per; shp = Image.new('RGB', (min(per, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per) * (tw_ + 2), (i // per) * (th + 18))); dd.text(((i % per) * (tw_ + 2) + 4, (i // per) * (th + 18) + th + 3), f'{x:.2f} {x / 1.2:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_lf.png')); print('test written', DUR, round(DUR / 1.2, 2), SEQS); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.2, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=(CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR), action=nm) for i, (nm, a) in enumerate(CUTS)],
          texts=lambda: [('hud', s, 10) for s in TX['cov']])

# ======================= asset previews =======================
ASSET = os.environ.get('ASSET')
def _asset_shot(layers, cp, tg, fv, L=None, amb=0.45, sky=True):
    R = Renderer(W, H, fog=(150, 196, 238) if sky else (14, 16, 26)); cam = Camera.look(tuple(cp), tuple(tg))
    L = L or [((1.5, 3.0, -3.0), (255, 248, 230), 2.2), ((-2.5, 1.5, 1.0), (170, 190, 240), 0.8)]
    img, vi, zb = zrender(R, cam, layers, L, fov=fv, fog_start=20, fog_end=80, ambient=amb, return_z=True)
    a = look.outline(np.asarray(img).astype(np.float32), zb)
    return post.ps1(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), levels=6)
if ASSET and __name__ == '__main__':
    floor = hd.bx((0, -0.05, 0), np.eye(3), (12, 0.05, 12), (150, 150, 160)); ims = []
    if ASSET == 'lumi':
        P = lumi_p(brow=-0.3, eyes='half', mouth='neutral', lh=(-0.12, 1.0, 0.3), rh=(0.12, 1.0, 0.3), lgrip=0.6, rgrip=0.6)
        for yaw, cp, tg, fv in ((0.0, (0.0, 0.0, 0.7), (0.0, 0.0, 0.0), 34), (0.8, (0.0, 0.02, 0.5), (0.0, 0.0, 0.0), 30), (PI, (0.0, 0.0, -0.7), (0.0, 0.0, 0.0), 34), (0.0, (0.0, 0.07, 0.28), (0.0, 0.07, 0.0), 30)):
            ims.append(_asset_shot([lumi_layers(P, V((0, 0, 0)), yaw=yaw, flap=0.3, s=LS)], cp, tg, fv))
    elif ASSET == 'office':
        for t_, cp, tg, fv in ((S_OFF + 0.8, (0.55, 0.48, -0.95), (0.0, 0.3, -0.05), 38), (S_OFF + 1.6, (0.4, 0.4, -0.62), (0.0, 0.28, 0.2), 38)):
            Q, P = office_world(t_); ims.append(_asset_shot([Q], cp, tg, fv, L=[((0.5, 1.2, -1.2), (255, 244, 220), 1.6), ((-1.0, 0.8, -0.6), (170, 200, 255), 0.7)]))
    elif ASSET == 'axe':
        g, d, f = axe_frame(math.radians(60), V((0, 0, 0)))
        for cp, tg, fv in (((0.6, 1.8, -3.5), (0.0, 1.8, 0.0), 40), ((2.0, 2.2, -1.2), (0.0, 1.9, 0.0), 36)):
            ims.append(_asset_shot([floor, axe(g, d, f)], cp, tg, fv))
    elif ASSET == 'cast':
        for t_, cp, tg, fv in ((0.3, (0.0, 1.0, -1.5), (0.2, 1.2, 0.0), 40),):
            pass
    out = Image.new('RGB', (W * S * len(ims) // 2, H * S // 2))
    for i, im in enumerate(ims): out.paste(im.resize((W * S // 2, H * S // 2), Image.NEAREST), (i * W * S // 2, 0))
    out.save(f'test_lf_{ASSET}.png'); print('written'); sys.exit()

# ======================= AUDIO =======================
def build_audio(path):
    import soundfile as _sf
    s = Sound(DUR, loop=False, seed=77); sr = s.sr; n = s.n; t = s.t
    BED = np.zeros(n); FX = np.zeros(n); MUS = np.zeros(n)
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    def tone(t0, m, d, v, dec=3.0, att=0.005, glide=0.0, buf=None, harm=(1.0,)):
        f = 440 * 2 ** ((m - 69) / 12); tt = s.T(d); fr_ = f * (1 + glide * tt / d); ph = np.cumsum(fr_) / sr
        x = sum(a * np.sin(2 * np.pi * ph * (k + 1)) for k, a in enumerate(harm)); put(FX if buf is None else buf, x * np.minimum(1, tt / att) * np.exp(-tt * dec), t0, v)
    def nb(t0, d, lo, hi, v, seed, shape=2, buf=None): put(FX if buf is None else buf, s.filt_short(s.noise(d, seed), lo=lo, hi=hi) * np.sin(np.pi * s.T(d) / d) ** shape, t0, v)
    def thud(t0, f=60, v=0.1, d=0.3, buf=None): tt = s.T(d); put(FX if buf is None else buf, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 9), t0, v)
    def whoosh(t0, d, v, seed, lo=300, hi=2600): tt = s.T(d); put(FX, s.filt_short(s.noise(d, seed), lo=lo, hi=hi) * np.sin(np.pi * tt / d) ** 1.5 * (tt / d), t0, v)
    def mask(a, b, r=0.15): return np.clip(np.minimum((t - a) / r, (b - t) / r), 0, 1)
    def ding(t0, m, v=0.02): tone(t0, m, 0.9, v, dec=5.5, harm=(1.0, 0.5, 0.25, 0.12))
    # slow-mo boss drums (open), office bells + chiptune, dive build, silence in the bullet time, the sting, the power-up, the hit, the office jingle
    x = 0.0; k = 0
    while x < S_OFF: thud(x, 52, 0.18, 0.7, buf=MUS); nb(x, 0.1, 70, 300, 0.04, 100 + k, 1, buf=MUS); x += 0.7 + 0.1 * k; k += 1
    MUS *= 1 - 0.0 * mask(0, 1)
    for i in range(110):                                                         # 300 bells: layered dings, denser and then a rhythm
        tb_ = S_OFF + 0.05 * i + 0.03 * hsh(i, 3)
        if tb_ >= S_DIVE: break
        ding(tb_, 84 + int(12 * hsh(i, 4)), 0.006 + 0.008 * hsh(i, 5))
    for i in range(int((S_DIVE - S_OFF) / 0.29)):                               # stamp thumps
        thud(S_OFF + 0.29 * i, 130, 0.07, 0.1)
    tone(S_OFF + 0.2, 60, 1.5, 0.004, dec=2.0, buf=MUS, harm=(1.0, 0.5))
    ar = [60, 64, 67, 72, 67, 64]
    for i in range(int((S_DIVE - S_OFF) / 0.25)): tone(S_OFF + 0.25 * i, ar[i % 6] + 12, 0.18, 0.008, dec=14, buf=MUS, harm=(1.0, 0.35))
    # the dive: a rising whoosh, the sonic boom ring, the bird squawk, the tower bonk
    for tb_, bx_, bz_ in BEAMS: tone(tb_, 96, 0.6, 0.03, dec=4, harm=(1.0, 0.5, 0.3)); nb(tb_, 0.3, 300, 4000, 0.05, 260, 1)
    tone(WZ_T - 0.15, 70, 0.4, 0.03, dec=3, glide=-0.5, harm=(1.0, 0.6)); whoosh(WZ_T - 0.3, 0.6, 0.07, 261, 300, 3000)
    whoosh(S_DIVE, S_BUL - S_DIVE, 0.09, 201, 200, 3000); thud(S_DIVE + 0.1, 45, 0.3, 0.9); nb(S_DIVE + 0.1, 0.4, 100, 2000, 0.12, 202, 0.6)
    tb_ = TB; tt_ = TT
    tone(tb_, 88, 0.25, 0.04, dec=6, glide=-0.4, harm=(1.0, 0.6)); nb(tb_, 0.12, 800, 4000, 0.06, 203, 0.5)
    thud(tt_, 110, 0.25, 0.3); tone(tt_, 96, 0.5, 0.025, dec=6, harm=(1.0, 0.7, 0.4)); nb(tt_, 0.1, 600, 5000, 0.1, 204, 0.5)
    for k_ in range(5): tone(S_BIRD + 0.2 + 0.2 * k_, 78 + 3 * k_, 0.12, 0.012, dec=12)
    # the bullet time: a low drone, everything else muted; the two tickets ping in order
    MUS *= 1 - 0.9 * mask(S_BUL, S_BOSS, 0.15)
    tone(S_BUL, 33, S_BOSS - S_BUL, 0.02, dec=0.0, harm=(1.0, 0.5, 0.3))
    tone(T_TICK_B, 88, 0.3, 0.03, dec=5, harm=(1.0, 0.5)); tone(T_TICK_K, 95, 0.3, 0.03, dec=5, harm=(1.0, 0.5))
    whoosh(T_SPIN, 0.35, 0.06, 211, 400, 3500)
    # the heal: a sting + glitter, the boss swells + roars
    tone(T_STAR, 100, 0.3, 0.03, dec=8, harm=(1.0, 0.4)); nb(T_STAR, 0.3, 4000, 9000, 0.03, 212, 1)
    thud(T_FULL, 45, 0.3, 1.0); tone(T_FULL, 41, 1.4, 0.05, dec=2, harm=(1.0, 0.6, 0.4)); nb(T_FULL + 0.05, 0.9, 80, 900, 0.14, 213, 1)
    for k_ in range(6): tone(T_FULL + 0.1 * k_, 60 + 4 * k_, 0.3, 0.012, dec=8, harm=(1.0, 0.5))
    # the beat: the stopwatch ticks to zero, the slow motion ends, the axe thunks into the shield, ringing
    for k_ in range(6): nb(T_ZERO - 0.5 + 0.08 * k_, 0.03, 1800, 6000, 0.04, 220 + k_, 1)
    whoosh(T_ZERO, T_HIT - T_ZERO + 0.1, 0.1, 221, 150, 2500)
    thud(T_HIT, 70, 0.45, 0.6); nb(T_HIT, 0.4, 100, 1200, 0.14, 222, 1); tone(T_HIT, 83, 1.3, 0.04, dec=3.5, harm=(1.0, 0.6, 0.35)); nb(T_HIT, 0.15, 2500, 8000, 0.07, 223, 0.6)
    # the overtime: stars "shing", the power-up arpeggio, glass cracks, the burst
    for i in range(14): tone(T_FIRE[0] + i * 0.065, 84 + (i % 7), 0.2, 0.014, dec=14, harm=(1.0, 0.4))
    for i in range(10): tone(T_FIRE[0] + 0.1 * i, 60 + 3 * i, 0.4, 0.014, dec=5, buf=MUS, harm=(1.0, 0.5, 0.3))
    for k_ in range(5): nb(T_OVERFILL + 0.06 * k_, 0.05, 2500, 9000, 0.05, 230 + k_, 0.6)
    thud(T_BOOM, 50, 0.3, 0.7); nb(T_BOOM, 0.5, 2000, 10000, 0.1, 240, 0.8)
    for k_ in range(14): tone(T_BOOM + 0.03 * k_, 90 + int(10 * hsh(k_, 6)), 0.2, 0.012, dec=12)
    # the finale: the swing, the boss leaves, the gate boom, the chair flop, the new bell
    nb(S_YANK, 0.25, 800, 4000, 0.07, 270, 1); tone(S_YANK, 90, 0.3, 0.03, dec=8, harm=(1.0, 0.6)); whoosh(S_YANK + 0.1, 0.4, 0.05, 271, 300, 2500)
    nb(S_END + 1.5, 0.5, 400, 2500, 0.035, 272, 1); tone(S_END + 2.0, 69, 0.6, 0.012, dec=3); ding(S_END + 0.1, 84, 0.015)
    whoosh(S_SWING + 0.05, 0.3, 0.14, 250, 150, 2600); thud(S_SWING + 0.3, 45, 0.45, 0.7); nb(S_SWING + 0.3, 0.35, 80, 900, 0.14, 251, 1); tone(S_SWING + 0.3, 83, 0.6, 0.04, dec=5, harm=(1.0, 0.6, 0.35))
    nb(T_FLY[0] + 0.4, 0.9, 200, 3000, 0.07, 252, 1.2); thud(T_FLY[1] - 0.2, 40, 0.35, 0.9)
    for k_ in range(5): tone(T_FLY[1] - 0.5 + 0.09 * k_, 76 + 4 * k_, 0.4, 0.02, dec=6, harm=(1.0, 0.5))
    if CTA.on: put(FX, cta.chime(sr), CTA.t0, 1.0)
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        f_ = os.path.join(TTS_DIR, 'lf', f'{k_}.wav')
        if not os.path.exists(f_): continue
        a, ar_ = _sf.read(f_); a = a if a.ndim == 1 else a.mean(1)
        a = np.interp(np.arange(int(len(a) * sr / ar_)) / sr, np.arange(len(a)) / ar_, a)
        spk = SCR.get('spk', {}).get(k_, 'N')
        if spk == 'B': a = a + 0.5 * s.filt_short(a, hi=400)
        act = np.abs(a) > 0.02 * np.abs(a).max(); a = a * (0.12 / np.sqrt((a[act] ** 2).mean())); put(NB, a, t0); wins.append((t0, t0 + len(a) / sr))
    gd = duck_envelope(n, sr, wins, -8.0, 0.05, 0.25) if wins else np.ones(n)
    bed = BED * gd + MUS * (0.55 + 0.45 * gd); fx = FX * (0.7 + 0.3 * gd)
    L = bed + fx; R_ = np.roll(bed, 700) + np.roll(fx, 200)
    pk = max(np.abs(L).max(), np.abs(R_).max()); gv = (pk * 1.6 / np.abs(NB).max()) if np.abs(NB).max() > 0 else 0.0
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.2, length=1.6, decay=3.0)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'levelup_fairy.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'lf')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.4, grain=1.4, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
