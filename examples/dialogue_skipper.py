"""WHY DO RPG PLAYERS SKIP EVERY NPC DIALOGUE? (dialogue_skipper, 13 Dec 2026, Enes's brief "3 new Shorts", episode 3).
Set: scenes/arcane_library (deep purple stone + gold candlelight) -> its sunlit sandstone courtyard (door-slam wipe).
Cast: the series knight mashing a giant glowing blue PS1 X button without looking; an old wizard (assets/library_props WIZARD) with a glowing scroll.
Visual joke without sound: the dialogue box flips pages at light speed - one sentence stops for 1.0 s ("...the final boss is your dad.");
the cursed "DID YOU UNDERSTAND? > NO, REPEAT ALL" prompt eats one more reflex press; the wizard slams down a book 3x thicker;
outside, alone in the sun, a grey "?" - and the map upside down.
Baits (CLAUDE.md s.9): X MASH 97 98 99 101 (no 100), the pause-to-read sentence, the blue PS1 two-choice box, a jab at skippers.
    python examples/dialogue_skipper.py timings | TEST=0,3.2,12 python examples/dialogue_skipper.py | PART=qa python examples/dialogue_skipper.py
    bash tools/short_final.sh dialogue_skipper dsk"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.arcane_library as AL
from scenes import kit
from assets.library_props import WIZARD, wizard, scroll, x_button, giant_book, held_map
from assets.fishing_gear import map_tex
from nightkit import sfx, fx as FX
from dns_common import ps1_panel

SLUG = 'dialogue_skipper'; TITLE = 'Why do RPG players skip every NPC dialogue?'
BEATS = [('01_hook', 0.05, 2.5, 'close: the knight hammers a giant glowing blue X button without looking at the talking wizard', ''),
         ('02_setup', 2.6, 6.6, 'the wizard raises a glowing scroll by candlelight; the knight, head turned away, keeps mashing', ''),
         ('03_mash', 6.7, 11.0, 'dialogue box flips pages at light speed; one sentence readable 1.0 s; X MASH 97 98 99 101', ''),
         ('04_midbeat', 11.1, 16.0, 'DID YOU UNDERSTAND? > NO, REPEAT ALL (red blinking default) / YES, CONTINUE', ''),
         ('05_trap', 16.1, 21.7, 'one last reflex X: NO, REPEAT ALL flashes red; hands on his helmet; the wizard grins, slams a book 3x thicker (CHAPTER 1 OF 14)', ''),
         ('06_payoff', 21.8, 26.7, 'door slam: alone in the empty sunlit courtyard, he looks left and right; a grey ? over his head', ''),
         ('07_loop', 27.05, 30.0, 'he holds the map upside down; choice box LONG NPC DIALOGUE:', '')]
VOICE_ANCHORS = {'02_setup': 2.6, '03_mash': 6.7, '04_midbeat': 11.1, '05_trap': 16.1, '06_payoff': 21.8}
VOICE, DUR = place_voice_tight(SLUG, VOICE_ANCHORS, measure=True, lead=0.19)   # 14 Dec (Enes): +0.09 s so the 'H' of 'He mashed' clears the 0.0 s sting
N = int(round(DUR * FPS))
BEATS = voice_beats(BEATS, VOICE, SLUG)
VS_ = {p[0]: (p[3], p[4]) for p in VOICE} if VOICE else {b[0]: (b[1], b[2]) for b in BEATS}
_WP = os.path.join(ROOT, 'projects', SLUG, 'audio', 'voice_words.json')
_WORDS = json.load(open(_WP, encoding='utf-8')) if VOICE and os.path.exists(_WP) else {}
_CLIP0 = {p[0]: p[1] for p in VOICE} if VOICE else {}
def word_t(lid, word, default):
    for a, b, w in _WORDS.get(lid, {}).get('words', []):
        if w.lower().strip('.,:;!?-\'"').startswith(word): return _CLIP0[lid] + a
    return default
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone from Kokoro am_michael (tools/tts/shv.py dsv, seed 3000, one pass)'))

# ======================= beats =======================
S2, S3, S4, S5, S6, S7 = (VS_[k][0] for k in ('02_setup', '03_mash', '04_midbeat', '05_trap', '06_payoff', '07_loop'))
MASH_HZ = 6.0
T_SCROLL = S2 + 0.25                                   # the wizard raises the glowing scroll
DIALOG = (S3 - 0.3, S4 - 0.55)                         # the dialogue box flipping pages
_tn = word_t('03_mash', 'never', S3 + 1.4) + 0.35
READ = (max(_tn, DIALOG[0] + 0.6), max(_tn, DIALOG[0] + 0.6) + 1.0)      # the one readable sentence (1.0 s)
T_STOP = S4 - 0.15                                     # he stops mashing (the dialogue ended)
PROMPT = (S4 + 0.35, 0.0)
T_PRESS = word_t('05_trap', 'fires', S5 + 1.0) - 0.05  # "Muscle memory FIRES": one last X
PROMPT = (PROMPT[0], T_PRESS + 0.75)
T_GRIN = word_t('05_trap', 'grins', S5 + 1.9)
T_SLAM = word_t('05_trap', 'slams', S5 + 2.5) + 0.15
T_WIPE = S6 - 0.3                                      # the library door slams shut: to the courtyard
T_Q = word_t('06_payoff', 'wait', S6 + 2.3)            # the grey ? pops
QMARK = (T_Q, DUR - 2.85 - 0.8)                     # >= 0.8 s before the choice box
T_MAP = S7 - 0.3                                       # he pulls out the map (upside down)
Q_T0 = DUR - 2.85
POPUPS = [('dialogue box', *DIALOG), ('DID YOU UNDERSTAND prompt', *PROMPT), ('grey ? label', *QMARK), ('closing question', Q_T0, DUR)]

def mash_count(t):
    """X MASH: +1 per press (6 Hz) - reaches 97 right after the readable sentence, then 98, 99, 101 (no 100); stops with the mashing"""
    t = min(t, T_STOP); n = int(t * MASH_HZ); n97 = int(READ[1] * MASH_HZ)
    v = 97 + (n - n97)
    return v + 1 if v >= 100 else v
def press_at(t):
    """the knight's fist: 0 = up, 1 = down on the button"""
    if t < T_STOP: ph = (t * MASH_HZ) % 1.0; return 0.5 - 0.5 * math.cos(2 * PI * ph)
    if T_PRESS - 0.25 <= t < T_PRESS + 0.25: return math.sin(PI * seg01(t, T_PRESS - 0.25, T_PRESS + 0.25))
    return 0.0

