"""YOU LOST A FIGHT TO A BARREL (barrel_fight, 26 Dec 2026; story by Claude, approved by Enes).
Title: Why do RPG shops always have so many barrels? Set: scenes/item_shop (first use: burgundy + warm lantern gold) + the secret sword wall
(assets/barrel_fight_props). Cast: the series knight, the shopkeeper (assets/tavern_keeper).
Visual joke without sound: the sword snaps on a barrel, he goes on with fists / head / feet, 60 barrels later he holds one coin and a splinter;
the shopkeeper sips his coffee and smiles: behind the curtain hangs a whole wall of the same sword. The hero is CUSTOMER OF THE YEAR.
Baits (CLAUDE.md s.9): voice "fifty-nine" vs BARRELS: 60; TODAY'S PLAN board (4. BUY A YACHT); the blue choice box; the jab at barrel smashers.
    python examples/barrel_fight.py timings | TEST=0,3.2,12 python examples/barrel_fight.py | PART=qa python examples/barrel_fight.py
    bash tools/short_final_runner.sh barrel_fight brf"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.item_shop as IS
from scenes import kit
from scenes.kit import Decal, rows_centered
from assets.tavern_keeper import KEEPER, keeper, coffee_mug
from assets.wooden_barrel import wooden_barrel
from assets.barrel_fight_props import burst, apple, blade_piece, stump, splinter, coin, curtain, sword_rack, board, portrait_frame
from nightkit import sfx, fx as FX

SLUG = 'barrel_fight'; TITLE = 'Why do RPG shops always have so many barrels?'
BEATS = [('01_hook', 0.05, 3.3, 'frame 0: overhead chop at a barrel, the SWORD snaps at 0.42 s, the blade spins off; he stares at the stump', ''),
         ('02_apples', 3.5, 6.3, 'the barrel wobbles, its lid pops off (apples); one apple rolls out and bumps his boot', ''),
         ('03_punch', 6.6, 9.9, 'looks at the stump, tosses it over his shoulder, punches the barrel to pieces', ''),
         ('04_total', 10.2, 14.6, 'headbutt, flying kick, the rest of the shop bursts, BARRELS: 60; one coin + a giant splinter', ''),
         ('05_smile', 14.9, 18.0, 'glide to the counter: staves fly past, the shopkeeper sips his coffee and smiles', ''),
         ('06_price', 18.3, 22.6, "finger snap: the curtain opens - TODAY'S PLAN + a wall of identical swords, 500 G", ''),
         ('07_model', 22.9, 25.8, 'the golden frame: CUSTOMER OF THE YEAR (the knight, thumbs up, broken sword); he toasts to it', ''),
         ('08_loop', 26.2, 29.1, 'buys the sword over the counter, turns round, a new barrel is waiting, sword up (-> frame 0); choice box', '')]
VOICE, DUR = place_voice_tight(SLUG, {}, gap=0.36, lead=0.08, last_gap=0.35, measure=True)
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
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone from Kokoro am_michael (tools/tts/shv.py bfv, seed 3000, one pass, speed 1.25)'))
S_ = {k: v[0] for k, v in VS_.items()}; E_ = {k: v[1] for k, v in VS_.items()}

# ======================= beats (tied to the spoken words) =======================
T_CHOP = 0.2; T_HIT = 0.42
HOOK_T1 = E_['01_hook'] - 0.1
T_STARE = T_HIT + 0.55                                                     # looks at the stump in his hand
T_WOB = S_['02_apples'] + 0.1                                              # the barrel wobbles
T_LID = word_t('02_apples', 'health', S_['02_apples'] + 1.0) + 0.1         # the lid pops
T_ROLL = (T_LID + 0.25, word_t('02_apples', 'apples', S_['02_apples'] + 2.3) + 0.1)
T_SHOW = S_['03_punch'] + 0.05                                             # holds the stump up once more
T_TOSS = word_t('03_punch', 'breaks', S_['03_punch'] + 1.75) + 0.05
T_PUNCH = word_t('03_punch', 'punching', S_['03_punch'] + 2.75) + 0.05
T_RUN = (max(S_['04_total'] - 0.25, T_PUNCH + 0.3), 0.0); T_RUN = (T_RUN[0], T_RUN[0] + 0.62)
T_HEAD = max(word_t('04_total', 'bare', S_['04_total'] + 0.95) + 0.05, T_RUN[1] + 0.22)
T_JUMP = max(word_t('04_total', 'screaming', S_['04_total'] + 1.55) - 0.05, T_HEAD + 0.32)
T_KICK = T_JUMP + 0.42; T_LANDK = T_JUMP + 0.55
T_DOM = [T_KICK + 0.1 + 0.075 * k for k in range(9)]                        # the other barrels burst in a row
T_FACE = (T_LANDK + 0.1, T_LANDK + 0.55)                                   # turns to the camera
T_COIN = word_t('04_total', 'one', S_['04_total'] + 3.0) - 0.05
T_SPL = word_t('04_total', 'splinter', S_['04_total'] + 3.8) - 0.1
COUNT = (S_['04_total'] + 0.05, E_['04_total'] + 0.1)
T_L5 = (S_['05_smile'] - 0.25, S_['05_smile'] + 0.7)
T_SIP = word_t('05_smile', 'wrecking', S_['05_smile'] + 1.3)
T_SMILE = word_t('05_smile', 'smiling', S_['05_smile'] + 2.5) - 0.15
T_STEP = (E_['05_smile'] - 0.05, E_['05_smile'] + 0.5)                     # steps aside
T_SNAP = S_['06_price'] + 0.08
T_CURT = (T_SNAP + 0.04, T_SNAP + 0.42)
T_PRICE = word_t('06_price', 'new', S_['06_price'] + 2.2) - 0.1            # arm sweeps to the swords
T_L7 = (S_['07_model'] - 0.25, S_['07_model'] + 0.6)
T_TOAST = word_t('07_model', 'entire', S_['07_model'] + 1.7) - 0.1
T_L8 = (S_['08_loop'] - 0.45, S_['08_loop'] + 0.4)
T_KWALK = (E_['07_model'] - 0.35, S_['08_loop'] + 0.85)                    # the shopkeeper goes back to the counter middle
T_GIVE = word_t('08_loop', 'sword', S_['08_loop'] + 1.75)
T_TURN = (max(word_t('08_loop', 'turn', S_['08_loop'] + 2.1) - 0.12, T_GIVE + 0.18), 0.0); T_TURN = (T_TURN[0], T_TURN[0] + 0.58)
T_UP = DUR - 0.5
T_HIDE = T_L5[1]; T_BACK = T_L7[1]                                         # off camera: the knight goes from the wreck to the counter, the floor is swept
Q_T0 = DUR - 2.6
POPUPS = [('hook text', 0.0, HOOK_T1), ('barrel counter', *COUNT), ('closing question', Q_T0, DUR)]

# ======================= places =======================
B0 = np.array([0.0, 0.0, 2.7]); B1 = np.array([-1.75, 0.0, 2.9]); B2 = np.array([-3.4, 0.0, 3.0])
K0 = np.array([0.0, 0.0, 3.55]); K1 = np.array([-0.95, 0.0, 2.95]); K2 = np.array([-2.55, 0.0, 3.0]); KC = np.array([0.0, 0.0, 4.02])
DRESS = [(-4.05, 0, 0.65), (-4.05, 0, 1.4), (-4.05, 0.9, 1.02), (-4.05, 0, 4.3), (-4.05, 0, 5.05), (-4.05, 0.9, 4.68), (3.95, 0, 0.7), (3.95, 0, 1.45), (3.95, 0.9, 1.08)]
RACK_C = np.array([0.95, 0.0, 7.3]); RACK_W = 3.6
PLAN_C = np.array([0.95, 2.4, 7.2]); PRICE_C = np.array([0.95, 1.78, 7.16]); FRAME_C = np.array([3.72, 1.95, 7.25])
MK_A = np.array([0.95, 0.0, 5.82]); MK_B = np.array([1.8, 0.0, 6.0]); MK_F = np.array([2.35, 0.0, 6.1]); MK_C = np.array([0.1, 0.0, 5.8])

# ======================= set =======================
_ST = None
def set_static():
    """item_shop without the junk pile and the counter bucket (his path) + the rack, the plan, the frame"""
    global _ST
    if _ST is None:
        def drop(f):
            c = np.mean(np.asarray(f['p'], float), 0)
            if tuple(f['col']) == (240, 196, 70) and c[1] < 0.05: return True                  # the pile's flat coin on the floor
            return (abs(c[0] - IS.PILE_C[0]) < 0.95 and abs(c[2] - IS.PILE_C[2]) < 0.68 and 1e-4 < c[1] < 0.9) or (abs(c[0] + 1.2) < 0.4 and 1.09 < c[1] < 1.7 and abs(c[2] - 4.95) < 0.4)
        _ST = [f for f in IS.static() if not drop(f)] + sword_rack(RACK_C, RACK_W, 9, y=1.52) + board(PLAN_C, 2.5, 0.92) + board(PRICE_C, 1.9, 0.2, face=(120, 24, 34)) + portrait_frame(FRAME_C, 1.0, 1.32)
        _ST += board(FRAME_C - np.array([0, 0.98, 0.0]), 1.35, 0.36, face=(60, 30, 34))
    return _ST
_DB = [wooden_barrel(p, 0.7 * i, 1.0) for i, p in enumerate(DRESS)]
def restocked(t): return t < T_PUNCH or t >= T_BACK
OWN_C = np.array([0.28, 1.05, 5.16]); TAG_C = OWN_C + np.array([0.0, 0.25, -0.25])      # his own untouched barrel, price tag 1 G
_OWN = wooden_barrel(OWN_C, 0.2, 0.62) + board(TAG_C, 0.5, 0.17, face=(240, 228, 196))
def own_on(t): return T_PUNCH <= t < T_BACK
T_CLOSE = (T_L8[1] + 0.05, T_L8[1] + 0.6)                                  # the secret is safe again: the curtain slides shut on camera
def curtain_u(t): return motion.glide(seg01(t, *T_CURT)) * (1 - motion.glide(seg01(t, *T_CLOSE)))
def barrels(t):
    Q = []; swept = t >= T_BACK
    # the hero barrel: wobbles, lid pops, apples; bursts at the punch
    if t < T_PUNCH or swept:
        wob = 0.0
        if T_HIT <= t < T_HIT + 0.4: wob = 0.03 * math.sin((t - T_HIT) * 60) * (1 - seg01(t, T_HIT, T_HIT + 0.4))
        if T_WOB <= t < T_LID: wob = 0.045 * math.sin((t - T_WOB) * 22) * seg01(t, T_WOB, T_LID)
        BQ = wooden_barrel(B0, 0.3, 1.0)
        if abs(wob) > 1e-4:
            from final_boss import xform
            Rw = hd.Rz(wob); xform(BQ, lambda p: tuple(B0 + Rw @ (np.asarray(p, float) - B0)))
        Q += BQ
        if T_LID <= t < T_PUNCH:                                          # heaped apples on top + the lid flying to the -x side
            k = sm(seg01(t, T_LID, T_LID + 0.12))
            for i in range(9):
                a = i * 2.4; r = 0.0 if i == 0 else 0.13 + 0.07 * (i % 2); Q += apple(B0 + np.array([r * math.cos(a), 0.9 + (0.07 if i else 0.13) * k, r * math.sin(a)]), 1.15, hd.Ry(a))
            u = seg01(t, T_LID, T_LID + 0.6); p = B0 + np.array([-0.95 * u, 0.93 + 0.9 * 4 * u * (1 - u) * 0.7 - 0.89 * u, -0.35 * u])
            Q += tag(hd.lathe(p, hd.Ry(0.5) @ hd.Rx((1 - u) * 9), [(0.0, 0.0), (0.27, 0.0), (0.27, 0.025), (0.0, 0.025)], 12, (96, 60, 34)), 'wood')
    if T_ROLL[0] <= t < T_PUNCH + 0.4:                                    # one apple rolls out, drops, bumps his boot
        u = seg01(t, *T_ROLL); g = np.array([0.13, 0.0, 3.3]); a = B0 + np.array([0.12, 1.02, 0.12]); fall = min(1.0, u / 0.45)
        p = a + (g - a) * u; p[1] = lerp(1.02, 0.062, fall * fall) + (0.16 * abs(math.sin(PI * (u - 0.45) / 0.3)) * (1 - u) if u > 0.45 else 0.0)
        if u >= 1: p = g + np.array([0.0, 0.062, -0.05 * math.sin(PI * seg01(t, T_ROLL[1], T_ROLL[1] + 0.3))])
        k = sm(seg01(t, T_TOSS + 0.02, T_TOSS + 0.3)); p = p + np.array([0.34 * k, 0, 0.05 * k])       # his step into the boxing stance nudges it aside
        Q += apple(p, 1.25, hd.Rz(-k * 5) @ hd.Rx(u * 11))
    if not swept:
        if t < T_HEAD: Q += wooden_barrel(B1, 0.9, 1.0)
        if t < T_KICK: Q += wooden_barrel(B2, 1.7, 1.0)
        Q += burst(t, T_PUNCH, B0, [(0.95, PI + 0.55)], 1.0, 1, apples=11)
        Q += burst(t, T_HEAD, B1, [(-0.75, 0.55), (PI - 0.6, PI + 0.8)], 0.85, 2)
        Q += burst(t, T_KICK, B2, [(PI + 0.35, 2 * PI - 0.35)], 0.95, 3)
        for k, (p, t0) in enumerate(zip(DRESS, T_DOM)):
            if t < t0: Q += _DB[k]
            else:
                sx = 1 if p[0] < 0 else -1; mid = sx * PI / 2; Q += burst(t, t0, p, [(mid - 0.9, mid + 0.9)], 0.7, 10 + k)
    else:
        Q += wooden_barrel(B1, 0.9, 1.0) + wooden_barrel(B2, 1.7, 1.0)
        for q_ in _DB: Q += q_
    if own_on(t): Q += _OWN
    if T_L5[0] + 0.2 <= t < T_STEP[0]:                                       # staves keep flying past while the shopkeeper smiles
        for k in range(4):
            t0 = T_L5[1] - 0.15 + 0.62 * k
            if t0 <= t < t0 + 0.7:
                u = (t - t0) / 0.7; sd = -1 if k % 2 == 0 else 1
                p = np.array([lerp(-1.5, 2.6, u) if sd < 0 else lerp(2.9, -1.2, u), 1.25 + 0.75 * math.sin(PI * u) + 0.12 * (k % 3), 4.42]); R = hd.Rz(t * 11 + k) @ hd.Rx(0.4)
                Q += tag(hd.bx(tuple(p), R, (0.05, 0.3, 0.012), (150, 98, 56)), 'wood')
                if k == 2: Q += apple(p + np.array([0.25, 0.2, 0.0]), 1.1, hd.Rz(t * 9))
    return Q

# ======================= the knight =======================
A_ = body.arm
FWD = lambda x, y, z, f='grip': A_(x, y, z, palm=(-1, 0, 0.1), pole=(1, -0.7, -0.4), fingers=f)
RAISE = dict(r=FWD(0.12, 0.52, 0.02), l=body.mirror(FWD(0.02, 0.44, 0.06)), lean=-0.16, head=(0.0, 0.12, 0.0), face=('angry', {}), rf=(0.12, 0.075, 0.16), lf=(-0.12, 0.075, -0.18))
CHOP = dict(r=FWD(0.06, -0.16, 0.46), l=body.mirror(FWD(0.0, -0.24, 0.4)), lean=0.24, crouch=0.06, head=(0.0, 0.2, 0.0), face=('angry', {}), rf=(0.12, 0.075, 0.16), lf=(-0.12, 0.075, -0.18))
JOLT = dict(CHOP, lean=0.1, face=('shocked', {}), osc=[('side', None, 0.05, 9.0), ('rhc', 1, 0.02, 11.0)])
STARE = dict(r=FWD(0.14, 0.02, 0.4), l=body.mirror(A_(0.27, -0.4, 0.08, fingers='spread')), lean=-0.02, head=(0.08, 0.16, 0.0), face=('shocked', dict(open=0.45)), osc=[('rhc', 1, 0.012, 1.4)])
GLANCE = dict(STARE, r=FWD(0.24, -0.2, 0.3), head=(0.0, 0.42, 0.06), face=('neutral', dict(eyesR=1.15, eyesL=1.15, browR=0.7, browL=0.1)), osc=[('side', None, 0.03, 0.7)])
APPLE = dict(GLANCE, head=(-0.05, 0.62, 0.0), lean=0.1, face=('deadpan', {}), osc=[('head', 2, 0.05, 0.8)])
SHOW = dict(STARE, r=FWD(0.13, 0.06, 0.38), head=(0.08, 0.1, 0.0), face=('angry', dict(open=0.1, teeth=0.0)), osc=[('rhc', 0, 0.012, 7.0)])
TOSS = dict(r=A_(0.4, 0.3, -0.12, palm=(0, 0, 1), pole=(1, 0.2, -0.5), fingers='open'), l=body.mirror(A_(0.26, -0.3, 0.16, fingers='fist')), lean=-0.06, head=(0.0, 0.1, 0.0), face=('angry', {}))
FIST_B = dict(r=A_(0.24, -0.12, -0.12, palm=(-1, 0, 0), pole=(1, 0.0, -1.0), fingers='fist'), l=body.mirror(A_(0.2, -0.05, 0.34, palm=(-1, 0, 0), pole=(1, -0.8, 0), fingers='fist')),
              twist=-0.4, lean=0.06, crouch=0.1, head=(0.0, 0.2, 0.0), face=('angry', {}), rf=(0.12, 0.075, -0.16), lf=(-0.12, 0.075, 0.2))
PUNCH = dict(r=A_(0.02, -0.26, 0.6, palm=(0, -1, 0), pole=(1, -0.4, -0.2), fingers='fist'), l=body.mirror(A_(0.22, -0.16, 0.08, palm=(-1, 0, 0), pole=(1, 0, -1), fingers='fist')),
             twist=0.4, lean=0.32, crouch=0.16, head=(0.0, 0.0, 0.0), face=('angry', dict(open=0.9)), rf=(0.12, 0.075, -0.16), lf=(-0.12, 0.075, 0.24))
RUNP = dict(**body.both(A_(0.25, -0.22, 0.2, fingers='fist')), lean=0.24, head=(0.0, -0.1, 0.0), face=('angry', dict(open=0.9)), osc=[('rhc', 2, 0.07, 3.0), ('lhc', 2, -0.07, 3.0)])
HB_BACK = dict(**body.both(A_(0.3, -0.3, -0.14, fingers='fist')), lean=-0.28, crouch=0.08, head=(0.0, -0.3, 0.0), face=('angry', dict(open=0.9)))
HB = dict(**body.both(A_(0.32, -0.12, -0.24, fingers='fist')), lean=1.0, crouch=0.3, head=(0.0, 0.15, 0.0), face=('angry', dict(eyesR=0.1, eyesL=0.1)), rf=(0.12, 0.075, 0.2), lf=(-0.12, 0.075, -0.2))
COIL = dict(**body.both(A_(0.28, -0.35, -0.2, fingers='fist')), lean=0.3, crouch=0.26, head=(0.0, -0.1, 0.0), face=('angry', dict(open=1.0)))
KICK = dict(**body.both(A_(0.36, 0.12, -0.08, fingers='fist')), lean=-0.3, head=(0.0, 0.2, 0.0), face=('angry', dict(open=1.0)), rf=(0.08, 0.58, 0.68), lf=(-0.1, 0.42, -0.12))
LANDP = dict(**body.both(A_(0.32, -0.28, 0.14, fingers='spread')), lean=0.2, crouch=0.24, head=(0.0, 0.0, 0.0), face=('angry', dict(open=0.8)))
PANT = dict(**body.both(A_(0.24, -0.34, 0.2, fingers='fist')), lean=0.14, crouch=0.04, head=(0.0, 0.1, 0.0), face=('laughing', {}), osc=[('lean', None, 0.05, 2.4), ('rshrug', 1, 0.015, 2.4), ('lshrug', 1, 0.015, 2.4)])
COINP = dict(r=A_(0.27, -0.06, 0.4, palm=(-0.2, 0, 1), pole=(1, -0.8, -0.1), fingers='pinch'), l=body.mirror(A_(0.24, -0.3, 0.2, fingers='open')), lean=0.0, head=(0.2, 0.05, 0.0), face=('proud', {}), osc=[('rhc', 1, 0.014, 1.6)])
SPLP = dict(r=A_(0.27, -0.12, 0.36, palm=(-0.2, 0, 1), pole=(1, -0.8, -0.1), fingers='pinch'), l=body.mirror(A_(0.27, 0.02, 0.38, palm=(-0.15, 0.1, 1), pole=(1, -0.8, -0.1), fingers='spread')), lean=-0.05, head=(-0.3, 0.1, 0.0),
            face=('shocked', dict(eyesR=1.35, eyesL=1.35)), osc=[('lhc', 0, 0.012, 9.0)])
WAITC = dict(r=A_(0.2, -0.12, 0.34, palm=(-0.3, 1, 0), pole=(1, -0.8, -0.2), fingers='open'), l=body.mirror(A_(0.2, -0.12, 0.34, palm=(-0.3, 1, 0), pole=(1, -0.8, -0.2), fingers='open')), lean=0.08, head=(0.0, 0.05, 0.0), face=('laughing', {}),
             osc=[('rhc', 1, 0.02, 3.0), ('lhc', 1, 0.02, 3.0)])
GOTIT = dict(r=FWD(0.2, 0.0, 0.36), l=body.mirror(body.REST), head=(0.0, 0.0, 0.0), face=('proud', {}))
KPERF = body.Performer(KS, [(-5.0, RAISE), (T_CHOP, CHOP, dict(blend=0.2)), (T_HIT, JOLT, dict(blend=0.1)), (T_STARE, STARE, dict(blend=0.4)), (T_WOB - 0.35, GLANCE, dict(blend=0.45)),
                            (T_ROLL[0] + 0.35, APPLE, dict(blend=0.4)), (T_SHOW - 0.2, SHOW, dict(blend=0.4)), (T_TOSS - 0.12, TOSS, dict(blend=0.3)), (T_TOSS + 0.24, FIST_B, dict(blend=0.5)),
                            (T_PUNCH - 0.12, PUNCH, dict(blend=0.12)), (T_RUN[0] - 0.1, RUNP, dict(blend=0.38)), (T_RUN[1] - 0.14, HB_BACK, dict(blend=0.36)), (T_HEAD - 0.13, HB, dict(blend=0.13)),
                            (T_JUMP - 0.2, COIL, dict(blend=0.18)), (T_JUMP + 0.04, KICK, dict(blend=0.2)), (T_LANDK - 0.06, LANDP, dict(blend=0.14)), (T_FACE[0] + 0.1, PANT, dict(blend=0.35)),
                            (T_COIN - 0.3, COINP, dict(blend=0.35)), (T_SPL - 0.1, SPLP, dict(blend=0.28)), (T_HIDE + 0.3, WAITC, dict(blend=0.2)), (T_GIVE + 0.02, GOTIT, dict(blend=0.42)),
                            (T_UP - 0.1, RAISE, dict(blend=0.52))], seed=91)
TREAS_CAM = np.array([-2.05, 1.45, 1.45])
YAW_K1 = ang_to(K0, K1); YAW_L = -PI / 2; YAW_CAM = ang_to(K2, TREAS_CAM)
def kloco(t):
    """(base, yaw, walk phase or None, stride)"""
    if t < T_RUN[0]: return K0, PI, None, 0.4
    if t < T_RUN[1]:
        u = seg01(t, *T_RUN); d = float(np.linalg.norm(K1 - K0)); yw = angl(PI, YAW_K1, sm(min(1, u * 3.5))) if u < 0.7 else angl(YAW_K1, YAW_L, sm((u - 0.7) / 0.3))
        return K0 + (K1 - K0) * u, yw, d * u * PI / (2 * 0.4), 0.4
    if t < T_JUMP: return K1, YAW_L, None, 0.4
    if t < T_LANDK:
        u = seg01(t, T_JUMP, T_LANDK); p = K1 + (K2 - K1) * (u * 0.9 + 0.1 * u * u); p = p + np.array([0, 0.42 * 4 * u * (1 - u), 0]); return p, YAW_L, None, 0.4
    if t < T_HIDE: return K2, angl(YAW_L, YAW_CAM, sm(seg01(t, *T_FACE))), None, 0.4
    if t < T_TURN[0]: return KC, 0.0, None, 0.3
    u = seg01(t, T_TURN[0] + 0.2, T_UP + 0.1); d = float(np.linalg.norm(K0 - KC))
    return KC + (K0 - KC) * u, angl(0.0, PI, sm(seg01(t, *T_TURN))), (d * u * PI / (2 * 0.24) if 0 < u < 1 else None), 0.24
def kstate(t):
    base, yaw, ph, st = kloco(t)
    P = KPERF.at(t, walk=ph, stride=st, walk_w=1.0) if ph is not None else KPERF.at(t)
    P['base'] = tuple(base); P['yaw'] = yaw; P['cape_t'] = t
    if t >= T_HIDE and t < T_GIVE + 0.25:                                  # both hands reach for the new sword
        w = sm(seg01(t, T_GIVE - 0.45, T_GIVE - 0.05)) * (1 - sm(seg01(t, T_GIVE + 0.05, T_GIVE + 0.25)))
        if w > 0: set_hand(KS, P, 'r', HAND_PT + np.array([0.0, -0.02, -0.06]), w)
    return P
HAND_PT = np.array([0.12, 1.34, 4.78])
def sword_ang(t):
    """blade angle from straight up (0) forward-down (> pi/2) in the knight's own frame"""
    if t < T_HIT + 0.05: return lerp(-0.75, 1.62, seg01(t, T_CHOP + 0.02, T_HIT) ** 1.6)
    if t < T_WOB - 0.3: return lerp(1.62, 0.28, sm(seg01(t, T_STARE, T_STARE + 0.4)))
    if t < T_SHOW: return lerp(0.28, 1.15, sm(seg01(t, T_WOB - 0.3, T_WOB + 0.1)))
    if t < T_HIDE: return lerp(1.15, 0.12, sm(seg01(t, T_SHOW - 0.0, T_SHOW + 0.35)))
    return lerp(0.35, -0.75, sm(seg01(t, T_UP - 0.1, T_UP + 0.42)))
