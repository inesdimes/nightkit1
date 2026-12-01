"""WHY DO BOSSES WAIT WHILE YOU HEAL? (Insert Disc 2, 1 Dec 2026) ~33 s final (x1.2 after), nightkit HD, 9:16. Brief: briefs/boss_waits.md.
Rule: the boss owns the only potion shop in the kingdom. Every potion a hero drinks is money for him, so he freezes mid-swing while
the hero heals and never lets a paying hero die. Narrator = his goblin accountant (ledger + glasses) behind a pillar.
Beats: frame 0 frozen mid-swing over the drinking hero -> "honor" (polite nod) -> record scratch, whip to the goblin: "It's business"
-> tape flashback LAST WEEK: the shop, a shopkeeper in a huge hat + fake moustache sells 99 potions, the wind lifts the hat: HORNS
-> back: POTION x0, HP 1, the boss raises his sword (we expect the kill) -> wordless beat (hero -> ledger -> sword) -> he swings and
"drops" a potion ("Oops.") -> the loot flies to the hero -> "Take your time." frozen mid-swing again, ITEMS -> drink = frame 0.
First video built on nightkit/fx.py + sfx.py (heal, popnum, coins, freeze, tape, zoom_punch, speed_lines, vignette/heartbeat, pillar).
Reuses: final_boss arena, never_attack's HD boss + series knight, loading_tips goblin look. New: shop set, hat + moustache, ledger, potion UI.
Voices: tools/tts/bh.py (Enes's clone).  Render:  python tools/render_seq.py examples/boss_waits.py --prefix bh --seqs s1,s2,s3,s4,s5 / --master <out>
Stills: TEST=seq python examples/boss_waits.py -> test_bh.png  (TEST=1.0,2.0 = build seconds)"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera, box, tiled_plane, wall_region
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font, fx, sfx
import dragon_taxes as dtx
import final_boss as FB
import never_attack as NA

W, H, S = 270, 480, 4
PI = math.pi; V = np.array; FPS = 24
sm = motion.smooth
hsh, lerp, lerp3 = dtx.hsh, dtx.lerp, dtx.lerp3
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def win(t, a, b, r=0.25): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def nz(v): v = V(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def grip_pt(P, key, off=0.075, lift=0.03): return P['_' + key + 'wrist'] + P['_' + key + 'dir'] * off + P['_' + key + 'palm'] * lift
def F(x): return round(x * 1.2, 4)
SUB_LANG = os.environ.get('SUB_LANG', 'en'); TRL = SUB_LANG == 'tr'

# =====================================================================================================================
#                                                      TIMELINE (build seconds; the master is x1.2)
# =====================================================================================================================
from nightkit.audio import Sound, duck_envelope
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'bh', 'script.json'), encoding='utf-8'))
KEYS = ['%02d' % i for i in range(0, 11)]
LEAD = {'00': 0.35, '02': 0.55, '03': 0.6, '07': 0.55, '08': 3.3, '10': 0.75}
GAP = {'00': 0.3, '01': 0.12, '02': 0.35, '03': 0.25, '04': 0.2, '05': 0.3, '06': 1.0, '07': 0.35, '08': 0.6, '09': 0.35, '10': 1.25}
def _lines():
    t = 0.0; out = []
    for k in KEYS:
        t += LEAD.get(k, 0.0); out.append((k, round(t, 3))); t += SCR['dur'][k] + GAP[k]
    return out, t
LINES, _T_END = _lines(); T0 = dict(LINES)
def tend(k): return T0[k] + SCR['dur'][k]
def ws(k, i): s_ = SCR['sent'][k]; return T0[k] + s_[min(i, len(s_) - 1)][0]
def we(k, i): s_ = SCR['sent'][k]; return T0[k] + s_[min(i, len(s_) - 1)][1]
def wt(k, word):
    """start time of a word (script words from word_times.py), fallback the line middle"""
    for a, b, w in SCR.get('words', {}).get(k, []):
        if word.lower() in w.lower(): return T0[k] + a
    return 0.5 * (T0[k] + tend(k))
# beats
T_DRINK = (0.55, 1.45)                                     # frame 0: the hero drinks (bottle at the chin), heal pops on 1.45
T_HEAL0 = 1.45
T_NOD = (T0['01'] + 0.1, tend('01') + 0.1)                 # the frozen boss nods politely
T_SCRATCH = tend('01') + 0.12                              # record scratch: freeze look, then the whip to the goblin
T_WHIP = T_SCRATCH + 0.3
T_TICK = wt('02', 'business') + 0.1                        # POTIONS SOLD 311 -> 312 + coins
T_TAPE = (T0['03'] - 0.45, tend('06') + 0.75)              # LAST WEEK flashback
T_SELL = (T0['04'] + 0.2, T0['04'] + 1.4)                  # the shopkeeper slides the crate of potions, the hero pays (-999 GOLD)
T_HAT = (wt('06', 'owns') - 0.2, wt('06', 'owns') + 0.75) # wind lifts the hat: HORNS
T_EMPTY = T0['07'] - 0.25                                  # back in the arena: ITEMS -> POTION x0 (buzzer)
T_RAISE = (tend('07') - 0.2, tend('07') + 0.35)            # the boss heaves the sword up for the kill
T_BEAT = (tend('07') + GAP['07'], T0['08'] - 1.0)          # wordless beat: hero -> ledger -> sword, a sweat drop
T_SWING = (T0['08'] - 1.0, T0['08'] - 0.55)                # he swings... and stops halfway
T_DROP = T0['08'] - 0.5                                    # a potion pops off his belt
T_LOOT = (T_DROP + 0.75, T_DROP + 1.5)                     # it floats up and flies into the hero's hand
T_IOU = wt('09', 'later')                                  # 313 + IOU in the ledger
T_RAISE2 = (T0['10'] - 0.7, T0['10'] - 0.15)               # the sword up again, frozen
T_MENU = (tend('10') + 0.1, tend('10') + 0.75)             # ITEMS -> POTION x1
DUR = round(tend('10') + GAP['10'], 3); N = int(round(DUR * FPS))
T_DRINK2 = (DUR - 0.5, DUR)                                # the bottle comes up to the chin = frame 0
def fr(x): return int(round(x * FPS))
CUTS = [('open', 0.0), ('bow', T0['01'] - 0.1), ('ledger', T_WHIP), ('shop', T_TAPE[0]), ('empty', T_TAPE[1]), ('beat', T_BEAT[0]),
        ('drop', T_SWING[0] - 0.05), ('loop', T0['10'] - 0.85)]
SEQS = [('s1', 0, fr(CUTS[3][1])), ('s2', fr(CUTS[3][1]), fr(CUTS[4][1])), ('s3', fr(CUTS[4][1]), fr(CUTS[6][1])),
        ('s4', fr(CUTS[6][1]), fr(CUTS[7][1])), ('s5', fr(CUTS[7][1]), N)]
_CN = [n for n, _ in CUTS]
def scene(t):
    nm = CUTS[0][0]
    for n_, a in CUTS:
        if t >= a: nm = n_
    return nm
def cut_end(nm): i = _CN.index(nm); return CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR
def talking(t, key):
    if key not in T0: return 0.0
    for a, b, _ in SCR['sent'][key]:
        if T0[key] + a <= t < T0[key] + b: return 0.5 + 0.5 * math.sin((t - T0[key]) * 17.0)
    return 0.0
def per(t, cyc, ph=0.0): return math.sin(2 * PI * cyc * t / DUR + ph)          # periodic in DUR: the loop is seamless
def hero_hp(t):
    if t < T_HEAL0: return 1
    if t < T_EMPTY: return 51
    if t < T_DRINK2[0]: return 1
    return 1
def sold(t):
    if t < T_TICK: return 311
    if t < T_IOU: return 312
    return 313

# =====================================================================================================================
#                                                      CAST + PROPS
# =====================================================================================================================
B_STAND = NA.B_STAND; BYAW = PI
K_POS = (-0.55, 0.0, 13.75); K_YAW0 = 2.55                # frame 0: front-left, turned 3/4 to the lens, drinking
GOB_POS = (-4.85, 0.0, 13.25); GOB_YAW = 2.3              # peeking out from the right side of the left pillar (x=-5.6, z=14)
GOB_SKIN = (124, 166, 78)
GOB = hd.spec(h=1.05, build=0.95, skin=GOB_SKIN, hair=GOB_SKIN, hair_style='bald', eye=(236, 196, 60), brow=hd.shade(GOB_SKIN, 0.55),
              lip=hd.shade(GOB_SKIN, 0.7), tunic=(70, 60, 96), tunic2=(56, 48, 78), sleeves='long', skirt=0.16, pants=(60, 52, 70),
              boots=(60, 44, 32), belt=(70, 50, 32), buckle=(220, 190, 90))
RED_P = (226, 44, 54); BONE = (240, 236, 220)
def potion_q(base, axis, scale=1.25, fill=1.0, up=(0, 0, 1.0)):
    """the red healing flask along `axis` (bottom -> cork) + a small white skull label (the plant)"""
    d = nz(axis); u = nz(np.cross(V(up, float), d)) if abs(float(np.dot(nz(up), d))) < 0.95 else nz(np.cross((1.0, 0, 0), d)); w = np.cross(d, u)
    R = np.column_stack([u, d, w]); Q = hd.potion(tuple(base), R, liquid=RED_P, fill=fill, scale=scale)
    Q += hd.decal(tuple(V(base, float) + d * 0.05 * scale + w * 0.051 * scale), tuple(w), tuple(d), 0.032 * scale, 0.034 * scale, BONE, lift=0.003)
    for sd in (1, -1): Q += hd.decal(tuple(V(base, float) + d * 0.054 * scale + u * sd * 0.007 * scale + w * 0.052 * scale), tuple(w), tuple(d), 0.008 * scale, 0.009 * scale, (30, 20, 24), lift=0.005)
    return [q for q in Q if q]
def hat_q(P, lift=0.0, tilt=0.0):
    """the shopkeeper's huge brown hat (wide brim + tall crown) sitting OVER the horns"""
    hc = V(P['_head'], float); RH = P['_RH']; k = P['_hk']; R = RH @ hd.Rx(-tilt) @ hd.Rz(0.6 * tilt)
    o = hc + RH @ V((0, 0.105 * k, -0.02 * k)) + V((0, lift, 0)) + RH @ V((0, 0, -0.5 * lift))
    BR = (120, 82, 50); BD = (92, 62, 38); BAND = (60, 40, 30)
    Q = hd.lathe(tuple(o), R, [(0.0, 0.0), (0.34 * k, 0.0), (0.36 * k, 0.02 * k), (0.0, 0.025 * k)], 18, BR, colfn=lambda i, j: BD if j == 1 else BR)
    Q += hd.lathe(tuple(o + R @ V((0, 0.02 * k, 0))), R, [(0.2 * k, 0.0), (0.205 * k, 0.05 * k), (0.19 * k, 0.24 * k), (0.12 * k, 0.29 * k), (0.0, 0.3 * k)], 16, BR,
                  colfn=lambda i, j: BAND if j == 0 else BR)
    return [q for q in Q if q]