# ======================= places =======================
TC = AL.TABLE_C
K0 = (0.45, 5.05); K_YAW = 0.15                                          # the knight in front of the table, facing the wizard
WZ = (0.0, 7.2); WZ_YAW = PI
COURT_K = AL.COURT_O + np.array([0.0, 0.0, 3.2])

# ======================= the knight =======================
A_ = body.arm
MASH = dict(r=A_(0.22, -0.12, 0.36, palm=(0, -1, 0), pole=(1, -0.5, -0.2), fingers='fist'), l=body.mirror(body.REST),
            head=(-0.85, 0.08, 0.0), lean=0.04, face=('deadpan', dict(eyesR=0.45, eyesL=0.45)), osc=[])
FROZE = dict(MASH, head=(0.0, 0.0, 0.0), face=('neutral', dict(eyesR=1.0, eyesL=1.0)))
HELMET = dict(r=A_(0.14, 0.3, 0.16, palm=(-1, -0.2, 0), pole=(1, 0.3, -0.3), fingers='open'), l=body.mirror(A_(0.14, 0.3, 0.16, palm=(-1, -0.2, 0), pole=(1, 0.3, -0.3), fingers='open')),
              lean=-0.08, face=('shocked', {}))
LOOKLR = dict(r=body.REST, l=body.mirror(body.REST), face=('neutral', dict(eyesR=1.05, eyesL=1.05, browR=0.5, browL=0.5)), osc=[('head', 0, 0.7, 0.5)])
MAPP = dict(r=A_(0.2, -0.05, 0.32, palm=(-0.3, 0, 1), fingers='relaxed'), l=body.mirror(A_(0.2, -0.05, 0.32, palm=(-0.3, 0, 1), fingers='relaxed')),
            head=(0.0, 0.3, 0.12), face=('neutral', dict(eyesR=1.1, eyesL=1.1, browR=0.6, browL=0.1, open=0.12)), osc=[('head', 2, 0.1, 0.4)])