def sword_d(P, t): a = sword_ang(t); return hd.Ry(P['yaw']) @ np.array([0.0, math.cos(a), math.sin(a)])
STUMP_LAND = np.array([0.95, 0.03, 4.15]); _REL = None
_OFF = None
def _offer():
    """grip + direction of the offered sword in the last frame before the knight takes it"""
    global _OFF
    if _OFF is None: P = mstate(T_GIVE - 1e-3); keeper(P); d = np.array([0.18, 0.93, 0.3]); _OFF = (grip_pt(P, 'r', 0.05, 0.0) + np.array([-0.02, 0.06, -0.2]), d / np.linalg.norm(d))
    return _OFF
def knight_faces(t):
    global _REL
    P = kstate(t); X = {}
    if T_HIDE <= t < T_BACK: X['off'] = True; QEA.knight(P); return [], P, X
    full = t < T_HIT or t >= T_GIVE
    Q = QEA.knight(P)
    if t < T_TOSS + 0.02 or full:
        g = P.get('_rgrip'); g = grip_pt(P, 'r', 0.05, 0.0) if g is None else np.asarray(g, float); d = sword_d(P, t)
        if full:
            up = np.asarray(P['_rpalm'], float)
            if t >= T_GIVE:                                                # handover: from the shopkeeper's hand into his glove; the flat of the blade stays to the camera in the turn
                g0, d0 = _offer(); kp = sm(seg01(t, T_GIVE - 0.04, T_GIVE + 0.1)); k = sm(seg01(t, T_GIVE, T_GIVE + 0.4)); ku = sm(seg01(t, T_TURN[1] - 0.12, T_TURN[1] + 0.12))
                g = g0 + (g - g0) * kp; d = d0 + (d - d0) * k; d = d / np.linalg.norm(d); up = np.array([0, 0, -1.0]) * (1 - ku) + up * ku
            Q += tag(hd.sword(tuple(g), tuple(d), tuple(up), length=0.85), 'metal')
        else: Q += stump(g, d, P['_rpalm'])
        X['grip'] = (g, d)
    elif t < T_HIDE:                                                       # the stump flies over his shoulder and lies by the counter
        if _REL is None: Pr = kstate(T_TOSS); QEA.knight(Pr); _REL = grip_pt(Pr, 'r', 0.05, 0.0)
        u = seg01(t, T_TOSS, T_TOSS + 0.6); p = _REL + (STUMP_LAND - _REL) * u; p[1] += 0.55 * 4 * u * (1 - u); a = (1 - u) * 13
        Q += stump(p, np.array([math.sin(a) * 0.4 + 0.6, math.sin(a), math.cos(a)]) if u < 1 else np.array([0.8, 0.0, 0.6]), (0, 0, 1) if u < 1 else (0, 1, 0))
    if T_COIN - 0.35 <= t < T_HIDE:
        c = grip_pt(P, 'r', 0.1, 0.0) + np.array([0, 0.045, 0]); Q += coin(c, hd.Ry(YAW_CAM + 0.6 * math.sin(t * 2.6)) @ np.array([0, 0, 1.0]), 0.058); X['coin'] = c
    if T_KICK + 0.05 <= t < T_HIDE:                                        # the giant splinter in his left glove
        g = grip_pt(P, 'l', 0.05, 0.02); Q += splinter(g, P['_lpalm'] * 0.7 + np.array([0, 0.75, 0])); X['spl'] = g
    return Q, P, X
