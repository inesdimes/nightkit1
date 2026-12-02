"""WHY CAN'T NPCS LEAVE THEIR VILLAGE? v3 "RESPAWN" (Insert Disc 2, 1 Dec 2026) ~42 s final (x1.2 after), nightkit HD, 9:16.
Brief: briefs/village_respawn.md (plot A, approved by Enes). Rule: an NPC who walks past the MILLBROOK sign breaks into pixels and
RESPAWNS in his own bed. Baker Bram has tried 4012 times. A dragon lands, the hero is AFK, nobody can flee. Tam (useless, the
smallest) bonks the dragon with Bram's frying pan and lures it past the sign: both respawn - Tam in his bed, the dragon on its gold
hoard three mountains away. The player comes back: SLAY THE DRAGON, 3 MOUNTAINS AWAY. Twist: Tam uses the sign as a dinner shortcut.
Lessons from v1 (village_edge, rejected): everything named is on screen, new timber-frame houses, a real carved sign (text mapped
onto the board), no helmet over a face, flowing narration, a plot.
VOICE=vr (Betul's clone narrates, default) | vrm (Enes's clone narrates). Dragon = nightkit/dragon.py (red, Enes's refs).
Render:  VOICE=vr  python tools/render_seq.py examples/village_respawn.py --prefix vrb_v3 --project village_respawn/v3 --seqs s1,s2,s3,s4,s5 --master <out>
         VOICE=vrm python tools/render_seq.py examples/village_respawn.py --prefix vre --project village_respawn_enes ...
Stills:  TEST=seq python examples/village_respawn.py -> test_vr.png"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font, fx, sfx, dragon as DG
import dragon_taxes as dtx

W, H, S = 270, 480, 4
PI = math.pi; V = np.array; FPS = 24
sm = motion.smooth
hsh, lerp, lerp3 = dtx.hsh, dtx.lerp, dtx.lerp3
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def win(t, a, b, r=0.25): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def nz(v): v = V(v, float); n = np.linalg.norm(v); return v / n if n > 1e-9 else v
def ang_to(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])
def F(x): return round(x * 1.2, 4)
def grip_pt(P, key, off=0.075, lift=0.03): return P['_' + key + 'wrist'] + P['_' + key + 'dir'] * off + P['_' + key + 'palm'] * lift
SUB_LANG = os.environ.get('SUB_LANG', 'en'); TRL = SUB_LANG == 'tr'
VOICE = os.environ.get('VOICE', 'vr')

# =====================================================================================================================
#                                                      TIMELINE (build seconds)
# =====================================================================================================================
from nightkit.audio import Sound, duck_envelope
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, VOICE, 'script.json'), encoding='utf-8'))
KEYS = ['%02d' % i for i in range(0, 14)]
LEAD = {'00': 0.25, '01': 0.9, '02': 0.1, '03': 0.6, '04': 0.15, '05': 0.6, '06': 2.2, '07': 0.15, '08': 0.0, '09': 1.3, '10': 0.3, '11': 0.15, '12': 0.5, '13': 0.9}
GAP = {'00': 0.1, '01': 0.15, '02': 0.15, '03': 0.15, '04': 0.15, '05': 0.15, '06': 0.15, '07': 0.15, '08': 0.15, '09': 0.2, '10': 0.15, '11': 0.15, '12': 0.15, '13': 1.0}
def _lines():
    t = 0.0; out = []
    for k in KEYS:
        t += LEAD.get(k, 0.0); out.append((k, round(t, 3))); t += SCR['dur'][k] + GAP[k]
    return out, t
LINES, _T_END = _lines(); T0 = dict(LINES)
def tend(k): return T0[k] + SCR['dur'][k]
def wt(k, word, end=False):
    for a, b, w in SCR.get('words', {}).get(k, []):
        if word.lower() in w.lower(): return T0[k] + (b if end else a)
    return 0.5 * (T0[k] + tend(k))
# extra room for the chase: line 08 is short, the run needs ~3 s; shift every later line
CHASE = max(0.0, 3.2 - (SCR['dur']['08'] + GAP['08']))
for k in KEYS[9:]: T0[k] = round(T0[k] + CHASE, 3)
LINES = [(k, T0[k]) for k in KEYS]
DUR = round(tend('13') + GAP['13'], 3); N = int(round(DUR * FPS))
# beats
T_X1 = wt('00', 'sign') + 0.05                            # Bram crosses the sign -> pixels
T_BED1 = (T_X1 + 0.55, T_X1 + 1.25)                       # ... re-assembles in bed
T_ATT = T0['01'] + 0.2                                    # ATTEMPT 4012
T_BARREL = (T0['02'] - 0.2, T0['02'] + 1.5)              # the barrel gag rolls past the sign
T_X2 = T_BARREL[1] - 0.15
T_LAND = T0['04'] + 0.2                                   # the dragon lands
T_ROAR = wt('04', 'came', end=True) + 0.1
T_AFK = wt('04', 'hero') - 0.1
T_RUN = (T0['05'] - 1.0, T0['05'] - 0.05)                 # villagers run for the sign (and respawn: Bram in bed says 05)
FLEE_X = (T_RUN[1] - 0.5, T_RUN[1] - 0.32, T_RUN[1] - 0.12)   # villager 0, villager 1, Bram pass under the arch
T_BEAT = (tend('05') + GAP['05'], T0['06'] - 0.05)        # wordless: Tam looks at the sign, then at the dragon
T_GRAB = T0['07'] - 0.55                                  # grabs the frying pan
T_BONK = tend('07') + 0.05                                # KLANG
T_CHASE = (T_BONK + 0.45, T0['09'] - 1.1)                 # the gallop to the sign
T_X3 = T_CHASE[1] - 0.25                                  # Tam crosses; the dragon right after
T_X4 = None                                              # set below (dragon nose under the arch)
T_BED2 = (T0['09'] - 0.4, T0['09'] + 0.3)                 # hold the chase through the dragon's dissolve before Tam re-assembles
T_WIN = wt('09', 'dragon') - 0.3                          # cut to the cave
T_HOARD = (T_WIN + 0.05, T_WIN + 0.75)                    # the dragon re-assembles on its hoard
T_QUEST = T0['10'] + 0.3
T_TRUDGE = (wt('10', 'long') - 0.2, tend('10') + 0.6)
T_CHEER = T0['11'] - 0.2
T_STROLL = (T0['12'] - 0.3, tend('12') - 0.4)
T_X5 = T_STROLL[1] - 0.1
T_BED3 = (T0['13'] - 0.75, T0['13'] - 0.05)
def fr(x): return int(round(x * FPS))
CUTS = [('run1', 0.0), ('bed1', T_BED1[0] - 0.05), ('barrel', T0['02'] - 0.25), ('bed1b', T_X2 + 0.35), ('tam', T0['03'] - 0.3),
        ('land', T0['04'] - 0.05), ('afk', T_AFK - 0.35), ('flee', T_RUN[0] - 0.1), ('bed1c', T_RUN[1]), ('beat', T_BEAT[0]), ('pov_arch', T_BEAT[0] + 0.95), ('pov_drag', T0['06'] - 0.1), ('beat2', wt('06', 'from')),
        ('bonk', T_GRAB - 0.25), ('chase', T_BONK + 0.4), ('bed2', T_BED2[0] - 0.05), ('cave', T_WIN), ('quest', T0['10'] - 0.2),
        ('cheer', T_CHEER - 0.15), ('stroll', T0['12'] - 0.35), ('bed3', T_BED3[0] - 0.05)]
# ENDING=cheer (v4, default since 2 Dec, Enes: "the story is already over after 'Tam saved us!'"): the video ends on the cheer, then
# a LOOP_LEN tail = the opening shot BEFORE frame 0 (Bram grabs his suitcase and runs at the sign again), so the last frame flows
# into frame 0. ENDING=full = v3 (shortcut twist + Tam in bed).
ENDING = os.environ.get('ENDING', 'cheer'); LOOP_LEN = 1.25
if ENDING == 'cheer':
    T_TAIL = round(tend('11') + 0.55, 3)
    CUTS = [c for c in CUTS if c[0] not in ('stroll', 'bed3')] + [('tail', T_TAIL)]
    N = int(round((T_TAIL + LOOP_LEN) * FPS)); DUR = N / FPS
    LINES = [(k, a) for k, a in LINES if k <= '11']
_CN = [n for n, _ in CUTS]
def scene(t):
    nm = CUTS[0][0]
    for n_, a in CUTS:
        if t >= a: nm = n_
    return nm
def cut_t(nm): return dict(CUTS)[nm]
def cut_end(nm): i = _CN.index(nm); return CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR
SEQS = [('s1', 0, fr(cut_t('tam'))), ('s2', fr(cut_t('tam')), fr(cut_t('beat'))), ('s3', fr(cut_t('beat')), fr(cut_t('bed2'))),
        ('s4', fr(cut_t('bed2')), fr(cut_t('cheer'))), ('s5', fr(cut_t('cheer')), N)]
def talking(t, key):
    if key not in T0: return 0.0
    for a, b, _ in SCR['sent'][key]:
        if T0[key] + a <= t < T0[key] + b: return 0.5 + 0.5 * math.sin((t - T0[key]) * 17.0)
    return 0.0
def mouth_for(t, keys, base='neutral'):
    for k in keys:
        if talking(t, k) > 0: return 'open' if talking(t, k) > 0.5 else 'o'
    return base
def per(t, cyc, ph=0.0): return math.sin(2 * PI * cyc * t / DUR + ph)

# =====================================================================================================================
#                                                      SET: houses, sign, bedroom, cave
# =====================================================================================================================
PLASTER = [(236, 226, 200), (228, 214, 184), (240, 232, 210), (222, 210, 186)]
TIMBER = (92, 60, 38); STONE = (150, 144, 136); ROOF = [(170, 74, 52), (150, 66, 48), (120, 92, 70), (160, 90, 56)]
def house2(x, z, yaw, w, d, h, k=0):
    """timber-frame cottage: stone plinth, plaster walls with dark beams + braces, framed windows with shutters + warm glass,
    a framed door with a step, a thick overhanging roof, a stone chimney. Front = local -z."""
    R = hd.Ry(yaw); c = V((x, 0, z), float); wall = PLASTER[k % 4]; roof = ROOF[k % 4]
    def P_(a, b, cc): return c + R @ V((a, b, cc))
    Q = hd.bx(P_(0, 0.18, 0), R, (w / 2 + 0.06, 0.18, d / 2 + 0.06), STONE)
    Q += hd.bx(P_(0, 0.36 + h / 2, 0), R, (w / 2, h / 2, d / 2), wall)
    fz = -d / 2 - 0.025; bz = d / 2 + 0.025; top = 0.36 + h
    for zz, nrm in ((fz, -1.0), (bz, 1.0)):                                     # beams on the front + back
        for xx in (-w / 2 + 0.07, -w / 6, w / 6, w / 2 - 0.07): Q += hd.bx(P_(xx, 0.36 + h / 2, zz), R, (0.07, h / 2, 0.035), TIMBER)
        for yy in (0.42, 0.36 + h * 0.55, top - 0.06): Q += hd.bx(P_(0, yy, zz), R, (w / 2, 0.055, 0.035), TIMBER)
        for sx in (-1, 1):                                                       # diagonal braces in the upper half
            a = P_(sx * (w / 2 - 0.1), 0.36 + h * 0.55, zz); b = P_(sx * w / 6, top - 0.06, zz); m_ = (a + b) / 2; L = float(np.linalg.norm(b - a))
            ang = math.atan2(float(b[1] - a[1]), float(sx * (w / 2 - 0.1 - w / 6)) * -1.0)
            Q += hd.bx(m_, R @ hd.Rz(-sx * math.atan2(h * 0.45 - 0.06, w / 2 - 0.1 - w / 6)), (L / 2, 0.045, 0.03), TIMBER)
    # door (front, right third) + step
    Q += hd.bx(P_(w / 3, 0.36 + 0.95, fz - 0.01), R, (0.42, 0.98, 0.03), TIMBER)
    Q += hd.decal(P_(w / 3, 0.36 + 0.9, fz - 0.05), R @ V((0, 0, -1.0)), (0, 1, 0), 0.66, 1.76, (110, 70, 44), lift=0.0)
    Q += hd.decal(P_(w / 3 + 0.2, 0.36 + 0.9, fz - 0.06), R @ V((0, 0, -1.0)), (0, 1, 0), 0.06, 0.06, (220, 190, 90), lift=0.0)
    Q += hd.bx(P_(w / 3, 0.18, fz - 0.25), R, (0.5, 0.09, 0.22), STONE)
    # windows (front left, back both): frame, warm glass, cross, open shutters
    for (xx, zz, nr) in ((-w / 4, fz, -1.0), (-w / 4, bz, 1.0), (w / 4, bz, 1.0)):
        cy = 0.36 + h * 0.5; n = R @ V((0, 0, nr))
        Q += hd.bx(P_(xx, cy, zz), R, (0.36, 0.34, 0.04), TIMBER)
        Q += hd.decal(P_(xx, cy, zz + nr * 0.045), n, (0, 1, 0), 0.56, 0.52, (255, 214, 140), emit=True, lift=0.0)
        Q += hd.decal(P_(xx, cy, zz + nr * 0.05), n, (0, 1, 0), 0.05, 0.52, TIMBER, lift=0.0) + hd.decal(P_(xx, cy, zz + nr * 0.05), n, (0, 1, 0), 0.56, 0.05, TIMBER, lift=0.0)
        for sx in (-1, 1): Q += hd.bx(P_(xx + sx * 0.52, cy, zz + nr * 0.12), R @ hd.Ry(sx * nr * 0.5), (0.17, 0.34, 0.025), (70, 104, 80))
    # roof: two thick slabs with overhang + ridge beam; gables
    ridge = top + w * 0.42; ov = 0.35
    for sx in (-1, 1):
        a = V((sx * (w / 2 + ov), top - 0.12, 0)); b = V((0, ridge, 0)); m_ = (a + b) / 2; L = float(np.linalg.norm(b - a))
        ang = math.atan2(ridge - (top - 0.12), w / 2 + ov)
        Q += hd.bx(c + R @ m_, R @ hd.Rz(sx * ang * -1.0 if sx > 0 else ang), (L / 2, 0.09, d / 2 + ov), roof)
    Q += hd.bx(P_(0, ridge + 0.05, 0), R, (0.1, 0.1, d / 2 + ov + 0.05), hd.shade(roof, 0.75))
    for s_ in (-1, 1):
        f = hd.face([P_(-w / 2, top, s_ * d / 2), P_(w / 2, top, s_ * d / 2), P_(0, ridge - 0.08, s_ * d / 2)], wall)
        if f: Q.append(f)
        Q += hd.bx(P_(0, top + (ridge - top) * 0.35, s_ * (d / 2 + 0.03)), R, (0.06, (ridge - top) * 0.35, 0.03), TIMBER)
    Q += hd.bx(P_(-w * 0.28, ridge - 0.1, d * 0.2), R, (0.24, 0.85, 0.24), (128, 118, 110)) + hd.bx(P_(-w * 0.28, ridge + 0.8, d * 0.2), R, (0.3, 0.07, 0.3), (100, 92, 86))
    return [q for q in Q if q]
SIGN_Z = 9.0                                               # v2 (Enes 1 Dec): a village GATE ARCH over the road - everyone passes UNDER it
ARCH_X = 2.8; BOARD_Y = 3.98; BOARD_HW = 1.4; BOARD_HH = 0.36; BOARD_T = 0.07     # board bottom 3.62 > the dragon (3.55)
WOOD = (96, 64, 40); WOOD_D = (64, 42, 26)
def sign_q():
    """the MILLBROOK gate: two log posts on stone footings, knee braces, a crossbar with a little shingle roof, a dark board hanging
    on chains (the text is mapped on in post, both faces, depth-tested: sign_text()), two lanterns"""
    z = SIGN_Z; Q = []
    for sx in (-1, 1):
        x = sx * ARCH_X
        Q += hd.bx((x, 0.2, z), np.eye(3), (0.3, 0.2, 0.3), STONE)
        Q += hd.limb((x, 0.35, z), (x, 4.75, z), 0.15, 0.13, WOOD, n=8, m=1)
        Q += hd.limb((x, 3.7, z), (x - sx * 0.75, 4.42, z), 0.07, 0.07, WOOD, n=6, m=1)                       # knee brace
        Q += hd.bx((x - sx * 0.26, 3.25, z), np.eye(3), (0.11, 0.025, 0.025), (40, 40, 44))                      # lantern arm
        Q += hd.bx((x - sx * 0.36, 3.08, z), np.eye(3), (0.075, 0.12, 0.075), (40, 40, 44))
        lamp = [q for q in hd.bx((x - sx * 0.36, 3.08, z), np.eye(3), (0.085, 0.1, 0.06), (255, 200, 110)) if q]
        for q in lamp: q['emit'] = True
        Q += lamp
        for zz in (-0.08, 0.08): Q += hd.bx((sx * 1.05, 4.42, z + zz), np.eye(3), (0.012, 0.06, 0.012), (50, 48, 46))   # chains
    Q += hd.bx((0, 4.5, z), np.eye(3), (ARCH_X + 0.5, 0.13, 0.15), WOOD)
    for s_ in (-1, 1): Q += hd.bx((0, 4.76, z + s_ * 0.2), hd.Rx(s_ * 0.55), (ARCH_X + 0.62, 0.045, 0.27), (150, 66, 48))
    Q += hd.bx((0, 4.88, z), np.eye(3), (ARCH_X + 0.64, 0.05, 0.05), (120, 54, 40))
    Q += hd.bx((0, BOARD_Y, z), np.eye(3), (BOARD_HW + 0.07, BOARD_HH + 0.07, BOARD_T - 0.015), WOOD_D)              # frame
    Q += hd.bx((0, BOARD_Y, z), np.eye(3), (BOARD_HW, BOARD_HH, BOARD_T), (92, 58, 34))
    return [q for q in Q if q]
_bz = BOARD_T + 0.004
BOARDS = [[V((-BOARD_HW, BOARD_Y + BOARD_HH, SIGN_Z - _bz)), V((BOARD_HW, BOARD_Y + BOARD_HH, SIGN_Z - _bz)), V((BOARD_HW, BOARD_Y - BOARD_HH, SIGN_Z - _bz)), V((-BOARD_HW, BOARD_Y - BOARD_HH, SIGN_Z - _bz))],
          [V((BOARD_HW, BOARD_Y + BOARD_HH, SIGN_Z + _bz)), V((-BOARD_HW, BOARD_Y + BOARD_HH, SIGN_Z + _bz)), V((-BOARD_HW, BOARD_Y - BOARD_HH, SIGN_Z + _bz)), V((BOARD_HW, BOARD_Y - BOARD_HH, SIGN_Z + _bz))]]
def _sign_tex():
    """dark stained board, a cream painted border, big cream carved letters with a dark inset shadow: readable at any distance"""
    tw_, th_ = 392, 100; t = Image.new('RGB', (tw_, th_), (92, 58, 34)); d = ImageDraw.Draw(t)
    for i in range(8): d.line([(0, 6 + i * 12 + (i % 3)), (tw_, 8 + i * 12)], fill=(84, 52, 30), width=2)
    d.rectangle([7, 7, tw_ - 8, th_ - 8], outline=(226, 204, 150), width=3)
    for (x, y) in ((14, 14), (tw_ - 18, 14), (14, th_ - 18), (tw_ - 18, th_ - 18)): d.rectangle([x, y, x + 3, y + 3], fill=(226, 204, 150))
    s = 'MILLBROOK'; sc = 6; x = (tw_ - font.width(s, sc)) // 2; y = (th_ - 7 * sc) // 2
    font.text(d, s, x + 3, y + 3, (40, 24, 14), sc, shadow=None); font.text(d, s, x, y, (244, 226, 176), sc, shadow=None)
    return t
SIGN_TEX = _sign_tex()
HOUSES = [(-5.6, -0.6, -PI / 2, 4.2, 3.4, 2.6, 0), (5.8, -1.2, PI / 2, 4.0, 3.2, 2.5, 1), (-4.0, -7.6, 0.0, 4.4, 3.4, 2.7, 2),
          (3.6, -7.8, 0.0, 4.0, 3.2, 2.6, 3), (-5.4, 5.2, -PI / 2, 3.8, 3.2, 2.4, 1), (5.6, 5.0, PI / 2, 3.6, 3.0, 2.4, 2)]
BAKERY_I = 4
def village_static():
    Q = dtx.ground(-16, 16, -14, 12, 0.9, [(150, 138, 120), (138, 128, 112), (158, 146, 126), (130, 120, 106)], seed=11)
    Q += dtx.ground(-40, 40, 12, 60, 2.0, [(110, 140, 76), (118, 148, 80), (100, 130, 70)], seed=12)
    for j in range(30):
        z0 = 4.0 + j * 1.2
        Q.append(hd.face([(-0.95, 0.012, z0), (-0.95, 0.012, z0 + 1.2), (0.95, 0.012, z0 + 1.2), (0.95, 0.012, z0)], hd.shade((176, 156, 120), 0.92 + 0.1 * hsh(j, 2))))
    for hs in HOUSES: Q += house2(*hs)
    Q += hd.lathe((2.2, 0, -2.8), np.eye(3), [(0.65, 0), (0.65, 0.55), (0.52, 0.57)], 14, (150, 142, 130), cap1=True)
    Q += hd.bx((1.62, 0.9, -2.8), np.eye(3), (0.05, 0.9, 0.05), (100, 70, 44)) + hd.bx((2.78, 0.9, -2.8), np.eye(3), (0.05, 0.9, 0.05), (100, 70, 44)) + hd.bx((2.2, 1.82, -2.8), np.eye(3), (0.66, 0.06, 0.06), (100, 70, 44))
    for i in range(18):
        x = -30 + 60 * hsh(i, 3); z = 16 + 40 * hsh(i, 4)
        if abs(x) < 3: continue
        Q += dtx.tree(x, z, 4 + 3 * hsh(i, 5), col=(70, 110, 60), trunk=(90, 66, 44), seed=i + 30)
    for i in range(4): Q += hd.ellip((-70 + 45 * i, -6, 120), np.eye(3), (34, 22 + 8 * hsh(i, 2), 10), 12, 5, (120, 128, 140), v1=PI * 0.5)
    return [q for q in Q if q]
BR = V((60.0, 0.0, 0.0))                                   # the bedroom (one small room, reused for Bram and Tam)
def bedroom_static():
    Q = dtx.ground(BR[0] - 2.5, BR[0] + 2.5, -2.5, 2.5, 0.5, [(120, 86, 56), (112, 80, 52), (128, 92, 60)], seed=3)
    Q += hd.bx(tuple(BR + V((0, 1.5, 2.55))), np.eye(3), (2.6, 1.5, 0.05), (176, 150, 120)) + hd.bx(tuple(BR + V((-2.55, 1.5, 0))), np.eye(3), (0.05, 1.5, 2.6), (168, 142, 112))
    Q += hd.bx(tuple(BR + V((2.55, 1.5, 0))), np.eye(3), (0.05, 1.5, 2.6), (168, 142, 112))
    for x in (-1.6, 0.0, 1.6): Q += hd.bx(tuple(BR + V((x, 1.5, 2.49))), np.eye(3), (0.06, 1.5, 0.02), TIMBER)          # wall planks
    Q += hd.bx(tuple(BR + V((-0.9, 1.7, 2.48))), np.eye(3), (0.32, 0.24, 0.02), (110, 76, 50)) + hd.decal(tuple(BR + V((-0.9, 1.7, 2.455))), (0, 0, -1.0), (0, 1, 0), 0.5, 0.36, (120, 150, 110), lift=0.0)   # a little painting
    for x in (-2.0, -0.7, 0.6, 1.9): Q += hd.bx(tuple(BR + V((x, 2.85, 0))), np.eye(3), (0.1, 0.1, 2.6), TIMBER)
    Q += hd.bx(tuple(BR + V((-2.5, 1.6, 0.2))), np.eye(3), (0.06, 0.5, 0.55), TIMBER)
    Q += hd.decal(tuple(BR + V((-2.49, 1.6, 0.2))), (1.0, 0, 0), (0, 1, 0), 0.9, 0.8, (255, 220, 160), emit=True, lift=0.0)
    Q += hd.bx(tuple(BR + V((1.4, 0.35, 1.7))), np.eye(3), (0.3, 0.35, 0.3), (120, 84, 52)) + hd.lathe(tuple(BR + V((1.4, 0.7, 1.7))), np.eye(3), [(0.04, 0), (0.04, 0.18)], 8, (240, 236, 220))
    Q += hd.ellip(tuple(BR + V((1.4, 0.93, 1.7))), np.eye(3), (0.03, 0.06, 0.03), 6, 4, (255, 210, 110))
    for q in Q[-8:]:
        if q and q['col'] == (255, 210, 110): q['emit'] = True
    return [q for q in Q if q]
BED_C = BR + V((0.0, 0.0, 1.2))                            # bed: head end at +z (against the back wall), the camera looks from -z
def bed_q(quilt):
    Q = hd.bx(tuple(BED_C + V((0, 0.25, -0.6))), np.eye(3), (0.6, 0.25, 1.15), (120, 82, 52))
    Q += hd.bx(tuple(BED_C + V((0, 0.62, 0.55))), np.eye(3), (0.62, 0.62, 0.06), (110, 74, 46))
    Q += hd.bx(tuple(BED_C + V((0, 0.56, -0.6))), np.eye(3), (0.55, 0.08, 1.08), (240, 236, 226))
    Q += hd.bx(tuple(BED_C + V((0, 0.67, 0.3))), np.eye(3), (0.36, 0.08, 0.16), (250, 248, 240))
    Q += hd.bx(tuple(BED_C + V((0, 0.69, -0.95))), np.eye(3), (0.6, 0.055, 0.75), quilt, )
    for i in range(3):                                                         # patchwork squares on top
        for j in range(4):
            if (i + j) % 2: Q += hd.decal(tuple(BED_C + V((-0.4 + 0.4 * i, 0.749, -1.6 + 0.375 * j + 0.19))), (0, 1.0, 0), (0, 0, 1.0), 0.36, 0.33, hd.shade(quilt, 1.25), lift=0.0)
    Q += hd.bx(tuple(BED_C + V((0, 0.755, -0.25))), np.eye(3), (0.6, 0.025, 0.06), (246, 242, 232))           # turned-down sheet
    return [q for q in Q if q]
CAVE = V((-60.0, 0.0, 0.0))
def cave_static():
    Q = dtx.ground(CAVE[0] - 8, CAVE[0] + 8, -8, 8, 0.8, [(70, 62, 60), (62, 56, 54), (78, 70, 66)], seed=5)
    for i in range(22):
        a = PI * 0.15 + PI * 1.7 * i / 21; r = 6.5 + 0.8 * hsh(i, 2); p = CAVE + V((r * math.sin(a), 0, r * math.cos(a)))
        Q += dtx.rock(tuple(p + V((0, 1.5, 0))), 2.2 + 0.6 * hsh(i, 3), col=(86, 76, 72), seed=i, flat=1.2)
    for i in range(10):
        p = CAVE + V((-3 + 6 * hsh(i, 7), 4.5, -3 + 6 * hsh(i, 8))); Q += hd.limb(tuple(p), tuple(p + V((0, -0.8 - 0.6 * hsh(i, 9), 0))), 0.18, 0.01, (96, 86, 80), n=6, m=1)
    Q += hd.ellip(tuple(CAVE + V((0, 0.0, 0.0))), np.eye(3), (3.0, 0.9, 2.6), 16, 6, (240, 196, 70), v1=PI * 0.5, colfn=lambda i, j, cl: (255, 220, 100) if (i + j) % 3 == 0 else (230, 180, 60))
    for i in range(40):
        a = 2 * PI * hsh(i, 11); r = 2.0 + 1.6 * hsh(i, 12); p = CAVE + V((r * math.sin(a), 0.05 + 0.3 * hsh(i, 13), r * math.cos(a)))
        Q += hd.ellip(tuple(p), hd.Ry(a) @ hd.Rx(0.3 + hsh(i, 14)), (0.12, 0.12, 0.03), 8, 3, (250, 210, 80))
    for k in range(3): Q += hd.bx(tuple(CAVE + V((-1.6 + 1.6 * k, 0.9, -1.6))), hd.Ry(k), (0.3, 0.22, 0.2), (140, 90, 50))
    for q in Q:
        if q and q['col'] in ((255, 220, 100), (250, 210, 80)): q['emit'] = True
    return [q for q in Q if q]
_SET = {}
def get_set(n):
    if n not in _SET: _SET[n] = {'v': village_static, 'b': bedroom_static, 'c': cave_static, 'sky': dtx.sky_set}[n]()
    return _SET[n]

# =====================================================================================================================
#                                                      CAST + PROPS
# =====================================================================================================================
TAM = dtx.KID
BRAM = hd.spec(h=1.8, build=1.32, skin=(226, 180, 146), hair=(200, 160, 120), hair_style='bald', beard=None, brow=(120, 80, 50), eye=(70, 90, 110),
               tunic=(236, 232, 222), tunic2=(214, 208, 196), sleeves='short', skirt=0.3, pants=(120, 100, 80), boots=(80, 60, 44), apron=(250, 248, 242))
VILS = [dtx.VIL1, dtx.VIL2]
QUILT_B = (120, 150, 200); QUILT_T = (200, 110, 90)
def moustache(P, col=(140, 90, 50)):
    hc = V(P['_head'], float); RH = P['_RH']; k = P['_hk']; Q = []
    def L(x, y, z): return hc + RH @ V((x * k, y * k, z * k))
    for sd in (1, -1):
        Q += hd.limb(tuple(L(sd * 0.008, -0.045, 0.1)), tuple(L(sd * 0.07, -0.055, 0.09)), 0.02 * k, 0.014 * k, col, n=6, m=1)
        Q += hd.limb(tuple(L(sd * 0.07, -0.055, 0.09)), tuple(L(sd * 0.12, -0.03, 0.075)), 0.014 * k, 0.004 * k, col, n=6, m=1)
    return [q for q in Q if q]
def bram_q(P): return hd.human(BRAM, P) + moustache(P)
def suitcase(c, R):
    Q = hd.bx(tuple(c), R, (0.25, 0.18, 0.08), (120, 70, 40)) + hd.bx(tuple(c + R @ V((0, 0.2, 0))), R, (0.07, 0.02, 0.02), (60, 40, 30))
    for sx in (-1, 1): Q += hd.bx(tuple(c + R @ V((sx * 0.2, 0, 0))), R, (0.02, 0.185, 0.085), (200, 170, 80))
    return Q
def pan(hand, d):
    d = nz(d); u, v = hd.frame_for(d, (0, 1.0, 0)); R = np.column_stack([u, v, d]) if False else np.column_stack([u, d, v])
    head = V(hand, float) + d * 0.34
    Q = hd.limb(tuple(hand), tuple(head - d * 0.13), 0.02, 0.018, (60, 44, 34), n=6, m=1)
    Q += hd.lathe(tuple(head - u * 0.03), np.column_stack([d, u, np.cross(d, u)]), [(0.0, 0.0), (0.15, 0.0), (0.16, 0.05)], 14, (60, 60, 66), cap1=False)
    return [q for q in Q if q]
def bucket(c):
    return hd.lathe(tuple(c), np.eye(3), [(0.0, 0.0), (0.14, 0.0), (0.17, 0.3)], 12, (120, 90, 60), cap1=False) + hd.lathe(tuple(V(c) + V((0, 0.25, 0))), np.eye(3), [(0.165, 0), (0.168, 0.03)], 12, (80, 80, 86))
def barrel(c, a):
    R = hd.Rx(PI / 2) @ hd.Ry(0) ; R = hd.Ry(0.0) @ hd.Rz(PI / 2) @ hd.Ry(a)
    prof = [(0.32, 0.0), (0.38, 0.3), (0.4, 0.5), (0.38, 0.7), (0.32, 1.0)]
    return hd.lathe(tuple(V(c) + V((-0.5, 0.4, 0))), R, prof, 14, (140, 98, 60), colfn=lambda i, j: (90, 80, 76) if j in (0, 3) else ((140, 98, 60) if i % 2 else (124, 86, 52)))
def upright_barrel(c):
    """a tall barrel worn like a disguise: up to Bram's shoulders, four iron hoops, dark inside"""
    c = V(c, float); prof = [(r, y * 0.84) for r, y in [(0.47, 0.0), (0.48, 0.08), (0.53, 0.32), (0.54, 0.4), (0.57, 0.75), (0.55, 1.1), (0.54, 1.18), (0.5, 1.42), (0.49, 1.5)]]
    Q = hd.lathe(tuple(c), np.eye(3), prof, 18, (140, 98, 60), colfn=lambda i, j: (70, 66, 64) if j in (0, 2, 5, 7) else ((146, 102, 62) if i % 2 else (126, 88, 54)), cap1=False)
    Q += hd.lathe(tuple(c + V((0, 1.16, 0))), np.eye(3), [(0.0, 0.0), (0.48, 0.0)], 18, (34, 24, 18), cap1=False)
    return [q for q in Q if q]