def moustache_q(P):
    hc = V(P['_head'], float); RH = P['_RH']; k = P['_hk']; Q = []
    def L(x, y, z): return hc + RH @ V((x * k, y * k, z * k))
    for sd in (1, -1):
        Q += hd.limb(tuple(L(sd * 0.008, -0.045, 0.1)), tuple(L(sd * 0.06, -0.05, 0.092)), 0.016 * k, 0.012 * k, (70, 46, 30), n=6, m=1)
        Q += hd.limb(tuple(L(sd * 0.06, -0.05, 0.092)), tuple(L(sd * 0.11, -0.085, 0.07)), 0.012 * k, 0.003 * k, (70, 46, 30), n=6, m=1)
    return [q for q in Q if q]
def boss_q(P, shop=False, hat=(0.0, 0.0)):
    Q = NA.boss(P)
    hc = V(P['_head'], float); RH = P['_RH']; k = P['_hk'] if '_hk' in P else 1.0
    RW = P['_RW']; ch = V(P['_chest'], float)                                                     # white skull emblem on the chest (the plant)
    Q += hd.decal(tuple(ch + RW @ V((0, 0.07, 0.21))), tuple(RW @ V((0, 0, 1.0))), tuple(RW @ V((0, 1.0, 0))), 0.075, 0.08, BONE, lift=0.006)
    for sd in (1, -1): Q += hd.decal(tuple(ch + RW @ V((sd * 0.017, 0.078, 0.21))), tuple(RW @ V((0, 0, 1.0))), tuple(RW @ V((0, 1.0, 0))), 0.02, 0.022, (30, 20, 24), lift=0.009)
    if shop: Q += moustache_q(P) + hat_q(P, *hat)
    return [q for q in Q if q]
def goblin_q(P):
    P['head_scale'] = 1.32; Q = hd.human(GOB, P)
    hc = V(P['_head'], float); RH = P['_RH']; k = P['_hk']; sk = GOB_SKIN
    def L(x, y, z): return hc + RH @ V((x * k, y * k, z * k))
    for sd in (1, -1):                                                                             # pointed ears
        b0 = L(sd * 0.082, 0.035, -0.012); b1 = L(sd * 0.082, -0.03, 0.008); tp = L(sd * 0.235, 0.075, -0.05)
        for pts in ([b0, b1, tp], [b1, b0, tp]):
            q = hd.face(pts, sk if pts[0] is b0 else hd.shade(sk, 0.85))
            if q: Q.append(q)
        c = L(sd * 0.04, 0.012, 0.104)                                                             # round glasses
        Q += hd.lathe(tuple(c), RH @ hd.Rx(PI / 2), [(0.03 * k, 0.0), (0.036 * k, 0.0), (0.036 * k, 0.006 * k), (0.03 * k, 0.006 * k)], 12, (230, 190, 80), cap0=False, cap1=False)
    Q += hd.limb(tuple(L(-0.006, 0.014, 0.108)), tuple(L(0.006, 0.014, 0.108)), 0.004 * k, 0.004 * k, (230, 190, 80), n=4, m=1)
    Q += hd.limb(tuple(L(0, -0.012, 0.094)), tuple(L(0, -0.034, 0.168)), 0.017 * k, 0.006 * k, hd.shade(sk, 0.96), n=7, m=1)   # long nose
    return [q for q in Q if q]