def blade_faces(t):
    """the snapped blade: spins up and away, sticks in the ceiling beam and quivers there"""
    if not (T_HIT <= t < T_HIDE): return []
    a = B0 + np.array([0.0, 1.08, 0.1]); b = np.array([-0.25, 2.96, 2.02]); u = seg01(t, T_HIT, T_HIT + 0.5); p = a + (b - a) * u; p[1] += 0.12 * 4 * u * (1 - u)
    if u < 1: s_ = (1 - u) * 17; d = np.array([0.35 * math.sin(s_), math.cos(s_), math.sin(s_)])
    else: w = 0.16 * math.sin((t - T_HIT - 0.5) * 34) * math.exp(-(t - T_HIT - 0.5) * 5); d = np.array([0.18 + w, 1.0, 0.05])
    return blade_piece(p, d, (1.0, 0, 0.3))

# ======================= the shopkeeper =======================
MUG_L = lambda y=-0.1, z=0.3, x=0.17: body.mirror(A_(x, y, z, palm=(-1, 0.1, 0.2), pole=(1, -0.8, -0.2), fingers='grip'))
KEEP = dict(r=A_(0.27, -0.24, 0.3, palm=(0, -1, 0), pole=(1, -0.6, -0.4), fingers='relaxed'), l=MUG_L(), lean=0.06, head=(0.0, 0.05, 0.0), face=('deadpan', dict(eyesR=0.7, eyesL=0.7, smR=0.2, smL=0.2)), osc=[('side', None, 0.03, 0.5)])
SIP = dict(KEEP, l=MUG_L(0.13, 0.27, 0.05), lean=-0.02, head=(0.0, -0.1, 0.0), face=('deadpan', dict(eyesR=0.35, eyesL=0.35)))
GRIN = dict(KEEP, l=MUG_L(-0.06, 0.32, 0.19), lean=0.02, head=(0.0, 0.0, 0.1), face=('smug', dict(smR=1.0, smL=0.9, cheekR=0.9, cheekL=0.8, eyesR=0.6, eyesL=0.55, look=(0.0, 0.0))), osc=[('head', 2, 0.04, 0.7), ('side', None, 0.02, 0.5)])
SNAPP = dict(GRIN, r=A_(0.4, 0.2, 0.3, palm=(-0.4, 0, 1), pole=(1, -0.7, -0.1), fingers='pinch'))
PRESENT = dict(GRIN, r=A_(0.52, 0.02, 0.16, palm=(0.2, 0.6, 1), pole=(1, -0.7, -0.4), fingers='open'), head=(-0.25, 0.0, 0.08), osc=[('rhc', 1, 0.02, 0.8), ('side', None, 0.02, 0.5)])
TOASTP = dict(GRIN, l=MUG_L(0.22, 0.4, 0.26), head=(0.35, -0.1, 0.0), face=('proud', {}), osc=[('lhc', 1, 0.015, 1.2)])
HANDOVER = dict(r=A_(0.12, -0.02, 0.5, palm=(0, 1, 0), pole=(1, -0.8, -0.2), fingers='grip'), l=MUG_L(-0.12, 0.26, 0.24), lean=0.12, head=(0.0, 0.08, 0.0), face=('smug', dict(smR=1.0, smL=0.9, eyesR=0.6, eyesL=0.55, look=(0.0, 0.0))), osc=[('side', None, 0.02, 0.6)])
MPERF = body.Performer(KEEPER, [(-5.0, KEEP), (T_SIP - 0.35, SIP, dict(blend=0.35)), (T_SMILE - 0.35, GRIN, dict(blend=0.4)), (T_SNAP - 0.42, SNAPP, dict(blend=0.4)), (T_SNAP + 0.16, PRESENT, dict(blend=0.35)),
                                (T_L7[0], GRIN, dict(blend=0.95)), (T_TOAST - 0.2, TOASTP, dict(blend=0.35)), (T_KWALK[0] + 0.1, HANDOVER, dict(blend=0.9)), (T_GIVE + 0.15, GRIN, dict(blend=0.4))], seed=92)
