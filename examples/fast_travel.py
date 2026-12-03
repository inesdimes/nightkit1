"""WHY DO FIGHTS BLOCK FAST TRAVEL? (Insert Disc 2, 3 Dec 2026) ~34 s final (x1.2 master), nightkit HD, 9:16.
Brief: briefs/fast_travel_combat.md (Codex: story, camera plan). Assets: examples/fast_travel_assets.py (portal arch + energy, loose
bridge slabs, medallion, club), sets: examples/fast_travel_environment.py (river valley, arrival village). Cast reused: series knight
(quest_egg_assets.knight + quest egg shield), bridge troll (bridge_troll.troll).
Rule: the portal carries everyone inside its floor ring together; a fight inside the ring locks it (red ring), ending the fight opens it.
Build time = final x1.2 (all times below are BUILD seconds; the voice lines set the clock, events hang on words).
Voice: tools/tts/ft.py (Enes clone: knight K, troll T pitched -2 st).
Render: python tools/render_seq.py examples/fast_travel.py --prefix ft --seqs s1,s2,s3,s4,s5 --master ../renders/fast_travel/<name>.mp4
Stills: TEST=seq python examples/fast_travel.py -> test_ft.png (TEST=1.0,2.0 = build seconds; TEST=loop)"""
import os, sys, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, motion, font, fx, sfx, cta
from nightkit.audio import Sound, duck_envelope
import fast_travel_assets as A
import fast_travel_environment as E
import quest_egg_assets as QE
import quest_egg as QEG
import bridge_troll as BT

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
def keys(t, ks):
    """piecewise smooth (smoothstep) through [(t, value), ...]; values are floats or 3-vectors"""
    if t <= ks[0][0]: return V(ks[0][1], float) if hasattr(ks[0][1], '__len__') else ks[0][1]
    for (a, va), (b, vb) in zip(ks, ks[1:]):
        if t < b:
            u = sm((t - a) / (b - a)) if b > a else 1.0
            return lerp3(va, vb, u) if hasattr(va, '__len__') else lerp(va, vb, u)
    return V(ks[-1][1], float) if hasattr(ks[-1][1], '__len__') else ks[-1][1]
def ang_to(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])
def alerp(a, b, u):
    d = (b - a + PI) % (2 * PI) - PI; return a + d * u
def yfwd(yaw): return V((math.sin(yaw), 0.0, math.cos(yaw)))
def yright(yaw): return V((math.cos(yaw), 0.0, -math.sin(yaw)))          # hd: local +X = the character's right
def frame_y(d, hint=(0, 0, 1)):
    """rotation whose +Y column is d (club / medallion axis)"""
    y = nz(d); x = np.cross(V(hint, float), y)
    if np.linalg.norm(x) < 1e-6: x = np.cross(V((1.0, 0, 0)), y)
    x = nz(x); z = np.cross(x, y); return np.column_stack((x, y, z))
OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'ft', 'script.json'), encoding='utf-8'))

# =====================================================================================================================
#                                                      TIMELINE (build seconds; master x1.2)
# =====================================================================================================================
# line starts follow the brief's final times x1.2; where a voiced line runs longer than its slot the later lines move on
T0 = {'00': 0.05, '01': 3.14, '02': 5.57, '03': 9.0, '04': 12.4, '05': 16.3, '06': 19.05, '07': 22.85, '08': 25.0,
      '09': 29.65, '10': 33.8, '11': 37.35}
KEYS = sorted(T0); LINES = [(k, T0[k]) for k in KEYS]
def tend(k): return T0[k] + SCR['dur'][k]
def ws(k, i): s_ = SCR['sent'][k]; return T0[k] + s_[min(i, len(s_) - 1)][0]
def wt(k, word, n=0):
    hits = [a for a, b, w in SCR.get('words', {}).get(k, []) if word.lower() in w.lower()]
    return T0[k] + hits[min(n, len(hits) - 1)] if hits else 0.5 * (T0[k] + tend(k))
# events
T_CHIP = 1.32                                  # a deck stone breaks off behind the knight (brief 1.10 final)
T_WIND = (4.35, 4.82); T_HIT = 5.1             # the troll's swing; the club hits the stone in front of the knight = STATE CHANGE (4.25 final)
T_CLOSE = (5.2, 5.75)                          # the aperture curls in; the ring turns red
T_TURN = (5.35, 6.05)                          # the knight spins round to face the troll
T_TSTEP = (6.3, 6.95)                          # the troll takes one more step in
T_BACK = (9.25, wt('03', 'last') + 0.02)       # the knight's back step ... cut short in the air
T_LAST = wt('03', 'last')                      # the slab next to the ring drops (the last way back to shore)
T_FIRST = T_LAST + 0.5                         # ... and the far one after it
T_RAISE = (10.3, 10.95)                        # the troll lifts the club
T_GLINT = 11.05                                # ... and his eyes go to the glint on the knight's belt
T_SHIELD = (T0['04'] - 0.05, T0['04'] + 0.4)   # the knight raises the shield, ducks his head
T_REACH = (ws('04', 1) - 0.1, ws('04', 1) + 0.75)   # the troll's open left palm reaches round the shield to the medallion
T_UNTIE = (T0['05'] - 0.05, T0['05'] + 0.55, T0['05'] + 1.25)   # hand to the medallion, untie, lift to the chest
T_TBACK = (T0['05'] + 0.6, T0['05'] + 1.3)     # the troll takes his step back, palm open
T_LOWER1 = (T0['06'] - 0.2, tend('06') + 0.4)  # the club starts down from the shoulder line
T_OFFER = (tend('06') + 0.1, tend('06') + 0.85)  # WORDLESS: the medallion held out in front of the shield
T_PALM = (tend('06') + 0.3, tend('06') + 1.05)   # the troll turns his palm up under it
T_HAND = T0['07'] + 0.42                       # "Take it." -> the medallion passes to the troll's left hand
T_KBACK = (T_HAND + 0.1, T_HAND + 0.6)         # the knight's hand comes back; he slides to the ring centre
T_KSLIDE = (T_HAND + 0.4, T_HAND + 1.2)
T_CLUB = wt('08', 'club') - 0.1                # the club tip rests on the stone
T_UNRED = (T_CLUB + 0.05, T_CLUB + 0.55)
T_OPEN = (wt('08', 'gate') - 0.15, wt('08', 'gate') + 0.45)   # turquoise again
T_GO = (tend('08') - 0.6, tend('08') + 0.15)   # two quick steps to the portal
T_TGO = (tend('08') - 0.4, tend('08') + 0.35)  # the troll follows
T_PORT = tend('08') + 0.4                      # the ring wraps both -> white-turquoise flash
T_ARRIVE = T_PORT + 0.18                       # cut to the village: both stand in the arrival ring
T_WOB = (T_ARRIVE, T_ARRIVE + 1.2)             # the knight wobbles; the troll is steady in one step
T_LOOKM = (T0['09'] + 0.9, T0['09'] + 1.6)     # the troll looks at the medallion, then at the knight
T_LIKE = tend('09') + 0.15                     # LIKE moment right after "both of us" (1.5 s final)
T_WALK = (T_LIKE + 0.4, T0['10'] + 0.55)       # the knight heads for the fountain ...
T_SLIP = T0['10'] + 0.6                        # ... his heel slips on the wet cobbles
T_CATCH = wt('10', 'caught') - 0.18            # the troll's fingers hook the shield rim
T_UPRIGHT = (T_CATCH + 0.1, T_CATCH + 0.9)
T_SMILE = T_UPRIGHT[1] + 0.2
T_HOME = (tend('10') - 0.3, None)              # the knight walks on towards the camera (never idle), the troll follows
T_SHOULDER = (T0['11'] + 0.2, T0['11'] + 1.0)  # club onto the right shoulder
DUR = round(tend('11') + 0.5, 3); N = int(round(DUR * FPS))
CUTS = [('run', 0.0), ('lock', T_HIT), ('last', 8.82), ('shield', T0['04'] - 0.12), ('medal', tend('04') + 0.05),
        ('offer', tend('06')), ('give', T0['07'] - 0.12), ('go', tend('08') - 0.75), ('arrive', T_ARRIVE), ('catch', T_LIKE + 1.85)]
T_HOME = (CUTS[-1][1] + 2.6, DUR)
def fr(x): return int(round(x * FPS))
_CT = dict(CUTS)
SEQS = [('s1', 0, fr(_CT['last'])), ('s2', fr(_CT['last']), fr(_CT['offer'])), ('s3', fr(_CT['offer']), fr(_CT['arrive'])),
        ('s4', fr(_CT['arrive']), fr(_CT['catch'])), ('s5', fr(_CT['catch']), N)]
_CN = [n for n, _ in CUTS]
def scene(t):
    nm = CUTS[0][0]
    for n_, a in CUTS:
        if t >= a: nm = n_
    return nm
def cut_end(nm): i = _CN.index(nm); return CUTS[i + 1][1] if i + 1 < len(CUTS) else DUR
def village(t): return t >= T_ARRIVE

# =====================================================================================================================
#                                                      PORTAL STATE
# =====================================================================================================================
def portal_state(t):
    """(openness, combat) of the bridge portal"""
    op = 1 - ss(t, *T_CLOSE) + ss(t, *T_OPEN)
    cb = ss(t, T_HIT + 0.05, T_HIT + 0.45) * (1 - ss(t, *T_UNRED))
    return min(1.0, op), cb
def in_combat(t): return T_CLOSE[1] + 0.05 <= t < T_UNRED[0] + 0.25

