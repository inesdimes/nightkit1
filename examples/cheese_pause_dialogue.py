"""WHY DO RPG HEROES PAUSE BOSS FIGHTS TO EAT CHEESE? (cheese_pause_dialogue, 21 Dec 2026, Enes's Mon/Tue/Wed A/B/C brief, Monday).
TEST VARIABLE: NO narrator - a 2-character deadpan skit. KNIGHT = Enes clone, brighter (tools/tts/cpd_voice.py); FINAL BOSS = Kokoro am_onyx,
deep + gravel + arena reverb. Speakers are tied to their voices by gestures: the knight's mouth / head / hands move with his speech
envelope; the frozen boss can only move his EYES, which flare with every syllable (and his head + hands once unpaused).
Set: scenes/volcanic_boss_arena (crimson rock + orange lava, green STAFF EXIT) + the cool blue PAUSED grade. Cast: the series knight
(4 HP, hip pouch), Boss Heal's tired final boss (blazing greatsword). Prop: assets/cheese_wheel.
Visual joke without sound: a greatsword frozen 6 inches over his helmet while he sits under it eating 48 cheese wheels; the boss quits.
Baits (CLAUDE.md s.9): "forty-six wheels left" vs CHEESE EATEN: 32 / 48 + the boss's "forty-seven" vs 48x; the backpack menu (1x LIVE HORSE,
HEALTH POTIONS: 0); the blue PS1 choice box; the jab at players who pause to heal.
    python examples/cheese_pause_dialogue.py timings | TEST=0,3.2,12 python examples/cheese_pause_dialogue.py | PART=qa python examples/cheese_pause_dialogue.py
    bash tools/short_final_runner.sh cheese_pause_dialogue cpd"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
from dns_common import ps1_panel, boss_q, boss_world, boss_local, boss_head, big_sword
import scenes.volcanic_boss_arena as VA
from assets.cheese_wheel import cheese_wheel, crumbs, hip_pouch, pouch_pt, axis_R
from nightkit import sfx, fx as FX
import soundfile as _sf

SLUG = 'cheese_pause_dialogue'; TITLE = 'Why do RPG heroes pause boss fights to eat cheese?'
BEATS = [('01_k_hook', 0.05, 2.6, 'frame 0: greatsword mid-swing 6 in over the helmet; palm up at 0.35 -> blue PAUSED freeze', ''),
         ('02_b_cheese', 2.7, 6.9, 'knight sits cross-legged under the frozen blade, giant cheese wheel, CRUNCH; boss eyes dart down', ''),
         ('03_k_math', 7.0, 11.8, 'two-shot: shoves wheels into his face, HP 4 -> 38 -> 72; HUD CHEESE EATEN: 32 / 48', ''),
         ('04_b_keep', 11.9, 16.8, 'blue backpack menu (48x AGED CHEDDAR ... 1x LIVE HORSE, HEALTH POTIONS: 0); boss brow twitches', ''),
         ('05_k_horse', 16.9, 20.0, 'pats the tiny hip pouch, wipes crumbs off the cape, points at the menu; neigh from the pouch', ''),
         ('06_b_horse', 20.1, 21.5, 'boss, broken: Your... horse?', ''),
         ('07_b_quit', 21.6, 26.1, 'last wheel (HP 100 green), UNPAUSE: lava flows; boss drops the sword (CLANG), pinches his nose, trudges to STAFF EXIT', ''),
         ('08_k_back', 26.2, 28.3, 'knight lunges after him swinging his sword', ''),
         ('09_b_come', 28.4, 29.8, 'boss whips round, the sword flies back into his hand, raised over the helmet again (-> frame 0); choice box', '')]
ANCHORS = {'02_b_cheese': 3.0, '03_k_math': 7.1, '04_b_keep': 12.1, '05_k_horse': 17.1, '06_b_horse': 20.62, '07_b_quit': 22.55, '08_k_back': 26.2}
VOICE, DUR = place_voice_tight(SLUG, ANCHORS, gap=0.4, lead=0.08, last_gap=0.3, measure=True)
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
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='NONE - knight (Enes clone, +1.5 st) + boss (Kokoro am_onyx, gravel + reverb), tools/tts/cpd_voice.py'))
S_ = {k: v[0] for k, v in VS_.items()}; E_ = {k: v[1] for k, v in VS_.items()}

# ======================= speech envelopes (who is talking, how loud) =======================
def _env():
    out = {'k': np.zeros(int(DUR * 100) + 40), 'b': np.zeros(int(DUR * 100) + 40)}
    if not VOICE: return out
    rp = json.load(open(os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_report.json'), encoding='utf-8'))
    for c, p in zip(rp['clips'], VOICE):
        y, sr = _sf.read(os.path.join(ROOT, 'projects', SLUG, c['clip'].replace(chr(92), '/'))); y = y if y.ndim == 1 else y.mean(1)
        w = sr // 100; e = np.array([np.sqrt(np.mean(y[i:i + w] ** 2)) for i in range(0, len(y) - w, w)]); e = e / (e.max() + 1e-9)
        e = np.convolve(e, np.ones(4) / 4, 'same'); i0 = int(round(p[1] * 100)); who = 'k' if '_k_' in p[0] else 'b'
        n = min(len(e), len(out[who]) - i0); out[who][i0:i0 + n] = np.maximum(out[who][i0:i0 + n], e[:n])
    return out
ENV = _env()
def talk(who, t): i = int(t * 100); a = ENV[who]; return float(a[i]) if 0 <= i < len(a) else 0.0

# ======================= beats (tied to the spoken words) =======================
T_PAUSE = 0.35
T_SIT = (E_['01_k_hook'] + 0.06, E_['01_k_hook'] + 0.56)
T_CH1 = T_SIT[1] - 0.05                                        # wheel 1 out of the pouch
T_CRUNCH1 = S_['02_b_cheese'] - 0.28
T_DART = S_['02_b_cheese'] + 0.2
T_BITE1b = word_t('02_b_cheese', 'middle', S_['02_b_cheese'] + 2.0)       # a second bite while the boss rants
HUD3 = (S_['03_k_math'] + 0.25, E_['03_k_math'] + 0.9)
T_CHOMP = [word_t('03_k_math', 'health', S_['03_k_math'] + 0.9), word_t('03_k_math', 'wheels', S_['03_k_math'] + 2.5)]
INV = (max(S_['04_b_keep'] + 0.35, HUD3[1] + 0.82), E_['05_k_horse'] + 0.25)
T_TWITCH = (S_['04_b_keep'] + 0.6, E_['04_b_keep'] + 0.6)
T_PAT = S_['05_k_horse'] - 0.05; T_WIPE = word_t('05_k_horse', 'greatswords', S_['05_k_horse'] + 0.8) - 0.1
T_POINT = word_t('05_k_horse', 'and', S_['05_k_horse'] + 1.3) - 0.15
T_NEIGH = E_['05_k_horse'] + 0.04
T_SWALLOW = E_['06_b_horse'] + 0.18
HP100 = (T_SWALLOW + 0.12, S_['07_b_quit'] + 1.1)
T_UNPAUSE = S_['07_b_quit'] - 0.22
T_DROP = T_UNPAUSE + 0.18
T_PINCH = word_t('07_b_quit', 'calling', S_['07_b_quit'] + 0.8) - 0.2
T_TRUDGE = word_t('07_b_quit', 'fight', S_['07_b_quit'] + 2.3) - 0.1
T_STAND = (E_['07_b_quit'] + 0.05, E_['07_b_quit'] + 0.45)
T_LUNGE = S_['08_k_back'] - 0.1
T_WHIP = S_['09_b_come'] - 0.3
Q_T0 = DUR - 3.0
POPUPS = [('hook text', 0.0, 2.6), ('cheese HUD', *HUD3), ('backpack menu', *INV), ('HP 100 / UNPAUSE', *HP100), ('closing question', Q_T0, DUR)]
def paused(t): return T_PAUSE <= t < T_UNPAUSE
def pause_k(t):
    if t < T_PAUSE or t >= T_UNPAUSE + 0.25: return 0.0
    if t < T_PAUSE + 0.06: return seg01(t, T_PAUSE, T_PAUSE + 0.06)
    if t >= T_UNPAUSE: return 1 - seg01(t, T_UNPAUSE, T_UNPAUSE + 0.25)
    return 1.0
def world_t(t):
    """the game clock: stops while PAUSED (lava, flames, embers, the boss)"""
    if t < T_PAUSE: return t
    if t < T_UNPAUSE: return T_PAUSE
    return T_PAUSE + (t - T_UNPAUSE)

# ======================= the knight =======================
A_ = body.arm
K0 = np.array([0.0, 0.0, 2.0]); K_YAW = PI - 0.42                 # faces the lens, turned a little to screen-left; the boss stands behind him
STAND = dict(**body.both(A_(0.25, -0.44, 0.06)), head=(-0.1, -0.05, 0.0), face=('determined', {}))
STOP = dict(r=A_(0.12, 0.42, -0.12, palm=(0, 0.3, -1), pole=(1, -0.4, -0.3), fingers='spread'), l=body.mirror(A_(0.25, -0.42, 0.06)),
            head=(-0.1, -0.12, 0.0), face=('deadpan', dict(eyesR=0.7, eyesL=0.7)))
SIT = dict(crouch=0.0, rf=(-0.13, 0.05, 0.3), lf=(0.13, 0.05, 0.24), rkpole=(1.0, 0.25, 0.5), lkpole=(-1.0, 0.25, 0.5), lean=0.05)
SIT_IDLE = dict(SIT, **body.both(A_(0.2, -0.3, 0.2, fingers='relaxed')), head=(0.0, 0.0, 0.0), face=('neutral', {}))
HOLD = dict(SIT, r=A_(0.16, -0.05, 0.3, palm=(-1, 0.2, 0.2), pole=(1, -0.6, -0.3), fingers='grip'), l=body.mirror(A_(0.16, -0.05, 0.3, palm=(-1, 0.2, 0.2), pole=(1, -0.6, -0.3), fingers='grip')),
            head=(0.0, 0.1, 0.0), face=('neutral', dict(eyesR=1.1, eyesL=1.1)))
BITE = dict(HOLD, r=A_(0.07, 0.16, 0.2, palm=(-1, 0.1, 0.1), pole=(1, -0.6, -0.3), fingers='grip'), l=body.mirror(A_(0.07, 0.16, 0.2, palm=(-1, 0.1, 0.1), pole=(1, -0.6, -0.3), fingers='grip')),
            head=(0.0, 0.05, 0.0), face=('laughing', {}))
CHEW = dict(SIT, r=A_(0.2, -0.2, 0.24, palm=(-1, 0.2, 0.2), fingers='grip'), l=body.mirror(A_(0.2, -0.28, 0.2, fingers='relaxed')), head=(0.12, -0.05, 0.0),
            face=('deadpan', dict(eyesR=0.6, eyesL=0.6)), osc=[('head', 1, 0.05, 5.0)])
PAT = dict(SIT, r=A_(0.24, -0.36, 0.12, palm=(0, -1, 0.2), pole=(1, -0.2, -0.6), fingers='open'), l=body.mirror(A_(0.2, -0.28, 0.2, fingers='relaxed')), head=(0.3, 0.1, 0.0),
           face=('proud', {}), osc=[('rhc', 1, 0.02, 4.0)])
WIPE = dict(SIT, l=body.mirror(A_(0.05, 0.05, 0.2, palm=(0, 0, 1), pole=(1, -0.5, -0.4), fingers='open')), r=A_(0.2, -0.28, 0.2, fingers='relaxed'), head=(0.0, 0.15, 0.0),
            face=('deadpan', {}), osc=[('lhc', 0, 0.05, 3.5)])
POINT = dict(SIT, l=body.mirror(A_(0.3, 0.36, 0.28, palm=(0, -1, 0), pole=(1, -0.8, -0.2), fingers='point')), r=A_(0.2, -0.28, 0.2, fingers='relaxed'), head=(-0.35, -0.25, 0.0),
             face=('proud', {}))
GULP = dict(SIT, **body.both(A_(0.08, 0.12, 0.22, palm=(-1, 0.1, 0.1), pole=(1, -0.6, -0.3), fingers='grip')), head=(0.0, -0.3, 0.0), face=('laughing', {}))
CLICK = dict(SIT, r=A_(0.22, 0.12, 0.35, palm=(0, -1, 0.1), pole=(1, -0.6, -0.2), fingers='point'), l=body.mirror(A_(0.2, -0.28, 0.2, fingers='relaxed')), head=(0.0, 0.0, 0.0),
             face=('determined', {}))
UP = dict(**body.both(A_(0.25, -0.4, 0.1)), head=(0.3, 0.0, 0.0), face=('determined', {}), lean=0.1)
RUN = dict(r=A_(0.25, 0.1, 0.32, palm=(-1, 0, 0), pole=(1, -0.5, -0.3), fingers='grip'), l=body.mirror(A_(0.24, -0.3, -0.18, fingers='fist')), lean=0.3, head=(0.0, -0.2, 0.0),
           face=('angry', dict(teeth=1.0)))
SLASH = dict(r=A_(0.12, 0.45, 0.25, palm=(-1, 0, 0), pole=(1, -0.3, -0.6), fingers='grip'), l=body.mirror(A_(0.24, -0.3, 0.1, fingers='fist')), lean=0.1, twist=0.35,
             head=(0.0, -0.3, 0.0), face=('angry', dict(teeth=1.0)))
FREEZE_AGAIN = dict(r=A_(0.12, 0.42, -0.12, palm=(0, 0.3, -1), pole=(1, -0.4, -0.3), fingers='spread'), l=body.mirror(A_(0.24, -0.3, 0.1, fingers='fist')),
                    head=(0.0, -0.4, 0.0), face=('shocked', {}), lean=-0.15)
kk = KS['h'] / 1.78; SIT_CROUCH = 0.93 * kk - 0.24
for G in (SIT, SIT_IDLE, HOLD, BITE, CHEW, PAT, WIPE, POINT, GULP, CLICK): G['crouch'] = SIT_CROUCH
KPERF = body.Performer(KS, [(-5.0, STAND), (T_PAUSE - 0.18, STOP, dict(blend=0.14)), (T_SIT[0] - 0.05, SIT_IDLE, dict(blend=0.5)),
                            (T_CH1, HOLD, dict(blend=0.3)), (T_CRUNCH1 - 0.22, BITE, dict(blend=0.2)), (T_CRUNCH1 + 0.1, HOLD, dict(blend=0.25)),
                            (T_BITE1b - 0.22, BITE, dict(blend=0.2)), (T_BITE1b + 0.1, CHEW, dict(blend=0.3)),
                            (S_['03_k_math'] - 0.25, HOLD, dict(blend=0.2))] +
                           [k for tc in T_CHOMP for k in ((tc - 0.28, BITE, dict(blend=0.18)), (tc + 0.08, HOLD, dict(blend=0.22)))] +
                           [(E_['03_k_math'] + 0.15, CHEW, dict(blend=0.35)), (T_PAT, PAT, dict(blend=0.25)), (T_WIPE, WIPE, dict(blend=0.25)), (T_POINT, POINT, dict(blend=0.3)),
                            (E_['05_k_horse'] + 0.4, SIT_IDLE, dict(blend=0.4)), (T_SWALLOW - 0.35, GULP, dict(blend=0.25)), (T_UNPAUSE - 0.3, CLICK, dict(blend=0.2)),
                            (T_UNPAUSE + 0.25, SIT_IDLE, dict(blend=0.35)), (T_STAND[0], UP, dict(blend=0.4)), (T_LUNGE, RUN, dict(blend=0.15)),
                            (T_LUNGE + 0.9, SLASH, dict(blend=0.18)), (T_LUNGE + 1.25, RUN, dict(blend=0.2)), (T_WHIP + 0.15, FREEZE_AGAIN, dict(blend=0.2))], seed=61)
K_RUN_TO = np.array([0.9, 0.0, 3.3])
def kloco(t):
    """(base, yaw, walk phase or None, walk weight)"""
    if t < T_LUNGE + 0.05: return K0, K_YAW, None, 0.0
    a = K0; b = K_RUN_TO; u = seg01(t, T_LUNGE + 0.05, T_WHIP + 0.2); p = a + (b - a) * sm(u) if u < 1 else b
    yaw = angl(K_YAW, ang_to(a, b), sm(seg01(t, T_LUNGE - 0.1, T_LUNGE + 0.25)))
    return p, yaw, (float(np.linalg.norm(b - a)) * u * PI / (2 * 0.42) if 0 < u < 1 else None), (1.0 if 0 < u < 1 else 0.0)
def kstate(t):
    base, yaw, ph, ww = kloco(t)
    P = KPERF.at(t, talk=talk('k', t), walk=ph, stride=0.42, walk_w=ww) if ph is not None else KPERF.at(t, talk=talk('k', t))
    if T_STAND[0] <= t < T_STAND[1]: P['crouch'] = lerp(SIT_CROUCH, 0.0, sm(seg01(t, *T_STAND)))
    P['base'] = tuple(base); P['yaw'] = yaw; P['cape_t'] = world_t(t) if paused(t) else t
    return P
def wheel_state(t):
    """(where, eaten 0..1) of the wheel in his hands, or None"""
    if t < T_CH1 or t >= T_UNPAUSE - 0.3: return None
    if t < S_['03_k_math'] - 0.3:                                                   # wheel 1: two bites
        e = 0.0 if t < T_CRUNCH1 else (0.25 if t < T_BITE1b else 0.5); return 'hands', e, 1
    if t < E_['03_k_math'] + 0.15:                                                  # the shoving: a fresh wheel per chomp, eaten as it goes in
        i = sum(1 for tc in T_CHOMP if t >= tc + 0.05)
        if i < len(T_CHOMP):
            tc = T_CHOMP[i]; e = 0.6 * sm(seg01(t, tc - 0.12, tc + 0.04)); return 'hands', e, 2 + i
        return None
    if T_SWALLOW - 0.5 <= t < T_SWALLOW + 0.05: return 'hands', 0.75 * sm(seg01(t, T_SWALLOW - 0.15, T_SWALLOW)), 9
    return None
def knight_faces(t):
    P = kstate(t); Q = []; X = {}
    sword = None
    if t >= T_LUNGE + 0.2:                                                          # sword drawn for the lunge
        sword = nz(P['_rdir'] * 0.0 + np.array([0, 1.0, 0])) if '_rdir' in P else None
    Q = knight_q(P, sword=None)
    if t >= T_LUNGE + 0.2:
        g = grip_pt(P, 'r', 0.05, 0.0); d = nz(P['_rdir'] * 0.3 + np.cross(P['_rdir'], P['_rpalm']) * 0.95)
        sw = hd.sword(tuple(g), tuple(d), P['_rpalm'], length=0.85)
        for f in sw: f['mat'] = 'metal'
        Q += sw
    Q += hip_pouch(P, 1.0, open_=win(t, T_CH1 - 0.25, T_CH1 + 0.15, 0.1) + win(t, T_PAT - 0.05, T_PAT + 0.5, 0.12) + win(t, T_NEIGH - 0.05, T_NEIGH + 0.5, 0.08))
    ws = wheel_state(t)
    if ws is not None:
        _, e, k = ws; g = (grip_pt(P, 'r', 0.06, 0.03) + grip_pt(P, 'l', 0.06, 0.03)) / 2
        cam = np.asarray(cam_at(t)['cam'], float); tc_ = nz((cam - g) * np.array([1, 0, 1])); sd = nz(P['_rpalm'] - P['_lpalm']) if '_lpalm' in P else np.array([1.0, 0, 0])
        ax = nz(tc_ * 0.8 + sd * 0.35 + np.array([0, 0.25, 0]))                    # the round face (with holes + the bite) turned to the lens
        Q += cheese_wheel(g + np.array([0, 0.02, 0]), axis_R(ax), r=0.22, h=0.13, eaten=e); X['wheel'] = g
    if t >= T_CH1 - 0.25 and t < T_CH1 + 0.1:                                       # the wheel pops out of the tiny pouch (scales up)
        u = seg01(t, T_CH1 - 0.25, T_CH1 + 0.1); c = pouch_pt(P) + np.array([0, 0.12 * u, 0])
        Q += cheese_wheel(c, axis_R((0, 1.0, 0)), r=0.03 + 0.19 * u, h=0.02 + 0.11 * u)
    for tc in [T_CRUNCH1, T_BITE1b] + T_CHOMP + [T_SWALLOW]:
        Q += crumbs(t, tc, head_c(P) + hd.Ry(P['yaw']) @ np.array([0, -0.12, 0.16]), life=0.55, n=14, seed=int(tc * 10))
    return Q, P, X

# ======================= the boss =======================
B_YAW = PI + 0.12
HL0 = np.array([0.3, 3.7, 0.8])                                  # boss-local right hand at the frozen swing
def _frozen_geometry():
    """place the boss so his 3 m blade passes 16 cm over the knight's helmet with the tip 30 cm past it"""
    P = kstate(0.5); knight_q(P); top = head_c(P) + np.array([0, 0.24, 0])
    above = top + np.array([0, 0.16, 0]); dh = np.array([math.sin(B_YAW), 0.0, math.cos(B_YAW)])        # boss forward (world)
    dy = -(HL0[1] - above[1]) / 2.7; hz = math.sqrt(max(0.0, 1 - dy * dy)); d = dh * hz + np.array([0, dy, 0])
    tip = above + d * 0.3; hand = tip - d * 3.0; R = hd.Ry(B_YAW); base = hand - R @ HL0; base[1] = 0.0
    return base, top, tip, hand, d