def mloco(t):
    if t < T_STEP[0]: return MK_A, PI, None
    if t < T_KWALK[0]:
        yw = angl(PI, PI - 0.25, sm(seg01(t, *T_STEP))); yw = angl(yw, 1.45, sm(seg01(t, T_L7[0], T_L7[0] + 0.95)))
        if t >= T_L7[0]:
            u = seg01(t, T_L7[0] + 0.1, T_L7[1]); d = float(np.linalg.norm(MK_F - MK_B)); return MK_B + (MK_F - MK_B) * sm(u), yw, (d * sm(u) * PI / (2 * 0.25) if 0 < u < 1 else None)
        u = seg01(t, *T_STEP); d = float(np.linalg.norm(MK_B - MK_A))
        return MK_A + (MK_B - MK_A) * sm(u), yw, (d * sm(u) * PI / (2 * 0.25) if 0 < u < 1 else None)
    u = seg01(t, *T_KWALK); d = float(np.linalg.norm(MK_C - MK_F)); yw = angl(1.45, PI, sm(min(1.0, u * 1.6)))
    return MK_F + (MK_C - MK_F) * sm(u), yw, (d * sm(u) * PI / (2 * 0.25) if 0 < u < 1 else None)
SWORD_REST = np.array([-0.05, 1.1, 5.08]); T_LIFT = (T_KWALK[1] - 0.1, T_KWALK[1] + 0.25)
def mstate(t):
    p, yw, ph = mloco(t); P = MPERF.at(t, walk=ph, stride=0.25, walk_w=1.0) if ph is not None else MPERF.at(t)
    P['base'] = tuple(p); P['yaw'] = yw
    if T_KWALK[1] - 0.5 <= t < T_KWALK[1] + 0.3:                           # reaches down to the sword on the counter
        w = sm(seg01(t, T_KWALK[1] - 0.5, T_KWALK[1] - 0.12)) * (1 - sm(seg01(t, T_KWALK[1] - 0.05, T_KWALK[1] + 0.3)))
        if w > 0: set_hand(KEEPER, P, 'r', SWORD_REST + np.array([0.02, 0.04, 0.14]), w)
    if t >= T_KWALK[1] - 0.2:
        w = sm(seg01(t, T_GIVE - 0.55, T_GIVE - 0.1)) * (1 - sm(seg01(t, T_GIVE + 0.05, T_GIVE + 0.35)))
        if w > 0: set_hand(KEEPER, P, 'r', HAND_PT + np.array([0.06, -0.02, 0.24]), w)
    return P