# =====================================================================================================================
#                                                      KNIGHT (bridge: runs along -Z to the portal; village: walks along +Z)
# =====================================================================================================================
K_START = V((-0.22, 0.0, 8.40)); K_STOP = V((-0.45, 0.0, 1.32))
T_KSTOP = T_HIT + 0.42
I_HIT = V((0.02, 0.0, 0.62))                  # where the club hits: just in front of him, between him and the threshold
K_RUN_SPEED = (K_START[2] - (K_STOP[2] + 0.38)) / T_HIT
TR_START = V((0.0, 0.0, 11.25)); TR_HIT = V((0.70, 0.0, 2.78)); TR_READY = V((0.60, 0.0, 2.50))
K_CENTER = V((-0.22, 0.0, 1.55))                # the ring centre spot he slides to after the handoff
K_BACKFOOT = V((-0.60, 0.0, 0.92))
K_GATE = V((-0.20, 0.0, 0.50)); TR_GATE = V((0.42, 0.0, 1.50))     # S8: both pressed towards the threshold
# village (arrival portal at the origin, they come out walking +Z)
KV0 = V((0.48, 0.0, 2.25)); TV0 = V((-0.58, 0.0, 1.05))
K_SLIPAT = V((1.78, 0.0, 3.32))                # on Codex's wet cobbles beside the fountain
TV_CATCH = V((0.92, 0.0, 3.98))                # at the knight's left-back shoulder, within arm's reach of the shield rim
K_END = V((1.62, 0.0, 6.35)); TV_END = V((0.55, 0.0, 4.55))
def knight_track(t):
    """(base, yaw, phase, mode) for the knight"""
    if not village(t):
        if t < T_HIT:
            z = K_START[2] - K_RUN_SPEED * t; x = lerp(K_START[0], K_STOP[0], seg01(t, 0, T_HIT))
            return V((x, 0, z)), PI - 0.04, (K_START[2] - z), 'run'
        zh = K_START[2] - K_RUN_SPEED * T_HIT
        if t < T_KSTOP:                                                           # skid: speed falls to 0
            u = seg01(t, T_HIT, T_KSTOP); d = K_RUN_SPEED * (T_KSTOP - T_HIT) * (u - 0.5 * u * u) * 0.9
            return V((K_STOP[0], 0, zh - d)), PI - 0.04, None, 'skid'
        b = K_STOP.copy(); yaw_face = ang_to(K_STOP, TR_READY)
        yaw = alerp(PI - 0.04, yaw_face, ss(t, *T_TURN))
        # back step (cut short) and return
        bk = ss(t, *T_BACK) * (1 - ss(t, T_BACK[1] + 0.12, T_BACK[1] + 0.7))
        b = b + (K_BACKFOOT - K_STOP) * 0.45 * bk
        # S5: a half step back when the troll leans in; S7: slide to the ring centre; S8: two quick steps to the threshold
        b = b + (K_CENTER - K_STOP) * ss(t, *T_KSLIDE)
        g = ss(t, *T_GO); b = lerp3(b, K_GATE, g)
        if g > 0: yaw = alerp(yaw, PI - 0.25, ss(t, T_GO[0], T_GO[0] + 0.35))
        return b, yaw, None, 'stand'
    # village
    if t < T_WALK[0]:
        return KV0.copy(), 0.12, None, 'stand'
    if t < T_SLIP:
        u = seg01(t, *T_WALK); b = lerp3(KV0, K_SLIPAT, sm(u) if u < 1 else 1.0)
        return b, ang_to(KV0, K_SLIPAT), np.linalg.norm((b - KV0)[[0, 2]]), 'walk'
    if t < T_HOME[0]:
        return K_SLIPAT.copy(), alerp(ang_to(KV0, K_SLIPAT), ang_to(K_SLIPAT, K_END), ss(t, T_UPRIGHT[1], T_UPRIGHT[1] + 0.8)), None, 'stand'
    u = seg01(t, T_HOME[0], DUR + 0.6); b = lerp3(K_SLIPAT, K_END, u * (0.85 + 0.15 * u))
    return b, ang_to(K_SLIPAT, K_END), np.linalg.norm((b - K_SLIPAT)[[0, 2]]), 'walk'

def shield_state(t, P=None):
    """centre + rotation of the quest-egg shield on his left arm (side carry / raised in front / offered)"""
    b, yaw, _, mode = knight_track(t); Wk = hd.Ry(yaw)
    side_c = b + Wk @ V((-0.36, 0.98, 0.10)); side_n = nz(Wk @ V((-1.0, 0.05, 0.30)))
    up_c = b + Wk @ V((-0.10, 1.24, 0.40)); up_n = nz(Wk @ V((-0.12, 0.08, 1.0)))
    guard_c = b + Wk @ V((-0.22, 1.08, 0.33)); guard_n = nz(Wk @ V((-0.55, 0.05, 1.0)))
    if mode == 'run':
        sw = math.sin(knight_track(t)[2] * 4.2) if knight_track(t)[2] is not None else 0.0
        return side_c + V((0, 0.02 * sw, 0)), A_frame(side_n)
    r = 0.0; g = 0.0
    if not village(t):
        g = ss(t, T_HIT + 0.05, T_HIT + 0.45)                                        # guard after the hit
        r = ss(t, *T_SHIELD) * (1 - ss(t, T_UNTIE[1], T_UNTIE[2]))                  # raised on "I raised my shield"
        g = g * (1 - ss(t, T_OPEN[0], T_OPEN[1] + 0.3))
    else:
        g = 0.0
    c = lerp3(lerp3(side_c, guard_c, g), up_c, r); n = nz(lerp3(lerp3(side_n, guard_n, g), up_n, r))
    if village(t):                                                                   # the slip: the shield swings out, the troll's fingers hook its rim
        sl = slip(t)
        c = c + Wk @ V((-0.08, 0.18, -0.18)) * sl; n = nz(n + Wk @ V((-0.3, 0.5, -0.2)) * sl)
    return c, A_frame(n)
def A_frame(n): return QE_frame(n)
def QE_frame(n):
    """quest-egg shield: local XY = the plate, +Z = its painted face"""
    z = nz(n); x = nz(np.cross(V((0, 1.0, 0)), z)); y = np.cross(z, x); return np.column_stack((x, y, z))
def slip(t):
    """0..1 how far the knight tips back on the wet cobbles (caught at T_CATCH, straightened by T_UPRIGHT)"""
    if not village(t): return 0.0
    return ss(t, T_SLIP, T_CATCH) * (1 - ss(t, *T_UPRIGHT))
def medal_on_belt(P, t):
    """(centre, rotation) of the medallion hanging from the knight's right belt"""
    pel = V(P['_pel']); RW = P['_RW']; b, yaw, ph, mode = knight_track(t)
    tie = pel + RW @ V((0.25, -0.02, 0.11))
    sw = 0.0
    if ph is not None: sw = 0.32 * math.sin(ph * 4.0 + 0.6)
    sw += 0.06 * math.sin(t * 2.3)
    R = RW @ hd.Ry(1.15) @ hd.Rx(0.12 + (0.18 if mode == 'run' else 0.0)) @ hd.Rz(sw)
    tie = tie + R[:, 2] * 0.06                                                       # hangs just outside the thigh, never through it
    return tie - R @ V(A.MEDAL_BELT_TIE) * 0.62, R
