"""YOU JUMPED ON PURPOSE (fall_damage_crisis, 21 Dec 2026, Enes's Mon/Tue/Wed A/B/C brief, Wednesday).
TEST VARIABLE: a direct ACCUSATION opener - no "Why do..." anywhere in the script. Baseline kept: the clone narrator, ~29 s,
pause-and-read board, micro-error, stacked choice box. Set: scenes/sunset_canyon_cliff (golden sunset + violet canyon, watchtower).
Cast: the series knight, Goblin Bob (backstage foreman, recurring). Prop: assets/cozy_campfire.
Visual joke without sound: he swan-dives off a 300 ft cliff on purpose, lands face-down on 1 HP, gives a thumbs-up; Bob tallies another
"JUST CHECKING"; he limps off, sees a tiny campfire, sticks his boot in: POOF, YOU DIED, respawns on the ledge... and leans over the drop again.
Baits (CLAUDE.md s.9): "two minutes" + "ninety-eight health" vs PLAYTIME: 00:01:47 and -99 HP; the CLIFF INCIDENT REPORT sign
(SURVIVORS: BARELY); the blue PS1 choice box; the jab at players who test fall damage first.
    python examples/fall_damage_crisis.py timings | TEST=0,3.2,12 python examples/fall_damage_crisis.py | PART=qa python examples/fall_damage_crisis.py
    bash tools/short_final_runner.sh fall_damage_crisis fdc"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
from dns_common import ps1_panel
import scenes.sunset_canyon_cliff as SCC
from assets.cozy_campfire import campfire, campfire_light, ash_puff
from assets.waterfall_props import eye_gleam
from nightkit import sfx, fx as FX
from final_boss import xform

SLUG = 'fall_damage_crisis'; TITLE = 'Why do RPG players jump off every cliff first?'
BEATS = [('01_hook', 0.05, 3.5, 'frame 0: arms-wide swan dive off the 300 ft ledge, camera follows down, CRUNCH at 2.2 s, -99 HP', ''),
         ('02_gravity', 3.6, 7.8, 'face-down in the crater, HP: 1 / 100 over his back, slow trembling thumbs-up', ''),
         ('03_board', 7.9, 13.4, 'Goblin Bob walks in by the CLIFF INCIDENT REPORT sign, shakes his head, one more tally mark', ''),
         ('04_checklist', 13.5, 19.0, 'wobbles upright (1 HP), blue NEW RPG CHECKLIST: FALL DAMAGE [X] / FIRE DAMAGE ??? / PLAYTIME 00:01:47', ''),
         ('05_campfire', 19.1, 25.2, 'limps 3 steps down the trail, freezes: a tiny campfire; zoom on his eyes locking on', ''),
         ('06_loop', 25.3, 30.1, 'boot into the flame: POOF, YOU DIED; respawn on the ledge, leans over the drop again (-> frame 0); choice box', '')]
ANCHORS = {'02_gravity': 3.8, '03_board': 9.1, '04_checklist': 14.0, '05_campfire': 19.8}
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
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone from Kokoro am_michael (tools/tts/shv.py fdv, seed 3000 pass + 06 seed 1, speed 1.28)'))
S_ = {k: v[0] for k, v in VS_.items()}; E_ = {k: v[1] for k, v in VS_.items()}

# ======================= beats =======================
T_LEAP = (0.0, 0.32); T_IMPACT = 2.2
HOOK_T1 = 3.4
T_THUMB = (S_['02_gravity'] + 0.3, word_t('02_gravity', 'gravity', S_['02_gravity'] + 3.5) - 0.2)
HPBAR = (T_IMPACT + 0.35, S_['04_checklist'] + 0.2)
T_BOB_IN = (S_['03_board'] - 0.6, S_['03_board'] + 1.3)
T_SHAKE = word_t('03_board', 'treasure', S_['03_board'] + 1.4) - 0.1
T_TALLY = word_t('03_board', 'verify', S_['03_board'] + 3.3) - 0.1
T_UP = (S_['04_checklist'] - 0.15, S_['04_checklist'] + 1.1)
CHECK = (word_t('04_checklist', 'tutorial', S_['04_checklist'] + 0.8), E_['04_checklist'] + 0.35)
T_TICK = CHECK[0] + 0.55
T_LIMP = (S_['05_campfire'] + 0.15, S_['05_campfire'] + 1.75)
T_NOD = word_t('05_campfire', 'nod', S_['05_campfire'] + 1.8)
T_LOCK = word_t('05_campfire', 'immediately', S_['05_campfire'] + 2.8) - 0.1
Q_T0 = DUR - 2.35
YOUDIED = (Q_T0 - 0.8 - 0.62, Q_T0 - 0.8)
T_POOF = YOUDIED[0] - 0.05
T_BOOT = (T_POOF - 0.75, T_POOF)
THINK = (T_LOCK + 0.55, min(T_LOCK + 1.5, YOUDIED[0] - 0.8))
T_RESPAWN = YOUDIED[1] + 0.02
POPUPS = [('hook text', 0.0, HOOK_T1), ('checklist', *CHECK), ('fire thought', *THINK), ('YOU DIED', *YOUDIED), ('closing question', Q_T0, DUR)]

# ======================= the knight =======================
A_ = body.arm
kk = KS['h'] / 1.78
STANDK = dict(**body.both(A_(0.25, -0.44, 0.06)), head=(0.0, 0.0, 0.0), face=('determined', {}))
PRE = dict(**body.both(A_(0.55, 0.12, -0.05, palm=(0, -1, 0), pole=(0, -1, -0.5), fingers='open')), crouch=0.12, lean=-0.25, head=(0.0, 0.1, 0.0),
           face=('laughing', {}))
SWAN = dict(**body.both(A_(0.62, 0.16, 0.05, palm=(0, -1, 0), pole=(0, -1, -0.5), fingers='open')), lean=0.0, head=(0.0, -0.45, 0.0), face=('laughing', {}),
            rf=(0.08, 0.075, -0.05), lf=(-0.08, 0.075, -0.05))
SPLAT = dict(**body.both(A_(0.55, 0.12, 0.1, palm=(0, -1, 0), pole=(0, -1, -0.5), fingers='spread')), head=(0.0, -0.6, 0.0), face=('shocked', {}),
             rf=(0.16, 0.075, 0.02), lf=(-0.16, 0.075, 0.02))
THUMB = dict(SPLAT, r=A_(0.22, -0.05, -0.5, palm=(-1, 0, 0), pole=(1, 0.5, 0.0), fingers='thumbs_up'), osc=[('rhc', 1, 0.012, 9.0)])
WOBBLE = dict(**body.both(A_(0.3, -0.36, 0.1, fingers='spread')), crouch=0.08, head=(0.0, 0.15, 0.1), face=('deadpan', dict(eyesR=0.6, eyesL=0.6)),
              osc=[('side', None, 0.08, 1.6), ('lean', None, 0.06, 1.1)])
READ = dict(WOBBLE, r=A_(0.12, 0.02, 0.32, palm=(-1, 0.3, 0.3), pole=(1, -0.6, -0.3), fingers='grip'), head=(0.0, 0.2, 0.0), face=('proud', {}),
            osc=[('side', None, 0.05, 1.6)])
PROUDK = dict(body.GESTURES['proud'], osc=[('side', None, 0.04, 1.6)])
LIMP = dict(**body.both(A_(0.25, -0.4, 0.08)), lean=0.12, head=(0.0, 0.1, 0.0), face=('determined', {}), osc=[('side', None, 0.09, 1.5)])
FREEZE = dict(**body.both(A_(0.25, -0.42, 0.1, fingers='spread')), lean=0.08, head=(0.0, 0.35, 0.0), face=('neutral', dict(eyesR=1.3, eyesL=1.3)))
NOD = dict(FREEZE, head=(0.0, 0.1, 0.0), face=('proud', {}), osc=[('head', 1, 0.18, 2.4)])
STARE = dict(FREEZE, lean=0.15, head=(0.0, 0.45, 0.0), face=('determined', dict(eyesR=1.2, eyesL=1.2)))
LIFT = dict(STARE, rf=(0.1, 0.32, 0.32), **body.both(A_(0.35, -0.2, 0.05, fingers='spread')), lean=0.05)
TAP = dict(LIFT, rf=(0.1, 0.1, 0.38))
LEANOVER = dict(**body.both(A_(0.3, -0.32, -0.12, fingers='open')), lean=-0.5, head=(0.0, 0.5, 0.0), face=('determined', dict(eyesR=1.2, eyesL=1.2)),
                osc=[('lean', None, 0.03, 0.8)])
KPERF = body.Performer(KS, [(-5.0, PRE), (T_LEAP[0] + 0.12, SWAN, dict(blend=0.25)), (T_IMPACT - 0.12, SPLAT, dict(blend=0.1)), (T_THUMB[0], THUMB, dict(blend=1.1)),
                            (T_UP[0], WOBBLE, dict(blend=0.6)), (CHECK[0] - 0.2, READ, dict(blend=0.3)), (CHECK[1] - 0.6, PROUDK, dict(blend=0.4)),
                            (T_LIMP[0], LIMP, dict(blend=0.3)), (T_LIMP[1], FREEZE, dict(blend=0.12)), (T_NOD, NOD, dict(blend=0.2)), (T_LOCK, STARE, dict(blend=0.3)),
                            (T_BOOT[0], LIFT, dict(blend=0.35)), (T_BOOT[1] - 0.15, TAP, dict(blend=0.15)), (T_RESPAWN, LEANOVER, dict(blend=0.4))], seed=81)
K_YAW = 0.0                                                                             # off the cliff = +z
LIMP_TO = np.array([-0.6, 0.0, 6.95]); YAW_TRAIL = ang_to(SCC.IMPACT, LIMP_TO)
def dive_p(t):
    """the hero's pelvis-base path: a leap up + out, then a hard fall onto IMPACT"""
    if t < T_LEAP[1]:
        u = seg01(t, *T_LEAP); return SCC.EDGE + np.array([0, 0.45 * math.sin(PI * 0.5 * u), 0.55 * u])
    u = seg01(t, T_LEAP[1], T_IMPACT); a = SCC.EDGE + np.array([0, 0.45, 0.55])
    return np.array([0.0, a[1] - (a[1] - 0.0) * u ** 1.9, a[2] + (SCC.IMPACT[2] - a[2]) * (1 - (1 - u) ** 1.3)])
