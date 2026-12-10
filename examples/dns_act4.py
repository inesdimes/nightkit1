"""DUNGEON NIGHT SHIFT - ACT 4: NEW GAME (16:9, ~54 s). Sets: scenes/backstage_breakroom -> scenes/obsidian_lava_bridge.
alarm: red emergency lights + klaxon, green LOADING SAVE FILE... across the top; Bob blows his whistle; Steve snaps his arm back on, the
crew dive into the walls, the boss limps to the wall. 11_rush_back (bridge): the boss bursts through the staff wall, grabs his sword out of
the floor, straightens his back at the last second and strikes the phase-3 pose; the boss theme booms back, the HUD returns.
new_game: the knight unfreezes and lands, stands still 2 s; pause menu: CONTINUE is skipped -> NEW GAME -> OVERWRITE SAVE? > YES.
12_new_game_twist: the music cuts, the knight vanishes, the bridge lights click off one by one. 13_outro: one dim light on Goblin Bob,
shoulders drop, he crosses out RESET EVERYTHING on his clipboard. logo: black, INSERT DISC 2 (1.8 s, chime), clean end.
Run (repo root): TEST=2,7,14,20,26,30,37,44,49,52.5 python examples/dns_act4.py | PART=a:b | PART=audio | PART=qa"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dns_common import *
import scenes.backstage_breakroom as BR
import scenes.obsidian_lava_bridge as LB
import dns_act0 as A0
from assets.ice_pack import ice_pack
from assets.coffee_mug_boss import mug
from assets.skeleton_steve import steve, steve_rig, arm_bones
from assets.night_shift_props import whistle
from assets.goblin_clipboard import HAT_Y, HAT_W, checklist_tex, NIGHT_LIST, pencil

TL = Timeline('act4_new_game'); DUR, N = TL.DUR, TL.N
AL0, AL1 = TL['alarm']; R0_, R1_ = TL['11_rush_back']; G0_, G1_ = TL['new_game']; X0_, X1_ = TL['12_new_game_twist']; O0_, O1_ = TL['13_outro']; LG0, LG1 = TL['logo']
def rb(u): return TL.at('11_rush_back', u)
def ng(s): return TL.off('new_game', s)
def tw(u): return TL.at('12_new_game_twist', u)
def ou(u): return TL.at('13_outro', u)
A_ = body.arm
T_WIPE = (AL1 - 0.45, AL1 + 0.35)
def scene_of(t): return 'room' if t < AL1 else 'bridge'
T_LOAD = (0.3, rb(0.76))
# ======================= breakroom: the boss gets up and limps to the wall =======================
CHR = BR.CHAIR_C; SIT = 0.98; STRIDE_B = 0.94
T_UP = (0.9, 2.1)
B_PATH = [(2.2, (CHR[0], CHR[2])), (4.6, (-0.7, 1.4)), (AL1 - 0.3, (-0.7, -1.9))]
def boss_room(t):
    p = B_PATH; dist = 0.0; x, z = p[0][1]; mv = False
    if t > p[0][0]:
        for (ta, a), (tb, b) in zip(p, p[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if t < tb: u = seg01(t, ta, tb); x, z = lerp(a[0], b[0], u), lerp(a[1], b[1], u); dist += L * u; mv = True; break
            dist += L; x, z = b
    sit = SIT * (1 - sm(seg01(t, *T_UP))); walk = dist * PI / STRIDE_B
    yaw = PI / 2 if t < 2.2 else angl(PI / 2, PI, sm(seg01(t, 2.2, 3.0)))
    limp = 0.08 * math.sin(walk) if mv else 0.0
    d = dict(base=(x, 0.0, z), yaw=yaw, sit=sit, walk=walk if mv else 0.0, lean=0.12 + 0.05 * abs(math.sin(walk)), head=0.1 * math.sin(t * 3.0), sword='back',
             rh=(0.92, 1.55, 0.2 + 0.12 * math.sin(walk)), lh=(-0.6, 1.95, -0.58))
    if t < T_UP[1]: k = 1 - sm(seg01(t, *T_UP)); d['rh'] = lerp3(d['rh'], (0.52, 1.78, 0.62), k); d['lean'] = 0.1 * k + d['lean'] * (1 - k)
    d['limp'] = limp
    return d
def pack_pos(t):
    """the ice pack: on his back, slides off when he stands, flops on the floor"""
    d = boss_room(min(t, T_UP[0])); a = boss_world(d['base'], d['yaw'], (-0.0, 1.98, -0.55), d['lean'], d['sit'])
    if t < T_UP[0] + 0.3: return a, hd.Ry(d['yaw']) @ hd.Rx(PI / 2 - 0.1)
    u = seg01(t, T_UP[0] + 0.3, T_UP[0] + 0.75); flo = np.array([CHR[0] - 0.7, 0.05, CHR[2] - 0.1])
    return a + (flo - a) * u ** 2 + np.array([0, 0.2 * math.sin(PI * u), 0]), hd.Ry(d['yaw']) @ hd.Rx(PI / 2 * (1 - u))
# ---- Bob: whistle, points at the wall, then dives through it too
CL = LT.CLIP_L
WHISTLE = dict(r=A_(0.06, 0.32, 0.12, palm=(-1, 0, 0.3), pole=(1, -0.6, -0.4), fingers='fist'), l=CL, face=('determined', dict(open=0.2)), lean=-0.06)
POINT_W = dict(r=A_(0.3, 0.16, 0.44, palm=(0, -1, 0), pole=(1, -0.8, -0.2), fingers='point'), l=CL, face=('scared', dict(open=0.6)))
RUN = dict(r=A_(0.2, -0.2, 0.3, fingers='fist'), l=CL, lean=0.3, face='scared')
BOB_R = Actor(LT.BOB, [(-5.0, dict(r=body.REST, l=CL, face='deadpan')), (0.55, WHISTLE, dict(blend=0.2)), (1.9, POINT_W, dict(blend=0.25)), (5.4, RUN, dict(blend=0.3))],
              [(0.0, (1.6, 5.4)), (5.5, (1.6, 5.4)), (8.6, (0.9, -1.6))], faces=[(0.0, ang_to((1.6, 0, 5.4), (-1.35, 0, 3.6))), (1.9, PI + 0.25)], seed=3, stride=0.24)
# ---- the crew: run and dive into the fake wall
DIVE = dict(r=A_(0.12, 0.45, 0.35, fingers='open'), l=body.mirror(A_(0.12, 0.45, 0.35, fingers='open')), lean=1.0, face='scared', rf=(0.11, 0.3, -0.35), lf=(-0.11, 0.25, -0.3))
def crew_actor(spec, start, wall_x, t_run, t_dive, seed):
    return Actor(spec, [(-5.0, 'idle', dict(face='neutral')), (t_run - 0.5, 'shocked', dict(blend=0.15)), (t_run, RUN, dict(blend=0.25)), (t_dive, DIVE, dict(blend=0.2))],
                 [(0.0, start), (t_run, start), (t_dive, (wall_x, 0.7)), (t_dive + 0.5, (wall_x, -0.8))], seed=seed, stride=0.3)
W1R = crew_actor(LT.G1, (2.6, 2.6), 1.6, 3.0, 4.6, 5); W2R = crew_actor(LT.G2, (0.4, 6.4), 2.6, 3.4, 5.6, 8)
def dive_y(t, t_dive): u = seg01(t, t_dive, t_dive + 0.5); return 0.6 * math.sin(PI * u) if 0 < u < 1 else 0.0
# ---- Steve: grabs his left arm off the table, snaps it back on, stands
T_ARM = (1.3, 2.1, 2.8)
def steve_room(t):
    k = 1 - sm(seg01(t, 3.3, 4.3)); sit = 0.43 * k
    rig0 = steve_rig(BR.STEVE_CHAIR, PI, sit=sit, lean=0.08)
    arm_tab = np.array([-3.25, BR.TABLE_H + 0.03, 6.3])
    sh_l = rig0['l']['shoulder']
    g, a, b = T_ARM
    rh = rig0['hip'] + rig0['chest'] @ np.array([0.27, 0.15, 0.3])
    rh = lerp3(tuple(rh), tuple(arm_tab + np.array([0, 0.05, 0])), sm(seg01(t, g - 0.4, g)))
    rh = lerp3(rh, tuple(sh_l + np.array([0.05, -0.1, -0.2])), sm(seg01(t, g + 0.1, a)))
    rh = lerp3(rh, tuple(rig0['hip'] + rig0['chest'] @ np.array([0.27, 0.05, 0.2])), sm(seg01(t, b, b + 0.4)))
    rig = steve_rig(BR.STEVE_CHAIR, PI, sit=sit, lean=0.08 + 0.1 * sm(seg01(t, g - 0.4, g)) * (1 - sm(seg01(t, a, b))), right_hand=np.array(rh), head_pitch=-0.1, head_yaw=0.4 * sm(seg01(t, 0.3, 0.6)))
    attached = t >= a + 0.25
    Q = steve(rig, arm_off=not attached)
    if not attached:
        if t < g: s0, e0, w0 = arm_tab + np.array([0.3, 0, 0.05]), arm_tab + np.array([0.0, 0, 0.0]), arm_tab + np.array([-0.28, 0, -0.04])
        else:
            hr = np.array(rh); u = sm(seg01(t, g + 0.1, a))
            s0 = hr + np.array([0.0, 0.0, 0.0]); dvec = nz(sh_l - hr) * (1 - u) + nz(np.array([0, -1.0, 0])) * u
            e0 = s0 - dvec * 0.3; w0 = e0 - dvec * 0.29
            if u > 0.8: s0 = sh_l
        Q += arm_bones(s0, e0, w0)
    return Q, rig
# ======================= bridge: the rush back =======================
BB = A0.BB; BYAW = A0.BYAW
P_EXIT = (LB.SW_X1 + 0.3, 13.9)
RB_PATH = [(AL1 + 0.2, (LB.SW_X0 - 0.6, 13.9)), (rb(0.42), (0.0, 12.0))]
T_GRAB = (rb(0.42), rb(0.52)); T_STRAIGHT = (rb(0.52), rb(0.6)); T_RAISE = (rb(0.62), rb(0.78)); T_GLOW = rb(0.78)
def boss_bridge(t):
    p = RB_PATH; (ta, a), (tb, b) = p; u = seg01(t, ta, tb); x, z = lerp(a[0], b[0], u), lerp(a[1], b[1], u); dist = math.hypot(b[0] - a[0], b[1] - a[1]) * u
    mv = ta < t < tb; walk = dist * PI / STRIDE_B
    yaw = ang_to((a[0], 0, a[1]), (b[0], 0, b[1])) if t < tb else angl(ang_to((a[0], 0, a[1]), (b[0], 0, b[1])), BYAW, sm(seg01(t, tb, tb + 0.6)))
    d = dict(base=(x, 0.0, z), yaw=yaw, walk=walk if mv else 0.0, lean=0.3 + 0.06 * abs(math.sin(walk)), head=0.0, sword=None, eyes=1.0,
             rh=(0.92, 1.55, 0.2 + 0.12 * math.sin(walk)), lh=(-0.6, 1.95, -0.58), sit=0.0)
    if t >= T_GRAB[0]:
        k = sm(seg01(t, *T_GRAB)); d['rh'] = lerp3(d['rh'], A0.R_LOW, k)
        if t >= T_GRAB[1] - 0.05: d['sword'] = 'hand'; d['tip'] = A0.T_LOW
    s_ = sm(seg01(t, *T_STRAIGHT)); d['lean'] = d['lean'] * (1 - s_) + 0.02 * s_
    r = sm(seg01(t, *T_RAISE))
    if t >= T_GRAB[1] - 0.05:
        d['rh'] = lerp3(A0.R_LOW, A0.R_WIND, r); d['tip'] = lerp3(A0.T_LOW, A0.T_WIND, r); d['lh'] = lerp3(d['lh'], A0.L_GUARD, sm(seg01(t, T_STRAIGHT[0], T_RAISE[0])))
    if t >= T_RAISE[1]: d['lean'] = 0.03 * math.sin(t * 2) - 0.04; d['head'] = 0.03 * math.sin(t * 0.8)
    # after NEW GAME: the sword sinks, he slumps, the eyes are the last light on
    if t >= X0_:
        k = sm(seg01(t, tw(0.1), tw(0.7))); d['rh'] = lerp3(d['rh'], A0.R_LOW, k); d['tip'] = lerp3(d['tip'], A0.T_LOW, k); d['lean'] = lerp(d['lean'], 0.28, k)
        d['lh'] = lerp3(d['lh'], (-0.62, 1.95, -0.62), k); d['eyes'] = 1.0 - sm(seg01(t, tw(0.82), tw(0.92)))
    return d
def boss_bridge_faces(t):
    d = boss_bridge(t)
    Q = boss_q(d['base'], d['yaw'], rh=d['rh'], lh=d['lh'], tip=d.get('tip'), lean=d['lean'], head=d['head'], walk=d['walk'], sword=d['sword'], eyes=d['eyes'])
    if d['sword'] is None: Q += A0.planted_sword()
    if t >= T_GLOW and t < X0_:
        g = sm(seg01(t, T_GLOW, T_GLOW + 0.3))
        for sx in (-1, 1): Q += hd.bx(tuple(boss_world(d['base'], d['yaw'], (sx * 0.135, 3.1, 0.36), d['lean'])), hd.Ry(d['yaw']), (0.09 * g, 0.035 * g, 0.01), (255, 60, 40), emit=True)
    return Q, d
# ---- the knight: frozen -> lands -> 2 s still -> (NEW GAME) -> gone
STANCE = A0.STANCE; LEAP = A0.LEAP
KPERF = body.Performer(KS, [(-5.0, LEAP), (G0_, STANCE, dict(blend=0.45))], seed=7)
T_LAND = (G0_, G0_ + 0.35); T_VANISH = (X0_ + 0.15, X0_ + 0.7)
def knight_bridge(t):
    if t < G0_: return A0.knight_faces(A0.T_FREEZE + 1.0)
    P = KPERF.at(t); u = seg01(t, *T_LAND)
    y = A0.K_AIR * (1 - u * u); x = A0.KX1; z = lerp(A0.KZ_AIR, A0.KZ_AIR - 0.3, u)
    P['base'] = (x, y, z); P['yaw'] = 0.0; P['roll'] = 0.11 * (1 - sm(u)); P['cape_t'] = t
    if T_LAND[1] <= t < T_LAND[1] + 0.3: P['crouch'] = P.get('crouch', 0.0) + 0.12 * math.sin(PI * seg01(t, T_LAND[1], T_LAND[1] + 0.3))
    Q = QEA.knight(P); g = P.get('_rgrip'); g = grip_pt(P, 'r', 0.05, 0.0) if g is None else np.asarray(g, float)
    sd = P['_RW'] @ nz(np.array(lerp3((0.0, 0.55, -0.85), (0.15, 0.55, 0.8), sm(seg01(t, G0_, G0_ + 0.5)))))
    sw = hd.sword(tuple(g), tuple(sd), P['_rpalm'], length=0.85)
    for q in sw: q['mat'] = 'metal'
    Q += sw
    for q in Q:
        if q.get('mat') == 'metal': q['col'] = tuple(int(min(255, c * k)) for c, k in zip(q['col'], (0.78, 0.9, 1.18)))
    return Q, P
def knight_vanish(Q, t):
    """NEW GAME: the knight breaks into pixels that blink away"""
    u = seg01(t, *T_VANISH)
    if u <= 0: return Q
    if u >= 1: return []
    out = []
    for i, q in enumerate(Q):
        if hsh(i, 5) < u * 1.2: continue
        if hsh(i, int(t * 24)) < 0.35: q = dict(q, col=(150, 210, 255), emit=True)
        out.append(q)
    return out
# ---- Bob on the dark bridge (13_outro)
BOB_SPOT = (0.7, 7.1)
SLUMP = dict(body.GESTURES['slump'], l=CL, face=('sad', dict(eyesR=0.65, eyesL=0.65)))
LOOK_CAM = dict(r=body.REST, l=CL, face=('deadpan', dict(eyesR=0.6, eyesL=0.6)), head=(0.0, -0.05, 0.0))
SHOW = dict(r=A_(0.14, -0.02, 0.3, palm=(-0.6, -0.6, 0.4), pole=(1, -0.6, -0.4), fingers='fist'),
            l=dict(hc=(-0.04, 0.0, 0.33), palm_c=(0.2, 0.0, 1.0), pole_c=(-1, -0.6, -0.2), fingers='fist', wrist=(0.0, 0.0), shrug=(0.0, 0.0)),
            head=(0.0, 0.3, 0.0), lean=0.05, face=('sad', dict(eyesR=0.55, eyesL=0.55, look=(0.0, -0.7))))
T_SLUMP = (ou(0.25), ou(0.42)); T_SHOW = (ou(0.42), ou(0.55)); T_X = (ou(0.58), ou(0.93))
BOB_B = Actor(LT.BOB, [(-5.0, LOOK_CAM), (T_SLUMP[0], SLUMP, dict(blend=0.8)), (T_SHOW[0], SHOW, dict(blend=0.6))], [(0.0, BOB_SPOT)], faces=[(0.0, PI)], seed=4)
def bob_bridge(t):
    P = BOB_B.P(t); P['yaw'] = PI
    if t >= T_X[0] - 0.2:                                                      # the pencil crosses the box: small strokes
        ph = seg01(t, *T_X); P0 = dict(P); goblin_q(LT.BOB, P0); cq, n_ = clip_in_hand(P0, 'l', tilt=0.25, out=0.02)
        c = np.mean(cq, axis=0); up = nz(cq[0] - cq[3]); rt = nz(cq[1] - cq[0])
        row = c + up * (0.1 - (26 + 4 * 26 + 5) / 160 * 0.2) - rt * (0.075 - 11 / 120 * 0.15)
        k = 0.5 * (1 - math.cos(2 * PI * min(1.0, ph * 2) * 1.0)); stroke = row + rt * 0.008 * (1 - 2 * (ph > 0.5)) + up * 0.008 * (2 * k - 1)
        set_hand(LT.BOB, P, 'r', stroke + n_ * 0.06 + rt * 0.06 - up * 0.07, sm(seg01(t, T_X[0] - 0.2, T_X[0])))
    Q = goblin_q(LT.BOB, P, hat=HAT_Y); cq, n_ = clip_in_hand(P, 'l', tilt=0.25, out=0.02)
    Q += tag(LT.clipboard(cq, n_), 'wood')
    if t >= T_SHOW[0]:
        g = P.get('_rgrip'); g = grip_pt(P, 'r', 0.04, 0.0) if g is None else np.asarray(g, float); up_ = nz(cq[0] - cq[3]); rt_ = nz(cq[1] - cq[0]); Q += pencil(g, nz(-n_ * 0.5 - rt_ * 0.6 + up_ * 0.7))
    return Q, P, (cq, n_)

# ======================= light states (the twist) =======================
T_OFF = dict(braz0=tw(0.12), braz1=tw(0.24), lavaL=tw(0.38), lavaR=tw(0.5), key=tw(0.62), eyes=tw(0.82))
def on(t, k): return 0.0 if t >= T_OFF[k] else 1.0
T_SPOT = (O0_ + 0.15, O0_ + 0.35)
def lava_dim(t, Q):
    out = []
    for q in Q:
        k = on(t, 'lavaL') if q['c'][0] < 0 else on(t, 'lavaR')
        out.append(dict(q, col=tuple(int(c * (0.06 + 0.94 * k)) for c in q['col'])) if k < 1 else q)
    return out
def braziers_dim(t):
    Q = LB.braziers(t + 40); out = []
    for q in Q:
        x = q['c'][0]; k = on(t, 'braz0') if x < 0 else on(t, 'braz1')
        if q['emit'] and k < 1: continue
        out.append(q)
    return out

# ======================= cameras =======================
SH_ROOM = shot((3.9, 2.6, 2.2), (-1.7, 1.25, 5.4), 80, rate=0.006, drift=0.05)
SH_ROOM2 = shot((3.4, 2.4, 6.0), (-0.9, 1.6, 0.8), 78, rate=0.006, drift=0.04)
SH_RUSH = shot((3.2, 1.9, 7.8), (-1.2, 1.9, 12.0), 76, rate=0.008, drift=0.05)
SH_HERO = shot((1.8, 0.8, 7.4), (-0.1, 2.7, 11.8), 72, rate=0.01, drift=0.04)
SH_SIDE = shot((6.6, 2.6, 9.0), (0.0, 2.0, 10.3), 76, rate=0.004, drift=0.03)
SH_DARK = shot((4.6, 2.2, 7.6), (-0.2, 1.6, 10.6), 74, rate=0.006, drift=0.03)
SH_BOB = shot((0.75, 1.05, 4.6), (0.72, 0.78, 7.1), 54, rate=0.012, drift=0.015)
def clip_shot(t):
    P = BOB_B.P(min(t, T_X[1])); P2 = dict(P); Q = goblin_q(LT.BOB, P2); cq, n_ = clip_in_hand(P2, 'l', tilt=0.25, out=0.02); c = np.mean(cq, axis=0)
    return dict(cam=tuple(c + n_ * 0.72 + np.array([0.0, 0.03, 0.0])), tgt=tuple(c), fov=44)
_CS = {}
def clip_shot_c(t):
    k = round(t * 4) / 4
    if k not in _CS: _CS[k] = clip_shot(k)
    return _CS[k]
CAM_R = CamPath([(0, 0, SH_ROOM), (3.4, 5.4, SH_ROOM2, dict(orbit=(0.2, 3.6)))])
CAM_B = CamPath([(0, 0, SH_RUSH), (rb(0.45), rb(0.62), SH_HERO), (G0_ - 0.2, G0_ + 0.8, SH_SIDE), (X0_ + 0.3, tw(0.3), SH_DARK),
                 (O0_, O0_ + 0.1, SH_BOB), (T_SHOW[0] + 0.1, T_X[0] - 0.05, lambda t: clip_shot_c(T_X[0]))])
def cam(t): return CAM_R(t) if scene_of(t) == 'room' else CAM_B(t)

# ======================= render =======================
RND_R = Renderer(W, H, fog=BR.FOG); RND_B = Renderer(W, H, fog=LB.FOG)
STATIC_R = BR.static(); STATIC_B = LB.static() + LB.staff_wall()
def red(t): return 0.55 + 0.45 * max(0.0, math.sin(t * 2 * PI * 1.1))
def render_room(t):
    sh = cam(t); d = boss_room(t)
    BQ = boss_q(d['base'], d['yaw'], rh=d['rh'], lh=d['lh'], lean=d['lean'], head=d['head'], walk=d['walk'], sword='back', sit=d['sit'])
    BP = BOB_R.P(t); BobQ = goblin_q(LT.BOB, BP, hat=HAT_Y); cq = clip_in_hand(BP, 'l')
    if cq: BobQ += tag(LT.clipboard(*cq), 'wood')
    if 0.55 <= t < 1.9:
        g = BP.get('_rgrip'); g = grip_pt(BP, 'r', 0.04, 0.0) if g is None else np.asarray(g, float); BobQ += whistle(g + np.array([0, 0.03, 0]), hd.Ry(BP['yaw']))
    crew = []
    for A, spec, td in ((W1R, LT.G1, 4.6), (W2R, LT.G2, 5.6)):
        P = A.P(t); b = P['base']; P['base'] = (b[0], dive_y(t, td), b[2]); crew.append((goblin_q(spec, P, hat=HAT_W), P))
    SQ, srig = steve_room(t)
    pk = pack_pos(t)
    layers = [STATIC_R, BR.tubes(t, k=1.0, red=red(t)), BR.vending(t, 0.6), BR.back_door(0.0), BR.tiny_chair(squash=0.6 * (1 - sm(seg01(t, *T_UP)))),
              ice_pack(pk[0], pk[1]), mug(BR.TABLE_C + np.array([-0.7, BR.TABLE_H, -0.3]), hd.Ry(0.6)), BQ, BobQ, SQ] + [c[0] for c in crew]
    L = BR.lights(t, k=0.35, red=red(t), vend=0.6)
    fr = Frame3D(RND_R, sh, layers, L, fog=(16, 40), ambient=0.16)
    fr.heads = [('boss', boss_head(d['base'], d['yaw'], d['lean'], d['head'], sit=d['sit']), 0.42), ('bob', np.asarray(BP['_head'], float), 0.14),
                ('steve', srig['head'], 0.14)] + [(f'w{i}', np.asarray(c[1]['_head'], float), 0.14) for i, c in enumerate(crew)]
    fr.near = [('bob', BobQ)]
    return fr
def render_bridge(t):
    sh = cam(t); BQ, bd = boss_bridge_faces(t); KQ, KP = knight_bridge(t); KQ = knight_vanish(KQ, t)
    w = t + 40.0; dark = t >= X0_
    layers = [STATIC_B, lava_dim(t, LB.lava(w)), LB.embers(w) if on(t, 'lavaR') else [], braziers_dim(t),
              LB.secret_door(1.0 - sm(seg01(t, rb(0.15), rb(0.35)))), LB.door_glow(1.0 - sm(seg01(t, rb(0.15), rb(0.35)))), BQ, KQ]
    heads = [('boss', boss_head(bd['base'], bd['yaw'], bd['lean'], bd['head']), 0.42)]
    if KQ and KP is not None and '_head' in KP: heads.append(('knight', np.asarray(KP['_head'], float), 0.16))
    X = {}
    if t >= O0_:
        BobQ, BP, clip = bob_bridge(t); layers.append(BobQ); X['clip'] = clip; heads.append(('bob', np.asarray(BP['_head'], float), 0.14))
        sp = sm(seg01(t, *T_SPOT)); c = np.array([BOB_SPOT[0], 0.008, BOB_SPOT[1]])
        if sp > 0: layers.append(hd.poly_decal(tuple(c), (0, 1, 0), (0, 0, 1), [(0.95 * math.cos(a), 0.95 * math.sin(a)) for a in np.linspace(0, 2 * PI, 17)[:-1]], tuple(int(v * sp) for v in (92, 84, 70)), emit=True, lift=0.0))
    if dark:
        L = []
        for k, (x, z) in enumerate(((-3.0, 0.0), (3.0, 3.0), (-3.0, 7.5), (3.0, 11.0), (0.0, 15.0), (-3.2, -5.0))):
            L.append(((x, LB.LAVA_Y + 1.6, z), (255, 104, 40), 1.45 * (on(t, 'lavaL') if x < 0 else on(t, 'lavaR'))))
        for k, (x, z) in enumerate(LB.BRAZIERS): L.append(((x, 2.0, z), (255, 150, 70), 1.2 * (on(t, 'braz0') if x < 0 else on(t, 'braz1'))))
        L.append(((sh['cam'][0], sh['cam'][1] + 1.5, sh['cam'][2]), (150, 172, 255), 1.0 * on(t, 'key')))
        if t >= O0_: L.append(((BOB_SPOT[0], 2.4, BOB_SPOT[1] - 0.3), (255, 236, 200), 1.7 * sm(seg01(t, *T_SPOT))))
        amb = 0.24 * (0.25 + 0.75 * on(t, 'key')) if t < O0_ else 0.035
        fog = (14, 44)
    else:
        L = LB.lights(w) + [((sh['cam'][0], sh['cam'][1] + 1.5, sh['cam'][2]), (150, 172, 255), 1.0)]
        if t < rb(0.76): L.append(((0.0, 4.5, 9.0), (255, 40, 30), 1.6 * red(t)))                # the alarm red still pulses until the save loads
        amb = 0.24; fog = (14, 44)
    fr = Frame3D(RND_B, sh, layers, L, fog=fog, ambient=amb)
    if dark and t < O0_: fr.img = Image.fromarray(np.clip(np.asarray(fr.img).astype(np.float32) * (0.25 + 0.75 * on(t, 'key')), 0, 255).astype(np.uint8)) if t >= T_OFF['key'] else fr.img
    fr.heads = heads; fr.near = [('knight', KQ)] if KQ else []; fr.X = X
    return fr
def render3d(t): return render_room(t) if scene_of(t) == 'room' else render_bridge(t)
MENU = Menu([(ng(2.8), dict(title='PAUSED', items=['CONTINUE', 'NEW GAME', 'OPTIONS'], sel=0)),
             (ng(3.8), dict(title='PAUSED', items=['CONTINUE', 'NEW GAME', 'OPTIONS'], sel=1)),
             (ng(4.8), dict(title='PAUSED', items=['CONTINUE', 'NEW GAME', 'OPTIONS'], sel=1, sub=('OVERWRITE SAVE?', ['YES', 'NO'], 1))),
             (ng(6.2), dict(title='PAUSED', items=['CONTINUE', 'NEW GAME', 'OPTIONS'], sel=1, sub=('OVERWRITE SAVE?', ['YES', 'NO'], 0)))], ng(8.6), cy=0.6)
T_YES = ng(8.2)
def ui(t, fr):
    cv = Canvas()
    if T_LOAD[0] <= t < T_LOAD[1] + 0.6:                                         # LOADING SAVE FILE... (green pixel text + bar), top
        p = min(1.0, seg01(t, *T_LOAD) ** 0.8); done = t >= T_LOAD[1]
        if not done or int(t * 6) % 2 == 0:
            s = 'SAVE FILE LOADED' if done else 'LOADING SAVE FILE' + '.' * (1 + int(t * 3) % 3)
            room = scene_of(t) == 'room'; sc_ = 2 if room else 3; cx_ = CW - 130 if room else CW // 2; hw_ = 100 if room else 120
            yb = 40 if room else CH - 44; cv.ot(s, cx_ - font.width('LOADING SAVE FILE...', sc_) // 2, yb - 7 * sc_ - 7, (90, 255, 110), sc_)   # room: top right (ceiling); bridge: bottom centre
            x0, x1 = cx_ - hw_, cx_ + hw_; cv.d.rectangle([x0 - 2, yb, x1 + 2, yb + 10], fill=(0, 0, 0, 255)); cv.d.rectangle([x0, yb + 2, x0 + int((x1 - x0) * p), yb + 8], fill=(90, 255, 110, 255))
            cv.boxes.append(('loading', ((x0 - 30) / CW, (yb - 7 * sc_ - 7) / CH, (x1 + 30) / CW, (yb + 10) / CH)))
    if G0_ + 0.6 <= t < T_YES + 0.3:
        hp_hud(cv, t, hp=1, boss=True, boss_name='FINAL BOSS - PHASE 3', boss_frac=1.0)
    MENU.draw(cv, t)
    if LG0 <= t < DUR:                                                           # INSERT DISC 2
        a = win(t, LG0 + 0.35, LG0 + 2.15, 0.12)
        if a > 0.5:
            s = 'INSERT DISC 2'; w_ = font.width(s, 4) + 60; x0, x1 = CW // 2 - w_ // 2, CW // 2 + w_ // 2; y0, y1 = CH // 2 - 34, CH // 2 + 34
            ps1_panel(cv.d, x0, y0, x1, y1, alpha=255); cv.ot(s, CW // 2 - font.width(s, 4) // 2, CH // 2 - 14, WHT, 4, o=1)
    return cv
CLIP_LIST = list(NIGHT_LIST)
def frame_final(t):
    if t >= LG0:
        arr = np.zeros((FH, FW, 3), np.float32); return ui(t, None).apply(arr)
    fr = render3d(t); arr = final_rgb(fr.img)
    if scene_of(t) == 'room':
        arr = decal(arr, fr, BR.SIGN, SIGN_TEX, kmin=0.5); arr = decal(arr, fr, BR.EXIT_SIGN, EXIT_TEX, light=False)
        arr = arr * (1 - 0.18 * red(t)) + np.array([90, 0, 0], np.float32) * 0.18 * red(t)
    if 'clip' in getattr(fr, 'X', {}) and t >= T_SHOW[0]:
        cq, n_ = fr.X['clip']; cu = seg01(t, *T_X)
        arr = decal(arr, fr, cq, checklist_tex(CLIP_LIST, marks=(0, 1, 2, 3), crossed=4, cross_u=cu), front=n_, kmin=0.5)
    if t >= O0_ and hasattr(fr, 'X'):                                              # one dim light: everything outside its pool falls to near black
        c = fr.proj((BOB_SPOT[0], 0.7, BOB_SPOT[1]))
        if c is not None:
            yy, xx = np.mgrid[0:FH:4, 0:FW:4].astype(np.float32); r = np.sqrt(((xx - c[0] * S) / FW * 1.4) ** 2 + ((yy - c[1] * S) / FH) ** 2)
            R_ = 0.42 if t < T_SHOW[0] else 0.9; msk = np.clip(1.15 - r / R_, 0.07, 1.0) ** 1.4
            arr = arr * np.kron(msk, np.ones((4, 4), np.float32))[:FH, :FW, None]
    if T_WIPE[0] <= t < T_WIPE[1]:                                                 # the wipe: red flash -> black -> the bridge
        u = seg01(t, *T_WIPE); arr = fade(arr, math.sin(PI * u) ** 0.7, (60, 0, 0) if u < 0.5 else (0, 0, 0))
    arr = ui(t, fr).apply(arr)
    arr = fade(arr, max(1 - seg01(t, 0.0, 0.3), seg01(t, LG0 - 0.3, LG0)))
    return arr
SIGN_TEX = text_tex([('STAFF ONLY - NO COLLISION', (20, 16, 10), 2, 9)], (330, 34), bg=(236, 196, 40))
EXIT_TEX = text_tex([('EXIT', (230, 255, 230), 2, 6)], (70, 26), bg=(40, 200, 90))
def qa_frame(t):
    if t >= LG0: return Frame3D(RND_B, shot((0, 1, 0), (0, 1, 1), 60), [], []), dict(heads=[], boxes=[])
    fr = render3d(t); cv = ui(t, fr)
    return fr, dict(heads=fr.heads, boxes=cv.boxes, near=fr.near, near_min=0.55)

# ======================= audio =======================
def build_audio(path):
    m = Mix(DUR, TL.narr(), seed=7); tt = m.t; rng = np.random.default_rng(11)
    # klaxon (two-tone square siren) from the start until the save is loaded; quieter on the bridge
    a, b = 0.0, T_LOAD[1]; x = m.T(b - a); f = np.where((x % 1.1) < 0.55, 620.0, 470.0); ph = np.cumsum(f) / SR
    siren = np.sign(np.sin(2 * np.pi * ph)) * (0.6 + 0.4 * np.sin(2 * np.pi * 1.1 * x)) * np.where(x < AL1, 1.0, 0.45) * np.minimum(1, x / 0.05)
    m.put('fx', m.lowpass_long(siren, 200, 3000), a, 0.05)
    m.put('bed', np.sign(np.sin(2 * np.pi * 100 * m.T(AL1))) * 0.005, 0.0, 1.0)
    # the whistle: a high trill
    x = m.T(1.1); m.put('fx', np.sin(2 * np.pi * (2900 + 120 * np.sign(np.sin(2 * np.pi * 28 * x))) * x) * np.minimum(1, x / 0.02) * np.minimum(1, (1.1 - x) / 0.1), 0.65, 0.09)
    m.creak(T_UP[0], 0.9, 0.06, 560, 4); m.nb(T_UP[0] + 0.75, 0.15, 300, 2000, 0.06, 5)                    # the chair, the ice pack flop
    m.clink(T_ARM[1] + 0.22, 0.08, 6, f=900); m.crack(T_ARM[1] + 0.2, 0.2, 7, 2)                         # Steve's arm snaps on
    for td in (4.6, 5.6): m.whoosh(td - 0.1, 0.5, 0.07, int(td * 10), 300, 3000); m.nb(td + 0.3, 0.4, 3000, 9000, 0.03, int(td * 11))
    m.whoosh(7.9, 0.5, 0.05, 81, 300, 3000)
    for t0 in np.arange(2.3, AL1 - 0.3, 0.55): m.thud(t0, 55, 0.13, 0.4)                                 # limping steps (heavy)
    for A, s0 in ((BOB_R, 1), (W1R, 2), (W2R, 3)):
        last = None
        for fi in range(int(AL1 * 48)):
            t0 = fi / 48; _, _, ph_, ww = A.walk.state(t0)
            if ph_ is None or ww < 0.3: last = None; continue
            s_ = int(ph_ / PI)
            if last is not None and s_ != last: m.nb(t0, 0.04, 300, 2500, 0.03, s0 * 777 + fi, shape=1)
            last = s_
    m.whoosh(T_WIPE[0], 0.8, 0.08, 90, 100, 1800)
    # the bridge: lava bed, the boss through the wall, steps, sword pull, crack, raise, eye glow, the boss theme booms back
    rum = m.lowpass_long(rng.normal(0, 1, m.n), 25, 160) * 0.12; env = np.clip((tt - AL1) / 0.5, 0, 1) * (1 - np.clip((tt - T_OFF['lavaL']) / 0.2, 0, 1) * 0.5 - np.clip((tt - T_OFF['lavaR']) / 0.2, 0, 1) * 0.5)
    m.bed += rum * env
    m.whoosh(AL1 + 0.3, 0.7, 0.08, 91, 200, 2600)
    p0, p1 = RB_PATH[0][0], RB_PATH[1][0]
    for t0 in np.arange(p0 + 0.3, p1, 0.5): m.thud(t0, 55, 0.18, 0.45); m.clank(t0 + 0.01, 0.025, int(t0 * 9), 0.7)
    m.nb(rb(0.18), 1.2, 40, 600, 0.12, 92)                                                                 # the staff door grinds shut
    m.nb(T_GRAB[1] - 0.1, 0.5, 1500, 6000, 0.05, 93); m.clank(T_GRAB[1], 0.12, 94, 0.8)
    m.crack(T_STRAIGHT[1] - 0.15, 0.3, 95, 3)
    m.whoosh(T_RAISE[0], T_RAISE[1] - T_RAISE[0], 0.1, 96, 120, 1500); m.tone(T_GLOW, 45, 1.2, 0.08, 'saw', dec=2.5); m.thud(T_GLOW, 40, 0.35, 1.2)
    m.boss_ostinato(T_GLOW, T_YES + 1.0, v=0.065)
    m.menu_ok(T_LOAD[1], 0.07)
    # the knight lands, 2 s still, the menu, NEW GAME, YES: the music is cut like a knife
    m.thud(T_LAND[1], 70, 0.3, 0.5); m.clank(T_LAND[1] + 0.01, 0.08, 97, 1.2)
    m.tone(MENU.k[0][0], 76, 0.12, 0.08, 'sq', duty=0.5, dec=20, buf='ui')
    for tk in MENU.ticks(): m.menu_tick(tk)
    m.menu_ok(T_YES)
    m.cut('mus', X0_); m.cut('fx', X0_, X0_ + 0.05) if False else None
    x = m.T(0.6); m.put('fx', m.bp(m.noise(0.6, 98), 2000, 9000) * np.exp(-x * 5) * (np.sin(2 * np.pi * 30 * x) > 0), T_VANISH[0], 0.06)       # pixel-out
    for k, t0 in T_OFF.items():                                                                                                    # breaker clunks: tik... tik... tik...
        m.thud(t0, 120, 0.2, 0.25); m.tick(t0, 0.12, 900); m.nb(t0 + 0.02, 0.15, 60, 400, 0.08, int(t0 * 13))
    # outro: the one light (clunk + hum), a sigh, slow pencil strokes
    m.thud(T_SPOT[0], 110, 0.2, 0.3); m.tick(T_SPOT[0], 0.1, 800); x = m.T(LG0 - T_SPOT[0]); m.put('bed', np.sin(2 * np.pi * 120 * x) * 0.012 * np.minimum(1, x / 0.5), T_SPOT[0], 1.0)
    m.nb(T_SLUMP[0] + 0.2, 1.1, 250, 1600, 0.05, 99)
    for k in range(4): m.nb(T_X[0] + k * (T_X[1] - T_X[0]) / 4, 0.5, 2500, 8000, 0.03, 100 + k, shape=1)
    m.chime(LG0 + 0.35, 0.1)
    return m.save(path, fade_out=0.3)

if __name__ == '__main__':
    run(sys.modules[__name__], 'dns4')