B0, K_TOP, TIP0, HAND0, BDIR0 = _frozen_geometry()
B_EXIT_TO = B0 + nz(VA.EXIT_C - B0) * 1.5
def bloco(t):
    """(base, yaw, walk phase)"""
    if t < T_TRUDGE: return B0, B_YAW, 0.0
    u = seg01(t, T_TRUDGE, T_WHIP); p = B0 + (B_EXIT_TO - B0) * u
    yaw = angl(B_YAW, ang_to(B0, B_EXIT_TO), sm(seg01(t, T_TRUDGE, T_TRUDGE + 0.5)))
    if t >= T_WHIP: yaw = angl(ang_to(B0, B_EXIT_TO), ang_to(B_EXIT_TO, K_RUN_TO), back(seg01(t, T_WHIP, T_WHIP + 0.3)))
    return (p if t < T_WHIP else B_EXIT_TO), yaw, (float(np.linalg.norm(B_EXIT_TO - B0)) * u * PI / (2 * 0.55) if 0 < u < 1 else 0.0)
def bstate(t):
    """dict: base, yaw, walk, rh, lh, tip (boss-local), sword 'hand' / None, lean, head, eyes"""
    base, yaw, walk = bloco(t); wt = world_t(t); st = dict(base=base, yaw=yaw, walk=walk, lean=0.0, head=0.0, sword='hand')
    tip_frozen = np.array(boss_local(B0, B_YAW, TIP0)); hl_up = np.array([0.2, 3.75, 0.7]); tip_up = np.array([0.0, 5.4, 3.2])
    if t < T_UNPAUSE:
        u = 0.72 + 0.28 * motion.glide(seg01(wt, 0.0, T_PAUSE)) if wt < T_PAUSE else 1.0; st['rh'] = tuple(hl_up + (HL0 - hl_up) * u); st['tip'] = tuple(tip_up + (tip_frozen - tip_up) * u)
        st['lh'] = tuple(np.array(st['rh']) + np.array([-0.32, -0.12, -0.12])); st['lean'] = 0.12 * u
        return st
    if t < T_DROP:                                                                    # unpaused: the swing just... stops
        st['rh'] = tuple(HL0 + np.array([0, -0.4, -0.3]) * seg01(t, T_UNPAUSE, T_DROP)); st['tip'] = tuple(tip_frozen); st['lh'] = tuple(np.array(st['rh']) + np.array([-0.32, -0.12, -0.12]))
        st['lean'] = 0.12; return st
    st['sword'] = None; st['lean'] = 0.2 * (1 - seg01(t, T_DROP, T_DROP + 0.6))
    rh_low = np.array([0.92, 1.55, 0.25]); lh_low = np.array([-0.92, 1.55, 0.15])
    nose = np.array([-0.05, 3.12, 0.42])
    if t < T_TRUDGE:
        st['rh'] = tuple(rh_low); st['lh'] = tuple(lh_low + (nose - lh_low) * sm(seg01(t, T_PINCH, T_PINCH + 0.35))); st['head'] = 0.0
        return st
    if t < T_WHIP:
        st['rh'] = tuple(rh_low); st['lh'] = tuple(nose + (lh_low - nose) * sm(seg01(t, T_TRUDGE + 0.6, T_TRUDGE + 1.0))); st['lean'] = 0.15
        return st
    u = seg01(t, T_WHIP, T_WHIP + 0.45); st['sword'] = 'hand'                          # whips round: the sword flies back into the hand, raised
    st['rh'] = tuple(rh_low + (hl_up - rh_low) * back(u)); st['tip'] = tuple(np.array([0.5, 1.0, 2.0]) + (tip_up - np.array([0.5, 1.0, 2.0])) * sm(u))
    st['lh'] = tuple(np.array(st['rh']) + np.array([-0.32, -0.12, -0.12]) * sm(u) + (lh_low - np.array(st['rh'])) * (1 - sm(u)) * 0)
    st['lean'] = -0.1 * sm(u); return st