MEDAL_SC = 0.62                                                                     # tie hangs closer (the asset's loop is long)
def knight_pose(t):
    b, yaw, ph, mode = knight_track(t); Wk = hd.Ry(yaw); fw = yfwd(yaw)
    P = dict(base=tuple(b), yaw=yaw, lean=0.05, eyes='open', mouth='grit', brow=0.35, cape_t=t, cape_sway=0.25 * math.sin(t * 2.2),
             lpalm_local=False, rpalm_local=False, lgrip=0.6, rgrip=0.45)
    breathe = 0.012 * math.sin(t * 2 * PI / 2.4)
    P['lean'] += breathe
    if mode == 'run':
        P.update(walk=ph * 4.6, stride=0.36, lift=0.17, lean=0.2, mouth='grit', brow=-0.3)
        s_ = math.sin(ph * 4.6)
        P['rh'] = (0.26, 1.02 + 0.10 * s_, 0.10 + 0.26 * s_); P['rgrip'] = 0.8; P['rpole_c'] = (1.0, -0.4, -0.6)
        P['head'] = (0.12 * math.sin(t * 1.3), 0.06, 0.0)
        if t > 2.0: P['head'] = (lerp(0.12 * math.sin(t * 1.3), -0.5, ss(t, 2.0, 2.6) * (1 - ss(t, 3.0, 3.6))), 0.0, 0.0)   # glance back at the troll
    elif mode == 'walk':
        P.update(walk=ph * 5.2, stride=0.28 if t < T_SLIP else 0.25, lift=0.11, lean=0.06, mouth='smile' if t > T_SMILE else 'neutral', brow=0.0)
        s_ = math.sin(ph * 5.2); P['rh'] = (0.25, 0.86, 0.04 - 0.12 * s_); P['rgrip'] = 0.4
    else:
        P['crouch'] = 0.05
    # after the hit: skid + turn + guard
    if not village(t) and t >= T_HIT:
        sk = win(t, T_HIT, T_KSTOP + 0.25, 0.1)
        P['lean'] = 0.05 - 0.22 * sk + breathe; P['crouch'] = 0.08 + 0.1 * sk; P['eyes'] = 'wide' if t < T_HIT + 1.2 else 'open'
        P['mouth'] = 'o' if t < T_HIT + 0.9 else 'grit'
        if sk > 0:                                                                   # boots planted, sliding
            for sd, key in ((1, 'r'), (-1, 'l')):
                P[key + 'f_w'] = tuple(b + Wk @ V((sd * 0.14, 0.075, 0.18 if sd > 0 else -0.16)))
    # look: at the troll by default (after the turn), at the club / palm in S4, at the medallion in S5-S6
    if not village(t) and t >= T_TURN[0]:
        tb_ = troll_track(t)[0]; th = tb_ + V((0, 2.25, 0)); tgt = th                  # (no troll pose here: the troll's pose reads the knight's)
        if T_REACH[0] < t < T_UNTIE[1]:                                              # eyes: from the raised club down to the palm at his belt
            tgt = lerp3(club_dir_target(t)[0], b + Wk @ V((0.3, 0.95, 0.35)), ss(t, T_REACH[0], T_REACH[0] + 0.5))
        if T_UNTIE[1] < t < T_HAND + 0.3: tgt = lerp3(tgt, medal_state(t)[0], 0.55)
        dv = nz(tgt - (b + V((0, 1.68, 0)))); hy = math.atan2(dv[0], dv[2]) - yaw
        hy = (hy + PI) % (2 * PI) - PI
        P['head'] = (max(-0.7, min(0.7, hy)), max(-0.4, min(0.5, math.asin(max(-1, min(1, dv[1]))))), 0.0)
    if not village(t) and T_SHIELD[0] < t < T_UNTIE[1]:
        du = ss(t, *T_SHIELD) * (1 - ss(t, T_REACH[1], T_REACH[1] + 0.6))
        P['crouch'] = P.get('crouch', 0) + 0.08 * du; h0 = P.get('head', (0, 0, 0)); P['head'] = (h0[0], h0[1] - 0.3 * du, 0.0); P['brow'] = 0.7
    # shield hand
    c, R = shield_state(t)
    P['lh_w'] = tuple(c + R @ V((0.02, 0.0, -0.075))); P['lpalm'] = tuple(-R[:, 2]); P['lpole_c'] = (-1.0, -0.6, -0.2)
    # right hand: medallion business on the bridge
    if not village(t):
        ms, mr, holder = medal_state(t) if t >= T_UNTIE[1] else (None, None, 'belt')
        if holder == 'kh':
            P['rh_w'] = tuple(ms + mr @ V(A.MEDAL_HANDOFF_GRIPS[1]) * 1.0 + mr @ V((0.03, -0.02, -0.03))); P['rpalm'] = tuple(nz(-mr[:, 0] * 0.6 + mr[:, 2] * -0.3))
            P['rgrip'] = 0.7; P['rpole_c'] = (1.0, -0.6, -0.3)
        elif t >= T_HIT + 0.3:
            rest = b + Wk @ V((0.30, 0.92, 0.12)); P['rh_w'] = tuple(rest + V((0, 0.02 * math.sin(t * 2.1), 0))); P['rpalm'] = tuple(Wk @ V((-1.0, 0.0, 0.2)))
            if T_UNTIE[0] - 0.35 < t < T_UNTIE[1]:                                   # hand travels to the belt, pinches the medallion
                beltp = b + Wk @ V((0.27, 0.80, 0.16)); P['rh_w'] = tuple(lerp3(V(P['rh_w']), beltp, ss(t, T_UNTIE[0] - 0.35, T_UNTIE[0] + 0.1)))
                P['rpalm'] = tuple(Wk @ V((-0.6, 0.0, 0.8))); P['rgrip'] = 0.6
            P['rpole_c'] = (1.0, -0.4, -0.5)
        if T_HAND <= t < T_KBACK[1] + 0.5:                                            # from where he let go back to his side
            m0, r0, _ = medal_state(T_HAND - 1e-3); let_go = m0 + r0 @ V(A.MEDAL_HANDOFF_GRIPS[1]) + r0 @ V((0.03, -0.02, -0.03))
            u = ss(t, T_HAND, T_KBACK[1]); P['rh_w'] = tuple(lerp3(let_go, b + Wk @ V((0.30, 0.95, 0.15)), u))
        if t >= T_GO[0]:                                                             # quick steps: arms move
            g = ss(t, *T_GO); P['walk'] = 7.5 * seg01(t, *T_GO) * PI / 2 * 2; P['stride'] = 0.2 * win(t, T_GO[0], T_GO[1], 0.15); P['lift'] = 0.1 * win(t, T_GO[0], T_GO[1], 0.15)
            P['lean'] = 0.12 * g; P.pop('rf_w', None); P.pop('lf_w', None)
            P['mouth'] = 'grit'
    # village beats
    if village(t):
        wob = win(t, T_WOB[0], T_WOB[1], 0.25)
        P['side'] = 0.14 * wob * math.sin((t - T_WOB[0]) * 7.5); P['lean'] = P['lean'] + 0.1 * wob * math.sin((t - T_WOB[0]) * 5.5 + 1.0)
        if t < T_WOB[1]: P['eyes'] = 'wide'; P['mouth'] = 'o'
        if T_WOB[1] <= t < T_SLIP: P['mouth'] = 'smile' if t > T_LIKE else 'neutral'; P['eyes'] = 'open'
        sl = slip(t)
        if sl > 0:                                                                   # heel out in front, body tips back
            P['lean'] = P['lean'] - 0.42 * sl; P['crouch'] = 0.12 * sl; P['eyes'] = 'wide'; P['mouth'] = 'o'; P['brow'] = -0.3
            P['rf_w'] = tuple(b + Wk @ V((0.11 + 0.02 * sl, 0.075 + 0.22 * sl, 0.02 + 0.5 * sl))); P['lf_w'] = tuple(b + Wk @ V((-0.11 - 0.02 * sl, 0.075, 0.02 - 0.14 * sl)))
            P['rh_w'] = tuple(lerp3(b + Wk @ V((0.25, 0.86, 0.04)), b + Wk @ V((0.45, 1.25 + 0.15 * sl, -0.05)), sm(min(1.0, sl * 1.6)))); P['rpalm'] = tuple(nz(lerp3(Wk @ V((-1.0, 0, 0.2)), Wk @ V((0.0, -1.0, 0.0)), sl)))
            P.pop('walk', None)
        if t > T_SMILE: P['mouth'] = 'smile'; P['brow'] = -0.1
        if t >= T_HOME[0]:                                                           # looks back at the troll, then ahead
            lb = win(t, T_HOME[0] + 0.3, T_HOME[0] + 2.4, 0.4); P['head'] = (0.85 * lb, 0.0, 0.0); P['twist'] = 0.25 * lb
        elif t > T_UPRIGHT[1]:
            P['head'] = (0.7 * win(t, T_UPRIGHT[1], T_HOME[0], 0.4), 0.1, 0.0)
        if t < T_WALK[0] and t > T_LOOKM[0]:
            P['head'] = (0.65 * win(t, T_LOOKM[0], T_WALK[0], 0.35), 0.05, 0.0)
    return P

# =====================================================================================================================
#                                                      TROLL
# =====================================================================================================================
TROLL_SPEED = (TR_START[2] - TR_HIT[2]) / (T_WIND[0] + 0.1)
def troll_track(t):
    if not village(t):
        if t < T_WIND[0] + 0.1:
            u = t / (T_WIND[0] + 0.1); z = TR_START[2] - TROLL_SPEED * t; x = lerp(TR_START[0], TR_HIT[0], u)
            return V((x, 0, z)), PI + 0.05, TR_START[2] - z, 'run'
        b = TR_HIT.copy(); yaw = alerp(PI + 0.05, ang_to(TR_HIT, K_STOP), ss(t, T_HIT + 0.2, T_HIT + 0.9))
        b = lerp3(b, TR_READY, ss(t, *T_TSTEP))
        b = b + (TR_HIT - TR_READY) * 0.55 * ss(t, *T_TBACK)                          # his step back when the medallion comes out
        yaw_k = ang_to(b, knight_track(t)[0])
        if t > T_TSTEP[0]: yaw = alerp(yaw, yaw_k, ss(t, T_TSTEP[0], T_TSTEP[1]))
        gt = ss(t, *T_TGO); b = lerp3(b, TR_GATE, gt)
        if gt > 0: yaw = alerp(yaw, PI + 0.25, ss(t, T_TGO[0], T_TGO[0] + 0.4))
        return b, yaw, None, ('walkstep' if 0 < gt < 1 else 'stand')
    # village
    if t < T_WALK[0] + 0.3:
        b = lerp3(TV0, TV0 + V((0.12, 0, 0.32)), ss(t, T_ARRIVE + 0.15, T_ARRIVE + 0.65)); return b, 0.18, None, 'stand'
    b1 = TV0 + V((0.12, 0, 0.32))
    if t < T_CATCH:
        u = seg01(t, T_WALK[0] + 0.3, T_CATCH - 0.15); b = lerp3(b1, TV_CATCH, sm(u))
        yaw = alerp(ang_to(b1, TV_CATCH), ang_to(TV_CATCH, K_SLIPAT), ss(t, T_CATCH - 0.65, T_CATCH))   # turns to him as he arrives
        return b, yaw, np.linalg.norm((b - b1)[[0, 2]]), 'walk'
    if t < T_HOME[0] + 0.5:
        return TV_CATCH.copy(), alerp(ang_to(b1, TV_CATCH), ang_to(TV_CATCH, K_SLIPAT), ss(t, T_CATCH - 0.65, T_CATCH)), None, 'stand'
    u = seg01(t, T_HOME[0] + 0.5, DUR + 0.9); b = lerp3(TV_CATCH, TV_END, u * (0.85 + 0.15 * u))
    yaw = alerp(ang_to(TV_CATCH, K_SLIPAT), ang_to(TV_CATCH, TV_END), ss(t, T_HOME[0] + 0.5, T_HOME[0] + 1.2))
    return b, yaw, np.linalg.norm((b - TV_CATCH)[[0, 2]]), 'walk'