def kloco(t):
    """(base, yaw, walk phase or None, walk weight, pitch forward 0..PI/2)"""
    if t < T_IMPACT: return dive_p(t), K_YAW, None, 0.0, (PI / 2) * sm(seg01(t, 0.15, T_IMPACT - 0.05))
    if t < T_UP[0]: return SCC.IMPACT, K_YAW, None, 0.0, PI / 2
    if t < T_LIMP[0]: return SCC.IMPACT, angl(K_YAW, YAW_TRAIL, sm(seg01(t, CHECK[1] - 0.5, CHECK[1]))), None, 0.0, (PI / 2) * (1 - sm(seg01(t, *T_UP)))
    if t < T_RESPAWN:
        u = seg01(t, *T_LIMP); p = SCC.IMPACT + (LIMP_TO - SCC.IMPACT) * u
        return p, YAW_TRAIL, (float(np.linalg.norm(LIMP_TO - SCC.IMPACT)) * u * PI / (2 * 0.22) if 0 < u < 1 else None), (1.0 if 0 < u < 1 else 0.0), 0.0
    return SCC.EDGE, K_YAW, None, 0.0, 0.0
def kstate(t):
    base, yaw, ph, ww, pitch = kloco(t)
    P = KPERF.at(t, walk=ph, stride=0.22, walk_w=ww) if ph is not None else KPERF.at(t)
    P['base'] = tuple(base); P['yaw'] = yaw; P['cape_t'] = t; P['_pitch'] = pitch
    return P