def blade_pts(st):
    """world hand + blade direction of the boss sword (as final_boss.boss draws it)"""
    hw = boss_world(st['base'], st['yaw'], st['rh'], st['lean']); tw = boss_world(st['base'], st['yaw'], st['tip'], st['lean'])
    return hw, nz(tw - hw)
DROP_HAND = None
def boss_faces(t):
    st = bstate(t); wt = world_t(t); X = dict(st=st)
    Q = boss_q(st['base'], st['yaw'], rh=st['rh'], lh=st['lh'], tip=st.get('tip'), lean=st['lean'], head=st['head'], walk=st['walk'], eyes=0.0,
               sword=st['sword'])
    # eyes: our own (they move while frozen), they flare with his speech
    tb = talk('b', t); dart = sm(seg01(t, T_DART, T_DART + 0.12)) * (1 - sm(seg01(t, T_UNPAUSE - 0.3, T_UNPAUSE)))
    ey = -0.035 * dart; ex = 0.02 * math.sin(t * 9) * win(t, T_TWITCH[0], T_TWITCH[1], 0.1)
    glow = min(1.0, 0.6 + 0.4 * tb + (0.25 if t >= T_WHIP else 0.0)); col = (int(255 * glow), int(lerp(40, 160, tb)), int(30 + 30 * tb))
    b_ = (st['base'][0], st['base'][1], st['base'][2]); bs = dict(base=b_, yaw=st['yaw'], lean=st['lean'], head=st['head'])
    def H(p): return boss_head(b_, st['yaw'], st['lean'], st['head'], 0.0, p)
    for sx in (-1, 1):
        cx = sx * 0.135 + ex; y = 3.1 + ey; hh = 0.03 + 0.012 * tb
        Q.append(dict(hd.face([tuple(H((cx - 0.065, y - hh, 0.352))), tuple(H((cx + 0.065, y - hh, 0.352))), tuple(H((cx + 0.065, y + hh, 0.352))), tuple(H((cx - 0.065, y + hh, 0.352)))][::-1], col), emit=True))
        # brow plate: angry slant, twitches on line 04
        tw = 0.05 * math.sin(t * 31) * win(t, T_TWITCH[0], T_TWITCH[1], 0.08) * (1 if sx > 0 else 0.3); sl = 0.04 + tw
        Q.append(hd.face([tuple(H((sx * 0.06, 3.19 + sl * 0.3, 0.37))), tuple(H((sx * 0.24, 3.19 + sl * 1.4, 0.37))), tuple(H((sx * 0.24, 3.22 + sl * 1.4, 0.37))),
                          tuple(H((sx * 0.06, 3.22 + sl * 0.3, 0.37)))][::(1 if sx < 0 else -1)], (30, 20, 22)))
    Q = [q for q in Q if q]
    if st['sword'] == 'hand':
        hw, d = blade_pts(st); X['blade'] = (hw, d)
        for k, s in enumerate((0.9, 1.4, 1.9, 2.4, 2.85)):                          # the blade BLAZES (frozen mid-flicker while paused)
            Q += FX.flames(wt + k * 0.37, hw + d * s + np.array([0, 0.05, 0]), w=0.22, k=0.75, n=3, h=0.42, seed=40 + k)
        if T_WHIP <= t < T_WHIP + 0.45: Q += FX.sparks(t, T_WHIP + 0.05, hw + d * 1.5, life=0.4, n=16, r=0.9, seed=77, hot=(255, 250, 220), cool=(255, 140, 40))
    else:                                                                             # the dropped sword on the floor
        hw0, d0 = blade_pts(dict(bstate(T_DROP - 0.01)))
        u = sm(seg01(t, T_DROP, T_DROP + 0.28)); land_h = np.array([hw0[0] - 1.2, 0.12, hw0[2] - 0.6]); land_t = land_h + nz(np.array([1.0, 0.0, 0.25])) * 3.0      # lands ACROSS the view
        h_ = hw0 + (land_h - hw0) * u; t_ = (hw0 + d0 * 3.0) + (land_t - (hw0 + d0 * 3.0)) * u; t_[1] = max(0.12, t_[1])
        if t < T_WHIP: Q += big_sword(h_, t_)
    return Q, st, X

