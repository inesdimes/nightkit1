"""WHY DO RPG PLAYERS BUILD GLASS CANNONS? (skill_tree_phd, 18 Dec 2026, Enes's 3-episode brief, Friday upload).
Sets: scenes/skill_tree_void (deep midnight navy void, colossal cyan + gold skill web, red warning beacons) and scenes/starter_courtyard
(bright dusty ochre courtyard, cream walls, sage-green gate). Cast: the series knight with tiny pixel glasses, the tiny LVL 1 skeleton.
Visual joke without sound: a knight in glasses scribbling equations on a 1,500-node web gets one-shot by a tiny skeleton's poke;
slams a +400% DPS / -80% MAX HP keystone while red beacons flash; build sheet MAX HP: 14 / PLAN: DON'T GET HIT; marches out in rainbow
aura rings -> the skeleton SNEEZES, the pebble flies, -9999; respawns, looks at a huge MAX HP +500 node in disgust, throws his shield
into the void, clicks +0.5% DAMAGE; the skeleton waits behind him with the pebble.
Baits (CLAUDE.md s.9): "fourteen hundred nodes" vs NODES: 1,498 + "level two skeleton" vs LVL 1 SKELETON + DEATHS: 4 -> 6;
the MY "META" BUILD sheet (PLAN: DON'T GET HIT); the blue PS1 choice box; the jab at theorycrafters / glass-cannon builders.
    python examples/skill_tree_phd.py timings | TEST=0,3.2,12 python examples/skill_tree_phd.py | PART=qa python examples/skill_tree_phd.py
    bash tools/short_final_runner.sh skill_tree_phd stp"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.skill_tree_void as SV
import scenes.starter_courtyard as SC
from scenes import kit
from assets.nerd_props import glasses, chalk, calculator, iron_shield, pebble, aura_rings, equation_board, mini_skeleton
from nightkit import sfx, fx as FX
from final_boss import xform
from dns_common import ps1_panel

SLUG = 'skill_tree_phd'; TITLE = 'Why do RPG players build glass cannons?'
BEATS = [('01_hook', 0.05, 3.2, 'frame 0: glasses knight scribbling at the 1,500-node web + calculator; snap-cut: tiny skeleton pokes, -9999, ragdoll', ''),
         ('02_question', 3.3, 6.6, 'whip back into the void past +0.8% DMG ON TUESDAYS / +1.2% CRIT IF WET', ''),
         ('03_tunnel', 6.7, 10.8, 'giant gold keystone +400% DPS / -80% MAX HP: fist pump, slam; red beacons ignored', ''),
         ('04_sheet', 10.9, 14.5, 'push-in on the MY "META" BUILD sheet (readable), chalk tap, dodge hop', ''),
         ('05_sneeze', 14.6, 20.5, 'courtyard: aura rings, NODES: 1,498, LVL 1 SKELETON sneezes, pebble, -9999 HP, DEATHS 4 -> 6', ''),
         ('06_denial', 20.6, 26.0, 'respawn: MAX HP +500 node, disgust, throws the shield into the void, clicks +0.5% DAMAGE', ''),
         ('07_loop', 26.1, 30.6, 'wide: scribbling again, the skeleton waits behind him with the pebble; choice box', '')]
ANCHORS = {'02_question': 3.4, '03_tunnel': 6.8, '04_sheet': 10.9, '05_sneeze': 14.7, '06_denial': 20.85}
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
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone from Kokoro am_michael (tools/tts/shv.py stv, seed 3000, speed 1.33)'))
S_ = {k: v[0] for k, v in VS_.items()}; E_ = {k: v[1] for k, v in VS_.items()}

# ======================= beats (tied to the spoken words) =======================
TITLE_T1 = word_t('01_hook', 'just', 1.35) - 0.04             # hook text until the snap-cut
T_CUT1 = TITLE_T1                                             # -> courtyard
T_POKE = max(T_CUT1 + 0.82, word_t('01_hook', 'by', 2.3) - 0.12)
T_HIT1 = T_POKE + 0.1                                          # -9999 + ragdoll
T_CUT2 = S_['02_question'] - 0.12                              # whip back into the void
T_LBL_A = (T_CUT2 + 0.25, T_CUT2 + 1.75); T_LBL_B = (T_CUT2 + 1.85, S_['03_tunnel'] - 0.1)
T_SEE = word_t('03_tunnel', 'see', S_['03_tunnel'] + 0.75) - 0.15
T_PUMP = word_t('03_tunnel', 'damage', S_['03_tunnel'] + 1.9) - 0.25
T_SLAM = word_t('03_tunnel', 'brain', S_['03_tunnel'] + 2.4)
T_BEACON = T_SLAM + 0.3
T_PUSH = S_['04_sheet'] - 0.2                                  # push-in on the build sheet
SHEET_READ = (T_PUSH + 0.45, T_PUSH + 0.45 + 1.4)              # nothing in front of the sheet
T_TAP = max(SHEET_READ[1], word_t('04_sheet', 'genius', S_['04_sheet'] + 2.6) - 0.05)
T_DODGE = word_t('04_sheet', 'dodge', S_['04_sheet'] + 3.9) - 0.25
T_CUT3 = S_['05_sneeze'] - 0.2                                 # -> courtyard (march out of the gate)
HUD5 = (T_CUT3 + 0.3, 0.0)
T_STOP = T_CUT3 + 2.05                                         # stops in front of the skeleton
T_SNEEZE = word_t('05_sneeze', 'sneezes', S_['05_sneeze'] + 3.3)
T_HIT2 = T_SNEEZE + 0.3                                        # pebble lands: -9999 HP, DEATHS 4 -> 6
T_CUT4 = S_['06_denial'] - 0.2                                 # respawn
HUD5 = (HUD5[0], T_CUT4 - 0.05)
T_STARE = S_['06_denial'] + 0.1
T_NO = word_t('06_denial', 'no', S_['06_denial'] + 1.44, nth=0) - 0.05
T_BLAME = word_t('06_denial', 'blame', S_['06_denial'] + 1.9) - 0.1
T_THROW = word_t('06_denial', 'drop', S_['06_denial'] + 2.72)
T_HUNT = word_t('06_denial', 'hunt', S_['06_denial'] + 3.5) - 0.1
T_CLICK = word_t('06_denial', 'damage', S_['06_denial'] + 4.4)
T_CUT5 = S_['07_loop'] - 0.2                                   # wide: back at the web
Q_T0 = DUR - 3.0
POPUPS = [('hook text', 0.0, TITLE_T1), ('-9999 (01)', T_HIT1, T_CUT2), ('05 HUD (NODES / LVL tag / -9999 / DEATHS)', *HUD5), ('closing question', Q_T0, DUR)]
def shot_of(t):
    if t < T_CUT1: return 'hook'
    if t < T_CUT2: return 'court1'
    if t < S_['03_tunnel'] - 0.15: return 'labels'
    if t < T_PUSH: return 'keystone'
    if t < T_CUT3: return 'sheet'
    if t < T_CUT4: return 'court2'
    if t < T_CUT5: return 'denial'
    return 'wide'
def in_void(t): return shot_of(t) not in ('court1', 'court2')

# ======================= places =======================
K0 = np.array([0.35, 0.0, 0.25]); Y0 = PI + 0.42                       # void: faces the camera, turned toward the board (his right)
BOARD_C = K0 + hd.Ry(Y0) @ np.array([0.74, 1.3, 0.1]); BOARD_R = hd.Ry(PI + 0.05)     # beside him (his right = screen-left), facing the camera
KEY_C = np.array([1.08, 1.5, -0.38])                                   # the giant keystone (his left front = screen-right)
HP_C = np.array([0.98, 1.55, -0.05]); RED_C = np.array([-0.42, 1.12, -0.42])   # MAX HP +500 node (his left = screen-right) / tiny +0.5% DAMAGE node (his right)
SHEET_C = np.array([0.82, 2.0, -0.3]); SHEET_W, SHEET_H = 1.05, 0.88
KC = np.array([0.0, 0.0, 3.35])                                        # courtyard: just out of the gate
SK0 = np.array([0.42, 0.0, 2.82]); SK_YAW = ang_to(SK0, KC)            # the tiny skeleton (01 poke)
SK5 = np.array([0.25, 0.0, 2.45]); SK5_YAW = ang_to(SK5, KC)            # (05) further from the gate, he marches up to it
K_GATE = np.array([0.0, 0.0, 7.4])
SKW = K0 + hd.Ry(Y0) @ np.array([-0.2, 0.0, -0.95])                   # (07) the skeleton waits right behind him (at his back, his left)

# ======================= the knight =======================
A_ = body.arm
CALC_L = body.mirror(A_(0.14, -0.1, 0.3, palm=(0, 1, 0.25), pole=(1, -0.6, -0.2), fingers='grip'))
WRITE = dict(r=A_(0.42, 0.12, 0.3, palm=(0, 0, 1), pole=(1, -0.5, -0.4), fingers='pinch'), l=CALC_L, head=(0.55, -0.02, 0.0), twist=0.12,
             face=('determined', dict(press=1.0)), osc=[('lhc', 1, 0.006, 5.0)])
WRITE_LOOK = dict(WRITE, head=(0.1, -0.06, 0.0), face=('determined', dict(press=1.0, look=(0.0, 0.0))))
RAG = dict(r=A_(0.38, 0.36, 0.12, palm=(0, 0, 1), fingers='spread'), l=body.mirror(A_(0.4, 0.3, 0.2, palm=(0, 0, 1), fingers='spread')), lean=-0.25,
           head=(0.0, -0.3, 0.0), face=('shocked', {}), rf=(0.2, 0.3, 0.3), lf=(-0.15, 0.2, -0.3), osc=[('rhc', 1, 0.08, 6.0), ('lhc', 1, -0.08, 6.0)])
POKED = dict(r=A_(0.25, -0.46, 0.06), l=body.mirror(body.REST), head=(0.0, 0.35, 0.0), face=('neutral', dict(eyesR=1.2, eyesL=1.2, browR=0.6, browL=0.6)))
SEE = dict(WRITE, head=(-0.5, -0.15, 0.0), twist=-0.1, face=('neutral', dict(eyesR=1.3, eyesL=1.3, browR=0.9, browL=0.9, open=0.3)))
PUMP = dict(r=A_(0.3, 0.5, 0.15, palm=(-1, 0, 0), fingers='fist'), l=body.mirror(A_(0.3, 0.5, 0.15, palm=(-1, 0, 0), fingers='fist')), lean=-0.1, head=(-0.42, -0.2, 0.0),
            face='laughing', osc=[('rhc', 1, 0.07, 4.0), ('lhc', 1, 0.07, 4.0)])
SLAM = dict(r=A_(0.15, 0.15, 0.6, palm=(0, -0.3, 1), pole=(1, -0.6, -0.2), fingers='fist'), l=body.mirror(A_(0.24, -0.3, 0.05, fingers='fist')), lean=0.18, twist=-0.5,
            head=(-0.5, -0.05, 0.0), face=('determined', {}))
HAPPY = dict(r=A_(0.28, -0.2, 0.25, fingers='fist'), l=body.mirror(A_(0.28, -0.2, 0.25, fingers='fist')), head=(-0.25, -0.12, 0.05), face=('proud', {}),
             osc=[('lean', None, 0.03, 2.0)])
SHEET_LOOK = dict(WRITE, r=A_(0.3, -0.2, 0.25, palm=(0, 0, 1), fingers='pinch'), head=(-0.55, -0.35, 0.0), twist=-0.25, face=('smug', {}))
TAP = dict(SHEET_LOOK, r=A_(0.18, 0.5, 0.42, palm=(0, 0, 1), pole=(1, -0.3, -0.5), fingers='pinch'), face=('smug', dict(smR=1.0, smL=0.6)))
DODGE = dict(SHEET_LOOK, crouch=0.1, side=0.22, lean=0.1, face=('smug', dict(eyesR=0.4, eyesL=0.4)))
MARCH = dict(r=A_(0.27, -0.38, 0.12, fingers='fist'), l=body.mirror(A_(0.27, -0.38, 0.12, fingers='fist')), lean=-0.08, head=(0.0, -0.12, 0.0), face=('proud', {}))
SMUG_STAND = dict(**body.both(A_(0.21, -0.33, 0.0, palm=(-1, -0.2, 0.3), pole=(1, 0.0, -0.8), fingers='relaxed', wrist=(-0.5, 0.0))), lean=-0.1, head=(0.0, 0.18, 0.0), face=('proud', {}))
SHIELD_L = body.mirror(A_(0.32, -0.12, 0.22, palm=(-1, 0, 0.2), pole=(1, -0.5, -0.3), fingers='fist'))
STARE = dict(r=body.REST, l=SHIELD_L, head=(-0.62, -0.05, 0.0), twist=-0.15, face=('deadpan', dict(smR=-0.6, smL=-0.6, browR=-0.4, browL=-0.4, eyesR=0.45, eyesL=0.45)))
NO = dict(STARE, osc=[('head', 0, 0.35, 3.2)], face=('angry', dict(teeth=0.0, open=0.0, sm=-0.6)))
BLAME = dict(r=A_(0.3, 0.45, 0.1, palm=(-1, 0, 0), fingers='fist'), l=SHIELD_L, head=(0.0, -0.45, 0.0), face=('angry', {}), osc=[('rhc', 1, 0.04, 6.0)])
FLING = dict(r=body.REST, l=body.mirror(A_(0.6, 0.2, -0.05, palm=(0, -1, 0), pole=(1, -0.3, -0.3), fingers='open')), twist=0.45, lean=0.05, head=(-0.4, 0.0, 0.0), face=('angry', {}))
HUNT = dict(r=A_(0.3, -0.15, 0.3, fingers='point'), l=body.mirror(body.REST), head=(0.55, 0.25, 0.0), twist=0.3, lean=0.15, face=('determined', {}))
CLICK = dict(HUNT, r=A_(0.38, -0.12, 0.48, palm=(0, -1, 0.3), fingers='point'), face=('smug', dict(smR=1.0, smL=1.0)))
KPERF = body.Performer(KS, [(-5.0, WRITE), (T_CUT1 - 0.05, POKED, dict(blend=0.05)), (T_HIT1, RAG, dict(blend=0.1)), (T_CUT2, WRITE, dict(blend=0.05)),
                            (T_SEE, SEE, dict(blend=0.3)), (T_PUMP, PUMP, dict(blend=0.22)), (T_SLAM - 0.15, SLAM, dict(blend=0.15)), (T_SLAM + 0.35, HAPPY, dict(blend=0.4)),
                            (T_PUSH - 0.1, SHEET_LOOK, dict(blend=0.4)), (T_TAP - 0.25, TAP, dict(blend=0.25)), (T_TAP + 0.35, SHEET_LOOK, dict(blend=0.3)),
                            (T_DODGE, DODGE, dict(blend=0.18)), (T_DODGE + 0.35, SHEET_LOOK, dict(blend=0.3)),
                            (T_CUT3, MARCH, dict(blend=0.05)), (T_STOP, SMUG_STAND, dict(blend=0.4)), (T_HIT2, RAG, dict(blend=0.08)),
                            (T_CUT4, STARE, dict(blend=0.05)), (T_NO, NO, dict(blend=0.2)), (T_BLAME, BLAME, dict(blend=0.25)), (T_THROW - 0.25, FLING, dict(blend=0.2)),
                            (T_HUNT, HUNT, dict(blend=0.35)), (T_CLICK - 0.2, CLICK, dict(blend=0.18)), (T_CLICK + 0.3, HUNT, dict(blend=0.3)),
                            (T_CUT5, WRITE, dict(blend=0.05))], seed=21)
def march_pos(t):
    """05: from inside the gate to KC (walk), then stands"""
    u = seg01(t, T_CUT3 - 0.6, T_STOP); d = float(np.linalg.norm(KC - K_GATE)); p = K_GATE + (KC - K_GATE) * u
    return p, d * u, u < 1.0
RAG_SPIN = 9.0
def ragdoll(Q, P, t, t0, base, dir_, up=4.2, fwd=5.5):
    """the knight flies off spinning: faces rotated about the pelvis, thrown along dir_ (world) with gravity"""
    e = max(0.0, t - t0); piv = np.asarray(P['_pel'], float)
    off = nz(dir_) * fwd * e + np.array([0, up * e - 4.9 * e * e, 0]); off[1] = max(off[1], -0.6)
    ax = nz(np.cross(nz(dir_), [0, 1.0, 0])); ang = RAG_SPIN * e
    c, s = math.cos(ang), math.sin(ang); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]]); Rr = np.eye(3) + s * K + (1 - c) * K @ K
    xform(Q, lambda p: tuple(piv + Rr @ (np.asarray(p, float) - piv) + off)); return piv + off
def kstate(t):
    sh = shot_of(t); P = KPERF.at(t)
    if sh == 'court1': P['base'] = tuple(KC); P['yaw'] = PI + 0.1
    elif sh == 'court2':
        p, dist, mv = march_pos(t)
        if mv: P = KPERF.at(t, walk=dist * PI / (2 * 0.34), stride=0.34, walk_w=1.0)
        P['base'] = tuple(p); P['yaw'] = PI + 0.05
    else:
        yaw = Y0
        if sh == 'keystone':
            yaw = angl(Y0, ang_to(K0, KEY_C) + 0.55, sm(seg01(t, T_SEE, T_SEE + 0.45)))
            P['base'] = tuple(K0 + (KEY_C * np.array([1, 0, 1]) - K0) * 0.28 * sm(seg01(t, T_PUMP + 0.2, T_SLAM - 0.05)))
        if sh == 'denial': yaw = PI + 0.1
        if sh == 'wide': yaw = ang_to(K0, BOARD_C) * 0.0 + Y0
        if sh != 'keystone': P['base'] = tuple(K0)
        P['yaw'] = yaw
        if sh == 'sheet' and T_DODGE <= t < T_DODGE + 0.55:                    # the dorky side-hop
            u = seg01(t, T_DODGE, T_DODGE + 0.55); hop = math.sin(PI * u)
            P['base'] = tuple(K0 + hd.Ry(yaw) @ np.array([0.32 * hop, 0.1 * hop, 0.0]))
    P['cape_t'] = t
    if sh == 'keystone' and T_SLAM - 0.2 <= t < T_SLAM + 0.3:                 # the fist lands on the keystone's surface
        w = sm(seg01(t, T_SLAM - 0.2, T_SLAM - 0.02)) * (1 - sm(seg01(t, T_SLAM + 0.1, T_SLAM + 0.3)))
        set_hand(KS, P, 'r', KEY_C + nz(np.asarray(P['base'], float) + np.array([0, 1.4, 0]) - KEY_C) * 0.36, w, 'fist')
    if sh in ('hook', 'labels', 'wide') or (sh == 'keystone' and t < T_SEE):     # the chalk hand scribbles on the board surface
        w = 1.0 if sh != 'keystone' else 1 - sm(seg01(t, T_SEE - 0.25, T_SEE))
        set_hand(KS, P, 'r', scribble_pt(t), w, 'pinch')
    return P
def scribble_pt(t):
    """a furious zig-zag over the board surface (local x right, y up)"""
    x = -0.18 + 0.32 * ((t * 0.55) % 1.0) + 0.03 * math.sin(t * 31); y = 0.12 - 0.22 * ((t * 0.18) % 1.0) + 0.04 * math.sin(t * 23 + 1.3)
    return BOARD_C + BOARD_R @ np.array([x, y, 0.04])
def knight_faces(t):
    P = kstate(t); sh = shot_of(t); Q = knight_q(P); X = {}
    Q += glasses(P)
    if sh in ('hook', 'labels', 'keystone', 'sheet', 'wide'):
        gl = 1.0 if sh != 'keystone' or t < T_PUMP - 0.1 else 0.0
        if gl > 0:
            CQ, tip = chalk(grip_pt(P, 'r', 0.05, 0.0), P['_rdir'] * 0.4 + P['_rpalm'] * 0.6); Q += CQ; X['chalk'] = tip
        if sh != 'keystone' or t < T_PUMP - 0.1:                                 # the calculator rests on the left palm
            g = grip_pt(P, 'l', 0.04, 0.03); Rl = np.column_stack([nz(np.cross(P['_ldir'], P['_lpalm'])), nz(P['_ldir']), nz(P['_lpalm'])])
            Q += calculator(g + P['_lpalm'] * 0.02, Rl)
    if sh == 'denial' and t < T_THROW:                                          # the shield on his left forearm
        g = grip_pt(P, 'l', 0.0, 0.0); Rs = np.column_stack([nz(np.cross(P['_ldir'], [0, 1.0, 0])), [0, 1.0, 0], nz(-np.cross(nz(np.cross(P['_ldir'], [0, 1.0, 0])), [0, 1.0, 0]))])
        Q += iron_shield(g + nz(P['_lpalm']) * -0.06, hd.Ry(P['yaw']) @ hd.Ry(-0.4), 0.95)
    if sh == 'court1' and t >= T_HIT1: X['rag'] = ragdoll(Q, P, t, T_HIT1, KC, np.array([-1.0, 0.0, 0.35]), up=4.0, fwd=4.6)
    if sh == 'court2' and t >= T_HIT2: X['rag'] = ragdoll(Q, P, t, T_HIT2, KC, np.array([-1.0, 0.0, 0.6]), up=4.6, fwd=4.2)
    if sh == 'court2': Q += aura_rings(np.asarray(P['base']), t, sm(seg01(t, T_CUT3, T_CUT3 + 0.4)) * (1 - seg01(t, T_HIT2, T_HIT2 + 0.15)))
    return Q, P, X
def shield_flight(t):
    """06: flung off his left arm out over the rim, spinning, falling into the void"""
    P = kstate(T_THROW); knight_q(P); g = grip_pt(P, 'l', 0.0, 0.0); e = t - T_THROW
    d = nz(np.array([0.75, 0.0, 1.0])); p = g + d * 4.0 * e + np.array([0, 2.2 * e - 4.9 * e * e, 0]); return p, hd.Ry(e * 7) @ hd.Rx(e * 5)

# ======================= the skeleton =======================
def skel_faces(t):
    sh = shot_of(t)
    if sh == 'court1':
        poke = seg01(t, T_POKE - 0.22, T_POKE + 0.12); return mini_skeleton(SK0, SK_YAW, t, poke=poke)
    if sh == 'court2':
        sn = seg01(t, T_SNEEZE - 0.6, T_SNEEZE + 0.15); Q, hp, head = mini_skeleton(SK5, SK5_YAW, t, sneeze=sn, pebble_in_hand=t < T_SNEEZE)
        if T_SNEEZE <= t < T_HIT2:                                              # the pebble flies to his chest
            P = kstate(t); knight_q(P); tgt = np.asarray(P['_chest'], float) + np.array([0, 0.05, 0]); u = seg01(t, T_SNEEZE, T_HIT2)
            p = hp + (tgt - hp) * u + np.array([0, 0.25 * math.sin(PI * u), 0]); Q += pebble(p, 0.055)
        return Q, hp, head
    if sh == 'wide':
        return mini_skeleton(SKW, ang_to(SKW, K0), t, look=0.15 * math.sin(t * 0.7))
    return [], None, None

# ======================= camera =======================
SH_HOOK = shot((0.2, 1.5, -1.75), (-0.08, 1.42, 0.6), 52, 0.012, 0.02)
SH_C1 = shot((0.55, 1.25, 1.45), (-0.1, 1.05, 3.4), 54, 0.0, 0.015)
SH_LBL0 = shot((2.6, 3.6, -6.2), (0.3, 2.2, 1.5), 72, 0.0, 0.0)
SH_LBL1 = shot((0.75, 2.05, -2.35), (-0.25, 2.0, 0.4), 52, 0.01, 0.0)
SH_LBL2 = shot((-0.2, 1.95, -2.3), (1.05, 1.95, 0.4), 52, 0.01, 0.02)
SH_KEY = shot((-0.55, 1.55, -2.05), (0.75, 1.45, 0.1), 54, 0.006, 0.02)
SH_SHEET = shot((0.12, 1.62, -2.15), (0.55, 1.68, 0.0), 54, 0.01, 0.01)
SH_C2 = shot((-1.55, 1.1, 0.45), (0.38, 1.2, 4.2), 56, 0.012, 0.02)
SH_DEN = shot((0.3, 1.5, -2.25), (0.3, 1.38, 0.4), 56, 0.008, 0.02)
SH_WIDE = shot((0.35, 1.45, -2.55), (0.0, 1.25, 0.6), 56, 0.006, 0.02)
CAM = CamPath([(0, 0, SH_HOOK), (T_CUT1, T_CUT1 + 0.001, SH_C1), (T_CUT2, T_CUT2 + 0.001, SH_LBL0), (T_CUT2 + 0.05, T_CUT2 + 0.55, SH_LBL1),
               (T_LBL_B[0] - 0.3, T_LBL_B[0] + 0.15, SH_LBL2), (S_['03_tunnel'] - 0.15, S_['03_tunnel'] + 0.35, SH_KEY), (T_PUSH, T_PUSH + 0.45, SH_SHEET),
               (T_CUT3, T_CUT3 + 0.001, SH_C2), (T_CUT4, T_CUT4 + 0.001, SH_DEN), (T_CUT5, T_CUT5 + 0.001, SH_WIDE)])
def cam_at(t):
    sh = CAM(t)
    for t0, amp in ((T_HIT1, 0.07), (T_HIT2, 0.09), (T_SLAM, 0.04)):
        if t0 <= t < t0 + 0.4:
            k = 1 - seg01(t, t0, t0 + 0.4); c = np.array(sh['cam']) + np.array([amp * math.sin(t * 83), amp * math.cos(t * 71), 0]) * k; sh = dict(sh, cam=tuple(c))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=SV.FOG); RND_C = Renderer(W, H, fog=SC.FOG)
def key_k(t):
    """keystone brightness: idle glow -> blazing after the slam"""
    return 0.85 + 0.15 * math.sin(t * 5) if t < T_SLAM else 1.3
def render3d(t, cam=None):
    sh = cam or cam_at(t); st = shot_of(t); KQ, KP, KX = knight_faces(t); SQ, sp, shd = skel_faces(t); X = dict(KX)
    if in_void(t):
        bk = 1.0 if (st == 'keystone' and t >= T_BEACON) else 0.0
        layers = [SV.static(), SV.dynamic(t, bk, rise=sm(seg01(t, T_BEACON - 0.3, T_BEACON)) if st == 'keystone' else 0.0), SV.pulse_nodes(t), KQ, SQ]; L = SV.lights(t, bk) + [((sh['cam'][0], sh['cam'][1] + 1.0, sh['cam'][2]), (200, 210, 255), 0.9)]
        if st in ('hook', 'labels', 'wide', 'keystone'):
            BQ, bc = equation_board(BOARD_C, BOARD_R, t, 6 + int(max(0.0, t if st != 'wide' else t - T_CUT5 + 10) * 9), w=0.78, h=0.58, alpha=1.0 if st != 'keystone' else 1 - seg01(t, T_SEE, T_SEE + 0.3))
            layers.append(BQ); L.append((tuple(BOARD_C), (120, 220, 255), 1.4))
        if st == 'keystone':
            k = key_k(t); layers.append(SV.node(KEY_C, 0.34, (255, 206, 70), k, spin=t * 1.5)); L.append((tuple(KEY_C), (255, 200, 90), 2.5 * k))
            if t >= T_SLAM: layers += [FX.shock_ring(t, T_SLAM, KEY_C - np.array([0, 1.5, 0]), life=0.6, r0=0.2, r1=2.6, col=(255, 220, 120)),
                                       FX.sparks(t, T_SLAM, KEY_C, life=0.6, n=18, r=1.0, seed=3)]
        if st == 'denial':
            hk = 1.0 + 0.12 * math.sin(t * 4); layers.append(SV.node(HP_C, 0.3, (90, 255, 110), hk, spin=t * 0.8)); L.append((tuple(HP_C), (90, 255, 120), 2.4))
            rk = 1.3 if t >= T_CLICK else 0.75; layers.append(SV.node(RED_C, 0.07, (255, 60, 60), rk, spin=t * 2, ring=t >= T_CLICK)); L.append((tuple(RED_C), (255, 60, 60), 0.6 + 1.2 * (t >= T_CLICK)))
            if t < T_CUT4 + 0.7: layers.append(FX.pillar(t, T_CUT4, K0, life=0.9, r=0.6, h=5.0, col=(200, 240, 255)))
            if t >= T_THROW: p, R_ = shield_flight(t); layers.append(iron_shield(p, R_, 0.95))
            if t >= T_CLICK: layers.append(FX.sparks(t, T_CLICK, RED_C, life=0.4, n=10, r=0.35, seed=5, hot=(255, 200, 200), cool=(255, 60, 60)))
        if st == 'sheet': layers.append(holo_frame(t)); L.append((tuple(SHEET_C), (110, 200, 255), 1.6))
        fr = Frame3D(RND, sh, layers, L, fog=SV.FOG_RANGE, ambient=SV.AMBIENT)
    else:
        layers = [SC.static(), SC.dynamic(t), KQ, SQ]; L = SC.lights(t)
        th = T_HIT1 if st == 'court1' else T_HIT2
        if t >= th:
            c = np.asarray(X.get('rag', KC + np.array([0, 1.0, 0])), float)
            layers += [FX.sparks(t, th, KC + np.array([0, 1.1, 0]), life=0.5, n=20, r=1.2, seed=7), FX.puff(t, th, KC + np.array([0, 1.0, 0]), life=0.6, n=10, r=0.45, col=(255, 220, 160), seed=8)]
            if st == 'court2': layers.append(FX.shock_ring(t, th, KC, life=0.6, r0=0.3, r1=3.2, col=(255, 230, 160)))
            L.append((tuple(KC + np.array([0, 1.2, 0])), (255, 200, 120), 6.0 * math.exp(-(t - th) * 5)))
        if st == 'court2' and T_SNEEZE <= t < T_SNEEZE + 0.6 and shd is not None:
            layers.append(FX.puff(t, T_SNEEZE, np.asarray(shd) + np.array([0, -0.05, 0.12]), life=0.5, n=10, r=0.25, col=(240, 240, 230), seed=9))
        fr = Frame3D(RND_C, sh, layers, L, fog=SC.FOG_RANGE, ambient=SC.AMBIENT)
    fr.KP, fr.SK, fr.X, fr.st = KP, shd, X, st
    return fr
SHEET_R = hd.Ry(ang_to(SHEET_C, np.array(SH_SHEET['cam'])))
def holo_frame(t):
    """the build planner hologram: a thin cyan frame + navy back plate (the text is a decal); faces the push-in camera"""
    a = sm(seg01(t, T_PUSH - 0.2, T_PUSH + 0.15)); R = SHEET_R; c = SHEET_C; w, h = SHEET_W / 2 * a, SHEET_H / 2
    def L(x, y, z=0.0): return c + R @ np.array([x, y, z])
    Q = [kit.q([L(-w, h, -0.01), L(w, h, -0.01), L(w, -h, -0.01), L(-w, -h, -0.01)][::-1], (14, 26, 70), emit=True)]
    b = 0.025
    for (x0, x1, y0, y1) in ((-w, w, h - b, h), (-w, w, -h, -h + b), (-w, -w + b, -h, h), (w - b, w, -h, h)):
        Q.append(kit.q([L(x0, y1), L(x1, y1), L(x1, y0), L(x0, y0)][::-1], (110, 236, 255), emit=True))
    return Q
def sheet_corners():
    R = SHEET_R; c = SHEET_C; w, h = SHEET_W / 2 - 0.04, SHEET_H / 2 - 0.04
    return [c + R @ np.array(p) for p in ((w, h, 0.004), (-w, h, 0.004), (-w, -h, 0.004), (w, -h, 0.004))]

# ======================= decals (labels / sheet / keystone / HP node) =======================
def tag_tex(rows, w, h, col=(120, 240, 255), bg=(8, 20, 56), edge=(110, 236, 255)):
    im = Image.new('RGBA', (w, h), bg + (225,)); d = ImageDraw.Draw(im); d.rectangle([0, 0, w - 1, h - 1], outline=edge + (255,), width=3)
    y = (h - sum(7 * sc + 6 for _, _, sc in rows) + 6) // 2
    for s, c_, sc in rows:
        x = (w - font.width(s, sc)) // 2; font.text(d, s, x + sc // 2 + 1, y + sc // 2 + 1, (0, 0, 0, 255), sc, None); font.text(d, s, x, y, c_ + (255,), sc, None); y += 7 * sc + 6
    return im
LBL_A = (np.array([-0.05, 2.45, -0.6]), tag_tex([('+0.8% DMG', (120, 240, 255), 3), ('ON TUESDAYS', (255, 226, 120), 3)], 220, 76))
LBL_B = (np.array([0.98, 2.42, -0.5]), tag_tex([('+1.2% CRIT', (120, 240, 255), 3), ('IF WET', (255, 226, 120), 3)], 190, 76))
KEY_TEX = tag_tex([('+400% DPS', (255, 214, 80), 3), ('-80% MAX HP', (255, 70, 60), 3)], 210, 76, edge=(255, 206, 80), bg=(40, 26, 6))
HP_TEX = tag_tex([('MAX HP', (130, 255, 140), 3), ('+500', (130, 255, 140), 4)], 150, 84, edge=(100, 255, 120), bg=(8, 40, 16))
RED_TEX = tag_tex([('+0.5%', (255, 120, 110), 2), ('DAMAGE', (255, 120, 110), 2)], 96, 52, edge=(255, 70, 60), bg=(50, 8, 8))
LVL_TEX = tag_tex([('LVL 1', (255, 240, 200), 2)], 84, 34, edge=(200, 190, 160), bg=(40, 30, 20))
def sheet_tex():
    w, h = 360, 300; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    g = np.linspace(0, 1, h)[:, None, None]; grad = (np.array([40, 62, 190]) * (1 - g) + np.array([10, 16, 84]) * g).repeat(w, 1).astype(np.uint8)
    im.paste(Image.fromarray(np.dstack([grad, np.full(grad.shape[:2], 236, np.uint8)]), 'RGBA'), (0, 0))
    d.rectangle([2, 2, w - 3, h - 3], outline=(230, 232, 245, 255), width=4)
    rows = [('MY "META" BUILD', (255, 226, 110), 3, 18), ('DPS: 4.2M (ON DUMMY)', WHT, 3, 76), ('MAX HP: 14', (255, 90, 80), 3, 122), ('RESISTS: -60%', (255, 90, 80), 3, 168),
            ('PLAN: DON\'T GET HIT', (130, 255, 150), 3, 232)]
    d.line([(20, 56), (w - 20, 56)], fill=(255, 226, 110, 255), width=3)
    for s, col, sc, y in rows:
        x = 22 if y > 40 else (w - font.width(s, sc)) // 2
        font.text(d, s, x + 2, y + 2, (4, 6, 40, 255), sc, None); font.text(d, s, x, y, col + (255,), sc, None)
    return im
SHEET_TEX = sheet_tex()
def billboard(c, w, h, fr):
    """corners (TL TR BR BL) of a w x h plate at c facing the camera (upright)"""
    n = nz(np.asarray(fr.sh['cam'], float) - c); n[1] = 0; n = nz(n); return kit.plate(c, n, w, h)
def DECALS_(fr, t):
    D_ = []; st = fr.st
    if st == 'court1' or st == 'court2': D_ += [kit_decal(d) for d in SC.DECALS]
    if st == 'labels':
        for (c, tex), (a, b) in ((LBL_A, T_LBL_A), (LBL_B, T_LBL_B)):
            if a <= t < b: D_.append((billboard(c, 1.25, 0.43, fr), tex, dict(light=False, front=None, alpha=min(1.0, (t - a) / 0.12))))
    if st == 'keystone': D_.append((billboard(KEY_C + np.array([0.0, 0.66, 0.0]), 1.0, 0.36, fr), KEY_TEX, dict(light=False, front=None)))
    if st == 'denial':
        D_.append((billboard(HP_C + np.array([0.0, 0.62, 0.0]), 0.62, 0.35, fr), HP_TEX, dict(light=False, front=None)))
        D_.append((billboard(RED_C + np.array([0.0, 0.24, 0.0]), 0.3, 0.16, fr), RED_TEX, dict(light=False, front=None)))
    if st == 'sheet' and t >= T_PUSH + 0.1: D_.append((sheet_corners(), SHEET_TEX, dict(light=False, front=None, alpha=min(1.0, (t - T_PUSH - 0.1) / 0.15))))
    if st == 'wide' and fr.SK is not None: D_.append((billboard(np.asarray(fr.SK) + np.array([0, 0.3, 0]), 0.36, 0.15, fr), LVL_TEX, dict(light=False, front=None)))
    return D_

# ======================= 2D =======================
TITLE_T = BigText([[('3-HOUR BUILD.', (255, 226, 70))], [('INSTANT DEATH.', (255, 52, 44))]], 0.0, TITLE_T1, 0.14, sc=9, pop=False, gap=16)   # yellow: cyan vanished on the cyan web
QUESTION = ChoiceStack('YOU GOT ONE-SHOTTED:', ['ADD MORE DAMAGE', 'BUILD ACTUAL HP'], Q_T0, 1e9, y0=0.10, y1=0.25)   # v2 (19 Dec): 3 stacked rows, ~1.7x font
SUBS = voice_subs(SLUG, VOICE, hil=('one-shotted', 'skeleton', 'phd', 'glass', 'cannon', 'deletes', 'defensive', 'million', 'genius', 'fourteen', 'dodge',
                                    'hundred', 'two', 'sneezes', 'health', 'no', 'shield', 'damage', 'tweak', 'another'),
                  line_y={'01_hook': 0.74, '02_question': 0.76, '03_tunnel': 0.77, '04_sheet': 0.77, '05_sneeze': 0.77, '06_denial': 0.77, '07_loop': 0.77})
def dmg_pop(cv, t, fr, t0, t1, s='-9999', sc=6, x1=None, y=None):
    if not (t0 <= t < t1): return
    u = seg01(t, t0, t0 + 0.12); w = font.width(s, sc)
    x = int(CW * 0.5 - w / 2 + CW * 0.12) if x1 is None else int(CW * x1 - w); y = int(CH * (0.33 if y is None else y) - 20 * sm(seg01(t, t0, t1)))
    cv.ot(s, x, y, (255, 40, 30) if int(t * 10) % 2 else (255, 230, 80), sc, o=2); cv.boxes.append(('-9999', (x / CW, y / CH, (x + w) / CW, (y + 7 * sc) / CH)))
def hud5(cv, t, fr):
    if not (HUD5[0] <= t < HUD5[1]): return
    a = sm(seg01(t, HUD5[0], HUD5[0] + 0.12))
    if a < 0.05: return
    x0, y0 = int(CW * 0.05), int(CH * 0.065); w, h = 186, 62
    ps1_panel(cv.d, x0, y0, x0 + w, y0 + h)
    cv.ot('NODES: 1,498', x0 + 12, y0 + 10, (120, 240, 255), 2, o=1)
    if t < T_HIT2 + 0.1: dn, col = 'DEATHS: 4', WHT
    elif t < T_HIT2 + 0.9: dn, col = 'DEATHS: 4 -> 6', (255, 200, 80) if int(t * 8) % 2 else (255, 80, 60)
    else: dn, col = 'DEATHS: 6', (255, 80, 60)
    cv.ot(dn, x0 + 12, y0 + 36, col, 2, o=1)
    cv.used = True; cv.boxes.append(('05 HUD', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
    if fr.SK is not None and t < T_HIT2 + 0.4:                                   # the nameplate above the skeleton
        b1 = label_at(cv, fr, np.asarray(fr.SK) + np.array([0, 0.36, 0]), 'LVL 1', (255, 236, 200), 2, dy=-16, name='LVL 1 tag', ymin=0.2)
        b2 = label_at(cv, fr, np.asarray(fr.SK) + np.array([0, 0.36, 0]), 'SKELETON', (255, 236, 200), 2, name='LVL 1 tag', ymin=0.2)
    if t >= T_HIT2: dmg_pop(cv, t, fr, T_HIT2, HUD5[1], '-9999 HP', 5)
def ui(t, fr):
    cv = Canvas(); st = fr.st
    if st == 'court1': dmg_pop(cv, t, fr, T_HIT1, T_CUT2, '-9999', 6, x1=0.95, y=0.15)          # top right: the ragdoll flies off to the left
    if st == 'court2': hud5(cv, t, fr)
    return cv
def flash(arr, t):
    for t0, dur, col, k in ((T_CUT2 - 0.02, 0.1, (255, 255, 255), 0.35), (T_HIT1, 0.08, (255, 240, 200), 0.6), (T_HIT2, 0.1, (255, 240, 200), 0.7), (T_CUT4, 0.25, (230, 245, 255), 0.85),
                            (T_SLAM, 0.12, (255, 220, 120), 0.45), (T_CUT3, 0.08, (255, 255, 255), 0.3)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if T_CUT2 <= t < T_CUT2 + 0.5: arr = FX.speed_lines(arr, t, 1 - seg01(t, T_CUT2, T_CUT2 + 0.5), cy=0.42, col=(150, 230, 255))
    if T_PUMP <= t < T_SLAM + 0.5: arr = FX.speed_lines(arr, t, 0.5 * win(t, T_PUMP, T_SLAM + 0.5, 0.15), cx=0.3, cy=0.45, col=(255, 220, 120))
    return arr
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    arr = flash(arr, t); arr = ui(t, fr).apply(arr); arr = TITLE_T.apply(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    return arr
def thumbnail(out):
    """spoiler-free: the glasses knight scribbling in front of the giant web (no skeleton, no death)"""
    cam = shot((0.15, 1.55, -1.45), (0.0, 1.55, 0.6), 54)
    return make_thumb(sys.modules[__name__], 0.6, [[('3 HOURS OF', (255, 255, 255))], [('SKILL TREE MATH', (255, 226, 70))]], out, sc=10, y=0.22, cam=cam)
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if TITLE_T.on(t): boxes.append(('hook text', TITLE_T.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    for c, tex, kw in DECALS_(fr, t):
        pr = [fr.proj(p) for p in c]
        if all(p is not None for p in pr):
            xs = [p[0] / W for p in pr]; ys = [p[1] / H for p in pr]; boxes.append(('3D plate', (max(0, min(xs)), max(0, min(ys)), min(1, max(xs)), min(1, max(ys)))))
    heads = [('knight', head_c(fr.KP), 0.2)]
    if fr.SK is not None: heads.append(('skeleton', np.asarray(fr.SK), 0.1))
    near = [('knight', knight_q(dict(fr.KP)))]
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.45)
def JUMP_ACTORS():
    def kn(t): P = kstate(t); knight_q(P); return P
    return {'knight': kn}
JUMP_ALLOW = [(T_CUT1 - 0.1, T_CUT1 + 0.1), (T_CUT2 - 0.1, T_CUT2 + 0.1), (T_CUT3 - 0.1, T_CUT3 + 0.1), (T_CUT4 - 0.1, T_CUT4 + 0.1), (T_CUT5 - 0.1, T_CUT5 + 0.1),
              (T_HIT1 - 0.05, T_CUT2), (T_HIT2 - 0.05, T_CUT4), (T_SLAM - 0.2, T_SLAM + 0.1), (T_THROW - 0.3, T_THROW + 0.1), (T_DODGE, T_DODGE + 0.6)]

# ======================= audio =======================
def build_sting(path):
    """0.0 s: a punchy retro node-activate BLIP + bass hit + chalk scratch (all ~20 dB down by 0.08 s, the 'Th' of 'Three' at 0.08 s)"""
    m = Mix(0.3, (), seed=11)
    m.thud(0.0, 52, 0.45, 0.16, 901); m.put('fx', sfx.impact(0.14, 110, 45, 902), 0.0, 0.25)
    m.tone(0.0, 84, 0.12, 0.09, 'sq', duty=0.25, dec=30); m.tone(0.035, 91, 0.1, 0.07, 'sq', duty=0.25, dec=35)
    m.nb(0.0, 0.12, 2500, 9000, 0.07, 903, shape=1)                                         # chalk scrape
    tt = np.arange(m.n) / SR; env = np.where(tt < 0.03, 1.0, np.exp(-(tt - 0.03) * 36))
    for k in ('bed', 'mus', 'fx', 'ui'): setattr(m, k, getattr(m, k) * env)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def build_audio(path):
    m = Mix(DUR, (), seed=7); rng = np.random.default_rng(5); n = m.n
    void = np.array([in_void(i / 100.0) for i in range(int(DUR * 100) + 2)])
    def gate(x, vd=True):
        g = np.repeat(void if vd else ~void, SR // 100)[:n].astype(float); k = int(0.03 * SR); g = np.convolve(g, np.ones(k) / k, 'same'); return x * g
    hum = m.lowpass_long(rng.normal(0, 1, n), 40, 180) * 0.02 + np.sin(2 * np.pi * 55 * m.t) * 0.004 + np.sin(2 * np.pi * 82.5 * m.t) * 0.003   # void hum (filtered)
    m.bed += gate(hum, True)
    wind = m.lowpass_long(rng.normal(0, 1, n), 150, 900) * 0.012                              # courtyard breeze (band-limited)
    m.bed += gate(wind, False)
    # chalk scribbles while he writes (hook, labels, wide)
    for a, b in ((0.0, T_CUT1), (T_CUT2, S_['03_tunnel'] - 0.2), (T_CUT5, DUR)):
        tt = a + 0.02
        while tt < b - 0.05:
            d = rng.uniform(0.06, 0.14); m.nb(tt, d, 2200, 7000, 0.022, int(tt * 1000), shape=1); tt += d + rng.uniform(0.01, 0.05)
        for k in range(int((b - a) * 2.5)): m.tick(a + 0.15 + k * 0.4 + rng.uniform(0, 0.1), 0.02, 2600)          # calculator taps
    # node chimes in the void (soft, pentatonic)
    for k in range(int(DUR * 2)):
        t0 = rng.uniform(0, DUR)
        if in_void(t0): m.tone(t0, int(rng.choice([79, 81, 84, 86, 88, 91])), 0.5, 0.008, 'tri', dec=5, buf='mus')
    # nerdy plucky groove (void scenes)
    BPM = 116; bt = 60 / BPM; line = [57, 0, 64, 60, 62, 0, 64, 67]
    k = 0; tt = 0.05
    while tt < DUR:
        if in_void(tt) and not (T_SLAM <= tt < T_SLAM + 0.5):
            mi = line[k % 8]
            if mi: m.tone(tt, mi, bt * 0.32, 0.03, 'sq', duty=0.25, dec=9, buf='mus')
            if k % 4 == 0: m.tone(tt, 45, bt * 0.6, 0.035, 'tri', dec=4, buf='mus')
        k += 1; tt += bt / 2
    # 01B: poke + explosion
    m.tone(T_POKE, 96, 0.05, 0.03, 'sq', duty=0.25, dec=40)                                     # tiny pathetic plink
    m.put('fx', sfx.impact(0.9, 80, 32, 31), T_HIT1, 0.35); m.thud(T_HIT1, 45, 0.45, 0.6, 32); m.put('fx', sfx.boom(1.2, 33), T_HIT1, 0.12)
    for k, mi in enumerate((72, 67, 63, 60)): m.tone(T_HIT1 + 0.15 + k * 0.11, mi, 0.2, 0.035, 'sq', duty=0.5, dec=6, buf='ui')   # retro death chime
    m.whoosh(T_HIT1 + 0.05, 0.6, 0.07, 34, 300, 2500)
    # 02: zoom back + menu blips past the labels
    m.put('fx', sfx.whoosh(0.4, 400, 3600, 35), T_CUT2 - 0.1, 0.08)
    for k in range(10): m.blip(T_CUT2 + 0.3 + k * 0.29, 0.03, 84 + (k % 3) * 3)
    # 03: power-up chord at the slam + ignored warning beeps
    m.put('fx', sfx.level_up(1.4, 36), T_SLAM - 0.05, 0.07); m.thud(T_SLAM, 60, 0.35, 0.4, 37)
    for k, mi in enumerate((60, 64, 67, 72, 76)): m.tone(T_SLAM + k * 0.05, mi, 0.9, 0.025, 'saw', dec=2.5, buf='mus')
    tt = T_BEACON
    while tt < T_PUSH - 0.1: m.tone(tt, 81, 0.12, 0.03, 'sq', duty=0.5, dec=2, buf='ui'); tt += 0.36                        # beep (ignored)
    # 04: spreadsheet calc beeps + smug pencil tap + dodge
    m.tone(T_PUSH + 0.2, 84, 0.06, 0.04, 'sq', dec=30, buf='ui'); m.tone(T_PUSH + 0.27, 88, 0.06, 0.04, 'sq', dec=30, buf='ui')
    for k in range(6): m.tone(T_PUSH + 0.45 + k * 0.09, 90 + (k % 2) * 2, 0.04, 0.018, 'sq', duty=0.25, dec=40, buf='ui')
    m.tick(T_TAP, 0.07, 1500); m.tick(T_TAP + 0.18, 0.05, 1500); m.whoosh(T_DODGE, 0.3, 0.05, 38); m.thud(T_DODGE + 0.5, 140, 0.06, 0.1, 39)
    # 05: buff hum, marching steps, sneeze, pebble, explosion
    hum5 = np.sin(2 * np.pi * 220 * m.T(T_HIT2 - T_CUT3)) * 0.5 + np.sin(2 * np.pi * 330 * m.T(T_HIT2 - T_CUT3)) * 0.3
    hum5 *= (0.6 + 0.4 * np.sin(2 * np.pi * 5 * m.T(T_HIT2 - T_CUT3))); m.put('mus', hum5 * np.minimum(1, m.T(T_HIT2 - T_CUT3) / 0.3), T_CUT3, 0.018)
    for k in range(6): m.thud(T_CUT3 + 0.1 + k * 0.36, 120, 0.07, 0.1, 40 + k)
    m.put('fx', sfx.sparkle(1.2, 10, 46), T_CUT3 + 0.1, 0.03)
    s_ = m.T(0.18); m.put('fx', m.bp(m.noise(0.18, 47), 1500, 6000) * np.exp(-s_ * 18) * 0.7 + np.sin(2 * np.pi * 900 * s_) * np.exp(-s_ * 30) * 0.3, T_SNEEZE, 0.06)   # tiny "tchoo"
    m.tone(T_SNEEZE - 0.4, 88, 0.3, 0.012, 'tri', dec=3, glide=0.2, buf='fx')                     # the tiny "ah-" in-breath
    m.tone(T_HIT2 - 0.02, 98, 0.05, 0.03, 'sq', duty=0.25, dec=40)                                # plink
    m.put('fx', sfx.impact(1.0, 70, 28, 48), T_HIT2, 0.42); m.put('fx', sfx.boom(1.6, 49), T_HIT2, 0.18); m.thud(T_HIT2, 40, 0.5, 0.7, 50)
    m.whoosh(T_HIT2 + 0.05, 0.7, 0.08, 51, 250, 2200)
    for k, mi in enumerate((72, 67, 63, 60)): m.tone(T_HIT2 + 0.25 + k * 0.11, mi, 0.2, 0.035, 'sq', duty=0.5, dec=6, buf='ui')
    # 06: respawn chime, shield clatter (falling away), tiny satisfied click
    for k, mi in enumerate((76, 79, 84, 88)): m.tone(T_CUT4 + k * 0.06, mi, 0.5, 0.03, 'tri', dec=4, buf='fx')
    m.put('fx', sfx.magic(0.9, 52), T_CUT4, 0.03)
    m.whoosh(T_THROW, 0.35, 0.07, 53, 400, 3500); m.clank(T_THROW + 0.45, 0.07, 54, 1.0); m.clank(T_THROW + 0.75, 0.035, 55, 1.1); m.clank(T_THROW + 1.0, 0.015, 56, 1.2)
    m.tone(T_CLICK, 93, 0.04, 0.05, 'sq', duty=0.25, dec=40, buf='ui'); m.put('fx', sfx.coin(57, 1.4), T_CLICK + 0.04, 0.025)
    m.tone(T_NO, 40, 0.3, 0.03, 'sq', duty=0.5, dec=6, buf='ui')                                  # "no" buzzer
    # 07: chalk again (above) + cursor blip
    m.menu_tick(Q_T0 + 0.1, 0.05)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'stp', SLUG)