def ledger_q(P):
    """the fat ledger held open in the left hand, a quill in the right"""
    g = grip_pt(P, 'l', 0.06, 0.0); R = hd.Ry(P['yaw']) @ hd.Rx(-0.9)
    Q = hd.bx(tuple(g + hd.Ry(P['yaw']) @ V((0.08, 0.02, 0.04))), R, (0.13, 0.012, 0.09), (110, 40, 40))
    Q += hd.bx(tuple(g + hd.Ry(P['yaw']) @ V((0.08, 0.035, 0.04))), R, (0.12, 0.006, 0.085), (236, 226, 196))
    q0 = grip_pt(P, 'r', 0.04, 0.0); Q += hd.limb(tuple(q0 - V((0, 0.03, 0))), tuple(q0 + V((0.02, 0.16, -0.02))), 0.006, 0.012, (240, 240, 236), n=5, m=1)
    return [q for q in Q if q]
def coin_chest_q():
    c = V((-4.3, 0.0, 13.8)); Q = box(c[0] - 0.28, c[0] + 0.28, 0, 0.34, c[2] - 0.2, c[2] + 0.2, (110, 70, 40)) + box(c[0] - 0.3, c[0] + 0.3, 0.12, 0.17, c[2] - 0.22, c[2] + 0.22, (200, 170, 80))
    Q += box(c[0] - 0.24, c[0] + 0.24, 0.34, 0.4, c[2] - 0.16, c[2] + 0.16, (250, 206, 70), emit=True)
    return Q

# ---------------------------------------------------------------------- the potion shop (built at x = 40, away from the arena)
SX = 40.0
def shop_static():
    Q = []
    wood = lambda i, j: (120, 86, 56) if (i + j) % 2 else (108, 76, 50)
    Q += tiled_plane(SX - 4, SX + 4, -3, 6, 0.0, 0.8, wood)
    Q += wall_region('z', 4.0, SX - 4, SX + 4, 0, 4, 0.8, 0.6, lambda i, j, y: (150, 120, 90) if (i + j) % 2 else (140, 110, 82), facing=-1)
    Q += wall_region('x', SX - 3.0, -3, 6, 0, 4, 0.8, 0.6, lambda i, j, y: (146, 116, 86) if (i + j) % 2 else (136, 106, 78), facing=-1)
    Q += wall_region('x', SX + 3.0, -3, 6, 0, 4, 0.8, 0.6, lambda i, j, y: (146, 116, 86) if (i + j) % 2 else (136, 106, 78))
    Q += box(SX - 1.6, SX + 1.6, 0, 1.0, 1.15, 1.75, (130, 84, 48)) + box(SX - 1.7, SX + 1.7, 1.0, 1.08, 1.1, 1.8, (160, 110, 64))   # counter
    for row, y in enumerate((1.6, 2.3, 3.0)):                                                     # shelves of red potions
        Q += box(SX - 2.4, SX + 2.4, y - 0.05, y, 3.55, 3.95, (100, 66, 40))
        for i in range(11):
            x = SX - 2.2 + i * 0.44 + 0.08 * (row % 2)
            Q += potion_q((x, y, 3.75), (0, 1.0, 0), scale=1.6, fill=0.9)
    # sign: POTIONS + the skull (drawn on the board as decals)
    Q += box(SX - 1.1, SX + 1.1, 3.25, 3.85, 3.4, 3.48, (60, 40, 30))
    sk = V((SX - 0.75, 3.55, 3.39)); n = (0, 0, -1.0)
    Q += hd.decal(tuple(sk), n, (0, 1.0, 0), 0.28, 0.3, BONE, lift=0.004)
    for sd in (1, -1): Q += hd.decal(tuple(sk + V((sd * 0.06, 0.03, 0))), n, (0, 1.0, 0), 0.07, 0.08, (40, 24, 24), lift=0.008)
    Q += hd.decal(tuple(sk + V((0, -0.11, 0))), n, (0, 1.0, 0), 0.16, 0.05, (40, 24, 24), lift=0.008)
    Q += [q for q in hd.decal((SX + 0.2, 3.55, 3.39), n, (0, 1.0, 0), 1.0, 0.36, (236, 196, 80), lift=0.004) if q]
    return [q for q in Q if q]
SHOP = shop_static()
CRATE0 = V((SX + 0.0, 1.08, 1.45))
def potion_crate(t):
    """the crate of 99 potions sliding across the counter to the hero"""
    u = sm(seg01(t, *T_SELL)); c = CRATE0 + V((0, 0, -0.35 * u))
    Q = box(c[0] - 0.34, c[0] + 0.34, c[1], c[1] + 0.22, c[2] - 0.22, c[2] + 0.22, (150, 104, 60))
    for i in range(4):
        for j in range(2): Q += potion_q((c[0] - 0.24 + i * 0.16, c[1] + 0.16, c[2] - 0.09 + j * 0.18), (0, 1.0, 0), scale=1.1)
    return Q
def gold_sack(t):
    """the hero's gold sack on the counter (pays), it shrinks away into the shopkeeper's side"""
    u = sm(seg01(t, T_SELL[0] + 0.4, T_SELL[1])); c = V((SX - 0.75, 1.08, 1.3)) + V((0.1, 0, 0.35)) * u; s = 1 - 0.4 * u
    return hd.ellip(tuple(c + V((0, 0.12 * s, 0))), np.eye(3), (0.13 * s, 0.13 * s, 0.12 * s), 10, 6, (150, 120, 70)) + hd.ellip(tuple(c + V((0, 0.26 * s, 0))), np.eye(3), (0.04, 0.04, 0.04), 6, 4, (120, 90, 50))

# =====================================================================================================================
#                                                      POSES
# =====================================================================================================================
def boss_frozen(t, look_=(0.0, -0.35)):
    """mid-swing overhead, FROZEN (no cape sway): the frame-0 boss"""
    P = dict(base=B_STAND, yaw=BYAW, eyes='open', mouth='grit', brow=0.9, lean=0.08, cape_sway=0.0, look=look_, head=(0.0, -0.12, 0.0))
    P['rh'] = (0.34, 2.3, 0.3); P['rgrip'] = 0.95; P['rpalm'] = (-1.0, 0.0, 0.0); P['_sword'] = nz((0.3, 0.92, 0.25))
    P['lh'] = (-0.36, 1.3, 0.42); P['lgrip'] = 0.9; P['lpalm'] = (0.0, 0.0, 1.0)
    return P
def boss_threat(t):
    P = NA.boss_frame0(t); P['cape_sway'] = 0.15 * per(t, 7); P['_sword'] = nz((-0.75, -0.45, 0.5)); return P      # aimed low, away from the hero (clearance)