# ======================= camera =======================
SH0 = shot((0.95, 1.3, 0.3), (0.25, 2.1, 3.4), 58, 0.012, 0.03)                         # frame 0: knight + blade over his helmet
SH_SIT = shot((0.75, 0.55, 0.55), (0.3, 1.9, 3.9), 62, 0.008, 0.02)                         # 02: sitting under the blade, boss eyes visible
SH_TWO = shot((-0.35, 0.78, 0.75), (0.35, 1.75, 3.6), 60, 0.008, 0.02)                          # 03: two-shot from the left
SH_MENU = shot((-0.3, 0.7, 0.55), (0.5, 2.3, 4.4), 64, 0.006, 0.02)                        # 04/05: room for the menu upper right
SH_QUIT = shot((-2.1, 1.6, 2.7), (1.0, 2.2, 5.7), 62, 0.006, 0.02)                         # 07: boss drops the sword, walks off
SH_END = shot((-1.0, 1.5, 1.2), (1.4, 2.3, 5.4), 62, 0.0, 0.02)                            # 08/09: the lunge + the whip-round
CAM = CamPath([(0, 0, SH0), (T_SIT[0], T_SIT[0] + 0.7, SH_SIT), (S_['03_k_math'] - 0.4, S_['03_k_math'] + 0.3, SH_TWO),
               (INV[0] - 0.5, INV[0] + 0.2, SH_MENU), (T_UNPAUSE + 0.1, T_UNPAUSE + 0.9, SH_QUIT), (T_LUNGE - 0.15, T_LUNGE + 0.6, SH_END)])