KPERF = body.Performer(KS, [(-5.0, MASH), (T_STOP, FROZE, dict(blend=0.5)), (T_PRESS - 0.35, MASH, dict(blend=0.3)),
                            (T_PRESS + 0.25, HELMET, dict(blend=0.65)), (T_WIPE, LOOKLR, dict(blend=0.02)), (T_MAP, MAPP, dict(blend=0.55))], seed=13)
def in_court(t): return t >= T_WIPE
def btn_c(P):
    """the X button floats just under his right fist (in front of his hip)"""
    R = hd.Ry(P['yaw']); return np.asarray(P['base'], float) + R @ np.array([0.24, 0.92, 0.42])
def kstate(t):
    P = KPERF.at(t); P['cape_t'] = t
    if not in_court(t):
        P['base'] = (K0[0], 0.0, K0[1]); P['yaw'] = K_YAW
        pr = press_at(t)
        if t < T_STOP + 0.2 or T_PRESS - 0.35 <= t < T_PRESS + 0.35:
            w = 1.0 if t < T_STOP else (1 - sm(seg01(t, T_STOP, T_STOP + 0.2)) if t < T_STOP + 0.2 else win(t, T_PRESS - 0.35, T_PRESS + 0.35, 0.12))
            set_hand(KS, P, 'r', btn_c(P) + np.array([0, 0.07 + 0.13 * (1 - pr), 0]), w, 'fist')
    else:
        P['base'] = tuple(COURT_K); P['yaw'] = PI                                # faces the camera (his back to the library door)
    return P
def knight_faces(t):
    P = kstate(t); Q = knight_q(P); X = dict(map=None)
    if not in_court(t) and (t < T_STOP + 0.4 or T_PRESS - 0.6 <= t < T_PRESS + 0.6):
        k = 1.0 if t < T_STOP else (1 - seg01(t, T_STOP, T_STOP + 0.4) if t < T_STOP + 0.4 else win(t, T_PRESS - 0.6, T_PRESS + 0.6, 0.15))
        Q += x_button(btn_c(P), np.array([0, 1.0, -0.25]), t, press=press_at(t), s=1.25 * max(0.05, k))
    if in_court(t) and t >= T_MAP:
        gl = grip_pt(P, 'l', 0.05, 0.02); gr = grip_pt(P, 'r', 0.05, 0.02); u = sm(seg01(t, T_MAP, T_MAP + 0.4))
        n = hd.Ry(P['yaw']) @ np.array([0, 0.35, -1.0])
        X['map'] = held_map(gl + np.array([0, 0.12 * u, 0]), gr + np.array([0, 0.12 * u, 0]), -n) if u > 0.3 else None
    return Q, P, X

# ======================= the wizard =======================
W_TALK = dict(r=A_(0.25, -0.2, 0.3, palm=(0, 1, 0.2), fingers='open'), l=body.mirror(body.REST), face=('neutral', dict(eyesR=0.8, eyesL=0.8)),
              osc=[('rhc', 1, 0.04, 1.3)])
W_SCROLL = dict(r=A_(0.24, 0.78, 0.2, palm=(0, 0, 1), pole=(1, -0.6, -0.3), fingers='relaxed'), l=body.mirror(A_(0.24, 0.78, 0.2, palm=(0, 0, 1), pole=(1, -0.6, -0.3), fingers='relaxed')),
                lean=-0.05, face=('determined', dict(eyesR=0.9, eyesL=0.9)))