BARREL_V = 1.9
def barrel_c(t):
    z = path_z(BARREL_V, T_X2, t); hop = 0.16 * abs(math.sin((t - T_BARREL[0]) * 7.5)); return V((0.15, hop, z))
def sword_back(P):
    ch = V(P['_chest'], float); RW = P['_RW']
    return hd.limb(tuple(ch + RW @ V((-0.12, -0.25, -0.13))), tuple(ch + RW @ V((0.14, 0.32, -0.13))), 0.025, 0.018, (170, 130, 80), n=5, m=1) + hd.bx(tuple(ch + RW @ V((0.08, 0.18, -0.13))), RW @ hd.Rz(-0.75), (0.08, 0.015, 0.02), (110, 80, 50))

def walk(P, p0, p1, t, a, b, rate=7.0, stride=0.3):
    u = seg01(t, a, b); P['base'] = lerp3(p0, p1, u)
    if 0 < u < 1:
        ph = rate * math.hypot(p1[0] - p0[0], p1[2] - p0[2]) / 1.5; ph = max(PI, round(ph / PI) * PI); f = 1 - sm(seg01(u, 0.9, 1.0))
        P['walk'] = u * ph; P['stride'] = stride * f; P['lift'] = 0.1 * f; P['yaw'] = ang_to(p0, p1)
    return u