_TP = {}
def troll_pose_cache(t):
    if t not in _TP:
        if len(_TP) > 64: _TP.pop(next(iter(_TP)))                                  # evict the oldest only (a clear made extra pose calls)
        P = troll_pose(t); BT.troll(P); _TP[t] = P
    return _TP[t]
def troll_lhand(t):
    b, yaw, _, _ = troll_track(t)
    return V(troll_pose_cache(t).get('_lwrist', b + V((0, 1.3, 0))))
def club_dir_target(t):
    """desired club axis (grip -> head) and right-hand target"""
    b, yaw, ph, mode = troll_track(t); Wt = hd.Ry(yaw); fw = yfwd(yaw)
    carry_h = b + Wt @ V((0.45, 1.45, 0.05)); carry_d = nz(Wt @ V((0.25, 0.9, -0.35)))        # on the run: up and back, ready
    over_h = b + Wt @ V((0.30, 2.35, -0.10)); over_d = nz(Wt @ V((0.05, 0.6, -1.0)))           # wind-up over the head
    imp_d = nz(I_HIT + V((0, 0.06, 0)) - (b + Wt @ V((0.25, 1.15, 1.0)))); imp_h = I_HIT + V((0, 0.08, 0)) - imp_d * 1.02
    raise_h = b + Wt @ V((0.42, 1.95, 0.25)); raise_d = nz(Wt @ V((0.15, 0.95, -0.2)))          # raised, threatening (S3-S4)
    low_h = b + Wt @ V((0.46, 1.08, 0.12)); low_d = nz(Wt @ V((0.25, -0.75, 0.6)))              # lowering: down by his right side
    rest_tip = None
    if t < T_WIND[0]: return carry_h, carry_d
    if t < T_WIND[1]: u = ss(t, *T_WIND); return lerp3(carry_h, over_h, u), nz(lerp3(carry_d, over_d, u))
    if t < T_HIT: u = seg01(t, T_WIND[1], T_HIT) ** 1.6; return lerp3(over_h, imp_h, u), nz(lerp3(over_d, imp_d, u))
    if t < T_HIT + 0.55: return imp_h, imp_d                                                   # the club stays on the stone, dust rises
    u = ss(t, T_HIT + 0.55, T_HIT + 1.3); h, d = lerp3(imp_h, carry_h, u), nz(lerp3(imp_d, carry_d, u))
    r = ss(t, *T_RAISE); h, d = lerp3(h, raise_h, r), nz(lerp3(d, raise_d, r))
    lo = ss(t, *T_LOWER1); h, d = lerp3(h, lerp3(raise_h, low_h, 0.85), lo), nz(lerp3(d, nz(lerp3(raise_d, low_d, 0.85)), lo))
    # S7: the tip comes down onto the stone in front of his right foot
    tip_pt = b + Wt @ V((0.72, 0.0, 0.62))
    cd = nz(tip_pt + V((0, 0.02, 0)) - (b + Wt @ V((0.48, 1.05, 0.2)))); ch = tip_pt - cd * A.CLUB_GROUND_TIP[1]
    c = ss(t, T_CLUB - 0.65, T_CLUB); h, d = lerp3(h, ch, c), nz(lerp3(d, cd, c))
    # S8: lifted again as he follows
    g = ss(t, *T_TGO); h, d = lerp3(h, raise_h, g), nz(lerp3(d, raise_d, g))
    if village(t):                                                                  # on his right shoulder, head behind him (never swings into the knight)
        sh_h = b + Wt @ V((0.34, 1.80, 0.32)); sh_d = nz(Wt @ V((-0.2, 0.45, -0.85)))
        lift = win(t, T_SHOULDER[0], T_SHOULDER[1], 0.3)                            # line 11: he hoists it and settles it again
        arr = 1 - ss(t, T_ARRIVE, T_ARRIVE + 0.5)
        return sh_h + V((0, 0.12 * lift + 0.1 * arr, 0.0)) + Wt @ V((0.0, 0.0, 0.1 * lift)), nz(sh_d + Wt @ V((0, 0.35 * lift, 0)))
    return h, d
def troll_pose(t):
    b, yaw, ph, mode = troll_track(t); Wt = hd.Ry(yaw); fw = yfwd(yaw)
    P = dict(base=tuple(b), yaw=yaw, lean=0.06, eyes='open', mouth='grit', brow=0.6, rgrip=0.85, lgrip=0.35, rpalm_local=False, lpalm_local=False)
    P['lean'] += 0.015 * math.sin(t * 2 * PI / 3.1)
    if mode == 'run': P.update(walk=ph * 3.1, stride=0.5, lift=0.2, lean=0.22)
    if mode == 'walk':
        f_ = 1 - ss(t, T_CATCH - 0.5, T_CATCH - 0.15) if t < T_CATCH else 1.0
        P.update(walk=ph * 3.6, stride=0.36 * f_, lift=0.12 * f_, lean=0.06)
    if mode == 'walkstep': P.update(walk=8 * seg01(t, *T_TGO), stride=0.3, lift=0.12, lean=0.15)
    if not village(t):
        lun = ss(t, T_WIND[1] - 0.1, T_HIT) * (1 - ss(t, T_HIT + 0.55, T_HIT + 1.3))     # the lunge into the strike
        P['lean'] = P['lean'] + 0.42 * lun; P['crouch'] = 0.22 * lun
        if lun > 0.1: P['rf_w'] = tuple(b + Wt @ V((0.2, 0.09, 0.5 * lun))); P['lf_w'] = tuple(b + Wt @ V((-0.2, 0.09, -0.35 * lun)))
        P['mouth'] = 'grit' if t < T_HIT + 1.0 else 'neutral'
        if t > T_GLINT: P['mouth'] = 'o' if t < T_GLINT + 0.6 else 'neutral'; P['brow'] = 0.2 if t < T_HAND else -0.2
        if t > tend('06') - 0.6: P['brow'] = -0.4; P['mouth'] = 'neutral'
        if t > T_HAND + 0.4: P['mouth'] = 'smile' if t > T_OPEN[1] else 'neutral'
    # right hand: the club
    h, d = club_dir_target(t); P['rh_w'] = tuple(h); P['rpalm'] = tuple(nz(np.cross(d, fw) if np.linalg.norm(np.cross(d, fw)) > 0.2 else Wt @ V((-1.0, 0, 0)))); P['rpole_c'] = (1.0, -0.5, -0.4)
    # left hand: free / reach / receive / hold the medallion / catch the shield rim
    rest_l = b + Wt @ V((-0.42, 1.05, 0.12)) + V((0, 0.03 * math.sin(t * 1.7), 0))
    lh = rest_l; lp = Wt @ V((1.0, 0.0, 0.25))
    if mode == 'run': s_ = math.sin(ph * 3.1); lh = b + Wt @ V((-0.38, 1.30 - 0.1 * s_, 0.1 - 0.28 * s_)); lp = Wt @ V((1.0, 0, 0))
    if not village(t):
        kc = knight_pose_cache(t)
        belt = V(kc['_pel']) + kc['_RW'] @ V((0.30, 0.02, 0.22)) if '_pel' in kc else K_STOP + V((0.3, 0.95, 0.2))
        r_ = ss(t, *T_REACH) * (1 - ss(t, T_UNTIE[0] + 0.1, T_UNTIE[2]))
        lh = lerp3(lh, belt + V((0.0, 0.10, 0.0)), r_ * 0.92); lp = nz(lerp3(lp, V((0, 1.0, 0)) * 0.3 + nz(belt - b) * 0.0 + Wt @ V((0.3, 0.85, 0.2)), r_))
        if r_ > 0: P['lgrip'] = 0.15; P['lpole_c'] = (-1.0, -0.2, -0.2)
        ms, mr, holder = medal_state(t)
        po = ss(t, T_TBACK[0], T_TBACK[1]) * (1 - ss(t, T_HAND - 0.45, T_HAND - 0.1))            # palm open at chest height, waiting
        open_h = b + Wt @ V((-0.30, 1.30, 0.55)); lh = lerp3(lh, open_h, po); lp = nz(lerp3(lp, Wt @ V((0.2, 1.0, 0.5)), po))
        pu = ss(t, *T_PALM)                                                         # palm turned up under the offered medallion
        under = ms - V((0, 0.17, 0)) + mr[:, 2] * 0.02
        if holder == 'kh': lh = lerp3(lh, under, pu * ss(t, T_HAND - 0.5, T_HAND - 0.05)); lp = nz(lerp3(lp, V((0, 1.0, 0)), pu))
        if holder == 'tl':
            P['lgrip'] = 0.65; lh = ms + mr @ V((0, -0.03, -0.035)) - V((0, 0.05, 0)); lp = V((0.0, 1.0, 0.0)) * 0.4 + Wt @ V((0.4, 0.0, 0.6))
            lp = nz(lp)
    else:
        kc = knight_pose_cache(t)
        if T_CATCH - 0.35 < t < T_UPRIGHT[1] + 0.7:                              # fingers hook the shield's outer rim
            c, R = shield_state(t); rim = c + R @ rim_local()                      # the rim point nearest his left shoulder (fixed)
            u = ss(t, T_CATCH - 0.35, T_CATCH) * (1 - ss(t, T_UPRIGHT[1] + 0.15, T_UPRIGHT[1] + 0.7))
            lh = lerp3(lh, rim + R[:, 2] * 0.03, u); lp = nz(lerp3(lp, -R[:, 0] + R[:, 2] * 0.3, u)); P['lgrip'] = 0.4 + 0.45 * u
            P['lean'] = P['lean'] + 0.2 * u; P['crouch'] = 0.08 * u; P['lpole_c'] = (-1.0, -0.4, -0.2)
        if T_LOOKM[0] < t < T_LOOKM[1] + 0.6:                                    # lifts the wrist (medallion) to look at it
            u = win(t, T_LOOKM[0], T_LOOKM[1] + 0.6, 0.3); lh = lerp3(lh, b + Wt @ V((-0.15, 1.62, 0.42)), u); lp = nz(lerp3(lp, Wt @ V((0.4, 0.2, -1.0)), u))
    P['lh_w'] = tuple(lh); P['lpalm'] = tuple(nz(lp))
    # head / gaze
    if not village(t):
        kc = knight_pose_cache(t) if t >= T_HIT else None
        if kc is not None:
            tgt = V(kc['_head'])
            if t > T_GLINT: tgt = lerp3(tgt, medal_state(t)[0], ss(t, T_GLINT, T_GLINT + 0.3) * (1 - ss(t, T_HAND + 0.2, T_HAND + 0.8)))
            if t > T_HAND + 0.8: tgt = V(kc['_head'])
            dv = nz(tgt - (b + V((0, 2.2, 0)))); hy = (math.atan2(dv[0], dv[2]) - yaw + PI) % (2 * PI) - PI
            P['head'] = (max(-0.6, min(0.6, hy)), max(-0.6, min(0.3, math.asin(max(-1, min(1, dv[1]))))), 0.0)
    else:
        kc = knight_pose_cache(t); tgt = V(kc['_head'])
        if T_LOOKM[0] < t < T_LOOKM[1]: tgt = troll_lhand_raw(P, b, Wt)
        dv = nz(tgt - (b + V((0, 2.2, 0)))); hy = (math.atan2(dv[0], dv[2]) - yaw + PI) % (2 * PI) - PI
        P['head'] = (max(-0.6, min(0.6, hy)), max(-0.6, min(0.3, math.asin(max(-1, min(1, dv[1]))))), 0.0)
        P['mouth'] = 'smile' if t > T_LOOKM[1] else 'neutral'; P['brow'] = -0.3
        if win(t, T0['11'], tend('11'), 0.1) > 0.5: P['mouth'] = 'open' if int(t * 8) % 2 == 0 else 'smile'
    return P