def knight_faces(t):
    P = kstate(t); Q = knight_q(P); X = {}
    pit = P['_pitch']
    if pit > 1e-3:                                                                       # dive / lying face-down: pitch the whole body about the pelvis
        piv = np.asarray(P['_pel'], float); Rr = hd.Ry(P['yaw']) @ hd.Rx(pit) @ hd.Ry(-P['yaw'])
        low = (piv[1] - 0.16) * (pit / (PI / 2)) if t >= T_IMPACT else 0.0
        off = np.array([0.0, -low, 0.0])
        xform(Q, lambda p: tuple(piv + Rr @ (np.asarray(p, float) - piv) + off)); X['rag'] = (piv, Rr, off)
    if T_POOF <= t < T_RESPAWN:                                                          # charred black for a beat, then gone
        if t < T_POOF + 0.35:
            for f in Q: f['col'] = tuple(int(c * 0.18) for c in f['col'])
        else: Q = []
    return Q, P, X
def head_w(P, X):
    h = head_c(P)
    if X.get('rag'): piv, Rr, off = X['rag']; return piv + Rr @ (h - piv) + off
    return h

# ======================= Goblin Bob =======================
BOB_FROM = np.array([4.2, 0.0, 6.4]); BOB_AT = np.array([0.7, 0.0, 4.75])
B_WALK = dict(**body.both(A_(0.2, -0.3, 0.1)), head=(0.0, 0.0, 0.0), face=('deadpan', dict(eyesR=0.5, eyesL=0.5)))
B_LOOK = dict(B_WALK, head=(0.0, 0.35, 0.0), face=('deadpan', dict(eyesR=0.4, eyesL=0.4, smR=-0.3, smL=-0.3)))
B_SHAKE = dict(B_LOOK, osc=[('head', 0, 0.35, 2.2)])
B_WRITE = dict(B_LOOK, r=A_(0.06, 0.02, 0.28, palm=(0, -1, 0.3), pole=(1, -0.5, -0.4), fingers='pinch'), osc=[('rhc', 0, 0.025, 5.0)], head=(0.0, 0.3, 0.0))
BPERF = body.Performer(LT.BOB, [(-5.0, B_WALK), (T_BOB_IN[1] - 0.1, B_LOOK, dict(blend=0.3)), (T_SHAKE, B_SHAKE, dict(blend=0.2)), (T_SHAKE + 1.0, B_LOOK, dict(blend=0.3)),
                                (T_TALLY, B_WRITE, dict(blend=0.25)), (T_TALLY + 0.9, B_LOOK, dict(blend=0.3))], seed=82)