def run_pose(P, p0, p1, t, a, b, stride=0.45):
    u = seg01(t, a, b); P['base'] = lerp3(p0, p1, u); d = math.hypot(p1[0] - p0[0], p1[2] - p0[2])
    if 0 < u < 1: P['walk'] = u * d * 9.0; P['stride'] = stride; P['lift'] = 0.16; P['yaw'] = ang_to(p0, p1); P['lean'] = 0.18
    return u
def zpath(v, tx, a, b): return SIGN_Z - v * (tx - a), SIGN_Z + v * (b - tx)      # (z at a, z at b) for speed v crossing at tx
def path_z(v, tx, t): return SIGN_Z + v * (t - tx)
def in_bed(P, spec_h):
    """sitting up in bed (legs under the quilt): pelvis at the mattress, torso up"""
    P['base'] = tuple(BED_C + V((0.0, 0.62 - 0.93 * spec_h / 1.78 + 0.06, -0.15))); P['yaw'] = PI; P['crouch'] = 0.0
    P['rf'] = (0.11, 0.075, 0.35); P['lf'] = (-0.11, 0.075, 0.35); return P

# =====================================================================================================================
#                                                      POSES
# =====================================================================================================================
BRAM_V = 2.6                                               # m/s; Bram passes under the arch exactly at T_X1
def bram_pose(t):
    sc = scene(t)
    if sc == 'run1':
        z = path_z(BRAM_V, T_X1, t); P = dict(base=(0.3, 0.0, z), yaw=0.0, eyes='wide', mouth='grit', brow=-0.4, head=(0.0, 0.05, 0.0), look=(0.0, 0.0))
        P['walk'] = (z - path_z(BRAM_V, T_X1, 0.0)) * 9.0; P['stride'] = 0.42; P['lift'] = 0.15; P['lean'] = 0.15
        P['apron_wrap'] = True; P['apron_flare'] = 0.24
        sw = math.sin(P['walk'])
        P['rh'] = (0.4, 0.86, 0.02); P['rgrip'] = 1.0                                  # the suitcase hangs at his side
        P['lh'] = (-0.3, 1.12 + 0.08 * sw, 0.12 + 0.22 * sw); P['lgrip'] = 0.6           # the free arm pumps
        return P
    if sc in ('bed1', 'bed1b', 'bed1c'):
        P = dict(eyes='open', mouth='frown', brow=0.6, head=(0.0, -0.05, 0.0), look=(0.0, -0.1), lean=0.05)
        in_bed(P, BRAM['h']); P['rh'] = (0.3, 0.75, 0.3); P['lh'] = (-0.3, 0.75, 0.3)
        if sc == 'bed1' and talking(t, '01') > 0: P['mouth'] = 'open' if talking(t, '01') > 0.5 else 'frown'; P['eyes'] = 'half'
        if sc == 'bed1': P['eyes'] = 'half'; P['head'] = (0.0, -0.12, 0.0)
        if sc == 'bed1c': P['mouth'] = mouth_for(t, ('05',), 'grit'); P['eyes'] = 'wide'; P['brow'] = -0.6; P['rh'] = (0.35, 1.55, 0.2); P['lh'] = (-0.35, 1.55, 0.2); P['rpalm'] = (0, 0, 1.0); P['lpalm'] = (0, 0, 1.0)
        return P
    if sc == 'tam':
        P = dict(base=(-3.6, 0.0, 3.2), yaw=1.0, eyes='half', mouth='smile', brow=-0.2, head=(0.0, 0.0, 0.0), look=(0.3, -0.2))
        P['rh'] = (0.38, 0.95, 0.15); P['lh'] = (-0.25, 1.05, 0.2); return P
    if sc in ('land', 'afk', 'flee'):
        P = dict(base=(-3.0, 0.0, 2.6), yaw=0.6, eyes='wide', mouth='o', brow=-0.7, head=(0.0, 0.15, 0.0), look=(0.0, 0.3))
        if sc == 'flee':
            z0, z1 = zpath(3.2, FLEE_X[2], T_RUN[0] - 0.1, T_RUN[1] + 0.6); run_pose(P, (-0.4, 0.0, z0), (-0.3, 0.0, z1), t, T_RUN[0] - 0.1, T_RUN[1] + 0.6)
        P['rh'] = (0.3, 1.45, 0.25); P['lh'] = (-0.3, 1.45, 0.25); return P
    if sc in ('beat', 'pov_arch', 'pov_drag', 'beat2', 'bonk'):
        P = dict(base=(-3.4, 0.0, 3.0), yaw=0.9, eyes='wide', mouth='o', brow=-0.7, head=(0.0, 0.05, 0.0), look=(0.0, 0.0))
        P['rh'] = (0.38, 0.95, 0.15); P['lh'] = (-0.3, 1.0, 0.25); return P
    if sc == 'cheer':
        P = dict(base=(-1.4, 0.0, 2.2), yaw=1.1, eyes='open', mouth=mouth_for(t, ('11',), 'smile'), brow=-0.4, head=(0.0, 0.15, 0.0), look=(0.3, 0.0))
        b = abs(math.sin(t * 6)); P['rh'] = (0.35, 1.7 + 0.1 * b, 0.15); P['lh'] = (-0.35, 1.7 + 0.1 * b, 0.15); P['rpalm'] = (0, 0, 1.0); P['lpalm'] = (0, 0, 1.0); return P
    return None