def cam_at(t):
    sh = CAM(t)
    for t0, amp in ((T_DROP + 0.28, 0.06), (T_WHIP + 0.1, 0.05)):
        if t0 <= t < t0 + 0.35:
            k = 1 - seg01(t, t0, t0 + 0.35); c = np.array(sh['cam']) + np.array([amp * math.sin(t * 83), amp * math.cos(t * 71), 0]) * k; sh = dict(sh, cam=tuple(c))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=VA.FOG)
def render3d(t, cam=None):
    sh = cam or cam_at(t); wt = world_t(t); KQ, KP, KX = knight_faces(t); BQ, BS, BX = boss_faces(t)
    fz = wt if paused(t) else None
    layers = [VA.static(), VA.dynamic(t, frozen=fz), KQ, BQ]; L = VA.lights(t, frozen=fz)
    L = L + [((sh['cam'][0], sh['cam'][1] + 0.8, sh['cam'][2]), (255, 210, 180), 0.7)]
    if BX.get('blade'):
        hw, d = BX['blade']; L.append((tuple(hw + d * 2.0 + np.array([0, 0.3, 0])), (255, 150, 60), 1.6))
    if t >= T_DROP + 0.25 and t < T_DROP + 0.9: layers.append(FX.dust(t, T_DROP + 0.28, np.array([B0[0] - 0.5, 0.05, B0[2] - 1.6]), life=0.7, n=14, r0=0.3, r1=1.4, size=0.12,
                                                                          col0=(120, 60, 40), col1=(170, 100, 70), seed=9))
    fr = Frame3D(RND, sh, layers, L, fog=VA.FOG_RANGE, ambient=VA.AMBIENT)
    fr.KP, fr.BS, fr.KX, fr.BX = KP, BS, KX, BX
    return fr