def keeper_on(t): return T_L5[0] - 0.1 <= t
def keeper_faces(t):
    P = mstate(t); Q = keeper(P); g = grip_pt(P, 'l', 0.05, 0.0); tilt = win(t, T_SIP - 0.05, T_SMILE - 0.1, 0.2) * 0.55
    Q += coffee_mug(g + np.array([0, 0.03, 0]), hd.Ry(P['yaw']) @ hd.Rx(-tilt), t, steam=True, s=1.25)
    if T_BACK <= t < T_GIVE:                                               # the brand-new sword waits on the counter; he picks it up and offers it hilt first
        k = sm(seg01(t, *T_LIFT)); gr = grip_pt(P, 'r', 0.05, 0.0) + np.array([-0.02, 0.06, -0.2])
        d = np.array([0.98, 0.02, 0.18]) * (1 - k) + np.array([0.18, 0.93, 0.3]) * k; d /= np.linalg.norm(d)
        Q += tag(hd.sword(tuple(SWORD_REST + (gr - SWORD_REST) * k), tuple(d), (0, 0, -1.0), length=0.85), 'metal')
    return Q, P

# ======================= camera (one take) =======================
SH_HOOK = shot((1.72, 1.32, 1.98), (-0.02, 1.02, 3.1), 58, 0.0, 0.0)
SH_APPLE = shot((1.45, 1.18, 1.92), (0.0, 0.8, 3.08), 56, 0.01, 0.02)
SH_PUNCH = shot((1.6, 1.3, 1.85), (-0.05, 0.98, 3.1), 57, 0.01, 0.02)
SH_M1 = shot((-0.75, 1.35, 0.55), (-1.2, 0.95, 2.95), 60, 0.0, 0.02)
SH_M2 = shot((-2.0, 1.35, 0.5), (-2.6, 0.95, 3.0), 62, 0.0, 0.02)
SH_TREAS = shot(tuple(TREAS_CAM), (-2.52, 1.32, 3.0), 50, 0.012, 0.02)
SH_KEEP = shot((0.6, 1.55, 3.45), (0.66, 1.45, 5.85), 48, 0.02, 0.02)
SH_WALL = shot((0.72, 1.78, 3.3), (0.88, 1.66, 7.2), 52, 0.012, 0.02)
SH_FRAME = shot((3.2, 1.7, 3.75), (3.02, 1.72, 7.25), 50, 0.014, 0.02)
SH_BUY = shot((2.0, 1.55, 2.95), (0.05, 1.22, 4.75), 58, 0.006, 0.02)
CAM = CamPath([(0, 0, SH_HOOK), (S_['02_apples'] - 0.5, S_['02_apples'] + 0.6, SH_APPLE), (S_['03_punch'] - 0.35, S_['03_punch'] + 0.55, SH_PUNCH), (T_RUN[0] - 0.1, T_RUN[1] + 0.05, SH_M1),
               (T_JUMP - 0.1, T_KICK + 0.05, SH_M2), (T_FACE[0], T_FACE[0] + 0.6, SH_TREAS), (T_L5[0], T_L5[1], SH_KEEP), (T_STEP[0], T_SNAP + 0.3, SH_WALL), (T_L7[0], T_L7[1], SH_FRAME),
               (T_L8[0], T_L8[1], SH_BUY, dict(arc=0.35)), (T_TURN[0] - 0.1, DUR - 0.02, SH_HOOK)])