W_WAIT = dict(r=A_(0.06, -0.2, 0.25, palm=(0, 1, 0), fingers='relaxed'), l=body.mirror(A_(0.06, -0.2, 0.25, palm=(0, 1, 0), fingers='relaxed')),
              face=('neutral', dict(eyesR=0.7, eyesL=0.7, browR=0.6, browL=0.6)))
W_GRIN = dict(W_WAIT, face=('smug', dict(smR=1.0, smL=1.0)), lean=-0.06)
W_SLAM = dict(r=A_(0.25, 0.1, 0.45, palm=(0, -1, 0), fingers='open'), l=body.mirror(A_(0.25, 0.1, 0.45, palm=(0, -1, 0), fingers='open')), lean=0.25, face=('laughing', {}))
WPERF = body.Performer(WIZARD, [(-5.0, W_TALK), (T_SCROLL - 0.3, W_SCROLL, dict(blend=1.0)), (S4 - 0.45, W_WAIT, dict(blend=0.8)),
                                (T_GRIN - 0.1, W_GRIN, dict(blend=0.3)), (T_SLAM - 0.5, W_SLAM, dict(blend=0.4)), (T_SLAM + 0.5, W_GRIN, dict(blend=0.5))], seed=21)
def talking(t): return 1.0 if (t < S4 - 0.3) else 0.0
def wizard_faces(t):
    if in_court(t): return [], None
    P = WPERF.at(t, talk=talking(t)); P['base'] = (WZ[0], 0.0, WZ[1]); P['yaw'] = WZ_YAW
    Q = wizard(P, t); sc = None
    if T_SCROLL - 0.1 <= t < S4 - 0.2:                                     # the glowing scroll between his hands
        u = sm(seg01(t, T_SCROLL - 0.1, T_SCROLL + 0.4)); ch, RW = P['_chest'], P['_RW']
        c = np.asarray(ch, float) + RW @ np.array([0, 1.0 * u - 0.1, 0.26]); SQ, sc = scroll(c, RW, t, glow=u)
        Q += SQ
    return Q, P
BOOK_REST = TC + np.array([0.15, AL.TABLE_TOP, -0.05])
def book_q(t):
    """the 3x-thick tome drops from above onto the table at T_SLAM (squash + bounce)"""
    if t < T_SLAM - 0.3 or in_court(t): return [], None
    u = seg01(t, T_SLAM - 0.3, T_SLAM); y = 2.2 * (1 - u * u)
    b = 0.04 * abs(math.sin((t - T_SLAM) * 16)) * math.exp(-(t - T_SLAM) * 7) if t >= T_SLAM else 0.0
    return giant_book(BOOK_REST + np.array([0, y + b, 0]), 0.1, thick=3.0)

# ======================= camera =======================
SH_HOOK = shot((1.55, 1.68, 3.45), (0.3, 1.35, 5.8), 58, 0.012, 0.02)          # close: fist on the X, the wizard talking behind
SH_SCROLL = shot((-1.35, 1.65, 3.5), (0.25, 1.95, 6.7), 58, 0.008, 0.03)       # the wizard + glowing scroll, the knight looking away
SH_MASH = shot((1.2, 1.9, 3.4), (0.15, 1.35, 6.2), 58, 0.006, 0.02)            # wider: room for the dialogue box low
SH_PROMPT = shot((0.0, 1.75, 3.0), (0.2, 1.55, 6.5), 56, 0.006, 0.02)
SH_BOOK = shot((-1.3, 2.4, 4.1), (0.35, 1.15, 6.15), 62, 0.01, 0.02)             # the book slam + the grin
SH_COURT = shot(tuple(COURT_K + np.array([0.3, 1.65, -3.2])), tuple(COURT_K + np.array([0.0, 1.55, 0.6])), 56, 0.01, 0.03)
SH_MAP = shot(tuple(COURT_K + np.array([0.25, 1.65, -1.75])), tuple(COURT_K + np.array([0.0, 1.45, 0.2])), 54, 0.012, 0.02)
CAM = CamPath([(0, 0, SH_HOOK), (S2 - 0.2, S2 + 0.7, SH_SCROLL), (S3 - 0.5, S3 + 0.3, SH_MASH), (S4 - 0.2, S4 + 0.5, SH_PROMPT),
               (T_PRESS + 0.35, T_PRESS + 1.1, SH_BOOK), (T_WIPE, T_WIPE + 0.001, SH_COURT), (T_MAP - 0.25, T_MAP + 0.6, SH_MAP)])