def troll_lhand_raw(P, b, Wt): return V(P['lh_w'])
_KP = {}
def knight_pose_cache(t):
    if t not in _KP:
        if len(_KP) > 64: _KP.pop(next(iter(_KP)))
        P = knight_pose(t); QE.knight(P); _KP[t] = P
    return _KP[t]

# =====================================================================================================================
#                                                      MEDALLION (one prop: belt -> knight's right hand -> troll's left hand -> his wrist)
# =====================================================================================================================
def medal_state(t):
    """(centre, rotation, holder): 'belt' | 'kh' knight's hand | 'tl' troll's left hand | 'tw' troll's wrist"""
    if village(t):
        tp = troll_pose_cache(t) if '_lwrist' in troll_pose_cache(t) else None
        wr = V(tp['_lwrist']); dr = V(tp['_ldir'])
        R = frame_y(V((0, 1.0, 0)), hint=yfwd(troll_track(t)[1]))
        R = R @ hd.Rz(0.15 * math.sin(t * 2.7))
        c_ = wr - R @ V(A.MEDAL_WRIST_CENTER) * 1.0 + dr * 0.02
        cu = ss(t, T_CATCH - 0.45, T_CATCH - 0.1) * (1 - ss(t, T_UPRIGHT[1] + 0.15, T_UPRIGHT[1] + 0.7))
        if cu > 0:                                                                  # while his fingers hold the rim it hangs OUTSIDE the shield
            sc_, sR = shield_state(t); c_ = c_ + sR[:, 2] * 0.16 * cu
        return c_, R, 'tw'
    if t < T_UNTIE[1]:
        kc = knight_pose_cache(t); c, R = medal_on_belt(kc, t)
        if t > T_UNTIE[0]:                                                          # the right hand is on it (pinch at the edge)
            pass
        return c, R, 'belt'
    b, yaw, _, _ = knight_track(t); Wk = hd.Ry(yaw)
    tb, tyaw, _, _ = troll_track(t)
    face_cam = Wk @ hd.Ry(-0.35)                                                     # motif towards the lens (S5 camera side)
    chest = b + Wk @ V((0.18, 1.32, 0.42))
    offer = lerp3(b + Wk @ V((0.10, 1.22, 0.70)), (b + tb) / 2 + V((0, 1.22, 0)), 0.62)
    if t < T_HAND:
        belt_c, belt_R = _belt_untie()
        u = ss(t, T_UNTIE[1], T_UNTIE[2]); c = lerp3(belt_c, chest, u)
        o = ss(t, *T_OFFER); c = lerp3(c, offer, o)
        R = Wk @ hd.Ry(lerp(-0.35, -0.9, o))
        return c + V((0, 0.006 * math.sin(t * 3.0), 0)), R, 'kh'
    # troll's left hand: carried to his chest
    Wt = hd.Ry(tyaw)
    hold = tb + Wt @ V((-0.22, 1.45, 0.42))
    u = ss(t, T_HAND, T_HAND + 0.9); c = lerp3(offer, hold, u)
    R = Wt @ hd.Ry(PI + 0.4)
    return c, R, 'tl'

_BU = []
def _belt_untie():
    """where the medallion hung the moment he untied it (computed once: QA tools must not see a pose from another time)"""
    if not _BU: _BU.append(_belt_from_pose())
    return _BU[0]
def _belt_from_pose():
    P = knight_pose(T_UNTIE[1] - 1e-3); QE.knight(P); return medal_on_belt(P, T_UNTIE[1] - 1e-3)
_RIM = []
def rim_local():
    """the shield-rim point (shield-local) the troll's fingers hook, fixed at the catch"""
    if not _RIM:
        c, R = shield_state(T_CATCH); b, yaw = troll_track(T_CATCH)[:2]; shp = b + hd.Ry(yaw) @ V((-0.30, 1.9, 0.05))
        _RIM.append(min(((-0.35, 0.34), (-0.24, 0.43), (0.24, 0.43), (0.35, 0.34), (0.32, -0.19), (-0.32, -0.19)),
                        key=lambda q_: np.linalg.norm(c + R @ V((*q_, 0.0)) - shp)))
    return V((*_RIM[0], 0.0))

# =====================================================================================================================
#                                                      BRIDGE PIECES
# =====================================================================================================================
def slab_state(name, t):
    """(offset, pitch, roll): wobble under the feet, then the drop into the river"""
    if name == 'last':
        t0 = T_LAST; sh = 0.012 * math.sin(t * 37) * win(t, t0 - 0.6, t0 + 0.05, 0.1)
    else:
        t0 = T_FIRST; sh = 0.010 * math.sin(t * 41) * (win(t, 1.1, 1.9, 0.1) + win(t, t0 - 0.5, t0 + 0.05, 0.1))
    if t < t0: return (0.0, sh, 0.0), 0.012 * math.sin(t * 29) * (abs(sh) > 0), 0.0
    u = t - t0; hg = 0.4                                                            # 0.4 s hinging on one edge, then the drop
    half = 0.5 * (A.SLAB_BOUNDS[name][1] - A.SLAB_BOUNDS[name][0]); sgn = -1 if name == 'last' else 1
    ang = 0.75 * min(u, hg) / hg * (u / hg if u < hg else 1.0)
    off = V((0.0, -half * math.sin(ang), sgn * half * (1 - math.cos(ang))))
    pitch = -sgn * ang
    if u > hg:
        v = u - hg; off = off + V((0.04 * v, -0.5 * 9.0 * v * v - 1.2 * v, sgn * 0.3 * v)); pitch -= sgn * 1.1 * v
    if off[1] < -3.2: return None
    return tuple(off), pitch, 0.25 * max(0.0, u - hg)
CHIPS = [(T_CHIP, V((-1.22, 0.045, 7.25)), 0), (T_CHIP + 0.25, V((-1.24, 0.045, 7.8)), 1), (2.6, V((-1.25, 0.045, 6.05)), 2),
         (3.35, V((-1.22, 0.045, 5.3)), 3), (3.7, V((1.22, 0.045, 4.6)), 4)]
SEAMS = [(T_CHIP - 0.05, V((-0.35, 0.02, 6.34))), (T_CHIP + 0.95, V((0.1, 0.02, 5.12))), (3.25, V((0.45, 0.02, 6.34))), (3.9, V((0.5, 0.02, 5.12)))]
def chip_faces(t):
    q = []
    for t0, p, i in CHIPS:
        if t > t0 + 0.85: continue
        u = max(0.0, t - t0); sd = 1 if p[0] > 0 else -1
        c = p + V((sd * 0.5 * u, -4.5 * u * u, 0.05 * u))
        q += hd.bx(tuple(c), hd.Rx(3 * u) @ hd.Rz(-sd * 2.5 * u), (0.2, 0.045, 0.16), A.STONE[(i + 3) % 4])
    return q