def bob_state(t):
    u = seg01(t, *T_BOB_IN); p = BOB_FROM + (BOB_AT - BOB_FROM) * u
    ph = float(np.linalg.norm(BOB_AT - BOB_FROM)) * u * PI / (2 * 0.2) if 0 < u < 1 else None
    P = BPERF.at(t, walk=ph, stride=0.2, walk_w=1.0) if ph is not None else BPERF.at(t)
    P['base'] = tuple(p); P['yaw'] = ang_to(BOB_FROM, BOB_AT) if u < 1 else angl(ang_to(BOB_FROM, BOB_AT), ang_to(BOB_AT, SCC.IMPACT), sm(seg01(t, T_BOB_IN[1], T_BOB_IN[1] + 0.4)))
    return P
def bob_on(t): return T_BOB_IN[0] <= t < T_LIMP[1] + 1.0

# ======================= camera =======================
def dive_cam(t):
    p = dive_p(min(t, T_IMPACT)); fy = max(p[1], 0.0)
    c = np.array([2.1, fy + 1.15 + 0.25 * seg01(t, 0.4, T_IMPACT), p[2] - 0.55]); g = np.array([0.0, fy + 0.65 + 0.3 * win(t, 0.1, 0.9, 0.2), p[2] + 0.5])
    return dict(cam=tuple(c), tgt=tuple(g), fov=58.0)
SH_CRATER = shot((1.25, 0.85, 2.85), (0.0, 0.25, 4.45), 58, 0.01, 0.02)
SH_BOB = shot((-0.35, 1.3, 2.35), (1.3, 1.15, 5.2), 54, 0.008, 0.02)
SH_UP = shot((-0.55, 1.3, 6.1), (0.05, 1.15, 4.2), 58, 0.008, 0.02)
SH_TRAIL = shot((0.35, 1.05, 9.3), (-0.45, 0.85, 6.2), 60, 0.006, 0.02)
SH_EYES = shot((-0.25, 1.62, 7.95), (-0.62, 1.55, 6.95), 56, 0.004, 0.01)
SH_FIRE = shot((0.55, 0.75, 6.25), (-0.8, 0.55, 7.35), 58, 0.006, 0.01)
SH_EDGE = shot((2.1, SCC.CY + 1.15, -0.85), (0.0, SCC.CY + 0.65, 0.2), 58, 0.0, 0.0)
CAM = CamPath([(0, 0, SH_CRATER), (T_IMPACT + 0.5, T_IMPACT + 1.4, SH_CRATER), (S_['03_board'] - 0.7, S_['03_board'] + 0.3, SH_BOB),
               (T_UP[0] - 0.2, T_UP[0] + 0.7, SH_UP, dict(orbit=(0.0, 4.2))), (T_LIMP[0] - 0.2, T_LIMP[0] + 0.6, SH_TRAIL), (T_LOCK - 0.1, T_LOCK + 0.35, SH_EYES),
               (THINK[1] - 0.05, THINK[1] + 0.25, SH_FIRE)])
def cam_at(t):
    if t < T_IMPACT + 0.5:
        sh = dive_cam(t)
        if t > T_IMPACT:
            u = sm(seg01(t, T_IMPACT, T_IMPACT + 0.5)); sh = dict(cam=lerp3(sh['cam'], SH_CRATER['cam'], u), tgt=lerp3(sh['tgt'], SH_CRATER['tgt'], u), fov=58.0)
    elif t >= T_RESPAWN: sh = dict(cam=SH_EDGE['cam'], tgt=SH_EDGE['tgt'], fov=SH_EDGE['fov'])
    else: sh = CAM(t)
    for t0, amp in ((T_IMPACT, 0.12), (T_POOF, 0.03)):
        if t0 <= t < t0 + 0.4:
            k = 1 - seg01(t, t0, t0 + 0.4); c = np.array(sh['cam']) + np.array([amp * math.sin(t * 83), amp * math.cos(t * 71), 0]) * k; sh = dict(sh, cam=tuple(c))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=SCC.FOG)
