"""WHY DO RPG GUARDS GO BLIND WHEN YOU CROUCH? (stealth_crouch_18s, 21 Dec 2026, Enes's Mon/Tue/Wed A/B/C brief, Tuesday).
TEST VARIABLE: ultra-tight ~18 s runtime, the punchline lands on the cut (zero summary). Baseline kept: the clone narrator + the spoken
"Why do..." opening. Set: scenes/snowy_courtyard (ice-blue snow, ONE warm wall torch). Cast: the series knight (crouching, shiny),
assets/castle_guard (eyes visible, steel armour -> polka-dot boxers). Props: assets/iron_pot (+ yellow sound rings), a small bow + arrow.
Visual joke without sound: he crouches under the only torch, glowing, 3 ft from a guard who stares right at him and sees nothing; the
guard steps ON his boot, takes an arrow to the forehead, blames the wind, and walks off in his underwear.
Baits (CLAUDE.md s.9): "ninety decibels" vs NOISE: 98 dB; the GUARD HANDBOOK poster (RULE 1: IF THEY CROUCH, THEY DO NOT EXIST.);
the blue PS1 choice box; the jab at stealth players who crouch-walk past everything.
    python examples/stealth_crouch_18s.py timings | TEST=0,3.2,12 python examples/stealth_crouch_18s.py | PART=qa python examples/stealth_crouch_18s.py
    bash tools/short_final_runner.sh stealth_crouch_18s scr"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
from dns_common import ps1_panel
import scenes.snowy_courtyard as SC
from assets.iron_pot import iron_pot, sound_rings
from assets.castle_guard import castle_guard, armor_bundle, arrow_q, forehead_pt, GUARD_ARMOR
from nightkit import sfx, fx as FX

SLUG = 'stealth_crouch_18s'; TITLE = 'Why do RPG guards go blind when you crouch?'
BEATS = [('01_hook', 0.05, 3.3, 'frame 0: crouches under the blazing wall torch, [HIDDEN] eye icon; the guard 3 ft away squints right at him', ''),
         ('02_pot', 3.4, 7.8, 'punch-in: crab-walks left, kicks the iron pot: CLANG-CLATTER + yellow sound rings; HUD NOISE: 98 dB / STATUS: [HIDDEN]', ''),
         ('03_boot', 7.9, 12.4, 'guard ?, marches up, steps ON his boot, looks left/right, shrugs; GUARD HANDBOOK poster readable', ''),
         ('04_loop', 12.5, 18.4, 'bow: THUNK arrow in the forehead; guard turns to camera, MUST HAVE BEEN THE WIND.; walks off; YOINK armour -> polka-dot boxers (cut)', '')]
ANCHORS = {'02_pot': 5.1, '03_boot': 9.7, '04_loop': 13.6}
VOICE, DUR = place_voice_tight(SLUG, ANCHORS, gap=0.3, lead=0.08, last_gap=0.35, measure=True)
N = int(round(DUR * FPS))
BEATS = voice_beats(BEATS, VOICE, SLUG)
VS_ = {p[0]: (p[3], p[4]) for p in VOICE} if VOICE else {b[0]: (b[1], b[2]) for b in BEATS}
_WP = os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_words.json')
_WORDS = json.load(open(_WP, encoding='utf-8')) if VOICE and os.path.exists(_WP) else {}
_CLIP0 = {p[0]: p[1] for p in VOICE} if VOICE else {}
def word_t(lid, word, default, nth=0, end=False):
    k = 0
    for a, b, w in _WORDS.get(lid, {}).get('words', []):
        if w.lower().strip('.,:;!?-\'"').startswith(word):
            if k == nth: return _CLIP0[lid] + (b if end else a)
            k += 1
    return default
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone from Kokoro am_michael (tools/tts/shv.py scv, seed 3000 pass, speed 1.15)'))
S_ = {k: v[0] for k, v in VS_.items()}; E_ = {k: v[1] for k, v in VS_.items()}

# ======================= beats =======================
T_CROUCH = (0.0, 0.22)
HOOK_T1 = min(3.4, E_['01_hook'] - 0.6)
ICON = (0.08, E_['01_hook'] + 0.1)
T_CRAB = (S_['02_pot'] - 0.1, S_['02_pot'] + 0.9)
T_KICK = word_t('02_pot', 'kicked', S_['02_pot'] + 1.9) + 0.05
T_CLANGS = [T_KICK + 0.05, T_KICK + 0.42, T_KICK + 0.75, T_KICK + 1.0]
HUD2 = (max(S_['02_pot'] + 0.35, HOOK_T1 + 0.85), E_['02_pot'] + 0.15)
T_Q = S_['03_boot'] - 0.35                                      # guard gets the "?"
T_MARCH = (S_['03_boot'] - 0.1, word_t('03_boot', 'boot', S_['03_boot'] + 1.0) - 0.05)
T_STEP = word_t('03_boot', 'boot', S_['03_boot'] + 1.0)
T_LOOK = (T_STEP + 0.25, word_t('03_boot', 'shrugs', S_['03_boot'] + 1.6) - 0.1)
T_SHRUG = word_t('03_boot', 'shrugs', S_['03_boot'] + 1.6) - 0.05
T_AIR = word_t('03_boot', 'checks', S_['03_boot'] + 2.3)
T_BOW = S_['04_loop'] - 0.3
T_FIRE = word_t('04_loop', 'shoot', S_['04_loop'] + 0.2) + 0.1
T_THUNK = T_FIRE + 0.14
T_TURN = (T_THUNK + 0.8, T_THUNK + 1.05)
T_BLINK = T_TURN[1] + 0.12
BUBBLE = (word_t('04_loop', 'blames', S_['04_loop'] + 1.4) - 0.15, word_t('04_loop', 'wind', S_['04_loop'] + 2.0, end=True) + 0.15)
T_AWAY = word_t('04_loop', 'lets', S_['04_loop'] + 2.6) - 0.25
T_YOINK = word_t('04_loop', 'steal', S_['04_loop'] + 3.0) + 0.05
Q_T0 = max(BUBBLE[1] + 0.8, DUR - 2.2)
POPUPS = [('hook text', 0.0, HOOK_T1), ('noise HUD', *HUD2), ('wind bubble', *BUBBLE), ('closing question', Q_T0, DUR)]

# ======================= the knight (crouching the whole time) =======================
A_ = body.arm
K0 = np.array([-0.35, 0.0, 2.42]); K1 = np.array([-0.8, 0.0, 2.42]); K_YAW = PI - 0.3
kk = KS['h'] / 1.78; CROUCH_D = 0.52 * kk
CROUCH = dict(crouch=CROUCH_D, lean=0.42, rf=(0.13, 0.075, 0.2), lf=(-0.13, 0.075, -0.22), rkpole=(0.2, 0.0, 1.0), lkpole=(-0.2, 0.0, 1.0),
              **body.both(A_(0.2, -0.22, 0.3, palm=(-1, 0, 0.2), fingers='relaxed')), head=(0.0, -0.35, 0.0), face=('determined', dict(eyesR=0.8, eyesL=0.8)),
              osc=[('lean', None, 0.015, 0.5)])
STAND0 = dict(**body.both(A_(0.25, -0.44, 0.06)), head=(0.0, 0.0, 0.0), face=('determined', {}))
SMUG = dict(CROUCH, head=(-0.5, -0.25, 0.0), face=('proud', {}))                     # glances at the lens, smug
KICKP = dict(CROUCH, rf=(0.16, 0.25, 0.42), lean=0.32, face=('determined', {}))
BOWP = dict(CROUCH, l=body.mirror(A_(0.18, 0.12, 0.5, palm=(-1, 0, 0), pole=(1, -0.5, -0.4), fingers='grip')), r=A_(0.05, 0.1, 0.12, palm=(-1, 0, 0), pole=(1, -0.6, -0.5), fingers='pinch'),
            lean=0.22, head=(0.05, -0.2, 0.0), face=('determined', dict(eyesR=0.5, eyesL=1.0)))
BOWREL = dict(BOWP, r=A_(0.08, 0.14, 0.02, palm=(-1, 0, 0), pole=(1, -0.6, -0.5), fingers='open'))
GRAB = dict(CROUCH, **body.both(A_(0.12, 0.25, 0.48, palm=(0, 0, 1), pole=(1, -0.5, -0.3), fingers='grip')), lean=0.3, head=(0.0, -0.3, 0.0), face=('laughing', {}))
HUG = dict(CROUCH, **body.both(A_(0.12, -0.05, 0.3, palm=(-1, 0.3, 0.2), pole=(1, -0.6, -0.3), fingers='grip')), lean=0.25, head=(-0.4, -0.25, 0.0), face=('proud', {}))
KPERF = body.Performer(KS, [(-5.0, STAND0), (T_CROUCH[0], CROUCH, dict(blend=0.2)), (E_['01_hook'] - 1.2, SMUG, dict(blend=0.35)), (E_['01_hook'] + 0.1, CROUCH, dict(blend=0.3)),
                            (T_KICK - 0.18, KICKP, dict(blend=0.12)), (T_KICK + 0.15, CROUCH, dict(blend=0.25)), (T_LOOK[0], SMUG, dict(blend=0.4)), (T_AIR, CROUCH, dict(blend=0.35)),
                            (T_BOW, BOWP, dict(blend=0.3)), (T_FIRE, BOWREL, dict(blend=0.06)), (T_TURN[0], CROUCH, dict(blend=0.35)), (T_YOINK - 0.2, GRAB, dict(blend=0.15)),
                            (T_YOINK + 0.15, HUG, dict(blend=0.25))], seed=71)
def kloco(t):
    if t < T_CRAB[0]: return K0, None, 0.0
    u = seg01(t, *T_CRAB); p = K0 + (K1 - K0) * sm(u)
    return p, (u * 0.43 * PI / (2 * 0.12) if 0 < u < 1 else None), (1.0 if 0 < u < 1 else 0.0)
def kstate(t):
    base, ph, ww = kloco(t)
    P = KPERF.at(t, walk=ph, stride=0.12, walk_w=ww) if ph is not None else KPERF.at(t)
    if t < T_CROUCH[1]: P['crouch'] = CROUCH_D * sm(seg01(t, *T_CROUCH)) + 0.04
    P['base'] = tuple(base); P['cape_t'] = t
    P['yaw'] = angl(K_YAW, ang_to(base, G1) - 0.2, sm(seg01(t, T_BOW - 0.2, T_BOW + 0.2)) * (1 - sm(seg01(t, T_TURN[0], T_TURN[0] + 0.3)) * 0.0))
    if T_STEP <= t < T_LOOK[1] + 0.6: P['rf'] = (0.13, 0.075 - 0.02 * win(t, T_STEP, T_LOOK[1] + 0.6, 0.08), 0.2)      # the squished boot
    return P
def bow_q(P, t):
    """a small recurve bow in the left hand + the drawn arrow (until it flies)"""
    g = grip_pt(P, 'l', 0.04, 0.0); fwd = nz(hd.Ry(P['yaw']) @ np.array([0, 0.08, 1.0])); up = np.array([0, 1.0, 0]); Q = []
    pts = [g + up * 0.32 * math.sin(a) + fwd * 0.07 * math.cos(a) * (1 if abs(a) < 1.2 else 0.6) for a in np.linspace(-1.5, 1.5, 7)]
    for a, b in zip(pts, pts[1:]): Q += hd.limb(tuple(a), tuple(b), 0.014, 0.014, (120, 80, 46), n=4, m=1)
    nock = grip_pt(P, 'r', 0.03, 0.0) if t < T_FIRE else g - fwd * 0.02
    for e in (pts[0], pts[-1]): Q += hd.limb(tuple(e), tuple(nock), 0.004, 0.004, (230, 230, 220), n=3, m=1)
    if t < T_FIRE: Q += arrow_q(g + fwd * 0.32, -fwd * 0.0 + fwd * -1.0, 0.55)
    return tag(Q, 'wood'), g, fwd

# ======================= the guard =======================
G0 = np.array([0.5, 0.0, 2.25]); G1 = np.array([-0.2, 0.0, 2.2]); G_YAW = -PI / 2 - 0.25; G_END = np.array([1.05, 0.0, 1.75])
LEANIN = dict(**body.both(A_(0.22, -0.4, 0.12)), lean=0.38, head=(0.0, 0.25, 0.12), face=('deadpan', dict(eyesR=0.25, eyesL=0.25, browR=0.6, browL=0.6)),
              osc=[('head', 2, 0.08, 0.6)])
SQUINT = dict(LEANIN, head=(0.15, 0.3, -0.1), face=('deadpan', dict(eyesR=0.15, eyesL=0.3, browR=0.8, browL=0.5)))
UPRIGHT = dict(**body.both(A_(0.25, -0.42, 0.06)), head=(0.0, 0.0, 0.0), face=('neutral', dict(eyesR=0.6, eyesL=0.6)))
HUH = dict(UPRIGHT, head=(0.0, -0.1, 0.15), face=('neutral', dict(eyesR=1.1, eyesL=1.1, browR=0.6, browL=-0.2)))
LOOKLR = dict(UPRIGHT, head=(0.6, 0.1, 0.0), osc=[('head', 0, 0.75, 0.75)], face=('neutral', dict(eyesR=1.0, eyesL=1.0)))
SHRUGG = dict(body.GESTURES['shrug'], face=('deadpan', dict(eyesR=0.5, eyesL=0.5)))
FROZEN = dict(**body.both(A_(0.25, -0.38, 0.1, fingers='spread')), head=(0.0, -0.05, 0.0), face=('neutral', dict(eyesR=1.3, eyesL=1.3)))
CAMLOOK = dict(**body.both(A_(0.25, -0.42, 0.08)), head=(0.0, 0.0, 0.0), face=('deadpan', dict(eyesR=0.55, eyesL=0.55)))
BLINK = dict(CAMLOOK, face=('deadpan', dict(eyesR=0.0, eyesL=0.0)))
GPERF = body.Performer(GUARD_ARMOR, [(-5.0, LEANIN), (1.6, SQUINT, dict(blend=0.5)), (E_['01_hook'] - 0.3, UPRIGHT, dict(blend=0.4)),
                                     (T_CLANGS[0] + 0.1, HUH, dict(blend=0.2)), (T_Q - 0.1, HUH, dict(blend=0.2)), (T_LOOK[0], LOOKLR, dict(blend=0.25)),
                                     (T_SHRUG, SHRUGG, dict(blend=0.2)), (T_AIR + 0.2, LOOKLR, dict(blend=0.3)), (T_BOW, SQUINT, dict(blend=0.3)),
                                     (T_THUNK, FROZEN, dict(blend=0.05)), (T_TURN[0], CAMLOOK, dict(blend=0.2)), (T_BLINK, BLINK, dict(blend=0.05)),
                                     (T_BLINK + 0.12, CAMLOOK, dict(blend=0.05)), (T_AWAY, UPRIGHT, dict(blend=0.25))], seed=72)
def gloco(t):
    """(base, yaw, walk phase or None, weight)"""
    if t < T_MARCH[0]: return G0, G_YAW, None, 0.0
    if t < T_MARCH[1] + 0.05:
        u = seg01(t, *T_MARCH); return G0 + (G1 - G0) * sm(u), G_YAW, float(np.linalg.norm(G1 - G0)) * u * PI / (2 * 0.3), 1.0
    if t < T_TURN[0]: return G1, G_YAW, None, 0.0
    if t < T_AWAY: return G1, angl(G_YAW, PI, sm(seg01(t, *T_TURN))), None, 0.0
    yaw = angl(PI, ang_to(G1, G_END), sm(seg01(t, T_AWAY, T_AWAY + 0.3))); u = seg01(t, T_AWAY + 0.15, T_AWAY + 0.15 + float(np.linalg.norm(G_END - G1)) / 0.75)
    return G1 + (G_END - G1) * u, yaw, float(np.linalg.norm(G_END - G1)) * u * PI / (2 * 0.3), (1.0 if u > 0 else 0.0)
def gstate(t):
    base, yaw, ph, ww = gloco(t)
    P = GPERF.at(t, walk=ph, stride=0.3, walk_w=ww) if ph is not None else GPERF.at(t)
    P['base'] = tuple(base); P['yaw'] = yaw
    if T_STEP - 0.05 <= t < T_LOOK[1] + 0.6:                                         # right boot planted ON the knight's boot
        P['rf'] = (0.11, 0.075 + 0.11 * win(t, T_STEP - 0.05, T_LOOK[1] + 0.6, 0.1), 0.18)
    return P
def guard_faces(t):
    P = gstate(t); wob = 0.25 * math.sin((t - T_THUNK) * 26) * math.exp(-(t - T_THUNK) * 2.2) if t >= T_THUNK else 0.0
    Q = castle_guard(P, armor=t < T_YOINK, spear=None, arrow=wob if t >= T_THUNK else None)
    return Q, P

# ======================= camera =======================
SH1 = shot((0.1, 1.05, 0.4), (0.05, 1.15, 2.6), 58, 0.012, 0.03)                  # 01: both side by side, the torch above
SH2 = shot((-0.85, 0.8, 0.45), (-1.0, 0.7, 2.3), 58, 0.01, 0.02)                    # 02: punch-in on the knight + the pot
SH3 = shot((0.2, 1.1, 0.25), (0.25, 1.3, 2.9), 58, 0.008, 0.02)                    # 03: guard marches; GUARD HANDBOOK readable
SH4 = shot((-0.1, 0.85, 0.35), (0.05, 1.35, 2.6), 60, 0.008, 0.02)                   # 04: arrow, wind, yoink (top third = wall + sky)
SH5 = shot((0.05, 0.95, -0.35), (0.4, 1.3, 2.3), 60, 0.006, 0.02)                     # 04b: the guard walks off in boxers, the knight hugs the armour
CAM = CamPath([(0, 0, SH1), (S_['02_pot'] - 0.2, S_['02_pot'] + 0.25, SH2), (T_Q - 0.25, T_Q + 0.35, SH3), (T_BOW - 0.3, T_BOW + 0.3, SH4), (T_AWAY, T_YOINK + 0.4, SH5)])
def cam_at(t):
    sh = CAM(t)
    for t0, amp in [(T_KICK + 0.05, 0.03), (T_THUNK, 0.035), (T_YOINK, 0.03)]:
        if t0 <= t < t0 + 0.3:
            k = 1 - seg01(t, t0, t0 + 0.3); c = np.array(sh['cam']) + np.array([amp * math.sin(t * 83), amp * math.cos(t * 71), 0]) * k; sh = dict(sh, cam=tuple(c))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=SC.FOG)
POT0 = np.array([-1.2, 0.0, 2.35]); POT1 = np.array([-1.95, 0.0, 1.55])
def pot_q(t):
    if t < T_KICK: return iron_pot(POT0, np.eye(3), 1.0), POT0
    u = seg01(t, T_KICK, T_CLANGS[-1] + 0.3); p = POT0 + (POT1 - POT0) * (1 - (1 - u) ** 2)
    p = p + np.array([0, 0.28 * abs(math.sin(PI * min(1.0, u) * 3.0)) * (1 - u), 0]); ang = 6.5 * (1 - (1 - u) ** 2)
    R = hd.Ry(0.4) @ hd.Rz(ang) if u < 1 else hd.Rz(PI / 2) @ hd.Rx(0.2)
    c = p + (np.array([0, 0.27, 0]) if u >= 1 else np.zeros(3))
    return iron_pot(c, R, 1.0), p
def render3d(t, cam=None):
    sh = cam or cam_at(t); KP = kstate(t); KQ = knight_q(KP); GQ, GP = guard_faces(t); X = {}
    PQ, pp = pot_q(t); X['pot'] = pp
    layers = [SC.static(), SC.dynamic(t), KQ, GQ, PQ]; L = SC.lights(t) + [((sh['cam'][0], sh['cam'][1] + 0.6, sh['cam'][2]), (170, 190, 240), 0.5)]
    if T_BOW - 0.1 <= t < T_TURN[0]:
        BQ, g, fwd = bow_q(KP, t); layers.append(BQ)
        if T_FIRE <= t < T_THUNK:                                                       # the arrow in flight + a streak
            tip, _ = forehead_pt(GP); u = seg01(t, T_FIRE, T_THUNK); a = g + fwd * 0.3 + (tip - (g + fwd * 0.3)) * u; d = nz(tip - g)
            layers.append(arrow_q(a, -d, 0.55)); layers.append(FX.rod(a - d * 0.1, a - d * 0.7, 0.02, (255, 250, 200)))
    if T_YOINK - 0.05 <= t:                                                              # the armour: torn off in one tug, hugged
        u = seg01(t, T_YOINK - 0.05, T_YOINK + 0.25); gp = (grip_pt(KP, 'r', 0.06, 0.0) + grip_pt(KP, 'l', 0.06, 0.0)) / 2
        src = np.asarray(GP['_chest'], float); c = src + (gp - src) * sm(u) + np.array([0, 0.2 * math.sin(PI * u), 0])
        layers.append(armor_bundle(c, hd.Ry(KP['yaw'] + 0.4) @ hd.Rz(0.6 * (1 - u)), 0.8))
        if t < T_YOINK + 0.4: layers.append(FX.puff(t, T_YOINK, src, life=0.4, n=12, r=0.45, col=(236, 240, 250), seed=12))
    for k, tc in enumerate(T_CLANGS):
        layers.append(sound_rings(t, tc, pp + np.array([0, 0.3, 0]), sh['cam'], life=0.45, n_rings=3, r0=0.12, r1=0.7 + 0.1 * (k == 0)))
    if T_THUNK <= t < T_THUNK + 0.35:
        tip, _ = forehead_pt(GP); layers.append(FX.sparks(t, T_THUNK, tip, life=0.3, n=10, r=0.3, seed=21, hot=(255, 255, 230), cool=(255, 210, 120)))
    fr = Frame3D(RND, sh, layers, L, fog=SC.FOG_RANGE, ambient=SC.AMBIENT)
    fr.KP, fr.GP, fr.X = KP, GP, X
    return fr

# ======================= 2D (+ billboards in the world) =======================
def _icon_tex(kind):
    im = Image.new('RGBA', (120, 64), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if kind == 'hidden':                                                                 # a closed eye with a slash: [HIDDEN]
        d.rounded_rectangle([2, 2, 117, 61], 10, fill=(10, 16, 40, 235), outline=(120, 240, 255, 255), width=3)
        d.ellipse([30, 16, 90, 48], outline=(120, 240, 255, 255), width=4); d.line([(30, 32), (90, 32)], fill=(120, 240, 255, 255), width=4)
        d.line([(28, 52), (92, 12)], fill=(255, 90, 80, 255), width=5)
    else:                                                                                # a big yellow ?
        font.text(d, '?', 42, 2, (30, 20, 0, 255), 9, None); font.text(d, '?', 38, -2, (255, 226, 60, 255), 9, None)
    return im
ICON_HID = _icon_tex('hidden'); ICON_Q = _icon_tex('q')
def billboards(fr, t, arr):
    cam = np.asarray(fr.sh['cam'], float)
    if ICON[0] <= t < ICON[1]:
        c = head_c(fr.KP, 0.42); n = nz(cam - c); s = min(1.0, (t - ICON[0]) / 0.12)
        arr = decal(arr, fr, quad_corners(c, n, (0, 1.0, 0), 0.36 * s, 0.19 * s), ICON_HID, light=False, occl=False)
    if T_Q <= t < T_LOOK[1] + 0.3:
        c = head_c(fr.GP, 0.48) + np.array([0, 0.05 * math.sin(t * 6), 0]); n = nz(cam - c); s = min(1.0, (t - T_Q) / 0.12)
        arr = decal(arr, fr, quad_corners(c, n, (0, 1.0, 0), 0.4 * s, 0.22 * s), ICON_Q, light=False, occl=False)
    return arr
HOOK = BigText([[('STANDING: SPOTTED.', (255, 80, 70))], [('CROUCHING: INVISIBLE.', (110, 240, 255))]], 0.0, HOOK_T1, 0.12, sc=7, pop=False, gap=14)
QUESTION = ChoiceStack('ARROW IN FOREHEAD:', ['MUST BE THE WIND', 'TURN AROUND'], Q_T0, 1e9, y0=0.10, y1=0.23, sc_title=5, sc_opt=6)
SUBS = voice_subs(SLUG, VOICE, hil=('blind', 'knees?', 'glowing', 'torch', 'iron', 'pot', 'ninety', 'decibels.', 'steps', 'boot,', 'shrugs', 'empty', 'forehead,',
                                    'wind,', 'steal', 'armor', 'seriously,'),
                  line_y={'01_hook': 0.78, '02_pot': 0.78, '03_boot': 0.78, '04_loop': 0.78})
def hud2(cv, t):
    if not (HUD2[0] <= t < HUD2[1]): return
    a = sm(seg01(t, HUD2[0], HUD2[0] + 0.12)) * (1 - sm(seg01(t, HUD2[1] - 0.1, HUD2[1])))
    if a < 0.05: return
    x0, y0 = int(CW * 0.05), int(CH * 0.07); w, h = 196, 62
    ps1_panel(cv.d, x0, y0, x0 + w, y0 + h)
    on = t >= T_CLANGS[0]; db = 98 if on else 12
    cv.ot(f'NOISE: {db} dB', x0 + 12, y0 + 10, (255, 90, 70) if on and int(t * 6) % 2 == 0 else (255, 200, 90), 2, o=1)
    cv.ot('STATUS: [HIDDEN]', x0 + 12, y0 + 34, (110, 240, 255), 2, o=1)
    cv.used = True; cv.boxes.append(('noise HUD', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
def bubble(cv, t, fr):
    if not (BUBBLE[0] <= t < BUBBLE[1]): return
    pr = fr.proj(head_c(fr.GP) + np.array([0.0, 0.1, 0.0]))
    if pr is None: return
    a = min(1.0, (t - BUBBLE[0]) / 0.1)
    rows = ['MUST HAVE BEEN', 'THE WIND.']; w = max(font.width(s, 2) for s in rows) + 22; h = 2 * 14 + 6 + 18
    hx, hy = pr[0] * CW / W, pr[1] * CH / H; x0 = int(min(CW * 0.95 - w, hx + 40)); y0 = int(max(CH * 0.17, hy - h - 75))
    d = cv.d; d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 8, fill=(250, 250, 246, int(255 * a)), outline=(0, 0, 0, 255), width=2)
    d.polygon([(x0 + 10, y0 + h - 2), (x0 + 26, y0 + h - 2), (int(hx + 18), int(hy - 8))], fill=(250, 250, 246, 255), outline=(0, 0, 0, 255))
    d.line([(x0 + 11, y0 + h - 2), (x0 + 25, y0 + h - 2)], fill=(250, 250, 246, 255), width=3)
    y = y0 + 10
    for s in rows: font.text(d, s, x0 + (w - font.width(s, 2)) // 2, y, (20, 20, 30, 255), 2, None); y += 20
    cv.used = True; cv.boxes.append(('wind bubble', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
def ui(t, fr):
    cv = Canvas(); hud2(cv, t); bubble(cv, t, fr); return cv
def flash(arr, t):
    for t0, dur, col, k in ((0.0, 0.05, (200, 240, 255), 0.18), (T_KICK + 0.05, 0.06, (255, 240, 150), 0.3), (T_THUNK, 0.07, (255, 255, 255), 0.45),
                            (T_YOINK, 0.06, (255, 255, 255), 0.35)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if T_THUNK <= t < T_THUNK + 0.25: arr = FX.zoom_punch(arr, t, T_THUNK, 0.25, 0.05, cx=0.6, cy=0.45)
    if T_YOINK <= t < T_YOINK + 0.3: arr = FX.speed_lines(arr, t, 0.8 * (1 - seg01(t, T_YOINK, T_YOINK + 0.3)), cx=0.45, cy=0.55, col=(255, 255, 255))
    return arr
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    arr = billboards(fr, t, arr); arr = flash(arr, t); arr = ui(t, fr).apply(arr); arr = HOOK.apply(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def DECALS_(fr, t): return [kit_decal(d) for d in SC.DECALS]
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    return billboards(fr, t, arr)
def thumbnail(out):
    """spoiler-free: the glowing knight crouched under the torch, the guard leaning in 3 ft away (no arrow, no boxers)"""
    cam = shot((0.15, 1.1, 0.75), (0.05, 1.2, 2.6), 56)
    return make_thumb(sys.modules[__name__], 1.8, [[('HE CANT', (255, 255, 255))], [('SEE ME?!', (255, 226, 70))]], out, sc=12, y=0.22, cam=cam)
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if HOOK.on(t): boxes.append(('hook text', HOOK.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    heads = [('knight', head_c(fr.KP), 0.2), ('guard', head_c(fr.GP), 0.2)]
    near = [('knight', knight_q(dict(fr.KP)))]
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.4)
def JUMP_ACTORS():
    def kn(t): P = kstate(t); knight_q(P); return P
    return {'knight': kn}
JUMP_ALLOW = [(0.0, 0.3), (T_YOINK - 0.1, T_YOINK + 0.3)]

# ======================= audio =======================
def build_sting(path):
    """0.0 s: a crunchy snow crouch + the stealth chime (hard, not ducked)"""
    m = Mix(0.5, (), seed=11)
    m.crunch(0.0, 0.45, 901, k=10); m.thud(0.0, 90, 0.18, 0.15, 902)
    for k, mi in enumerate((76, 83, 88)): m.tone(0.02 + k * 0.05, mi, 0.25, 0.05, 'sin', dec=8, buf='ui')
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def build_audio(path):
    m = Mix(DUR, (), seed=7); rng = np.random.default_rng(5); n = m.n
    wind = m.lowpass_long(rng.normal(0, 1, n), 150, 900); env = 0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * m.t) * np.sin(2 * np.pi * 0.05 * m.t + 2)
    m.bed += wind / (np.std(wind) + 1e-9) * 0.018 * env                                            # snowy night wind (smooth band-pass, no raw noise)
    for k in range(int(DUR * 5)):                                                                   # torch crackle: tiny filtered ticks
        t0 = rng.uniform(0, DUR); d_ = 0.02; s_ = m.T(d_); m.put('bed', m.bp(m.noise(d_, 500 + k), 900, 3500) * np.exp(-s_ * 200), t0, 0.012)
    # 01: crouch (sting) - guard "hmm" squint
    s_ = m.T(0.5); hm = np.sin(2 * np.pi * 115 * s_) + 0.4 * np.sin(2 * np.pi * 230 * s_); m.put('fx', m.bp(hm, 90, 700) * np.sin(PI * s_ / 0.5) ** 2, 1.9, 0.02)
    # 02: crab-walk scuffs, the pot: CLANG-CLANG-CLATTER
    for k in range(3): m.crunch(T_CRAB[0] + 0.2 + k * 0.28, 0.12, 40 + k, k=6)
    m.thud(T_KICK, 120, 0.12, 0.1, 50)
    for k, tc in enumerate(T_CLANGS): m.clank(tc, 0.42 - 0.07 * k, 60 + k, 1.0 - 0.06 * k); m.thud(tc, 150, 0.06, 0.08, 64 + k)
    for k in range(6): m.clink(T_CLANGS[-1] + 0.12 + k * 0.07, 0.03 * (1 - k / 6), 70 + k, 1800 + 200 * k)       # rattling to a stop
    for k in range(3): m.tone(T_CLANGS[0] + 0.05 + k * 0.12, 79 + 3 * k, 0.1, 0.015, 'sq', duty=0.5, dec=18, buf='ui')   # ring blips
    # 03: ?, marching snow steps, squish/clank on the boot, baffled grunt
    m.tone(T_Q, 86, 0.12, 0.04, 'sq', duty=0.25, dec=12, buf='ui'); m.tone(T_Q + 0.1, 81, 0.18, 0.04, 'sq', duty=0.25, dec=10, buf='ui')
    tt = T_MARCH[0]
    while tt < T_MARCH[1]: m.crunch(tt, 0.2, int(tt * 100), k=7); m.thud(tt, 80, 0.08, 0.12, int(tt * 77)); tt += 0.3
    m.clank(T_STEP, 0.2, 80, 1.3); s_ = m.T(0.25); m.put('fx', m.bp(m.noise(0.25, 81), 200, 1200) * np.exp(-s_ * 14), T_STEP, 0.12)
    s_ = m.T(0.45); gr = np.sin(2 * np.pi * 105 * s_ * (1 - 0.2 * s_)); m.put('fx', m.bp(gr + 0.3 * np.sign(gr), 90, 900) * np.sin(PI * s_ / 0.45) ** 2, T_SHRUG + 0.05, 0.03)
    # 04: bow twang, THUNK, the wobble, YOINK, cursor blip
    tw = m.T(0.35); m.put('fx', np.sin(2 * np.pi * 180 * tw * (1 - 0.15 * tw)) * np.exp(-tw * 12), T_FIRE, 0.12); m.whoosh(T_FIRE, 0.15, 0.05, 90, 1000, 5000)
    m.thud(T_THUNK, 220, 0.35, 0.15, 91); m.put('fx', m.bp(m.noise(0.08, 92), 1500, 6000) * np.exp(-m.T(0.08) * 60), T_THUNK, 0.15)
    s_ = m.T(0.6); m.put('fx', np.sin(2 * np.pi * 330 * s_ + 6 * np.sin(2 * np.pi * 26 * s_)) * np.exp(-s_ * 5), T_THUNK + 0.05, 0.03)       # boing-wobble
    m.tone(T_BLINK, 96, 0.05, 0.03, 'sq', duty=0.25, dec=40, buf='ui')
    rip = m.T(0.35); m.put('fx', m.bp(m.noise(0.35, 95), 800, 6000) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 40 * rip))) * np.exp(-rip * 6), T_YOINK, 0.14)
    m.whoosh(T_YOINK, 0.3, 0.08, 96, 300, 3000); m.clank(T_YOINK + 0.15, 0.1, 97, 1.1)
    tt = T_AWAY + 0.15
    while tt < DUR: m.crunch(tt, 0.1, int(tt * 100), k=5); tt += 0.33
    m.menu_tick(Q_T0 + 0.1, 0.05)
    # sneaky pizzicato (staccato triangle plucks), stops for the THUNK
    BPM = 112; bt = 60 / BPM; line = [57, 60, 64, 60, 59, 62, 65, 62]; k = 0; tt = 0.25
    while tt < DUR:
        if not (T_THUNK - 0.05 < tt < T_THUNK + 0.8): m.tone(tt, line[k % 8], bt * 0.18, 0.02, 'tri', dec=22, buf='mus'); m.tone(tt, line[k % 8] - 12, bt * 0.2, 0.012, 'sq', duty=0.3, dec=20, buf='mus')
        k += 1; tt += bt / 2
    m.pad(0.0, DUR, [45, 52, 57], 0.008)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'scr', SLUG)
