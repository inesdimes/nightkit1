"""WHY DO RPG PLAYERS HIDE THEIR FACE UNDER A HELMET? (character_helmet, 18 Dec 2026, Enes's 3-episode brief, Saturday upload).
Sets: scenes/mirror_chamber (bright cream & gold chamber, a PS1 wall mirror = the room copied behind the glass) and scenes/dramatic_balcony
(huge amber sunset, sandstone balcony). Cast: the series knight WITHOUT his helmet (sculpted face, shiny hair), the rusty bucket helm,
the sorrowful princess with the glowing amulet.
Visual joke without sound: a vain knight admiring his face in the mirror slams an ugly dented bucket over his head (+2 DEF);
the character-creator sliders (CHIN ANGLE 47% / EYEBROW TILT 12% / LEFT NOSTRIL 88%); the equipment menu (HIDE HELMET: OFF (COWARD));
the cursor trembles over HIDE HELMET: ON, a +2 sparkles, he slams KEEP VISIBLE; the tragic sunset cutscene starring a walking trash can
(the bucket clanks on every nod); he lifts it for half a second to admire his jawline in the mirror, shrugs, slaps it back on.
Baits (CLAUDE.md s.9): "four hours" vs CREATOR TIME: 3H 48M + "plus three defense" vs +2 DEF; the equipment menu with COWARD; the blue
PS1 choice box; the jab at fashion-souls / min-max players ("your goblin brain").
    python examples/character_helmet.py timings | TEST=0,3.2,12 python examples/character_helmet.py | PART=qa python examples/character_helmet.py
    bash tools/short_final_runner.sh character_helmet chm"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
from dns_common import ps1_panel
import scenes.mirror_chamber as MC
import scenes.dramatic_balcony as DB
from scenes import kit
from assets.rusty_bucket_helm import bucket_on_head, bucket_free
from assets.sunset_princess import PRINCESS, princess, amulet, tears
from nightkit import sfx, fx as FX
from final_boss import xform

SLUG = 'character_helmet'; TITLE = 'Why do RPG players hide their face under a helmet?'
BEATS = [('01_hook', 0.05, 2.7, 'frame 0: the unhelmeted knight admires his face in the gold mirror (sparkles); 0.45 s SLAMS a rusty bucket on', ''),
         ('02_question', 2.8, 6.8, 'snap-zoom on the crooked bucket; RUSTY BUCKET / DEFENSE: +2 / DIGNITY: -100', ''),
         ('03_sliders', 6.9, 11.6, 'flash-cuts: creator sliders CHIN ANGLE 47% -> EYEBROW TILT 12% -> LEFT NOSTRIL 88%, Michelangelo nod', ''),
         ('04_equip', 11.7, 15.6, 'equipment menu (readable): HEAD SLOT / [X] RUSTY BUCKET (+2 DEF) / ... / CREATOR TIME: 3H 48M', ''),
         ('05_free_will', 15.7, 20.2, 'HIDE HELMET: the gauntlet cursor trembles over ON, +2 sparkles, he slams KEEP VISIBLE', ''),
         ('06_cutscene', 20.3, 26.2, 'sunset balcony: the princess in tears holds out the amulet; reverse: the knight nods, the bucket clanks', ''),
         ('07_loop', 26.3, 30.3, 'mirror room: lifts the bucket off for half a second, admires, shrugs, slaps it back on; choice box', '')]
ANCHORS = {'02_question': 3.0, '03_sliders': 7.1, '04_equip': 11.8, '05_free_will': 15.8, '06_cutscene': 20.5}
VOICE, DUR = place_voice_tight(SLUG, ANCHORS, gap=0.12, lead=0.08, measure=True)
N = int(round(DUR * FPS))
BEATS = voice_beats(BEATS, VOICE, SLUG)
VS_ = {p[0]: (p[3], p[4]) for p in VOICE} if VOICE else {b[0]: (b[1], b[2]) for b in BEATS}
_WP = os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_words.json')
_WORDS = json.load(open(_WP, encoding='utf-8')) if VOICE and os.path.exists(_WP) else {}
_CLIP0 = {p[0]: p[1] for p in VOICE} if VOICE else {}
def word_t(lid, word, default, nth=0):
    k = 0
    for a, b, w in _WORDS.get(lid, {}).get('words', []):
        if w.lower().strip('.,:;!?-\'"').startswith(word):
            if k == nth: return _CLIP0[lid] + a
            k += 1
    return default
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone from Kokoro am_michael (tools/tts/shv.py chv, seed 3000, speed 1.31)'))
S_ = {k: v[0] for k, v in VS_.items()}; E_ = {k: v[1] for k, v in VS_.items()}

# ======================= beats (tied to the spoken words) =======================
T_LIFT = (0.12, 0.36); T_SLAM = 0.45                              # the brief: the bucket goes on at 0.45 s
TITLE_T1 = 2.6
T_SNAP = S_['02_question'] - 0.1                                   # hard snap-zoom on the bucket
CARD = (TITLE_T1 + 0.8, S_['03_sliders'] - 0.82); T_DIG = CARD[0] + 0.9   # RUSTY BUCKET card, DIGNITY row flashes
T_S1 = S_['03_sliders'] - 0.12                                     # flash-cut montage (3 cuts)
T_S2 = word_t('03_sliders', 'cheekbone', S_['03_sliders'] + 1.3) - 0.1
T_S3 = word_t('03_sliders', 'two', S_['03_sliders'] + 2.55) - 0.12
SLIDERS = (T_S1 + 0.15, S_['04_equip'] - 0.85)
T_NOD = word_t('03_sliders', 'hazel', S_['03_sliders'] + 3.6) - 0.1
T_EQ = S_['04_equip'] - 0.12                                       # medium shot, bucket on
MENU = (max(S_['04_equip'] + 0.12, SLIDERS[1] + 0.82), S_['06_cutscene'] - 0.85)
MENU_READ = (MENU[0] + 0.25, MENU[0] + 0.25 + 1.45)
T_LOOT = word_t('04_equip', 'loot', S_['04_equip'] + 1.7)
T_FW = S_['05_free_will'] - 0.12                                   # push-in on the shoulder: HIDE HELMET toggle
T_HOVER = word_t('05_free_will', 'toggle', S_['05_free_will'] + 0.3)
T_PLUS2 = word_t('05_free_will', 'yet', S_['05_free_will'] + 2.45) - 0.05
T_KEEP = word_t('05_free_will', 'refuses', S_['05_free_will'] + 3.45) + 0.05
T_CS = S_['06_cutscene'] - 0.15                                    # the sunset balcony
DIALOG = (max(T_CS + 0.25, MENU[1] + 0.82), 0.0)
T_REV = word_t('06_cutscene', 'is', S_['06_cutscene'] + 3.1) - 0.15   # reverse angle: the knight nods, the bucket clanks
DIALOG = (DIALOG[0], T_REV - 0.05)
T_NODS = [T_REV + 0.35, T_REV + 1.05, T_REV + 1.75]
T_BACK = S_['07_loop'] - 0.2                                       # back in the mirror room
T_OFF = (T_BACK + 0.15, T_BACK + 0.5); T_ON = (T_BACK + 1.05, T_BACK + 1.28)     # bucket off ~0.55 s (admire), shrug, slap back on
T_SHRUG = T_OFF[1] + 0.25
Q_T0 = DUR - 3.0
POPUPS = [('hook text', 0.0, TITLE_T1), ('RUSTY BUCKET card', *CARD), ('creator sliders', *SLIDERS), ('equipment menu (04-05)', *MENU), ('cutscene dialog', *DIALOG),
          ('closing question', Q_T0, DUR)]
def shot_of(t):
    if t < T_SNAP: return 'hook'
    if t < T_S1: return 'snap'
    if t < T_EQ: return 'sliders'
    if t < T_FW: return 'equip'
    if t < T_CS: return 'freewill'
    if t < T_BACK: return 'cutscene'
    return 'loop'
def in_mirror(t): return shot_of(t) != 'cutscene'
def helmet_on(t):
    st = shot_of(t)
    if st == 'hook': return t >= T_SLAM
    if st == 'sliders': return False
    if st == 'loop': return not (T_OFF[0] + 0.02 <= t < T_ON[1] - 0.04)
    return True

# ======================= places =======================
KM = np.array([0.1, 0.0, 4.85]); KM_YAW = 0.0                        # facing the mirror (+z); the camera of hook / snap / sliders / loop IS the mirror
KE = np.array([0.1, 0.0, 4.35]); KE_YAW = PI                          # equip / free will: back to the mirror (the gold frame behind the bucket)
KB = np.array([-0.15, 0.0, -0.45]); PB = np.array([0.45, 0.0, 1.35])  # balcony: knight / princess (the sunset behind her)

# ======================= the knight =======================
A_ = body.arm
ADMIRE = dict(r=A_(0.12, 0.12, 0.22, palm=(-1, 0.2, 0.3), pole=(1, -0.8, -0.2), fingers='point'), l=body.mirror(A_(0.26, -0.3, 0.12, palm=(0, 1, 0), fingers='grip')),
              head=(0.08, -0.1, 0.12), face=('smug', dict(smR=1.0, smL=0.8, eyesR=0.7, eyesL=0.7)), osc=[('rhc', 1, 0.015, 2.0)])
LIFT = dict(r=A_(0.2, 0.62, 0.12, palm=(-1, 0, 0), pole=(1, -0.2, -0.4), fingers='grip'), l=body.mirror(A_(0.2, 0.62, 0.12, palm=(-1, 0, 0), pole=(1, -0.2, -0.4), fingers='grip')),
            head=(0.0, -0.15, 0.0), face='laughing')
SLAMMED = dict(r=A_(0.17, 0.3, 0.06, palm=(-1, -0.4, 0), pole=(1, -0.4, -0.4), fingers='grip'), l=body.mirror(A_(0.17, 0.3, 0.06, palm=(-1, -0.4, 0), pole=(1, -0.4, -0.4), fingers='grip')),
               head=(0.0, 0.05, 0.0), face='laughing')
PROUD = dict(**body.both(A_(0.21, -0.33, 0.0, palm=(-1, -0.2, 0.3), pole=(1, 0.0, -0.8), fingers='relaxed', wrist=(-0.5, 0.0))), lean=-0.06, head=(0.0, -0.08, 0.0), face=('proud', {}))
SLIDE = dict(r=A_(0.56, 0.18, 0.08, palm=(0, 0, 1), pole=(1, -0.6, -0.4), fingers='pinch'), l=body.mirror(body.REST), head=(0.3, -0.05, 0.05),
             face=('determined', dict(press=1.0)), osc=[('rhc', 0, 0.025, 1.6)])
SLIDE2 = dict(SLIDE, r=A_(0.56, 0.26, 0.04, palm=(0, 0, 1), pole=(1, -0.6, -0.4), fingers='pinch'), head=(-0.1, -0.12, 0.0), osc=[('rhc', 1, 0.02, 2.2)])
CHIN = dict(r=A_(0.03, 0.12, 0.2, palm=(-1, 0.5, 0.2), pole=(1, -1, -0.2), fingers='relaxed', wrist=(-0.4, 0.0)), l=body.mirror(A_(0.12, -0.2, 0.24, palm=(0, 1, 0))),
            head=(0.0, -0.18, 0.08), face=('proud', dict(eyesR=0.5, eyesL=0.5)))
NODM = dict(CHIN, osc=[('head', 1, 0.22, 2.4)])
STAND = dict(**body.both(A_(0.24, -0.44, 0.08)), head=(0.0, 0.0, 0.0), face=('neutral', {}))
TREMBLE = dict(r=A_(0.38, 0.08, 0.32, palm=(0, 0, 1), fingers='point'), l=body.mirror(A_(0.24, -0.44, 0.08)), head=(0.25, -0.1, 0.0), face=('neutral', {}),
               osc=[('rhc', 0, 0.012, 9.0), ('rhc', 1, 0.01, 7.0)])
SLAMK = dict(r=A_(0.22, -0.1, 0.42, palm=(0, -1, 0.3), fingers='fist'), l=body.mirror(A_(0.24, -0.44, 0.08)), lean=0.07, crouch=0.02, head=(0.2, 0.08, 0.0), face=('angry', {}))
SOLEMN = dict(**body.both(A_(0.23, -0.45, 0.1)), head=(0.0, 0.05, 0.0), face=('neutral', {}))
GRAB = dict(r=A_(0.13, 0.4, 0.06, palm=(-1, -0.3, 0), pole=(1, -0.3, -0.4), fingers='grip'), l=body.mirror(A_(0.13, 0.4, 0.06, palm=(-1, -0.3, 0), pole=(1, -0.3, -0.4), fingers='grip')),
            head=(0.0, 0.0, 0.0), face=('neutral', {}))
SIDE = dict(r=A_(0.46, 0.14, 0.14, palm=(-1, 0, 0), pole=(1, -0.6, -0.3), fingers='grip'), l=body.mirror(A_(0.21, -0.33, 0.0, palm=(-1, -0.2, 0.3), pole=(1, 0.0, -0.8), fingers='relaxed', wrist=(-0.5, 0.0))),
            head=(0.12, -0.14, 0.1), lean=-0.05, face=('smug', dict(smR=1.0, smL=0.8, eyesR=0.65, eyesL=0.65)))
SHRUG = dict(SIDE, l=body.mirror(A_(0.32, -0.18, 0.24, palm=(0.25, 1, 0.15), pole=(1, -1, -0.5), fingers='open', shrug=(0.055, 0.0))), head=(0.0, -0.04, 0.2),
             face=('deadpan', dict(browR=0.7, browL=0.5, smR=-0.3, smL=-0.3)))
KPERF = body.Performer(KS, [(-5.0, ADMIRE), (T_LIFT[0] - 0.05, LIFT, dict(blend=0.18)), (T_SLAM - 0.08, SLAMMED, dict(blend=0.08)), (T_SLAM + 0.35, PROUD, dict(blend=0.5)),
                            (T_SNAP, STAND, dict(blend=0.05)), (T_S1, SLIDE, dict(blend=0.05)), (T_S2, SLIDE2, dict(blend=0.05)), (T_S3, CHIN, dict(blend=0.05)),
                            (T_NOD, NODM, dict(blend=0.3)), (T_EQ, STAND, dict(blend=0.05)), (T_FW, STAND, dict(blend=0.05)), (T_HOVER, TREMBLE, dict(blend=0.35)),
                            (T_KEEP - 0.15, SLAMK, dict(blend=0.12)), (T_KEEP + 0.4, STAND, dict(blend=0.4)), (T_CS, SOLEMN, dict(blend=0.05)),
                            (T_BACK, PROUD, dict(blend=0.05)), (T_OFF[0] - 0.12, GRAB, dict(blend=0.14)), (T_OFF[0] + 0.12, SIDE, dict(blend=0.26)), (T_SHRUG, SHRUG, dict(blend=0.22)),
                            (T_ON[0] - 0.2, GRAB, dict(blend=0.2)), (T_ON[1] - 0.04, SLAMMED, dict(blend=0.08)), (T_ON[1] + 0.3, PROUD, dict(blend=0.4))], seed=41)
def kstate(t):
    st = shot_of(t); P = KPERF.at(t)
    if st == 'cutscene':
        P['base'] = tuple(KB); P['yaw'] = ang_to(KB, PB)
        nod = max([math.sin(PI * seg01(t, a, a + 0.5)) for a in T_NODS] + [0.0])
        hd_ = P.get('head', (0.0, 0.0, 0.0)); P['head'] = (hd_[0], hd_[1] + 0.32 * nod, hd_[2])
    else:
        if st in ('equip', 'freewill'): P['base'] = tuple(KE); P['yaw'] = KE_YAW
        else: P['base'] = tuple(KM); P['yaw'] = KM_YAW
    P['cape_t'] = t
    return P
def bucket_hold_pt(P):
    return (grip_pt(P, 'r', 0.04, 0.0) + grip_pt(P, 'l', 0.04, 0.0)) / 2
def knight_faces(t):
    P = kstate(t); st = shot_of(t)
    on = helmet_on(t); Q = QEA.knight(P, helmet_on=False)
    X = dict(face_up=not on)
    if not on: Q += hair_shine(P, t)
    if on:
        wob = 0.0
        if st == 'cutscene': wob = max([win(t, a - 0.05, a + 0.6, 0.12) for a in T_NODS] + [0.0])
        if st == 'freewill' and T_KEEP <= t < T_KEEP + 0.5: wob = 1 - seg01(t, T_KEEP, T_KEEP + 0.5)
        if st == 'hook' and t < T_SLAM + 0.6: wob = 1 - seg01(t, T_SLAM, T_SLAM + 0.6)
        if st == 'loop' and t >= T_ON[1] - 0.04: wob = 1 - seg01(t, T_ON[1], T_ON[1] + 0.5)
        Q += bucket_on_head(P, t, wobble=wob)
    else:                                                                       # the bucket in his hands (hook before the slam / loop while off)
        if st == 'hook' and t >= T_LIFT[0] - 0.05:
            c = bucket_hold_pt(P) + np.array([0, 0.21, 0]); R = hd.Ry(P['yaw']) @ hd.Rz(0.2)
            Q += bucket_free(c, R, t)
        elif st == 'loop':                                                       # held off to his right side by the rim (right hand)
            g = grip_pt(P, 'r', 0.04, 0.0); Q += bucket_free(g + np.array([0, 0.2, 0]) + hd.Ry(P['yaw']) @ np.array([0.03, 0, 0]), hd.Ry(P['yaw']) @ hd.Rz(-0.15), t)
        elif st == 'hook':                                                       # resting on his left palm down by his side (frame 0)
            g = grip_pt(P, 'l', 0.04, 0.0); Q += bucket_free(g + np.array([0, 0.2, 0.0]), hd.Ry(P['yaw']) @ hd.Rx(0.25), t)
    return Q, P, X
def hair_shine(P, t):
    """'shiny hair': three bright streaks on the hair + a twinkle"""
    hc = np.asarray(P['_head'], float); RH = np.asarray(P['_RH'], float); k = KS['h'] / 1.78; Q = []
    for i, (x, z) in enumerate(((-0.03, 0.03), (0.01, 0.045), (0.045, 0.02))):
        a = hc + RH @ np.array([x * k, 0.122 * k, z * k]); b = hc + RH @ np.array([(x + 0.03) * k, 0.112 * k, (z - 0.035) * k]); s = RH @ np.array([0.006, 0, 0.003])
        Q.append(kit.q([a - s, b - s, b + s, a + s][::-1], (255, 236, 200), emit=True))
    ph = (t * 1.3) % 1.0; c = hc + RH @ np.array([0.05 * k, 0.12 * k, 0.04 * k]); s = 0.016 * math.sin(PI * ph)
    if s > 0.003: Q.append(kit.q([c + (0, s * 2, 0), c + (s * 0.5, 0, 0), c + (0, -s * 2, 0), c + (-s * 0.5, 0, 0)], (255, 255, 255), emit=True))
    return Q

# ======================= the princess =======================
GIVE = dict(**body.both(A_(0.1, 0.0, 0.4, palm=(0, 1, 0.2), pole=(1, -0.7, -0.2), fingers='open')), head=(0.0, 0.05, 0.08), lean=0.06,
            face=('sad', dict(inner=1.3, brow=-0.35)), osc=[('lean', None, 0.015, 0.8)])
PPERF = body.Performer(PRINCESS, [(-5.0, GIVE)], seed=43)
def princess_faces(t):
    P = PPERF.at(t); P['base'] = tuple(PB); P['yaw'] = ang_to(PB, KB); P['cape_t'] = t
    Q = princess(P, t); Q += tears(P, t)
    c = (grip_pt(P, 'r', 0.04, 0.03) + grip_pt(P, 'l', 0.04, 0.03)) / 2 + np.array([0, 0.07, 0]) + hd.Ry(P['yaw']) @ np.array([0, 0, 0.04])
    Q += amulet(c, t, glow=1.0, chain_to=grip_pt(P, 'r', 0.04, 0.03)); return Q, P, c

# ======================= camera =======================
SH_HOOK = shot((0.14, 1.66, 5.93), (0.1, 1.5, 4.6), 56, 0.01, 0.015)            # the mirror's point of view: he preens straight at us
SH_SNAP = shot((0.1, 1.74, 5.72), (0.1, 1.73, 4.85), 54, 0.0, 0.0)              # front close-up on the crooked bucket
SH_S1 = shot((-0.42, 1.68, 5.8), (0.18, 1.62, 4.85), 50, 0.012, 0.0)
SH_S2 = shot((0.62, 1.38, 5.8), (0.02, 1.68, 4.85), 50, 0.012, 0.0)                 # low hero angle from his front-right
SH_S3 = shot((0.16, 1.6, 5.85), (0.1, 1.62, 4.85), 52, 0.01, 0.0)
SH_EQ = shot((-0.2, 1.52, 2.75), (0.42, 1.55, 4.4), 56, 0.006, 0.015)
SH_FW = shot((-0.05, 1.72, 3.05), (0.42, 1.78, 4.4), 50, 0.012, 0.0)
SH_CS1 = shot((-1.2, 1.98, -1.25), (0.3, 1.38, 1.35), 38, 0.008, 0.015)          # over the knight's shoulder on the princess (the sun behind her)
SH_CS2 = shot((0.38, 1.6, 0.75), (-0.2, 1.6, -0.45), 50, 0.008, 0.015)          # reverse: the knight nods (palace + banners behind)
SH_LOOP = SH_HOOK
CAM = CamPath([(0, 0, SH_HOOK), (T_SNAP, T_SNAP + 0.001, SH_SNAP), (T_S1, T_S1 + 0.001, SH_S1), (T_S2, T_S2 + 0.001, SH_S2), (T_S3, T_S3 + 0.001, SH_S3),
               (T_EQ, T_EQ + 0.001, SH_EQ), (T_FW, T_FW + 0.001, SH_FW), (T_CS, T_CS + 0.001, SH_CS1), (T_REV, T_REV + 0.001, SH_CS2), (T_BACK, T_BACK + 0.001, SH_LOOP)])
def cam_at(t):
    sh = CAM(t)
    if T_SNAP <= t < T_SNAP + 0.25:                                                  # the snap-zoom: rushes in from further back
        u = sm(seg01(t, T_SNAP, T_SNAP + 0.25)); c = np.array(sh['cam']) + (np.array(sh['cam']) - np.array(sh['tgt'])) * 1.6 * (1 - u); sh = dict(sh, cam=tuple(c))
    for t0, amp in ((T_SLAM, 0.035), (T_KEEP, 0.03)):
        if t0 <= t < t0 + 0.35:
            k = 1 - seg01(t, t0, t0 + 0.35); c = np.array(sh['cam']) + np.array([amp * math.sin(t * 83), amp * math.cos(t * 71), 0]) * k; sh = dict(sh, cam=tuple(c))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=MC.FOG); RND_B = Renderer(W, H, fog=DB.FOG)
def render3d(t, cam=None):
    sh = cam or cam_at(t); st = shot_of(t); KQ, KP, KX = knight_faces(t); X = dict(KX)
    if in_mirror(t):
        Ldyn = []; layers = [MC.static(), MC.dynamic(t), KQ, MC.reflect(KQ)]
        if st == 'hook' and t < T_SLAM: layers.append(sparkle_cloud(t, np.asarray(KP['_head'], float)))
        if st == 'freewill' and t >= T_PLUS2: layers.append(FX.sparks(t, T_PLUS2, np.asarray(KP['_head'], float) + hd.Ry(KP['yaw']) @ np.array([0.22, 0.05, 0.1]), life=0.7, n=10, r=0.18, seed=6, hot=(200, 255, 200), cool=(80, 230, 90), gravity=-0.3))
        L = MC.lights(t); L = L + [(p, c, k * 0.45) for p, c, k in MC.reflect_lights(L)] + [((sh['cam'][0], sh['cam'][1] + 0.8, sh['cam'][2]), (255, 236, 210), 0.6)]
        fr = Frame3D(RND, sh, layers, L, fog=MC.FOG_RANGE, ambient=MC.AMBIENT)
        PP = None; amu = None
    else:
        PQ, PP, amu = princess_faces(t)
        layers = [DB.static(), DB.dynamic(t), KQ, PQ, FX.sparks(t, int(t * 2) / 2.0, amu, life=0.5, n=5, r=0.12, seed=int(t * 2), hot=(200, 255, 240), cool=(100, 220, 220), gravity=-0.2)]
        L = DB.lights(t) + [(tuple(amu), (120, 255, 230), 1.2)]
        fr = Frame3D(RND_B, sh, layers, L, fog=DB.FOG_RANGE, ambient=DB.AMBIENT)
    fr.KP, fr.PP, fr.X, fr.st, fr.amu = KP, PP, X, st, amu
    return fr
def sparkle_cloud(t, c):
    Q = []
    for k in range(12):
        ph = (t * 1.6 + k * 0.173) % 1.0; a = k * 2.1 + t; r = 0.28 + 0.1 * math.sin(k)
        p = c + np.array([r * math.cos(a), 0.15 * math.sin(k * 1.7) + 0.2 * ph - 0.1, r * math.sin(a)]); s = 0.03 * math.sin(PI * ph)
        if s > 0.004: Q += [kit.q([p + (0, s * 2, 0), p + (s * 0.4, 0, 0), p + (0, -s * 2, 0), p + (-s * 0.4, 0, 0)], (255, 250, 210), emit=True),
                            kit.q([p + (-s * 2, 0, 0), p + (0, s * 0.4, 0), p + (s * 2, 0, 0), p + (0, -s * 0.4, 0)], (255, 250, 210), emit=True)]
    return Q

# ======================= 2D =======================
TITLE_T = BigText([[('4 HOURS SCULPTING.', (255, 206, 80))], [('+2 DEF BUCKET.', (255, 255, 255))]], 0.0, TITLE_T1, 0.14, sc=8, pop=False, gap=16)
QUESTION = ChoiceStack('UGLY HELMET (+2 DEF):', ['WEAR IT FOR STATS', 'DRIP OVER ARMOR'], Q_T0, 1e9, y0=0.085, y1=0.18, gap=8, pad=8)   # v2: bottom above the lifted bucket (~20 %)
SUBS = voice_subs(SLUG, VOICE, hil=('four', 'jawline', 'rusty', 'bucket', 'hide', 'face', 'forty', 'cheekbone', 'hazel', 'five', 'tin', 'three', 'free', 'goblin',
                                    'tragic', 'trash', 'fashion', 'wasted'),
                  line_y={'01_hook': 0.76, '02_question': 0.78, '03_sliders': 0.78, '04_equip': 0.76, '05_free_will': 0.78, '06_cutscene': 0.78, '07_loop': 0.76})
def blue_card(cv, x0, y0, rows, name='card', pad=12, gap=8):
    w = max(font.width(s, sc) for s, _, sc in rows) + 2 * pad + 4; h = sum(7 * sc + gap for _, _, sc in rows) + 2 * pad - gap + 4
    x0 = int(x0); y0 = int(y0); ps1_panel(cv.d, x0, y0, x0 + w, y0 + h); y = y0 + pad + 2
    for s, col, sc in rows: cv.ot(s, x0 + pad + 2, y, col, sc, o=1); y += 7 * sc + gap
    cv.used = True; cv.boxes.append((name, (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH))); return (x0, y0, x0 + w, y0 + h)
def item_card(cv, t):
    if not (CARD[0] <= t < CARD[1]): return
    a = sm(seg01(t, CARD[0], CARD[0] + 0.12))
    rows = [('RUSTY BUCKET', (210, 170, 120), 3), ('DEFENSE: +2', (140, 255, 150), 2)]
    if t >= T_DIG: rows.append(('DIGNITY: -100', (255, 60, 50) if int((t - T_DIG) * 8) % 2 == 0 else (130, 30, 30), 2))
    else: rows.append(('DIGNITY: ???', (90, 90, 120), 2))
    w = max(font.width(s, sc) for s, _, sc in rows) + 28
    blue_card(cv, CW * 0.95 - w + int((1 - a) * 30), CH * 0.075, rows, name='RUSTY BUCKET card')
SL_ROWS = [('CHIN ANGLE', 0.47), ('EYEBROW TILT', 0.12), ('LEFT NOSTRIL', 0.88)]
def sliders(cv, t):
    if not (SLIDERS[0] <= t < SLIDERS[1]): return
    k = 0 if t < T_S2 else (1 if t < T_S3 else 2); name, val = SL_ROWS[k]
    u = sm(seg01(t, (T_S1, T_S2, T_S3)[k] + 0.05, (T_S1, T_S2, T_S3)[k] + 0.5)); cur = val + (0.5 - val) * (1 - u) + 0.01 * math.sin(t * 9) * (u < 1)
    x0, y0 = int(CW * 0.06), int(CH * 0.075); w, h = 236, 88
    ps1_panel(cv.d, x0, y0, x0 + w, y0 + h)
    cv.ot('CHARACTER CREATOR', x0 + 12, y0 + 9, (255, 226, 120), 2, o=1)
    cv.ot(f'{name}: {int(round(cur * 100))}%', x0 + 12, y0 + 32, WHT, 2, o=1)
    bx0, by0, bx1, by1 = x0 + 12, y0 + 60, x0 + w - 12, y0 + 72
    cv.d.rectangle([bx0, by0, bx1, by1], fill=(10, 14, 50, 255)); cv.d.rectangle([bx0, by0, bx0 + int((bx1 - bx0) * cur), by1], fill=(90, 170, 255, 255))
    kx = bx0 + int((bx1 - bx0) * cur); cv.d.rectangle([kx - 4, by0 - 4, kx + 4, by1 + 4], fill=(255, 226, 120, 255), outline=(0, 0, 0, 255))
    cv.used = True; cv.boxes.append(('creator sliders', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
def menu(cv, t, fr):
    if not (MENU[0] <= t < MENU[1]): return
    a = sm(seg01(t, MENU[0], MENU[0] + 0.12))
    if a < 0.05: return
    if t < T_FW:                                                                 # 04: the full equipment menu, upper right
        rows = [('HEAD SLOT:', (255, 226, 120), 2), ('[X] RUSTY BUCKET (+2 DEF)', WHT, 2), ('[ ] COOL CIRCLET (+1 DEF)', (170, 176, 210), 2),
                ('HIDE HELMET: OFF (COWARD)', (255, 140, 120), 2), ('CREATOR TIME: 3H 48M', (140, 220, 255), 2)]
        w = max(font.width(s, sc) for s, _, sc in rows) + 28
        blue_card(cv, CW * 0.96 - w, CH * 0.075, rows, name='equipment menu', gap=9)
        return
    # 05: zoomed in on the one row, above his shoulder, + the gauntlet cursor
    x0, y0 = int(CW * 0.14), int(CH * 0.1); w, h = 250, 96
    ps1_panel(cv.d, x0, y0, x0 + w, y0 + h)
    cv.ot('HIDE HELMET:', x0 + 14, y0 + 12, (255, 226, 120), 3, o=1)
    on_box = (x0 + 18, y0 + 50, x0 + 98, y0 + 82); off_box = (x0 + 116, y0 + 50, x0 + 234, y0 + 82)
    kept = t >= T_KEEP
    for (bx0, by0, bx1, by1), lab, hot in ((on_box, 'ON', False), (off_box, 'KEEP VISIBLE' if kept else 'OFF', kept)):
        cv.d.rectangle([bx0, by0, bx1, by1], fill=(20, 26, 90, 255) if not hot else (40, 150, 60, 255), outline=(220, 224, 240, 255), width=2)
        sc = 2 if lab != 'KEEP VISIBLE' else 1; cv.ot(lab, (bx0 + bx1) // 2 - font.width(lab, sc) // 2, (by0 + by1) // 2 - 7 * sc // 2, WHT, sc, o=1)
    # the gauntlet cursor: hovers over ON trembling, then slams onto KEEP VISIBLE
    if t < T_KEEP - 0.2:
        cx, cy = (on_box[0] + on_box[2]) // 2 + 6, on_box[3] + 2; cx += int(2 * math.sin(t * 57)); cy += int(2 * math.cos(t * 43))
    else:
        u = sm(seg01(t, T_KEEP - 0.2, T_KEEP)); cx = int(lerp((on_box[0] + on_box[2]) // 2 + 6, (off_box[0] + off_box[2]) // 2, u)); cy = off_box[3] + 2 - int(6 * math.sin(PI * u))
    gauntlet(cv, cx, cy)
    if T_PLUS2 <= t < T_PLUS2 + 1.1:                                              # tiny green +2 beside the bucket
        pr = fr.proj(np.asarray(fr.KP['_head'], float) + hd.Ry(fr.KP['yaw']) @ np.array([-0.33, 0.22, 0.05]))
        if pr is not None:
            px, py = int(pr[0] * CW / W), int(pr[1] * CH / H) - int(14 * seg01(t, T_PLUS2, T_PLUS2 + 1.1)); cv.ot('+2', px, py, (120, 255, 130), 2, o=1)
            cv.boxes.append(('+2', (px / CW, py / CH, (px + 24) / CW, (py + 14) / CH)))
    if T_KEEP <= t < T_KEEP + 0.1: cv.d.rectangle([x0, y0, x0 + w, y0 + h], outline=(255, 255, 255, 255), width=4)
    cv.used = True; cv.boxes.append(('equipment menu', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
def gauntlet(cv, x, y):
    """a chunky pixel gauntlet pointing up (the cursor)"""
    d = cv.d; o = (0, 0, 0, 255); m = (200, 206, 220, 255); dk = (130, 136, 156, 255)
    d.rectangle([x - 3, y - 2, x + 3, y + 10], fill=o); d.rectangle([x - 2, y - 1, x + 2, y + 9], fill=m)
    d.rectangle([x - 7, y + 8, x + 9, y + 22], fill=o); d.rectangle([x - 6, y + 9, x + 8, y + 21], fill=m)
    d.rectangle([x - 6, y + 17, x + 8, y + 21], fill=dk); d.rectangle([x - 5, y + 22, x + 7, y + 28], fill=o); d.rectangle([x - 4, y + 22, x + 6, y + 27], fill=(60, 90, 200, 255))
def dialog(cv, t):
    if not (DIALOG[0] <= t < DIALOG[1]): return
    a = sm(seg01(t, DIALOG[0], DIALOG[0] + 0.15))
    if a < 0.05: return
    x0, y0 = int(CW * 0.03), int(CH * 0.07); w = int(CW * 0.94); h = 72
    ps1_panel(cv.d, x0, y0, x0 + w, y0 + h)
    cv.ot('PRINCESS', x0 + 14, y0 + 10, (255, 170, 200), 2, o=1)
    full = 'YOU ARE OUR FINAL HOPE...'; n = int(min(len(full), (t - DIALOG[0] - 0.1) * 22)); s = full[:max(0, n)]
    cv.ot(s, x0 + 14, y0 + 36, WHT, 2, o=1)
    cv.used = True; cv.boxes.append(('cutscene dialog', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
def ui(t, fr):
    cv = Canvas(); item_card(cv, t); sliders(cv, t); menu(cv, t, fr); dialog(cv, t); return cv
def flash(arr, t):
    for t0, dur, col, k in ((T_SNAP, 0.08, (255, 255, 255), 0.4), (T_S1, 0.1, (255, 255, 240), 0.7), (T_S2, 0.1, (255, 255, 240), 0.7), (T_S3, 0.1, (255, 255, 240), 0.7),
                            (T_SLAM, 0.08, (255, 255, 255), 0.35), (T_KEEP, 0.1, (180, 255, 180), 0.35), (T_ON[1], 0.06, (255, 255, 255), 0.3)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if shot_of(t) == 'cutscene':                                                 # cinematic letterbox bars (kept above the bottom UI zone rule: no text there)
        arr = FX.letterbox(arr, 1.0, 0.055)
    if T_SNAP <= t < T_SNAP + 0.3: arr = FX.zoom_punch(arr, t, T_SNAP, 0.3, 0.08, cx=0.5, cy=0.4)
    return arr
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    arr = flash(arr, t); arr = ui(t, fr).apply(arr); arr = TITLE_T.apply(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def frame_clean(t, cam=None):
    fr = render3d(t, cam); return final_rgb(fr.img)
def thumbnail(out):
    """spoiler-free: the handsome unhelmeted knight admiring himself in the gold mirror, holding the ugly bucket (no menu, no princess)"""
    cam = shot((0.14, 1.64, 5.92), (0.1, 1.56, 4.6), 52)                                   # the mirror's point of view (his face)
    return make_thumb(sys.modules[__name__], 0.05, [[('4 HOURS ON', (255, 206, 80))], [('THIS FACE...', (255, 255, 255))]], out, sc=10, y=0.2, cam=cam)
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if TITLE_T.on(t): boxes.append(('hook text', TITLE_T.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    heads = [('knight', head_c(fr.KP), 0.18)]                                    # the bucket: 0.16 m radius + crooked fit
    if fr.st in ('hook', 'loop'):                                                 # his reflection's face in the mirror counts too
        hr = head_c(fr.KP); heads.append(('mirror knight', np.array([hr[0], hr[1], 2 * MC.MZ - hr[2]]), 0.18))
    if fr.PP is not None: heads.append(('princess', head_c(fr.PP), 0.18))
    near = [('knight', QEA.knight(dict(fr.KP), helmet_on=False))]
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.45)
def JUMP_ACTORS():
    def kn(t): P = kstate(t); QEA.knight(P, helmet_on=False); return P
    return {'knight': kn}
JUMP_ALLOW = [(T_SNAP - 0.1, T_SNAP + 0.1), (T_S1 - 0.1, T_S1 + 0.1), (T_S2 - 0.1, T_S2 + 0.1), (T_S3 - 0.1, T_S3 + 0.1), (T_EQ - 0.1, T_EQ + 0.1),
              (T_FW - 0.1, T_FW + 0.1), (T_CS - 0.1, T_CS + 0.1), (T_REV - 0.1, T_REV + 0.1), (T_BACK - 0.1, T_BACK + 0.1),
              (T_LIFT[0], T_SLAM + 0.1), (T_KEEP - 0.2, T_KEEP + 0.1), (T_ON[0] - 0.2, T_ON[1] + 0.05)]

# ======================= audio =======================
def build_sting(path):
    """0.0 s: a bright magical harp glint + a hard 'ting' (the hook's hard retro hit; the voice starts at 0.08 s)"""
    m = Mix(0.3, (), seed=11)
    m.tone(0.0, 96, 0.12, 0.12, 'sq', duty=0.25, dec=30); m.tone(0.0, 103, 0.1, 0.06, 'tri', dec=25)
    m.thud(0.0, 70, 0.3, 0.14, 901); m.put('fx', sfx.sparkle(0.25, 6, 902), 0.0, 0.08)
    tt = np.arange(m.n) / SR; env = np.where(tt < 0.03, 1.0, np.exp(-(tt - 0.03) * 36))
    for k in ('bed', 'mus', 'fx', 'ui'): setattr(m, k, getattr(m, k) * env)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def build_audio(path):
    m = Mix(DUR, (), seed=7); rng = np.random.default_rng(5); n = m.n
    room = m.lowpass_long(rng.normal(0, 1, n), 60, 300) * 0.008                                   # soft palace room tone (band-limited)
    m.bed += room
    # magical sparkle harp at 0.0 (the sting has the hit) + the CLANG at 0.45
    for k, mi in enumerate((79, 83, 86, 91, 95, 98)): m.tone(0.02 + k * 0.045, mi, 0.6, 0.02, 'tri', dec=4, buf='mus')
    m.clank(T_SLAM, 0.3, 21, 0.62); m.clank(T_SLAM + 0.02, 0.18, 22, 0.9); m.thud(T_SLAM, 140, 0.15, 0.2, 23)                 # hollow trash-can CLANG
    tt_ = m.T(0.6); m.put('fx', np.sin(2 * np.pi * 380 * tt_) * np.exp(-tt_ * 7) * 0.5 + np.sin(2 * np.pi * 612 * tt_) * np.exp(-tt_ * 9) * 0.3, T_SLAM, 0.08)   # ring-out
    # 02: snap-zoom, tin tap, buzzer on DIGNITY
    m.put('fx', sfx.whoosh(0.2, 600, 3000, 24), T_SNAP - 0.05, 0.06); m.clank(T_SNAP + 0.2, 0.06, 25, 1.4)
    m.tone(T_DIG, 40, 0.45, 0.06, 'saw', dec=3, buf='ui'); m.tone(T_DIG, 41, 0.45, 0.05, 'sq', duty=0.5, dec=3, buf='ui'); m.menu_tick(CARD[0], 0.04)
    # 03: rapid slider ticks + angelic choir chime on the nod
    for a, b in ((T_S1, T_S2), (T_S2, T_S3), (T_S3, T_NOD)):
        tt = a + 0.12
        while tt < min(b, a + 0.8): m.tick(tt, 0.03, 2200 + int(rng.integers(0, 600))); tt += 0.06
        m.whoosh(a - 0.03, 0.12, 0.04, int(a * 100), 800, 5000)
    m.pad(T_NOD, T_NOD + 1.4, [72, 76, 79, 84], 0.02); m.put('fx', sfx.sparkle(1.0, 10, 26), T_NOD, 0.03)
    # 04: PS1 loot chime + heavy equip clank
    for k, mi in enumerate((84, 88, 91, 96)): m.tone(T_LOOT - 0.1 + k * 0.06, mi, 0.25, 0.03, 'sq', duty=0.5, dec=8, buf='ui')
    m.clank(T_LOOT + 0.25, 0.12, 27, 0.8); m.thud(T_LOOT + 0.25, 90, 0.15, 0.2, 28); m.menu_tick(MENU[0], 0.05)
    # 05: tense drumroll / tick -> loud confirm buzzer
    tt = T_HOVER
    while tt < T_KEEP - 0.05: m.thud(tt, 160, 0.03 + 0.03 * seg01(tt, T_HOVER, T_KEEP), 0.06, int(tt * 100)); tt += 0.07
    m.put('fx', sfx.sparkle(0.5, 5, 29), T_PLUS2, 0.03); m.tone(T_PLUS2, 91, 0.08, 0.03, 'sq', duty=0.25, dec=20, buf='ui')
    m.tone(T_KEEP, 52, 0.4, 0.07, 'sq', duty=0.5, dec=4, buf='ui'); m.tone(T_KEEP, 59, 0.4, 0.05, 'sq', duty=0.5, dec=4, buf='ui'); m.thud(T_KEEP, 70, 0.3, 0.3, 30)
    m.clank(T_KEEP + 0.03, 0.1, 31, 0.7)
    # 06: swelling sad violins -> interrupted by CLANK-CLANK on every nod
    sw = m.T(T_REV + 0.3 - T_CS); env = np.minimum(1, sw / 1.2)
    for mi, v in ((57, 0.03), (60, 0.025), (64, 0.022), (69, 0.016)):
        f = 440 * 2 ** ((mi - 69) / 12); vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * sw); ph = np.cumsum(f * vib) / SR % 1
        x = (2 * ph - 1); x = m.lowpass_long(x, None, 2400); m.put('mus', x * env * v, T_CS)
    m.cut('mus', T_REV + 0.3)
    for a in T_NODS: m.clank(a + 0.18, 0.16, int(a * 10), 0.7); m.clank(a + 0.32, 0.12, int(a * 10) + 1, 0.85)
    m.put('fx', sfx.sparkle(0.8, 4, 32), T_CS + 0.2, 0.02)
    m.lowpass_long(np.zeros(1), None, None)
    # 07: shrug whoosh, CLANG, cursor blip
    m.whoosh(T_OFF[0], 0.25, 0.04, 33); m.put('fx', sfx.sparkle(0.4, 5, 34), T_OFF[1], 0.03); m.whoosh(T_SHRUG, 0.25, 0.04, 35)
    m.clank(T_ON[1], 0.26, 36, 0.62); m.clank(T_ON[1] + 0.02, 0.15, 37, 0.9); m.thud(T_ON[1], 140, 0.12, 0.2, 38)
    m.menu_tick(Q_T0 + 0.1, 0.05)
    # a light harpsichord-ish groove under the mirror room scenes (not in the cutscene)
    BPM = 100; bt = 60 / BPM; line = [64, 67, 71, 67, 72, 71, 67, 64]; k = 0; tt = 0.6
    while tt < DUR:
        if in_mirror(tt) and not (T_FW <= tt < T_KEEP + 0.3): m.tone(tt, line[k % 8], bt * 0.3, 0.014, 'sq', duty=0.3, dec=10, buf='mus')
        k += 1; tt += bt / 2
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'chm', SLUG)