def splashes(t):
    q = []
    for t0 in [x[0] + 0.78 for x in CHIPS] + [T_LAST + 0.78, T_FIRST + 0.78]:
        if t0 <= t < t0 + 0.7:
            q += fx.puff(t, t0, (0.0, E.RIVER_Y + 0.1, 4.8), life=0.7, n=10, r=0.6, col=(220, 236, 240), seed=int(t0 * 10))
    return q

# =====================================================================================================================
#                                                      CAMERA
# =====================================================================================================================
def front34(kb, yaw, back=1.0):
    """the opening's framing (and the loop's last frame): front 3/4 from his right, knight ~60 % of the frame"""
    r = yright(yaw); f = yfwd(yaw)
    return kb + r * 1.05 + f * 2.05 + V((0, 0.95, 0)), kb - r * 0.25 - f * back + V((0, 1.36, 0)), 44
def cam_shot(t):
    sc = scene(t); a, b_ = _CT[sc], cut_end(sc); u = ss(t, a, b_)
    kb, kyaw = knight_track(t)[:2]
    if sc == 'run':                                                                 # front 3/4, sliding back with him
        pos, tg, fov = front34(kb, PI - 0.04)
        w = ss(t, 3.55, T_HIT)                                                      # the last beat: swings out to the side: arch, knight, troll + swing
        pos = lerp3(pos, V((-2.9, 1.5, 3.4)), w); tg = lerp3(tg, V((0.12, 1.32, 1.55)), w)
        return pos, tg, lerp(fov, 54, w)
    if sc == 'lock':                                                                # side medium close: knight + the portal opening
        return lerp3((-2.9, 1.5, 3.4), (-2.45, 1.45, 3.0), u), lerp3((0.12, 1.32, 1.55), (0.05, 1.3, 1.5), u), lerp(54, 48, u)
    if sc == 'last':                                                                # over the far slab: tips down to it as it drops, rises to his face
        pos = lerp3(V((-2.35, 2.2, 5.9)), V((-2.2, 2.0, 5.6)), u)
        dn = ss(t, T_LAST - 0.45, T_LAST - 0.05) * (1 - ss(t, T_FIRST + 0.35, T_FIRST + 1.2))
        face = ss(t, T_FIRST + 0.35, T_FIRST + 1.2)
        tg = lerp3(lerp3(V((0.0, 1.2, 2.0)), V((0.0, 0.1, 3.9)), dn), V((-0.45, 1.62, 1.32)), face)
        return pos, tg, lerp(lerp(38, 52, dn), 26, face)
    if sc == 'shield':                                                              # shield level, from his right-front; small lateral slide
        return lerp3((1.55, 1.30, 0.75), (1.40, 1.30, 0.62), u), lerp3((-0.08, 1.45, 1.75), (-0.05, 1.42, 1.78), u), 52
    if sc == 'medal':                                                               # over the troll's left shoulder, pushing in to the medallion
        tb, tyaw = troll_track(t)[:2]; Wt = hd.Ry(tyaw)
        pos = tb + Wt @ V((-1.3, 1.72, -0.35)); tg = lerp3(kb + V((0, 1.45, 0)), medal_state(t)[0] if t >= T_UNTIE[1] else kb + V((0.1, 1.0, 0)), 0.35 + 0.35 * u)
        return pos, tg, lerp(38, 32, u)
    if sc == 'offer':                                                               # between the hands, sliding sideways to open the gap
        return lerp3((2.15, 1.35, 0.55), (2.3, 1.35, 0.9), u), lerp3((0.12, 1.3, 1.95), (0.15, 1.3, 2.0), u), 48
    if sc == 'give':                                                                # medium two-shot from the side, slight arc
        return lerp3((2.45, 1.50, 0.55), (2.55, 1.48, 1.05), u), lerp3((0.05, 1.32, 1.85), (0.0, 1.30, 1.8), u), 42
    if sc == 'go':                                                                  # along the portal axis from the side: knight first, the troll after him
        return lerp3((-3.3, 1.6, 3.3), (-3.0, 1.65, 3.0), u), lerp3((0.3, 1.4, 1.2), (0.25, 1.5, 0.9), u), 52
    if sc == 'arrive':                                                              # village: front-right, eases back; arch + fountain in frame
        return lerp3((1.75, 1.55, 4.55), (2.0, 1.6, 4.95), u), lerp3((-0.05, 1.3, 1.6), (0.1, 1.25, 1.75), u), 50
    if sc == 'catch':                                                               # shield side for the slip + catch, then the opening's framing (loop)
        early = lerp3(V((2.95, 1.28, 5.75)), V((2.85, 1.25, 5.5)), ss(t, a, T_HOME[0])); early_t = V((1.4, 1.15, 3.45))
        pe, te, fe = front34(kb, kyaw)
        w = ss(t, T_HOME[0] - 0.3, T_HOME[0] + 1.6)
        return lerp3(early, pe, w), lerp3(early_t + V((0, 0.12, 0)), te, w), lerp(52, fe, w)
    return V((0, 2, 6)), V((0, 1, 0)), 50

# =====================================================================================================================
#                                                      RENDER
# =====================================================================================================================
TURQ = (99, 246, 232)
def world_layers(t):
    sc = scene(t); L = []; X = []                                         # X: effects, drawn after the actors (stable layer order)
    kp = knight_pose_cache(t); tp = troll_pose_cache(t)
    if not village(t):
        L += list(E.bridge_environment(t)); L.append(A.bridge_static())
        for nm in ('first', 'last'):
            st = slab_state(nm, t)
            if st: off, pi_, ro = st; L.append(A.bridge_slab(nm, offset=off, pitch=pi_, roll=ro))
        L.append(A.portal_arch()); op, cb = portal_state(t)
        wrap = win(t, T_GO[1] - 0.05, T_PORT + 0.3, 0.2)
        L.append(A.portal_energy(time=t, openness=op, combat=cb))
        X.append(chip_faces(t)); X.append(splashes(t))
        for t0, p_ in SEAMS:                                                        # dust spurts out of the seams as they crack under the feet
            if t0 <= t < t0 + 0.7: X.append(fx.dust(t, t0, tuple(p_), life=0.7, n=10, r0=0.1, r1=0.7, size=0.05, col0=(170, 165, 150), col1=(205, 200, 188), seed=int(t0 * 7)))
        if T_HIT <= t < T_HIT + 1.3:
            X.append(fx.dust(t, T_HIT, tuple(I_HIT), life=1.2, n=16, r0=0.15, r1=1.1, size=0.05, col0=(176, 172, 160), col1=(214, 210, 198), seed=4))
            X.append(fx.sparks(t, T_HIT, tuple(I_HIT + V((0, 0.08, 0))), life=0.3, n=10, r=0.5, seed=5))
        if T_CLUB <= t < T_CLUB + 0.8: X.append(fx.dust(t, T_CLUB, tuple(club_tip(t)), life=0.8, n=8, r0=0.1, r1=0.5, size=0.04, seed=6))
        if wrap > 0: X.append(fx.pillar(t, T_GO[1] - 0.05, tuple(V(A.RING_CENTER)), life=T_PORT - T_GO[1] + 0.4, r=1.62, h=4.2, col=(170, 255, 240), n=11, seed=7))
        if T_OPEN[0] <= t < T_OPEN[0] + 0.7: X.append(fx.shock_ring(t, T_OPEN[0], tuple(V(A.RING_CENTER)), life=0.7, r0=0.4, r1=2.6, col=(170, 255, 240)))
        if T_HIT + 0.05 <= t < T_HIT + 0.65: X.append(fx.shock_ring(t, T_HIT + 0.05, tuple(V(A.RING_CENTER)), life=0.6, r0=1.7, r1=0.6, col=(255, 110, 90)))
    else:
        L += list(E.village_environment(t)); L.append(A.portal_arch())
        L.append(A.portal_energy(time=t, openness=1.0 - 0.25 * ss(t, T_ARRIVE + 0.6, T_ARRIVE + 1.6), combat=0.0))
        if t < T_ARRIVE + 0.8: X.append(fx.pillar(t, T_ARRIVE - 0.3, tuple(V(A.RING_CENTER)), life=1.1, r=1.62, h=4.2, col=(170, 255, 240), n=11, seed=8))
        if t < T_ARRIVE + 0.7: X.append(fx.shock_ring(t, T_ARRIVE, tuple(V(A.RING_CENTER)), life=0.7, r0=0.6, r1=3.0, col=(170, 255, 240)))
        if T_SLIP <= t < T_SLIP + 0.6: X.append(fx.puff(t, T_SLIP, tuple(K_SLIPAT + V((0, 0.05, 0.25))), life=0.5, n=8, r=0.3, col=(190, 225, 230), seed=9))
    kb = V(kp['base']); tb = V(tp['base'])
    L.append(QE.contact_shadow(kb[0], kb[2], 0.34, 0.26)); L.append(QE.contact_shadow(tb[0], tb[2], 0.48, 0.36))
    L.append(QE.knight(kp)); c, R = shield_state(t); L.append(QEG.shield_full(c, R))
    L.append(BT.troll(tp))
    h_ = V(tp['_rwrist']) + 0.09 * V(tp['_rdir']); _, d = club_dir_target(t)
    L.append(A.troll_club(h_, frame_y(d, hint=yfwd(troll_track(t)[1]))))
    ms, mr = medal_draw(t); L.append(A.medallion(ms, mr))
    L += X
    if 0.5 < t < 0.85 or T_GLINT - 0.05 < t < T_GLINT + 0.35:                         # the medallion catches the sun
        t0 = 0.5 if t < 1 else T_GLINT - 0.05; L.append(fx.sparks(t, t0, tuple(ms + mr[:, 2] * 0.04), life=0.35, n=6, r=0.12, hot=(255, 252, 220), cool=(255, 220, 120), gravity=0.0, seed=11))
    return [l for l in L if l]