def boss_pose(t):
    sc = scene(t)
    if sc in ('open', 'ledger'):
        return boss_frozen(t)
    if sc == 'bow':
        P = boss_frozen(t); n = win(t, *T_NOD, r=0.3)                                             # a polite nod, still frozen mid-swing
        P['head'] = (0.0, -0.12 - 0.28 * n, 0.0); P['eyes'] = 'half' if n > 0.4 else 'open'; P['mouth'] = 'smile' if n > 0.3 else 'grit'; P['brow'] = lerp(0.9, -0.3, n)
        P['look'] = (0.15 * n, -0.35 - 0.3 * n)                                                    # his eyes follow the bottle
        return P
    if sc == 'empty':
        P = boss_threat(t); u = sm(seg01(t, *T_RAISE))
        if u > 0:
            F0 = boss_frozen(t)
            for k_ in ('rh', 'lh'): P[k_] = lerp3(P[k_], F0[k_], u)
            P['_sword'] = nz(lerp3(P['_sword'], F0['_sword'], u)); P['lpalm'] = F0['lpalm'] if u > 0.5 else P['lpalm']; P['lgrip'] = 0.9
            P['mouth'] = 'grit'; P['brow'] = 0.9; P['cape_sway'] = 0.15 * per(t, 7) * (1 - u)
        return P
    if sc == 'beat':
        P = boss_frozen(t); u = seg01(t, *T_BEAT); P['mouth'] = 'neutral'; P['brow'] = 0.2; P['eyes'] = 'open'
        # hero (HP 1) -> the goblin's ledger -> his own sword. Eye offsets stay small (v1: look -0.85 slid the iris out of the eye,
        # Enes 1 Dec); the head turn carries the rest, and every change is blended over 0.15 s
        K_ = [(0.0, (0.2, -0.4), (0.12, -0.28)), (0.36, (-0.4, -0.15), (-0.32, -0.15)), (0.69, (0.05, 0.4), (0.0, 0.08))]
        lk, hd_ = K_[0][1], K_[0][2]
        for (u0, l1, h1) in K_[1:]:
            w_ = sm(seg01(u, u0 - 0.03, u0 + 0.06)); lk = lerp3(lk, l1, w_); hd_ = lerp3(hd_, h1, w_)
        P['look'] = (float(lk[0]), float(lk[1])); P['head'] = (float(hd_[0]), float(hd_[1]), 0.0)
        if u >= 0.69: P['brow'] = -0.4
        return P
    if sc == 'drop':
        P = boss_frozen(t); sw = sm(seg01(t, *T_SWING))                                            # swings... and stops halfway
        P['rh'] = lerp3(P['rh'], (0.3, 1.75, 0.55), sw); P['_sword'] = nz(lerp3(P['_sword'], (0.05, 0.25, 1.0), sw)); P['lean'] = lerp(0.08, 0.18, sw)
        if t >= T_DROP:
            P['eyes'] = 'wide' if t < T0['08'] else 'half'; P['brow'] = -0.6; P['mouth'] = 'o'
            if talking(t, '08') > 0: P['mouth'] = 'open' if talking(t, '08') > 0.5 else 'o'
            if t >= tend('08'): P['mouth'] = 'smile'; P['eyes'] = 'half'; P['look'] = (0.6, -0.5); P['head'] = (0.2, -0.2, 0.0)
        return P
    # loop: the sword up again, frozen; "Take your time." (warm), then exactly frame 0
    P = boss_frozen(t); u = sm(seg01(t, *T_RAISE2)); D_ = boss_pose(T_RAISE2[0] - 0.01) if False else None
    MID = dict(rh=(0.3, 1.75, 0.55), sword=(0.05, 0.25, 1.0))
    P['rh'] = lerp3(MID['rh'], P['rh'], u); P['_sword'] = nz(lerp3(MID['sword'], P['_sword'], u))
    if T0['10'] - 0.1 <= t < tend('10') + 0.3:
        P['mouth'] = 'open' if talking(t, '10') > 0.5 else 'smile'; P['eyes'] = 'half'; P['brow'] = -0.5; P['head'] = (0.0, -0.22, 0.0)
    if t >= tend('10') + 0.3:
        v = sm(seg01(t, tend('10') + 0.3, DUR - 0.2)); P['head'] = (0.0, lerp(-0.22, -0.12, v), 0.0); P['brow'] = lerp(-0.5, 0.9, v)
        P['eyes'] = 'open'; P['mouth'] = 'grit' if v > 0.5 else 'smile'
    return P
def boss_shop(t):
    """the shopkeeper behind the counter: hands on the counter, pushes the crate, hat lifts on 'owns'"""
    P = dict(base=(SX, 0.0, 2.35), yaw=PI, eyes='open', mouth='smile', brow=-0.2, lean=0.12, cape_sway=0.0, look=(0.0, -0.3), head=(0.0, -0.1, 0.0))
    P['rh'] = (0.36, 1.16, 0.7); P['rgrip'] = 0.3; P['rpalm'] = (0.0, -1.0, 0.0); P['lh'] = (-0.36, 1.16, 0.7); P['lgrip'] = 0.3; P['lpalm'] = (0.0, -1.0, 0.0)
    P['_sword'] = None
    u = win(t, T_SELL[0] - 0.1, T_SELL[1] + 0.1, 0.3)
    if u > 0: P['rh'] = lerp3(P['rh'], (0.25, 1.18, 0.95), u); P['lh'] = lerp3(P['lh'], (-0.25, 1.18, 0.95), u); P['lean'] = 0.12 + 0.12 * u
    if talking(t, '05') > 0: P['mouth'] = 'open' if talking(t, '05') > 0.5 else 'smile'; P['brow'] = -0.5; P['eyes'] = 'half'
    h = win(t, *T_HAT, r=0.2)
    if h > 0.2: P['eyes'] = 'wide'; P['mouth'] = 'o'; P['brow'] = -0.7
    return P
def hat_state(t):
    h = seg01(t, *T_HAT); lift = 0.55 * math.sin(PI * min(1.0, h / 0.85)) if h < 0.85 else 0.0
    return (lift, 0.5 * math.sin(PI * min(1.0, h / 0.85)) if h < 0.85 else 0.0)
def knight_drink(t, u):
    """u 0..1: 0 = hand low with the bottle, 1 = bottle at the chin, tilted (never inside the face)"""
    P = dict(base=K_POS, yaw=K_YAW0, eyes='open', mouth='neutral', brow=0.1, lean=0.0, cape_sway=0.1 * per(t, 7, 1.0), head=(0.0, 0.05, 0.0), look=(0.0, 0.0))
    P['rh'] = lerp3((0.28, 1.05, 0.32), (0.1, 1.44, 0.34), u); P['rgrip'] = 0.85; P['rpalm'] = (-1.0, 0.0, 0.0)
    P['lh'] = (-0.3, 1.0, 0.18); P['lgrip'] = 0.6
    P['head'] = (0.0, lerp(0.05, 0.32, u), 0.0); P['eyes'] = 'half' if u > 0.7 else 'open'
    P['_pot'] = nz(lerp3((0.15, 1.0, 0.1), (-0.35, 0.55, -0.6), u)); P['_potfill'] = 1.0
    return P
