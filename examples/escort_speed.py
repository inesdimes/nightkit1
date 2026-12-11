"""WHY DO RPG ESCORT NPCS WALK AT THAT CURSED SPEED? (escort_speed, 11 Dec 2026, Enes's Gemini batch brief, job 3) - no-voice Short.
Set: scenes/moonlit_courtyard (deep navy night) - after the warm amber tavern. 31.0 s, 9:16, 24 fps, 180x320 x6.
Cast: the series knight + the escort NPC (assets/escort_npc: arrogant noble, yellow PROTECT arrow, a gold wrist stopwatch).
Visual joke without sound: WALK 2.0 < NPC 3.1 < RUN 5.0, so the hero can only stutter (run 1 s, stop 1 s); the NPC is PAID BY THE HOUR;
two metres from the gate he trips on one pebble and walks into the wall forever.
One take: tracking shots (cameras follow the walkers), the only cut is the loop.
    python examples/escort_speed.py timings | TEST=0,2,5 python examples/escort_speed.py | PART=qa python examples/escort_speed.py
    python tools/render_short.py examples/escort_speed.py --slug escort_speed --prefix esc"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
import scenes.moonlit_courtyard as MC
from scenes import kit
from scenes.kit import box
from assets.escort_npc import NOBLE, escort_npc, arrow_tip, watch_pos
from nightkit import sfx

SLUG = 'escort_speed'; TITLE = 'The most evil speed in gaming history (Walk 2.0 vs NPC 3.1)'   # FINAL (Enes 11 Dec): new 0:00 hook + narrator
BEATS = [('01_hook', 0.1, 3.1, 'side tracking shot: the knight and the escort NPC (yellow PROTECT arrow) walk across the moonlit courtyard',
          'Why do escort NPCs walk at that cursed speed?'),
         ('02_setup', 3.3, 7.6, 'WALK 2.0: the NPC overtakes him (NPC 3.1); RUN 5.0: now the knight shoots far ahead',
          'Walk, and he overtakes you. Run, and you leave him behind.'),
         ('03_npc_stops', 7.9, 11.2, 'three steps too far: the NPC freezes and stares at a blank wall - TOO FAR!',
          'Three steps too far, and he just... stops. Stares at a wall.'),
         ('04_mid_beat', 11.5, 16.6, 'the speed meter WALK 2.0 | NPC 3.1 | RUN 5.0; the knight can only stutter: run, stop, run, stop',
          'So you do the escort shuffle. Run. Stop. Run. Stop.'),
         ('05_twist', 17.0, 22.3, 'close on the NPC: he checks a gold stopwatch on his wrist and smirks - PAID BY THE HOUR, QUEST GUILD',
          'Because he is not slow. He is paid by the hour.'),
         ('06_payoff', 22.7, 26.6, 'two metres from the gate he trips on one pebble and walks into the wall forever; the knight grabs his head',
          'Two metres from the exit. One pebble. Gone.'),
         ('07_loop', 27.0, 30.8, 'the camera pulls back over the moonlit courtyard; closing question in the top band',
          'So, what was the worst escort mission you ever played?')]
# FINAL (Enes 11 Dec 2026): his new narration (tools/tts/shv.py, one clone voice), placed on the beats; word-pop subtitles
VOICE_ANCHORS = {'02_setup': 3.3, '03_npc_stops': 8.2, '04_mid_beat': 11.6, '05_twist': 17.3, '06_payoff': 22.3}
VOICE, DUR = place_voice_tight(SLUG, VOICE_ANCHORS, measure=True)                # 11 Dec evening: the video ends 0.12 s after the last word (no padding to 31 s)
N = int(round(DUR * FPS))
BEATS = voice_beats(BEATS, VOICE, SLUG)
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone (tools/tts/shv.py, seed 3000, one pass)') if VOICE else None)

# ======================= beats =======================
T_PASS = (3.2, 5.2)                      # the NPC speeds past the walking knight
T_RUN = (5.2, 7.5)                       # the knight runs, far ahead
T_FREEZE = 7.8                           # the NPC stops dead, turns to the blank wall
T_BACK = (9.6, 11.2)                     # the knight walks back to him
T_STUTTER = [(11.5, 12.4), (13.4, 14.2), (15.2, 16.1)]   # the knight's runs (between them: dead stops)
T_WATCH = (17.4, 18.0)                   # the NPC lifts the wrist, checks the stopwatch, smirks
T_TRIP = (22.6, 23.05); T_TOWALL = (23.05, 24.2); T_WALLWALK = 24.2
T_HEAD = (24.3, 24.8)                    # the knight grabs his head
TAGS = (3.3, 7.4); TOO_FAR = (8.3, 10.6); METER = (11.5, 16.6); BADGE = (17.55, 22.0); Q_T0 = 26.75   # tight end: just before 07_loop, >= 2.5 s on screen
POPUPS = [('speed tags', *TAGS), ('TOO FAR!', *TOO_FAR), ('speed meter', *METER), ('PAID BY THE HOUR badge', *BADGE), ('closing question', Q_T0, DUR)]

# ======================= paths =======================
# the knight (x -0.35) and the NPC (x 0.4) walk up the yard (+z) to the gate (z 17; the gate towers' inner face z 16.3)
KX, NX = -0.35, 0.4
K_PATH = [(0.0, (KX, 1.1)), (T_PASS[0], (KX, 3.5)), (T_PASS[1], (KX, 5.0)), (T_RUN[1], (KX, 11.6)), (T_BACK[0], (KX, 11.6)), (T_BACK[1], (KX, 9.4)),
          (T_STUTTER[0][0], (KX, 9.4)), (T_STUTTER[0][1], (KX, 11.2)), (T_STUTTER[1][0], (KX, 11.2)), (T_STUTTER[1][1], (KX, 12.85)),
          (T_STUTTER[2][0], (KX, 12.85)), (T_STUTTER[2][1], (KX, 14.6)), (16.9, (KX, 14.6)), (17.9, (-0.45, 15.25))]
N_PATH = [(0.0, (NX, 0.95)), (T_PASS[0], (NX, 3.35)), (T_PASS[1], (NX, 7.4)), (T_FREEZE, (NX, 8.35)), (11.5, (NX, 8.35)), (16.8, (NX, 13.35)),
          (T_TRIP[0], (NX, 14.95))]
PEBBLE = np.array([NX + 0.12, 0.02, 15.08])
WALL_SPOT = np.array([2.3, 0.0, 15.92])                                   # in front of the right gate tower (face at z 16.3)
KW = Walker(K_PATH, stride=0.4, yaw0=0.0)
NW = Walker(N_PATH, stride=0.3, yaw0=0.0)
def k_running(t): return (T_RUN[0] <= t < T_RUN[1]) or any(a <= t < b for a, b in T_STUTTER)

# ======================= the knight =======================
A_ = body.arm
K_WALK = dict(r=body.REST, l=body.mirror(body.REST), face=('determined', dict(press=0.4)))
K_RUNP = dict(r=A_(0.2, -0.12, 0.18, palm=(-1, 0, 0), fingers='fist'), l=body.mirror(A_(0.2, -0.12, 0.18, palm=(-1, 0, 0), fingers='fist')),
              lean=0.26, face=('determined', dict(press=1.0)), osc=[('rhc', 2, 0.09, 3.2), ('lhc', 2, -0.09, 3.2)])
K_WHAT = dict(body.GESTURES['shrug'], face=('shocked', dict(eyes=1.1)))
K_STOPP = dict(r=A_(0.3, -0.05, 0.15, palm=(0, -1, 0), fingers='spread'), l=body.mirror(A_(0.3, -0.05, 0.15, palm=(0, -1, 0), fingers='spread')),
               lean=-0.12, face=('determined', dict(press=1.0, eyes=1.1)))
K_WAIT = dict(body.GESTURES['arms_crossed'], face=('deadpan', dict(eyesR=0.55, eyesL=0.55)), osc=[('lean', None, 0.015, 1.6)])
K_HEAD = dict(r=A_(0.1, 0.36, 0.04, palm=(0, -1, 0), pole=(1, 0.2, 0.4), fingers='spread'), l=body.mirror(A_(0.1, 0.36, 0.04, palm=(0, -1, 0), pole=(1, 0.2, 0.4), fingers='spread')),
              lean=-0.08, head=(0.0, -0.15, 0.0), face=('shocked', dict(eyes=1.2)), osc=[('lean', None, 0.03, 1.1), ('head', 0, 0.12, 0.9)])
def _kkeys():
    k = [(-5.0, K_WALK), (T_RUN[0] - 0.1, K_RUNP, dict(blend=0.2)), (T_RUN[1], K_WALK, dict(blend=0.25)), (8.3, K_WHAT, dict(blend=0.3)),
         (T_BACK[0], K_WALK, dict(blend=0.3))]
    for a, b in T_STUTTER: k += [(a - 0.05, K_RUNP, dict(blend=0.12)), (b, K_STOPP, dict(blend=0.08))]
    k += [(16.9, K_WALK, dict(blend=0.3)), (18.0, K_WAIT, dict(blend=0.4)), (T_HEAD[0], K_HEAD, dict(blend=T_HEAD[1] - T_HEAD[0]))]
    return k
KPERF = body.Performer(KS, _kkeys(), seed=21)
def kstate(t):
    base, yaw, ph, ww = KW.state(t); run = k_running(t)
    P = KPERF.at(t, walk=ph, stride=0.5 if run else 0.3, walk_w=ww); P['base'] = base; P['cape_t'] = t
    if T_RUN[1] <= t < T_BACK[0]:                                    # turns round to look back at the frozen NPC
        yaw = angl(0.0, PI, sm(seg01(t, 8.0, 8.5)))
    if T_BACK[0] <= t < T_BACK[1]: yaw = PI                          # walks back (facing him)
    if T_BACK[1] - 0.25 <= t < T_STUTTER[0][0] + 0.3: yaw = angl(PI, 0.0, sm(seg01(t, T_BACK[1] - 0.25, T_STUTTER[0][0] + 0.3)))   # a 0.85 s turn, not a snap
    if t >= 17.9: yaw = angl(0.0, PI + 0.35, sm(seg01(t, 17.9, 18.4)))  # at the gate: faces back down the yard, waiting
    P['yaw'] = yaw
    return P

# ======================= the escort NPC =======================
N_WALKP = dict(r=dict(hc=(0.1, -0.3, -0.22), palm_c=(-1.0, 0.0, 0.0), pole_c=(1, -0.3, 0.5), fingers='relaxed', wrist=(0.0, 0.0), shrug=(0.0, 0.0)),
               l=dict(hc=(-0.1, -0.3, -0.22), palm_c=(1.0, 0.0, 0.0), pole_c=(-1, -0.3, 0.5), fingers='relaxed', wrist=(0.0, 0.0), shrug=(0.0, 0.0)),
               lean=-0.1, head=(0.0, -0.18, 0.0), face=('smug', dict(smR=0.5, smL=0.2)))
N_FAST = dict(N_WALKP, lean=0.0, face=('smug', dict(smR=0.8, smL=0.4)))
N_FROZEN = dict(r=body.REST, l=body.mirror(body.REST), head=(0.0, -0.05, 0.0), face=('deadpan', dict(eyesR=0.7, eyesL=0.7)))
N_WATCHP = dict(N_WALKP, l=dict(hc=(0.06, -0.04, 0.3), palm_c=(0.0, -1.0, 0.0), pole_c=(-1, -0.3, 0.2), fingers='relaxed', wrist=(0.0, 0.0), shrug=(0.0, 0.0)),
                head=(-0.15, 0.32, 0.0), face=('smug', dict(smR=1.0, smL=0.5, look=(0.0, -0.45))))
N_TRIPP = dict(r=A_(0.3, 0.05, 0.3, palm=(0, -1, 0.3), fingers='spread'), l=body.mirror(A_(0.3, 0.05, 0.3, palm=(0, -1, 0.3), fingers='spread')),
               lean=0.42, face=('shocked', dict(eyes=1.2)))
N_BONK = dict(N_FROZEN, lean=0.06, face=('deadpan', dict(eyesR=0.45, eyesL=0.45)), osc=[('head', 1, 0.05, 1.5)])
NPERF = body.Performer(NOBLE, [(-5.0, N_WALKP), (T_PASS[0], N_FAST, dict(blend=0.3)), (T_FREEZE, N_FROZEN, dict(blend=0.28)), (11.5, N_WALKP, dict(blend=0.3)),
                               (T_WATCH[0], N_WATCHP, dict(blend=0.85)), (21.4, N_WALKP, dict(blend=0.75)), (T_TRIP[0], N_TRIPP, dict(blend=0.3)),
                               (T_TOWALL[0], N_BONK, dict(blend=0.45))], seed=22)
WALL_YAW = ang_to((PEBBLE[0], 0, PEBBLE[2]), (WALL_SPOT[0], 0, WALL_SPOT[2]))
def nstate(t):
    base, yaw, ph, ww = NW.state(t); stride = 0.32
    if T_FREEZE <= t < 11.5:                                           # stares at the blank side wall
        yaw = angl(0.0, -PI / 2 - 0.25, sm(seg01(t, T_FREEZE + 0.05, T_FREEZE + 0.35))) if t < 11.2 else angl(-PI / 2 - 0.25, 0.0, sm(seg01(t, 11.2, 11.5)))
    if t >= T_TRIP[0]:
        if t < T_TOWALL[0]:
            u = seg01(t, *T_TRIP); base = (NX + 0.12 * u, 0.0, 14.95 + 0.15 * u); yaw = angl(0.0, WALL_YAW, sm(u)); ph = None; ww = 0.0
        elif t < T_WALLWALK:
            u = seg01(t, *T_TOWALL); a = np.array([NX + 0.12, 0.0, 15.1]); p = a + (WALL_SPOT - a) * u
            base = tuple(p); yaw = ang_to(tuple(a), tuple(WALL_SPOT)); ph = (t - T_TOWALL[0]) * 7.5; ww = 1.0
        else:                                                          # walks into the wall forever: legs going, a little bonk back each step
            ph = (t - T_TOWALL[0]) * 7.5; k = abs(math.sin(ph * 0.5)) ** 6
            d = nz(WALL_SPOT - np.array([NX + 0.12, 0, 15.1])); base = tuple(WALL_SPOT - d * 0.03 * k); yaw = ang_to((NX + 0.12, 0, 15.1), tuple(WALL_SPOT)); ww = 1.0
    P = NPERF.at(t, walk=ph, stride=stride, walk_w=ww); P['base'] = base; P['yaw'] = yaw; P['cape_t'] = t
    return P
def npc_faces(t):
    P = nstate(t); return escort_npc(P, t), P

# ======================= camera =======================
def _zs(t):
    return KW.state(t)[0][2], NW.state(t)[0][2]
def cam_track(t):
    """0-7.8 s: beside and a little ahead of the pair, widening as they split"""
    zk, zn = _zs(t); mid = (zk + zn) / 2; sep = abs(zk - zn)
    return dict(cam=(2.55 + 0.38 * sep, 1.4 + 0.12 * sep, mid + 1.9 - 0.12 * sep), tgt=(0.05, 1.05, mid + 0.15), fov=60 + 1.5 * min(sep, 4))
def cam_side(t):
    """11.4-16.8 s: side tracking of the stutter (looking -x across the yard)"""
    zk, zn = _zs(t); mid = 0.5 * (zk + zn)
    return dict(cam=(3.9, 1.45, mid - 0.35), tgt=(0.0, 1.0, mid + 0.25), fov=62)
def cam_close(t):
    """16.8-22.5 s: close 3/4 front of the NPC (his face + the wrist watch), backing away as he walks"""
    P = NW.state(min(t, T_TRIP[0] - 0.01))[0]
    return dict(cam=(P[0] + 0.75, 1.95, P[2] + 1.05), tgt=(P[0] + 0.0, 1.32, P[2] + 0.12), fov=54)
SH_FROZEN = shot((2.0, 1.45, 6.2), (0.25, 1.3, 9.2), 60, 0.008, 0.02)            # the NPC frozen in front, the knight far ahead
SH_GATE = shot((-0.2, 1.45, 13.1), (0.6, 1.1, 15.6), 64, 0.006, 0.02)          # the pebble, the wall walk, the knight at the gate
SH_PULL = shot((0.4, 6.2, 4.6), (0.8, 1.6, 14.8), 62, 0.0, 0.0)                 # pull back over the courtyard
CAM = CamPath([(0, 0, cam_track), (7.6, 8.6, SH_FROZEN), (11.15, 11.9, cam_side), (16.7, 17.5, cam_close),
               (22.1, 22.75, SH_GATE, dict(orbit=(NX, 14.85))),        # FINAL fix: round the NPC (the straight glide went through his hat, 22.38 s)
               (26.35, DUR - 0.25, SH_PULL)])                         # the pull back fits the tight end
def cam_at(t): return CAM(t)

# ======================= render =======================
RND = Renderer(W, H, fog=MC.FOG)
STATIC = MC.static()
def pebble():
    return kit.retag(hd.ellip(PEBBLE, hd.Ry(0.7), (0.05, 0.03, 0.04), 6, 3, (150, 150, 160)), {}, 'rock')
def lights(t, sh):
    L = [l for l in MC.lights(t) if _off_route(l[0])]
    L.append(((sh['cam'][0], sh['cam'][1] + 1.3, sh['cam'][2]), (200, 210, 255), 0.85))            # cool key from the lens (faces read in the night)
    return L
DECALS = [kit_decal(d) for d in MC.DECALS]
def _off_route(p):
    """the set's two yard torch posts stand on the tracking-camera route: this episode leaves them out (the gate torches stay)"""
    return all(math.hypot(p[0] - c[0], p[2] - c[2]) > 0.9 for c in MC.TORCH_POSTS)
