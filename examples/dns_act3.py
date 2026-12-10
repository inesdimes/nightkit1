"""DUNGEON NIGHT SHIFT - ACT 3: THE VOID (16:9, ~58 s). Set: scenes/dev_void.
08_void_intro: the breakroom's back door opens onto the dark purple void; Bob clicks his flashlight on, the boss walks through the wall
next to the (too small) door - no collision; the ground ends, half-built grass blocks float. 09_forgotten_loot: the beam finds a mound
of 400 iron daggers, a T-pose villager with a blinking '!', and a crate: NEVER USED (x99). Dialog: "Still waiting on those five wolf
pelts... any day now..." 10_memory_card: they look up - a giant glowing PS1-style memory card hangs in the purple sky, its LED pulsing.
Run (repo root): TEST=2,8,16,23,30,37,46,55 python examples/dns_act3.py | PART=a:b | PART=audio | PART=qa"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dns_common import *
import scenes.dev_void as DV
from assets.iron_dagger_pile import dagger_pile
from assets.tpose_villager import tpose_villager, mark
from assets.potion_crate import potion_crate, label_corners as crate_label
from assets.night_shift_props import flashlight
from assets.goblin_clipboard import HAT_Y

TL = Timeline('act3_the_void'); DUR, N = TL.DUR, TL.N
V0, V1 = TL['08_void_intro']; F0, F1 = TL['09_forgotten_loot']; T0_, T1_ = TL['tpose_line']; M0_, M1_ = TL['10_memory_card']
DLG = TL.dialogs()
def vi_(u): return TL.at('08_void_intro', u)
def fl(u): return TL.at('09_forgotten_loot', u)
def mc(u): return TL.at('10_memory_card', u)
A_ = body.arm
ISL = DV.ISLANDS
PILE_C = ISL['daggers'] + np.array([0.0, 0.0, 0.2]); VILL_B = ISL['villager'] + np.array([0.0, 0.0, 0.0]); CRATE_C = ISL['crate'] + np.array([0.0, 0.0, 0.1])
VILL_YAW = PI                                                       # faces the platform
CRATE_YAW = -2.35                                                   # the stencil faces the platform
TARGETS = [PILE_C + np.array([0, 0.6, 0]), VILL_B + np.array([0, 1.2, 0]), CRATE_C + np.array([0, 0.5, 0])]
T_CLICK = vi_(0.1); T_DOOR = (0.0, 0.8)
T_SPOT = [(fl(0.0), fl(0.33)), (fl(0.33), fl(0.66)), (fl(0.66), F1)]
# ======================= Bob with the flashlight =======================
CL = LT.CLIP_L
def aim(tgt, base, yaw):
    g = body.point_at(LT.BOB, tgt, base, yaw, face=('deadpan', dict(eyesR=0.7, eyesL=0.7)))
    g['r'] = dict(g['r'], fingers='fist'); g['l'] = CL; return g
BOB_SPOT = (0.2, 6.2)
BOB_PATH = [(0.5, (0.0, -0.8)), (2.6, (0.0, 1.4)), (3.0, (0.0, 1.4)), (vi_(0.95), BOB_SPOT)]
def bob_yaw_at(t):
    return ang_to((BOB_SPOT[0], 0, BOB_SPOT[1]), tuple(target_at(t)))
def target_at(t):
    if t < T_SPOT[0][0]: return np.array([0.4, 0.3, 9.0])
    k = 0
    for i, (a, b) in enumerate(T_SPOT):
        if t >= a: k = i
    a, b = T_SPOT[k]; prev = TARGETS[k - 1] if k > 0 else np.array([0.4, 0.3, 9.0])
    if t >= M0_ - 1.0: return lerp3(tuple(TARGETS[1]), (0.0, 18.0, 40.0), sm(seg01(t, M0_ - 0.5, mc(0.12))))
    return np.array(lerp3(tuple(prev), tuple(TARGETS[k]), sm(seg01(t, a, a + 1.2))))
BOB_KEYS = [(-5.0, dict(r=body.REST, l=CL, face=('deadpan', dict(press=0.6))))]
for tt_ in list(np.arange(T_CLICK - 0.3, M1_, 0.5)):
    BOB_KEYS.append((tt_, 'AIM', dict(blend=0.5)))
class BobActor(Actor):
    def P(self, t):
        base, yaw, ph, ww = self.walk.state(t)
        if t >= vi_(0.95): yaw = angl(yaw, bob_yaw_at(t), sm(seg01(t, vi_(0.95), vi_(0.95) + 0.6)))
        P = self.perf.at(t, walk=ph, stride=self.walk.stride, walk_w=ww); P['base'] = base; P['yaw'] = yaw
        if t >= T_CLICK - 0.3:
            g = aim(target_at(t), base, yaw); w = sm(seg01(t, T_CLICK - 0.3, T_CLICK + 0.1))
            ch_, RW = chest_frame(LT.BOB, P); k = LT.BOB['h'] / 1.78
            tgt_c = np.array(g['r']['hc']) * np.array([LT.BOB['build'], k, k])
            P['rhc'] = tuple(np.array(P['rhc']) + (tgt_c - np.array(P['rhc'])) * w); P['rfingers'] = body.hands.pose('fist')
            if t >= M0_ - 0.5:                                                        # looks up with the beam
                u = sm(seg01(t, M0_ - 0.5, mc(0.15))); hy, hn, ht = P['head']; P['head'] = (hy, hn + 0.55 * u, ht); P['lean'] = P.get('lean', 0.0) - 0.12 * u
        return P
BOB = BobActor(LT.BOB, BOB_KEYS[:1], BOB_PATH, faces=[], seed=3)
def bob_faces(t):
    P = BOB.P(t); Q = goblin_q(LT.BOB, P, hat=HAT_Y); cq = clip_in_hand(P, 'l')
    if cq is not None: Q += tag(LT.clipboard(*cq), 'wood')
    X = {}
    if t >= T_CLICK - 0.6:
        g = P.get('_rgrip'); g = grip_pt(P, 'r', 0.04, 0.0) if g is None else np.asarray(g, float)
        d = nz(target_at(t) - g) if t >= T_CLICK - 0.3 else P['_rdir']; Q += flashlight(g, d); X['lamp'] = (g + d * 0.13, d)
    return Q, P, X
def lamp_on(t): return t >= T_CLICK
# ======================= the boss =======================
_B1 = min(5.4, V0 + 0.62 * (V1 - V0)); _B0 = _B1 - 3.6                            # through the wall; 11 Dec: keeps working when the voice slot is short
B_PATH = [(_B0, (-1.5, -1.6)), (_B1, (-1.5, 1.6)), (max(_B1 + 0.2, vi_(0.5)), (-1.5, 1.6)), (max(_B1 + 1.6, vi_(0.9)), (-1.0, 3.4)), (T0_ + 2.0, (-1.0, 3.4)), (M0_ + 0.2, (-1.4, 5.9))]
STRIDE_B = 0.94
def boss_path(t):
    p = B_PATH; dist = 0.0
    if t <= p[0][0]: return p[0][1], 0.0, False
    for (ta, a), (tb, b) in zip(p, p[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        if t < tb: u = seg01(t, ta, tb); return (lerp(a[0], b[0], u), lerp(a[1], b[1], u)), dist + L * u, L > 1e-3
        dist += L
    return p[-1][1], dist, False
def bstate(t):
    (x, z), dist, mv = boss_path(t); walk = dist * PI / STRIDE_B
    d = dict(base=(x, 0.0, z), yaw=0.0, rh=(0.92, 1.55, 0.2 + 0.1 * math.sin(walk)), lh=(-0.62, 1.95, -0.6), lean=0.06, head=0.0, walk=walk if mv else 0.0, sword='back')
    tgt = target_at(t); d['head'] = 0.6 * math.atan2(tgt[0] - x, tgt[2] - z) if t >= F0 else 0.15 * math.sin(t * 0.5)
    d['head'] = max(-0.9, min(0.9, d['head']))
    if t >= M0_ - 0.8:
        u = sm(seg01(t, M0_ - 0.8, mc(0.2))); d['lean'] = 0.06 - 0.3 * u; d['head'] *= (1 - u)
        d['lh'] = lerp3(d['lh'], (-0.62, 1.9, -0.62), u); d['rh'] = lerp3(d['rh'], (0.62, 1.9, -0.62), u)            # both hands on the back, leaning back to look up
    return d
def boss_faces(t):
    d = bstate(t); Q = boss_q(d['base'], d['yaw'], rh=d['rh'], lh=d['lh'], lean=d['lean'], head=d['head'], walk=d['walk'], sword='back')
    return Q, d
def shimmer(Q, t, col=(200, 170, 255)):
    out = []; k = 0
    for q in Q:
        for p in q['p']:
            if abs(p[2]) < 0.1 and abs(p[0]) > 0.6:
                k += 1
                if k % 3: continue
                s = 0.03 + 0.03 * hsh(k, int(t * 24)); c = np.array([p[0], p[1], 0.03])
                out.append(dict(quad([tuple(c + np.array([-s, 0, 0])), tuple(c + np.array([0, s, 0])), tuple(c + np.array([s, 0, 0])), tuple(c + np.array([0, -s, 0]))], col, True), wind=None))
    return out
# ======================= the villager =======================
def villager_faces(t):
    talk = 1.0 if DLG[0].t0 + 0.25 <= t < DLG[0].t_done else 0.0
    Q, P = tpose_villager(tuple(VILL_B), VILL_YAW, t, talk=talk)
    Q += mark(np.asarray(P['_head'], float) + np.array([0, 0.62, 0]), t)
    return Q, P

# ======================= camera =======================
SH_DOOR = shot((2.6, 1.6, 4.4), (-0.3, 1.4, 0.2), 76, rate=0.008, drift=0.05)
SH_WALK = shot((3.4, 2.0, 2.6), (-0.4, 1.0, 6.2), 78, rate=0.008, drift=0.05)
SH_EDGE = shot((1.6, 2.4, 1.8), (0.0, 0.2, 9.0), 80, rate=0.006, drift=0.05)
SH_DAG = shot((-0.6, 1.9, 5.6), (-5.2, 0.1, 10.4), 64, rate=0.01, drift=0.04)
SH_VIL = shot((0.9, 1.9, 4.6), (0.6, 0.8, 12.0), 62, rate=0.01, drift=0.04)
SH_CRA = shot((2.5, 1.6, 6.3), (5.7, 0.2, 10.0), 56, rate=0.01, drift=0.04)
SH_TP = shot((0.55, 1.35, 8.2), (0.6, 1.25, 12.2), 54, rate=0.012, drift=0.02)
SH_UP0 = shot((1.2, 1.2, 2.4), (-0.6, 2.0, 6.4), 72, rate=0.004, drift=0.03)
SH_UP = shot((1.4, 0.9, 1.4), (-0.2, 13.0, 34.0), 80, rate=0.006, drift=0.03)
CAM = CamPath([(0, 0, SH_DOOR), (2.8, vi_(0.45), SH_WALK), (vi_(0.6), vi_(0.95), SH_EDGE), (T_SPOT[0][0] - 0.3, T_SPOT[0][0] + 1.2, SH_DAG),
               (T_SPOT[1][0] - 0.1, T_SPOT[1][0] + 1.3, SH_VIL), (T_SPOT[2][0] - 0.1, T_SPOT[2][0] + 1.3, SH_CRA),
               (T0_ - 0.3, T0_ + 0.6, SH_TP), (M0_ - 0.3, mc(0.08), SH_UP0), (mc(0.15), mc(0.55), SH_UP)])

# ======================= render =======================
RND = Renderer(W, H, fog=DV.FOG)
STATIC = DV.static(); GRID = DV.grid(); STARS = DV.stars()
PILE = dagger_pile(PILE_C, 1.15, 1.0, 220, 4)
def lights(t, X):
    L = DV.lights(t, card=sm(seg01(t, M0_ - 1.0, mc(0.3))), door=sm(seg01(t, *T_DOOR)))
    if lamp_on(t) and 'lamp' in X:
        tgt = target_at(t); L.append((tuple(tgt + np.array([0, 0.8, 0]) - nz(tgt - X['lamp'][0]) * 1.2), (255, 246, 214), 3.2))
        L.append((tuple(X['lamp'][0] + X['lamp'][1] * 0.6), (255, 240, 200), 0.6))
    return L
def render3d(t):
    sh = CAM(t); BQ, bd = boss_faces(t); BobQ, BP, BX = bob_faces(t); VQ, VP = villager_faces(t)
    layers = [STARS + GRID, STATIC, DV.floaters(t), DV.door_glow(sm(seg01(t, *T_DOOR))), DV.memory_card(t, 0.6 + 0.4 * sm(seg01(t, M0_ - 1.0, mc(0.3)))),
              PILE, potion_crate(CRATE_C, CRATE_YAW, t), VQ, BQ, BobQ]
    if t < _B1 + 0.6: layers.append(shimmer(BQ, t))
    fr = Frame3D(RND, sh, layers, lights(t, BX), fog=(18, 70), ambient=0.22, world_uv=(1,))
    fr.BP, fr.bd, fr.BX, fr.VP = BP, bd, BX, VP
    return fr
CRATE_TEX = text_tex([('NEVER USED', (40, 26, 14), 2, 6), ('(X99)', (40, 26, 14), 2, 26)], (170, 46), bg=(206, 168, 112))
CARD_TEX = None
def card_tex():
    global CARD_TEX
    if CARD_TEX is None:
        im = Image.new('RGBA', (180, 150), (232, 232, 238, 255)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 179, 30], fill=(40, 40, 52, 255)); font.text(d, 'MEMORY CARD', (180 - font.width('MEMORY CARD', 2)) // 2, 9, (255, 255, 255), 2, None)
        for k, (s, sc) in enumerate((('SLOT 1', 2), ('15 BLOCKS', 2))): font.text(d, s, (180 - font.width(s, sc)) // 2, 52 + k * 30, (60, 60, 80), sc, None)
        d.rectangle([20, 118, 160, 128], fill=(60, 60, 80, 255))
        CARD_TEX = im
    return CARD_TEX
def beam(arr, fr, t):
    """the flashlight beam: a soft additive cone from the lamp to the lit spot (2D, full res)"""
    if not lamp_on(t) or 'lamp' not in fr.BX: return arr
    a = fr.proj(fr.BX['lamp'][0]); tgt = target_at(t); b = fr.proj(tgt)
    if a is None or b is None: return arr
    ax, ay = a[0] * S, a[1] * S; bx, by = b[0] * S, b[1] * S; L = math.hypot(bx - ax, by - ay)
    if L < 10: return arr
    k = 0.22 * sm(seg01(t, T_CLICK, T_CLICK + 0.1))
    yy, xx = np.mgrid[0:FH:4, 0:FW:4].astype(np.float32); dx, dy = (bx - ax) / L, (by - ay) / L
    u = ((xx - ax) * dx + (yy - ay) * dy) / L; v = np.abs(-(xx - ax) * dy + (yy - ay) * dx)
    wdt = 6 + u * 0.22 * L; m = np.clip(1 - v / np.maximum(wdt, 1), 0, 1) * np.clip(u * 4, 0, 1) * np.clip((1.15 - u) * 3, 0, 1)
    m = np.kron(m, np.ones((4, 4), np.float32))[:FH, :FW, None] * k
    return arr + np.array([255, 240, 200], np.float32) * m
def decals(arr, fr, t):
    arr = decal(arr, fr, crate_label(CRATE_C, CRATE_YAW), CRATE_TEX, kmin=0.6, front=hd.Ry(CRATE_YAW) @ np.array([0, 0, 1.0]))
    arr = decal(arr, fr, DV.card_label(), card_tex(), light=False, alpha=0.6 + 0.4 * sm(seg01(t, M0_ - 1.0, mc(0.3))))
    return arr
def card_glow(arr, fr, t):
    k = sm(seg01(t, M0_ - 1.0, mc(0.3)))
    if k <= 0: return arr
    p = fr.proj(DV.CARD_C)
    if p is None: return arr
    cx, cy = p[0] * S, p[1] * S; pulse = 0.75 + 0.25 * math.sin(t * 2.2)
    yy, xx = np.mgrid[0:FH:4, 0:FW:4].astype(np.float32); r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / FH
    g = np.clip(0.55 - r, 0, 1) ** 2 * 1.4 * k * pulse; g = np.kron(g, np.ones((4, 4), np.float32))[:FH, :FW, None]
    return arr + np.array([150, 160, 255], np.float32) * g
def ui(t, fr):
    cv = Canvas()
    for d in DLG: d.draw(cv, t)
    return cv
def frame_final(t):
    fr = render3d(t); arr = final_rgb(fr.img); arr = card_glow(arr, fr, t); arr = decals(arr, fr, t); arr = beam(arr, fr, t); arr = ui(t, fr).apply(arr)
    arr = fade(arr, max(1 - seg01(t, 0.0, 0.3), seg01(t, DUR - 0.3, DUR)))
    return arr
def qa_frame(t):
    fr = render3d(t); cv = ui(t, fr); d = fr.bd
    heads = [('bob', np.asarray(fr.BP['_head'], float), 0.14), ('boss', boss_head(d['base'], d['yaw'], d['lean'], d['head']), 0.42), ('villager', np.asarray(fr.VP['_head'], float), 0.14)]
    return fr, dict(heads=heads, boxes=cv.boxes, near=[('bob', goblin_q(LT.BOB, dict(fr.BP)))], near_min=0.6)

# ======================= audio =======================
def build_audio(path):
    m = Mix(DUR, TL.narr(), seed=6); tt = m.t; rng = np.random.default_rng(9)
    # bed: the void - low wind (slowly breathing filtered noise) + a deep hum
    wind = m.lowpass_long(rng.normal(0, 1, m.n), 80, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * tt) ** 2)
    m.bed += wind * 0.07 + np.sin(2 * np.pi * 41 * tt) * 0.02 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.11 * tt))
    # the door (a creak + the breakroom hum leaking out, fading as they walk away), the click
    m.creak(0.05, 0.7, 0.04, 300, 3); m.put('bed', np.sign(np.sin(2 * np.pi * 100 * m.T(8.0))) * 0.004 * np.clip(1 - m.T(8.0) / 8.0, 0, 1), 0.0, 1.0)
    m.tick(T_CLICK, 0.12, 2200); m.tick(T_CLICK + 0.03, 0.06, 1200)
    m.whoosh(_B0 + 1.6, 0.7, 0.06, 4, 200, 2400)                                     # the boss through the wall
    last = None
    for f in range(int(DUR * 48)):
        t0 = f / 48; _, dist, mv = boss_path(t0)
        if not mv: last = None; continue
        s_ = int(dist / STRIDE_B)
        if last is not None and s_ != last: m.thud(t0, 55, 0.14, 0.4)
        last = s_
    last = None
    for f in range(int(DUR * 48)):
        t0 = f / 48; _, _, ph, ww = BOB.walk.state(t0)
        if ph is None or ww < 0.3: last = None; continue
        s_ = int(ph / PI)
        if last is not None and s_ != last: m.nb(t0, 0.05, 300, 2500, 0.03, 5000 + f, shape=1)
        last = s_
    # each discovery: a soft low 'ding' (sting), the villager's quest blip loop, the crate's potion shimmer
    a, b = T_SPOT[0]; m.tone(a + 0.9, 57, 1.4, 0.03, 'tri', dec=2.0, buf='mus'); m.tone(a + 0.9, 69, 1.0, 0.015, 'sin', dec=2.5, buf='mus')
    # (Enes 11 Dec: the quest bip loop + crate sparkle under the villager / crate / NPC line removed - only the soft void wind there)
    for dl in DLG: m.dialog(dl, m=74, v=0.045)
    # the memory card: a nostalgic 8-bit pad + slow arpeggio
    m.pad(M0_ - 0.5, DUR, (57, 64, 69, 72), v=0.05)
    arp = [69, 72, 76, 81, 76, 72]
    for k, t0 in enumerate(np.arange(mc(0.1), DUR - 1.0, 0.32)): m.tone(t0, arp[k % 6], 0.3, 0.018, 'sq', duty=0.125, dec=4, buf='mus')
    m.put('fx', np.sin(2 * np.pi * 60 * m.T(DUR - mc(0.1))) * 0.02 * (0.5 + 0.5 * np.sin(2 * np.pi * 0.35 * m.T(DUR - mc(0.1)))), mc(0.1), 1.0)
    return m.save(path)

if __name__ == '__main__':
    run(sys.modules[__name__], 'dns3')
