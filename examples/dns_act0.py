"""DUNGEON NIGHT SHIFT - ACT 0: COLD OPEN (16:9, ~30 s). Set: scenes/obsidian_lava_bridge (+ the staff wall / secret door).
0-2 s the fight (boss slam, the knight leaps at 1 HP) -> FREEZE -> PS1 pause menu: QUIT TO TITLE SCREEN? > YES, the boss theme
tape-stops; 2 s silence; the boss plants his sword, cracks his back, looks up: "Bob... he logged off again." (dialog box + blips);
narrator slot 01_cold_open: slow orbit round the frozen knight, the secret door in the staff wall grinds open, warm light.
Run (repo root): TEST=0.5,3.6,9.5 python examples/dns_act0.py | PART=a:b | PART=audio | PART=qa"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dns_common import *
import scenes.obsidian_lava_bridge as LB

TL = Timeline('act0_cold_open'); DUR, N = TL.DUR, TL.N
A0, A1 = TL['fight_and_quit']; B0, B1 = TL['boss_logged_off']; C0, C1 = TL['01_cold_open']
DLG = TL.dialogs()
T_SLAM = 0.85; T_JUMP = 1.22; T_FREEZE = 2.0
T_MENU = T_FREEZE + 0.18; T_QUIT = A0 + 4.3; T_MENU_END = A0 + 4.55
T_RESUME = B0 + 2.0                                   # the world (NPCs) come back to life after 2 s of silence
T_LOWER = (B0 + 2.0, B0 + 2.95); T_PLANT = T_LOWER[1]; T_BACK = (T_PLANT + 0.1, T_PLANT + 0.55); T_ARCH = (T_BACK[1], T_BACK[1] + 0.45)
T_CRACK = T_ARCH[0] + 0.12; T_LOOK = (T_ARCH[1] - 0.1, T_ARCH[1] + 0.4)
T_DOOR = (TL.at('01_cold_open', 0.5), TL.at('01_cold_open', 0.66))
T_TITLE = (C0 + 0.35, C0 + 3.2)
MENU = Menu([(T_MENU, dict(title='PAUSED', items=['RESUME', 'OPTIONS', 'QUIT TO TITLE SCREEN'], sel=0)),
             (T_MENU + 0.55, dict(title='PAUSED', items=['RESUME', 'OPTIONS', 'QUIT TO TITLE SCREEN'], sel=1)),
             (T_MENU + 0.95, dict(title='PAUSED', items=['RESUME', 'OPTIONS', 'QUIT TO TITLE SCREEN'], sel=2)),
             (T_MENU + 1.35, dict(title='PAUSED', items=['RESUME', 'OPTIONS', 'QUIT TO TITLE SCREEN'], sel=2, sub=('QUIT TO TITLE SCREEN?', ['YES', 'NO'], 1))),
             (T_MENU + 1.75, dict(title='PAUSED', items=['RESUME', 'OPTIONS', 'QUIT TO TITLE SCREEN'], sel=2, sub=('QUIT TO TITLE SCREEN?', ['YES', 'NO'], 0)))],
            T_MENU_END, cy=0.6)
def wt(t):
    """world clock for the animated set: stops at the freeze, runs again when the NPC world wakes up"""
    if t < T_FREEZE: return t
    if t < T_RESUME: return T_FREEZE
    return T_FREEZE + (t - T_RESUME)

# ======================= the knight: fight stance -> leap -> frozen mid-air =======================
A = body.arm
STANCE = dict(r=A(0.22, -0.12, 0.36, palm=(-1, 0, 0.2), pole=(1, -0.6, -0.4), fingers='fist'), l=body.mirror(A(0.24, -0.2, 0.22, fingers='fist')),
              crouch=0.1, lean=0.08, head=(0.0, -0.05, 0.0), face='determined', rf=(0.16, 0.075, 0.18), lf=(-0.14, 0.075, -0.2))
DODGE = dict(STANCE, lean=0.15, crouch=0.16, twist=0.25, face=('scared', dict(eyesR=1.1, eyesL=1.1)))
LEAP = dict(r=A(0.07, 0.6, 0.06, palm=(-1, 0, 0), pole=(1, 0.2, -0.6), fingers='fist'), l=body.mirror(A(0.05, 0.56, 0.04, palm=(-1, 0, 0), pole=(1, 0.2, -0.6), fingers='fist')),
            crouch=0.0, lean=-0.16, side=0.05, head=(0.0, -0.22, 0.05), face=('angry', dict(open=0.95, jaw=0.7, wide=1.2)),
            rf=(0.15, 0.46, 0.32), lf=(-0.13, 0.16, -0.36), rkpole=(0.15, 0.0, 1.0), lkpole=(-0.1, 0.0, 1.0))
KPERF = body.Performer(KS, [(-5.0, STANCE), (0.35, DODGE, dict(blend=0.25)), (0.95, STANCE, dict(blend=0.2)), (T_JUMP - 0.08, LEAP, dict(blend=0.4))], seed=7)
KX0, KZ0 = 0.45, 8.0; KX1, KZ1 = -0.2, 8.2; KZ_AIR = 8.95; K_AIR = 0.95
def kstate(t):
    tt = min(t, T_FREEZE); P = KPERF.at(tt)
    x = lerp(KX0, KX1, sm(seg01(tt, 0.35, 0.8))); z = lerp(KZ0, KZ1, sm(seg01(tt, 0.35, 0.8))); y = 0.0
    if tt > T_JUMP:
        u = seg01(tt, T_JUMP, T_JUMP + 0.95); y = K_AIR * math.sin(PI / 2 * min(1.0, u / 0.82)); z = lerp(KZ1, KZ_AIR, sm(u))
    P['base'] = (x, y, z); P['yaw'] = 0.0; P['roll'] = 0.11 * sm(seg01(tt, T_JUMP, T_FREEZE)); P['cape_t'] = tt
    P['cape_sway'] = 0.6 * sm(seg01(tt, T_JUMP, T_FREEZE)); return P
def sword_dir(P, t):
    tt = min(t, T_FREEZE); RW = P['_RW'] if '_RW' in P else hd.Ry(0.0)
    u = sm(seg01(tt, T_JUMP - 0.05, T_JUMP + 0.5))
    return tuple(RW @ nz(np.array(lerp3((0.15, 0.55, 0.8), (0.0, 0.55, -0.85), u))))
def knight_faces(t):
    P = kstate(t); Q = QEA.knight(P); Q += knight_q(P, sword_dir(P, t))[len(Q):] if False else []
    g = P.get('_rgrip'); g = grip_pt(P, 'r', 0.05, 0.0) if g is None else np.asarray(g, float)
    sw = hd.sword(tuple(g), sword_dir(P, t), P['_rpalm'], length=0.85)
    for q in sw: q['mat'] = 'metal'
    Q = Q + sw
    for q in Q:
        if q.get('mat') == 'metal': q['col'] = tuple(int(min(255, c * k)) for c, k in zip(q['col'], (0.78, 0.9, 1.18)))
    return Q, P

# ======================= the boss =======================
BB = (0.0, 0.0, 12.0); BYAW = PI
R_WIND, T_WIND = (0.35, 3.95, -0.15), (0.25, 6.6, -1.6)
R_STRIKE, T_STRIKE = (0.45, 2.25, 1.15), (0.55, 0.05, 3.7)
R_BLOCK, T_BLOCK = (0.42, 3.55, 0.35), (0.3, 6.2, 0.6)
R_LOW, T_LOW = (0.55, 2.05, 1.05), (0.65, 0.0, 2.55)
L_GUARD = (-0.85, 2.35, 0.55)
RUB_R, RUB_L = (0.62, 1.95, -0.62), (-0.62, 1.95, -0.62)
def bstate(t):
    tt = min(t, T_FREEZE) if t < T_RESUME else t
    d = dict(base=BB, yaw=BYAW, rh=R_WIND, lh=L_GUARD, tip=T_WIND, lean=0.0, head=0.0, sword='hand')
    if tt < T_FREEZE + 0.001:
        u1 = sm(seg01(tt, 0.25, T_SLAM)) ** 1.6; u2 = sm(seg01(tt, T_SLAM + 0.25, T_FREEZE + 0.6))
        rh = lerp3(lerp3(R_WIND, R_STRIKE, u1), R_BLOCK, u2); tip = lerp3(lerp3(T_WIND, T_STRIKE, u1), T_BLOCK, u2)
        if tt < 0.25: rh, tip = lerp3(R_BLOCK, R_WIND, sm(tt / 0.25)), lerp3(T_BLOCK, T_WIND, sm(tt / 0.25))
        d.update(rh=rh, tip=tip, lean=0.12 * u1 * (1 - u2) + 0.02 * math.sin(tt * 2))
        return d
    # after the quit: still (frozen) until T_RESUME, then lowers the sword, plants it, hands to the back, arches, looks up
    u = sm(seg01(t, *T_LOWER)); d.update(rh=lerp3(R_BLOCK, R_LOW, u), tip=lerp3(T_BLOCK, T_LOW, u))
    if t >= T_PLANT: d['sword'] = None
    b = sm(seg01(t, *T_BACK)); d['rh'] = lerp3(d['rh'], RUB_R, b); d['lh'] = lerp3(L_GUARD, RUB_L, b)
    a = sm(seg01(t, *T_ARCH)) * (1 - 0.5 * sm(seg01(t, T_LOOK[1] + 2.0, T_LOOK[1] + 3.0)))
    d['lean'] = -0.2 * a + 0.04 * sm(seg01(t, *T_LOWER)) * (1 - b)
    if t >= T_ARCH[1] + 0.5:                                     # idle: rubs the back in small circles, rolls the neck, glances round
        k = sm(seg01(t, T_ARCH[1] + 0.5, T_ARCH[1] + 1.2))
        for key, side in (('rh', 1), ('lh', -1)):
            p = d[key]; d[key] = (p[0], p[1] + 0.07 * k * math.sin(t * 2 * PI * 1.3 + side), p[2] + 0.05 * k * math.cos(t * 2 * PI * 1.3 + side))
        d['lean'] += 0.03 * k * math.sin(t * 0.9)
        d['head'] = k * (0.35 * math.sin(t * 0.55) * (1 - sm(seg01(t, T_DOOR[0] - 0.6, T_DOOR[0]))) + 0.8 * sm(seg01(t, T_DOOR[0] - 0.6, T_DOOR[0])))
    return d
PLANTED = None
def planted_sword():
    global PLANTED
    if PLANTED is None:
        d = bstate(T_PLANT - 0.001); hw = boss_world(BB, BYAW, d['rh'], d['lean']); tw = boss_world(BB, BYAW, d['tip'], d['lean'])
        PLANTED = big_sword(hw, tw + (tw - hw) * 0.0)
    return PLANTED
def boss_faces(t):
    d = bstate(t); Q = boss_q(d['base'], d['yaw'], rh=d['rh'], lh=d['lh'], tip=d['tip'], lean=d['lean'], head=d['head'], sword=d['sword'])
    if d['sword'] is None: Q = Q + planted_sword()
    return Q, d

# ======================= camera =======================
CK = (KX1, KZ_AIR)
SH_FIGHT0 = shot((6.6, 2.6, 9.0), (0.0, 2.1, 10.3), 76, rate=0.012, drift=0.05)        # side-on: knight left, boss right (16:9)
SH_FREEZE = shot((6.1, 2.3, 8.9), (-0.2, 2.15, 10.2), 74, rate=0.004, drift=0.02)
SH_BOSS = shot((-1.9, 1.35, 4.7), (0.3, 2.3, 10.8), 70, rate=0.008, drift=0.04)
ORB_L = shot((-3.6, 1.8, 5.6), (KX1, 1.4, KZ_AIR), 70, rate=0.004, drift=0.05)
ORB_R = shot((3.4, 2.0, 9.3), (KX1, 1.45, KZ_AIR + 0.6), 68, rate=0.004, drift=0.05)
DOOR2 = shot((3.4, 3.0, 7.6), (-2.4, 1.5, 12.4), 72, rate=0.012, drift=0.04)
DOOR_IN = shot((2.8, 2.8, 8.0), (-3.0, 1.4, 12.4), 56, rate=0.004, drift=0.01)      # 11 Dec: slow push-in to the lit door (was a 7 s hold)
CAM = CamPath([(0, 0, SH_FIGHT0), (T_FREEZE - 0.3, T_FREEZE + 0.6, SH_FREEZE), (B0 + 0.2, B0 + 1.8, SH_BOSS, dict(orbit=CK)),
               (C0 + 0.2, C0 + 6.5, ORB_L, dict(orbit=CK, arc=0.4)), (C0 + 7.0, T_DOOR[0] - 0.4, ORB_R, dict(orbit=CK, arc=0.5)),
               (T_DOOR[0] - 0.3, T_DOOR[0] + 2.6, DOOR2), (T_DOOR[0] + 2.6, DUR, DOOR_IN)])
def shake(t):
    k = motion.kick(t, T_SLAM, 2.2, 7, FPS) or motion.kick(t, T_PLANT, 1.2, 5, FPS); return (0.0, k)

# ======================= render =======================
RND = Renderer(W, H, fog=LB.FOG)
STATIC = LB.static() + LB.staff_wall()
def door_u(t): return sm(seg01(t, *T_DOOR))
def lights(t, sh):
    L = LB.lights(wt(t)); L.append(((sh['cam'][0], sh['cam'][1] + 1.5, sh['cam'][2]), (150, 172, 255), 1.0))
    L += LB.door_light(sm(seg01(t, T_DOOR[0] + 0.4, T_DOOR[1] + 0.3)))
    if T_SLAM <= t < T_SLAM + 0.3: L.append(((-0.5, 0.4, 8.4), (255, 230, 170), 3.0 * (1 - seg01(t, T_SLAM, T_SLAM + 0.3))))
    return L
def slam_sparks(t):
    u = seg01(t, T_SLAM, T_SLAM + 0.55) if t < T_FREEZE else 1.0
    if u <= 0 or u >= 1: return []
    Q = []; c = boss_world(BB, BYAW, T_STRIKE, 0.12)
    for i in range(18):
        a = hsh(i, 3) * 2 * PI; sp = 1.5 + 2 * hsh(i, 4); p = c + np.array([math.cos(a) * sp * u, 0.1 + 2.2 * u * hsh(i, 5) - 2.5 * u * u, math.sin(a) * sp * u]); s = 0.07 * (1 - u)
        Q.append(dict(quad([tuple(p + np.array([-s, 0, 0])), tuple(p + np.array([0, s, 0])), tuple(p + np.array([s, 0, 0])), tuple(p + np.array([0, -s, 0]))], (255, 230, 160), True), wind=None))
    return Q
def render3d(t):
    sh = CAM(t); KQ, KP = knight_faces(t); BQ, bd = boss_faces(t); w = wt(t)
    layers = [STATIC, LB.lava(w), LB.embers(w), LB.braziers(w), LB.secret_door(door_u(t)), LB.door_glow(sm(seg01(t, T_DOOR[0] + 0.3, T_DOOR[1] + 0.3))),
              BQ, KQ, slam_sparks(t)]
    fr = Frame3D(RND, sh, layers, lights(t, sh), fog=(14, 44), ambient=0.24, shake=shake(t))
    fr.KP, fr.bd = KP, bd
    return fr
TITLE = ('WHAT HAPPENS INSIDE AN RPG DUNGEON', 'WHEN YOU QUIT THE GAME?')
def ui(t, fr):
    cv = Canvas()
    hud_a = 1.0 if t < T_MENU_END else 0.0
    if hud_a > 0: hp_hud(cv, t if t < T_FREEZE else T_FREEZE, hp=1, boss=True, boss_frac=0.62)
    MENU.draw(cv, t)
    for d in DLG: d.draw(cv, t)
    if T_TITLE[0] <= t < T_TITLE[1]:
        a = win(t, *T_TITLE, 0.25)
        if a > 0.5:
            cv.ct(TITLE[0], 22, WHT, 2); cv.ct(TITLE[1], 42, YEL, 2)
    return cv
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img)
    if T_FREEZE <= t < T_MENU_END + 0.25: arr = arr * (1 - 0.32 * win(t, T_FREEZE, T_MENU_END + 0.25, 0.12))     # pause dim
    if T_FREEZE <= t < T_FREEZE + 0.08: arr = arr * 0.6 + 255 * 0.4                                             # the freeze 'click' flash
    cv = ui(t, fr); arr = cv.apply(arr)
    arr = fade(arr, 1 - seg01(t, DUR - 0.35, DUR) if False else seg01(t, DUR - 0.3, DUR))
    return arr
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); P = fr.KP; d = fr.bd
    heads = [('knight', np.asarray(P['_head'], float) + np.array([0, 0.02, 0]), 0.16), ('boss', boss_head(d['base'], d['yaw'], d['lean'], d['head']), 0.42)]
    return fr, dict(heads=heads, boxes=cv.boxes, near=[('knight', QEA.knight(dict(P)))], near_min=0.8)

# ======================= audio =======================
def build_audio(path):
    m = Mix(DUR, TL.narr(), seed=3); rng = np.random.default_rng(5)
    # bed: lava rumble + blorps + brazier crackle; stops at the freeze (paused game), silence, comes back softly
    tt = m.t; rumble = m.lowpass_long(rng.normal(0, 1, m.n), 25, 160) * 0.12
    env = np.ones(m.n); env[(tt >= T_FREEZE) & (tt < T_RESUME - 0.3)] = 0.0
    k = (tt >= T_RESUME - 0.3) & (tt < T_RESUME + 1.2); env[k] = np.clip((tt[k] - (T_RESUME - 0.3)) / 1.5, 0, 1) ** 2
    m.bed += rumble * env
    for i in range(int(DUR * 2.0)):
        t0 = rng.uniform(0, DUR - 0.3)
        if T_FREEZE - 0.2 <= t0 < T_RESUME + 0.3: continue
        f0 = rng.uniform(70, 140); d = rng.uniform(0.12, 0.22); x = m.T(d)
        m.put('bed', np.sin(2 * np.pi * np.cumsum(f0 * (1 + 1.2 * x / d)) / SR) * np.sin(np.pi * x / d) ** 2, t0, rng.uniform(0.02, 0.045))
    # music: the boss theme, tape-stops on YES
    m.boss_ostinato(0.0, T_QUIT + 0.9, v=0.06)
    m.tape_stop('mus', T_QUIT, 0.85)
    # the fight
    m.whoosh(0.3, 0.5, 0.09, 11, 150, 1500); m.thud(T_SLAM, 50, 0.45, 0.8); m.clank(T_SLAM + 0.01, 0.2, 12); m.nb(T_SLAM, 0.5, 80, 900, 0.12, 13)
    m.whoosh(T_JUMP - 0.05, 0.35, 0.07, 14, 600, 5000); m.nb(T_JUMP - 0.1, 0.08, 100, 600, 0.06, 15)
    # the freeze + the menu
    m.tone(T_FREEZE, 76, 0.12, 0.08, 'sq', duty=0.5, dec=20, buf='ui'); m.tone(T_FREEZE + 0.06, 71, 0.15, 0.06, 'sq', duty=0.5, dec=20, buf='ui')
    for tk in MENU.ticks(): m.menu_tick(tk)
    m.menu_ok(T_QUIT)
    # the boss wakes up: sword lowered (scrape), planted (clank), armour creaks, back cracks
    m.nb(T_LOWER[0] + 0.3, 0.6, 1500, 6000, 0.03, 21); m.clank(T_PLANT, 0.22, 22, 0.8); m.thud(T_PLANT, 70, 0.2, 0.4)
    m.creak(T_BACK[0], 0.5, 0.03, 260, 23); m.crack(T_CRACK, 0.3, 24, 3); m.crack(T_CRACK + 0.35, 0.2, 25, 2)
    m.nb(T_LOOK[0], 0.5, 200, 1200, 0.03, 26)
    for dl in DLG: m.dialog(dl, m=69, v=0.05)
    # narrator slot: distant metal door, the secret door grinding open (stone rumble), the warm hum behind it
    m.creak(TL.at('01_cold_open', 0.22), 1.2, 0.02, 180, 31)
    a, b = T_DOOR; d = b - a; x = m.T(d)
    m.put('fx', m.bp(m.noise(d, 32), 40, 600) * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * x)) * np.sin(np.pi * x / d) ** 0.5, a, 0.16)
    m.thud(a, 60, 0.15, 0.4); m.thud(b - 0.05, 55, 0.18, 0.6)
    x = m.T(DUR - b); m.put('bed', np.sin(2 * np.pi * 110 * x) * 0.3 * np.minimum(1, x / 1.5), b, 0.03)
    return m.save(path)

if __name__ == '__main__':
    run(sys.modules[__name__], 'dns0')