TAM_BUCKET = (-2.6, 0.0, 3.8)
NOSE_BONK = V((1.21, 1.48, 1.0))                            # the sniffing dragon's nose (dragon.py, bonk pose head (0, 1.6, 3.2))
TAM_BONK_PATH = [V(TAM_BUCKET), V((-0.6, 0.0, 2.6)), V((1.05, 0.0, 1.75))]   # around the AFK hero (-1.6, 1.2), >= 1.5 m clear
TAM_BONK_YAW = math.atan2(NOSE_BONK[0] - 1.05, NOSE_BONK[2] - 1.75)
def poly(pts, u):
    """position + heading at fraction u of a polyline (heading blends over the corners); also returns its length"""
    Ls = [float(np.linalg.norm(b - a)) for a, b in zip(pts, pts[1:])]; L = sum(Ls); d = u * L
    hs = [math.atan2(b[0] - a[0], b[2] - a[2]) for a, b in zip(pts, pts[1:])]
    for i, l in enumerate(Ls):
        if d <= l or i == len(Ls) - 1:
            f = min(1.0, d / l) if l > 0 else 1.0; pos = pts[i] + (pts[i + 1] - pts[i]) * f; h = hs[i]
            if i > 0 and d < 0.35: h = hs[i - 1] + (hs[i] - hs[i - 1]) * (0.5 + 0.5 * d / 0.35)
            if i < len(Ls) - 1 and l - d < 0.35: h = hs[i] + (hs[i + 1] - hs[i]) * 0.5 * (1 - (l - d) / 0.35)
            return pos, h, L
        d -= l