def knight_pose(t):
    sc = scene(t)
    if sc in ('open', 'bow', 'ledger'):
        u = sm(seg01(t, T_DRINK[0] - 0.4, T_DRINK[0])) * (1 - sm(seg01(t, T_HEAL0, T_HEAL0 + 0.5))) if t >= 0.0 else 1.0
        if t < T_DRINK[0]: u = 1.0                                                              # frame 0: already drinking
        P = knight_drink(t, u); P['_potfill'] = max(0.0, 1 - seg01(t, 0.0, T_HEAL0))
        if t >= T_HEAL0 + 0.5: P['_pot'] = None; P['rh'] = (0.3, 1.0, 0.28); P['rgrip'] = 0.5; P['eyes'] = 'open'; P['mouth'] = 'smile'; P['head'] = (0.0, 0.25, 0.0); P['look'] = (0.0, 0.5)
        return P
    if sc == 'shop':
        P = dict(base=(SX - 0.75, 0.0, 0.6), yaw=0.35, eyes='open', mouth='smile', brow=0.4, lean=0.05, cape_sway=0.06 * per(t, 7), head=(0.0, 0.25, 0.0), look=(0.0, 0.4))
        P['rh'] = (0.22, 1.12, 0.52); P['rgrip'] = 0.4; P['rpalm'] = (0.0, -1.0, 0.0); P['lh'] = (-0.3, 1.0, 0.2); P['lgrip'] = 0.5
        if talking(t, '04') > 0: P['mouth'] = 'open' if talking(t, '04') > 0.5 else 'smile'
        if t >= T_HAT[0] + 0.15: P['eyes'] = 'wide'; P['mouth'] = 'o'; P['brow'] = -0.6
        P['_pot'] = None; return P
    P = dict(base=K_POS, yaw=0.3, eyes='wide', mouth='frown', brow=-0.6, lean=-0.06, cape_sway=0.1 * per(t, 7, 1.0), head=(0.0, 0.3, 0.0), look=(0.0, 0.5))
    P['rh'] = (0.24, 0.98, 0.18); P['rgrip'] = 0.4; P['rpalm'] = (-1.0, 0.0, 0.0); P['lh'] = (-0.26, 0.98, 0.16); P['lgrip'] = 0.5; P['lpalm'] = (1.0, 0.0, 0.0); P['_pot'] = None
    if sc == 'empty' and t < T_RAISE[0]: P['look'] = (0.0, -0.3); P['head'] = (0.0, -0.1, 0.0); P['mouth'] = 'neutral'; P['eyes'] = 'open'
    if sc == 'drop' and t >= T_LOOT[1] - 0.1:                                                     # catches the loot
        c = sm(seg01(t, T_LOOT[1] - 0.25, T_LOOT[1])); P['rh'] = lerp3(P['rh'], (0.2, 1.2, 0.32), c); P['rgrip'] = 0.85; P['_pot'] = nz((0.1, 1.0, 0.1))
        P['mouth'] = 'smile' if t > T_LOOT[1] + 0.3 else 'o'; P['eyes'] = 'open'; P['brow'] = 0.3
    if sc == 'loop':
        P['_pot'] = nz((0.1, 1.0, 0.1)); P['rh'] = (0.2, 1.2, 0.32); P['rgrip'] = 0.85; P['eyes'] = 'open'; P['brow'] = 0.0; P['mouth'] = 'neutral'
        v = sm(seg01(t, T_MENU[1], DUR - 0.05))                                                   # turns + lifts the bottle = frame 0
        if v > 0:
            F0 = knight_drink(t, v); F0['yaw'] = lerp(0.3, K_YAW0, v); F0['_potfill'] = 1.0; return F0
    return P
def goblin_pose(t):
    P = dict(base=GOB_POS, yaw=GOB_YAW, eyes='open', mouth='smile', brow=-0.4, lean=0.06, head=(0.0, 0.1, 0.0), look=(0.3, 0.1))
    P['lh'] = (-0.1, 0.7, 0.2); P['lgrip'] = 0.6; P['lpalm'] = (0.3, 1.0, 0.0)
    P['rh'] = (0.1, 0.78, 0.24); P['rgrip'] = 0.8; P['rpalm'] = (-0.5, -1.0, 0.0)
    wr = 0.02 * math.sin(t * 14) if (T_TICK - 0.3 <= t < T_TICK + 0.2 or T_IOU - 0.3 <= t < T_IOU + 0.3) else 0.0
    P['rh'] = (P['rh'][0] + wr, P['rh'][1], P['rh'][2])
    for k in ('00', '01', '02', '03', '06', '07', '09'):
        if talking(t, k) > 0: P['mouth'] = 'open' if talking(t, k) > 0.5 else 'smile'; P['look'] = (0.0, 0.0); P['head'] = (0.15, 0.12, 0.0)
    return P

# =====================================================================================================================
#                                                      CAMERA
# =====================================================================================================================
O_POS = V((0.45, 0.95, 11.85)); O_TGT = V((-0.1, 2.1, 14.4)); O_FOV = 50.0
def cam_shot(t):
    sc = scene(t); a = CUTS[_CN.index(sc)][1]; b = cut_end(sc); u = sm(seg01(t, a, b))
    if sc == 'open': return O_POS + V((-0.08, 0.04, 0.2)) * u, O_TGT, O_FOV
    if sc == 'bow': return lerp3((0.55, 1.9, 12.4), (0.5, 1.92, 12.55), u), (0.2, 2.55, 14.9), 40.0
    if sc == 'ledger':
        w = sm(seg01(t, T_WHIP, T_WHIP + 0.22))                                                  # whip pan from the boss to the pillar
        tgt = lerp3((0.2, 2.4, 14.9), (-4.9, 0.95, 13.3), w)
        return lerp3((0.4, 1.7, 12.4), (-3.95, 1.15, 12.15), w) + V((0.04, 0, 0.08)) * u, tgt, lerp(40.0, 42.0, w)
    if sc == 'shop':
        hz = win(t, T_HAT[0] - 0.05, T_HAT[1] + 0.4, 0.15)                                        # push in on the horns
        pos = lerp3((SX + 0.55, 1.8, -1.05), (SX + 0.5, 1.85, -0.85), u); tgt = V((SX - 0.25, 1.75, 2.1))
        return lerp3(pos, (SX + 0.35, 2.35, 0.2), hz * 0.7), lerp3(tgt, (SX, 2.55, 2.35), hz * 0.7), lerp(44.0, 38.0, hz)
    if sc == 'empty': return lerp3((2.7, 1.45, 12.6), (2.55, 1.5, 12.75), u), (0.0, 1.75, 14.2), 50.0
    if sc == 'beat': return lerp3((0.45, 2.55, 13.35), (0.4, 2.55, 13.5), u), (0.2, 2.6, 14.9), 30.0
    if sc == 'drop': return lerp3((2.5, 1.5, 12.2), (2.35, 1.5, 12.35), u), (-0.15, 1.6, 14.1), 52.0
    v = sm(seg01(t, a, DUR))                                                                       # loop: glide into exactly frame 0
    return lerp3((2.0, 1.45, 11.9), O_POS, v), lerp3((-0.1, 1.85, 14.2), O_TGT, v), lerp(48.0, O_FOV, v)

# =====================================================================================================================
#                                                      WORLD
# =====================================================================================================================
_PC = {}
def poses(t):
    if t not in _PC:
        if len(_PC) > 6: _PC.clear()
        sc = scene(t)
        if sc == 'shop': BP = boss_shop(t); QB = boss_q(BP, shop=True, hat=hat_state(t))
        else: BP = boss_pose(t); QB = boss_q(BP)
        KP = knight_pose(t); QK = NA.knight(KP); GP = goblin_pose(t); QG = goblin_q(GP) + ledger_q(GP)
        _PC[t] = (BP, QB, KP, QK, GP, QG)
    return _PC[t]
def loot_pos(t):
    """the dropped potion: pops off the belt, bounces, glows, then flies to the hero's hand"""
    BP = boss_pose(T_DROP); NA.boss(BP); hip = V(BP['_chest'], float) + V((0.0, -0.55, -0.25))
    land = V((0.15, 0.08, 14.15))
    if t < T_DROP: return None
    a = seg01(t, T_DROP, T_DROP + 0.45)
    if t < T_DROP + 0.45:
        p = hip + (land - hip) * a + V((0, 0.5 * math.sin(PI * a), 0)); return p, nz((math.sin(a * 9), math.cos(a * 9), 0.2))
    if t < T_LOOT[0]: return land + V((0, 0.06 * abs(math.sin((t - T_DROP) * 9)) * (1 - seg01(t, T_DROP + 0.45, T_LOOT[0])), 0)), nz((0.3, 1.0, 0))
    KP = knight_pose(T_LOOT[1]); NA.knight(KP); g = grip_pt(KP, 'r', 0.04, 0.0); u = sm(seg01(t, *T_LOOT))
    if t < T_LOOT[1]: return land + (g - land) * u + V((0, 0.6 * math.sin(PI * u), 0)), nz((0.1, 1.0, 0.1))
    return None