def render3d(t, cam=None):
    sh = cam or cam_at(t); KQ, KP, KX = knight_faces(t); BP = None
    fire_k = 0.0 if T_POOF <= t < T_POOF + 0.6 else 1.0
    layers = [SCC.static(), SCC.dynamic(t), KQ, campfire(SCC.FIRE_AT, t, fire_k)]
    L = SCC.lights(t) + campfire_light(SCC.FIRE_AT, t, fire_k) + [((sh['cam'][0], sh['cam'][1] + 0.7, sh['cam'][2]), (255, 210, 170), 0.5)]
    if bob_on(t): BP = bob_state(t); layers.append(bob_q(BP))
    if T_IMPACT <= t < T_IMPACT + 1.2:
        layers.append(FX.dust(t, T_IMPACT, SCC.IMPACT + np.array([0, 0.05, 0]), life=1.1, n=26, r0=0.4, r1=2.4, size=0.22, col0=(200, 150, 100), col1=(236, 196, 150), seed=3))
        layers.append(FX.shock_ring(t, T_IMPACT, SCC.IMPACT, life=0.6, r0=0.3, r1=2.6, col=(255, 230, 170)))
    if t >= T_IMPACT:                                                                    # the crater rim (dark ring of cracked dust) stays
        for k in range(10):
            a0, a1 = 2 * PI * k / 10, 2 * PI * (k + 1) / 10; c = SCC.IMPACT
            layers.append([kit_q([(c[0] + 1.1 * math.sin(a0), 0.03, c[2] + 1.1 * math.cos(a0)), (c[0] + 1.1 * math.sin(a1), 0.03, c[2] + 1.1 * math.cos(a1)),
                                   (c[0] + 1.45 * math.sin(a1), 0.05, c[2] + 1.45 * math.cos(a1)), (c[0] + 1.45 * math.sin(a0), 0.05, c[2] + 1.45 * math.cos(a0))], (150, 98, 64))])
    if T_THUMB[1] - 0.1 <= t < T_THUMB[1] + 0.6 and KQ:
        layers.append(FX.sparks(t, T_THUMB[1], grip_pt(KP, 'r', 0.0, 0.0) if not KX.get('rag') else KX['rag'][0] + KX['rag'][1] @ (grip_pt(KP, 'r', 0.0, 0.0) - KX['rag'][0]) + KX['rag'][2],
                                life=0.55, n=10, r=0.35, seed=5, hot=(255, 255, 220), cool=(255, 220, 90), gravity=-0.3))
    if T_LOCK + 0.1 <= t < T_BOOT[1] and KQ: layers.append(eye_gleam(KP, t, 0.8 * win(t, T_LOCK + 0.1, T_BOOT[1], 0.12)))
    if T_POOF <= t < T_POOF + 0.8: layers.append(ash_puff(t, T_POOF, SCC.FIRE_AT + np.array([0, 0.5, 0]), life=0.8, n=18, r=0.7))
    if T_RESPAWN <= t < T_RESPAWN + 0.9: layers.append(FX.pillar(t, T_RESPAWN, SCC.EDGE, life=0.9, r=0.5, h=4.0, col=(180, 240, 255)))
    fr = Frame3D(RND, sh, layers, L, fog=SCC.FOG_RANGE, ambient=SCC.AMBIENT)
    fr.KP, fr.KX, fr.BP = KP, KX, BP
    return fr
from scenes.kit import q as kit_q

# ======================= 2D (+ world billboards) =======================
def _bill_tex(lines, size, bg=None):
    im = Image.new('RGBA', size, (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if bg: d.rectangle([0, 0, size[0] - 1, size[1] - 1], fill=bg)
    y = (size[1] - sum(7 * sc + 4 for _, _, sc in lines)) // 2
    for s, col, sc in lines:
        x = (size[0] - font.width(s, sc)) // 2
        for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2), (2, 2)): font.text(d, s, x + ox, y + oy, (0, 0, 0, 255), sc, None)
        font.text(d, s, x, y, col + (255,), sc, None); y += 7 * sc + 4
    return im