def medal_draw(t):
    ms, mr, holder = medal_state(t)
    if holder == 'kh':
        kp = knight_pose_cache(t); hp = V(kp['_rwrist']) + 0.06 * V(kp['_rdir'])
        ms = hp - mr @ (V(A.MEDAL_HANDOFF_GRIPS[1]) + V((0.03, -0.02, -0.03)))
    if holder == 'tl':
        tp = troll_pose_cache(t); ms = V(tp['_lwrist']) + 0.12 * V(tp['_ldir']) + V((0, 0.07, 0))
    return ms, mr
def club_tip(t):
    tp = troll_pose_cache(t); h_ = V(tp['_rwrist']) + 0.09 * V(tp['_rdir']); _, d = club_dir_target(t); return h_ + d * A.CLUB_GROUND_TIP[1]
def world(t, cam=None, fov=None): return world_layers(t), None
SKY_TOP = V((128, 172, 214)); SKY_LOW = V(E.SKY) * 1.04
def frame_low(t):
    pos, tgt, fov = cam_shot(t); cam = Camera.look(tuple(pos), tuple(tgt))
    lights = [E.SUN, ((8, 9, -3), (196, 219, 230), 2.5)]
    op, cb = portal_state(t)
    if not village(t):                                                              # the portal light: turquoise, red while locked
        col = hd.mix(TURQ, (255, 90, 70), cb); k = 0.5 * op + 0.6 * cb
        lights.append(((0.0, 1.6, 0.8), tuple(col), 1.2 * k + 0.05))
    else:
        lights.append(((0.0, 1.6, 0.8), TURQ, 0.6))
    R_ = Renderer(W, H, fog=E.SKY)
    img, vi, zb = zrender(R_, cam, world_layers(t), lights, fov=fov, fog_start=14, fog_end=60, ambient=0.66, return_z=True)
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
TX = dict(cov=('WHY DO FIGHTS', 'BLOCK FAST', 'TRAVEL?'), combat='IN COMBAT', sub='FAST TRAVEL LOCKED')
for _s in [*TX['cov'], TX['combat'], TX['sub']]: font.check(_s)
WHT = (246, 242, 230); RED = (232, 58, 52); TURQ_T = (120, 250, 236)
def cover(d, t):
    if not (0 <= t < tend('00') + 0.1): return
    y = 120
    for s, c, col in zip(TX['cov'], (10, 11, 12), (WHT, WHT, TURQ_T)):
        c = min(c, int(1000 / (len(s) * 6 - 1))); ctext(d, s, y, c, col, o=6); y += 8 * c + 24
def combat_hud(d, t):
    if not in_combat(t) or scene(t) in ('offer',): return
    a = t - (T_CLOSE[1] + 0.05); blink = a < 0.6 and int(a * 10) % 2 == 1
    if blink: return
    x0, y0 = 540, 200; s1 = 9; w = tw(TX['combat'], s1)
    d.rectangle([x0 - w // 2 - 26, y0 - 22, x0 + w // 2 + 26, y0 + 7 * s1 + 20 + 50], fill=(28, 14, 16))
    d.rectangle([x0 - w // 2 - 26, y0 - 22, x0 + w // 2 + 26, y0 - 16], fill=RED)
    ctext(d, TX['combat'], y0, s1, RED, o=4); ctext(d, TX['sub'], y0 + 7 * s1 + 14, 4, WHT, o=2)
def overlays(d, t):
    cover(d, t); combat_hud(d, t)
SUBS = look.WordPop(SCR, [x for x in LINES if x[0] != '00'], W, H, S, {'K': (244, 240, 58), 'T': (160, 236, 120)}, sub_y=0.70,
                    hil={'GATE', 'BOTH', 'LAST', 'SHIELD', 'SON', 'CLUB', 'OPENED', 'CAUGHT', 'RIDE', 'JUMP'}) if 'words' in SCR else None
CTA = cta.Achievement(t0=T_LIKE, lang='en', dur=F(1.5), y=330)
CTA.x = 1080 - CTA.card[0].size[0] - 36                                            # top right, away from the faces and the arch
def frame_final(t):
    if t >= DUR: t = t - DUR
    sc = scene(t); img, cf = frame_low(t); arr = post.upscale(img, S)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); overlays(d, t); arr = np.asarray(im).astype(np.float32)
    if T_HIT <= t < T_HIT + 0.4: arr = fx.shake(arr, t, T_HIT, 0.35, 18); arr = fx.flash(arr, t, T_HIT, 0.06, (255, 240, 220), 0.3)
    if sc == 'lock': arr = fx.zoom_punch(arr, t, T_HIT, 0.4, 0.08, 0.5, 0.45)
    if T_LAST <= t < T_LAST + 0.5: arr = fx.shake(arr, t, T_LAST, 0.45, 9)
    if T_CLUB <= t < T_CLUB + 0.25: arr = fx.shake(arr, t, T_CLUB, 0.2, 6)
    if T_PORT - 0.12 <= t < T_ARRIVE + 0.45:
        k = max(0.0, 1 - abs(t - T_PORT) / 0.22) if t < T_ARRIVE else max(0.0, 1 - (t - T_ARRIVE) / 0.45)
        arr = arr + (V((215, 255, 248), np.float32) - arr) * min(1.0, k * 1.05)
    if sc == 'arrive' and t < T_ARRIVE + 0.35: arr = fx.zoom_punch(arr, t, T_ARRIVE, 0.35, 0.07, 0.5, 0.5)
    if T_CATCH <= t < T_CATCH + 0.2: arr = fx.shake(arr, t, T_CATCH, 0.18, 6)
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = sorted(set([round(a + (cut_end(n_) - a) * f, 2) for n_, a in CUTS for f in (0.05, 0.4, 0.75, 0.97)]))
    elif TEST == 'loop': ts = [0.0, round(DUR - 1 / FPS, 3), round(DUR - 0.5, 3)]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)) for x in ts]
    if os.environ.get('SZ') == 'full':
        for x, im in zip(ts, ims): im.save(f'test_ft_{x:.2f}.png')
    ims = [im.resize((tw_, th), Image.LANCZOS) for im in ims]
    per_ = int(os.environ.get('PER', '8')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30))
    dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / SPEED:.1f}f {scene(x)}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_ft.png')); print('test written', DUR, round(DUR / SPEED, 2), SEQS); sys.exit()

_belt_untie(); rim_local()                                                           # precomputed before any QA monitor is installed
QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=nm, t0=a, t1=cut_end(nm), action=nm) for nm, a in CUTS],
          texts=lambda: [('hud', s, 10) for s in TX['cov']])