def render3d(t, cam=None):
    sh = cam or cam_at(t); P = kstate(t); KQ = knight_q(P); NQ, NP = npc_faces(t)
    dyn = [f for f in MC.dynamic(t) if f['c'][1] > 6.0 or _off_route(f['c'])]
    layers = [STATIC, dyn, KQ, NQ, pebble()]
    if T_TRIP[0] <= t < T_TRIP[0] + 0.5:                                                    # the pebble skitters away
        u = seg01(t, T_TRIP[0], T_TRIP[0] + 0.5); layers[-1] = kit.retag(hd.ellip(PEBBLE + np.array([0.5 * u, 0.12 * math.sin(PI * u), 0.3 * u]), hd.Ry(0.7 + 9 * u), (0.05, 0.03, 0.04), 6, 3, (150, 150, 160)), {}, 'rock')
    elif t >= T_TRIP[0] + 0.5: layers[-1] = kit.retag(hd.ellip(PEBBLE + np.array([0.5, 0.0, 0.3]), hd.Ry(1.2), (0.05, 0.03, 0.04), 6, 3, (150, 150, 160)), {}, 'rock')
    fr = Frame3D(RND, sh, layers, lights(t, sh), fog=MC.FOG_RANGE, ambient=MC.AMBIENT + 0.06)
    fr.KP, fr.NP = P, NP
    return fr