DMG_TEX = _bill_tex([('-99 HP', (255, 60, 50), 6)], (240, 60))
HP_TEX = [_bill_tex([('HP: 1 / 100', c, 3)], (220, 34)) for c in ((255, 70, 60), (255, 190, 170))]
def billboards(fr, t, arr):
    cam = np.asarray(fr.sh['cam'], float)
    if T_IMPACT <= t < T_IMPACT + 1.3:
        u = seg01(t, T_IMPACT, T_IMPACT + 1.3); c = SCC.IMPACT + np.array([0.15, 0.9 + 0.6 * u, 0.0]); s = min(1.0, (t - T_IMPACT) / 0.08) * (1.0 + 0.3 * (1 - min(1, (t - T_IMPACT) / 0.15)))
        arr = decal(arr, fr, quad_corners(c, nz(cam - c), (0, 1.0, 0), 1.0 * s, 0.25 * s), DMG_TEX, light=False, occl=False, alpha=1 - sm(seg01(t, T_IMPACT + 1.0, T_IMPACT + 1.3)))
    if HPBAR[0] <= t < HPBAR[1]:
        c = SCC.IMPACT + np.array([0.0, 0.62, -0.25]); n = nz(cam - c)
        arr = decal(arr, fr, quad_corners(c, n, (0, 1.0, 0), 0.62, 0.1), HP_TEX[int(t * 4) % 2], light=False, occl=False)
        bar = Image.new('RGBA', (100, 10), (0, 0, 0, 255)); ImageDraw.Draw(bar).rectangle([1, 1, 2, 8], fill=(255, 60, 50, 255) if int(t * 4) % 2 == 0 else (120, 30, 30, 255))
        arr = decal(arr, fr, quad_corners(c - np.array([0, 0.1, 0]), n, (0, 1.0, 0), 0.62, 0.06), bar, light=False, occl=False)
    return arr
HOOK = BigText([[('FALL DAMAGE TEST:', (255, 226, 70))], [('FAILED.', (255, 60, 50))]], 0.0, HOOK_T1, 0.12, sc=8, pop=False, gap=14)
DIED = BigText([[('YOU DIED', (210, 24, 24))]], YOUDIED[0], YOUDIED[1], 0.43, sc=15, pop=True)
QUESTION = ChoiceStack('FIRST 2 MINUTES IN AN RPG:', ['JUMP OFF HIGHEST CLIFF', 'STEP IN FIRST CAMPFIRE'], Q_T0, 1e9, y0=0.10, y1=0.24, sc_title=4, sc_opt=5)
SUBS = voice_subs(SLUG, VOICE, hil=('slip.', 'jumped', 'three-hundred-foot', 'purpose.', 'gravity', 'science.', 'boss', 'treasure', 'verify', 'two', 'ninety-eight',
                                    'proud', 'one', 'physicist,', 'tiny', 'campfire.', 'fire,', 'respawn', 'ledge,', 'yourself'),
                  line_y={'01_hook': 0.78, '02_gravity': 0.62, '03_board': 0.78, '04_checklist': [(0.0, 0.36), (T_UP[0] + 0.75, 0.78)], '05_campfire': 0.78, '06_loop': 0.78})
CHECK_ROWS = [('NEW RPG CHECKLIST', (255, 226, 90)), ('[X] FALL DAMAGE: ON (-99 HP)', WHT), ('[ ] FIRE DAMAGE: ???', WHT), ('PLAYTIME: 00:01:47', (150, 230, 255))]
def _check_rows(t):
    r = list(CHECK_ROWS)
    if t < T_TICK: r[1] = ('[ ] FALL DAMAGE: ON (-99 HP)', WHT)
    elif t < T_TICK + 0.4: r[1] = (r[1][0], (120, 255, 130))
    return r