SHAKES = [(T_HIT, 0.07), (T_PUNCH, 0.08), (T_HEAD, 0.08), (T_KICK, 0.1)] + [(x, 0.03) for x in T_DOM[::3]]
def cam_at(t):
    sh = CAM(t)
    for t0, amp in SHAKES:
        if t0 <= t < t0 + 0.32:
            k = 1 - seg01(t, t0, t0 + 0.32); c = np.array(sh['cam']) + np.array([amp * math.sin(t * 83), amp * math.cos(t * 71), 0]) * k; sh = dict(sh, cam=tuple(c))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=IS.FOG)
def render3d(t, cam=None):
    sh = cam or cam_at(t); KQ, KP, KX = knight_faces(t); MP = None
    layers = [set_static(), IS.dynamic(t, trap=0.0) + curtain(RACK_C + np.array([0, 0.1, -0.32]), RACK_W + 0.15, 2.85, curtain_u(t), t), barrels(t), KQ, blade_faces(t)]
    if keeper_on(t): MQ, MP = keeper_faces(t); layers.append(MQ)
    L = [(p, c, k * (0.55 if i == 0 else 0.7)) for i, (p, c, k) in enumerate(IS.lights(t, trap=0.0))] + [((sh['cam'][0], sh['cam'][1] + 0.7, sh['cam'][2]), (255, 224, 196), 0.3), ((0.4, 2.8, 1.6), (255, 204, 140), 0.45), ((-2.6, 2.8, 1.6), (255, 200, 136), 0.5)]
    cu = curtain_u(t)
    if cu > 0: L += [((0.95, 2.5, 6.3), (255, 226, 160), 0.9 * cu), ((3.6, 2.7, 6.2), (255, 220, 140), 0.9 * cu)]
    for t0, c, seed in ((T_PUNCH, B0, 3), (T_HEAD, B1, 4), (T_KICK, B2, 5)):
        if t0 <= t < t0 + 0.8: layers.append(FX.puff(t, t0, c + np.array([0, 0.45, 0]), life=0.5, n=9, r=0.55, col=(206, 176, 132), seed=seed))
    if T_HIT <= t < T_HIT + 0.45: layers.append(FX.sparks(t, T_HIT - 0.06, B0 + np.array([-0.02, 0.98, 0.0]), life=0.45, n=9, r=0.85, seed=4))
    layers.append(dust_motes(t))
    fr = Frame3D(RND, sh, [l for l in layers if l], L, fog=IS.FOG_RANGE, ambient=0.3)
    fr.KP, fr.KX, fr.MP = KP, KX, MP
    return fr
def dust_motes(t):
    """slow specks in the lantern light (the air is never dead)"""
    Q = []
    for i in range(16):
        y = (hsh(i, 2) * 2.6 + t * 0.06 * (0.5 + hsh(i, 5))) % 2.6 + 0.5; p = (-3.6 + 7.2 * hsh(i, 1) + 0.15 * math.sin(t * 0.7 + i), y, 3.2 + 4.2 * hsh(i, 3)); Q += kit.box(p[0] - 0.007, p[0] + 0.007, p[1] - 0.007, p[1] + 0.007, p[2], p[2] + 0.01, (250, 214, 150), emit=True)
    return Q

