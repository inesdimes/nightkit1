"""WHY DO RPG HEROES ALWAYS START IN PRISON? (prison_start, 11 Dec 2026, Enes's Gemini batch brief, job 1) - no-voice Short.
Set: scenes/dungeon_prison (cold poison-green) - the opposite of yesterday's warm lava bridge. 31.0 s, 9:16, 24 fps, 180x320 x6.
Cast: the series knight (blue cape), Goblin Bob (yellow hard hat + clipboard), 3 hero clones (assets/hero_clone) in the back cells.
Visual joke without sound: the starter kit is one rusty spoon + an UN-LOCKED padlock; the cell door was never locked; the reason is a
BUDGET CUT: NO TUTORIAL TAVERN stamp; the hero raises the spoon like a legendary sword - QUEST: KILL GOD.
One take: the camera glides between the beats from the corridor; the only cut is the loop (push into NEW GAME STARTS HERE -> frame 0).
    python examples/prison_start.py timings | TEST=0,2,5 python examples/prison_start.py | PART=qa python examples/prison_start.py
    python tools/render_short.py examples/prison_start.py --slug prison_start --prefix pst"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.dungeon_prison as DP
from scenes import kit
from scenes.kit import box
from assets.hero_clone import hero_clone
from assets.trash_pile_props import rusty_spoon
from assets.iron_cell_door import lock_point
from nightkit import sfx

SLUG = 'prison_start'; TITLE = "You just started an RPG and you're ALREADY in jail"          # FINAL (Enes 11 Dec): new 0:00 hook + narrator
BEATS = [('01_hook', 0.1, 3.1, 'glide in from the corridor, the knight wakes on the cell floor, NEW GAME STARTS HERE over the door',
          'Why do RPG heroes always start in prison?'),
         ('02_setup', 3.3, 7.8, 'he gets up, looks around; WELCOME LEVEL 1 HERO! poster + a tiny gift box with a red ribbon',
          'You wake up. No memory. No weapon. But someone made you a welcome poster.'),
         ('03_bob_arrives', 8.1, 11.3, 'Goblin Bob hurries in with his clipboard and knocks on the bars',
          'Then the jailer shows up. Except... he is not a jailer.'),
         ('04_mid_beat', 11.6, 16.6, 'the box: 1 rusty spoon + an UN-LOCKED padlock; Bob pushes the door - it was never locked',
          'Your starter kit: one rusty spoon. And the door? Never locked.'),
         ('05_twist', 17.0, 22.3, 'Bob shows the clipboard: BUDGET CUT: NO TUTORIAL TAVERN; three more Level 1 heroes wake up in the other cells',
          'The studio cut the tutorial tavern. A cell is cheaper. Three walls, one door, done.'),
         ('06_payoff', 22.7, 26.6, 'the knight raises the spoon like a legendary sword - QUEST: KILL GOD; Bob ticks the box',
          'And ten minutes later, you are off to kill a god.'),
         ('07_loop', 27.0, 30.8, 'fast push into NEW GAME STARTS HERE; closing question in the top band',
          'So tell me: which RPG put you in jail first?')]
# FINAL (Enes 11 Dec 2026): his new narration (tools/tts/shv.py, one clone voice), placed on the beats; word-pop subtitles
VOICE_ANCHORS = {'02_setup': 3.4, '03_bob_arrives': 7.6, '04_mid_beat': 11.3, '05_twist': 15.6, '06_payoff': 20.9}
VOICE, DUR = place_voice_tight(SLUG, VOICE_ANCHORS)                  # 11 Dec evening: the video ends 0.12 s after the last word (no padding to 31 s)
N = int(round(DUR * FPS))
BEATS = voice_beats(BEATS, VOICE, SLUG)
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone (tools/tts/shv.py, seed 3000, one pass)') if VOICE else None)

# ======================= beats =======================
T_BLINK = (0.55, 1.25, 1.75); T_SIT = (2.15, 2.95); T_STAND = (3.35, 4.25); T_LOOK = (4.3, 6.2)
T_TODOOR = (6.3, 7.3)                                     # walks to the door, grabs the bars
T_BOB_IN = (7.7, 10.15); T_KNOCK = (10.35, 10.62, 10.89)
T_TAKE = (11.4, 11.9)                                     # Bob picks the box off the little table
T_HAND = (11.95, 12.5)                                    # ... and holds it through the door bars
T_GRAB = 12.6                                             # the knight takes it (left hand)
T_OPEN = 12.95                                            # ribbon pops, lid flies
T_SPOON = 13.15                                           # the spoon springs up into his right hand
T_LOCK = (13.1, 13.55)                                    # the open padlock drops out, through the bars, onto the corridor floor
T_BACK = (14.0, 14.6)                                     # the knight steps back from the door (drops the empty box)
T_PUSH = (14.55, 15.0); T_DOOR = (15.0, 16.0)             # one finger on the door: it creaks wide open (inwards)
T_TURN = (16.85, 17.35); T_STAMP = 17.4                   # Bob turns the clipboard to us; the red stamp slams (FINAL: held still to 19.6)
T_CLONES = (19.85, 20.3, 20.75)                           # three more Level 1 heroes wake, sit up, stand, stare (the camera glides past)
T_STEP = (21.95, 22.65)                                   # the knight steps into the open doorway
T_RAISE = (22.7, 23.5); T_TICK = (24.6, 25.4)
CARD_KIT = (11.7, 13.6); TAG = (14.4, 16.6); QUEST = (23.55, 24.85); Q_T0 = 25.65   # tight end: the question 0.8 s after QUEST, >= 2.5 s on screen
POPUPS = [('STARTER KIT card', *CARD_KIT), ('UN-LOCKED tag', *TAG), ('QUEST: KILL GOD', *QUEST), ('closing question', Q_T0, DUR)]

# ======================= set =======================
XC = DP.XC; HC = DP.HERO_CELL                                              # hero cell door: x = -XC, z 4.85 (hinge) .. 5.95
STATIC = DP.static()
TABLE_C = np.array([-1.3, 0.0, 6.45]); TABLE_TOP = 0.7
POSTER = kit.plate_x(3.33, 3.87, 0.78, 1.58, -XC + 0.135, 1)            # on the pillar, facing the corridor
def _poster_tex():
    TW_, TH_ = 140, 208
    im = Image.new('RGBA', (TW_, TH_), (236, 226, 196, 255)); d = ImageDraw.Draw(im)
    for i in range(0, TW_, 10): d.rectangle([i, 0, i + 5, 6], fill=((230, 60, 60, 255), (60, 140, 230, 255), (250, 200, 40, 255))[(i // 10) % 3])
    for i in range(0, TW_, 10): d.rectangle([i + 5, TH_ - 7, i + 10, TH_ - 1], fill=((60, 140, 230, 255), (250, 200, 40, 255), (230, 60, 60, 255))[(i // 10) % 3])
    for s, col, sc, y in (('WELCOME', (200, 40, 40), 2, 20), ('LEVEL 1', (30, 60, 160), 3, 54), ('HERO!', (30, 60, 160), 3, 96)):
        x = (TW_ - font.width(s, sc)) // 2; font.text(d, s, x + 1, y + 1, (120, 100, 80, 255), sc, None); font.text(d, s, x, y, col + (255,), sc, None)
    d.ellipse([54, 140, 86, 172], outline=(200, 40, 40, 255), width=2); d.line([(62, 156), (67, 164), (78, 148)], fill=(200, 40, 40, 255), width=2)
    return im
POSTER_TEX = _poster_tex()
def set_props():
    Q = []
    x0, x1 = TABLE_C[0] - 0.2, TABLE_C[0] + 0.2; z0, z1 = TABLE_C[2] - 0.2, TABLE_C[2] + 0.2
    Q += box(x0, x1, TABLE_TOP - 0.05, TABLE_TOP, z0, z1, (110, 78, 48), top=(126, 90, 56), mat='wood')
    for lx in (x0 + 0.03, x1 - 0.05):
        for lz in (z0 + 0.03, z1 - 0.05): Q += box(lx, lx + 0.03, 0, TABLE_TOP - 0.05, lz, lz + 0.03, (88, 62, 38), mat='wood')
    Q += box(-XC + 0.122, -XC + 0.13, 0.74, 1.62, 3.3, 3.9, (210, 200, 172), mat='canvas')           # the poster paper
    return Q
SET_PROPS = set_props()
def gift_box(c, R, lid=0.0, s=1.0):
    """the tiny starter-kit box: red paper, gold ribbon cross + bow; lid = 0 shut, 1 = gone (it flies separately)"""
    c = np.asarray(c, float); Q = hd.bx(c, R, (0.075 * s, 0.06 * s, 0.075 * s), (200, 40, 44))
    Q += hd.bx(c + R @ np.array([0, 0.002, 0]), R, (0.077 * s, 0.062 * s, 0.014 * s), (250, 200, 60))
    Q += hd.bx(c + R @ np.array([0, 0.002, 0]), R, (0.014 * s, 0.062 * s, 0.077 * s), (250, 200, 60))
    tag(Q, 'cloth')
    if lid < 0.05: Q += lid_q(c + R @ np.array([0, 0.065 * s, 0]), R, s)
    else: Q += hd.bx(c + R @ np.array([0, 0.058 * s, 0]), R, (0.066 * s, 0.003, 0.066 * s), (60, 14, 16))        # dark inside
    return Q
def lid_q(top, R, s=1.0):
    Q = hd.bx(top, R, (0.08 * s, 0.012 * s, 0.08 * s), (220, 50, 52)) + hd.bx(top + R @ np.array([0, 0.003, 0]), R, (0.015 * s, 0.013 * s, 0.081 * s), (250, 200, 60))
    for sx in (-1, 1): Q += hd.ellip(top + R @ np.array([sx * 0.03 * s, 0.025 * s, 0]), R @ hd.Rz(sx * 0.6), (0.032 * s, 0.014 * s, 0.012 * s), 6, 3, (255, 210, 70))
    return tag(Q, 'cloth')
def padlock(c, R, s=1.0):
    """open brass padlock (the shackle swung out) + a paper tag"""
    c = np.asarray(c, float); Q = hd.bx(c, R, (0.045 * s, 0.04 * s, 0.018 * s), (206, 168, 72))
    Q += hd.bx(c + R @ np.array([0, -0.005, 0.019 * s]), R, (0.008 * s, 0.012 * s, 0.002), (40, 30, 20))
    a = c + R @ np.array([-0.03 * s, 0.04 * s, 0]); pts = [a + R @ np.array([0.03 * s - 0.03 * s * math.cos(u), 0.05 * s * math.sin(u), 0]) for u in np.linspace(0, PI, 6)]
    pts = [p + R @ np.array([0, 0, 0.03 * s * (k / 5)]) for k, p in enumerate(pts)]                          # swung open (twisted out)
    for p, q_ in zip(pts, pts[1:]): Q += hd.limb(tuple(p), tuple(q_), 0.007 * s, 0.007 * s, (186, 186, 194), n=4, m=1)
    Q += hd.bx(c + R @ np.array([0.07 * s, -0.03 * s, 0.0]), R @ hd.Rz(-0.4), (0.035 * s, 0.022 * s, 0.002), (236, 228, 200))   # tag
    return tag(Q, 'metal')

# ======================= the knight =======================
A_ = body.arm
LIE = dict(r=A_(0.22, -0.42, 0.0, palm=(-1, 0, 0), fingers='relaxed'), l=body.mirror(A_(0.22, -0.42, 0.0, palm=(-1, 0, 0), fingers='relaxed')),
           crouch=0.72, rf=(0.13, 0.07, 0.62), lf=(-0.13, 0.07, 0.58), rkpole=(0.1, 1.0, 0.4), lkpole=(-0.1, 1.0, 0.4), lean=-1.38, head=(0.0, -0.1, 0.0),
           face=('neutral', dict(eyesR=0.0, eyesL=0.0)))
SITUP = dict(LIE, lean=0.05, head=(0.25, 0.05, 0.0), r=A_(0.24, -0.4, 0.12, palm=(-1, -0.3, 0), fingers='relaxed'),
             face=('shocked', dict(eyesR=1.0, eyesL=1.0, open=0.2)))
STAND = dict(r=body.REST, l=body.mirror(body.REST), face=('neutral', dict(eyesR=1.05, eyesL=1.05, browR=0.4, browL=0.4)))
CONFUSED = dict(STAND, face=('neutral', dict(eyesR=1.1, eyesL=1.1, browR=0.6, browL=0.2, open=0.15)), osc=[('head', 0, 0.55, 0.55)])
BARS = dict(STAND, face=('neutral', dict(eyesR=1.1, eyesL=1.1, browR=0.5, browL=0.5)), lean=0.06)
HOLD = dict(r=A_(0.16, -0.12, 0.3, palm=(-1, 0.3, 0.3), fingers='relaxed'), l=body.mirror(A_(0.14, -0.1, 0.32, palm=(-1, 0.3, 0.3), fingers='relaxed')),
            face=('neutral', dict(eyesR=1.15, eyesL=1.15, browR=0.5, browL=0.5)), lean=0.08)
SHOCK = dict(HOLD, face=('shocked', dict(eyes=1.2)), lean=-0.06)
DEADPAN = dict(HOLD, face=('deadpan', dict(eyesR=0.6, eyesL=0.6)), lean=0.02)
WATCH = dict(STAND, r=A_(0.2, -0.3, 0.12, fingers='fist'), face=('deadpan', dict(eyesR=0.75, eyesL=0.75)), osc=[('head', 0, 0.22, 0.4)])
RAISE = dict(r=A_(0.2, 0.66, 0.1, palm=(-1, 0, 0), pole=(1, 0.0, -0.5), fingers='fist'), l=body.mirror(A_(0.21, -0.33, 0.0, palm=(-1, -0.2, 0.3), pole=(1, 0.0, -0.8), fingers='relaxed', wrist=(-0.5, 0.0))),
             lean=-0.12, head=(0.0, -0.2, 0.0), face=('determined', dict(press=0.9)), osc=[('lean', None, 0.01, 1.5)])
K_LIE = (-2.3, 4.75); K_DOOR_IN = (-2.05, 5.45); K_BACK = (-2.6, 6.05); K_DOORWAY = (-1.95, 5.45)
KPERF = body.Performer(KS, [(-5.0, LIE), (T_SIT[0], SITUP, dict(blend=T_SIT[1] - T_SIT[0])), (T_STAND[0], STAND, dict(blend=0.85)),
                            (T_LOOK[0], CONFUSED, dict(blend=0.3)), (T_TODOOR[0], STAND, dict(blend=0.3)), (T_TODOOR[1], BARS, dict(blend=0.3)),
                            (T_HAND[0], HOLD, dict(blend=0.35)), (T_OPEN - 0.05, SHOCK, dict(blend=0.15)), (T_LOCK[1] + 0.3, DEADPAN, dict(blend=0.35)),
                            (T_BACK[1], WATCH, dict(blend=0.4)), (T_RAISE[0], RAISE, dict(blend=T_RAISE[1] - T_RAISE[0])), (DUR + 1, RAISE)], seed=11)
KWALK = Walker([(0.0, K_LIE), (T_TODOOR[0], K_LIE), (T_TODOOR[1], K_DOOR_IN), (T_BACK[0], K_DOOR_IN), (T_BACK[1], K_BACK),
                (T_STEP[0], K_BACK), (T_STEP[1], K_DOORWAY)], stride=0.3, yaw0=PI / 2 - 0.2,      # yaw0 = his facing when he starts walking (no snap)
               faces=[(T_TODOOR[1], PI / 2), (T_BACK[1], PI / 2 - 0.35), (T_STEP[1], PI / 2)])
HEAD_STEP = ang_to((K_BACK[0], 0, K_BACK[1]), (K_DOORWAY[0], 0, K_DOORWAY[1]))
BARS_L = np.array([-1.66, 1.22, 5.68]); BARS_R = np.array([-1.66, 1.22, 5.22])      # his hands on the door bars (left = +z side)
HAND_PT = np.array([-1.56, 0.98, 5.7])                                             # where the box goes through the bars
BOX_FLOOR = np.array([-2.45, 0.065, 6.0])
def kstate(t):
    base, yaw, ph, ww = KWALK.state(t)
    P = KPERF.at(t, walk=ph, stride=0.3, walk_w=ww); P['base'] = base; P['yaw'] = yaw; P['cape_t'] = t
    if t < T_TODOOR[0]:                                                 # lying along z (head to the door side), sits up, turns to the room
        P['yaw'] = angl(PI, PI / 2 - 0.2, sm(seg01(t, T_STAND[0], T_STAND[1] + 0.3)))
    if T_STEP[0] <= t < T_STEP[1]:                                        # into the doorway: turn smoothly from where he faced (no snap)
        P['yaw'] = angl(PI / 2 - 0.35, HEAD_STEP, sm(seg01(t, T_STEP[0], T_STEP[0] + 0.45)))
    if T_BACK[0] <= t < T_BACK[1] + 0.3:                                  # steps back without turning his back on the door
        P['yaw'] = angl(PI / 2, PI / 2 - 0.35, sm(seg01(t, T_BACK[0], T_BACK[1] + 0.3)))
    f = P['face']
    if isinstance(f, dict) and t < T_SIT[0] + 0.3:                       # blinking awake
        f = dict(f); e = 0.0
        for tb in T_BLINK: e = max(e, 0.75 * win(t, tb, tb + 0.28, 0.06))
        if t >= T_SIT[0]: e = sm(seg01(t, T_SIT[0], T_SIT[0] + 0.25))
        f['eyesR'] = f['eyesL'] = e; P['face'] = f
    if T_LOOK[0] <= t < T_TODOOR[0]:                                     # looks around the cell: left, right, up at the sign side
        hy, hn, ht = P['head']; P['head'] = (hy + 0.5 * math.sin((t - T_LOOK[0]) * 2.6), hn - 0.12 * math.sin((t - T_LOOK[0]) * 1.3), ht)
    # ---- hands on the bars (peeking out at the corridor), the head follows Bob
    if T_TODOOR[1] - 0.2 <= t < T_HAND[0] + 0.2:
        w = sm(seg01(t, T_TODOOR[1] - 0.2, T_TODOOR[1] + 0.25)) * (1 - sm(seg01(t, T_HAND[0] - 0.2, T_HAND[0] + 0.2)))
        set_hand(KS, P, 'l', BARS_L, w, 'fist'); set_hand(KS, P, 'r', BARS_R, w * (1 - sm(seg01(t, T_TAKE[0], T_TAKE[1]))), 'fist')
        hy, hn, ht = P['head']; look = 0.45 * sm(seg01(t, T_BOB_IN[0] + 0.5, T_BOB_IN[1])) - 0.2 * sm(seg01(t, T_TAKE[0], T_TAKE[1]))
        P['head'] = (hy + look, hn + 0.05, ht)
    # ---- reaches through the bars for the box, holds it at the chest
    if T_HAND[0] <= t < T_BACK[0] + 0.1:
        u = sm(seg01(t, T_HAND[1] - 0.3, T_GRAB)); v = sm(seg01(t, T_GRAB + 0.05, T_GRAB + 0.35))
        ch, RW = chest_frame(KS, P); hold = ch + RW @ np.array([-0.1, -0.12, 0.36])
        set_hand(KS, P, 'l', lerp3(tuple(HAND_PT), tuple(hold), v), u, 'relaxed')
    if T_SPOON - 0.15 <= t < T_RAISE[0]:
        ch, RW = chest_frame(KS, P); w = sm(seg01(t, T_SPOON - 0.15, T_SPOON + 0.1))
        tgt = ch + RW @ np.array([0.16, -0.05, 0.34])
        if t >= T_LOCK[1] + 0.3: tgt = lerp3(tuple(tgt), tuple(ch + RW @ np.array([0.3, -0.16, 0.26])), sm(seg01(t, T_LOCK[1] + 0.3, T_LOCK[1] + 0.8)))
        if t >= T_BACK[0]: tgt = lerp3(tuple(tgt), tuple(ch + RW @ np.array([0.2, -0.3, 0.14])), sm(seg01(t, T_BACK[0], T_BACK[1])))
        set_hand(KS, P, 'r', tgt, w, 'fist')
    return P
SPOON_S = 2.6
def spoon_frame(P, t):
    """(grip point, axis from the fist up to the bowl) in the right hand"""
    g = grip_pt(P, 'r', 0.04, 0.0)
    up = nz(P['_RW'] @ np.array([0, 1.0, 0.25])) if t < T_RAISE[0] else nz(np.array([0.04, 1.0, 0.08]))
    low = nz(P['_RW'] @ np.array([0.55, -0.2, 0.8]))                       # held low, pointing forward-out (not across the face)
    if T_BACK[0] <= t < T_RAISE[0]: up = nz(np.array(lerp3(tuple(up), tuple(low), sm(seg01(t, T_BACK[0], T_BACK[1])))))
    if T_RAISE[0] <= t < T_RAISE[1]: up = nz(np.array(lerp3(tuple(low), (0.04, 1.0, 0.08), sm(seg01(t, *T_RAISE)))))
    return g, up
def spoon_q(g, up, cam):
    """rusty_spoon held at the end of its handle: the bowl on top, its hollow turned to the lens"""
    v = np.asarray(cam, float) - g; yy = nz(v - up * float(v @ up)); zz = -up; xx = np.cross(yy, zz)
    return rusty_spoon(g + up * (0.2 * SPOON_S - 0.07), R=np.column_stack([xx, yy, zz]), s=SPOON_S)
def knight_faces(t, cam=None):
    P = kstate(t); Q = knight_q(P); X = dict(box=None, spoon=None)
    cam = cam_at(t)['cam'] if cam is None else cam
    if T_GRAB <= t < T_BACK[0] + 0.05:
        g = grip_pt(P, 'l', 0.05, 0.02); c = g + np.array([0, 0.065, 0]); Q += gift_box(c, P['_RW'], lid=1.0 if t >= T_OPEN else 0.0); X['box'] = c
    if t >= T_SPOON:
        g, up = spoon_frame(P, t)
        if t < T_SPOON + 0.18:                                            # springs out of the box into the hand
            u = sm(seg01(t, T_SPOON, T_SPOON + 0.18)); a = (X['box'] if X['box'] is not None else g) + np.array([0, 0.3, 0])
            g = np.array(lerp3(tuple(a), tuple(g), u))
        Q += spoon_q(g, up, cam); X['spoon'] = g + up * (0.2 * SPOON_S + 0.02)
    return Q, P, X
def box_on_floor(t):
    """the empty box: dropped at T_BACK, lies on the cell floor afterwards"""
    if t < T_BACK[0] + 0.05: return []
    P = kstate(T_BACK[0] + 0.05); _ = knight_q(P); a = grip_pt(P, 'l', 0.05, 0.02) + np.array([0, 0.065, 0])
    u = seg01(t, T_BACK[0] + 0.05, T_BACK[0] + 0.4); p = np.array(lerp3(tuple(a), tuple(BOX_FLOOR), u ** 2))
    return gift_box(p, hd.Ry(0.6 + 1.4 * u) @ hd.Rz(0.25 * (1 - u)), lid=1.0)
LID_FLY = 0.55
LOCK_FLOOR = np.array([-1.36, 0.03, 5.42])
def loose_faces(t, X):
    Q = []
    if t < T_GRAB:                                                       # on the table, then in Bob's hand
        Q += gift_box(box_pos(t), hd.Ry(0.3))
    if T_OPEN <= t < T_OPEN + LID_FLY and X['box'] is not None:          # the lid flies off, spinning
        u = (t - T_OPEN) / LID_FLY; a_ = X['box'] + np.array([0, 0.08, 0]); c = np.array(lerp3(tuple(a_), (-2.2, 0.02, 6.3), u)) + np.array([0, 0.55 * math.sin(PI * u), 0])
        Q += lid_q(c, hd.Rx(u * 9) @ hd.Rz(u * 5))
    if t >= T_OPEN + LID_FLY:                                            # ... and lies on the floor
        Q += lid_q(np.array([-2.2, 0.02, 6.3]), hd.Ry(1.1) @ hd.Rz(0.1))
    lp = lock_pos(t, X)
    if lp is not None: Q += padlock(lp[0], lp[1], 1.35)
    if T_OPEN <= t < T_OPEN + 0.5 and X['box'] is not None:              # confetti puff
        u = (t - T_OPEN) / 0.5
        for i in range(14):
            a = hsh(i, 1) * 2 * PI; r = 0.35 * u; c = X['box'] + np.array([math.cos(a) * r, 0.15 + 0.45 * u * hsh(i, 2) - 0.5 * u * u, math.sin(a) * r])
            s = 0.018; col = ((240, 70, 70), (70, 150, 240), (250, 210, 60), (90, 220, 110))[i % 4]
            Q.append(dict(quad([tuple(c + np.array([-s, 0, 0])), tuple(c + np.array([0, s, 0])), tuple(c + np.array([s, 0, 0])), tuple(c + np.array([0, -s, 0]))], col, True), wind=None))
    Q += box_on_floor(t)
    return Q
LOCK_FROM = [None]
def lock_pos(t, X):
    if t < T_LOCK[0]: return None
    if t < T_LOCK[1]:
        if X['box'] is not None and LOCK_FROM[0] is None: LOCK_FROM[0] = X['box'] + np.array([0, 0.1, 0])
        a = LOCK_FROM[0] if LOCK_FROM[0] is not None else (X['box'] if X['box'] is not None else HAND_PT)
        u = seg01(t, *T_LOCK); p = np.array(lerp3(tuple(a), tuple(LOCK_FLOOR), u)) + np.array([0, 0.3 * math.sin(PI * u), 0])
        return p, hd.Ry(u * 6) @ hd.Rx(u * 4)
    b = 0.04 * math.exp(-(t - T_LOCK[1]) * 10) * abs(math.sin((t - T_LOCK[1]) * 25))
    return LOCK_FLOOR + np.array([0, b, 0]), hd.Ry(-0.4) @ hd.Rx(-PI / 2 + 0.05)

# ======================= Goblin Bob =======================
CL = LT.CLIP_L
B_IDLE = dict(r=body.REST, l=CL, face=('deadpan', dict(press=0.6)))
B_KNOCK = dict(B_IDLE, r=A_(0.2, 0.1, 0.42, palm=(0, 0, 1), pole=(1, -0.6, 0), fingers='fist'), lean=0.1)
B_REACH = dict(B_IDLE, r=A_(0.16, -0.05, 0.45, palm=(0, 1, 0.2), pole=(1, -0.8, -0.2), fingers='relaxed'), lean=0.18)
B_PUSH = dict(B_IDLE, r=A_(0.18, 0.06, 0.48, palm=(0, 0, 1), pole=(1, -0.8, 0), fingers='point'), lean=0.12, face=('deadpan', dict(eyesR=0.45, eyesL=0.45)))
B_SHOW = dict(r=A_(0.2, -0.06, 0.3, palm=(-1, 0, 0.3), fingers='point'), l=dict(hc=(-0.04, 0.06, 0.34), palm_c=(0.2, 0.0, 1.0), pole_c=(-1, -0.6, -0.2), fingers='fist', wrist=(0.0, 0.0), shrug=(0.0, 0.0)),
              head=(0.0, 0.05, 0.1), face=('deadpan', dict(eyesR=0.5, eyesL=0.5)))
B_WAIT = dict(B_IDLE, osc=[('lean', None, 0.02, 1.1)], face=('deadpan', dict(eyesR=0.5, eyesL=0.5)))
B_WRITE = dict(LT.WRITE, l=CL, face=('determined', dict(press=0.9)))
BOB_STOP = (-1.15, 5.95)
CLIP_CAM = (-0.15, 0.95, 5.45)
def _yaw_to(p): return ang_to((BOB_STOP[0], 0, BOB_STOP[1]), (p[0], 0, p[-1]))
BOB_A = Actor(LT.BOB, [(-5.0, B_IDLE), (T_KNOCK[0] - 0.3, B_KNOCK, dict(blend=0.25)), (T_KNOCK[2] + 0.2, B_IDLE, dict(blend=0.25)),
                       (T_TAKE[0] - 0.05, B_REACH, dict(blend=0.3)), (T_GRAB + 0.15, B_IDLE, dict(blend=0.3)), (T_PUSH[0] - 0.1, B_PUSH, dict(blend=0.3)),
                       (T_DOOR[0] + 0.3, B_IDLE, dict(blend=0.35)), (T_TURN[0], B_SHOW, dict(blend=0.45)), (21.0, B_WAIT, dict(blend=0.4)),
                       (T_TICK[0], B_WRITE, dict(blend=0.25)), (T_TICK[1] + 0.1, B_WAIT, dict(blend=0.3))],
              [(0.0, (0.45, 12.2)), (T_BOB_IN[0], (0.45, 12.2)), (T_BOB_IN[1], BOB_STOP)], stride=0.2, seed=3, yaw0=PI,
              faces=[(T_BOB_IN[1], _yaw_to((-1.6, 0, 5.85))), (T_TAKE[0] - 0.25, _yaw_to(TABLE_C)), (T_HAND[0], _yaw_to(HAND_PT)),
                     (T_PUSH[0] - 0.35, _yaw_to((-1.6, 0, 5.9))), (T_TURN[0], _yaw_to(CLIP_CAM)), (22.2, _yaw_to((K_DOORWAY[0], 0, K_DOORWAY[1])))])
def bstate(t):
    P = BOB_A.P(t)
    if T_KNOCK[0] - 0.2 <= t < T_KNOCK[2] + 0.25:                       # knock knock knock on the door bars
        k = max(win(t, tk - 0.08, tk + 0.06, 0.04) for tk in T_KNOCK); w = sm(seg01(t, T_KNOCK[0] - 0.2, T_KNOCK[0])) * (1 - sm(seg01(t, T_KNOCK[2] + 0.05, T_KNOCK[2] + 0.25)))
        set_hand(LT.BOB, P, 'r', np.array([-1.5 + 0.08 * (1 - k), 1.02, 5.86]), w, 'fist')
    if T_TAKE[0] <= t < T_HAND[0] + 0.05:
        set_hand(LT.BOB, P, 'r', TABLE_C + np.array([0.03, TABLE_TOP + 0.08, -0.02]), sm(seg01(t, T_TAKE[0], T_TAKE[0] + 0.3)) * (1 - sm(seg01(t, T_TAKE[1], T_HAND[0] + 0.05))), 'relaxed')
    if T_HAND[0] <= t < T_GRAB + 0.3:
        set_hand(LT.BOB, P, 'r', HAND_PT + np.array([0.04, -0.04, 0.0]), sm(seg01(t, T_HAND[0] - 0.05, T_HAND[1])) * (1 - sm(seg01(t, T_GRAB + 0.05, T_GRAB + 0.3))), 'relaxed')
    if T_PUSH[0] <= t < T_DOOR[0] + 0.3:
        lp = door_bar_pt(door_u(t)); set_hand(LT.BOB, P, 'r', lp, sm(seg01(t, T_PUSH[0], T_PUSH[1])) * (1 - sm(seg01(t, T_DOOR[0] + 0.05, T_DOOR[0] + 0.3))), 'point')
    return P
def box_pos(t):
    """the gift box: on the table, then in Bob's right hand, then through the door bars"""
    on_table = TABLE_C + np.array([0.03, TABLE_TOP + 0.06, -0.02])
    if t < T_TAKE[1] - 0.12: return on_table
    P = bstate(min(t, T_GRAB)); _ = goblin_q(LT.BOB, P)
    return grip_pt(P, 'r', 0.05, 0.03) + np.array([0, 0.05, 0])