CHECKP = ListPanel(CHECK_ROWS, CHECK[0], CHECK[1], x1=0.965, y0=0.07, sc=5, gap=14, rows_at=_check_rows)
def thought(cv, t, fr):
    if not (THINK[0] <= t < THINK[1]): return
    pr = fr.proj(head_w(fr.KP, fr.KX) + np.array([0, 0.2, 0]))
    if pr is None: return
    s = 'IS FIRE DAMAGE ON?'; w = font.width(s, 2) + 22; h = 30
    hx, hy = pr[0] * CW / W, pr[1] * CH / H; x0 = int(min(CW * 0.95 - w, max(CW * 0.05, hx - w / 2))); y0 = int(max(CH * 0.08, hy - h - 70))
    d = cv.d; d.rounded_rectangle([x0, y0, x0 + w, y0 + h], 12, fill=(250, 250, 246, 255), outline=(0, 0, 0, 255), width=2)
    for k, r in enumerate((6, 4)):                                                       # thought dots down to the head
        cx = int(x0 + w / 2 + (hx - x0 - w / 2) * (0.35 + 0.3 * k)); cy = int(y0 + h + 10 + 14 * k)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(250, 250, 246, 255), outline=(0, 0, 0, 255), width=2)
    font.text(d, s, x0 + 11, y0 + 9, (20, 20, 30, 255), 2, None)
    cv.used = True; cv.boxes.append(('fire thought', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
def ui(t, fr):
    cv = Canvas(); thought(cv, t, fr); return cv
def flash(arr, t):
    for t0, dur, col, k in ((T_IMPACT, 0.1, (255, 255, 255), 0.6), (T_POOF, 0.08, (255, 160, 60), 0.5), (T_RESPAWN, 0.18, (220, 250, 255), 0.75), (T_TICK, 0.05, (200, 255, 200), 0.15)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if t < T_IMPACT: arr = FX.speed_lines(arr, t, 0.35 + 0.55 * seg01(t, 0.4, T_IMPACT), cx=0.5, cy=0.5, col=(255, 240, 210))
    if T_IMPACT <= t < T_IMPACT + 0.3: arr = FX.zoom_punch(arr, t, T_IMPACT, 0.3, 0.07, cx=0.5, cy=0.6)
    if YOUDIED[0] <= t < YOUDIED[1]:
        k = 0.55 * sm(seg01(t, YOUDIED[0], YOUDIED[0] + 0.1)) * (1 - sm(seg01(t, YOUDIED[1] - 0.1, YOUDIED[1])))
        arr = arr * (1 - k) + np.array([60, 0, 0], np.float32) * k
    return arr
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    arr = billboards(fr, t, arr); arr = flash(arr, t); arr = ui(t, fr).apply(arr); arr = HOOK.apply(arr, t); arr = CHECKP.apply(arr, t); arr = DIED.apply(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def DECALS_(fr, t): return [kit_decal(d) for d in SCC.DECALS]
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    return arr
def thumbnail(out):
    """spoiler-free: the knight mid swan-dive off the golden cliff, the canyon far below (no crater, no fire)"""
    cam = shot((2.4, SCC.CY + 1.4, -1.0), (0.0, SCC.CY + 0.75, 1.0), 60)
    return make_thumb(sys.modules[__name__], 0.55, [[('ON', (255, 255, 255))], [('PURPOSE?!', (255, 226, 70))]], out, sc=13, y=0.56, cam=cam)
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if HOOK.on(t): boxes.append(('hook text', HOOK.box))
    if DIED.on(t): boxes.append(('you died', DIED.box))
    if CHECKP.on(t): boxes.append(('checklist', CHECKP.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    heads = [] if (T_POOF + 0.35 <= t < T_RESPAWN) else [('knight', head_w(fr.KP, fr.KX), 0.2)]
    if fr.BP is not None: heads.append(('bob', head_c(fr.BP), 0.15))
    near = [('knight', knight_q(dict(fr.KP)))] if not fr.KX.get('rag') else []
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.4)
def JUMP_ACTORS():
    def kn(t): P = kstate(t); knight_q(P); return P
    return {'knight': kn}
JUMP_ALLOW = [(0.0, T_IMPACT + 0.2), (T_POOF - 0.1, DUR)]

# ======================= audio =======================
def build_sting(path):
    """0.0 s: the heroic jump whoosh + a retro 'leap' blip (hard, not ducked)"""
    m = Mix(0.5, (), seed=11)
    m.whoosh(0.0, 0.4, 0.14, 901, 300, 3500); m.thud(0.0, 110, 0.15, 0.12, 902)
    m.tone(0.0, 72, 0.25, 0.06, 'sq', duty=0.25, dec=8, glide=0.6, buf='ui')
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def build_audio(path):
    m = Mix(DUR, (), seed=7); rng = np.random.default_rng(5); n = m.n
    wind = m.lowpass_long(rng.normal(0, 1, n), 120, 700); env = 0.75 + 0.25 * np.sin(2 * np.pi * 0.11 * m.t) * np.sin(2 * np.pi * 0.04 * m.t + 1)
    m.bed += wind / (np.std(wind) + 1e-9) * 0.016 * env                                             # soft canyon wind (smooth band-pass)
    # 01: falling whistle, CRUNCH
    s_ = m.T(T_IMPACT - 0.35); f = 1400 * np.exp(-s_ * 0.9); ph = np.cumsum(f) / SR
    m.put('fx', np.sin(2 * np.pi * ph) * np.minimum(1, s_ / 0.1), 0.35, 0.035)
    m.whoosh(1.2, 1.0, 0.06, 20, 400, 2500)
    m.crunch(T_IMPACT, 0.6, 30, k=14); m.thud(T_IMPACT, 48, 0.6, 0.7, 31); m.thud(T_IMPACT + 0.05, 90, 0.3, 0.3, 32)
    for k in range(5): m.clink(T_IMPACT + 0.1 + k * 0.07, 0.04, 33 + k, 1400 + 300 * k)                          # armour rattle
    m.tone(T_IMPACT + 0.05, 52, 0.5, 0.05, 'sq', duty=0.5, dec=6, glide=-0.4, buf='ui')                            # retro damage tone
    # 02: low-HP beeps, thumbs-up sparkle chime
    tt = T_IMPACT + 0.6
    while tt < S_['03_board'] - 0.3: m.tone(tt, 81, 0.07, 0.016, 'sq', duty=0.5, dec=20, buf='ui'); m.tone(tt + 0.12, 81, 0.07, 0.016, 'sq', duty=0.5, dec=20, buf='ui'); tt += 0.9
    for k, mi in enumerate((84, 88, 91, 96)): m.tone(T_THUMB[1] + k * 0.06, mi, 0.25, 0.03, 'sin', dec=8, buf='ui')
    # 03: Bob's footsteps, sigh, chalk tally
    for k in range(6): m.thud(T_BOB_IN[0] + 0.15 + k * 0.3, 120, 0.04, 0.06, 40 + k)
    s_ = m.T(0.8); m.put('fx', m.bp(m.noise(0.8, 45), 200, 1100) * np.sin(PI * s_ / 0.8) ** 2, T_SHAKE + 0.1, 0.04)
    for k in range(2): m.nb(T_TALLY + 0.1 + k * 0.22, 0.14, 2500, 7000, 0.035, 46 + k, shape=1)
    # 04: wobbly armour squeaks, pen-check chime
    for k in range(3): m.creak(T_UP[0] + 0.2 + k * 0.35, 0.3, 0.025, 600 + 80 * k, 50 + k)
    m.menu_tick(CHECK[0], 0.05); m.menu_ok(T_TICK, 0.05); s_ = m.T(0.15); m.put('fx', m.bp(m.noise(0.15, 55), 3000, 8000) * np.exp(-s_ * 20), T_TICK - 0.05, 0.03)
    # 05: limp steps, fire crackle (filtered ticks, near the fire), discovery sting
    for k in range(4): m.thud(T_LIMP[0] + 0.1 + k * 0.4, 110, 0.05, 0.08, 60 + k); m.clink(T_LIMP[0] + 0.12 + k * 0.4, 0.012, 64 + k, 2200)
    for k in range(int(DUR * 6)):
        t0 = rng.uniform(T_LIMP[0], T_POOF)
        d_ = 0.02; s_ = m.T(d_); m.put('bed', m.bp(m.noise(d_, 700 + k), 900, 3200) * np.exp(-s_ * 180), t0, 0.014)
    for k, mi in enumerate((64, 68, 71, 76)): m.tone(T_LOCK + k * 0.03, mi, 0.9, 0.022, 'saw', dec=3, buf='mus')
    # 06: sizzle, POOF, YOU DIED, respawn chime, cursor blip
    m.nb(T_POOF - 0.2, 0.25, 2500, 8000, 0.03, 80, shape=1)
    s_ = m.T(0.5); m.put('fx', m.bp(m.noise(0.5, 81), 150, 2500) * np.exp(-s_ * 9), T_POOF, 0.2); m.thud(T_POOF, 80, 0.2, 0.3, 82)
    m.tone(YOUDIED[0], 40, 0.6, 0.06, 'saw', dec=3, buf='ui'); m.tone(YOUDIED[0], 47, 0.6, 0.04, 'saw', dec=3, buf='ui')
    for k, mi in enumerate((72, 79, 84, 91)): m.tone(T_RESPAWN + k * 0.06, mi, 0.4, 0.04, 'sin', dec=5, buf='ui')
    m.menu_tick(Q_T0 + 0.15, 0.05)
    # light adventure plucks (out during the fall's whistle peak and the YOU DIED)
    BPM = 108; bt = 60 / BPM; line = [67, 71, 74, 71, 69, 72, 76, 72]; k = 0; tt = 0.0
    while tt < DUR:
        if not (YOUDIED[0] - 0.05 < tt < T_RESPAWN + 0.1) and not (1.0 < tt < T_IMPACT + 0.3):
            m.tone(tt, line[k % 8], bt * 0.3, 0.012, 'tri', dec=9, buf='mus'); m.tone(tt, line[k % 8] - 24, bt * 0.4, 0.01, 'sq', duty=0.3, dec=8, buf='mus')
        k += 1; tt += bt / 2
    m.cut('mus', YOUDIED[0] - 0.02, T_RESPAWN)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'fdc', SLUG)