# ======================= 2D =======================
HOOK_A = BigText([[('BOSS FIGHT: PAUSED.', (150, 240, 255))]], T_PAUSE, 2.6, 0.12, sc=7, pop=True)
HOOK_B = BigText([[('HP: 4 / 100', (255, 70, 60))]], 0.0, 2.6, 0.175, sc=8, pop=False)
QUESTION = ChoiceStack('BOSS FIGHT AT 4 HP:', ['EAT 48 CHEESE WHEELS', 'USE A HEALTH POTION'], Q_T0, 1e9, y0=0.10, y1=0.24, sc_title=5, sc_opt=6)
SUBS = voice_subs(SLUG, VOICE, hil=('freeze', 'raw', 'cheese', 'swing', 'four', 'forty-six', 'keeping', 'forty-seven', 'cheddar', 'horse', 'horse?', 'obviously',
                                    'hr', 'yourself', 'full', 'come', 'on'),
                  line_y={'01_k_hook': 0.70, '02_b_cheese': 0.74, '03_k_math': 0.80, '04_b_keep': 0.80, '05_k_horse': 0.80, '06_b_horse': 0.80, '07_b_quit': [(0.0, 0.215), (25.0, 0.80)],
                          '08_k_back': 0.70, '09_b_come': 0.70})