def world(t, cam, fov):
    sc = scene(t); BP, QB, KP, QK, GP, QG = poses(t)
    if sc == 'shop':
        layers = [SHOP, QB, potion_crate(t), gold_sack(t), QK]
        L = [((SX - 1.5, 3.4, -0.5), (255, 214, 160), 2.0), ((SX + 1.8, 2.6, 1.0), (255, 190, 120), 1.3), ((SX, 3.0, 3.0), (255, 200, 150), 0.8)]
        if T_SELL[0] + 0.5 <= t: layers.append(fx.coins(t, T_SELL[0] + 0.55, (SX - 0.6, 1.2, 1.5), n=8, life=1.0, up=1.8, spread=0.5, ground=1.08))
        return layers, L
    layers = [FB.ARENA, FB.gate_doors(0.0), FB.torches(t), QB, QK, QG, coin_chest_q()]
    if BP.get('_sword') is not None:
        g = grip_pt(BP, 'r', 0.07, 0.02); d = hd.Ry(BYAW) @ V(BP['_sword'])
        layers.append(hd.sword(tuple(g), tuple(nz(d)), BP['_rpalm'], col=(150, 150, 166), grip=(40, 30, 40), guard=NA.PGOLD, length=1.05))
    if KP.get('_pot') is not None:
        g = grip_pt(KP, 'r', 0.04, 0.0); d = hd.Ry(KP['yaw']) @ V(KP['_pot'])
        layers.append(potion_q(tuple(g - nz(d) * 0.06), tuple(d), fill=KP.get('_potfill', 1.0)))
    lp = loot_pos(t) if sc == 'drop' else None
    if lp is not None:
        layers.append(potion_q(tuple(lp[0]), tuple(lp[1])))
        if T_DROP + 0.4 <= t < T_LOOT[0] + 0.2: layers.append(fx.pillar(t, T_DROP + 0.4, (lp[0][0], 0.0, lp[0][2]), life=1.0, r=0.16, h=1.6, col=(255, 220, 110), n=6))
    if sc == 'drop': layers.append(fx.sparks(t, T_DROP, tuple(V(BP['_chest'], float) + V((0.0, -0.55, -0.25))), life=0.4, n=12, r=0.5, hot=(255, 255, 210), cool=(255, 200, 80), seed=4))
    if t < T_HEAL0 + 1.6: layers.append(fx.heal(t, T_HEAL0 - 0.05, tuple(V(K_POS) + V((0, 1.0, 0))), life=1.5, n=12, r=0.5))
    if sc == 'ledger': layers.append(fx.coins(t, T_TICK, (-4.3, 0.42, 13.8), n=7, life=1.1, up=2.0, spread=0.35, size=0.05))
    if sc == 'drop' and t >= T_IOU - 0.1: layers.append(fx.coins(t, T_IOU, (-4.3, 0.42, 13.8), n=5, life=1.0, up=1.8, spread=0.35, size=0.05, seed=3))
    L = FB.torch_lights(t, dim=0.5)
    L.append(((0.0, 4.8, 12.0), (255, 46, 36), 0.45))
    L.append(((-3.2, 3.0, 10.5), (180, 186, 220), 0.85))
    L.append(((2.5, 3.5, 16.5), (150, 90, 170), 0.75))
    L.append(((-1.6, 2.6, 11.6), (255, 214, 170), 0.45))                                         # warm key on the hero
    L.append(((-3.6, 2.2, 12.2), (255, 200, 150), 0.7))                                          # the goblin's corner
    if t < T_HEAL0 + 1.4: L.append(((-0.6, 1.7, 13.0), (110, 255, 140), 0.5 * win(t, T_HEAL0 - 0.1, T_HEAL0 + 1.4, 0.2)))
    if sc in ('beat',): L.append(((0.3, 2.7, 13.9), (255, 210, 170), 0.6))
    if lp is not None: L.append((tuple(lp[0] + V((0, 0.3, 0))), (255, 80, 80), 0.9))
    return layers, L
def frame_low(t):
    pos, tgt, fov = cam_shot(t); cam = Camera.look(tuple(pos), tuple(tgt))
    layers, L = world(t, cam, fov); shop = scene(t) == 'shop'
    R = Renderer(W, H, fog=(10, 6, 10) if not shop else (40, 28, 20))
    img, vi, zb = zrender(R, cam, layers, L, fov=fov, fog_start=9, fog_end=30, ambient=0.3 if not shop else 0.36, return_z=True)
    a = look.outline(np.asarray(img).astype(np.float32), zb)
    a = np.clip((a * np.array([1.0, 0.98, 1.05]) - 80) * 1.18 + 86, 0, 255)
    return post.ps1(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), levels=6), (R, vi)

# =====================================================================================================================
#                                                      OVERLAYS (1080 x 1920)
# =====================================================================================================================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else x
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(hp='KAHRAMAN' if TRL else 'HERO', items='EŞYALAR' if TRL else 'ITEMS', potion='İKSİR' if TRL else 'POTION',
          sold='SATILAN İKSİR' if TRL else 'POTIONS SOLD', iou='BORÇ' if TRL else 'IOU', week='GEÇEN HAFTA' if TRL else 'LAST WEEK',
          drop='BOSS DÜŞÜRDÜ: İKSİR' if TRL else 'BOSS DROPPED: POTION', gold='-999 ALTIN' if TRL else '-999 GOLD',
          cov=('BOSSLAR NEDEN', 'SEN İYİLEŞİRKEN', 'BEKLER?') if TRL else ('WHY DO BOSSES', 'WAIT WHILE', 'YOU HEAL?'))
for _s in [TX['hp'], TX['items'], TX['potion'] + ' X0', TX['sold'] + ': 313', TX['iou'], TX['week'], TX['drop'], TX['gold'], *TX['cov']]: font.check(_s)
GLD = (255, 214, 96); WHT = (246, 242, 230); RED = (230, 56, 50); GRN = (96, 236, 110)
def skull_icon(d, x, y, s=6):
    """pixel-art red flask with a white skull (the potion icon = the plant, readable on a phone)"""
    R_ = (214, 40, 50); RD = (150, 24, 34); WH = BONE; K = (30, 20, 24); CK = (150, 110, 70)
    rows = ["...CC...", "...CC...", "..GGGG..", ".RRRRRR.", "RRWWWWRR", "RRWKKWRR", "RRWWWWRR", "RRRWWRRR", ".RRRRRR.", "..DDDD.."]
    cm = {'C': CK, 'G': (200, 210, 220), 'R': R_, 'W': WH, 'K': K, 'D': RD}
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch in cm: d.rectangle([x + i * s, y + j * s, x + i * s + s - 1, y + j * s + s - 1], fill=cm[ch])
def hp_bar(d, t):
    sc = scene(t)
    if sc in ('shop', 'beat', 'ledger'): return
    hp = hero_hp(t); x0, y0 = 60, 1420
    ctext(d, f"{TX['hp']}  HP {hp}/400", y0, 6, WHT, x=x0)
    x1 = x0 + 560; yb = y0 + 64; f = hp / 400.0
    d.rectangle([x0 - 6, yb - 6, x1 + 6, yb + 34], fill=(0, 0, 0)); d.rectangle([x0, yb, x1, yb + 28], fill=(50, 20, 24))
    col = GRN if (T_HEAL0 <= t < T_HEAL0 + 0.6) else (RED if hp < 100 else (200, 190, 60))
    if hp <= 1 and int(t * 4) % 2: col = (255, 120, 110)
    d.rectangle([x0, yb, x0 + max(4, int((x1 - x0) * f)), yb + 28], fill=col)