def tam_pose(t):
    sc = scene(t)
    P = dict(base=TAM_BUCKET, yaw=0.5, eyes='open', mouth='neutral', brow=0.0, head=(0.0, 0.05, 0.0), look=(0.0, 0.0))
    P['rh'] = (0.2, 0.62, 0.15); P['lh'] = (-0.2, 0.62, 0.15)
    if sc == 'tam':
        st = 0.5 + 0.5 * math.sin((t - cut_t('tam')) * 9); P['crouch'] = 0.12 * st; P['lean'] = 0.25 * st; P['eyes'] = 'half'; P['mouth'] = 'grit'; P['brow'] = -0.5
        P['rh'] = (0.12, 0.42 + 0.05 * st, 0.3); P['lh'] = (-0.12, 0.42 + 0.05 * st, 0.3); P['rgrip'] = 0.9; P['lgrip'] = 0.9
        if t > T0['03'] + 1.2: P['crouch'] = 0.0; P['lean'] = 0.0; P['eyes'] = 'open'; P['mouth'] = 'frown'; P['rh'] = (0.2, 0.62, 0.15); P['lh'] = (-0.2, 0.62, 0.15); P['head'] = (0.0, -0.15, 0.0)
        return P
    if sc in ('land', 'afk', 'flee'):
        P['yaw'] = 0.0 if sc != 'flee' else 2.6; P['eyes'] = 'wide'; P['mouth'] = 'o'; P['brow'] = -0.7; P['look'] = (0.0, 0.3); P['head'] = (0.0, 0.15, 0.0); return P
    if sc == 'beat':                                                                                  # looks at the arch
        u = sm(seg01(t, cut_t('beat') + 0.2, cut_t('beat') + 0.6)); P['yaw'] = 0.0; P['eyes'] = 'open'; P['brow'] = 0.2
        P['head'] = (0.4 * u, 0.12, 0.0); P['look'] = (0.3 * u, 0.1); return P
    if sc in ('pov_arch', 'pov_drag'): return P                                                       # (not drawn: we see through his eyes)
    if sc == 'beat2':                                                                                 # turned to the dragon: decided
        P['yaw'] = 2.7; P['eyes'] = 'open'; P['brow'] = 0.75; P['mouth'] = 'grit'; P['head'] = (0.0, 0.08, 0.0); P['look'] = (0.0, 0.05); return P
    if sc == 'bonk':
        P['eyes'] = 'open'; P['brow'] = 0.75; P['mouth'] = mouth_for(t, ('07',), 'grit')
        a0 = cut_t('bonk')
        if t < T_GRAB + 0.25:                                                                         # turn to Bram, snatch his pan
            P['yaw'] = 2.7 + 1.25 * sm(seg01(t, a0, a0 + 0.3)); P['rh'] = lerp3((0.2, 0.62, 0.15), (0.18, 0.95, 0.42), sm(seg01(t, a0 + 0.1, T_GRAB)))
            P['rgrip'] = 0.95; P['_pan'] = t >= T_GRAB; return P
        w = seg01(t, T_GRAB + 0.25, T_BONK - 0.3); pos, yw, L = poly(TAM_BONK_PATH, w)
        P['base'] = tuple(pos); P['yaw'] = yw
        if 0 < w < 1: P['walk'] = L * w * 8.0; P['stride'] = 0.4; P['lift'] = 0.14; P['lean'] = 0.12
        if w >= 1: P['yaw'] = TAM_BONK_YAW
        sw = sm(seg01(t, T_BONK - 0.25, T_BONK))
        P['rh'] = lerp3((0.25, 1.55, -0.1), (0.12, 1.0, 0.6), sw) if t > T_BONK - 0.45 else (0.25, 1.0, 0.25); P['rgrip'] = 0.95
        P['_pan'] = True; return P
    if sc == 'chase':
        z = tam_chase_z(t); P['base'] = (lerp(1.05, -0.2, sm(seg01(t, T_CHASE[0], T_CHASE[0] + 1.0))), 0.0, z); P['yaw'] = 0.0; P['walk'] = (z - 1.75) * 10.0; P['stride'] = 0.45; P['lift'] = 0.16; P['lean'] = 0.2
        P['eyes'] = 'wide'; P['mouth'] = 'o'; P['brow'] = -0.6
        P['rh'] = (0.25, 1.0, 0.3); P['lh'] = (-0.25, 1.0, -0.1); P['_pan'] = True; return P
    if sc in ('bed2', 'bed3'):
        P = dict(eyes='wide' if sc == 'bed2' else 'open', mouth='o' if sc == 'bed2' else 'smile', brow=-0.4, head=(0.0, 0.05, 0.0), look=(0.0, 0.0), lean=0.05)
        in_bed(P, TAM['h']); P['rh'] = (0.22, 0.6, 0.25); P['lh'] = (-0.22, 0.6, 0.25)
        if sc == 'bed3' and t > T_BED3[1] + 0.3: P['look'] = (0.0, 0.05); P['brow'] = -0.3; P['mouth'] = 'smile'                  # grins at us
        return P
    if sc == 'quest':
        P['base'] = (-2.0, 0.0, 3.0); P['yaw'] = 1.2; P['eyes'] = 'open'; P['mouth'] = 'smile'; return P
    if sc == 'cheer':
        P['base'] = (-0.6, 0.0, 2.6); P['yaw'] = 0.6; P['eyes'] = 'open'; P['mouth'] = 'smile'; P['brow'] = -0.3; P['look'] = (0.0, 0.05)
        b = abs(math.sin(t * 6)); P['base'] = (-0.6, 0.12 * b, 2.6); P['rh'] = (0.3, 1.25, 0.1); P['lh'] = (-0.3, 1.25, 0.1); P['rpalm'] = (0, 0, 1.0); P['lpalm'] = (0, 0, 1.0); return P
    if sc == 'stroll':
        z0, z1 = zpath(1.25, T_X5, T_STROLL[0], T_STROLL[1] + 0.6); walk(P, (-0.1, 0.0, z0), (0.0, 0.0, z1), t, T_STROLL[0], T_STROLL[1] + 0.6); P['eyes'] = 'half'; P['mouth'] = 'o'; P['brow'] = -0.2; P['head'] = (0.15, 0.2, 0.0)
        P['rh'] = (0.15, 0.95, -0.15); P['lh'] = (-0.15, 0.95, -0.15); return P
    return P
TAM_CV = (SIGN_Z - 1.75) / (T_X3 - T_CHASE[0])              # Tam's sprint speed: from the bonk spot to the arch
def tam_chase_z(t): return 1.75 + TAM_CV * max(0.0, t - T_CHASE[0])
D_NOSE = 4.45                                              # dragon nose ahead of its base (run pose, head low)
def dragon_chase_z(t):
    gap = 5.45 + 1.2 * (1 - sm(seg01(t, T_CHASE[0], T_X3)))  # nose stays >= 1 m behind Tam's back
    return max(D_LAND[2], tam_chase_z(t) - gap)
HERO_P = (-1.6, 0.0, 1.2)
def hero_pose(t):
    sc = scene(t)
    if sc not in ('land', 'afk', 'flee', 'beat', 'pov_arch', 'pov_drag', 'beat2', 'bonk', 'quest', 'cheer'): return None
    P = dict(base=HERO_P, yaw=0.35, eyes='half', mouth='neutral', brow=0.0, head=(0.0, -0.1, 0.0), look=(0.0, -0.2), cape_sway=0.06 * math.sin(t * 1.3))
    P['rh'] = (0.25, 0.98, 0.15); P['lh'] = (-0.25, 0.98, 0.15)
    if sc == 'quest':
        P['eyes'] = 'open'; P['head'] = (0.0, 0.1, 0.0)
        if t >= T_TRUDGE[0]:
            walk(P, HERO_P, (-0.2, 0.0, 12.0), t, *T_TRUDGE, rate=5.0); P['lean'] = 0.15; P['head'] = (0.0, -0.25, 0.0); P['eyes'] = 'half'
    if sc == 'cheer': return None
    return P
D_LAND = V((0.6, 0.0, -3.2))
T_X4 = next(T_X3 + k / 200 for k in range(800) if dragon_chase_z(T_X3 + k / 200) + D_NOSE >= SIGN_Z)
def dragon_pose(t):
    sc = scene(t)
    if sc in ('land', 'afk', 'flee', 'beat', 'pov_arch', 'pov_drag', 'beat2'):
        u = seg01(t, T_LAND - 0.6, T_LAND); y = 6.0 * (1 - sm(u)) if u < 1 else 0.0
        P = dict(base=tuple(D_LAND + V((0, y, 0))), yaw=0.15, head=(0.0, 3.4, 2.5), hpitch=0.1, wing=1.0 - 0.7 * sm(seg01(t, T_LAND, T_LAND + 0.6)),
                 flap=0.35 * math.sin(t * 9) * (1 - sm(seg01(t, T_LAND, T_LAND + 0.5))), lie=0.55, tail=0.2 * math.sin(t * 1.3), eye=1.0)
        r = win(t, T_ROAR - 0.1, T_ROAR + 1.1, 0.25)
        if r > 0: P['jaw'] = r; P['hpitch'] = 0.1 + 0.35 * r; P['head'] = (0.0, 3.4 + 0.3 * r, 2.5); P['wing'] = max(P['wing'], 0.7 * r)
        if sc in ('beat', 'pov_arch', 'pov_drag', 'beat2'):
            lo = sm(seg01(t, cut_t('pov_drag') + 0.2, cut_t('beat2') + 0.4))
            P['head'] = (0.0, 3.1 - 1.5 * lo, 2.6 + 0.6 * lo); P['hpitch'] = -0.1 * lo; P['hyaw'] = 0.25 * math.sin(t * 2.2) * lo
            P['blink'] = 1.0 if int(t * 3) % 4 == 0 else 0.0
        return P
    if sc == 'bonk':
        P = dict(base=tuple(D_LAND), yaw=0.15, head=(0.0, 1.6, 3.2), hpitch=-0.1, wing=0.3, lie=0.5, tail=0.2 * math.sin(t * 1.3),
                 hyaw=0.2 * math.sin(t * 2.2) * (1 - sm(seg01(t, T_BONK - 0.6, T_BONK - 0.3))))
        hit = sm(seg01(t, T_BONK, T_BONK + 0.12)) * (1 - 0.5 * sm(seg01(t, T_BONK + 0.4, T_BONK + 0.9)))
        if hit > 0: P['head'] = (0.0, 1.6 + 0.7 * hit, 3.2 - 0.6 * hit); P['hpitch'] = 0.3 * hit; P['blink'] = 1.0 if t < T_BONK + 0.3 else 0.0
        if t > T_BONK + 0.3: P['jaw'] = 0.8; P['hpitch'] = 0.3
        return P
    if sc == 'chase':
        z = dragon_chase_z(t); P = dict(base=(D_LAND[0], 0.0, z), yaw=0.0, head=(0.0, 2.3, 3.3), hpitch=-0.1, wing=0.0, lie=0.35, jaw=0.6 + 0.3 * math.sin(t * 7))
        DG.run(P, (z - D_LAND[2]) * 2.6, 1.0 if z > D_LAND[2] + 0.05 else 0.0); return P
    if sc == 'cave':
        P = dict(base=tuple(CAVE + V((0, 0.55, -0.6))), yaw=0.35, head=(0.0, 2.6, 2.4), hpitch=0.0, wing=0.1, lie=0.3, tail=0.3)
        u = seg01(t, T_HOARD[1], T_HOARD[1] + 1.4)
        P['hyaw'] = 0.5 * math.sin(u * PI * 2) if u < 1 else 0.0; P['blink'] = 1.0 if (T_HOARD[1] + 0.3 < t < T_HOARD[1] + 0.45 or T_HOARD[1] + 0.6 < t < T_HOARD[1] + 0.75) else 0.0
        return P
    return None