def cam_at(t):
    sh = CAM(t)
    if T_SLAM <= t < T_SLAM + 0.35:
        k = 1 - seg01(t, T_SLAM, T_SLAM + 0.35); c = np.array(sh['cam']) + np.array([0.04 * math.sin(t * 70), 0.04 * math.cos(t * 63), 0]) * k; sh = dict(sh, cam=tuple(c))
    return sh

# ======================= render =======================
RND_L = Renderer(W, H, fog=AL.FOG); RND_C = Renderer(W, H, fog=AL.COURT_FOG)
STATIC_L = AL.static(); STATIC_C = AL.court_static()
def render3d(t, cam=None):
    sh = cam or cam_at(t); KQ, KP, KX = knight_faces(t)
    if not in_court(t):
        WQ, WP = wizard_faces(t); BQ, BC = book_q(t)
        layers = [STATIC_L, AL.dynamic(t), KQ, WQ, BQ]
        if T_SLAM <= t < T_SLAM + 0.8: layers.append(FX.dust(t, T_SLAM, BOOK_REST, life=0.8, n=14, r0=0.3, r1=1.3, size=0.07, col0=(200, 180, 220), col1=(230, 220, 240), seed=5))
        L = AL.lights(t) + [((sh['cam'][0], sh['cam'][1] + 1.0, sh['cam'][2]), (255, 226, 200), 1.0), ((K0[0] + 0.3, 1.2, K0[1] + 0.4), (120, 180, 255), 0.9 if t < T_STOP else 0.0)]
        fr = Frame3D(RND_L, sh, layers, L, fog=AL.FOG_RANGE, ambient=AL.AMBIENT)
        fr.KP, fr.WP, fr.court, fr.book, fr.map = KP, WP, False, BC, None
        return fr
    layers = [STATIC_C, AL.court_dynamic(t), KQ]
    L = AL.court_lights(t) + [((sh['cam'][0], sh['cam'][1] + 1.0, sh['cam'][2]), (255, 250, 240), 0.8)]
    fr = Frame3D(RND_C, sh, layers, L, fog=AL.COURT_FOG_RANGE, ambient=AL.COURT_AMBIENT)
    fr.KP, fr.WP, fr.court, fr.book, fr.map = KP, None, True, None, KX['map']
    return fr

# ======================= 2D =======================
TITLE_T = BigText([[('SKIP. SKIP.', WHT)], [('WAIT-NO!', (255, 110, 90))]], 0.0, S2 - 0.05, 0.075, sc=11, pop=False, gap=14)
QUESTION = ChoiceBox('LONG NPC DIALOGUE:', ['READ EVERY WORD', 'MASH X & REGRET'], Q_T0, 1e9, cy=0.20)
SUBS = voice_subs(SLUG, VOICE, hil=('skip', 'tutorial', 'wizard', 'clue', 'never', 'mashing', 'cruelest', 'understand', 'repeat', 'memory', 'thicker',
                                    'outside', 'where', 'zero', 'yourself'), line_y={'02_setup': 0.76, '03_mash': 0.32})
GARBLE = 'ABCDEFGHIJKLMNOPRSTUVWY'
def _garble(seed, n):
    r = np.random.default_rng(seed); words = []
    while sum(len(w) + 1 for w in words) < n: words.append(''.join(GARBLE[i] for i in r.integers(0, len(GARBLE), r.integers(2, 7))))
    return ' '.join(words)