# ======================= decals =======================
_POR = None
def portrait_img():
    """the knight, grinning, thumbs up, broken sword in the other hand: rendered once with the same engine"""
    global _POR
    if _POR is None:
        pose = dict(r=A_(0.2, -0.02, 0.36, palm=(-1, 0, 0), pole=(1, -0.8, -0.2), fingers='thumbs_up'), l=body.mirror(FWD(0.24, 0.02, 0.32)), lean=-0.05, head=(0.0, -0.05, 0.1), face=('laughing', {}))
        P = body.Performer(KS, [(-5.0, pose)], seed=5).at(0.0); P['base'] = (0, 0, 0); P['yaw'] = 0.0; P['cape_t'] = 0.0; Q = QEA.knight(P)
        Q += stump(grip_pt(P, 'l', 0.05, 0.0), (0.15, 1.0, 0.1), P['_lpalm']); bgq = kit.box(-3, 3, -1, 4, -1.6, -1.5, (70, 120, 170), emit=True)
        for k in range(12):
            a0 = 2 * PI * k / 12; bgq.append(kit.q([(0, 1.5, -1.45), (4 * math.cos(a0), 1.5 + 4 * math.sin(a0), -1.45), (4 * math.cos(a0 + 0.26), 1.5 + 4 * math.sin(a0 + 0.26), -1.45), (0, 1.5, -1.45)], (240, 206, 110), emit=True))
        R_ = Renderer(120, 160, fog=(70, 120, 170)); fr = Frame3D(R_, shot((0.0, 1.48, 1.75), (0.0, 1.38, 0.0), 42, 0, 0), [bgq, Q], [((0.6, 2.2, 1.8), (255, 240, 210), 2.4), ((-0.8, 1.6, 1.6), (255, 240, 220), 1.0)], fog=(20, 40), ambient=0.45)
        _POR = Image.fromarray(np.clip(np.asarray(fr.img), 0, 255).astype(np.uint8)).convert('RGBA').resize((240, 320), Image.NEAREST)
    return _POR
def _face(c, w, h, dz=0.045): return kit.plate(np.asarray(c, float) - np.array([0, 0, dz]), (0, 0, -1.0), w, h)
def _plan_rows(size=(300, 110)):
    rows = [("TODAY'S PLAN", (255, 226, 110), 3, 6)]
    for k, s in enumerate(('1. PUT OUT BARRELS', '2. WAIT', '3. SELL SWORDS', '4. BUY A YACHT')): rows.append((s, (150, 230, 255) if k == 3 else (240, 240, 230), 2, 36 + 18 * k))
    return rows
WALL_DECALS = [Decal(_face(PLAN_C, 2.46, 0.9), _plan_rows(), (300, 110)), Decal(_face(PRICE_C, 1.88, 0.19), rows_centered(('NEW SWORD: 500 G',), (220, 22), (255, 226, 110), 2), (220, 22))]
DECALS = [Decal(_face(FRAME_C, 1.0, 1.32, 0.035), [], (240, 320), image=portrait_img),
          Decal(_face(FRAME_C - np.array([0, 0.98, 0.0]), 1.33, 0.34), rows_centered(('CUSTOMER', 'OF THE YEAR'), (150, 38), (255, 216, 100), 2, gap=3), (150, 38))]
TAG_DECAL = Decal(_face(TAG_C, 0.49, 0.16, 0.032), rows_centered(('EMPTY: 1 G',), (132, 24), (120, 24, 34), 2), (132, 24))
def DECALS_(fr, t): return [kit_decal(d) for d in IS.DECALS[:1] + DECALS + (WALL_DECALS if curtain_u(t) > (0.55 if t < T_L7[0] else 0.72) else []) + ([TAG_DECAL] if own_on(t) else [])]

# ======================= 2D =======================
HOOK = BigText([[('BARREL: 1', (255, 226, 70))], [('YOU: 0', (255, 60, 50))]], 0.0, HOOK_T1, 0.12, sc=12, pop=False, gap=18)
QUESTION = ChoiceStack('NEW SWORD: 500 G', ['BUY IT', 'PUNCH IT'], Q_T0, 1e9, y0=0.10, y1=0.245, sc_title=6, sc_opt=8)
SUBS = voice_subs(SLUG, VOICE, hil=('genius.', 'lost', 'fight', 'barrel.', 'apples.', 'breaks.', 'punching.', 'fifty-nine', 'screaming.', 'coin', 'splinter.', 'smiling.', 'one', 'gold.', 'you', 'hundred.', 'champ.', 'business', 'model.', 'sword,'),
                  line_y={k: 0.78 for k in S_})
def count_n(t):
    """1 (the punch) .. 60 when the last barrel bursts"""
    if t < T_HEAD: return 1
    if t < T_KICK: return 2 + int(26 * seg01(t, T_HEAD, T_KICK))
    return min(60, 28 + int(32 * seg01(t, T_KICK, T_DOM[-1])))
_CN = {}
def counter(arr, t):
    if not (COUNT[0] <= t < COUNT[1]): return arr
    n = count_n(t)
    if n not in _CN: _CN[n] = big_text_layer([[('BARRELS: ', WHT), (f'{n:>2d}', (255, 226, 70))]], 11, int(FH * 0.13))
    rgb, a, _ = _CN[n]; k = min(1.0, (t - COUNT[0]) / 0.1) * (1 - seg01(t, COUNT[1] - 0.1, COUNT[1])); al = a[..., None] * k; return arr * (1 - al) + rgb * al