def vil_pose(i, t):
    sc = scene(t); spots = [(2.4, 0.0, 2.4), (-3.4, 0.0, 4.6)]
    if sc == 'tam':
        P = dict(base=spots[i], yaw=-1.8 if i == 0 else 2.2, eyes='half', mouth='smile', brow=-0.3, head=(0.0, 0.1 * abs(math.sin(t * 8)), 0.0), look=(0.0, 0.0))
        P['rh'] = (0.25, 1.0, 0.25); P['lh'] = (-0.25, 1.0, 0.2); return P
    if sc in ('land', 'afk'):
        P = dict(base=spots[i], yaw=PI - 0.3, eyes='wide', mouth='o', brow=-0.7, head=(0.0, 0.2, 0.0), look=(0.0, 0.3)); P['rh'] = (0.3, 1.5, 0.2); P['lh'] = (-0.3, 1.5, 0.2); return P
    if sc == 'flee':
        x_ = (0.9, -1.2)[i]; z0, z1 = zpath(3.4, FLEE_X[i], T_RUN[0] - 0.1, T_RUN[1] + 0.6)
        P = dict(base=(x_, 0.0, z0), yaw=0.0, eyes='wide', mouth='o', brow=-0.7, head=(0.0, 0.1, 0.0))
        run_pose(P, (x_, 0.0, z0), (x_ * 0.8, 0.0, z1), t, T_RUN[0] - 0.1, T_RUN[1] + 0.6); P['rh'] = (0.3, 1.5, 0.2); P['lh'] = (-0.3, 1.5, 0.2); return P
    if sc == 'cheer':
        b = abs(math.sin(t * 6 + i)); P = dict(base=(0.4 + 1.2 * i, 0.0, 1.6 + 0.8 * i), yaw=(-0.785, -1.48)[i], eyes='open', mouth='smile', brow=-0.3)
        P['rh'] = (0.3, 1.65 + 0.1 * b, 0.1); P['lh'] = (-0.3, 1.65 + 0.1 * b, 0.1); P['rpalm'] = (0, 0, 1.0); P['lpalm'] = (0, 0, 1.0); return P
    return None

# =====================================================================================================================
#                                                      CAMERA
# =====================================================================================================================
def cam_shot(t):
    sc = scene(t); a = cut_t(sc); b = cut_end(sc); u = sm(seg01(t, a, b))
    if sc == 'run1':                                                           # Bram runs at the lens; the sign behind him on the right
        bz = path_z(BRAM_V, T_X1, min(t, T_X1 + 0.15)); cz = min(bz + 2.9, 12.3); ty = 2.05 + 1.1 * sm(seg01(t, T_X1 - 0.9, T_X1 + 0.1))           # tilt up: MILLBROOK as he passes under
        return V((0.75, 1.45, cz)), V((0.2, ty, cz - 6.0)), 40.0
    if sc in ('bed1', 'bed1b', 'bed1c', 'bed2', 'bed3'):
        ty = 1.12 if sc in ('bed1', 'bed1b', 'bed1c') else 0.92                    # side 3/4, close: the sleeper is half the frame
        return BR + V((0.62, 1.72, -0.95)) + V((-0.06, -0.04, 0.12)) * u, BED_C + V((0.0, ty - 0.12, -0.3)), 29.0
    if sc == 'barrel': return lerp3((1.3, 1.5, 12.4), (1.1, 1.5, 11.9), u), V((0.1, 2.15, 6.6)), 38.0
    if sc == 'tam': return lerp3((-1.4, 1.05, 5.8), (-1.55, 1.0, 5.5), u), V((-2.75, 0.95, 3.6)), 36.0
    if sc == 'land': return lerp3((2.2, 1.0, 5.0), (2.0, 1.0, 4.6), u), V((0.6, 3.4, -3.2)), 50.0              # low, the dragon drops in
    if sc == 'afk': return lerp3((-0.6, 1.65, 4.0), (-0.7, 1.65, 3.7), u), V((-0.9, 2.0, -0.5)), 50.0
    if sc == 'flee': return V((0.6, 1.55, 12.9)), V((-0.3, 2.2, 5.0)), 52.0
    if sc == 'beat': return lerp3((-2.75, 1.0, 5.3), (-2.8, 1.0, 5.05), u), V((-2.6, 0.9, 3.8)), 34.0
    if sc == 'pov_arch': return lerp3((-2.55, 1.2, 4.0), (-2.2, 1.25, 4.6), u), V((0.0, 2.7, 9.0)), 44.0       # his eyes: the gate
    if sc == 'pov_drag': return lerp3((-2.6, 1.2, 3.6), (-2.45, 1.2, 3.25), u), V((0.5, 2.0, -3.0)), 46.0      # his eyes: AFK hero + dragon
    if sc == 'beat2': return lerp3((-1.95, 1.05, 2.45), (-2.05, 1.05, 2.65), u), V((-2.6, 0.95, 3.8)), 32.0
    if sc == 'bonk':
        if t < T_GRAB + 0.3: return V((-1.6, 1.15, 5.4)), V((-3.0, 1.05, 3.4)), 40.0                      # the snatch
        k = sm(seg01(t, T_GRAB + 0.3, T_BONK - 0.35)); return V((2.7, 1.2, 3.6)), lerp3((-0.6, 1.0, 2.6), (0.9, 1.35, 1.3), k), 46.0
    if sc == 'chase':
        cz = min(tam_chase_z(min(t, T_X3 + 0.1)) + 3.6, 13.2); return V((0.9, 1.45, cz)), V((0.2, 2.1, cz - 6.0)), 58.0
    if sc == 'cave': return CAVE + V((1.3, 3.0, 4.4)) + V((0.0, 0.0, -0.3)) * u, CAVE + V((0, 1.5, 0.0)), 64.0
    if sc == 'quest':
        if t < T_TRUDGE[0]: return V((-0.7, 1.65, 3.7)), V((-1.3, 1.6, 0.8)), 42.0
        return V((2.8, 2.2, 0.0)), V((-0.8, 1.2, 9.0)), 54.0
    if sc == 'cheer': return lerp3((1.6, 1.5, 5.6), (1.4, 1.45, 5.2), u), V((-0.6, 1.2, 2.2)), 50.0
    if sc == 'stroll':
        z = path_z(1.25, T_X5, min(t, T_X5 + 0.1)); cz = min(z + 2.5, 11.8); ty = 1.55 + 1.5 * sm(seg01(t, T_X5 - 1.2, T_X5 + 0.1))
        return V((0.7, 1.35, cz)), V((0.0, ty, cz - 6.0)), 38.0
    return BR + V((0.9, 1.45, -1.3)), BED_C + V((0.0, 1.05, -0.2)), 50.0

# =====================================================================================================================
#                                                      WORLD
# =====================================================================================================================
def respawn_out(Q, t, tx, life=0.55): return fx.dissolve(Q, t, tx, life=life, glow=(170, 230, 255), drift=(0, 1.3, 0)) if t >= tx else Q
def respawn_in(Q, t, ta, tb):
    """re-assemble: the dissolve run backwards between ta and tb"""
    if t >= tb: return Q
    if t < ta: return []
    life = tb - ta; return fx.dissolve(Q, life - (t - ta), 0.0, life=life, glow=(170, 230, 255), drift=(0, 1.3, 0))
def place(sc):
    if sc.startswith('bed'): return 'bed'
    if sc == 'cave': return 'cave'
    return 'village'