def items_menu(d, t, count, cursor=True, x0=600, y0=300):
    w, h = 420, 220
    d.rectangle([x0 - 8, y0 - 8, x0 + w + 8, y0 + h + 8], fill=(214, 190, 120)); d.rectangle([x0, y0, x0 + w, y0 + h], fill=(16, 14, 34))
    ctext(d, TX['items'], y0 + 18, 6, GLD, x=x0 + 30)
    skull_icon(d, x0 + 40, y0 + 90, 8)
    col = RED if count == 0 else WHT
    ctext(d, f"{TX['potion']}", y0 + 96, 7, col, x=x0 + 130); ctext(d, f"X{count}", y0 + 160, 7, col, x=x0 + 130)
def ledger_ui(d, t):
    if not ((scene(t) == 'ledger' and t >= T_WHIP + 0.15) or (scene(t) == 'drop' and t >= T_IOU - 0.4)): return
    n = sold(t); s = f"{TX['sold']}: {n}"; pop = 1 - sm(seg01(t, T_TICK if n == 312 else T_IOU, (T_TICK if n == 312 else T_IOU) + 0.15))
    sc = 8 + int(round(2 * pop)); y = 300 if scene(t) == 'ledger' else 420
    d.rectangle([540 - tw(s, sc) / 2 - 30, y - 24, 540 + tw(s, sc) / 2 + 30, y + 7 * sc + 24], fill=(236, 226, 196)); ctext(d, s, y, sc, (60, 30, 30), o=0)
    if n == 313: ctext(d, '+ ' + TX['iou'], y + 7 * sc + 44, 9, RED, o=6)
def cover(d, t):
    if not (0 <= t < CUTS[1][1]): return
    sc = (9, 10, 11); y = 300; ys = []
    for i, s in enumerate(TX['cov']): ys.append(y); y += 8 * sc[i] + 22
    w = max(tw(s, c) for s, c in zip(TX['cov'], sc))
    d.rectangle([540 - w / 2 - 30, ys[2] - 14, 540 + w / 2 + 30, ys[2] + 8 * sc[2] + 18], fill=(40, 110, 50))
    for s, c, yy, col in zip(TX['cov'], sc, ys, (WHT, WHT, (255, 240, 120))): ctext(d, s, yy, c, col, o=6)
def overlays(d, t, cf):
    sc = scene(t); R, vi = cf
    def scr(p):
        q = R.project(tuple(p), vi); return None if q is None else (q[0] * S, q[1] * S)
    cover(d, t); hp_bar(d, t)
    KP = poses(t)[2]
    if sc in ('open', 'bow') and t >= 1.0:
        hp_ = scr(V(KP['_head']) + V((0, 0.25, 0)))
        if hp_: fx.popnum(d, t, T_HEAL0, '+50', hp_[0] + 60, hp_[1], GRN, life=1.0, sc=10)
    if sc == 'empty' and t >= T_EMPTY: items_menu(d, t, 0)
    if sc == 'loop' and T_MENU[0] <= t < T_MENU[1] + 0.25: items_menu(d, t, 1)
    if sc == 'shop' and t >= T_SELL[0] + 0.5:
        fx.popnum(d, t, T_SELL[0] + 0.5, TX['gold'], 540, 760, GLD, life=1.2, sc=9)
    if sc == 'drop' and T_DROP + 0.4 <= t < T_LOOT[1] + 0.5:
        pop = 1 - sm(seg01(t, T_DROP + 0.4, T_DROP + 0.55)); s_ = 7 + int(2 * pop); y = 360
        d.rectangle([540 - tw(TX['drop'], s_) / 2 - 24, y - 20, 540 + tw(TX['drop'], s_) / 2 + 24, y + 7 * s_ + 20], fill=(16, 14, 34), outline=GLD, width=5)
        ctext(d, TX['drop'], y, s_, GLD, o=0)
    ledger_ui(d, t)
SPK_COL = {'G': (150, 240, 120), 'K': (170, 210, 255), 'B': (255, 150, 140), 'S': (255, 150, 140)}
def _sub_scr():
    s = dict(SCR); s['spk'] = {k: spk for k, spk, _ in __import__('importlib').import_module('bh_tts').D} if False else SCR.get('spk', {})
    return s
SUBS = look.WordPop(SCR, LINES, W, H, S, {'G': (244, 240, 58), 'K': (170, 210, 255), 'B': (255, 160, 150), 'S': (255, 160, 150)}, sub_y=0.64,
                    hil={'BUSINESS', 'HONOR', 'ONE', 'OWNS', 'OOPS', 'LATER', 'TIME', 'MID-SWING', 'RAN'}) if 'words' in SCR and not TRL else None