COUNT_BOX = big_text_layer([[('BARRELS: ', WHT), ('60', WHT)]], 11, int(FH * 0.13))[2]
def flash(arr, t):
    for t0, dur, col, k in ((T_HIT, 0.09, (255, 255, 255), 0.6), (T_PUNCH, 0.07, (255, 240, 200), 0.4), (T_HEAD, 0.07, (255, 240, 200), 0.4), (T_KICK, 0.08, (255, 250, 230), 0.5), (T_SNAP, 0.06, (255, 230, 170), 0.2)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if t < T_HIT: arr = FX.speed_lines(arr, t, 0.5, cx=0.5, cy=0.5, col=(255, 240, 210))
    if T_JUMP <= t < T_KICK: arr = FX.speed_lines(arr, t, 0.6, cx=0.4, cy=0.5, col=(255, 240, 210))
    for t0 in (T_HIT, T_PUNCH, T_HEAD, T_KICK):
        if t0 <= t < t0 + 0.25: arr = FX.zoom_punch(arr, t, t0, 0.25, 0.06, cx=0.5, cy=0.5)
    return arr
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS_(fr, t): arr = decal(arr, fr, c, tex, **kw)
    return arr
def frame_final(t):
    arr = flash(frame_clean(t), t); arr = HOOK.apply(arr, t); arr = counter(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def thumbnail(out):
    """spoiler-free: he stares at the snapped sword, the barrel has no scratch; no shopkeeper, no sword wall"""
    cam = shot((1.42, 1.42, 1.95), (0.0, 1.02, 3.08), 54)
    return make_thumb(sys.modules[__name__], 1.6, [[('LOST TO', (255, 255, 255))], [('A BARREL?!', (255, 226, 70))]], out, sc=14, y=0.63, cam=cam)
def qa_frame(t):
    fr = render3d(t); boxes = []
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if HOOK.on(t): boxes.append(('hook text', HOOK.box))
    if COUNT[0] <= t < COUNT[1]: boxes.append(('barrel counter', COUNT_BOX))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    kn = not fr.KX.get('off'); heads = [('knight', head_c(fr.KP), 0.2)] if kn else []; near = [('knight', QEA.knight(dict(fr.KP)))] if kn else []
    if fr.MP is not None: heads.append(('shopkeeper', head_c(fr.MP), 0.18)); near.append(('shopkeeper', keeper(dict(fr.MP))))
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.4)
def JUMP_ACTORS():
    def kn(t): P = kstate(t); QEA.knight(P); return P
    def mk(t): P = mstate(t); keeper(P); return P
    return {'knight': kn, 'shopkeeper': mk}
JUMP_ALLOW = [(T_RUN[0], T_RUN[1]), (T_TURN[0], DUR),                                # the sprint, the half turn + the sword going up
              (T_CHOP, T_HIT + 0.1), (T_TOSS - 0.05, T_TOSS + 0.2), (T_PUNCH - 0.15, T_PUNCH + 0.05), (T_HEAD - 0.15, T_LANDK + 0.1), (T_HIDE - 0.05, T_HIDE + 0.1)]

# ======================= audio =======================
def build_sting(path):
    """0.0 s: a hard steel ring + the retro 'swing' blip"""
    m = Mix(0.5, (), seed=11); m.clank(0.0, 0.22, 901, 1.2); m.whoosh(0.02, 0.36, 0.12, 902, 500, 4500); m.tone(0.0, 64, 0.2, 0.06, 'sq', duty=0.25, dec=9, glide=0.5, buf='ui')
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def smash(m, t0, v, seed):
    m.crunch(t0, v, seed, k=12); m.crack(t0, v * 0.6, seed + 1, n=4); m.thud(t0, 75, v * 0.8, 0.35, seed + 2)
    for k in range(4): m.nb(t0 + 0.28 + 0.09 * k, 0.05, 500, 1800, v * 0.12, seed + 10 + k, shape=1)      # staves clatter on the planks
def build_audio(path):
    m = Mix(DUR, (), seed=7)
    # 01: SNAP, the blade whirrs off and sticks in the floor
    m.clank(T_HIT, 0.5, 21, 1.4); m.crack(T_HIT, 0.4, 22, n=2); m.thud(T_HIT, 90, 0.4, 0.3, 23); m.tone(T_HIT + 0.04, 50, 0.45, 0.05, 'sq', duty=0.5, dec=6, glide=-0.4, buf='ui')
    for k in range(3): m.whoosh(T_HIT + 0.06 + 0.14 * k, 0.12, 0.05 - 0.008 * k, 24 + k, 900, 5000)
    m.thud(T_HIT + 0.5, 160, 0.2, 0.12, 30); s_ = m.T(0.5); m.put('fx', np.sin(2 * np.pi * 330 * s_ + 3 * np.sin(2 * np.pi * 17 * s_)) * np.exp(-s_ * 8), T_HIT + 0.51, 0.045)
    # 02: wobble, lid pop, rolling apple, tiny bump
    for k in range(3): m.creak(T_WOB + 0.25 * k, 0.2, 0.03, 300 + 60 * k, 35 + k)
    m.tone(T_LID, 72, 0.12, 0.05, 'sin', dec=18, glide=0.9, buf='fx'); m.thud(T_LID, 200, 0.12, 0.08, 38); m.thud(T_LID + 0.6, 180, 0.08, 0.08, 39)
    for k in range(3): m.thud(lerp(*T_ROLL, 0.45 + 0.2 * k), 210, 0.08 - 0.02 * k, 0.06, 40 + k)
    m.tone(T_ROLL[1], 84, 0.08, 0.03, 'sq', duty=0.5, dec=20, buf='ui')
    # 03: toss, clatter, PUNCH
    m.whoosh(T_TOSS, 0.35, 0.07, 45, 500, 3500); m.clank(T_TOSS + 0.6, 0.12, 46); m.whoosh(T_PUNCH - 0.14, 0.16, 0.08, 47, 300, 2500); smash(m, T_PUNCH, 0.5, 50)
    # 04: run, headbutt, flying kick, the domino
    for k in range(4): m.thud(T_RUN[0] + 0.08 + 0.15 * k, 100, 0.1, 0.07, 60 + k)
    smash(m, T_HEAD, 0.5, 70); m.clank(T_HEAD, 0.18, 74); m.whoosh(T_JUMP, 0.4, 0.09, 75, 300, 3000); smash(m, T_KICK, 0.55, 80)
    for k, t0 in enumerate(T_DOM): m.crunch(t0, 0.17, 90 + k, k=14); m.tone(t0, 76 + k, 0.05, 0.022, 'sq', duty=0.5, dec=30, buf='ui')
    for k, mi in enumerate((88, 95)): m.tone(T_COIN + 0.07 * k, mi, 0.35 if k else 0.08, 0.05, 'sq', duty=0.5, dec=7 if k else 25, buf='ui')
    m.tone(T_SPL, 45, 0.3, 0.05, 'saw', dec=6, glide=-0.3, buf='ui')
    # 05: far smashes, a sip
    for k in range(4): m.crunch(T_L5[1] - 0.2 + 0.62 * k, 0.09, 110 + k, k=12); m.thud(T_L5[1] - 0.2 + 0.62 * k, 70, 0.08, 0.2, 114 + k)
    m.nb(T_SIP, 0.35, 1800, 5200, 0.03, 120, shape=2); m.tone(T_SMILE, 91, 0.4, 0.025, 'sin', dec=6, buf='ui')
    # 06: finger snap, curtain, gold shimmer, cash register on "a new sword"
    m.tick(T_SNAP, 0.25, 1500); m.nb(T_SNAP, 0.04, 1500, 6000, 0.12, 125, shape=1); m.whoosh(T_CURT[0], 0.5, 0.1, 126, 250, 2200)
    for k, mi in enumerate((67, 71, 74, 79, 83)): m.tone(T_CURT[1] - 0.05 + 0.05 * k, mi, 0.7, 0.024, 'sin', dec=4, buf='ui')
    m.clink(T_PRICE, 0.07, 128, 2900); m.clink(T_PRICE + 0.09, 0.07, 129, 3500); m.thud(T_PRICE + 0.02, 150, 0.1, 0.08, 130)
    # 07: little fanfare
    for k, (mi, d) in enumerate(((67, 0.1), (67, 0.1), (67, 0.1), (72, 0.5))): m.tone(T_L7[1] - 0.15 + 0.12 * k, mi, d, 0.032, 'sq', duty=0.3, dec=5, buf='ui'); m.tone(T_L7[1] - 0.15 + 0.12 * k, mi + 4, d, 0.022, 'sq', duty=0.3, dec=5, buf='ui')
    m.clink(T_TOAST + 0.1, 0.05, 135, 2100)
    m.whoosh(T_CLOSE[0], 0.5, 0.06, 139, 250, 1800)
    # 08: the deal, the turn, the sword goes up
    m.clank(T_GIVE, 0.14, 140); m.clink(T_GIVE + 0.06, 0.05, 141, 3000); m.whoosh(T_TURN[0], 0.4, 0.05, 142, 300, 2000)
    for k in range(3): m.thud(T_TURN[0] + 0.22 + 0.17 * k, 110, 0.07, 0.07, 143 + k)
    m.whoosh(T_UP, 0.35, 0.06, 147, 600, 4200); m.menu_tick(Q_T0 + 0.12, 0.05)
    # sneaky shop plucks (out during the snap)
    BPM = 116; bt = 60 / BPM; line = [57, 64, 60, 64, 56, 64, 59, 62]; k = 0; tt = 0.0
    while tt < DUR:
        if not (T_HIT - 0.05 < tt < T_HIT + 0.9):
            m.tone(tt, line[k % 8], bt * 0.3, 0.013, 'tri', dec=9, buf='mus')
            if k % 2 == 0: m.tone(tt, line[k % 8] - 12, bt * 0.4, 0.012, 'sq', duty=0.3, dec=8, buf='mus')
        k += 1; tt += bt / 2
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'brf', SLUG)