def hud3(cv, t):
    if not (HUD3[0] <= t < HUD3[1]): return
    a = sm(seg01(t, HUD3[0], HUD3[0] + 0.12)) * (1 - sm(seg01(t, HUD3[1] - 0.1, HUD3[1])))
    if a < 0.05: return
    w, h = 272, 62; x0, y0 = int(CW * 0.95) - w, int(CH * 0.07)
    ps1_panel(cv.d, x0, y0, x0 + w, y0 + h)
    hp = 4 if t < T_CHOMP[0] + 0.05 else (38 if t < T_CHOMP[1] + 0.05 else 72)
    fl = any(tc + 0.05 <= t < tc + 0.4 for tc in T_CHOMP)
    cv.ot('CHEESE EATEN: 32 / 48', x0 + 10, y0 + 10, (255, 226, 90), 2, o=1)
    cv.ot(f'HP: {hp} / 100', x0 + 10, y0 + 34, (120, 255, 130) if fl else ((255, 90, 80) if hp < 30 else WHT), 2, o=1)
    d = cv.d; bx0 = x0 + 120; d.rectangle([bx0, y0 + 36, bx0 + 50, y0 + 46], fill=(0, 0, 0, 255)); d.rectangle([bx0 + 1, y0 + 37, bx0 + 1 + int(48 * hp / 100), y0 + 45], fill=((90, 230, 100) if hp >= 30 else (230, 60, 50)) + (255,))
    cv.used = True; cv.boxes.append(('cheese HUD', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
INV_ROWS = [("KNIGHT'S BACKPACK", (255, 226, 90)), ('48x AGED CHEDDAR', WHT), ('6x IRON GREATSWORDS', WHT), ('1x LIVE HORSE', WHT), ('HEALTH POTIONS: 0', (255, 110, 90))]
def inventory(cv, t):
    if not (INV[0] <= t < INV[1]): return
    a = sm(seg01(t, INV[0], INV[0] + 0.15)) * (1 - sm(seg01(t, INV[1] - 0.12, INV[1])))
    if a < 0.05: return
    w = max(font.width(s, 2) for s, _ in INV_ROWS) + 40; hfull = 22 * len(INV_ROWS) + 22; x1 = int(CW * 0.95); x0 = x1 - w; y0 = int(CH * 0.075); y1 = y0 + max(10, int(hfull * a))
    ps1_panel(cv.d, x0, y0, x1, y1); cv.used = True; cv.boxes.append(('backpack menu', (x0 / CW, y0 / CH, x1 / CW, (y0 + hfull) / CH)))
    if a < 0.95: return
    sel = min(len(INV_ROWS) - 1, 1 + int(max(0.0, t - INV[0] - 0.3) / 0.35)) if t < INV[0] + 1.6 else (3 if t >= T_POINT else 1)
    for i, (s, col) in enumerate(INV_ROWS):
        y = y0 + 12 + 22 * i; cv.ot(s, (x0 + (w - font.width(s, 2)) // 2) if i == 0 else x0 + 22, y, col, 2, o=1)
        if i == sel and int(t * 4) % 2 == 0: cv.ot('>', x0 + 9, y, (255, 210, 60), 2, o=1)
def hp100(cv, t):
    if not (HP100[0] <= t < HP100[1]): return
    a = sm(seg01(t, HP100[0], HP100[0] + 0.1)) * (1 - sm(seg01(t, HP100[1] - 0.1, HP100[1])))
    if a < 0.05: return
    x0, y0 = int(CW * 0.28), int(CH * 0.075); w, h = 164, 62
    ps1_panel(cv.d, x0, y0, x0 + w, y0 + h)
    cv.ot('HP: 100 / 100', x0 + (w - font.width('HP: 100 / 100', 2)) // 2, y0 + 10, (120, 255, 130) if int(t * 8) % 2 == 0 else (200, 255, 200), 2, o=1)
    s = '> UNPAUSE' if t >= T_UNPAUSE - 0.35 else '  UNPAUSE'; col = (255, 226, 90) if t >= T_UNPAUSE - 0.05 else WHT
    cv.ot(s, x0 + (w - font.width('> UNPAUSE', 2)) // 2, y0 + 34, col, 2, o=1)
    cv.used = True; cv.boxes.append(('HP 100 / UNPAUSE', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
def ui(t, fr):
    cv = Canvas(); hud3(cv, t); inventory(cv, t); hp100(cv, t); return cv
def flash(arr, t):
    arr = VA.pause_grade(arr, pause_k(t))
    for t0, dur, col, k in ((T_PAUSE, 0.08, (200, 240, 255), 0.6), (T_UNPAUSE, 0.1, (255, 230, 200), 0.45), (T_DROP + 0.28, 0.06, (255, 255, 255), 0.3),
                            (T_WHIP + 0.08, 0.1, (255, 200, 120), 0.55), (T_CRUNCH1, 0.05, (255, 240, 160), 0.25)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if t < 0.35: arr = FX.speed_lines(arr, t, 0.8 * (1 - seg01(t, 0.15, 0.35)), cx=0.5, cy=0.45, col=(255, 220, 160))
    if T_DROP + 0.28 <= t < T_DROP + 0.5: arr = FX.zoom_punch(arr, t, T_DROP + 0.28, 0.22, 0.04, cx=0.4, cy=0.6)
    if t >= T_LUNGE: arr = FX.speed_lines(arr, t, 0.35 + 0.4 * seg01(t, T_WHIP, T_WHIP + 0.3), cx=0.55, cy=0.4, col=(255, 230, 190))
    return arr
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    arr = flash(arr, t); arr = ui(t, fr).apply(arr); arr = HOOK_A.apply(arr, t); arr = HOOK_B.apply(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def DECALS_(fr, t): return [kit_decal(d) for d in VA.DECALS]
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    return VA.pause_grade(arr, pause_k(t))
def thumbnail(out):
    """spoiler-free: the blazing greatsword 6 inches over his helmet, blue freeze (no cheese, no boss quitting)"""
    cam = shot((0.85, 1.55, 0.55), (0.0, 2.05, 3.0), 56)
    return make_thumb(sys.modules[__name__], 0.6, [[('PAUSED', (150, 240, 255))], [('MID-SWING?!', (255, 226, 70))]], out, sc=11, y=0.24, cam=cam)
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if HOOK_A.on(t): boxes.append(('hook text', HOOK_A.box))
    if HOOK_B.on(t): boxes.append(('hook text 2', HOOK_B.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    st = fr.BS; heads = [('knight', head_c(fr.KP), 0.2), ('boss', boss_head(st['base'], st['yaw'], st['lean'], st['head'], 0.0, (0.0, 3.15, 0.1)), 0.42)]
    near = [('knight', knight_q(dict(fr.KP)))]
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.4)
def JUMP_ACTORS():
    def kn(t): P = kstate(t); knight_q(P); return P
    return {'knight': kn}
JUMP_ALLOW = [(T_SIT[0] - 0.1, T_SIT[1] + 0.1), (T_LUNGE - 0.2, DUR)]

# ======================= audio =======================
def build_sting(path):
    """0.0 s: the blazing greatsword WHOOSH + fire roar (hard, not ducked)"""
    m = Mix(0.45, (), seed=11)
    m.whoosh(0.0, 0.35, 0.16, 901, 200, 4000); m.thud(0.0, 70, 0.25, 0.3, 902); m.nb(0.0, 0.3, 300, 2500, 0.06, 903, shape=1)
    m.tone(0.0, 45, 0.3, 0.08, 'saw', dec=6, glide=-0.4)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def lava_rumble(n, rng, m, level):
    """lava / arena bed: Gaussian noise through a smooth 4th-order band-pass (no raw white noise), slow swell"""
    x = m.lowpass_long(rng.normal(0, 1, n), 35, 260); env = 0.8 + 0.2 * np.sin(2 * np.pi * 0.17 * m.t) * np.sin(2 * np.pi * 0.07 * m.t + 1)
    return x / (np.std(x) + 1e-9) * level * env
def neigh(m, t0, v=0.05):
    """a tiny horse whinny (muffled: from inside a pouch): a buzzy voice sliding down with fast vibrato, band-passed"""
    d = 0.6; s_ = m.T(d); f = 1150 * np.exp(-s_ * 1.6) * (1 + 0.07 * np.sin(2 * np.pi * 23 * s_)) + 160
    ph = np.cumsum(f) / SR % 1; x = (2 * ph - 1) + 0.5 * np.sign(np.sin(2 * np.pi * ph * 2))
    x = m.bp(x, 500, 2600) * np.minimum(1, s_ / 0.02) * np.exp(-s_ * 2.5); m.put('fx', x, t0, v)
def build_audio(path):
    m = Mix(DUR, (), seed=7); rng = np.random.default_rng(5); n = m.n
    gt = np.array([0.0 if paused(i / 100.0) else 1.0 for i in range(int(DUR * 100) + 2)])
    k_ = int(0.05 * SR); g = np.convolve(np.repeat(gt, SR // 100)[:n], np.ones(k_) / k_, 'same')
    m.bed += lava_rumble(n, rng, m, 0.05) * (0.25 + 0.75 * g)                                   # lava rumbles on, muffled while PAUSED
    hiss = m.lowpass_long(rng.normal(0, 1, n), 900, 2400); m.bed += hiss / (np.std(hiss) + 1e-9) * 0.006 * g   # soft filtered sizzle
    for k in range(int(DUR * 2)):                                                                # lava bubbles (filtered pops) only while running
        t0 = rng.uniform(0, DUR)
        if not paused(t0): s_ = m.T(0.09); m.put('bed', np.sin(2 * np.pi * rng.uniform(90, 170) * s_ * (1 + 2 * s_)) * np.exp(-s_ * 40), t0, 0.02)
    # 01: sword whoosh at 0 (sting) + fire, PAUSE chime + freeze hum
    m.whoosh(0.02, 0.3, 0.06, 11, 300, 3000)
    for k, mi in enumerate((88, 84, 91)): m.tone(T_PAUSE + k * 0.07, mi, 0.18, 0.05, 'sq', duty=0.25, dec=9, buf='ui')
    m.tone(T_PAUSE, 57, 0.6, 0.03, 'sin', dec=3, buf='ui')
    hum_t = np.arange(n) / SR; hum = (np.sin(2 * np.pi * 55 * hum_t) + 0.4 * np.sin(2 * np.pi * 110.5 * hum_t)) * 0.012 * (1 - g)
    m.bed += hum                                                                                  # the freeze hum (clean sines)
    # 02: menu open + crunches
    m.menu_tick(T_CH1 - 0.25, 0.05); m.put('fx', sfx.sparkle(0.25, 4, 21), T_CH1 - 0.1, 0.02)
    for tc, v in ((T_CRUNCH1, 0.55), (T_BITE1b, 0.35)): m.crunch(tc, v, int(tc * 10), k=12); m.thud(tc, 140, 0.08, 0.1, 30)
    # 03: rapid chomps + heal chimes
    for tc in T_CHOMP:
        m.crunch(tc, 0.45, int(tc * 10) + 1, k=10)
        for k, mi in enumerate((84, 88, 91)): m.tone(tc + 0.08 + k * 0.08, mi, 0.2, 0.035, 'sin', dec=7, buf='ui')
    for k in range(6): m.crunch(S_['03_k_math'] + 0.2 + k * 0.42, 0.12, 300 + k, k=5)                # chewing under his line
    # 04: menu scroll blips + volcanic grumble (filtered)
    m.menu_tick(INV[0], 0.06)
    for k in range(4): m.blip(INV[0] + 0.3 + k * 0.35, 0.035, 86)
    s_ = m.T(1.6); gr = m.lowpass_long(m.noise(1.6, 41), 40, 180) * np.sin(PI * s_ / 1.6) ** 2; m.put('fx', gr / (np.std(gr) + 1e-9), T_TWITCH[0] + 0.2, 0.06)
    # 05: cloth pats, crumb wipe, neigh
    for k in range(3): m.nb(T_PAT + 0.1 + k * 0.2, 0.06, 300, 1800, 0.06, 50 + k, shape=1)
    m.nb(T_WIPE + 0.05, 0.3, 1500, 6000, 0.03, 55, shape=2); m.nb(T_WIPE + 0.35, 0.25, 1500, 6000, 0.025, 56, shape=2)
    neigh(m, T_NEIGH, 0.06)
    # 06/07: gulp + HP chime, UNPAUSE, CLANG, sigh, heavy steps
    m.thud(T_SWALLOW, 90, 0.08, 0.15, 60)
    for k, mi in enumerate((79, 84, 88, 91, 96)): m.tone(HP100[0] + k * 0.06, mi, 0.3, 0.04, 'sq', duty=0.25, dec=8, buf='ui')
    for k, mi in enumerate((91, 84, 88)): m.tone(T_UNPAUSE + k * 0.07, mi, 0.18, 0.05, 'sq', duty=0.25, dec=9, buf='ui')
    m.clank(T_DROP + 0.28, 0.4, 70, 0.8); m.thud(T_DROP + 0.28, 60, 0.5, 0.6, 71); m.clank(T_DROP + 0.5, 0.12, 72, 0.9)
    s_ = m.T(1.1); m.put('fx', m.bp(m.noise(1.1, 73), 150, 900) * np.sin(PI * s_ / 1.1) ** 2, T_PINCH + 0.1, 0.05)               # tired sigh
    tt = T_TRUDGE + 0.2
    while tt < T_WHIP: m.thud(tt, 50, 0.22, 0.35, int(tt * 100)); tt += 0.55
    # 08/09: knight lunge steps + whoosh, boss wind-up, cursor blip
    tt = T_LUNGE + 0.05
    while tt < T_WHIP + 0.2: m.thud(tt, 150, 0.06, 0.08, int(tt * 100)); tt += 0.18
    m.put('fx', sfx.slash(0.28, 82), T_LUNGE + 0.9, 0.06); m.whoosh(T_WHIP, 0.45, 0.12, 90, 150, 2500); m.put('ui', sfx.sparkle(0.3, 5, 91), T_WHIP + 0.08, 0.03)
    m.menu_tick(Q_T0 + 0.2, 0.05)
    # music: boss ostinato while the fight runs, a cool pause-menu pad while frozen
    m.boss_ostinato(0.0, T_PAUSE, 0.035); m.boss_ostinato(T_UNPAUSE + 0.1, DUR, 0.03, bpm=132)
    m.pad(T_PAUSE + 0.1, T_UNPAUSE, [62, 66, 69, 73], 0.012)
    BPM = 84; bt = 60 / BPM; line = [74, 78, 81, 78, 76, 79, 83, 79]; k = 0; tt = T_PAUSE + 0.6                        # gentle "pause menu" plucks
    while tt < T_UNPAUSE - 0.2: m.tone(tt, line[k % 8], bt * 0.4, 0.008, 'tri', dec=6, buf='mus'); k += 1; tt += bt
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'cpd', SLUG)