def hd_actors(t):
    """for tools/qa/body_qa.py"""
    return [('knight', knight_pose_cache(t)), ('troll', troll_pose_cache(t))]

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
    def knock(t0, f=420, v=0.2, seed=0):
        tt = s.T(0.12); r = np.random.default_rng(seed)
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 55) + 0.6 * np.sin(2 * np.pi * f * 2.7 * tt) * np.exp(-tt * 80)
        nn = r.normal(0, 1, len(tt)) * np.exp(-tt * 160) * 0.5; put(FX, (x + sfx.bandpass(nn, 1500, 6000)), t0, v)
    def clink(t0, v=0.03, seed=0, f=2600): knock(t0, f, v, seed)
    def scrape(t0, d=0.22, v=0.05, seed=0, lo=250, hi=1800):
        tt = s.T(d); r = np.random.default_rng(seed); put(FX, sfx.bandpass(r.normal(0, 1, len(tt)), lo, hi) * np.sin(np.pi * tt / d) ** 2, t0, v)
    def rumble(t0, d=1.2, v=0.12, seed=0):
        tt = s.T(d); r = np.random.default_rng(seed); put(FX, sfx.bandpass(r.normal(0, 1, len(tt)), 40, 300) * np.minimum(1, tt / 0.05) * np.exp(-tt * 2.5), t0, v)
    def splash(t0, v=0.08, seed=0):
        tt = s.T(0.8); r = np.random.default_rng(seed); put(FX, sfx.bandpass(r.normal(0, 1, len(tt)), 300, 5000) * np.minimum(1, tt / 0.01) * np.exp(-tt * 5), t0, v)
    # beds: river + wind on the bridge; fountain + birds in the village (smooth noise, no sample gates)
    vil = np.clip((t - T_ARRIVE) / 0.05, 0, 1)
    s6 = np.clip((t - T_OFFER[0] + 0.3) / 0.3, 0, 1) * np.clip((T_HAND - t) / 0.4, 0, 1)                                       # the wordless beat: river + cloth carry it
    BED += s.filt(s.rng.normal(0, 1, n), lo=90, hi=700) * 0.04 * (1 - 0.6 * vil) * (1 + 0.6 * s6)
    BED += s.filt(s.rng.normal(0, 1, n), lo=500, hi=2600) * 0.014 * (1 - 0.4 * vil) * (0.8 + 0.2 * np.sin(2 * np.pi * t / 3.3)) * (1 + 0.8 * s6)
    BED += s.filt(s.rng.normal(0, 1, n), lo=1200, hi=6000) * 0.016 * vil * (0.85 + 0.15 * np.sin(2 * np.pi * t * 1.7))       # fountain
    flap = s.filt(s.rng.normal(0, 1, n), lo=300, hi=1500) * (0.5 + 0.5 * np.sin(2 * np.pi * 3.9 / (2 * np.pi) * t * 6.0) ** 8)  # banner cloth
    BED += flap * 0.012 * (0.4 + 0.6 * s6)
    def pad(a, b, notes, v):
        tt = s.T(b - a); d_ = b - a; env = np.minimum(1, tt / 0.6) * np.minimum(1, (d_ - tt) / 0.6)
        put(MUS, sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * tt) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.3 * tt + m)) for m in notes) * env / len(notes), a, v)
    pad(T_HIT + 0.6, T_OFFER[0] + 0.2, (38, 45, 50), 0.12)                                         # low tension drone while locked
    pad(T_OFFER[0] - 0.2, T_HAND + 0.4, (50, 53, 57), 0.11)                                       # the wordless offer: a held, uncertain chord
    pad(T_HAND, T_PORT, (50, 54, 57, 62), 0.10)                                                    # warm: it is over
    pad(T_ARRIVE + 0.1, DUR + 0.3, (55, 59, 62, 66), 0.09)                                        # village
    for k_ in range(5):
        tb_ = T_ARRIVE + 0.8 + k_ * 1.9 + 0.4 * (k_ % 2)
        for j in range(3): tone(tb_ + j * 0.09, 93 + (j * 3 + k_) % 5, 0.07, 0.006, dec=30)
    # portal hum: shimmering while open, low red throb while locked
    op = np.array([portal_state(x)[0] for x in np.arange(0, DUR, 0.01)]); cb = np.array([portal_state(x)[1] for x in np.arange(0, DUR, 0.01)])
    opn = np.interp(t, np.arange(0, DUR, 0.01), op) * (1 - vil) + vil * 0.5; cbn = np.interp(t, np.arange(0, DUR, 0.01), cb)
    BED += (np.sin(2 * np.pi * 220 * t) * 0.5 + np.sin(2 * np.pi * 331 * t) * 0.3 + np.sin(2 * np.pi * 441 * t + np.sin(2 * np.pi * 5 * t))) * 0.006 * opn
    BED += (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 82.5 * t)) * 0.014 * cbn * (0.6 + 0.4 * np.sin(2 * np.pi * 1.6 * t) ** 2)
    BED *= 3.0                                                                                      # beds were ~25 dB under the voice: lift them (no dead air)
    # music: driving pulse on the chase -> sparse tension -> warm after the handoff
    def pulse(a, b, bpm=120, v=1.0, bass=(38, 38, 41, 38, 36, 36, 38, 43)):
        bt = 60 / bpm; x = a; k = 0
        while x < b:
            thud(x, 55, 0.08 * v, 0.25, buf=MUS)
            if k % 2 == 1: knock(x, 300, 0.012 * v, k)
            tone(x, bass[k % 8], bt * 0.9, 0.02 * v, dec=4, harm=(1.0, 0.5, 0.3), buf=MUS); x += bt; k += 1
    pulse(0.0, T_HIT - 0.05, bpm=128, v=1.0)
    pulse(T_HIT + 0.9, T_OFFER[0], bpm=80, v=0.55, bass=(38, 38, 37, 37, 36, 36, 37, 37))
    for k_, m in enumerate((62, 65, 69, 67, 65, 62, 64, 65, 69, 72, 69, 67)):                   # warm plucks from the handoff
        tone(T_HAND + 0.1 + k_ * 0.55, m, 0.6, 0.016, dec=3.5, buf=MUS, harm=(1.0, 0.35, 0.15))
    pulse(T_ARRIVE + 0.2, DUR + 0.5, bpm=100, v=0.45, bass=(50, 50, 53, 53, 55, 55, 53, 52))
    # chase: footsteps (knight: clink + step; troll: heavy thud)
    ph_prev = None; tt_ = 0.0
    for x in np.arange(0, T_HIT, 1 / 96):
        ph = knight_track(x)[2] * 4.6
        if ph_prev is not None and math.floor(ph / PI) != math.floor(ph_prev / PI): thud(x, 90, 0.05, 0.15); clink(x + 0.01, 0.018, int(x * 50))
        ph_prev = ph
    ph_prev = None
    for x in np.arange(0, T_WIND[0], 1 / 96):
        ph = troll_track(x)[2] * 3.1
        if ph_prev is not None and math.floor(ph / PI) != math.floor(ph_prev / PI): thud(x, 48, 0.14, 0.3)
        ph_prev = ph
    for t0, _, i in CHIPS: knock(t0, 520 + 80 * i, 0.08, 30 + i); splash(t0 + 0.78, 0.04, 40 + i)
    rumble(1.1, 0.9, 0.06, 1)
    put(FX, sfx.whoosh(0.4, 200, 1200, 3), T_WIND[1] - 0.1, 0.16)
    put(FX, sfx.impact(0.9, 95, 38, 2, 1.0), T_HIT, 0.5); knock(T_HIT, 300, 0.35, 50); scrape(T_HIT + 0.02, 0.5, 0.06, 51, 300, 3000)
    scrape(T_HIT + 0.05, T_KSTOP - T_HIT + 0.2, 0.1, 52, 200, 2200)                               # boots skid
    tt = s.T(0.6); put(FX, np.sin(2 * np.pi * (700 * np.exp(-tt * 4) + 80) * tt) * np.exp(-tt * 3), T_CLOSE[0], 0.07)   # the portal curls in
    put(FX, sfx.zap(0.5, 13), T_CLOSE[1] - 0.1, 0.05)
    rumble(T_LAST - 0.6, 0.7, 0.05, 3); crack_t = T_LAST
    knock(T_LAST, 240, 0.25, 60); rumble(T_LAST, 1.6, 0.16, 4); splash(T_LAST + 0.78, 0.14, 61)
    knock(T_FIRST, 200, 0.18, 62); rumble(T_FIRST, 1.4, 0.12, 5); splash(T_FIRST + 0.78, 0.12, 63)
    scrape(T_BACK[0] + 0.2, 0.18, 0.04, 64)
    put(FX, sfx.whoosh(0.35, 300, 1500, 6), T_RAISE[0], 0.08)
    put(FX, sfx.sparkle(0.6, 6, 7), T_GLINT, 0.05); put(FX, sfx.sparkle(0.5, 5, 8), 0.5, 0.04)
    put(FX, sfx.whoosh(0.3, 500, 1800, 9), T_SHIELD[0], 0.07); clink(T_SHIELD[1] - 0.05, 0.05, 70, 1900)
    scrape(T_UNTIE[1] - 0.3, 0.35, 0.03, 71, 600, 3000); clink(T_UNTIE[1], 0.05, 72, 3200); clink(T_UNTIE[2], 0.03, 73, 3600)
    thud(T_TBACK[0] + 0.3, 50, 0.1, 0.3)
    clink(T_HAND, 0.06, 74, 3000); clink(T_HAND + 0.07, 0.03, 75, 3800)
    knock(T_CLUB, 180, 0.3, 76); thud(T_CLUB, 60, 0.12)
    tt = s.T(0.9); put(FX, np.sin(2 * np.pi * (250 + 500 * tt / 0.9) * tt) * np.sin(np.pi * tt / 0.9) * 0.6, T_OPEN[0], 0.06)     # opening riser
    put(FX, sfx.sparkle(1.0, 10, 9), T_OPEN[0] + 0.1, 0.06)
    for x in (T_GO[0] + 0.1, T_GO[0] + 0.4): thud(x, 90, 0.06, 0.15); clink(x, 0.02, int(x * 10))
    for x in (T_TGO[0] + 0.15, T_TGO[0] + 0.55): thud(x, 48, 0.12, 0.3)
    put(FX, sfx.riser(0.8, 12), T_PORT - 0.8, 0.08); put(FX, sfx.magic(1.4, 10), T_PORT - 0.1, 0.1); put(FX, sfx.boom(1.5, 3), T_ARRIVE, 0.12)
    for x in np.arange(T_WOB[0] + 0.1, T_WOB[1], 0.32): scrape(x, 0.15, 0.03, int(x * 33)); clink(x + 0.05, 0.015, int(x * 31))
    # village walk + slip + catch
    for x in np.arange(T_WALK[0] + 0.1, T_SLIP, 0.42): thud(x, 90, 0.05, 0.15); clink(x, 0.015, int(x * 7))
    scrape(T_SLIP, 0.35, 0.1, 80, 900, 5000); put(FX, sfx.whoosh(0.3, 400, 1600, 14), T_SLIP + 0.05, 0.08)
    knock(T_CATCH, 1400, 0.12, 81); clink(T_CATCH + 0.02, 0.06, 82, 2800)
    for x in np.arange(T_HOME[0] + 0.2, DUR, 0.5): thud(x, 90, 0.045, 0.15); clink(x, 0.012, int(x * 13))
    for x in np.arange(T_HOME[0] + 0.5, DUR, 0.62): thud(x + 0.2, 48, 0.09, 0.3)
    put(FX, sfx.whoosh(0.4, 200, 900, 15), T_SHOULDER[0], 0.06); thud(T_SHOULDER[1], 70, 0.05)
    if CTA.on: put(FX, cta.chime(sr), CTA.t0, 1.0)
    # voice
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        f_ = os.path.join(TTS_DIR, 'ft', f'{k_}.wav')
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
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'fast_travel.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'ft')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
