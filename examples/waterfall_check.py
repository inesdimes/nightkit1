"""WHY DO GAMERS ALWAYS CHECK BEHIND WATERFALLS? (waterfall_check, 18 Dec 2026, Enes's 3-episode brief, Sunday upload).
Sets: scenes/emerald_waterfall (sunlit emerald cliffs, turquoise pond + two falls: WF1 solid rock behind, WF2 hides a cave) and
scenes/waterfall_cave (dim mossy secret cave). Cast: the series knight (soaked), Goblin Bob (camp chair + coffee, recurring crew).
Visual joke without sound: the knight sprints into WF1 -> BONK on solid rock, flops into the pond; pops up and checks the rock for a seam;
dives through WF2 into a secret cave, superhero landing... no chest: Bob on a camp chair sipping coffee by the WATERFALL CHECK LOG
(CHECKED BY 4,812 PLAYERS / CHESTS FOUND: 0); the knight whacks the back wall (illusory?); finds ONE damp pebble and holds it up like a
relic (Bob facepalms); outside he spots WF1 again and his legs lock on -> sprint (loops into frame 0).
Baits (CLAUDE.md s.9): "forty-six" vs WATERFALLS CHECKED: 47 + WALL HITS 1 -> 2 -> 4; the log sign ((GO DO THE MAIN QUEST)); the blue PS1
choice box; the jab at completionists who check every waterfall.
    python examples/waterfall_check.py timings | TEST=0,3.2,12 python examples/waterfall_check.py | PART=qa python examples/waterfall_check.py
    bash tools/short_final_runner.sh waterfall_check wfc"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sh_common import *
from dns_common import ps1_panel
import scenes.emerald_waterfall as EW
import scenes.waterfall_cave as WC
from scenes import kit
from assets.waterfall_props import splash, drips, bonk_stars, eye_gleam, log_texture, damp_pebble
from assets.fishing_gear import camp_chair
from assets.coffee_mug_boss import mug
from nightkit import sfx, fx as FX
from final_boss import xform

SLUG = 'waterfall_check'; TITLE = 'Why do gamers always check behind waterfalls?'
BEATS = [('01_hook', 0.05, 3.1, 'frame 0: the knight sprints along the causeway into WF1, BONK on solid rock at 0.55 s, flops into the pond', ''),
         ('02_question', 3.2, 6.5, 'pops up dripping, climbs onto the ledge, presses his face along the rock checking for a seam', ''),
         ('03_pavlov', 6.6, 11.0, 'WF2: heroic dive through the curtain -> bursts into the cave, superhero landing, eyes gleaming; record scratch', ''),
         ('04_log', 11.1, 16.2, 'empty cave: Goblin Bob on a camp chair with coffee by the WATERFALL CHECK LOG sign (readable); thumb to the exit', ''),
         ('05_wall', 16.3, 21.5, 'sword on the mossy back wall x3 (sparks); WATERFALLS CHECKED: 47 / LOOT FOUND: 0 / WALL HITS: 1 -> 2 -> 4', ''),
         ('06_pebble', 21.6, 26.5, 'one dull damp pebble held up like a relic: FOUND: 1 DAMP PEBBLE (0 GOLD); Bob facepalms', ''),
         ('07_loop', 26.6, 30.8, 'outside: pebble in hand, spots WF1, the legs lock on: sprint (-> frame 0); choice box', '')]
ANCHORS = {'02_question': 3.4, '03_pavlov': 6.8, '04_log': 11.3, '05_wall': 16.5, '06_pebble': 21.8}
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
def write_timings_file(): return write_timings(SLUG, TITLE, DUR, BEATS, extra=dict(narrator='Enes clone from Kokoro am_michael (tools/tts/shv.py wfv, seed 3000, speed 1.32)'))
S_ = {k: v[0] for k, v in VS_.items()}; E_ = {k: v[1] for k, v in VS_.items()}

# ======================= beats (tied to the spoken words) =======================
V_RUN = 6.0                                                    # sprint speed (m/s), the same in the hook and the loop
Z_BONK = EW.Z1 - 0.24
T_BONK = 0.55                                                  # the brief: BONK at 0.55 s
Z_START = Z_BONK - V_RUN * T_BONK                              # where he is at frame 0 (and at the very last frame)
TITLE_T1 = 2.35
T_SPLASH = T_BONK + 0.62
T_W2 = S_['02_question'] - 0.15                                # pops up out of the pond
T_UP = (T_W2, T_W2 + 0.55); T_CLIMB = (T_UP[1], T_UP[1] + 0.75); T_PRESS = (T_CLIMB[1] + 0.15, S_['03_pavlov'] - 0.2)
T_WF2 = S_['03_pavlov'] - 0.1                                  # cut to the tall falls
T_DIVE = word_t('03_pavlov', 'hid', S_['03_pavlov'] + 2.0) - 0.35
T_CAVE = T_DIVE + 0.55                                         # inside: bursts through the curtain
T_LAND = T_CAVE + 0.45
T_GLEAM = word_t('03_pavlov', 'pavlov', S_['03_pavlov'] + 3.9) - 0.1
T_SCRATCH = E_['03_pavlov'] + 0.02
T_PAN = S_['04_log'] - 0.12                                    # pan across the empty cave to Bob + the log
SIGN_READ = (T_PAN + 0.75, T_PAN + 0.75 + 1.45)
T_SIP = word_t('04_log', 'just', S_['04_log'] + 2.5) - 0.2
T_THUMB = word_t('04_log', 'empty', S_['04_log'] + 3.7) - 0.3
T_W5 = S_['05_wall'] - 0.15                                    # ignores Bob, draws, whacks the back wall
T_DRAW = T_W5 + 0.25
T_HITS = [word_t('05_wall', 'whack', S_['05_wall'] + 2.5), word_t('05_wall', 'wall', S_['05_wall'] + 3.2), word_t('05_wall', 'case', S_['05_wall'] + 3.9)]
HUD5 = (T_W5 + 0.3, E_['05_wall'] - 0.05)
T_W6 = S_['06_pebble'] - 0.2
T_SPOT = S_['06_pebble'] + 0.15; T_PICK = word_t('06_pebble', 'damp', S_['06_pebble'] + 1.0) - 0.1
T_RAISE = word_t('06_pebble', 'immediately', S_['06_pebble'] + 1.9) - 0.15
PEB_POP = (max(T_RAISE + 0.35, HUD5[1] + 0.82), E_['06_pebble'] - 0.05)
T_FACEPALM = word_t('06_pebble', 'declare', S_['06_pebble'] + 2.3)
T_OUT = S_['07_loop'] - 0.22                                   # outside again
T_SPRINT = DUR - (Z_START - EW.CAUSE[2] - 0.1) / V_RUN         # the sprint reaches the frame-0 position exactly at the cut
T_LOCK = T_SPRINT - 1.6
Q_T0 = DUR - 3.0
POPUPS = [('hook text', 0.0, TITLE_T1), ('05 HUD', *HUD5), ('pebble popup', *PEB_POP), ('closing question', Q_T0, DUR)]
def shot_of(t):
    if t < T_W2: return 'hook'
    if t < T_WF2: return 'seam'
    if t < T_CAVE: return 'wf2'
    if t < T_PAN: return 'landing'
    if t < T_W5: return 'log'
    if t < T_W6: return 'wall'
    if t < T_OUT: return 'pebble'
    return 'loop'
def in_cave(t): return shot_of(t) in ('landing', 'log', 'wall', 'pebble')

# ======================= the knight =======================
A_ = body.arm
SPRINT = dict(r=A_(0.24, -0.2, 0.3, fingers='fist'), l=body.mirror(A_(0.24, -0.3, -0.18, fingers='fist')), lean=0.32, head=(0.0, -0.25, 0.0),
              face=('determined', {}), osc=[('rhc', 2, 0.14, 3.2), ('lhc', 2, -0.14, 3.2)])
FLOP = dict(**body.both(A_(0.4, 0.3, 0.1, palm=(0, 0, 1), fingers='spread')), lean=-0.3, head=(0.0, -0.4, 0.0), face=('shocked', {}), rf=(0.15, 0.3, 0.25), lf=(-0.15, 0.25, 0.3))
POP = dict(**body.both(A_(0.32, 0.1, 0.2, palm=(0, -1, 0.2), fingers='open')), head=(0.0, -0.1, 0.0), face=('deadpan', dict(eyesR=0.6, eyesL=0.6)))
CLIMB = dict(**body.both(A_(0.22, 0.25, 0.4, palm=(0, -1, 0.3), fingers='grip')), lean=0.35, crouch=0.15, head=(0.0, -0.2, 0.0), face=('determined', {}))
PRESS = dict(r=A_(0.2, 0.25, 0.42, palm=(0, 0, 1), fingers='spread'), l=body.mirror(A_(0.2, 0.15, 0.42, palm=(0, 0, 1), fingers='spread')), lean=0.22, head=(0.25, 0.1, 0.25),
             face=('neutral', dict(eyesR=0.35, eyesL=1.1, browR=0.5, browL=-0.3)), osc=[('rhc', 1, 0.03, 2.0)])
DIVE = dict(**body.both(A_(0.12, 0.55, 0.25, palm=(0, 0, 1), fingers='open')), lean=0.0, head=(0.0, -0.35, 0.0), face=('determined', {}))
HERO = dict(body.GESTURES['kneel'], r=A_(0.25, -0.62, 0.32, palm=(0, -1, 0.2), pole=(1, -0.5, -0.4), fingers='fist'), lean=0.25, head=(0.0, -0.1, 0.0),
            face=('determined', dict(eyesR=0.9, eyesL=0.9)), osc=[])
STANDUP = dict(**body.both(A_(0.25, -0.44, 0.08)), head=(-0.35, -0.05, 0.0), face=('neutral', dict(eyesR=1.2, eyesL=1.2, browR=0.5, browL=0.5)))
LOOKAROUND = dict(STANDUP, head=(0.55, -0.05, 0.0), osc=[('head', 0, 0.45, 0.6)])
WIND = dict(r=A_(0.32, 0.45, -0.05, palm=(-1, 0, 0), pole=(1, -0.3, -0.6), fingers='grip'), l=body.mirror(A_(0.2, -0.2, 0.25, fingers='fist')), twist=0.4, lean=-0.05,
            head=(-0.2, 0.0, 0.0), face=('angry', {}))
SWING = dict(r=A_(0.12, -0.05, 0.62, palm=(-1, 0, 0), pole=(1, -0.5, -0.3), fingers='grip'), l=body.mirror(A_(0.2, -0.2, 0.25, fingers='fist')), twist=-0.35, lean=0.18,
             head=(0.0, 0.05, 0.0), face=('angry', dict(teeth=1.0)))
SPOT = dict(**body.both(A_(0.25, -0.44, 0.08)), head=(0.25, 0.45, 0.0), lean=0.12, face=('neutral', dict(eyesR=1.3, eyesL=1.3, browR=0.8, browL=0.8, open=0.25)))
PICK = dict(body.GESTURES['kneel'], r=A_(0.2, -0.6, 0.38, palm=(0, -1, 0.2), pole=(1, -0.5, -0.4), fingers='pinch'), head=(0.0, 0.4, 0.0), face=('neutral', dict(eyesR=1.2, eyesL=1.2)), osc=[])
RELIC = dict(**body.both(A_(0.08, 0.72, 0.12, palm=(-1, 0.2, 0), pole=(1, -0.2, -0.4), fingers='grip')), lean=-0.14, head=(0.0, -0.4, 0.0), face='laughing',
             osc=[('rhc', 1, 0.015, 2.0), ('lhc', 1, 0.015, 2.0)])
WALK_P = dict(r=A_(0.2, -0.05, 0.25, palm=(0, 1, 0.3), fingers='grip'), l=body.mirror(A_(0.25, -0.44, 0.08)), head=(0.0, 0.1, 0.0), face=('proud', {}))
LOCK = dict(r=A_(0.2, -0.05, 0.25, palm=(0, 1, 0.3), fingers='grip'), l=body.mirror(A_(0.25, -0.44, 0.08, fingers='fist')), lean=0.12, crouch=0.06, head=(0.0, -0.08, 0.0),
            face=('determined', dict(eyesR=1.2, eyesL=1.2)))
KPERF = body.Performer(KS, [(-5.0, SPRINT), (T_BONK, FLOP, dict(blend=0.08)), (T_W2, POP, dict(blend=0.05)), (T_CLIMB[0], CLIMB, dict(blend=0.25)),
                            (T_PRESS[0], PRESS, dict(blend=0.3)), (T_WF2, SPRINT, dict(blend=0.05)), (T_DIVE - 0.12, DIVE, dict(blend=0.15)),
                            (T_CAVE, DIVE, dict(blend=0.05)), (T_LAND - 0.08, HERO, dict(blend=0.12)), (T_PAN + 0.3, STANDUP, dict(blend=0.5)), (T_PAN + 1.2, LOOKAROUND, dict(blend=0.5)),
                            (T_W5, STANDUP, dict(blend=0.05))] +
                           [k for th in T_HITS for k in ((th - 0.32, WIND, dict(blend=0.16)), (th - 0.06, SWING, dict(blend=0.08)))] +
                           [(T_W6, STANDUP, dict(blend=0.05)), (T_SPOT, SPOT, dict(blend=0.3)), (T_PICK - 0.35, PICK, dict(blend=0.35)), (T_RAISE, RELIC, dict(blend=0.35)),
                            (T_OUT, WALK_P, dict(blend=0.05)), (T_LOCK, LOCK, dict(blend=0.3))], seed=51)
# ---- where he is
CX0 = 0.0                                                      # the causeway line (x)
POND_FLOP = np.array([-1.25, EW.WY - 0.55, Z_BONK - 1.2])      # where he lands in the pond (pelvis)
LEDGE_PT = np.array([-1.55, EW.LY, EW.Z1 - 0.4])
K_CAVE = np.array([-0.75, 0.0, 1.6]); K_WALL = np.array([-0.65, 0.0, WC.CZ1 - 0.95])
K_PEB = WC.PEBBLE_P * np.array([1, 0, 1]) + np.array([0.08, 0.0, -0.42])
OUT_FROM = np.array([-1.75, 0.0, 0.45]); OUT_TO = np.array([CX0, 0.0, EW.CAUSE[2] + 0.1])
def loco(t):
    """(base, yaw, walk phase or None, walk weight, extra dict)"""
    st = shot_of(t)
    if st == 'hook':
        if t < T_BONK: z = Z_START + V_RUN * t; return np.array([CX0, EW.LY, z]), 0.0, z * PI / (2 * 0.5), 1.0, {}
        return np.array([CX0, EW.LY, Z_BONK]), 0.0, None, 0.0, dict(flop=True)
    if st == 'seam':
        if t < T_UP[1]:
            u = sm(seg01(t, *T_UP)); p = POND_FLOP * np.array([1, 0, 1]) + np.array([0, EW.WY - 0.95 + 0.55 * u, 0]); return p, PI * 0.0 + 0.35, None, 0.0, {}
        if t < T_CLIMB[1]:
            u = sm(seg01(t, *T_CLIMB)); a = POND_FLOP * np.array([1, 0, 1]) + np.array([0, EW.WY - 0.4, 0]); p = a + (LEDGE_PT - a) * u; p[1] = lerp(a[1], LEDGE_PT[1], min(1, u * 1.6))
            return p, 0.2, None, 0.0, {}
        u = seg01(t, *T_PRESS); p = LEDGE_PT + np.array([-0.9 * u, 0, 0.1 * sm(seg01(t, T_PRESS[0], T_PRESS[0] + 0.3))])
        return p, -PI / 2 + 0.35, (u * 0.9) * PI / (2 * 0.22), min(1.0, seg01(t, T_PRESS[0] + 0.3, T_PRESS[0] + 0.6) * 3) * 0.5, {}
    if st == 'wf2':
        a = np.array([EW.X2, 0.0, EW.Z2 - 4.6]); b = np.array([EW.X2, 0.0, EW.Z2 - 1.5])
        if t < T_DIVE:
            u = seg01(t, T_WF2 - 0.1, T_DIVE); p = a + (b - a) * u; return p, 0.0, float(np.linalg.norm(b - a)) * u * PI / (2 * 0.5), 1.0, {}
        u = seg01(t, T_DIVE, T_CAVE + 0.05); p = b + np.array([0, 0.55 * math.sin(PI * min(1, u * 1.3)) + 0.2, 2.2 * u]); return p, 0.0, None, 0.0, dict(dive=u)
    if st == 'landing':
        if t < T_LAND:
            u = seg01(t, T_CAVE, T_LAND); a = np.array([K_CAVE[0], 0.9, WC.CZ0 - 0.3]); p = a + (K_CAVE - a) * u; p[1] = 0.9 * (1 - u) + 0.35 * math.sin(PI * u)
            return p, 0.0, None, 0.0, dict(dive=1.0 - u)
        return K_CAVE, 0.0, None, 0.0, {}
    if st == 'log': return K_CAVE, angl(0.0, -0.5, sm(seg01(t, T_PAN + 1.2, T_PAN + 1.8))), None, 0.0, {}
    if st == 'wall':
        u = seg01(t, T_W5 + 0.1, T_HITS[0] - 0.45); p = K_CAVE + (K_WALL - K_CAVE) * sm(u)
        return p, 0.0, float(np.linalg.norm(K_WALL - K_CAVE)) * u * PI / (2 * 0.3) if u < 1 else None, 1.0 if 0 < u < 1 else 0.0, {}
    if st == 'pebble':
        u = seg01(t, T_SPOT + 0.25, T_PICK - 0.4); a = K_WALL; p = a + (K_PEB - a) * sm(u); yaw = angl(PI * 0.0, ang_to(a, K_PEB), sm(seg01(t, T_SPOT, T_SPOT + 0.3)))
        yaw = angl(yaw, PI, sm(seg01(t, T_PICK + 0.3, T_RAISE + 0.2)))            # turns to the camera with the relic
        return p, yaw, float(np.linalg.norm(K_PEB - a)) * u * PI / (2 * 0.3) if 0 < u < 1 else None, 1.0 if 0 < u < 1 else 0.0, {}
    # loop: walks in from the left bank, stops at the causeway head, locks on, sprints
    if t < T_LOCK - 0.4:
        u = seg01(t, T_OUT - 0.2, T_LOCK - 0.4); p = OUT_FROM + (OUT_TO - OUT_FROM) * u
        return p, ang_to(OUT_FROM, OUT_TO), float(np.linalg.norm(OUT_TO - OUT_FROM)) * u * PI / (2 * 0.28), 1.0, {}
    # 19 Dec 2026 (v2, Gemini fix): no sprint on screen - he holds the locked-on stare in the close-up until the loop cut
    return OUT_TO, angl(ang_to(OUT_FROM, OUT_TO), 0.0, sm(seg01(t, T_LOCK - 0.4, T_LOCK + 0.1))), None, 0.0, {}
def kstate(t):
    base, yaw, ph, ww, ex = loco(t)
    stride = 0.5 if shot_of(t) in ('hook', 'wf2') or (shot_of(t) == 'loop' and t >= T_SPRINT) else 0.3
    P = KPERF.at(t, walk=ph, stride=stride, walk_w=ww) if ph is not None else KPERF.at(t)
    P['base'] = tuple(base); P['yaw'] = yaw; P['cape_t'] = t; P['_ex'] = ex
    if shot_of(t) == 'seam' and t >= T_PRESS[0]:                                  # palms flat on the cliff
        for k, s_ in (('r', 0.0), ('l', 0.22)):
            set_hand(KS, P, k, np.array([base[0] - 0.12 - s_, 1.25 + 0.1 * (k == 'r'), EW.Z1 - 0.08]), sm(seg01(t, T_PRESS[0], T_PRESS[0] + 0.3)), 'spread')
    if shot_of(t) == 'pebble' and T_PICK - 0.2 <= t < T_RAISE:
        w = sm(seg01(t, T_PICK - 0.2, T_PICK)) * (1 - sm(seg01(t, T_PICK + 0.25, T_RAISE)))
        set_hand(KS, P, 'r', WC.PEBBLE_P + np.array([0, 0.03, 0]), w, 'pinch')
    return P
def body_xform(Q, P, t, ex):
    """the BONK flop (rotates back + falls into the pond) and the dive (body horizontal)"""
    st = shot_of(t)
    if ex.get('flop'):
        u = seg01(t, T_BONK, T_SPLASH); piv = np.asarray(P['_pel'], float); ang = -1.75 * sm(u)
        off = np.array([-1.25 * u, 0.5 * math.sin(PI * u) - 1.15 * u * u, -1.1 * u])
        if t >= T_SPLASH: off[1] = -1.15 - 0.25 * sm(seg01(t, T_SPLASH, T_SPLASH + 0.5)); ang = -1.75
        Rr = hd.Ry(-0.4) @ hd.Rx(ang) @ hd.Ry(0.4); xform(Q, lambda p: tuple(piv + Rr @ (np.asarray(p, float) - piv) + off)); return piv + off
    if 'dive' in ex:
        d = ex['dive']; piv = np.asarray(P['_pel'], float); ang = (PI / 2 - 0.15) * (1 - (1 - min(1.0, d * 2)) ** 2) if st == 'wf2' else (PI / 2 - 0.15) * min(1.0, d * 1.5)
        Rr = hd.Ry(P['yaw']) @ hd.Rx(ang) @ hd.Ry(-P['yaw']); xform(Q, lambda p: tuple(piv + Rr @ (np.asarray(p, float) - piv)))
    return None
def knight_faces(t):
    P = kstate(t); st = shot_of(t); X = {}
    sword = None
    if st == 'wall' and t >= T_DRAW: sword = nz(P['_rdir'] * 0.7 + np.array([0, 0.6, 0]) + hd.Ry(P['yaw']) @ np.array([0, 0, 0.3])) if '_rdir' in P else None
    Q = knight_q(P, sword=None)
    if st == 'wall' and t >= T_DRAW:
        g = grip_pt(P, 'r', 0.05, 0.0); d = nz(P['_rdir'] * 0.25 + P['_rpalm'] * -0.0 + np.cross(P['_rdir'], P['_rpalm']) * 0.95)
        sw = hd.sword(tuple(g), tuple(d), P['_rpalm'], length=0.85)
        for f in sw: f['mat'] = 'metal'
        Q += sw; X['tip'] = g + d * 0.85
    X['rag'] = body_xform(Q, P, t, P['_ex'])
    wet = 0.0
    if st == 'seam': wet = 1.0
    if st in ('hook',) and t > T_SPLASH: wet = 1.0
    if st in ('wf2', 'landing'): wet = 0.6
    if wet > 0 and not P['_ex'].get('flop') and 'dive' not in P['_ex']: Q += drips(P, t, wet)
    if st == 'landing' and t >= T_GLEAM: Q += eye_gleam(P, t, win(t, T_GLEAM, T_PAN + 0.2, 0.12))
    if st == 'loop' and T_LOCK <= t: Q += eye_gleam(P, t, 0.7 * win(t, T_LOCK + 0.2, DUR + 1.0, 0.12))       # v2: glows to the loop cut
    if st in ('pebble', 'loop'):                                                    # the pebble in his right hand
        if st == 'loop' or t >= T_PICK + 0.05:
            if st == 'pebble' and t >= T_RAISE: g = (grip_pt(P, 'r', 0.04, 0.02) + grip_pt(P, 'l', 0.04, 0.02)) / 2 + np.array([0, 0.06, 0])
            else: g = grip_pt(P, 'r', 0.035, 0.025)
            Q += damp_pebble(g, 0.045); X['pebble'] = g
    return Q, P, X

# ======================= Goblin Bob =======================
kg = LT.BOB['h'] / 1.78; BOB_CROUCH = 0.93 * kg - 0.49
SEAT = dict(crouch=BOB_CROUCH, rf=(0.08, 0.13, 0.3), lf=(-0.08, 0.12, 0.28), rkpole=(0.1, 0.5, 1.0), lkpole=(-0.1, 0.5, 1.0), lean=-0.05)
B_SIT = dict(SEAT, r=A_(0.16, -0.2, 0.22, palm=(-1, 0, 0), fingers='grip'), l=body.mirror(A_(0.2, -0.3, 0.12, fingers='relaxed')), head=(0.0, 0.0, 0.0),
             face=('deadpan', dict(eyesR=0.45, eyesL=0.45)))
B_SIGH = dict(B_SIT, head=(0.0, 0.25, 0.0), lean=0.1, face=('deadpan', dict(eyesR=0.2, eyesL=0.2, smR=-0.4, smL=-0.4)))
B_SIPP = dict(B_SIT, r=A_(0.06, 0.3, 0.14, palm=(-1, 0, 0), fingers='grip'), head=(0.0, -0.25, 0.0), face=('neutral', dict(eyesR=0.0, eyesL=0.0)))
B_THUMB = dict(B_SIT, l=body.mirror(A_(0.35, 0.05, -0.05, palm=(0, 0, -1), pole=(1, -0.3, 0.3), fingers='point')), head=(0.35, 0.0, 0.0), face=('deadpan', dict(eyesR=0.4, eyesL=0.4)))
B_FP = dict(SEAT, r=A_(0.16, -0.2, 0.22, palm=(-1, 0, 0), fingers='grip'), l=body.mirror(A_(0.03, 0.22, 0.18, palm=(0, 0.2, -1), pole=(1, -1, 0.1), fingers='open', wrist=(-0.6, 0.0))),
            lean=0.1, head=(0.0, 0.32, 0.06), face=('deadpan', dict(eyesR=0.0, eyesL=0.0, smR=-0.4, smL=-0.4)))
BPERF = body.Performer(LT.BOB, [(-5.0, B_SIT), (T_PAN + 1.6, B_SIGH, dict(blend=0.4)), (T_SIP, B_SIPP, dict(blend=0.4)), (T_SIP + 0.9, B_SIT, dict(blend=0.35)),
                                (T_THUMB, B_THUMB, dict(blend=0.35)), (T_THUMB + 1.2, B_SIT, dict(blend=0.4)), (T_FACEPALM, B_FP, dict(blend=0.4))], seed=52)
BOB_BASE = WC.CHAIR_C + np.array([0, 0.0, 0.0]); BOB_YAW = WC.CHAIR_YAW
def bob_faces(t):
    P = BPERF.at(t); P['base'] = tuple(BOB_BASE); P['yaw'] = BOB_YAW
    Q = goblin_q(LT.BOB, P, hat=HAT_Y); R = hd.Ry(BOB_YAW); g = grip_pt(P, 'r', 0.04, 0.0)
    Q += mug(g + R @ np.array([0.0, -0.06, 0.04]), R @ hd.Ry(-PI / 2), 0.45, steam_t=t)
    Q += camp_chair(WC.CHAIR_C - R @ np.array([0, 0, 0.05]), BOB_YAW)
    return Q, P

# ======================= camera =======================
SH_HOOK = shot((0.95, 1.72, 0.45), (-0.12, 1.15, EW.Z1 - 0.4), 56, 0.0, 0.0)                     # chase cam: the run reads bottom -> top
SH_OUT = shot((1.9, 1.4, -0.6), (-0.5, 1.15, 2.6), 56, 0.006, 0.015)                             # 07a: walks in with the pebble, WF1 behind
SH_LOCK = shot((0.22, 1.66, 2.15), (0.0, 1.6, 1.1), 52, 0.0, 0.0)                               # 07b: his face, eyes lock on
SH_SEAM = shot((-3.55, 1.45, 4.35), (-1.55, 1.05, 5.65), 56, 0.008, 0.015)
SH_WF2 = shot((EW.X2 + 2.3, 1.05, EW.Z2 - 5.6), (EW.X2 - 0.2, 2.6, EW.Z2 - 0.5), 62, 0.006, 0.015)
SH_LAND = shot((-1.5, 0.78, 3.5), (-0.65, 0.95, 0.6), 58, 0.008, 0.0)
SH_LOG0 = shot((-1.6, 1.42, 0.45), (-0.7, 1.05, 1.7), 58, 0.0, 0.0)
SH_LOG1 = shot((0.25, 1.42, 1.25), (1.55, 1.12, 4.45), 52, 0.006, 0.01)
SH_WALL = shot((-2.2, 1.5, 3.85), (0.1, 1.3, 5.6), 58, 0.006, 0.015)
SH_PEB = shot((-0.95, 1.12, 1.55), (-0.15, 1.5, 3.95), 58, 0.006, 0.015)
CAM = CamPath([(0, 0, SH_HOOK), (T_W2, T_W2 + 0.001, SH_SEAM), (T_WF2, T_WF2 + 0.001, SH_WF2), (T_CAVE, T_CAVE + 0.001, SH_LAND), (T_PAN, T_PAN + 0.001, SH_LOG0),
               (T_PAN + 0.15, T_PAN + 0.85, SH_LOG1), (T_W5, T_W5 + 0.001, SH_WALL), (T_W6, T_W6 + 0.001, SH_PEB), (T_OUT, T_OUT + 0.001, SH_OUT),
               (T_LOCK, T_LOCK + 0.001, SH_LOCK)])          # v2: the close-up holds to the loop cut (no wide shot at the end)
def cam_at(t):
    sh = CAM(t)
    if shot_of(t) == 'hook':
        sh = dict(cam=SH_HOOK['cam'], tgt=SH_HOOK['tgt'], fov=SH_HOOK['fov'])
    for t0, amp in [(T_BONK, 0.08), (T_LAND, 0.06)] + [(th, 0.035) for th in T_HITS]:
        if t0 <= t < t0 + 0.35:
            k = 1 - seg01(t, t0, t0 + 0.35); c = np.array(sh['cam']) + np.array([amp * math.sin(t * 83), amp * math.cos(t * 71), 0]) * k; sh = dict(sh, cam=tuple(c))
    return sh

# ======================= render =======================
RND = Renderer(W, H, fog=EW.FOG); RND_C = Renderer(W, H, fog=WC.FOG)
def render3d(t, cam=None):
    sh = cam or cam_at(t); st = shot_of(t); KQ, KP, KX = knight_faces(t); X = dict(KX); BP = None
    if not in_cave(t):
        layers = [EW.static(), EW.dynamic(t, wf1=st in ('hook', 'seam', 'loop'), wf2=st == 'wf2'), KQ]; L = EW.lights(t)
        if st == 'hook':
            layers.append(bonk_stars(t, T_BONK + 0.02, np.array([CX0, 1.95, Z_BONK - 0.25]), life=0.6))
            layers.append(FX.sparks(t, T_BONK, np.array([CX0, 1.7, Z_BONK + 0.1]), life=0.35, n=10, r=0.35, seed=4, hot=(255, 255, 230), cool=(200, 240, 255)))
            layers.append(splash(t, T_SPLASH, np.array([POND_FLOP[0], EW.WY + 0.02, POND_FLOP[2]]), life=1.0, n=30))
            layers.append(splash(t, T_BONK, np.array([CX0, 1.4, EW.CURTAIN1_Z - 0.05]), life=0.5, n=14, up=1.0, spread=1.2, seed=3))
        if st == 'seam': layers.append(splash(t, T_W2, np.array([POND_FLOP[0], EW.WY + 0.02, POND_FLOP[2]]), life=0.7, n=16, up=2.0, seed=5))
        if st == 'wf2': layers.append(splash(t, T_DIVE + 0.3, np.array([EW.X2, 1.0, EW.Z2 - 0.2]), life=0.5, n=18, up=1.5, seed=6))
        fr = Frame3D(RND, sh, layers, L, fog=EW.FOG_RANGE, ambient=EW.AMBIENT)
    else:
        BQ, BP = bob_faces(t)
        layers = [WC.static(), WC.dynamic(t), KQ, BQ]; L = WC.lights(t) + [((sh['cam'][0], sh['cam'][1] + 0.6, sh['cam'][2]), (150, 200, 190), 0.5)]
        if st != 'pebble' or t < T_PICK + 0.05: layers.append(damp_pebble(WC.PEBBLE_P, 0.045))
        if st == 'landing':
            layers.append(splash(t, T_CAVE, np.array([K_CAVE[0], 1.0, WC.CZ0 + 0.1]), life=0.6, n=18, up=1.2, spread=1.5, seed=7))
            layers.append(FX.dust(t, T_LAND, K_CAVE + np.array([0, 0.05, 0]), life=0.7, n=14, r0=0.2, r1=1.1, size=0.08, col0=(70, 90, 80), col1=(120, 140, 130), seed=8))
            if t >= T_LAND: layers.append(FX.shock_ring(t, T_LAND, K_CAVE, life=0.5, r0=0.2, r1=1.6, col=(150, 240, 230)))
        if st == 'wall':
            for k, th in enumerate(T_HITS):
                if th <= t < th + 0.45: layers.append(FX.sparks(t, th, np.array([KP['base'][0] + 0.15, 1.35, WC.CZ1 - 0.15]), life=0.45, n=14, r=0.45, seed=10 + k))
        if st == 'pebble' and t >= T_RAISE + 0.35 and KX.get('pebble') is not None:   # a tiny relic glint ABOVE the raised hands (no column over his face)
            pp = np.asarray(KX['pebble'], float); layers.append(FX.sparks(t, T_RAISE + 0.35 + 0.3 * int((t - T_RAISE - 0.35) / 0.3), pp + np.array([0, 0.12, 0]), life=0.45, n=8, r=0.25, seed=int(t * 3),
                                                                         hot=(255, 250, 200), cool=(255, 210, 90), gravity=-0.4))
        fr = Frame3D(RND_C, sh, layers, L, fog=WC.FOG_RANGE, ambient=WC.AMBIENT)
    fr.KP, fr.BP, fr.X, fr.st = KP, BP, X, st
    return fr
LOG_TEX = log_texture()
def DECALS_(fr, t):
    D_ = []
    if fr.st in ('log', 'wall', 'pebble', 'landing'): D_.append((WC.sign_corners(), LOG_TEX, dict(light=False, front=None)))
    return D_

# ======================= 2D =======================
TITLE_T = BigText([[('EVERY GAMER.', (255, 226, 70))], [('EVERY WATERFALL.', (255, 255, 255))]], 0.0, TITLE_T1, 0.14, sc=9, pop=False, gap=16)   # white: turquoise vanished on the falls
QUESTION = ChoiceStack('YOU SEE A WATERFALL:', ['CHECK BEHIND IT', 'WALK PAST (IMPOSSIBLE)'], Q_T0, 1e9, y0=0.10, y1=0.25, sc_opt=5)   # v2: 3 stacked rows, 1.67x font
SUBS = voice_subs(SLUG, VOICE, hil=('solid', 'rock', 'still', 'waterfall', 'brain', 'falling', 'nineteen', 'ninety-seven', 'chest', 'pavlov\'s', 'is', 'goblin', 'logbook',
                                    'forty-six', 'whack', 'illusory', 'pebble', 'worth', 'autopilot', 'sprint'),
                  line_y={'01_hook': 0.76, '02_question': 0.78, '03_pavlov': 0.78, '04_log': 0.78, '05_wall': 0.78, '06_pebble': 0.78, '07_loop': 0.76})
def hud5(cv, t):
    if not (HUD5[0] <= t < HUD5[1]): return
    a = sm(seg01(t, HUD5[0], HUD5[0] + 0.12))
    if a < 0.05: return
    x0, y0 = int(CW * 0.05), int(CH * 0.065); w, h = 284, 84
    ps1_panel(cv.d, x0, y0, x0 + w, y0 + h)
    hits = sum(1 for th in T_HITS if t >= th + 0.03); shown = [0, 1, 2, 4][hits]
    cv.ot('WATERFALLS CHECKED: 47', x0 + 12, y0 + 10, (120, 240, 245), 2, o=1)
    cv.ot('LOOT FOUND: 0', x0 + 12, y0 + 34, (255, 110, 90), 2, o=1)
    flash_ = hits > 0 and t < T_HITS[hits - 1] + 0.3
    cv.ot(f'WALL HITS: {shown}', x0 + 12, y0 + 58, (255, 226, 70) if flash_ else WHT, 2, o=1)
    cv.used = True; cv.boxes.append(('05 HUD', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
def pebble_pop(cv, t, fr):
    if not (PEB_POP[0] <= t < PEB_POP[1]) or fr.X.get('pebble') is None: return
    pr = fr.proj(np.asarray(fr.X['pebble'], float) + np.array([0, 0.22, 0]))
    if pr is None: return
    rows = [('FOUND: 1 DAMP PEBBLE', (255, 236, 150), 2), ('(0 GOLD)', (200, 200, 210), 2)]
    w = max(font.width(s, sc) for s, _, sc in rows) + 24; h = 2 * 14 + 6 + 20
    cx = int(pr[0] * CW / W); y1 = int(pr[1] * CH / H) - 6; x0 = int(min(CW * 0.95 - w, max(CW * 0.05, cx - w / 2))); y0 = max(int(CH * 0.07), y1 - h)
    ps1_panel(cv.d, x0, y0, x0 + w, y0 + h); y = y0 + 10
    for s, col, sc in rows: cv.ot(s, x0 + (w - font.width(s, sc)) // 2, y, col, sc, o=1); y += 7 * sc + 6
    for k in range(6):                                                                 # sparkle ticks round the popup
        a = t * 4 + k; sx = int(x0 + w / 2 + (w / 2 + 6) * math.cos(a)); sy = int(y0 + h / 2 + (h / 2 + 4) * math.sin(a))
        cv.d.rectangle([sx - 1, sy - 3, sx + 1, sy + 3], fill=(255, 240, 160, 255)); cv.d.rectangle([sx - 3, sy - 1, sx + 3, sy + 1], fill=(255, 240, 160, 255))
    cv.used = True; cv.boxes.append(('pebble popup', (x0 / CW, y0 / CH, (x0 + w) / CW, (y0 + h) / CH)))
def ui(t, fr):
    cv = Canvas(); hud5(cv, t); pebble_pop(cv, t, fr); return cv
def flash(arr, t):
    for t0, dur, col, k in ((T_BONK, 0.08, (255, 255, 255), 0.55), (T_CAVE, 0.12, (200, 255, 250), 0.7), (T_LAND, 0.06, (255, 255, 255), 0.3), (T_W2, 0.06, (255, 255, 255), 0.25),
                            (T_SCRATCH, 0.06, (255, 255, 255), 0.25)):
        if t0 <= t < t0 + dur: arr = FX.flash(arr, t, t0, dur, col, k)
    if T_BONK <= t < T_BONK + 0.25: arr = FX.zoom_punch(arr, t, T_BONK, 0.25, 0.06, cx=0.45, cy=0.42)
    if shot_of(t) == 'loop' and T_LOCK <= t: arr = FX.speed_lines(arr, t, 0.6 * seg01(t, T_LOCK, T_SPRINT) + 0.4 * (t >= T_SPRINT), cx=0.42, cy=0.42, col=(255, 255, 255))
    if t < 0.4: arr = FX.speed_lines(arr, t, 1.0 - seg01(t, 0.2, 0.4), cx=0.42, cy=0.42, col=(255, 255, 255))
    if shot_of(t) == 'wf2' and t >= T_DIVE - 0.2: arr = FX.speed_lines(arr, t, 0.7, cx=0.5, cy=0.4, col=(220, 255, 255))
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
    """spoiler-free: the knight mid-sprint at the sparkling turquoise falls (no rock, no cave, no pebble)"""
    cam = shot((1.05, 2.15, 2.75), (-0.1, 1.35, 5.4), 54)                                    # high behind-right: he charges the falls
    return make_thumb(sys.modules[__name__], 0.28, [[('EVERY.', (255, 226, 70))], [('SINGLE.', (255, 226, 70))], [('WATERFALL.', (255, 255, 255))]], out, sc=10, y=0.21, cam=cam)
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); boxes = list(cv.boxes)
    if QUESTION.on(t): boxes.append(('question', QUESTION.box))
    if TITLE_T.on(t): boxes.append(('hook text', TITLE_T.box))
    boxes.append(('subtitle', sub_box(SUBS, t)))
    for c, tex, kw in DECALS_(fr, t):
        pr = [fr.proj(p) for p in c]
        if all(p is not None for p in pr):
            xs = [p[0] / W for p in pr]; ys = [p[1] / H for p in pr]; boxes.append(('3D log sign', (max(0, min(xs)), max(0, min(ys)), min(1, max(xs)), min(1, max(ys)))))
    hc = head_c(fr.KP) if fr.X.get('rag') is None else np.asarray(fr.X['rag'], float) + np.array([0, 0.5, 0])
    heads = [('knight', hc, 0.2)]
    if fr.BP is not None: heads.append(('bob', head_c(fr.BP), 0.15))
    near = [('knight', knight_q(dict(fr.KP)))]
    if fr.BP is not None: near.append(('bob', goblin_q(LT.BOB, dict(fr.BP))))
    return fr, dict(boxes=boxes, heads=heads, near=near, near_min=0.4)
def JUMP_ACTORS():
    def kn(t): P = kstate(t); knight_q(P); return P
    return {'knight': kn}
JUMP_ALLOW = [(T_W2 - 0.1, T_W2 + 0.1), (T_WF2 - 0.1, T_WF2 + 0.1), (T_CAVE - 0.1, T_CAVE + 0.1), (T_PAN - 0.1, T_PAN + 0.1), (T_W5 - 0.1, T_W5 + 0.1),
              (T_W6 - 0.1, T_W6 + 0.1), (T_OUT - 0.1, T_OUT + 0.1), (0.0, T_SPLASH + 0.1), (T_DIVE - 0.2, T_LAND + 0.2), (T_SPRINT - 0.1, DUR)] + [(th - 0.35, th + 0.1) for th in T_HITS]

# ======================= audio =======================
def build_sting(path):
    """0.0 s: running splashy footsteps + a hard retro 'go' blip (the BONK itself is at 0.55 s in the bed)"""
    m = Mix(0.3, (), seed=11)
    m.tone(0.0, 88, 0.1, 0.1, 'sq', duty=0.25, dec=30); m.thud(0.0, 120, 0.4, 0.12, 901); m.nb(0.0, 0.08, 800, 5000, 0.12, 902, shape=1)
    tt = np.arange(m.n) / SR; env = np.where(tt < 0.03, 1.0, np.exp(-(tt - 0.03) * 36))
    for k in ('bed', 'mus', 'fx', 'ui'): setattr(m, k, getattr(m, k) * env)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.05)
def water_rush(n, rng, m, lo=180, hi=1400, level=0.02):
    """waterfall rush: Gaussian noise -> smooth 4th-order band-pass (lowpass_long) -> slow swell (no raw white noise)"""
    x = m.lowpass_long(rng.normal(0, 1, n), lo, hi); env = 0.85 + 0.15 * np.sin(2 * np.pi * 0.23 * m.t) * np.sin(2 * np.pi * 0.11 * m.t + 1)
    return x / (np.std(x) + 1e-9) * level * env
def build_audio(path):
    m = Mix(DUR, (), seed=7); rng = np.random.default_rng(5); n = m.n
    cave = np.array([in_cave(i / 100.0) for i in range(int(DUR * 100) + 2)])
    def gate(x, inside):
        g = np.repeat(cave if inside else ~cave, SR // 100)[:n].astype(float); k = int(0.04 * SR); g = np.convolve(g, np.ones(k) / k, 'same'); return x * g
    m.bed += gate(water_rush(n, rng, m, 180, 1400, 0.022), False)                                  # outside: the falls
    m.bed += gate(water_rush(n, rng, m, 120, 600, 0.010), True)                                    # inside: the muffled falls
    for k in range(int(DUR * 1.2)):                                                                # cave drips: clean filtered sine drops
        t0 = rng.uniform(0, DUR)
        if in_cave(t0):
            s_ = m.T(0.12); f = rng.uniform(900, 1500); m.put('bed', np.sin(2 * np.pi * f * s_ * (1 + 0.6 * s_)) * np.exp(-s_ * 45), t0, 0.012)
    for k in range(int(DUR * 0.6)):                                                                # birds outside (soft chirps)
        t0 = rng.uniform(0, DUR)
        if not in_cave(t0): m.tone(t0, int(rng.choice([91, 93, 96])), 0.07, 0.006, 'tri', dec=25, glide=0.15, buf='bed')
    # 01: running splashes, BONK, flop, splash
    for k in range(4): m.thud(0.02 + k * 0.13, 150, 0.06, 0.06, 20 + k); m.nb(0.02 + k * 0.13, 0.06, 1200, 5000, 0.015, 30 + k, shape=1)
    m.put('fx', sfx.impact(0.5, 180, 90, 31), T_BONK, 0.3); m.tone(T_BONK, 62, 0.25, 0.08, 'sq', duty=0.5, dec=10, glide=-0.3); m.tone(T_BONK + 0.01, 74, 0.2, 0.05, 'tri', dec=8, glide=-0.25)   # cartoon BONK
    for k, mi in enumerate((88, 91, 95)): m.tone(T_BONK + 0.12 + k * 0.08, mi, 0.12, 0.012, 'sq', duty=0.25, dec=14, buf='fx')     # dizzy tweets
    m.whoosh(T_BONK + 0.1, 0.4, 0.04, 32, 300, 2000)
    def splash_snd(t0, v=1.0, seed=0):
        s_ = m.T(0.7); x = m.bp(m.noise(0.7, seed), 400, 4500) * np.exp(-s_ * 6) * (1 - np.exp(-s_ * 120)); m.put('fx', x, t0, 0.12 * v)
        m.thud(t0, 70, 0.15 * v, 0.3, seed + 1)
        for k in range(5): m.tone(t0 + 0.05 + k * 0.05, 84 - k * 3, 0.06, 0.012 * v, 'tri', dec=30, buf='fx')                     # retro splash blips
    splash_snd(T_SPLASH, 1.2, 40)
    # 02: pops up, wet footsteps, curious synth pluck
    splash_snd(T_W2, 0.6, 50)
    for k in range(5): m.thud(T_CLIMB[0] + 0.15 * k, 130, 0.05, 0.08, 60 + k); m.nb(T_CLIMB[0] + 0.15 * k, 0.05, 1500, 5000, 0.012, 65 + k, shape=1)
    for k, mi in enumerate((76, 79, 83)): m.tone(T_PRESS[0] + k * 0.45, mi, 0.25, 0.022, 'tri', dec=6, buf='mus')
    # 03: run, dive, 1997 secret jingle -> record scratch
    for k in range(6): m.thud(T_WF2 + 0.05 + k * 0.16, 140, 0.05, 0.06, 70 + k)
    m.whoosh(T_DIVE, 0.5, 0.07, 76, 400, 3500); splash_snd(T_CAVE - 0.05, 0.7, 77); m.thud(T_LAND, 55, 0.35, 0.4, 78)
    for k, mi in enumerate((67, 71, 74, 79, 78, 74, 79, 83)): m.tone(T_CAVE + 0.1 + k * 0.11, mi, 0.18 if k < 7 else 0.7, 0.03, 'sq', duty=0.5, dec=5, buf='mus')
    m.cut('mus', T_SCRATCH); m.put('ui', sfx.scratch(0.32, 79), T_SCRATCH - 0.02, 0.14)
    # 04: coffee slurp, sigh, thumb
    s_ = m.T(0.45); m.put('fx', m.bp(m.noise(0.45, 80), 400, 3000) * (0.5 + 0.5 * np.sin(2 * np.pi * 9 * s_)) * np.exp(-s_ * 4), T_SIP + 0.25, 0.05)
    s_ = m.T(0.8); m.put('fx', m.bp(m.noise(0.8, 81), 200, 1200) * np.sin(PI * s_ / 0.8) ** 2, T_PAN + 1.6, 0.035)              # Bob's sigh (breath)
    # 05: sword draw + three clangs with sparks
    m.put('fx', sfx.slash(0.28, 82), T_DRAW, 0.05); m.clink(T_DRAW + 0.1, 0.03, 83, 3200)
    for k, th in enumerate(T_HITS): m.clank(th, 0.2, 84 + k, 1.0 + 0.08 * k); m.thud(th, 110, 0.12, 0.15, 90 + k); m.put('fx', sfx.sparkle(0.3, 4, 95 + k), th, 0.02)
    # 06: kazoo / flute fanfare + Bob's exasperated sigh
    for k, (mi, d) in enumerate(((67, 0.14), (67, 0.14), (72, 0.14), (76, 0.5))):
        tt = T_RAISE + 0.1 + k * 0.16; f = 440 * 2 ** ((mi - 69) / 12); s_ = m.T(d); ph = np.cumsum(f * (1 + 0.01 * np.sin(2 * np.pi * 6 * s_))) / SR % 1
        x = np.sign(np.sin(2 * np.pi * ph)) * 0.5 + (2 * ph - 1) * 0.5; x = m.bp(x, 300, 3500); m.put('mus', x * np.minimum(1, s_ / 0.01) * np.exp(-s_ * 2), tt, 0.03)
    s_ = m.T(0.9); m.put('fx', m.bp(m.noise(0.9, 96), 200, 1100) * np.sin(PI * s_ / 0.9) ** 2, T_FACEPALM + 0.1, 0.04)
    m.thud(T_FACEPALM + 0.25, 300, 0.03, 0.05, 97)
    # 07: footsteps accelerating + cursor blip
    for k in range(6): m.thud(T_OUT + 0.1 + 0.33 * k, 120, 0.05, 0.08, 100 + k)
    m.tone(T_LOCK + 0.2, 81, 0.5, 0.02, 'sq', duty=0.5, dec=1.5, glide=0.5, buf='ui')                                            # lock-on rising beep
    tt = T_SPRINT
    while tt < DUR: m.thud(tt, 150, 0.06, 0.06, int(tt * 100)); tt += 0.13
    m.menu_tick(Q_T0 + 0.1, 0.05)
    # light adventure groove outside / dim pad inside
    BPM = 120; bt = 60 / BPM; line = [62, 66, 69, 66, 64, 67, 71, 67]; k = 0; tt = 1.0
    while tt < DUR:
        if not in_cave(tt) and shot_of(tt) != 'wf2': m.tone(tt, line[k % 8], bt * 0.3, 0.014, 'sq', duty=0.3, dec=10, buf='mus')
        k += 1; tt += bt / 2
    m.pad(T_PAN, T_OUT, [50, 57, 60], 0.01)
    return m.save(path, mus_duck_db=0.0, bed_duck_db=0.0, fade_out=0.02)

if __name__ == '__main__':
    run(sys.modules[__name__], 'wfc', SLUG)