def world(t, cam, fov):
    sc = scene(t); pl = place(sc); layers = []; L = []
    eve = sc == 'stroll' or sc == 'bed3'
    if pl == 'village':
        layers += [get_set('v'), get_set('sky'), sign_q()]
        BP = bram_pose(t)
        if BP is not None:
            Q = bram_q(BP)
            if sc == 'run1':
                g = grip_pt(BP, 'r', 0.05, 0.0) if '_rwrist' in BP else None
                if g is not None:
                    Rs = hd.Ry(BP.get('yaw', 0.0)) @ hd.Rx(0.18 * math.sin(BP['walk'] - 0.6)) @ hd.Ry(PI / 2)
                    Q += suitcase(g + Rs @ V((0, -0.21, 0)) + hd.Ry(BP.get('yaw', 0.0)) @ V((0.05, 0, 0)), Rs)
                Q = respawn_out(Q, t, T_X1)
            if sc == 'flee': Q = respawn_out(Q, t, FLEE_X[2])
            if sc in ('tam', 'beat', 'pov_arch', 'pov_drag', 'beat2') or (sc == 'bonk' and t < T_GRAB):      # his frying pan (planted)
                Q += pan(grip_pt(BP, 'r', 0.05, 0.0), hd.Ry(BP['yaw']) @ V((0.15, -0.9, 0.35)))
            layers.append(Q)
        TP = tam_pose(t)
        if TP is not None and sc not in ('run1', 'barrel', 'pov_arch', 'pov_drag'):
            Q = hd.human(TAM, TP); Q += sword_back(TP)
            if TP.get('_pan'): g = grip_pt(TP, 'r', 0.05, 0.0); Q += pan(g, hd.Ry(TP['yaw']) @ V((0.0, 0.35, 1.0)) if sc == 'bonk' else hd.Ry(TP['yaw']) @ V((0.2, -0.3, -1.0)))
            if sc == 'tam': Q += bucket(tuple(V(TP['base']) + hd.Ry(TP['yaw']) @ V((0.0, 0.0, 0.32)) + V((0, 0.0, 0))))
            elif sc not in ('chase', 'stroll'): Q += bucket(TAM_BUCKET + V((0.25, 0, 0.35)))
            if sc == 'chase': Q = respawn_out(Q, t, T_X3)
            if sc == 'stroll': Q = respawn_out(Q, t, T_X5)
            layers.append(Q)
        HP_ = hero_pose(t)
        if HP_ is not None: layers.append(dtx.knight(HP_))
        DP = dragon_pose(t)
        if DP is not None:
            Q = DG.dragon(DP)
            if sc == 'chase': Q = respawn_out(Q, t, T_X4, life=0.58)
            layers.append(Q)
            if sc in ('land',) and T_LAND <= t < T_LAND + 1.2: layers.append(fx.dust(t, T_LAND, D_LAND, life=1.2, n=26, r0=1.5, r1=3.8, size=0.3))
        for i in range(2):
            vp = vil_pose(i, t)
            if vp is not None:
                Q = hd.human(VILS[i], vp)
                if sc == 'flee': Q = respawn_out(Q, t, FLEE_X[i])
                layers.append(Q)
        if sc == 'barrel':
            c = barrel_c(t); dart = max(-1.0, min(1.0, 2.2 * math.sin((t - T_BARREL[0]) * 4.2)))
            Q = upright_barrel(c) + bram_q(dict(base=tuple(c), yaw=0.0, crouch=0.08, eyes='wide', mouth='grit', brow=-0.5, head=(0.45 * dart, 0.0, 0.0),
                                                look=(0.35 * dart, 0.0), rh=(0.24, 0.95, 0.12), lh=(-0.24, 0.95, 0.12)))
            layers.append(respawn_out(Q, t, T_X2))
        if sc == 'bonk' and T_BONK <= t < T_BONK + 0.4: layers.append(fx.sparks(t, T_BONK, tuple(NOSE_BONK + V((0, 0.15, 0.1))), life=0.4, n=14, r=0.6, seed=4))
        if sc == 'flee': layers.append(fx.sparks(t, T_RUN[1], (0.0, 1.0, 9.2), life=0.4, n=10, r=0.6, hot=(220, 240, 255), cool=(120, 180, 255)))
        sun = 0.35 if eve else 1.0
        L = [((40, 22, -40), (255, 210, 160), 2.6 * sun), ((-20, 18, 20), (176, 186, 226), 0.9), ((-1.5, 3.5, 6.0), (255, 226, 190), 0.7 * sun)]
        if eve:
            for hs in HOUSES[:4]: L.append(((hs[0] * 0.8, 1.6, hs[1] * 0.8), (255, 190, 120), 0.8))
            for sx in (-1, 1): L.append(((sx * (ARCH_X - 0.36), 3.0, SIGN_Z + 0.4), (255, 196, 120), 1.3))    # the gate lanterns
        if sc == 'bonk' and T_BONK <= t < T_BONK + 0.2: L.append((tuple(NOSE_BONK + V((0, 0.4, 0.5))), (255, 240, 200), 2.0))
    elif pl == 'bed':
        who = 'b' if sc in ('bed1', 'bed1b', 'bed1c') else 't'
        layers += [get_set('b'), bed_q(QUILT_B if who == 'b' else QUILT_T)]
        P = bram_pose(t) if who == 'b' else tam_pose(t)
        Q = bram_q(P) if who == 'b' else hd.human(TAM, P)
        if sc == 'bed1': Q = respawn_in(Q, t, *T_BED1)
        if sc == 'bed1b': Q = respawn_in(Q, t, cut_t('bed1b'), cut_t('bed1b') + 0.55)
        if sc == 'bed1c': Q = respawn_in(Q, t, cut_t('bed1c'), cut_t('bed1c') + 0.5)
        if sc == 'bed2': Q = respawn_in(Q, t, *T_BED2)
        if sc == 'bed3': Q = respawn_in(Q, t, *T_BED3)
        layers.append(Q)
        L = [(tuple(BR + V((-2.2, 1.8, 0.2))), (255, 220, 170), 1.15), (tuple(BR + V((1.4, 1.3, 1.5))), (255, 190, 110), 1.0), (tuple(BR + V((0.5, 2.4, -2.0))), (220, 210, 230), 0.7)]
    else:
        layers += [get_set('c')]
        DP = dragon_pose(t); Q = DG.dragon(DP); Q = respawn_in(Q, t, *T_HOARD); layers.append(Q)
        L = [(tuple(CAVE + V((3.5, 2.5, 2.5))), (255, 150, 70), 1.8), (tuple(CAVE + V((-3.5, 2.5, 2.0))), (255, 150, 70), 1.6), (tuple(CAVE + V((0, 1.0, 1.0))), (255, 210, 110), 1.2)]
    return layers, L
def frame_low(t):
    pos, tgt, fov = cam_shot(t); cam = Camera.look(tuple(pos), tuple(tgt))
    layers, L = world(t, cam, fov); pl = place(scene(t))
    fog = {'village': (226, 196, 170), 'bed': (40, 30, 26), 'cave': (24, 18, 18)}[pl]
    R = Renderer(W, H, fog=fog)
    amb = {'village': 0.48, 'bed': 0.32, 'cave': 0.26}[pl]
    if scene(t) in ('stroll',): amb = 0.36
    img, vi, zb = zrender(R, cam, layers, L, fov=fov, fog_start=40, fog_end=300, ambient=amb, return_z=True)
    a = look.outline(np.asarray(img).astype(np.float32), zb)
    a = np.clip((a * np.array([1.04, 1.0, 0.96]) - 120) * 1.22 + 122, 0, 255)
    if scene(t) == 'stroll': a = a * np.array([0.82, 0.78, 0.95])
    return post.ps1(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), levels=6), (R, vi, cam, fov, zb)

# =====================================================================================================================
#                                                      OVERLAYS (1080 x 1920)
# =====================================================================================================================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else x
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(att='DENEME 4012' if TRL else 'ATTEMPT 4012', afk='AFK', quest='GÖREV: EJDERHAYI ÖLDÜR' if TRL else 'QUEST: SLAY THE DRAGON',
          far='3 DAĞ ÖTEDE' if TRL else '3 MOUNTAINS AWAY', cov=("NPC'LER NEDEN", 'KÖYDEN', 'ÇIKAMAZ?') if TRL else ("WHY CAN'T NPCS", 'LEAVE THEIR', 'VILLAGE?'))
for _s in [TX['att'], TX['afk'], TX['quest'], TX['far'], *TX['cov']]: font.check(_s)
GLD = (255, 214, 96); WHT = (246, 242, 230)
def cover(d, t):
    if not (0 <= t < 2.0): return
    sc = (9, 10, 11); y = 250; ys = []
    for i, s in enumerate(TX['cov']): ys.append(y); y += 8 * sc[i] + 22
    w = max(tw(s, c) for s, c in zip(TX['cov'], sc))
    d.rectangle([540 - w / 2 - 30, ys[2] - 14, 540 + w / 2 + 30, ys[2] + 8 * sc[2] + 18], fill=(150, 40, 40))
    for s, c, yy, col in zip(TX['cov'], sc, ys, (WHT, WHT, (255, 240, 120))): ctext(d, s, yy, c, col, o=6)
def sign_text(im, cf):
    """the MILLBROOK lettering, mapped in perspective onto whichever board face looks at the camera. Depth-tested: the board face
    alone is z-rendered and the text shows only where nothing stands in front of it (no text painted over Bram or the dragon)."""
    R, vi, cam, fov, zb = cf
    for BOARD in BOARDS:
        pts = []
        for p in BOARD:
            q = R.project(tuple(p), vi)
            if q is None: pts = None; break
            pts.append((q[0] * S, q[1] * S))
        if pts is None: continue
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        if max(xs) < 0 or min(xs) > 1080 or max(ys) < 0 or min(ys) > 1920 or (max(xs) - min(xs)) < 20: continue
        a = (pts[1][0] - pts[0][0]) * (pts[3][1] - pts[0][1]) - (pts[1][1] - pts[0][1]) * (pts[3][0] - pts[0][0])
        if a <= 0: continue                                                                          # this face looks away
        f = hd.face(BOARD, (255, 0, 255))
        _, _, zb_b = zrender(Renderer(W, H), cam, [[f]], [], fov=fov, fog_start=40, fog_end=300, ambient=1.0, cull=False, return_z=True)
        zb_b = np.asarray(zb_b, np.float32); zf = np.asarray(zb, np.float32)
        m = (zb_b > 0) & (zf <= zb_b * 1.003 + 1e-7)
        if not m.any(): continue
        mapped = post.map_texture(im.copy(), pts, SIGN_TEX, Image.BILINEAR)
        mk = Image.fromarray((m * 255).astype(np.uint8)).resize(im.size, Image.NEAREST)
        im = Image.composite(mapped, im, mk)
    return im
def bubble(d, cf, head, text, col=(250, 248, 240), fg=(20, 20, 24), sc=6):
    R, vi = cf[:2]; q = R.project(tuple(V(head) + V((0, 0.55, 0))), vi)
    if q is None: return
    x, y = q[0] * S, q[1] * S; w = tw(text, sc) + 40; h = 7 * sc + 30
    d.rectangle([x - w / 2 - 5, y - h - 5, x + w / 2 + 5, y + 5], fill=(0, 0, 0)); d.rectangle([x - w / 2, y - h, x + w / 2, y], fill=col)
    d.polygon([(x - 14, y), (x + 14, y), (x - 4, y + 22)], fill=col)
    look.draw_cells(d, look.text_cells(text, int(x - tw(text, sc) / 2), int(y - h + 15), sc, fg), 0)
def overlays(im, t, cf):
    sc = scene(t)
    if place(sc) == 'village': im = sign_text(im, cf)
    d = ImageDraw.Draw(im)
    if sc == 'bed1' and t >= T_ATT:
        pop = 1 - sm(seg01(t, T_ATT, T_ATT + 0.12)); s_ = 9 + int(3 * pop)
        d.rectangle([540 - tw(TX['att'], s_) / 2 - 30, 360, 540 + tw(TX['att'], s_) / 2 + 30, 360 + 7 * s_ + 40], fill=(16, 14, 34), outline=GLD, width=6)
        ctext(d, TX['att'], 380, s_, GLD, o=0)
    HP_ = hero_pose(t)
    if HP_ is not None and (sc in ('afk', 'beat', 'pov_arch', 'pov_drag', 'beat2', 'bonk') or (sc == 'quest' and t < T_QUEST - 0.1)):
        bubble(d, cf, V(HP_['base']) + V((0, 1.95, 0)), TX['afk'], sc=7)
    if sc == 'quest' and t >= T_QUEST:
        op = sm(seg01(t, T_QUEST, T_QUEST + 0.15)); y0 = 330; s1 = 7; s2 = 8
        w = max(tw(TX['quest'], s1), tw(TX['far'], s2)) + 60; hh = int((7 * s1 + 7 * s2 + 80) * op)
        d.rectangle([540 - w / 2 - 8, y0 - 8, 540 + w / 2 + 8, y0 + hh + 8], fill=(214, 190, 120)); d.rectangle([540 - w / 2, y0, 540 + w / 2, y0 + hh], fill=(16, 14, 34))
        if op >= 1: ctext(d, TX['quest'], y0 + 24, s1, WHT, o=0); ctext(d, TX['far'], y0 + 24 + 7 * s1 + 26, s2, (255, 120, 110), o=0)
    if sc == 'bonk':
        DP = dragon_pose(t)
        if t >= T_BONK: fx.popnum(d, t, T_BONK, '-1', 700, 640, (255, 90, 80), life=0.9, sc=12)
    cover(d, t)
    return im