from nightkit import cta
CTA = cta.Achievement(t0=tend('08') + 0.2, lang=SUB_LANG, dur=F(0.5), y=560)
def frame_final(t):
    if t >= DUR: t = t - DUR
    sc = scene(t); img, cf = frame_low(t); arr = post.upscale(img, S)
    if sc == 'ledger' and t < T_WHIP + 0.05: pass
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); overlays(d, t, cf); arr = np.asarray(im).astype(np.float32)
    # record scratch freeze (the 'honor' shot holds), then the whip
    if T_SCRATCH <= t < T_WHIP: arr = fx.freeze(arr, sm(seg01(t, T_SCRATCH, T_SCRATCH + 0.06)))
    if sc == 'ledger' and t < T_WHIP + 0.22: arr = fx.speed_lines(arr, t, 0.5 * (1 - seg01(t, T_WHIP, T_WHIP + 0.22)), 0.2, 0.5)
    if sc == 'shop':
        arr = fx.tape(arr, t, T_TAPE[0], T_TAPE[1], TX['week'], fwd=False)
        arr = fx.zoom_punch(arr, t, T_HAT[0] + 0.12, 0.35, 0.1, 0.5, 0.42)
    if sc == 'empty' and t >= T_EMPTY:
        k = sm(seg01(t, T_EMPTY, T_EMPTY + 0.3)); arr = fx.vignette(arr, k * (0.35 + 0.5 * fx.heartbeat(t - T_EMPTY, 90)), (170, 0, 0))
        if t >= T_RAISE[0]: arr = fx.speed_lines(arr, t, 0.55 * win(t, T_RAISE[0], T_RAISE[1] + 0.45, 0.1), 0.55, 0.28)
    if sc == 'beat': arr = fx.vignette(arr, 0.35, (120, 0, 0))
    if sc == 'drop':
        arr = fx.shake(arr, t, T_SWING[1], 0.25, 14)
        arr = fx.flash(arr, t, T_DROP + 0.4, 0.06, (255, 240, 180), 0.35)
    if T_HEAL0 <= t < T_HEAL0 + 0.08: arr = fx.flash(arr, t, T_HEAL0, 0.08, (180, 255, 190), 0.3)
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = sorted(set([round(a + (cut_end(n_) - a) * f, 2) for n_, a in CUTS for f in (0.15, 0.55, 0.9)]))
    elif TEST == 'loop': ts = [0.0, round(DUR - 1 / FPS, 3), round(DUR - 0.3, 3)]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)) for x in ts]
    if os.environ.get('SZ') == 'full':
        for x, im in zip(ts, ims): im.save(f'test_bh_{x:.2f}.png')
    ims = [im.resize((tw_, th), Image.LANCZOS) for im in ims]
    per_ = int(os.environ.get('PER', '9')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / 1.2:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_bh.png')); print('test written', DUR, round(DUR / 1.2, 2), SEQS); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=cut_end(nm), action=nm) for nm, a in CUTS],
          texts=lambda: [('hud', s, 9) for s in TX['cov']])

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def build_audio(path):
    import soundfile as _sf
    s = Sound(DUR, loop=False, seed=71); sr = s.sr; n = s.n; t = s.t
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
    # bed: hall drone + torch crackle
    BED += s.filt(s.rng.normal(0, 1, n), lo=40, hi=160) * 0.016
    BED += s.filt(s.rng.normal(0, 1, n), lo=900, hi=5000) * 0.003 * (0.6 + 0.4 * np.abs(np.sin(t * 7.3)))
    def battle(a, b, bpm=140.0, v=1.0, stop=None):
        bt = 60 / bpm; x = a; k = 0; bass = [38, 38, 41, 38, 43, 41, 38, 36]
        while x < b:
            rate = 1.0
            if stop is not None and x > stop: rate = max(0.3, 1 - (x - stop) / 0.5)
            thud(x, 52 * rate, 0.09 * v, 0.25, buf=MUS)
            tone(x, bass[k % 8] + 12 * math.log2(rate), bt * 0.9, 0.03 * v, dec=5, harm=(1.0, 0.5, 0.33, 0.25), buf=MUS)
            x += bt / rate; k += 1
    def noble(a, b):                                                                             # a stately brass-ish swell (the 'honor' head fake)
        for k, (m, dd) in enumerate(((60, 0.5), (64, 0.5), (67, 0.5), (72, 1.2))):
            x = a + k * 0.32
            if x < b: tone(x, m, dd, 0.035, dec=1.5, att=0.05, harm=(1.0, 0.6, 0.4, 0.25), buf=MUS)
    def shop_jingle(a, b):
        x = a; k = 0; mel = [72, 76, 79, 84, 79, 76, 74, 77, 81, 77]
        while x < b: tone(x, mel[k % len(mel)], 0.18, 0.016, dec=9, harm=(1.0, 0.0, 0.3), buf=MUS); x += 0.21; k += 1
    battle(0.0, T0['01'] - 0.1)
    noble(T0['01'] - 0.05, T_SCRATCH)
    battle(T_WHIP, T_TAPE[0] + 0.3, stop=T_TAPE[0])
    shop_jingle(T_TAPE[0] + 0.35, T_TAPE[1] - 0.3)
    battle(T_TAPE[1] + 0.1, T_BEAT[0] + 0.2, bpm=150, stop=T_BEAT[0] - 0.1)
    battle(T0['08'] + 0.9, DUR + 0.5, bpm=140, v=0.85)                                            # runs into the loop: frame 0 starts with the same beat
    d_ = T0['08'] + 0.9 - T_EMPTY; tt = s.T(d_); env = np.minimum(1, tt / 0.3) * np.minimum(1, (d_ - tt) / 0.2)          # suspense hum (no dead air on the beat)
    put(MUS, (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt) + 0.3 * np.sin(2 * np.pi * 110 * tt)) * (0.75 + 0.25 * np.sin(2 * np.pi * 3.0 * tt)) * env, T_EMPTY, 0.05)
    # FX
    put(FX, sfx.heal(), T_HEAL0 - 0.05, 0.22); put(FX, sfx.poof(0.3, 1), 0.6, 0.05)            # gulp-ish + heal
    put(FX, sfx.scratch(), T_SCRATCH, 0.35); put(FX, sfx.whoosh(0.35, 600, 3500, 2), T_WHIP - 0.08, 0.3)
    put(FX, sfx.coins(7, 1.2, 3), T_TICK, 0.22); put(FX, sfx.coin(4, 0.9), T_TICK, 0.18)
    put(FX, sfx.rewind(0.5, 5), T_TAPE[0] - 0.1, 0.2); put(FX, sfx.rewind(0.4, 6)[::-1].copy(), T_TAPE[1] - 0.35, 0.15)
    put(FX, sfx.coins(8, 1.0, 7), T_SELL[0] + 0.55, 0.22)
    put(FX, sfx.whoosh(0.6, 400, 2400, 8), T_HAT[0] - 0.1, 0.25); put(FX, sfx.impact(0.6, 120, 50, 9, 0.6), T_HAT[0] + 0.12, 0.35)
    tone(T_EMPTY + 0.05, 40, 0.35, 0.05, dec=4, harm=(1.0, 0.8, 0.6, 0.4))                      # buzzer: POTION x0
    hb = sfx.heartbeat(90, 4); put(FX, hb, T_EMPTY + 0.15, 0.35)
    put(FX, sfx.riser(T_RAISE[1] - T_RAISE[0] + 0.3, 10), T_RAISE[0] - 0.3, 0.25)
    put(FX, sfx.slash(0.3, 11), T_SWING[0] + 0.1, 0.35); put(FX, sfx.impact(0.5, 100, 50, 12, 0.5), T_SWING[1], 0.25)
    put(FX, sfx.sparkle(0.8, 10, 13), T_DROP, 0.18); put(FX, sfx.coin(14, 1.2), T_DROP + 0.45, 0.15)
    put(FX, sfx.whoosh(0.5, 800, 3000, 15), T_LOOT[0], 0.2); put(FX, sfx.level_up(0.8, 16), T_LOOT[1] - 0.05, 0.15)
    put(FX, sfx.coins(5, 1.0, 17), T_IOU, 0.18)
    put(FX, sfx.whoosh(0.5, 300, 1500, 18), T_RAISE2[0], 0.2)
    tone(T_MENU[0], 84, 0.1, 0.02, dec=14); tone(T_MENU[0] + 0.07, 91, 0.12, 0.02, dec=12)
    if CTA.on: put(FX, cta.chime(sr), CTA.t0, 1.0)
    # voice
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        f_ = os.path.join(TTS_DIR, 'bh', f'{k_}.wav')
        if not os.path.exists(f_): continue
        a_, ar = _sf.read(f_); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_); act = np.abs(a_) > 0.02 * np.abs(a_).max()
        a_ = a_ * (0.12 / np.sqrt((a_[act] ** 2).mean())); put(NB, a_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -8.0, 0.05, 0.25) if wins else np.ones(n)
    bed = BED * gd + MUS * (0.55 + 0.45 * gd); fxx = FX * (0.6 + 0.4 * gd)
    L = bed + fxx; R_ = np.roll(bed, 700) + np.roll(fxx, 200)
    pk = max(np.abs(L).max(), np.abs(R_).max()); gv = (pk * 1.6 / np.abs(NB).max()) if np.abs(NB).max() > 0 else 0.0
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.16, length=1.6, decay=3.0)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'boss_waits.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'bh')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