READ_LINES = ['...AND IF YOU SKIPPED THIS,', 'THE FINAL BOSS IS YOUR DAD.']
DLG_Y = 0.6
def dialog(cv, t):
    if not (DIALOG[0] <= t < DIALOG[1]): return
    a = sm(seg01(t, DIALOG[0], DIALOG[0] + 0.12)) * (1 - sm(seg01(t, DIALOG[1] - 0.1, DIALOG[1])))
    if a < 0.05: return
    x0, x1 = int(CW * 0.05), int(CW * 0.95); y0 = int(CH * DLG_Y); y1 = y0 + 92
    ps1_panel(cv.d, x0, y0, x1, y1)
    cv.ot('WIZARD', x0 + 12, y0 + 9, (255, 226, 120), 2, o=1)
    reading = READ[0] <= t < READ[1]
    if reading: lines = READ_LINES; col = WHT
    else:
        page = int(t * 14); lines = [_garble(page * 3 + k, 24)[:26] for k in range(3)]; col = (200, 200, 220)
    for k, s in enumerate(lines):
        if not reading:                                                    # motion-blur look: the text smeared sideways
            for dx in (-6, 6): font.text(cv.d, s, x0 + 14 + dx, y0 + 30 + k * 18, (110, 110, 150, 120), 2, None)
        cv.ot(s, x0 + 14, y0 + 30 + k * 18, col, 2, o=1)
    if not reading and int(t * 8) % 2: cv.d.polygon([(x1 - 22, y1 - 16), (x1 - 12, y1 - 16), (x1 - 17, y1 - 9)], fill=(255, 255, 255, 255))
    cv.used = True; cv.boxes.append(('dialogue box', (x0 / CW, y0 / CH, x1 / CW, y1 / CH)))
def x_counter(cv, t):
    if t >= S4 + 0.2: return
    s = f'X MASH: {mash_count(t)}'; sc = 2; w = font.width(s, sc) + 30; x1 = int(CW * 0.95); x0 = x1 - w; y0 = int(CH * 0.028)
    panel(cv.d, x0, y0, x1, y0 + 24, (10, 20, 70, 230), (150, 190, 255))
    cv.d.ellipse([x0 + 6, y0 + 5, x0 + 20, y0 + 19], fill=(60, 120, 255, 255)); font.text(cv.d, 'X', x0 + 10, y0 + 8, (255, 255, 255, 255), 1, None)
    bump = (t * MASH_HZ) % 1.0 < 0.3 and t < T_STOP
    cv.ot(s, x0 + 25, y0 + 5 - (1 if bump else 0), (255, 236, 120) if bump else WHT, sc, o=1)
    cv.boxes.append(('X MASH HUD', (x0 / CW, y0 / CH, x1 / CW, (y0 + 24) / CH)))
def prompt(cv, t):
    if not (PROMPT[0] <= t < PROMPT[1]): return
    a = sm(seg01(t, PROMPT[0], PROMPT[0] + 0.12)) * (1 - sm(seg01(t, PROMPT[1] - 0.1, PROMPT[1])))
    if a < 0.05: return
    rows = [('DID YOU UNDERSTAND?', WHT, 2), ('> NO, REPEAT ALL', (255, 90, 80), 3), ('  YES, CONTINUE', (200, 206, 220), 3)]
    w = max(font.width(s, sc) for s, _, sc in rows) + 40; h = 100; cx = CW // 2; x0 = cx - w // 2; y0 = int(CH * 0.135); x1 = x0 + w     # 14 Dec: up into the ceiling (y 13.5-29 %), clear of the wizard
    ps1_panel(cv.d, x0, y0, x1, y0 + h); y = y0 + 12
    hit = t >= T_PRESS
    for k, (s, col, sc) in enumerate(rows):
        if k == 1:
            blink = int(t * 6) % 2 == 0
            if hit and int((t - T_PRESS) * 14) % 2 == 0: cv.d.rectangle([x0 + 8, y - 3, x1 - 8, y + 7 * sc + 3], fill=(230, 40, 40, 255)); col = WHT
            elif not blink: col = (150, 60, 60)
        xs = x0 + 18 if k else cx - font.width(s, sc) // 2
        cv.ot(s, xs, y, col, sc, o=1); y += 7 * sc + 12
    cv.boxes.append(('DID YOU UNDERSTAND prompt', (x0 / CW, y0 / CH, x1 / CW, (y0 + h) / CH)))