SUBS = look.WordPop(SCR, LINES, W, H, S, {'T': (244, 240, 58), 'B': (250, 248, 240), 'M': (255, 200, 220)}, sub_y=0.64,
                    hil={'SIGN', 'BED', 'FOUR', 'USELESS', 'DRAGON', 'AFK', 'LIZARD', 'CHASE', 'HIS', 'MOUNTAINS', 'LONG', 'SHORTCUT', 'AGAIN'}) if 'words' in SCR and not TRL else None
from nightkit import cta
CTA = cta.Achievement(t0=T_CHEER + 0.4, lang=SUB_LANG, dur=F(1.5) if ENDING == 'cheer' else F(0.5), y=560)
def frame_final(t):
    if t >= DUR: t = t - DUR
    if ENDING == 'cheer' and t >= T_TAIL: t = t - DUR             # the loop tail: the opening shot at t < 0
    sc = scene(t); img, cf = frame_low(t); arr = post.upscale(img, S)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); im = overlays(im, t, cf); arr = np.asarray(im).astype(np.float32)
    if sc == 'land': arr = fx.shake(arr, t, T_LAND, 0.45, 26); arr = fx.shake(arr, t, T_ROAR, 0.6, 12)
    if sc == 'bonk': arr = fx.zoom_punch(arr, t, T_BONK, 0.3, 0.12, 0.55, 0.35); arr = fx.flash(arr, t, T_BONK, 0.06, (255, 255, 255), 0.4)
    if sc == 'chase': arr = fx.speed_lines(arr, t, 0.35, 0.5, 0.45)
    for tx_ in (T_X1, T_X2, T_X3, T_X5):
        arr = fx.flash(arr, t, tx_, 0.08, (200, 236, 255), 0.35)
    if sc in ('beat', 'pov_arch', 'pov_drag', 'beat2'): arr = fx.vignette(arr, 0.3, (30, 20, 10))
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = sorted(set([round(a + (cut_end(n_) - a) * f, 2) for n_, a in CUTS for f in (0.3, 0.8)]))
    elif TEST == 'loop': ts = [0.0, round(DUR - 1 / FPS, 3), round(DUR - 0.3, 3)]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)).resize((tw_, th), Image.LANCZOS) for x in ts]
    per_ = int(os.environ.get('PER', '9')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / 1.2:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_vr.png')); print('test written', DUR, round(DUR / 1.2, 2), SEQS); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=cut_end(nm), action=nm) for nm, a in CUTS], texts=lambda: [('hud', s, 9) for s in TX['cov']])

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def build_audio(path):
    import soundfile as _sf
    s = Sound(DUR, loop=False, seed=91); sr = s.sr; n = s.n; t = s.t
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
    BED += s.filt(s.rng.normal(0, 1, n), lo=80, hi=700) * 0.012
    for k in range(int(DUR / 1.6)):
        x = 0.4 + k * 1.6 + 0.6 * hsh(k, 3)
        if not (T_LAND - 0.5 < x < T0['10']): tone(x, 88 + int(5 * hsh(k, 4)), 0.08, 0.005, dec=30); tone(x + 0.09, 91 + int(4 * hsh(k, 5)), 0.07, 0.004, dec=30)
    def jig(a, b, v=1.0, bpm=132, k0=0):
        bt = 60 / bpm; x = a; k = k0; mel = [72, 76, 79, 76, 74, 77, 81, 77, 72, 76, 79, 84, 83, 79, 76, 74]; bass = [48, 48, 43, 43, 45, 45, 43, 43]
        while x < b:
            tone(x, mel[k % 16], bt * 0.9, 0.016 * v, dec=7, harm=(1.0, 0.0, 0.3), buf=MUS)
            if k % 2 == 0: tone(x, bass[(k // 2) % 8], bt * 1.8, 0.022 * v, dec=4, harm=(1.0, 0.5, 0.25), buf=MUS)
            x += bt; k += 1
    def drums(a, b, v=1.0, bpm=150):
        bt = 60 / bpm; x = a; k = 0
        while x < b:
            thud(x, 55, 0.1 * v, 0.25, buf=MUS)
            if k % 2: put(MUS, s.filt_short(s.noise(0.08, 300 + k), lo=2000, hi=8000) * np.exp(-s.T(0.08) * 40), x, 0.02 * v)
            tone(x, [38, 38, 41, 36][(k // 2) % 4], bt * 0.9, 0.03 * v, dec=5, harm=(1.0, 0.5, 0.33), buf=MUS); x += bt; k += 1
    jig(0.0, T_LAND - 0.4); drums(T_LAND - 0.2, T_BEAT[0] - 0.05); drums(T_GRAB, T_X3 + 0.2, v=1.1, bpm=172)
    CH = ENDING == 'cheer'
    jig(T0['10'] - 0.2, T_TAIL if CH else DUR + 0.5, v=1.5)
    if CH:                                                       # the tail: the opening jig's bars BEFORE beat 0 + Bram's steps -> seamless loop
        bt = 60 / 132; m_ = int(LOOP_LEN / bt); jig(DUR - m_ * bt, DUR - 0.5 * bt, v=1.0, k0=-m_)
        for k in range(1, int(LOOP_LEN / 0.22) + 1): thud(DUR + 0.1 - k * 0.22, 80, 0.03, 0.12)
    a0 = T0['10'] - 0.3; tt = s.T(DUR - a0); env = np.minimum(1, tt / 0.5)                                   # warm pad under the whole ending (no dips)
    if CH: env = env * (1 - np.clip((tt + a0 - T_TAIL) / 0.4, 0, 1))
    put(MUS, (np.sin(2 * np.pi * 130.8 * tt) + 0.7 * np.sin(2 * np.pi * 196 * tt) + 0.5 * np.sin(2 * np.pi * 261.6 * tt)) * env * (0.85 + 0.15 * np.sin(2 * np.pi * 0.5 * tt)), a0, 0.012)
    d_ = T_BEAT[1] - T_BEAT[0] + 0.2; tt = s.T(d_); env = np.minimum(1, tt / 0.2) * np.minimum(1, (d_ - tt) / 0.2)
    put(MUS, (np.sin(2 * np.pi * 110 * tt) + 0.5 * np.sin(2 * np.pi * 164.8 * tt)) * env, T_BEAT[0], 0.02)
    for x in (T_X1, T_X2, T_RUN[1], T_X3, T_X4, T_X5): put(FX, sfx.dissolve(0.8, int(x * 10)), x, 0.2)
    for x in (T_BED1[0], cut_t('bed1b'), cut_t('bed1c'), T_BED2[0], T_HOARD[0], T_BED3[0]): put(FX, sfx.sparkle(0.6, 8, int(x * 7)), x, 0.12); tone(x + 0.4, 84, 0.2, 0.02, dec=8); tone(x + 0.5, 91, 0.3, 0.02, dec=6)
    for k in range(10): thud(0.1 + k * 0.22, 80, 0.03, 0.12)
    tone(T_ATT, 72, 0.15, 0.02, dec=8); tone(T_ATT + 0.1, 67, 0.3, 0.02, dec=6)
    put(FX, sfx.whoosh(0.7, 200, 1200, 3), T_LAND - 0.7, 0.3); put(FX, sfx.boom(), T_LAND, 0.55)
    tt = s.T(1.3); roar = s.filt_short(s.noise(1.3, 9), lo=80, hi=900) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt)) * np.sin(np.pi * tt / 1.3) ** 0.6
    put(FX, roar, T_ROAR, 0.5); put(FX, sfx.impact(0.9, 70, 35, 10, 1.0), T_ROAR, 0.25)
    put(FX, sfx.whoosh(0.3, 900, 3000, 4), T_BONK - 0.25, 0.25); put(FX, sfx.impact(0.6, 200, 120, 11, 0.6), T_BONK, 0.4)
    for k in range(int((T_X3 - T_CHASE[0]) / 0.18)): thud(T_CHASE[0] + k * 0.18, 50, 0.08, 0.2)
    put(FX, sfx.coins(5, 1.0, 12), T_HOARD[1], 0.15)
    tone(T_QUEST, 79, 0.15, 0.02, dec=8); tone(T_QUEST + 0.12, 84, 0.3, 0.02, dec=5)
    put(FX, sfx.level_up(1.2, 13), T_CHEER, 0.12)
    for k in range(6 if not CH else 0): tone(T_STROLL[0] + 0.2 + k * 0.28, [84, 86, 88, 84, 91, 88][k], 0.22, 0.012, dec=6)       # whistle
    if CTA.on: put(FX, cta.chime(sr), CTA.t0, 1.0)
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        f_ = os.path.join(TTS_DIR, VOICE, f'{k_}.wav')
        if not os.path.exists(f_): continue
        a_, ar = _sf.read(f_); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_); act = np.abs(a_) > 0.02 * np.abs(a_).max()
        g_ = 0.12 if k_ != '13' else 0.07
        a_ = a_ * (g_ / np.sqrt((a_[act] ** 2).mean())); put(NB, a_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -8.0, 0.05, 0.25) if wins else np.ones(n)
    bed = BED * gd + MUS * (0.55 + 0.45 * gd); fxx = FX * (0.6 + 0.4 * gd)
    L = bed + fxx; R_ = np.roll(bed, 700) + np.roll(fxx, 200)
    pk = max(np.abs(L).max(), np.abs(R_).max()); gv = (pk * 1.6 / np.abs(NB).max()) if np.abs(NB).max() > 0 else 0.0
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.16, length=1.6, decay=3.0)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', f'village_respawn_{VOICE}.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'vr')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