# ======================= 2D =======================
TITLE_T = BigText([[('WALK: 2.0', WHT)], [('NPC: 3.1', YEL)]], 0.0, 3.0, 0.04, sc=15, pop=False)       # 0:00 hook: 2 rows, one glance (white: contrast on navy)
SUBS = voice_subs(SLUG, VOICE, hil=('evil', 'speed', 'history', 'walk', 'npc', 'sprint', 'freeze', 'wall', 'two', 'five', 'three', 'point', 'one',
                                    'purpose', 'coding', 'guild', 'hour', 'exit', 'pebble', 'twenty', 'minutes', 'escort', 'closely'))
QUESTION = BigText([[('WORST ESCORT MISSION', WHT)], [('IN GAMING?', YEL)]], Q_T0, 1e9, 0.1805, sc=5, gap=6)   # 2 rows inside 18-22 %, >= 8 % side margins
def ui(t, fr):
    cv = Canvas()
    if TAGS[0] <= t < TAGS[1]:                                                      # speed tags over the heads
        a = sm(seg01(t, TAGS[0], TAGS[0] + 0.12)) * (1 - sm(seg01(t, TAGS[1] - 0.1, TAGS[1])))
        if a > 0.3:
            ks = 'RUN 5.0' if t >= T_RUN[0] else 'WALK 2.0'; kc = (255, 110, 90) if t >= T_RUN[0] else (190, 220, 255)
            label_at(cv, fr, head_c(fr.KP, 0.42), ks, kc, 2, name='speed tag knight')
            label_at(cv, fr, arrow_tip(fr.NP, t) + np.array([0, 0.12, 0]), 'NPC 3.1', YEL, 2, name='speed tag npc')
    if TOO_FAR[0] <= t < TOO_FAR[1]:                                                # TOO FAR! over the frozen NPC (above his arrow)
        a = sm(seg01(t, TOO_FAR[0], TOO_FAR[0] + 0.1)) * (1 - sm(seg01(t, TOO_FAR[1] - 0.1, TOO_FAR[1])))
        if a > 0.3:
            col = (255, 70, 60) if int(t * 6) % 2 == 0 else (255, 200, 190)
            label_at(cv, fr, arrow_tip(fr.NP, t) + np.array([0, 0.16, 0]), 'TOO FAR!', col, 3, name='TOO FAR!')
    if METER[0] <= t < METER[1]:                                                    # the retro speed meter, top right (no faces up there)
        a = sm(seg01(t, METER[0], METER[0] + 0.15)) * (1 - sm(seg01(t, METER[1] - 0.12, METER[1])))
        if a > 0.3:
            x0, y0, w, h = int(CW * 0.47), int(CH * 0.075), int(CW * 0.49), 96; d = cv.d
            panel(d, x0, y0, x0 + w, y0 + h, (10, 12, 30, 225), (120, 200, 255)); cv.boxes.append(('speed meter', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
            rows = (('WALK', 2.0, (170, 200, 230)), ('NPC', 3.1, YEL), ('RUN', 5.0, (255, 110, 90)))
            for i, (nm, v, col) in enumerate(rows):
                y = y0 + 12 + i * 26; cv.ot(f'{nm} {v:.1f}', x0 + 10, y, col, 2, o=1)
                bx0 = x0 + 114; bw = w - 124; d.rectangle([bx0, y + 2, bx0 + bw, y + 11], fill=(0, 0, 0, 255))
                d.rectangle([bx0 + 1, y + 3, bx0 + 1 + int((bw - 2) * v / 5.0), y + 10], fill=col + (255,))
            # the knight's live speed: jumps between 0 and 5.0 (never 3.1)
            v = 5.0 if k_running(t) else 0.0; bx0 = x0 + 114; bw = w - 124; mx = bx0 + 1 + int((bw - 2) * v / 5.0)
            d.polygon([(mx - 5, y0 + h - 4), (mx + 5, y0 + h - 4), (mx, y0 + h - 12)], fill=(255, 255, 255, 255)); cv.ot('YOU', mx - 9, y0 + h + 2, WHT, 1, o=1)
            cv.used = True
    if BADGE[0] <= t < BADGE[1]:                                                    # PAID BY THE HOUR - QUEST GUILD (small rosette badge, top)
        a = sm(seg01(t, BADGE[0], BADGE[0] + 0.15)) * (1 - sm(seg01(t, BADGE[1] - 0.12, BADGE[1])))
        if a > 0.3:
            cx, cy = int(CW * 0.5), int(CH * 0.105) - int((1 - a) * 12); d = cv.d
            w = font.width('PAID BY THE HOUR', 2) + 30
            panel(d, cx - w // 2, cy - 4, cx + w // 2, cy + 46, (40, 28, 8, 230), (255, 206, 84))
            d.ellipse([cx - w // 2 - 14, cy + 4, cx - w // 2 + 14, cy + 32], fill=(230, 180, 60, 255), outline=(0, 0, 0, 255), width=2)
            font.text(d, 'G', cx - w // 2 - 5, cy + 11, (90, 60, 10, 255), 2, None)
            cv.ot('PAID BY THE HOUR', cx - font.width('PAID BY THE HOUR', 2) // 2 + 6, cy + 6, (255, 230, 150), 2, o=1)
            cv.ot('- QUEST GUILD -', cx - font.width('- QUEST GUILD -', 1) // 2 + 6, cy + 28, (230, 210, 170), 1, o=1)
            cv.boxes.append(('badge', ((cx - w // 2 - 14) / CW, (cy - 4) / CH, (cx + w // 2) / CW, (cy + 46) / CH)))
    return cv
def watch_decal(fr, t):
    """the stopwatch face (readable in the close-up): 12 ticks, a running red second hand, 'x 1 G/H'"""
    if not (16.6 <= t < 22.4): return None
    c, n = watch_pos(fr.NP); d_ = np.asarray(fr.NP['_ldir'], float); up = nz(np.cross(n, d_))
    im = Image.new('RGBA', (48, 48), (0, 0, 0, 0)); dd = ImageDraw.Draw(im); dd.ellipse([1, 1, 46, 46], fill=(246, 244, 236, 255), outline=(150, 120, 40, 255), width=2)
    for k in range(12):
        a = k * PI / 6; dd.line([(24 + 18 * math.sin(a), 24 - 18 * math.cos(a)), (24 + 21 * math.sin(a), 24 - 21 * math.cos(a))], fill=(40, 40, 40, 255), width=1)
    a = (t * 2 * PI / 3.0) % (2 * PI); dd.line([(24, 24), (24 + 17 * math.sin(a), 24 - 17 * math.cos(a))], fill=(220, 40, 30, 255), width=2)
    font.text(dd, '1G/H', 13, 30, (40, 90, 40, 255), 1, None)
    return (quad_corners(c + n * 0.012, n, up, 0.09, 0.09), im, dict(light=True, front=n, kmin=0.9, kmax=1.3))
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    decs = list(DECALS); wd = watch_decal(fr, t)
    if wd: decs.append(wd)
    for c, tex, kw in decs: arr = decal(arr, fr, c, tex, **kw)
    arr = ui(t, fr).apply(arr)
    for b in (TITLE_T, QUESTION): arr = b.apply(arr, t)
    if SUBS is not None: arr = SUBS.apply(arr, t)
    return arr
def frame_clean(t, cam=None):
    fr = render3d(t, cam); arr = final_rgb(fr.img)
    for c, tex, kw in DECALS: arr = decal(arr, fr, c, tex, **kw)
    return arr
def thumbnail(out):
    """spoiler-free: the bored knight (arms crossed) close in front, the NPC with the yellow arrow far behind, crawling; WALK: 2.0  NPC: 3.1"""
    P = body.Performer(KS, [(-5.0, dict(K_WAIT, face=('deadpan', dict(eyesR=0.5, eyesL=0.5, browR=-0.3, browL=-0.3))))]).at(1.0)
    P['base'] = (-0.3, 0.0, 12.6); P['yaw'] = 0.3; P['cape_t'] = 1.0                    # faces us (bored), the NPC crawls up behind him
    NPp = NPERF.at(2.0, walk=1.2, stride=0.3, walk_w=1.0); NPp['base'] = (0.55, 0.0, 6.2); NPp['yaw'] = 0.05; NPp['cape_t'] = 2.0
    sh = shot((0.35, 1.45, 14.7), (0.05, 1.25, 9.0), 56)
    fr = Frame3D(RND, sh, [STATIC, MC.dynamic(2.0), knight_q(P), escort_npc(NPp, 2.0)], lights(2.0, sh), fog=MC.FOG_RANGE, ambient=MC.AMBIENT + 0.06)
    arr = final_rgb(fr.img)
    for c, tex, kw in DECALS: arr = decal(arr, fr, c, tex, **kw)
    rgb, a, box_ = big_text_layer([[('WALK: 2.0', (190, 220, 255))], [('NPC: 3.1', YEL)]], 12, int(FH * 0.6), outline=15)
    assert 0.2 <= box_[1] and box_[3] <= 0.8, box_
    arr = arr * (1 - a[..., None]) + rgb * a[..., None]
    os.makedirs(os.path.dirname(out), exist_ok=True); Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).save(out); return out, box_
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if TITLE_T.on(t): boxes.append(('hook text', TITLE_T.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    heads = [('knight', head_c(fr.KP), 0.2), ('npc', head_c(fr.NP), 0.2)]
    near = [('knight', knight_q(dict(fr.KP))), ('npc', escort_npc(dict(fr.NP), t))]
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.45)

# ======================= audio =======================
def build_audio(path):
    m = Mix(DUR, (), seed=31); rng = np.random.default_rng(41); n = m.n; tt = m.t
    wind = m.lowpass_long(rng.normal(0, 1, n), 120, 900) * (0.045 + 0.03 * np.sin(2 * np.pi * 0.11 * tt) ** 2)
    m.bed += wind + m.lowpass_long(rng.normal(0, 1, n), 25, 120) * 0.05
    for k in range(int(DUR * 1.6)):                                                   # crickets
        t0 = rng.uniform(0, DUR - 0.3)
        for j in range(3): m.tone(t0 + j * 0.05, 100 + rng.integers(0, 3), 0.03, 0.006, 'sin', dec=60, buf='bed')
    # footsteps: the knight (armoured: thud + clink), the NPC (light taps); from the walk phases
    def steps(walker, t0, t1, heavy, seed):
        last = None
        for f in range(int(t0 * 100), int(t1 * 100)):
            t = f / 100.0; base, yaw, ph, ww = walker.state(t)
            if ph is None: last = None; continue
            k = int(ph / PI)
            if last is not None and k != last:
                if heavy: m.thud(t, 110, 0.05, 0.12, seed + f); m.clink(t + 0.01, 0.012, seed + f, 2600)
                else: m.nb(t, 0.04, 1500, 6000, 0.02, seed + f)
            last = k
    steps(KW, 0.0, 22.6, True, 100); steps(NW, 0.0, T_TRIP[0], False, 5000)
    # music: a plodding 8-bit "escort march" that only plays while the KNIGHT moves (it stutters with him), a sly tick-tock for the watch
    BPM = 120; st = 60 / BPM / 2; mel = [67, None, 64, None, 65, 67, None, 60, 62, None, 64, 62, None, 60, None, None]; bas = [36, 43, 41, 43]
    k = 0
    while k * st < 22.4:
        t0 = k * st; mv = KW.state(t0)[2] is not None or t0 < 3.2
        if mv:
            mm = mel[k % 16]
            if mm is not None: m.tone(t0, mm, st * 0.85, 0.02, 'sq', duty=0.25, dec=5, buf='mus')
            if k % 2 == 0: m.tone(t0, bas[(k // 2) % 4], st * 1.6, 0.03, 'tri', dec=3, buf='mus')
        k += 1
    for a, b in T_STUTTER: m.whoosh(a, 0.25, 0.05, int(a * 10), 400, 3000); m.nb(b, 0.2, 900, 5000, 0.06, int(b * 10) + 1)   # run off / skid stop
    m.whoosh(T_RUN[0], 0.3, 0.06, 77, 500, 3500)
    for k in range(3): m.tone(TOO_FAR[0] + k * 0.18, (79, 74, 67)[k], 0.14, 0.05, 'sq', duty=0.5, dec=8, buf='ui')            # error beeps
    for k in range(int((22.0 - T_WATCH[0]) / 0.5)): m.tick(T_WATCH[0] + k * 0.5, 0.035 if k % 2 == 0 else 0.025, 3200 if k % 2 == 0 else 2600)
    m.put('fx', sfx.coin(7, 1.0), BADGE[0] + 0.05, 0.12); m.put('fx', sfx.coin(8, 1.25), BADGE[0] + 0.16, 0.1)
    for k, mm in enumerate((72, 76, 79)): m.tone(17.5 + k * 0.12, mm, 0.3, 0.025, 'tri', dec=5, buf='mus')              # sly little lick
    m.clink(T_TRIP[0] + 0.02, 0.04, 9001, 4200); m.nb(T_TRIP[0], 0.3, 300, 2500, 0.05, 9002); m.tone(T_TRIP[0] + 0.05, 72, 0.4, 0.03, 'sin', dec=5, glide=-0.4)
    for k in range(40):                                                                # thud thud (every step into the wall), to the end
        t0 = T_WALLWALK + k * (PI / 7.5) * 2 / 2
        if t0 >= DUR - 0.05: break
        m.thud(t0, 85, 0.07, 0.18, 9100 + k)
    for k, mm in enumerate((67, 66, 65, 64)): m.tone(T_HEAD[0] + 0.1 + k * 0.35, mm, 0.34, 0.03, 'saw', dec=2.5, buf='mus')   # wah-wah-wah-waah
    m.pad(26.3, DUR + 0.5, [48, 52, 55, 59], 0.018)
    m.whoosh(26.35, 1.2, 0.04, 9300, 200, 1800); m.menu_tick(Q_T0, 0.05)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'esc', SLUG)