def ui(t, fr):
    cv = Canvas(); x_counter(cv, t); dialog(cv, t); prompt(cv, t)
    if QMARK[0] <= t < QMARK[1] and fr.court:
        u = min(1.0, (t - QMARK[0]) / 0.15); s = '?'; sc = int(3 + 3 * u)
        label_at(cv, fr, head_c(fr.KP, 0.42 + 0.03 * math.sin(t * 4)), s, (190, 190, 196), sc, name='grey ? label')
    return cv
def wipe(arr, t):
    """the library door slams: two dark wooden leaves close in from the sides, then open on the courtyard"""
    if not (T_WIPE - 0.22 <= t < T_WIPE + 0.2): return arr
    k = sm(seg01(t, T_WIPE - 0.22, T_WIPE)) if t < T_WIPE else 1 - sm(seg01(t, T_WIPE + 0.05, T_WIPE + 0.2))
    w = int(FW / 2 * k); out = arr.copy(); col = np.array([86, 52, 30], np.float32)
    out[:, :w] = col; out[:, FW - w:] = col
    if w > 10: out[:, w - 8:w] = 40; out[:, FW - w:FW - w + 8] = 40
    return out
def DECALS_(fr, t):
    D_ = []
    if fr.book is not None:
        tx = text_tex([('CHAPTER 1', (255, 220, 120), 3, 18), ('OF 14', (255, 220, 120), 4, 56)], (190, 100), bg=(120, 40, 36), border=(230, 190, 80), pad=3)
        D_.append((fr.book, tx, dict(light=True, front=(0, 1, 0))))
    if fr.map is not None: D_.append((fr.map, map_tex(t).rotate(180), dict(light=True, front=None)))     # upside down
    return D_
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    arr = ui(t, fr).apply(arr); arr = wipe(arr, t); arr = TITLE_T.apply(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    return arr
def thumbnail(out):
    """spoiler-free: warm purple-gold library, the knight hammering the giant glowing X in front of the annoyed wizard (no prompt, no book)"""
    cam = shot((2.0, 1.5, 4.2), (0.2, 1.45, 5.9), 52)
    return make_thumb(sys.modules[__name__], 0.3, [[('SKIP. SKIP.', WHT)], [('WAIT-NO!', (255, 110, 90))]], out, sc=11, y=0.22, cam=cam)
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if TITLE_T.on(t): boxes.append(('hook text', TITLE_T.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    heads = [('knight', head_c(fr.KP), 0.2)]
    if fr.WP is not None: heads.append(('wizard', head_c(fr.WP), 0.19))
    near = [('knight', knight_q(dict(fr.KP)))]
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.45)
def JUMP_ACTORS():
    def kn(t): P = kstate(t); knight_q(P); return P
    def wz(t): Q, P = wizard_faces(t); return P
    return {'knight': kn, 'wizard': wz}
JUMP_ALLOW = [(T_WIPE - 0.1, T_WIPE + 0.1)]

# ======================= audio =======================
def build_sting(path):
    """0.0 s: fast hard BLIP-BLIP-BLIP (dialogue skip) + a button clack"""
    m = Mix(0.7, (), seed=9)
    for k in range(4): m.tone(k * 0.06, 93 + (k % 2) * 5, 0.04, 0.2, 'sq', duty=0.25, dec=30); m.nb(k * 0.06, 0.012, 2000, 8000, 0.1, 900 + k)
    m.thud(0.0, 160, 0.15, 0.12, 905)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def build_audio(path):
    m = Mix(DUR, (), seed=7); rng = np.random.default_rng(3); n = m.n
    m.bed += m.lowpass_long(rng.normal(0, 1, n), 40, 300) * 0.025                      # big stone room tone
    for k in range(int(T_WIPE * 2)): t0 = rng.uniform(0, T_WIPE - 0.1); x = m.T(0.02); m.put('bed', m.bp(m.noise(0.02, 600 + k), 1500, 6000) * np.exp(-x * 200), t0, 0.004)   # candles
    # ---- music: mysterious harp/organ, riding up with the mashing; then only the empty wind outside
    BPM = 84; st = 60 / BPM / 2; arp = [57, 60, 64, 69, 64, 60, 57, 55, 59, 62, 67, 62]
    def harp(a, b, v=1.0, speed=1.0):
        k = int(math.ceil(a * speed / st))
        while k * st / speed < b:
            tt = k * st / speed; m.tone(tt, arp[k % 12], 0.5, 0.022 * v, 'tri', dec=4, buf='mus'); k += 1
    harp(0.0, S3 - 0.2, 1.0, 1.0); harp(S3 - 0.2, T_STOP, 1.1, 1.6)
    m.pad(0.0, T_STOP + 0.5, [45, 52, 57, 60], 0.018)                                                 # organ bed
    m.pad(T_STOP, T_WIPE, [44, 51, 56], 0.02)                                                         # the tense hold (prompt)
    m.boss_ostinato(T_PRESS + 0.2, T_WIPE - 0.1, 0.025, 120)
    # ---- sfx
    k = 0; tt = 1 / MASH_HZ
    while tt < T_STOP:                                                                                # BLIP-BLIP-BLIP per press
        m.tone(tt, 93 + (k % 3) * 2, 0.035, 0.035, 'sq', duty=0.25, dec=35, buf='ui'); m.thud(tt, 200, 0.025, 0.05, 100 + k); tt += 1 / MASH_HZ; k += 1
    for j in range(int((DIALOG[1] - DIALOG[0]) * 14)):
        t0 = DIALOG[0] + j / 14
        if not (READ[0] <= t0 < READ[1]): m.nb(t0, 0.03, 3000, 9000, 0.012, 200 + j, buf='ui')       # page flips
    m.put('fx', sfx.sparkle(0.9, 8, 210), T_SCROLL, 0.05)
    m.tone(PROMPT[0], 69, 0.25, 0.08, 'sq', duty=0.5, dec=6, buf='ui'); m.tone(PROMPT[0] + 0.12, 57, 0.3, 0.07, 'sq', duty=0.5, dec=5, buf='ui')     # DUT!
    m.thud(T_PRESS, 200, 0.06, 0.1, 220); m.tone(T_PRESS, 45, 0.5, 0.09, 'saw', dec=3, buf='ui'); m.tone(T_PRESS, 46, 0.5, 0.07, 'sq', duty=0.5, dec=3, buf='ui')   # BUZZ
    m.whoosh(T_SLAM - 0.3, 0.3, 0.06, 230); m.put('fx', sfx.impact(0.9, 70, 30, 231), T_SLAM, 0.5); m.thud(T_SLAM, 50, 0.4, 0.6, 232)            # GUM!
    m.tone(T_GRIN, 50, 0.6, 0.03, 'saw', dec=2, glide=0.1, buf='mus')
    m.thud(T_WIPE, 70, 0.4, 0.5, 240); m.clank(T_WIPE + 0.03, 0.06, 241, 0.7)                        # the door slams
    m.cut('mus', T_WIPE - 0.02)
    w_ = m.lowpass_long(rng.normal(0, 1, n), 200, 1200) * 0.03                                          # empty wind outside
    i0 = int(T_WIPE * SR); env = np.clip((np.arange(n) - i0) / (0.5 * SR), 0, 1) * (0.7 + 0.3 * np.sin(np.arange(n) / SR * 1.3)); m.bed += w_ * env
    m.tone(T_Q, 76, 0.2, 0.035, 'tri', dec=6, glide=0.3, buf='ui')                                     # the "?" boop
    m.nb(T_MAP, 0.3, 1000, 5000, 0.03, 250)                                                             # paper unfolds
    m.menu_tick(Q_T0, 0.05)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'dsk', SLUG)
