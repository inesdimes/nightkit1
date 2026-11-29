"""WHY DO HEROES EQUIP THE WRONG ITEM? (Insert Disc 2, 29 Nov 2026) ~18 s final (x1.2 after), nightkit HD, 9:16. ABSURD COMEDY.
Brief: briefs/wrong_item.md. Voices: Enes's cloned voice, tools/tts/wi.py (TR: his own takes).
Rule: the equip menu is alphabetical and the boss never waits, so BREAD comes before SWORD. The knight swings the bread anyway (CRIT! 1),
the hungry boss (his belly growls in frame 0) stares at it, eats it and heals to 9999/9999. "Oh no." He opens the menu again, the cursor
races past SWORD, wraps around... BREAD. The last frame IS frame 0 (Enes, 29 Nov: loop like Tutorial Jump).
Subtitles sit at 64 % of the height (Enes, 29 Nov: clear of the IG / YT channel-name strip at the bottom).
Reuses: final_boss arena, never_attack's HD boss + series knight. New: bread, crumbs, equip menu, HP overflow.
Render in sequences:  python tools/render_seq.py examples/wrong_item.py --prefix wi --seqs s1,s2,s3,s4 / --master <out>
Stills: TEST=seq python examples/wrong_item.py -> test_wi.png  (TEST=1.0,2.0 for build seconds)"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font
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

# ======================= props =======================
CRUST = (198, 142, 74); CRUST_D = (150, 98, 48); CRUMB = (240, 218, 168); SCORE = (248, 222, 160)
BREAD_L = 0.52
def bread(hilt, d, up, bite=0.0):
    """a long golden loaf held like a sword: hilt = the hand, d = the direction it points; bite 0..1 breaks off the tip (pale crumb end)"""
    d = nz(d); u, v = hd.frame_for(d, up); h = V(hilt, float)
    L = BREAD_L * (1 - 0.32 * bite); back = 0.1; c = h + d * ((L - back) / 2)
    R = np.column_stack([u, d, v])
    Q = hd.ellip(tuple(c), R, (0.058, (L + back) / 2, 0.05), 12, 7, CRUST, colfn=lambda i, j, cl: CRUST_D if i <= 1 else CRUST)
    for k in range(4):                                                                        # diagonal score cuts on top
        p = c + d * ((k - 1.5) * 0.11 * (L / BREAD_L)) + u * 0.054
        Q += hd.decal(tuple(p), tuple(u), tuple(nz(d * 0.8 + v * 0.6)), 0.018, 0.062, SCORE, lift=0.004)
    if bite > 0.02:                                                                            # torn end
        tip = h + d * (L - 0.01)
        Q += hd.ellip(tuple(tip), R, (0.05, 0.02, 0.043), 8, 4, CRUMB)
    return [q for q in Q if q]
def crumbs(t, t0, origin, n=14, seed=1, spread=1.0, life=0.9):
    """small ballistic crumbs after an impact"""
    if not (t0 <= t < t0 + life): return []
    Q = []; dt = t - t0; o = V(origin, float)
    for i in range(n):
        vel = V((hsh(i, seed) - 0.5, 0.6 + 0.9 * hsh(i, seed + 1), hsh(i, seed + 2) - 0.5)) * V((2.2, 2.0, 2.2)) * spread
        p = o + vel * dt + V((0, -4.9 * dt * dt, 0))
        if p[1] < 0.03: p[1] = 0.03
        s_ = 0.012 + 0.012 * hsh(i, seed + 3)
        Q += hd.bx(tuple(p), hd.Ry(i * 1.3 + dt * 6) @ hd.Rx(i * 0.7), (s_, s_ * 0.8, s_), CRUMB if i % 3 else CRUST)
    return Q

# =====================================================================================================================
#                                                      TIMELINE
# =====================================================================================================================
from nightkit.audio import Sound, duck_envelope
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'wi', 'script.json'), encoding='utf-8'))
KEYS = ['%02d' % i for i in range(0, 9)]
LEAD = {'00': 0.1, '04': 1.5}                                  # 04: the wordless beat (growl + stare) comes first
GAP = {'00': 0.15, '01': 0.3, '02': 0.25, '03': 0.85, '04': 1.65, '05': 0.4, '06': 0.3, '07': 0.2, '08': 0.6}
def _lines():
    t = 0.0; out = []
    for k in KEYS:
        t += LEAD.get(k, 0.0); out.append((k, round(t, 3))); t += SCR['dur'][k] + GAP[k]
    return out, t
LINES, _T_END = _lines(); T0 = dict(LINES)
def tend(k): return T0[k] + SCR['dur'][k]
def ws(k, i): s_ = SCR['sent'][k]; return T0[k] + s_[min(i, len(s_) - 1)][0]
def we(k, i): s_ = SCR['sent'][k]; return T0[k] + s_[min(i, len(s_) - 1)][1]
# beats
T_GROWL0 = 0.45                                                # frame 0: a short belly growl, the boss glances down (plant)
T_LIFT = (tend('01') + 0.3, T0['02'] + 0.1)                    # head fake: the boss heaves the sword up... then leans in to look
T_HIT = we('03', 1) + 0.12                                     # THWACK on the knee
T_WIND = (T_HIT - 0.62, T_HIT - 0.22)
T_BEAT = (tend('03') + GAP['03'] - 0.05, T0['04'] - 0.05)      # wordless beat: long growl, belly -> bread -> boss
T_OFFER = (tend('04') + 0.05, tend('04') + 0.6)                # the knight holds the bread out
T_TAKE = tend('04') + 0.7                                      # the boss pinches the far end
T_TOSS = (tend('04') + 0.95, tend('04') + 1.4)                 # he tosses it up into his mouth
T_CHOMP = T_TOSS[1]
T_HEAL = (T_CHOMP + 0.1, T_CHOMP + 1.0)                        # boss HP floods green and overflows
T_MENU = T0['07'] - 0.25                                       # the equip menu opens
T_EQUIP = tend('07') + 0.12                                    # the cursor wraps around -> BREAD, equip flash
T_BACK = (T_EQUIP, T_EQUIP + 0.55)                             # both blend into the frame-0 poses
DUR = round(tend('08') + GAP['08'], 3); N = int(round(DUR * FPS))
T_Q = (tend('08') - 0.2, DUR)
def fr(x): return int(round(x * FPS))
CUTS = [('open', 0.0), ('inspect', tend('01') + 0.2), ('swing', T0['03'] - 0.1), ('stare', T_HIT + 0.45), ('feed', tend('04') - 0.05),
        ('ohno', T0['06'] - 0.25), ('menu', T_MENU)]
SEQS = [('s1', 0, fr(CUTS[2][1])), ('s2', fr(CUTS[2][1]), fr(CUTS[4][1])), ('s3', fr(CUTS[4][1]), fr(CUTS[5][1])), ('s4', fr(CUTS[5][1]), N)]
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
def per(t, cyc, ph=0.0): return math.sin(2 * PI * cyc * t / DUR + ph)          # periodic in DUR: the loop is seamless
def bite(t): return 1.0 if T_HIT <= t < T_EQUIP else 0.0          # the re-equipped loaf is a fresh one (= frame 0)
def has_bread(t):
    """who holds the bread: 'k' knight, 'b' boss pinch, 'air' tossed, None eaten (until the equip)"""
    if t < T_TAKE or t >= T_EQUIP: return 'k'
    if t < T_TOSS[0]: return 'b'
    if t < T_CHOMP: return 'air'
    return None
def boss_hp(t):
    """display HP fraction (1 = full bar). Hit -> 0.999; heal -> overflow to 1.45 (runs off the frame)"""
    if t < T_HIT or t >= T_EQUIP: return 1.0
    if t < T_HEAL[0]: return 0.999
    return 0.999 + 0.45 * sm(seg01(t, *T_HEAL))

# =====================================================================================================================
#                                                      POSES
# =====================================================================================================================
B_STAND = NA.B_STAND; BYAW = PI
K_POS = (0.05, 0.0, 13.8); K_YAW0 = 2.0                       # frame 0: turned 3/4 to the lens, staring at the bread
def boss_frame0(t):
    P = NA.boss_frame0(t); P['cape_sway'] = 0.15 * per(t, 7)
    g = win(t, T_GROWL0, T_GROWL0 + 0.6, 0.15) if t < 2.0 else 0.0                      # glance down at his belly (embarrassed)
    if g > 0: P['head'] = (0.0, -0.08 - 0.3 * g, 0.0); P['look'] = (0.0, -0.6 * g); P['brow'] = lerp(0.9, -0.4, g); P['mouth'] = 'grit' if g < 0.5 else 'frown'
    return P
def knight_frame0(t):
    P = dict(base=K_POS, yaw=K_YAW0, eyes='wide', mouth='o', brow=-0.6, lean=0.02, cape_sway=0.12 * per(t, 7, 1.0), head=(0.25, 0.38, 0.05), look=(0.3, 0.7))
    P['rh'] = (0.46, 1.42, 0.38); P['rgrip'] = 0.9; P['rpalm'] = (-1.0, 0.0, 0.0)
    P['lh'] = (-0.3, 1.25, 0.35); P['lgrip'] = 0.1; P['lpalm'] = (0.0, 0.0, 1.0)
    P['_bread'] = nz((0.35, 0.8, 0.5))
    sh = 0.03 * per(t, 22)                                                                    # the bread trembles in his fist
    P['rh'] = (P['rh'][0] + sh, P['rh'][1], P['rh'][2])
    return P
def boss_pose(t):
    sc = scene(t)
    if t < 0 or t >= T_BACK[1] or sc == 'open': return boss_frame0(t)
    P = boss_frame0(t); P['head'] = (0.0, -0.08, 0.0)
    if sc == 'menu':                                                                          # full and happy, then back to the frame-0 threat
        Q = dict(P); Q['mouth'] = 'smile'; Q['eyes'] = 'half'; Q['brow'] = -0.4; Q['_sword'] = nz((0.0, -1.0, 0.25)); Q['rh'] = (0.36, 1.1, 0.3)
        Q['lh'] = (-0.3, 1.05, 0.42); Q['lpalm'] = (0.0, 0.0, -1.0); Q['lgrip'] = 0.3; Q['lean'] = -0.04
        u = sm(seg01(t, *T_BACK))
        if u <= 0: return Q
        for k_ in ('lh', 'rh'): Q[k_] = lerp3(Q[k_], P[k_], u)
        Q['_sword'] = nz(lerp3(Q['_sword'], P['_sword'], u)); Q['lean'] = lerp(Q['lean'], P['lean'], u)
        if u > 0.5: Q['mouth'] = P['mouth']; Q['eyes'] = P['eyes']; Q['brow'] = P['brow']
        return Q
    # inspect: HEAD FAKE (heaves the sword higher), then lowers it and leans in, squinting at the bread
    up = win(t, T_LIFT[0] - 0.3, T_LIFT[1], 0.25)
    if up > 0: P['lh'] = lerp3(P['lh'], (-0.42, 2.55, 0.2), up); P['_sword'] = nz(lerp3(P['_sword'], (-0.05, 0.6, 0.8), up))
    if t >= T_LIFT[1]:
        u = sm(seg01(t, T_LIFT[1], T_LIFT[1] + 0.45))
        P['_sword'] = nz(lerp3((-0.05, -0.25, 1.0), (0.0, -1.0, 0.25), u)); P['rh'] = lerp3(P['rh'], (0.36, 1.1, 0.3), u)
        P['lh'] = lerp3(P['lh'], (-0.36, 1.25, 0.45), u); P['lpalm'] = (0.0, -1.0, 0.3); P['lgrip'] = lerp(0.95, 0.4, u)
        P['lean'] = 0.05 + 0.35 * u; P['head'] = (0.0, -0.08 - 0.3 * u, 0.0); P['look'] = (0.0, -0.5 * u)
        P['eyes'] = 'half'; P['brow'] = lerp(0.9, 0.2, u); P['mouth'] = 'open' if talking(t, '02') > 0.5 else 'neutral'
    if t >= T0['03']:                                                                         # straightens up a little while the knight boasts
        u = sm(seg01(t, T0['03'], T0['03'] + 0.5)); P['lean'] = lerp(0.4, 0.12, u); P['head'] = (0.0, lerp(-0.38, -0.2, u), 0.0)
        P['eyes'] = 'open'; P['brow'] = 0.2; P['mouth'] = 'neutral'
    if t >= T_HIT:                                                                            # the THWACK: a polite blink, no pain
        b = win(t, T_HIT, T_HIT + 0.35, 0.08); P['eyes'] = 'half' if b > 0.5 else 'open'; P['head'] = (0.0, -0.2 - 0.12 * b, 0.0)
    if t >= T_BEAT[0]:                                                                        # wordless beat: belly -> bread -> the knight
        P['lean'] = 0.15; P['brow'] = -0.2; P['mouth'] = 'neutral'
        u = seg01(t, *T_BEAT)
        if u < 0.4: P['head'] = (0.0, lerp(-0.2, -0.55, sm(u / 0.4)), 0.0); P['look'] = (0.0, -0.8)                  # down at the belly
        elif u < 0.75: P['head'] = (0.15, lerp(-0.55, -0.4, sm((u - 0.4) / 0.35)), 0.0); P['look'] = (0.35, -0.6)      # at the bread
        else: P['head'] = (0.0, -0.3, 0.0); P['look'] = (0.0, -0.4)
        if t >= T0['04'] - 0.05: P['eyes'] = 'wide'; P['brow'] = -0.6; P['mouth'] = 'open' if talking(t, '04') > 0.5 else 'o'
    if t >= tend('04'):                                                                       # reaches for the far end of the bread (pinch)
        P['eyes'] = 'open'; P['mouth'] = 'smile'; P['brow'] = -0.4
        tip = bread_tip(t) if t < T_TAKE else BREAD_AT_TAKE
        rc = sm(seg01(t, T_OFFER[1] - 0.2, T_TAKE)); tg = sm(seg01(t, T_TOSS[0] - 0.15, T_TOSS[0]))
        P.pop('rh', None); P['_sword'] = None
        rest = tuple(NA.bl((0.38, 1.25, 0.35))); hold = tuple(NA.bl((0.52, 1.66, 0.58)))
        w = lerp3(rest, tuple(V(tip) + V((0.0, 0.03, 0.06))), rc) if t < T_TAKE else lerp3(tuple(V(BREAD_AT_TAKE) + V((0.0, 0.03, 0.06))), hold, sm(seg01(t, T_TAKE, T_TOSS[0])))
        if t >= T_TOSS[0]: w = lerp3(hold, tuple(NA.bl((0.4, 1.25, 0.35))), sm(seg01(t, T_TOSS[0] + 0.1, T_TOSS[0] + 0.7)))
        P['rh_w'] = w; P['rpalm'] = (0, -1.0, 0); P['rpalm_local'] = False; P['rgrip'] = 0.75 if T_TAKE <= t < T_TOSS[0] else 0.4
        hb = win(t, T_TOSS[0] - 0.3, T_CHOMP + 0.4, 0.25)                                    # head back, mouth open (blended)
        if hb > 0: P['head'] = (0.0, lerp(-0.3, 0.25, hb), 0.0); P['look'] = (0.0, 0.6 * hb)
        if T_TOSS[0] - 0.1 <= t < T_CHOMP: P['mouth'] = 'open'
        if t >= T_CHOMP:
            c = win(t, T_CHOMP, T_CHOMP + 0.5, 0.1); P['mouth'] = 'grit' if (int((t - T_CHOMP) * 12) % 2 == 0 and c > 0.3) else 'smile'
            P['eyes'] = 'half'
        if t >= T0['05']: P['mouth'] = 'open' if talking(t, '05') > 0.5 else 'smile'; P['eyes'] = 'half'; P['brow'] = -0.5
        P['lh'] = (-0.36, 1.2, 0.4); P['lgrip'] = 0.4
    if sc == 'ohno':
        P['mouth'] = 'smile'; P['eyes'] = 'half'; P['brow'] = -0.4; P['_sword'] = nz((0.0, -1.0, 0.25)); P.pop('rh_w', None); P['rh'] = (0.36, 1.1, 0.3)
        P['rpalm'] = (-1.0, 0, 0); P['rpalm_local'] = True; P['rgrip'] = 0.95
    return P
def knight_pose(t):
    sc = scene(t)
    if t < 0 or t >= T_BACK[1] or sc == 'open':
        P = knight_frame0(t)
        if 0 <= t < CUTS[1][1] and talking(t, '01') > 0:                                       # "That's not my sword!": shakes the bread
            P['mouth'] = 'open' if talking(t, '01') > 0.5 else 'o'; s_ = 0.06 * math.sin(t * 30)
            P['rh'] = (P['rh'][0] + s_, P['rh'][1], P['rh'][2]); P['brow'] = -0.8
        return P
    P = dict(base=K_POS, yaw=0.0, eyes='wide', mouth='neutral', brow=-0.3, lean=0.05, cape_sway=0.12 * per(t, 7, 1.0), head=(0.0, 0.3, 0.0), look=(0.0, 0.4))
    P['rh'] = (0.24, 1.3, 0.42); P['rgrip'] = 0.9; P['rpalm'] = (-1.0, 0, 0.0); P['lh'] = (-0.26, 1.1, 0.2); P['lgrip'] = 0.5
    P['_bread'] = nz((0.05, 0.75, 0.6))
    if sc == 'menu':                                                                          # back in the frame-0 spot, staring at the menu
        P = knight_frame0(t); P['eyes'] = 'open'; P['mouth'] = 'neutral'; P['brow'] = 0.2; P['head'] = (0.2, 0.3, 0.0); P['look'] = (0.0, 0.5)
        P['rh'] = (0.3, 1.02, 0.24); P['rgrip'] = 0.4; P['rpalm'] = (-1.0, 0.0, 0.0); P['lh'] = (-0.3, 1.1, 0.3); P['lgrip'] = 0.5
        P['_bread'] = None
        if talking(t, '07') > 0: P['mouth'] = 'neutral'
        if t >= T_EQUIP:
            u = sm(seg01(t, *T_BACK)); F0 = knight_frame0(t)
            for k_ in ('rh', 'lh'): P[k_] = lerp3(P[k_], F0[k_], u)
            P['head'] = lerp3(P['head'], F0['head'], u); P['look'] = (lerp(0.0, 0.3, u), lerp(0.5, 0.7, u)); P['rgrip'] = 0.9; P['lgrip'] = lerp(0.5, 0.1, u)
            P['lpalm'] = F0['lpalm']; P['_bread'] = nz(lerp3((0.4, 0.1, 0.9), F0['_bread'], u))
            if u > 0.3: P['eyes'] = 'wide'; P['mouth'] = 'o'; P['brow'] = -0.6
        return P
    if t < T0['03']:                                                                          # inspect: holds it up like a sword, nervous
        P['mouth'] = 'grit'; P['brow'] = -0.5
        fl = win(t, T_LIFT[0] - 0.35, T_LIFT[1] + 0.3, 0.2); P['lean'] = lerp(0.05, -0.06, fl)        # flinches at the windup
        return P
    if t < T_BEAT[0]:                                                                         # boasts, then the swing
        P['mouth'] = 'open' if talking(t, '03') > 0.5 else 'smile'; P['brow'] = 0.6; P['head'] = (0.0, 0.36, 0.0); P['eyes'] = 'open'
        wd = sm(seg01(t, *T_WIND)); hit = sm(seg01(t, T_WIND[1], T_HIT)); rec = sm(seg01(t, T_HIT + 0.15, T_HIT + 0.6))
        if wd > 0:
            P['rh'] = lerp3(P['rh'], (0.3, 1.78, 0.12), wd); P['_bread'] = nz(lerp3(P['_bread'], (0.1, 0.8, -0.6), wd)); P['lean'] = lerp(0.05, -0.08, wd)
            P['mouth'] = 'grit' if t >= T_WIND[0] + 0.1 else P['mouth']
        if hit > 0:
            P['rh'] = lerp3(P['rh'], (0.16, 0.98, 0.62), hit); P['_bread'] = nz(lerp3(P['_bread'], (0.0, -0.45, 1.0), hit)); P['lean'] = lerp(-0.08, 0.25, hit)
            P['head'] = (0.0, lerp(0.36, 0.1, hit), 0.0)
        if rec > 0:
            P['rh'] = lerp3(P['rh'], (0.22, 1.12, 0.48), rec); P['_bread'] = nz(lerp3(P['_bread'], (0.05, 0.5, 0.85), rec)); P['lean'] = lerp(0.25, 0.08, rec)
            P['head'] = (0.0, lerp(0.1, 0.34, rec), 0.0); P['mouth'] = 'smile'; P['brow'] = 0.7
        return P
    if t < tend('04'):                                                                        # wordless beat: looks at the belly, the bread, the boss
        P['rh'] = (0.22, 1.12, 0.48); P['_bread'] = nz((0.05, 0.5, 0.85)); P['mouth'] = 'neutral'; P['brow'] = 0.0; P['eyes'] = 'open'
        u = seg01(t, *T_BEAT)
        if u < 0.4: P['head'] = (0.0, 0.3, 0.0); P['look'] = (0.0, 0.1)
        elif u < 0.75: P['head'] = (0.25, 0.1, 0.0); P['look'] = (0.4, -0.3)
        else: P['head'] = (0.0, 0.36, 0.0); P['look'] = (0.0, 0.4)
        if t >= T0['04']: P['eyes'] = 'wide'; P['brow'] = -0.4
        return P
    if sc == 'feed':                                                                          # holds it out at arm's length, lets go
        of = sm(seg01(t, *T_OFFER)); back = sm(seg01(t, T_TAKE + 0.1, T_TAKE + 0.6))
        P['rh'] = lerp3((0.22, 1.12, 0.48), (0.14, 1.42, 0.45), of); P['_bread'] = nz(lerp3((0.05, 0.5, 0.85), (0.0, 0.5, 0.87), of))
        P['lean'] = 0.05 + 0.08 * of; P['eyes'] = 'open'; P['brow'] = -0.3; P['mouth'] = 'neutral'
        if back > 0: P['rh'] = lerp3(P['rh'], (0.22, 1.05, 0.38), back); P['rgrip'] = lerp(0.9, 0.3, back); P['lean'] = lerp(0.13, 0.03, back)
        if t >= T_CHOMP: P['eyes'] = 'wide'; P['mouth'] = 'o'; P['brow'] = -0.7; P['head'] = (0.0, 0.42, 0.0)
        return P
    # ohno: looks at the empty hand, then at us
    P['rh'] = (0.2, 1.12, 0.4); P['rpalm'] = (0.0, 1.0, 0.2); P['rgrip'] = 0.2; P['_bread'] = None; P['eyes'] = 'wide'; P['brow'] = -0.8
    u = seg01(t, CUTS[5][1], T0['06'] + 0.1)
    P['head'] = (0.15 * (1 - u), lerp(-0.1, 0.12, sm(u)), 0.0); P['look'] = (lerp(0.3, 0.0, sm(u)), lerp(-0.6, 0.0, sm(u)))
    P['mouth'] = 'open' if talking(t, '06') > 0.5 else 'frown'
    return P
def bread_tip(t):
    KP = knight_pose(t); poses_hd(KP, 'k')
    g = grip_pt(KP, 'r', 0.06, 0.0); d = hd.Ry(KP.get('yaw', 0.0)) @ V(KP['_bread']); return tuple(g + nz(d) * BREAD_L * 0.68)
_HDK = {}
def poses_hd(P, who):
    """run hd.human once so the pose dict gets its '_rwrist' etc."""
    if '_rwrist' not in P: NA.knight(P) if who == 'k' else NA.boss(P)
    return P
BREAD_AT_TAKE = None
def _init_take():
    global BREAD_AT_TAKE
    BREAD_AT_TAKE = bread_tip(T_TAKE)

# =====================================================================================================================
#                                                      CAMERA
# =====================================================================================================================
O_POS = V((1.5, 1.5, 11.9)); O_TGT = V((-0.24, 2.0, 14.33)); O_FOV = 40.0
O_PUSH = V((-0.1, 0.0, 0.15))                                              # frame 0 starts pulled back and creeps in
def cam_shot(t):
    sc = scene(t)
    if t < 0: t = 0.0
    if sc == 'open': u = sm(seg01(t, 0.0, CUTS[1][1])); return O_POS + O_PUSH * u, O_TGT, O_FOV
    idx = [n for n, _ in CUTS].index(sc); a = CUTS[idx][1]; b = CUTS[idx + 1][1] if idx + 1 < len(CUTS) else DUR; u = sm(seg01(t, a, b))
    if sc == 'inspect': return lerp3((0.95, 1.78, 12.3), (0.88, 1.8, 12.5), u), (0.05, 1.72, 14.8), 42.0
    if sc == 'swing': return lerp3((-2.5, 1.3, 14.3), (-2.4, 1.3, 14.33), u), (0.1, 1.42, 14.35), 46.0
    if sc == 'stare': return lerp3((-1.15, 1.4, 13.55), (-1.08, 1.42, 13.66), u), (0.2, 2.15, 14.9), 36.0
    if sc == 'feed': return lerp3((-2.7, 1.5, 14.3), (-2.6, 1.5, 14.35), u), (0.1, 1.85, 14.38), 46.0
    if sc == 'ohno': return lerp3((-0.95, 1.62, 14.75), (-0.92, 1.62, 14.62), u), (0.05, 1.55, 13.8), 40.0
    # menu: the frame-0 camera, gliding back to exactly frame 0's start by DUR
    v = sm(seg01(t, T_MENU, DUR)); return O_POS + O_PUSH * (1 - v) * 0.6, O_TGT, O_FOV

# =====================================================================================================================
#                                                      RENDER
# =====================================================================================================================
_PC = {}
def poses(t):
    if t not in _PC:
        if len(_PC) > 6: _PC.clear()
        BP = boss_pose(t); QB = NA.boss(BP); KP = knight_pose(t); QK = NA.knight(KP); _PC[t] = (BP, QB, KP, QK)
    return _PC[t]
def world(t):
    BP, QB, KP, QK = poses(t)
    layers = [FB.ARENA, FB.gate_doors(0.0), FB.torches(t), QB, QK]
    if BP.get('_sword') is not None:
        g = grip_pt(BP, 'r', 0.07, 0.02); d = hd.Ry(BYAW) @ V(BP['_sword'])
        layers.append(hd.sword(tuple(g), tuple(nz(d)), BP['_rpalm'], col=(150, 150, 166), grip=(40, 30, 40), guard=NA.PGOLD, length=1.05))
    else:
        layers.append(hd.sword((1.55, 0.43, 15.1), (-1.0, 0.0, 0.08), (0, 1.0, 0), col=(150, 150, 166), grip=(40, 30, 40), guard=NA.PGOLD, length=1.05))
    who = has_bread(t); bt = bite(t)
    if who == 'k' and KP.get('_bread') is not None:
        g = grip_pt(KP, 'r', 0.06, 0.0); d = hd.Ry(KP.get('yaw', 0.0)) @ V(KP['_bread'])
        layers.append(bread(tuple(g), tuple(nz(d)), KP['_rpalm'], bt))
    elif who == 'b':
        g = grip_pt(BP, 'r', 0.05, 0.0); layers.append(bread(tuple(g + V((0, -0.02, 0))), (0.15, -1.0, -0.1), (0, 0, 1.0), bt))
    elif who == 'air':
        u = seg01(t, *T_TOSS); a = grip_pt(BP, 'r', 0.05, 0.0) if False else V(BOSS_HOLD); m_ = V(BP['_head']) + hd.Ry(BYAW) @ V((0, -0.12, 0.14))
        p = a + (m_ - a) * u + V((0, 0.55 * math.sin(PI * u), 0)); ang = 5.5 * u
        d = (math.sin(ang) * 0.3, math.cos(ang), 0.2)
        layers.append(bread(tuple(p - nz(d) * 0.2), d, (0, 0, 1.0), bt))
    # crumbs: on the THWACK and on the chomp
    layers.append(crumbs(t, T_HIT, HIT_PT, 16, 3, 0.8))
    layers.append(crumbs(t, T_CHOMP, V(BP['_head']) + hd.Ry(BYAW) @ V((0, -0.08, 0.14)), 12, 9, 0.6, 0.8))
    L = FB.torch_lights(t, dim=0.45)
    L.append(((0.0, 4.8, 12.0), (255, 46, 36), 0.5))
    L.append(((-3.2, 3.0, 10.5), (180, 186, 220), 0.85))
    L.append(((2.5, 3.5, 16.5), (150, 90, 170), 0.75))
    L.append(((-1.0, 2.4, 12.6), (255, 214, 170), 0.75))                                        # warm key on the knight's face + the bread
    if scene(t) in ('swing', 'feed'): L.append(((-1.2, 2.7, 14.6), (255, 205, 170), 0.6))
    if scene(t) == 'stare': L.append(((-0.3, 1.9, 13.9), (255, 200, 160), 0.8))
    if scene(t) == 'ohno': L.append(((-0.2, 1.9, 14.4), (255, 210, 170), 0.35))
    if T_HEAL[0] <= t < T_HEAL[1] + 0.4: L.append(((0.25, 2.2, 14.6), (90, 255, 120), 0.55 * win(t, T_HEAL[0], T_HEAL[1] + 0.4, 0.15)))
    return layers, L
def frame_low(t):
    pos, tgt, fov = cam_shot(t); cam = Camera.look(tuple(pos), tuple(tgt))
    layers, L = world(t)
    R = Renderer(W, H, fog=(10, 6, 10))
    img, vi, zb = zrender(R, cam, layers, L, fov=fov, fog_start=9, fog_end=30, ambient=0.3, return_z=True)
    a = look.outline(np.asarray(img).astype(np.float32), zb)
    a = np.clip((a * np.array([1.0, 0.98, 1.05]) - 80) * 1.18 + 86, 0, 255)
    return post.ps1(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), levels=6), vi

# ======================= overlays (1080 x 1920) =======================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else x
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(boss='SON BOSS' if TRL else 'FINAL BOSS', fight='SAVAŞ!' if TRL else 'FIGHT!', crit='KRİTİK! 1' if TRL else 'CRIT! 1',
          hp='CAN 9999/9999' if TRL else 'HP 9999/9999', equip='KUŞAN' if TRL else 'EQUIP',
          items=('EKMEK', 'PEYNİR', 'BALIK', 'KILIÇ') if TRL else ('BREAD', 'CHEESE', 'FISH', 'SWORD'),
          cov=('KAHRAMANLAR NEDEN', 'YANLIŞ EŞYAYI', 'KUŞANIR?') if TRL else ('WHY DO HEROES', 'EQUIP THE', 'WRONG ITEM?'),
          q=('BESLE Mİ', 'DÖVÜŞ MÜ?') if TRL else ('FEED HIM OR', 'FIGHT HIM?'))
for _s in [TX['boss'], TX['fight'], TX['crit'], TX['hp'], TX['equip'], *TX['items'], *TX['cov'], *TX['q']]: font.check(_s)
GLD = (255, 214, 96); WHT = (246, 242, 230); RED = (230, 56, 50); GRN = (96, 236, 110)
def fight(d, t):
    """FIGHT! in frame 0 (the one game text besides the cover) and again when the bread is re-equipped (-> loop)"""
    for a, b in ((-1.0, CUTS[1][1]), (T_EQUIP + 0.1, DUR + 0.01)):
        if a <= t < b:
            pp = 1 - sm(seg01(t - max(a, 0), 0.0, 0.15)) if a > 0 else 0.0
            sc = 12 + int(round(3 * pp)); ctext(d, TX['fight'], 196 - int(8 * pp), sc, (255, 236, 120), o=7)
def hpbar(d, t):
    if not (CUTS[1][1] <= t < T_EQUIP): return
    ctext(d, TX['boss'], 150, 6, (255, 226, 190), x=64)
    x0, x1, y0, y1 = 64, 1016, 206, 240; f = boss_hp(t)
    d.rectangle([x0 - 8, y0 - 8, x1 + 8, y1 + 8], fill=(0, 0, 0))
    heal = t >= T_HEAL[0]
    col = (214, 40, 44) if not heal else (60, 210, 90); hi = (255, 150, 140) if not heal else (180, 255, 190)
    xe = x0 + (x1 - x0) * f
    if f < 1: d.rectangle([x0 + (x1 - x0) * f, y0, x1, y1], fill=(50, 20, 24))
    d.rectangle([x0, y0, min(1080, xe), y1], fill=col); d.rectangle([x0, y0, min(1080, xe), y0 + 8], fill=hi)
    if heal:
        u = seg01(t, *T_HEAL); sc = 9 if int(t * 10) % 2 == 0 else 8
        ctext(d, TX['hp'], 270, sc, GRN, o=6)
def crit(d, t):
    if not (T_HIT <= t < CUTS[3][1]): return
    u = seg01(t, T_HIT, T_HIT + 1.0); sc = 12 if u < 0.12 else 10
    ctext(d, TX['crit'], int(640 - 90 * sm(u)), sc, (255, 236, 120), o=7, x=560)
def equip_menu(d, t):
    """the equip menu: BREAD / CHEESE / FISH / SWORD; the cursor races down, PAST sword, wraps around to BREAD, equip flash"""
    if not (T_MENU <= t < T_EQUIP + 0.12): return
    op = sm(seg01(t, T_MENU, T_MENU + 0.15))
    x0, y0, w, rh = 250, 560, 580, 96; hh = int((70 + 4 * rh) * op)
    d.rectangle([x0 - 10, y0 - 10, x0 + w + 10, y0 + hh + 10], fill=(214, 190, 120)); d.rectangle([x0, y0, x0 + w, y0 + hh], fill=(16, 14, 34))
    if op < 1: return
    ctext(d, TX['equip'], y0 + 18, 6, GLD)
    # cursor: one step every ~0.32 s while 07 is spoken, then a fast blur past SWORD, wrap -> BREAD
    a, b = T0['07'] + 0.2, T_EQUIP - 0.05
    steps = int(seg01(t, a, b) ** 1.6 * 7.999)                                                   # 0..7 -> rows 0,1,2,3,0,1,2,3? use 0..4 then wrap
    row = [0, 1, 2, 3, 3, 3, 0, 0][steps] if t < T_EQUIP else 0
    if b - 0.35 <= t < b - 0.15: row = 3
    if b - 0.15 <= t: row = 0
    flash = t >= T_EQUIP - 0.04
    for i, s in enumerate(TX['items']):
        y = y0 + 70 + i * rh; on = i == row
        if on: d.rectangle([x0 + 10, y - 10, x0 + w - 10, y + rh - 22], fill=(110, 96, 200) if flash else (52, 46, 110))
        ctext(d, s, y + 8, 8, (255, 255, 255) if on else (170, 166, 190), x=x0 + 120)
        if on:
            cx, cy = x0 + 50, y + 10
            d.polygon([(cx - 3, cy - 3), (cx + 33, cy + 27), (cx - 3, cy + 57)], fill=(0, 0, 0)); d.polygon([(cx, cy), (cx + 30, cy + 27), (cx, cy + 54)], fill=GLD)
def cover(d, t):
    if not (0 <= t < CUTS[1][1]): return
    sc = (9, 9, 11); y = 330; ys = []
    for i, s in enumerate(TX['cov']): ys.append(y); y += 8 * sc[i] + 22
    w = max(tw(s, c) for s, c in zip(TX['cov'], sc))
    d.rectangle([540 - w / 2 - 30, ys[2] - 14, 540 + w / 2 + 30, ys[2] + 8 * sc[2] + 18], fill=(110, 16, 24))
    for s, c, yy, col in zip(TX['cov'], sc, ys, (WHT, WHT, (255, 222, 40))): ctext(d, s, yy, c, col, o=6)
def question(d, t):
    if not (T_Q[0] <= t): return
    pop = sm(seg01(t, T_Q[0], T_Q[0] + 0.15)); sc1, sc2 = (9, 11) if pop >= 1 else (7, 9); y = 420
    w = max(tw(TX['q'][0], sc1), tw(TX['q'][1], sc2))
    d.rectangle([540 - w / 2 - 34, y - 26, 540 + w / 2 + 34, y + 8 * sc1 + 8 * sc2 + 56], fill=(14, 12, 26)); d.rectangle([540 - w / 2 - 34, y - 26, 540 + w / 2 + 34, y + 8 * sc1 + 8 * sc2 + 56], outline=GLD, width=6)
    ctext(d, TX['q'][0], y, sc1, WHT, o=5); ctext(d, TX['q'][1], y + 8 * sc1 + 26, sc2, GLD, o=6)
COL = {'N': (242, 238, 226), 'K': (170, 210, 255), 'B': (255, 150, 140)}
def _sub_scr():
    if not TRL: return SCR
    import importlib.util as _iu
    sp_ = _iu.spec_from_file_location('wi_tts', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'tts', 'wi.py'))
    m_ = _iu.module_from_spec(sp_); sp_.loader.exec_module(m_); TRS = m_.TR_SUB
    out = dict(SCR); sent = {}
    for k, v in SCR['sent'].items():
        if len(v) == len(TRS[k]): sent[k] = [[a, b, tx] for (a, b, _), tx in zip(v, TRS[k])]
        else: sent[k] = [[v[0][0], v[-1][1], ' '.join(TRS[k])]]
    out['sent'] = sent
    return out
SUBS = look.Subtitles(_sub_scr(), [x for x in LINES if x[0] != '00'], W, H, S, COL, title_key='none', n=17, sub_y=0.64,
                      hil=({'EKMEK', 'ALFABETİK.'} if TRL else {'BREAD?', 'BREAD.', 'FRESH?', 'ALPHABETICAL.'}))
from nightkit import cta
CTA = cta.Achievement(t0=cta.default_time(DUR, dur_on=F(0.5)), lang=SUB_LANG, dur=F(0.5), y=330)
def frame_final(t):
    if t >= DUR: t = t - DUR
    img, vi = frame_low(t); arr = post.upscale(img, S)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    fight(d, t); hpbar(d, t); crit(d, t); equip_menu(d, t); cover(d, t); question(d, t)
    arr = np.asarray(im).astype(np.float32)
    arr = SUBS.apply(arr, t); arr = CTA.apply(arr, t)
    if T_EQUIP - 0.02 <= t < T_EQUIP + 0.16: arr = arr + (255 - arr) * 0.7 * (1 - seg01(t, T_EQUIP, T_EQUIP + 0.16))       # equip flash
    if T_HIT <= t < T_HIT + 0.08: arr = arr + (255 - arr) * 0.25
    return arr

# derived world points (after the poses exist)
def _hit_pt():
    KP = knight_pose(T_HIT); poses_hd(KP, 'k'); g = grip_pt(KP, 'r', 0.06, 0.0); d = hd.Ry(KP.get('yaw', 0.0)) @ V(KP['_bread']); return g + nz(d) * BREAD_L * 0.7
HIT_PT = _hit_pt()
_init_take()
BOSS_HOLD = None
def _boss_hold():
    global BOSS_HOLD
    BP = boss_pose(T_TOSS[0]); poses_hd(BP, 'b'); BOSS_HOLD = tuple(grip_pt(BP, 'r', 0.05, 0.0))
_boss_hold()

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = sorted(set([round(a + (b - a) * f, 2) for i, (n_, a) in enumerate(CUTS) for b in [CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR] for f in (0.1, 0.5, 0.9)]))
    elif TEST == 'loop': ts = [0.0, round(DUR - 1 / FPS, 3), round(DUR - 0.3, 3)]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)) for x in ts]
    if os.environ.get('SZ') == 'full':
        for x, im in zip(ts, ims): im.save(f'test_wi_{x:.2f}.png')
    ims = [im.resize((tw_, th), Image.LANCZOS) for im in ims]
    per_ = int(os.environ.get('PER', '9')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / 1.2:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_wi.png')); print('test written', DUR, round(DUR / 1.2, 2), SEQS); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=(CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR), action=nm) for i, (nm, a) in enumerate(CUTS)],
          texts=lambda: [('hud', s, 9) for s in TX['cov']])

# ======================= AUDIO =======================
def build_audio(path):
    import soundfile as _sf
    s = Sound(DUR, loop=False, seed=61); sr = s.sr; n = s.n; t = s.t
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
    def thud(t0, f=60, v=0.1, d=0.3, buf=None): tt = s.T(d); put(FX if buf is None else buf, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 14), t0, v)
    def click(t0, v=0.02): tone(t0, 96, 0.05, v, dec=40); tone(t0 + 0.04, 103, 0.06, v * 0.8, dec=40)
    def mask(a, b, r=0.15): return np.clip(np.minimum((t - a) / r, (b - t) / r), 0, 1)
    def growl(t0, d, v, seed):
        """a stomach rumble: low band noise with a slow wobbling pitch-like AM + a few gurgles"""
        tt = s.T(d); x = s.filt_short(s.noise(d, seed), lo=50, hi=320) * (0.6 + 0.4 * np.sin(2 * np.pi * (7 + 5 * tt / d) * tt)) * np.sin(np.pi * tt / d) ** 1.5
        put(FX, x, t0, v)
        for k in range(int(d * 4)): tone(t0 + d * (0.15 + 0.7 * hsh(k, seed)), 40 + 6 * hsh(k, seed + 1) * 3, 0.12, v * 0.6, dec=14, glide=0.4, harm=(1.0, 0.5))
    # bed: hall drone + torch crackle (very low)
    BED += s.filt(s.rng.normal(0, 1, n), lo=40, hi=160) * 0.016
    BED += s.filt(s.rng.normal(0, 1, n), lo=900, hi=5000) * 0.003 * (0.6 + 0.4 * np.abs(np.sin(t * 7.3)))
    # battle music: driving ostinato from frame 0; it STOPS on the wordless beat (tape stop), a bouncy march after the chomp; battle again at the equip
    def battle(a, b, stop=None, bpm=150.0, v=1.0):
        bt = 60 / bpm; x = a; k = 0; bass = [38, 38, 41, 38, 43, 41, 38, 36]
        while x < b:
            rate = 1.0
            if stop is not None and x > stop: rate = max(0.3, 1 - (x - stop) / 0.8)
            thud(x, 52 * rate, 0.1 * v, 0.25, buf=MUS)
            tone(x, bass[k % 8] + 12 * math.log2(rate), bt * 0.9, 0.032 * v, dec=5, harm=(1.0, 0.5, 0.33, 0.25), buf=MUS)
            if k % 2 == 1: nb(x, 0.08, 2000, 8000, 0.018 * v, 300 + k, 0.6, buf=MUS)
            x += bt / rate; k += 1
    # the music loops: the same pattern starts at 0 and at the equip; it is cut at DUR so the end flows into frame 0
    battle(0.0, T_BEAT[0] + 0.6, stop=T_BEAT[0] - 0.2)
    battle(T_EQUIP + 0.05, DUR + 0.5)
    def march(a, b):
        x = a; k = 0; mel = [72, 76, 79, 76, 74, 77, 81, 77, 72, 76, 79, 84]
        while x < b:
            tone(x, mel[k % len(mel)], 0.2, 0.02, dec=8, harm=(1.0, 0.0, 0.3), buf=MUS); thud(x, 70, 0.04, 0.15, buf=MUS) if k % 2 == 0 else None
            x += 0.2; k += 1
    march(T_CHOMP + 0.15, T_EQUIP - 0.1)
    # frame 0 hit + growl (identical at the loop tail: the equip has its own hit)
    thud(0.02, 44, 0.2, 0.6); growl(T_GROWL0, 0.55, 0.11, 11)
    # head fake: a heavy whoosh up, then nothing
    nb(T_LIFT[0] - 0.25, 0.45, 300, 2500, 0.05, 21)
    # the swing + THWACK (a wet bread slap) + crumbs tinkling
    nb(T_WIND[1] - 0.05, 0.25, 400, 3500, 0.06, 31)
    nb(T_HIT, 0.09, 250, 2200, 0.16, 32, 0.5); thud(T_HIT, 95, 0.12, 0.18)
    for k in range(10): tone(T_HIT + 0.08 + 0.05 * k + 0.03 * hsh(k, 5), 96 + int(6 * hsh(k, 6)), 0.04, 0.008, dec=60)
    tone(T_HIT + 0.05, 88, 0.12, 0.022, dec=10); tone(T_HIT + 0.14, 91, 0.18, 0.02, dec=9)           # CRIT ding
    # the wordless beat: a long loud growl
    growl(T_BEAT[0] + 0.05, 1.5, 0.15, 12)
    # a low held suspense hum under the beat and the offer (no silence > 1 s), a little stinger on the pinch
    d_ = T_CHOMP - T_BEAT[0]; tt = s.T(d_); env = np.minimum(1, tt / 0.4) * np.minimum(1, (d_ - tt) / 0.15)
    put(MUS, (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt)) * (0.75 + 0.25 * np.sin(2 * np.pi * 3.0 * tt)) * env, T_BEAT[0], 0.03)
    for k in range(int((T_CHOMP - T0['04'] - 0.1) / 0.3)): tone(T0['04'] + 1.5 + 0.3 * k, 64 + (k % 2) * 3, 0.25, 0.012, dec=6, harm=(1.0, 0.4), buf=MUS)
    tone(T_TAKE, 90, 0.08, 0.02, dec=30); nb(T_TAKE, 0.12, 800, 4000, 0.03, 43)
    # the offer (cloth), the pinch, the toss (whoosh up), the CHOMP (3 crunches) + mmm, the heal chimes
    nb(T_OFFER[0], 0.5, 200, 1500, 0.04, 41)
    nb(T_TOSS[0], 0.35, 500, 4000, 0.04, 42)
    for k in range(3): nb(T_CHOMP + 0.11 * k, 0.07, 1000, 6000, 0.12 - 0.03 * k, 50 + k, 0.4)
    tone(T_CHOMP + 0.35, 45, 0.5, 0.04, dec=3, harm=(1.0, 0.6, 0.3))
    for k, m in enumerate((72, 76, 79, 84, 88, 91)): tone(T_HEAL[0] + 0.12 * k, m, 0.25, 0.018, dec=7, harm=(1.0, 0.0, 0.25))
    # menu: open blip, cursor ticks, the fast blur, the equip click + flash + FIGHT! hit
    tone(T_MENU, 84, 0.1, 0.02, dec=14); tone(T_MENU + 0.07, 91, 0.12, 0.02, dec=12)
    a, b = T0['07'] + 0.2, T_EQUIP - 0.05; last = -1
    for f_ in range(int((b - a) * 100)):
        x = a + f_ / 100; st = int(seg01(x, a, b) ** 1.6 * 7.999)
        if st != last: tone(x, 96, 0.03, 0.015, dec=60); last = st
    click(T_EQUIP, 0.035); nb(T_EQUIP, 0.18, 3000, 12000, 0.04, 60, 0.5); thud(T_EQUIP + 0.1, 44, 0.2, 0.6)
    tone(T_Q[0], 84, 0.2, 0.02, dec=8); tone(T_Q[0] + 0.12, 91, 0.3, 0.02, dec=6)
    if CTA.on: put(FX, cta.chime(sr), CTA.t0, 1.0)
    # voice
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        f_ = os.path.join(TTS_DIR, 'wi', f'{k_}.wav')
        if not os.path.exists(f_): continue
        a_, ar = _sf.read(f_); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_); act = np.abs(a_) > 0.02 * np.abs(a_).max()
        a_ = a_ * (0.12 / np.sqrt((a_[act] ** 2).mean())); put(NB, a_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -8.0, 0.05, 0.25) if wins else np.ones(n)
    bed = BED * gd + MUS * (0.55 + 0.45 * gd); fx = FX * (0.6 + 0.4 * gd)
    L = bed + fx; R_ = np.roll(bed, 700) + np.roll(fx, 200)
    pk = max(np.abs(L).max(), np.abs(R_).max()); gv = (pk * 1.6 / np.abs(NB).max()) if np.abs(NB).max() > 0 else 0.0
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.18, length=1.8, decay=3.0)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'wrong_item.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'wi')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