CLIP_W, CLIP_H = 0.3, 0.4
def big_clip(P):
    RW = P['_RW']; g = grip_pt(P, 'l', 0.03, 0.0); n_ = RW @ nz(V((0.0, 0.2, 1.0))); up = RW @ V((0, 1.0, 0.0)); rt = RW @ V((1.0, 0, 0))
    c = g + rt * 0.1 + n_ * 0.03 + up * 0.08
    return LT.clipboard_quad(c, n_, up, CLIP_W, CLIP_H), n_
def bob_faces(t):
    P = bstate(t); Q = goblin_q(LT.BOB, P, hat=HAT_Y); cq, n_ = big_clip(P); Q += tag(LT.clipboard(cq, n_), 'wood')
    if T_TICK[0] <= t < T_TICK[1]:
        g = grip_pt(P, 'r', 0.05, 0.0); Q += hd.limb(tuple(g), tuple(g + P['_RW'] @ np.array([0.02, -0.04, 0.09])), 0.008, 0.004, (240, 200, 60), n=5, m=1)
    return Q, P, (cq, n_)
def clip_tex(t):
    """the sheet: a checklist + the red BUDGET CUT stamp after T_STAMP"""
    im = Image.new('RGBA', (120, 160), (240, 236, 222, 255)); d = ImageDraw.Draw(im)
    font.text(d, 'NEW HERO', 8, 6, (60, 60, 70, 255), 1, None)
    for k, s in enumerate(('CELL', 'SPOON', 'POSTER', 'QUEST')):
        y = 20 + k * 11; d.rectangle([8, y, 14, y + 6], outline=(60, 60, 70, 255)); font.text(d, s, 20, y, (60, 60, 70, 255), 1, None)
        if k < 3 or t >= T_TICK[0] + 0.4: d.line([(9, y + 3), (11, y + 5), (15, y - 1)], fill=(30, 140, 50, 255), width=2)
    if t >= T_STAMP:
        k = min(1.0, (t - T_STAMP) / 0.06); st = Image.new('RGBA', (120, 160), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
        ds.rectangle([4, 68, 115, 154], outline=(210, 30, 30, 255), width=3)
        for s, sc, y in (('BUDGET', 3, 74), ('CUT:', 3, 97), ('NO TUTORIAL', 1, 123), ('TAVERN', 2, 135)):
            font.text(ds, s, (120 - font.width(s, sc)) // 2, y, (210, 30, 30, 255), sc, None)
        st = st.rotate(-5, resample=Image.NEAREST, center=(60, 112))
        if k < 1: st = st.resize((int(120 * (1 + 0.4 * (1 - k))), int(160 * (1 + 0.4 * (1 - k)))), Image.NEAREST).crop((0, 0, 120, 160))
        im.alpha_composite(st)
    return im

# ======================= hero clones in the back cells (right side, facing the corridor) =======================
CLONES = [((2.0, 0.0, 4.65), 'red', T_CLONES[0], 0.0, -PI / 2 - 0.4), ((2.15, 0.0, 6.4), 'green', T_CLONES[1], PI, -PI / 2 - 0.6),
          ((2.0, 0.0, 8.45), 'orange', T_CLONES[2], 0.0, -PI / 2 - 0.8)]   # across the corridor (cells 2 + 3): lie along z, stand facing us
BLANK = dict(STAND, face=('deadpan', dict(eyesR=0.95, eyesL=0.95, open=0.1)), osc=[('head', 0, 0.6, 0.5)])
CPERF = [body.Performer(KS, [(-5.0, LIE), (tw, SITUP, dict(blend=0.6)), (tw + 0.65, dict(BLANK, osc=[('head', 0, 0.6, 0.45 + 0.12 * i)]), dict(blend=0.75))],
                        seed=20 + i) for i, (_, _, tw, _, _) in enumerate(CLONES)]
def clone_faces(t):
    Q = []; heads = []
    for i, ((x, y, z), cape, tw, y0, y1) in enumerate(CLONES):
        P = CPERF[i].at(t); P['base'] = (x, y, z); P['yaw'] = angl(y0, y1, sm(seg01(t, tw + 0.55, tw + 1.35))); P['cape_t'] = t
        f = P['face']
        if isinstance(f, dict) and t < tw + 0.3:
            f = dict(f); f['eyesR'] = f['eyesL'] = sm(seg01(t, tw - 0.1, tw + 0.25)); P['face'] = f
        Q += hero_clone(P, cape); heads.append(('clone%d' % i, head_c(P), 0.2))
    return Q, heads

# ======================= door =======================
def door_u(t):
    u = 1.0 * sm(seg01(t, *T_DOOR))                                    # u > 0 swings the leaf INTO the cell (iron_cell_door convention)
    if t >= T_DOOR[1]: u -= 0.04 * math.sin(min(1.0, seg01(t, T_DOOR[1], T_DOOR[1] + 0.6)) * PI * 2) * math.exp(-(t - T_DOOR[1]) * 3)   # a little bounce
    return u
def door_bar_pt(u):
    """a point on the door's free edge, goblin chest-high, on the corridor side"""
    p = lock_point(DP.DOOR_HINGE, -PI / 2, u, DP.DOOR_W, 2.2)
    return np.asarray(p, float) + np.array([0.06, -0.12, 0.0])

# ======================= camera (one take) =======================
SH_HOOK0 = shot((1.25, 1.2, 4.1), (-2.3, 1.15, 5.25), 64, 0.0, 0.0)
SH_HOOK = shot((0.55, 0.85, 5.25), (-2.3, 1.45, 5.2), 62, 0.012, 0.03)           # straight at the door: the knight on the floor, the sign above
SH_POSTER = shot((0.6, 1.15, 2.75), (-1.45, 1.0, 4.55), 64, 0.012, 0.03)         # the pillar poster + the knight behind the bars
SH_BOB = shot((0.85, 1.35, 3.1), (-0.6, 0.95, 7.2), 62, 0.008, 0.03)            # down the corridor: Bob hurries in, the hero at the door (left)
SH_HAND = shot((0.45, 1.15, 5.45), (-1.75, 1.05, 5.68), 54, 0.012, 0.02)        # the hand-off: knight behind the door bars, Bob right
SH_DOOR = shot((0.6, 1.2, 5.05), (-1.9, 0.8, 5.55), 58, 0.008, 0.03)            # wider + lower: the padlock on the floor, the door swings in
SH_CLIP = shot(CLIP_CAM, (-0.84, 0.82, 5.8), 50, 0.0, 0.012)                    # Bob shows the clipboard, close
SH_CLONES = shot((-1.25, 1.45, 4.2), (2.13, 1.1, 5.7), 66, 0.01, 0.03)        # across the corridor: the clones wake in cells 2 + 3, one by one
SH_RAISE = shot((-0.25, 0.95, 5.25), (-1.95, 1.85, 5.45), 58, 0.01, 0.03)        # the spoon raised in the open doorway, low and heroic
SH_SIGN = shot((0.1, 2.45, 5.4), (-1.55, 2.74, 5.4), 52, 0.03, 0.0)             # the push into NEW GAME STARTS HERE
SH_SIGN_A = shot((-0.04, 1.85, 5.34), (-1.63, 2.38, 5.42), 54.4, 0.02, 0.0)      # half way up: the sign already below the 18-22 % band
CAM = CamPath([(0, 0, SH_HOOK0), (0.0, 2.3, SH_HOOK), (5.0, 6.3, SH_POSTER), (7.45, 8.4, SH_BOB), (11.1, 12.1, SH_HAND),
               (13.9, 14.8, SH_DOOR), (16.5, 17.35, SH_CLIP), (19.6, 20.3, SH_CLONES), (22.0, 22.8, SH_RAISE),
               (24.7, 25.6, SH_SIGN_A), (25.6, DUR, SH_SIGN)])                    # the sign is under the question band before it shows
def cam_at(t): return CAM(t)

# ======================= render =======================
RND = Renderer(W, H, fog=DP.FOG)
def lights(t, sh):
    L = DP.lights(t)
    L.append(((sh['cam'][0], sh['cam'][1] + 1.2, sh['cam'][2]), (235, 228, 255), 1.05))          # neutral key from the lens side (the knight is not a ghost)
    L.append(((HC[0] + 0.4, 2.4, HC[2] + 0.4), (190, 210, 200), 0.5))                             # the cell itself
    for (x, y, z), cape, tw, y0, y1 in CLONES: L.append(((1.3, 2.2, z), (220, 225, 235), 0.32))           # a little light on each clone (capes read)
    L.append(((-1.9, 1.9, 5.6), (255, 214, 176), 0.35))                                                          # a warm fill on the hero (skin, not a ghost)
    if T_RAISE[1] - 0.1 <= t < QUEST[1] + 0.3: L.append(((-1.6, 2.8, 5.45), (255, 230, 170), 1.0 * win(t, T_RAISE[1] - 0.1, QUEST[1] + 0.3, 0.4)))   # the heroic beam
    return L
DECALS = [kit_decal(d) for d in DP.DECALS] + [(POSTER, POSTER_TEX, dict(light=True, front=(1, 0, 0)))]
def render3d(t, cam=None):
    sh = cam or cam_at(t); KQ, KP, KX = knight_faces(t, sh['cam']); BQ, BP, clip = bob_faces(t); CQ, cheads = clone_faces(t)
    cp = np.asarray(sh['cam'], float)
    dyn = [f for f in DP.dynamic(t, door=door_u(t)) if not (tuple(f['col']) == (150, 200, 190) and np.linalg.norm(np.asarray(f['c'], float) - cp) < 2.2)]   # no drip at the lens
    layers = [STATIC, SET_PROPS, dyn, KQ, BQ, CQ, loose_faces(t, KX)]
    if T_RAISE[1] <= t < T_RAISE[1] + 0.6 and KX['spoon'] is not None:                              # the spoon glint (star)
        u = (t - T_RAISE[1]) / 0.6; c = KX['spoon'] + np.array([0, 0.06, 0]); s = 0.09 * math.sin(PI * u)
        layers.append([dict(quad([tuple(c + np.array([-s, 0, 0])), tuple(c + np.array([0, s * 2, 0])), tuple(c + np.array([s, 0, 0])), tuple(c + np.array([0, -s * 2, 0]))], (255, 250, 200), True), wind=None)])
    fr = Frame3D(RND, sh, layers, lights(t, sh), fog=DP.FOG_RANGE, ambient=DP.AMBIENT + 0.08)
    fr.KP, fr.BP, fr.KX, fr.clip, fr.cheads = KP, BP, KX, clip, cheads
    return fr

# ======================= 2D =======================
TITLE_T = BigText([[('JAIL', WHT), (' AGAIN?!', YEL)]], 0.0, 3.0, 0.045, sc=13, pop=False)                # 0:00 hook: 2 words, one glance
# 12 Dec 2026 (Enes, CLAUDE.md s.9.3): the closing question is now a blue PS1 two-choice box centred on the 18-22 % band (was: WHICH RPG PUT YOU / IN JAIL FIRST?)
QUESTION = ChoiceBox('FIRST MOVE IN JAIL:', ['LOOT THE CELL', 'RUSH THE DOOR'], Q_T0, 1e9, cy=0.20)
SUBS = voice_subs(SLUG, VOICE, hil=('jail', 'hairstyle', 'trial', 'crime', 'guard', 'spoon', 'never', 'locked', 'criminal', 'budget', 'tutorial',
                                    'tavern', 'level-one', 'kill', 'god', 'game'),
                  line_y={'01_hook': 0.78, '04_mid_beat': 0.78, '05_twist': 0.78, '06_payoff': [(0, 0.70), (22.56, 0.74), (24.88, 0.78), (25.14, 0.50)]})   # frame scan (sub_place --table): the glide + the push lower his face   # tools/qa/sub_place.py: off faces, the UN-LOCKED tag + padlock
KIT_CARD = Card('STARTER KIT card', [('STARTER KIT:', GOLD, 2), ('1 RUSTY SPOON', WHT, 2)], *CARD_KIT, cx=0.5, y=0.165)
def ui(t, fr):
    cv = Canvas(); KIT_CARD.draw(cv, t)
    if TAG[0] <= t < TAG[1]:                                                        # the tag on the padlock (floats above it, swings)
        a = sm(seg01(t, TAG[0], TAG[0] + 0.12)) * (1 - sm(seg01(t, TAG[1] - 0.1, TAG[1])))
        lp = LOCK_FLOOR + np.array([0, 0.05, 0]); pr = fr.proj(lp)
        if pr is not None and a > 0.05:
            px, py = pr[0] * CW / W, pr[1] * CH / H; s = 'UN-LOCKED'; w = font.width(s, 2) + 12; sw = 6 * math.sin(t * 4.0)
            x = int(min(CW * 0.94 - w, max(CW * 0.06, px - w // 2 + sw))); y = max(int(CH * 0.3), int(py) - 70)
            cv.d.line([(x + w // 2, y + 22), (int(px), int(py))], fill=(230, 220, 190, 255), width=1)
            cv.d.rectangle([x, y, x + w, y + 22], fill=(236, 228, 200, 255), outline=(60, 40, 30, 255), width=2)
            font.text(cv.d, s, x + 6, y + 5, (200, 30, 30, 255), 2, None); cv.used = True
            cv.boxes.append(('UN-LOCKED tag', (x / CW, y / CH, (x + w) / CW, (y + 22) / CH)))
    if QUEST[0] <= t < QUEST[1]:                                                    # QUEST: KILL GOD high above the raised spoon (never on the face)
        a = sm(seg01(t, QUEST[0], QUEST[0] + 0.12)) * (1 - sm(seg01(t, QUEST[1] - 0.1, QUEST[1])))
        if a > 0.05:
            s1, s2 = 'QUEST:', 'KILL GOD'; w = max(font.width(s1, 2), font.width(s2, 3)) + 24; cx = int(CW * 0.5); y0 = int(CH * 0.075) - int((1 - a) * 14)
            panel(cv.d, cx - w // 2, y0, cx + w // 2, y0 + 52, (40, 10, 10, 225), (255, 120, 60))
            cv.ot(s1, cx - font.width(s1, 2) // 2, y0 + 9, (255, 170, 120), 2, o=1); cv.ot(s2, cx - font.width(s2, 3) // 2, y0 + 26, (255, 236, 160), 3, o=1)
            cv.boxes.append(('QUEST', ((cx - w // 2) / CW, y0 / CH, (cx + w // 2) / CW, (y0 + 52) / CH)))
    return cv
def clip_decal(fr, t):
    cq, n_ = fr.clip; return (cq, clip_tex(t), dict(light=True, front=n_, kmin=0.85, kmax=1.3))
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS + [clip_decal(fr, t)]: arr = decal(arr, fr, c, tex, **kw)
    arr = ui(t, fr).apply(arr); arr = TITLE_T.apply(arr, t); arr = QUESTION.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS: arr = decal(arr, fr, c, tex, **kw)
    return arr
def thumbnail(out):
    """spoiler-free: the knight peeking through the green door bars, NEW GAME STARTS HERE above; JAIL AGAIN?! (no spoon, no budget joke)"""
    cam = shot((0.5, 1.25, 5.45), (-2.05, 1.85, 5.45), 50)
    return make_thumb(sys.modules[__name__], 9.4, [[('JAIL', WHT), (' AGAIN?!', YEL)]], out, sc=13, y=0.6, cam=cam)
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if TITLE_T.on(t): boxes.append(('hook text', TITLE_T.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    heads = [('knight', head_c(fr.KP), 0.2), ('bob', head_c(fr.BP), 0.22)] + fr.cheads
    near = [('knight', knight_q(dict(fr.KP))), ('bob', goblin_q(LT.BOB, dict(fr.BP)))]
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.45)

# ======================= audio =======================
def build_sting(path):
    """12 Dec 2026 (CLAUDE.md s.8): the hard retro iron-door / chain CLANG at 0.0 s, as its own one-shot file: voice_pipeline --sting
    lays it on top AFTER the narrator ducking (in the bed it was ducked -9 dB by the narrator who starts at 0.1 s)"""
    m = Mix(0.9, (), seed=9)
    m.clank(0.0, 0.30, 901, 0.85); m.clank(0.012, 0.16, 902, 1.35); m.thud(0.0, 62, 0.22, 0.35, 903); m.nb(0.0, 0.06, 2500, 9000, 0.10, 904)
    for j, dt in enumerate((0.08, 0.15, 0.21, 0.3)): m.clink(dt, 0.035 * (1 - 0.18 * j), 905 + j, f=2000 + 420 * j)   # the chain settles
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def build_audio(path):
    m = Mix(DUR, (), seed=7); rng = np.random.default_rng(3); n = m.n
    m.bed += m.lowpass_long(rng.normal(0, 1, n), 30, 220) * 0.10                       # cold stone drone
    m.bed += m.lowpass_long(rng.normal(0, 1, n), 900, 3000) * 0.012                     # air
    for k in range(int(DUR * 3)):                                                       # the torches: soft crackle
        t0 = rng.uniform(0, DUR - 0.1); d = 0.02; x = m.T(d); m.put('bed', m.bp(m.noise(d, 900 + k), 1500, 7000) * np.exp(-x * 200), t0, rng.uniform(0.01, 0.03))
    def drip(t0, v=0.06, f=1400):
        x = m.T(0.18); m.put('fx', np.sin(2 * np.pi * (f + 900 * np.exp(-x * 40)) * x) * np.exp(-x * 30), t0, v)
        m.put('fx', np.sin(2 * np.pi * f * 0.5 * x) * np.exp(-x * 20), t0 + 0.04, v * 0.3)
    for k, t0 in enumerate([0.12] + list(np.arange(1.9, DUR - 0.3, 2.35))): drip(t0 + (0 if k == 0 else 0.3 * hsh(k, 2)), 0.07 if k == 0 else 0.035, 1200 + 500 * hsh(k, 3))
    def chain(t0, v=0.04, k=5, seed=0):
        r = np.random.default_rng(seed)
        for j in range(k): m.clink(t0 + j * r.uniform(0.05, 0.11), v * r.uniform(0.5, 1.0), seed + j, f=r.uniform(1700, 3200))
    chain(0.35, 0.05, 6, 11); chain(5.8, 0.02, 4, 40); chain(20.0, 0.02, 4, 60)
    # ---- music: an ominous intro, a dry plucky 8-bit "level 1" loop, a sad fall on the spoon, the stamp sting, a fake-epic fanfare, a soft outro
    for k in range(4): m.tone(k * 0.8, 40 + (0, 3, 0, -2)[k], 0.75, 0.05, 'tri', dec=2.0, buf='mus')
    BPM = 116; st = 60 / BPM / 2; bass = [45, 45, 52, 45, 48, 45, 52, 43]; lead = [69, None, 72, None, 71, 69, None, 64, 67, None, 69, None, 72, 74, None, 76]
    def loop(a, b, v=1.0):
        k = int(math.ceil(a / st))
        while k * st < b:
            tt = k * st
            m.tone(tt, bass[k % 8], st * 0.8, 0.045 * v, 'sq', duty=0.25, dec=7, buf='mus')
            ln = lead[k % 16]
            if ln is not None and (k // 16) % 2 == 1: m.tone(tt, ln, st * 0.9, 0.02 * v, 'sq', duty=0.125, dec=5, buf='mus')
            if k % 4 == 2: m.nb(tt, 0.04, 3000, 9000, 0.02 * v, 500 + k, buf='mus')
            k += 1
    loop(3.2, T_OPEN - 0.05); loop(T_DOOR[1] + 0.2, T_STAMP - 0.05, 0.8); loop(T_STAMP + 1.2, T_RAISE[0] - 0.05, 0.7)
    for k, mm in enumerate((76, 72, 67, 60)): m.tone(T_OPEN + 0.05 + k * 0.09, mm, 0.25, 0.04, 'sq', duty=0.5, dec=6, buf='mus')   # the sad fall (one spoon)
    m.tone(T_OPEN + 0.43, 55, 0.6, 0.035, 'saw', dec=3, glide=-0.06, buf='mus')
    m.tone(T_STAMP, 38, 0.8, 0.06, 'sq', duty=0.5, dec=3, buf='mus'); m.tone(T_STAMP, 50, 0.5, 0.04, 'saw', dec=4, buf='mus')        # the stamp sting
    for k, mm in enumerate((60, 64, 67, 72, 67, 72, 76, 79)):                                                                      # fake-epic fanfare
        m.tone(T_RAISE[0] + 0.1 + k * 0.13, mm, 0.35 if k < 7 else 1.2, 0.045, 'sq', duty=0.5 if k % 2 else 0.25, dec=4 if k < 7 else 1.6, buf='mus')
        m.tone(T_RAISE[0] + 0.1 + k * 0.13, mm - 12, 0.3, 0.03, 'tri', dec=4, buf='mus')
    m.pad(T_RAISE[0] + 1.2, DUR + 0.5, [48, 55, 60, 64], 0.022)
    loop(Q_T0 - 0.1, DUR + 0.1, 0.55)                                                                                                   # runs to the end (no dead air)
    # ---- sfx
    m.nb(T_SIT[0], 0.5, 300, 2500, 0.05, 101); m.clank(T_SIT[0] + 0.3, 0.05, 102, 1.3); m.clank(T_STAND[0] + 0.3, 0.06, 103, 1.1)
    for k in range(3): m.nb(T_STAND[0] + 0.15 * k, 0.12, 400, 3000, 0.03, 110 + k)
    for k in range(3): m.thud(T_TODOOR[0] + 0.15 + k * 0.3, 90, 0.05, 0.2, 120 + k)
    m.clank(T_TODOOR[1] - 0.05, 0.05, 125, 1.5)                                                                                   # hands on the bars
    tt = T_BOB_IN[0] + 0.2; k = 0
    while tt < T_BOB_IN[1]: m.thud(tt, 140, 0.03, 0.12, 200 + k); m.nb(tt, 0.05, 1500, 5000, 0.012, 300 + k); tt += 0.21; k += 1
    for t0 in T_KNOCK: m.clank(t0, 0.13, 400 + int(t0 * 10), 1.6); m.thud(t0, 120, 0.06, 0.15, 410)
    m.nb(T_TAKE[1] - 0.15, 0.18, 800, 5000, 0.03, 420)
    for k, mm in enumerate((84, 88)): m.tone(CARD_KIT[0] + k * 0.06, mm, 0.1, 0.03, 'sq', duty=0.25, dec=14, buf='ui')
    m.nb(T_OPEN - 0.02, 0.08, 1500, 8000, 0.09, 430); m.tone(T_OPEN, 72, 0.12, 0.04, 'sin', dec=12, glide=0.8)            # ribbon pop + paper
    m.clink(T_SPOON + 0.12, 0.06, 440, 2900)                                                                                # the spoon "ting"
    m.clank(T_LOCK[1], 0.1, 450, 1.8); m.clink(T_LOCK[1] + 0.12, 0.03, 451, 3400)                                          # the padlock hits the floor
    m.thud(T_BACK[0] + 0.4, 160, 0.04, 0.15, 455)                                                                           # the empty box lands
    m.creak(T_DOOR[0] - 0.05, T_DOOR[1] - T_DOOR[0] + 0.25, 0.09, 360, 460); m.creak(T_DOOR[0] + 0.2, 0.7, 0.05, 520, 461)
    m.clank(T_DOOR[1], 0.09, 462, 0.8); m.thud(T_DOOR[1], 70, 0.1, 0.4, 463)
    m.whoosh(T_TURN[0], 0.3, 0.04, 470); m.thud(T_STAMP, 60, 0.22, 0.3, 471); m.nb(T_STAMP, 0.1, 100, 1500, 0.08, 472)
    for k, tw in enumerate(T_CLONES): m.nb(tw, 0.5, 300, 2500, 0.03, 480 + k); m.clank(tw + 0.3, 0.035, 490 + k, 1.2 + 0.1 * k)
    m.whoosh(T_RAISE[0], 0.4, 0.06, 500, 600, 5000); m.put('fx', sfx.sparkle(1.0, 10, 501), T_RAISE[1] - 0.05, 0.08)
    for k in range(2): m.nb(T_TICK[0] + 0.3 + k * 0.16, 0.07, 2500, 8000, 0.05, 510 + k)
    m.menu_tick(QUEST[0], 0.04); m.whoosh(24.7, 0.9, 0.05, 520, 300, 2400); m.menu_tick(Q_T0, 0.05)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'pst', SLUG)
