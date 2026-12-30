"""VILLAGE SQUARE, CORRUPTED - the first set of THE UNRENDERED VOID (Insert Disc 2, 30 Dec 2026; void_ep01_silence).
Palette: sunlit golden-green (honey cobbles, golden-green grass, cream walls, thatch + orange roofs, bunting) cut in two by a pitch-black neon-wireframe Void
on the right. Cottage / tree / fountain / sky builders come from scenes/village_square.
World: floor y = 0, the camera side is z < 0 (looking +z: right = +x). Barnaby's stall at STALL (faces -z), the fountain at FOUNT, the notice board at BOARD.
    import scenes.void_series.village_square_corrupted as VQ
    path = VQ.path(adv)                         # the front in plan; adv > 0 = metres it still has to come (x shift); PATHS[name] for other beats
    st, dy, wires, deep = VQ.world(t, wall, stall_d=None, board_d=None)     # static layer (layer 0), dynamic faces, wire groups, deep wires
    VQ.lights(t)  VQ.AMBIENT  VQ.FOG / FOG_RANGE  VQ.BOARD_Q (text quad of the notice board)"""
import math
import numpy as np
from nightkit import hd, fx
from nightkit.textures import tag
from scenes import kit
from scenes.kit import box, q, shot
import scenes.village_square as VS
from assets.void_series import void_effect as VE
import assets.void_series.potion_stall as PS
PI = math.pi; V = np.array
NAME = 'village_square_corrupted'
PALETTE = 'sunlit golden-green village cut in two by a pitch-black neon-wireframe void'
COB = ((222, 194, 138), (206, 178, 122), (234, 208, 152), (198, 172, 122)); GRASS = ((150, 186, 72), (136, 172, 62), (166, 200, 84))
THATCH = (232, 182, 82); ORANGE = (226, 128, 58); FOG = (196, 222, 214); FOG_RANGE = (22.0, 80.0); AMBIENT = 0.36
STALL = V((0.80, 0.0, 1.62)); FOUNT = V((-1.75, 0.0, 8.3)); BOARD = V((0.30, 0.0, 5.35)); BOARD_W, BOARD_H, BOARD_Y = 1.92, 1.12, 1.80
PATHS = dict(base=[(3.4, -3.5), (2.25, 0.4), (1.75, 2.2), (1.10, 3.3), (1.05, 6.0), (1.15, 9.0), (1.6, 40.0)],
             board=[(3.0, -1.5), (2.2, 2.4), (1.55, 4.4), (1.22, 5.5), (1.02, 6.4), (0.9, 9.0), (1.2, 40.0)],
             arrive=[(2.9, 0.5), (2.0, 3.2), (1.45, 5.2), (0.75, 6.5), (-0.35, 7.25), (-1.3, 8.6), (-1.7, 12.0), (-1.7, 40.0)])
def path(adv=0.0, name='base'): return [(x + adv, z) for x, z in PATHS[name]]
def _hsh(i, j): v = math.sin(i * 12.9898 + j * 78.233) * 43758.5453; return v - math.floor(v)
def _move(Q, o):
    o = V(o, float)
    for f in Q: f['p'] = [tuple(np.asarray(p, float) + o) for p in f['p']]; f['c'] = np.asarray(f['c'], float) + o
    return Q
def _ground():
    def on(x, z): return math.hypot((x + 0.2) / 4.6, (z - 4.6) / 6.6) < 1.0 + 0.05 * math.sin(3 * x + 2 * z)
    Q = []
    for i in range(-10, 9):                                                      # fine cobbles where the action is
        for j in range(-6, 24): x, z = i * 0.5, j * 0.5; c = on(x + 0.25, z + 0.25); Q.append(q([(x, 0, z), (x, 0, z + 0.5), (x + 0.5, 0, z + 0.5), (x + 0.5, 0, z)], (COB if c else GRASS)[int(_hsh(i, j) * (4 if c else 3))], mat='stone' if c else 'grass'))
    for i in range(-14, 12):
        for j in range(-4, 20):
            x, z = i * 2.0, j * 2.0 - 1.0
            if -5.0 <= x < 4.5 and -3.0 <= z < 12.0: continue
            Q.append(q([(x, -0.01, z), (x, -0.01, z + 2), (x + 2, -0.01, z + 2), (x + 2, -0.01, z)], GRASS[int(_hsh(i, j + 40) * 3)], mat='grass'))
    return Q
def _bunting(a, b, n=11, sag=0.45):
    cols = ((232, 64, 58), (250, 206, 74), (60, 168, 158), (250, 244, 224)); a, b = V(a, float), V(b, float); Q = []; P = [a + (b - a) * u - V((0, sag * 4 * u * (1 - u), 0)) for u in np.linspace(0, 1, n + 1)]; s = hd.nz(b - a)
    for i in range(n):
        Q += hd.limb(tuple(P[i]), tuple(P[i + 1]), 0.012, 0.012, (120, 90, 60), n=4, m=1); m = (P[i] + P[i + 1]) / 2; f = hd.face([tuple(m - s * 0.13), tuple(m + s * 0.13), tuple(m - V((0, 0.30, 0)))], cols[i % 4])
        if f is not None: f['wind'] = None; f['mat'] = 'cloth'; Q.append(f)
    return Q
def _barrel(x, z, s=1.0):
    c = V((x, 0, z)); Q = tag(hd.lathe(c, np.eye(3), [(0.0, 0.0), (0.27 * s, 0.0), (0.32 * s, 0.36 * s), (0.27 * s, 0.74 * s), (0.0, 0.74 * s)], 10, (176, 118, 66)), 'wood')
    for y in (0.13, 0.58): Q += tag(hd.lathe(c + V((0, y * s, 0)), np.eye(3), [(0.302 * s, 0.0), (0.302 * s, 0.04)], 10, (92, 88, 92), cap0=False, cap1=False), 'metal')
    return Q
def board():
    x, _, z = BOARD; w, h, y = BOARD_W, BOARD_H, BOARD_Y; Q = []
    for s in (-1, 1): Q += box(x + s * (w / 2 + 0.07) - 0.06, x + s * (w / 2 + 0.07) + 0.06, 0, y + h + 0.16, z - 0.02, z + 0.10, (150, 96, 50), mat='wood')
    Q += box(x - w / 2 - 0.01, x + w / 2 + 0.01, y - 0.02, y + h + 0.02, z, z + 0.06, (188, 130, 72), mat='wood') + box(x - w / 2 - 0.22, x + w / 2 + 0.22, y + h + 0.14, y + h + 0.22, z - 0.20, z + 0.20, ORANGE, mat='wood')
    for s in (-1, 1): Q += box(x + s * 0.55 - 0.05, x + s * 0.55 + 0.05, y - 0.16, y - 0.02, z + 0.01, z + 0.05, (150, 96, 50), mat='wood')
    return Q
BOARD_Q = kit.plate_z(BOARD[0] - BOARD_W / 2, BOARD[0] + BOARD_W / 2, BOARD_Y, BOARD_Y + BOARD_H, BOARD[2] - 0.012, -1)
_C = {}
def _build():
    if _C: return _C
    Q = _ground()
    for x, z, yaw, w, d, h, roof in ((-6.6, 7.0, PI / 2 + 0.35, 4.2, 3.4, 2.8, ORANGE), (-5.6, 13.0, PI - 0.45, 4.4, 3.6, 2.9, THATCH), (-0.9, 15.6, PI, 4.6, 3.6, 3.0, (208, 78, 56)), (3.6, 14.4, PI + 0.35, 4.2, 3.4, 2.8, THATCH), (-7.2, 1.2, PI / 2, 4.2, 3.4, 2.8, THATCH), (5.2, 7.0, -PI / 2, 4.0, 3.4, 2.8, ORANGE)): Q += VS.cottage((x, 0, z), yaw, w, d, h, roof)
    Q += _move(VS.fountain(), FOUNT - VS.FC)
    for i, (x, z, s) in enumerate(((-4.2, 9.6, 1.0), (-3.3, 17.5, 1.3), (-8.8, 10.5, 1.3), (1.6, 18.5, 1.2), (-9.5, 4.5, 1.2))): Q += VS.tree((x, 0, z), s, seed=i)
    Q += _bunting((-3.7, 3.6, 7.4), (0.6, 3.9, 9.6)) + _bunting((-4.4, 3.3, 5.6), (-3.7, 3.6, 7.4), 4, 0.2) + _bunting((0.6, 3.9, 9.6), (3.4, 3.7, 10.5), 7)
    for x, z in ((-3.7, 7.4), (0.6, 9.6)): Q += box(x - 0.05, x + 0.05, 0, 3.9, z - 0.05, z + 0.05, (164, 108, 60), mat='wood')
    Q += _barrel(-2.75, 5.0) + _barrel(-3.35, 5.3, 0.9) + _barrel(-1.05, 2.05, 0.92)
    for x, z in ((-3.9, 6.4), (-4.3, 6.9)): Q += box(x - 0.4, x + 0.4, 0, 0.5, z - 0.28, z + 0.28, (240, 206, 96), mat='canvas')
    _C.update(st=Q, dead=VE.kill(Q), c=V([np.mean(f['p'], 0) for f in Q]), floor=V([max(p[1] for p in f['p']) < 0.02 for f in Q]), stall=PS.stall(STALL), board=board(), sky=_move(VS.sky(), (3, -1, 0)))
    _C['ghosts'] = [VE.ghost_house(c) for c in ((4.6, 6.5), (6.4, 12.0), (3.4, 15.0), (9.5, 8.0), (3.2, 22.0), (8.5, 18.0), (-0.6, 13.5), (0.8, 19.5))]; return _C
def world(t, wall, stall_d=None, board_d=None, band=0.85, show=('stall', 'board'), z_min=-9.0):
    """stall_d / board_d: x where the grey border runs through the prop (None = untouched); band = how far the grey reaches out of the front"""
    C = _build(); s = wall.side(C['c']); c = C['c']; j = 0.55 * VE.hsh(np.floor(c[:, 0] * 2), np.floor(c[:, 2] * 2), 3); st = []; W = []; hole = []
    far = c[:, 2] > z_min
    for i in np.where((s > -0.6) & far)[0]:
        if C['floor'][i] and s[i] < 0.10 + 0.55 * j[i] and c[i, 2] < 14: hole.append(C['st'][i]); continue                                              # cells that fell out: black, outlined
        st.append(C['dead'][i] if s[i] < band * (0.55 + j[i]) else C['st'][i])
    dy = list(C['sky']) + wall.faces(t)
    for f in hole: g = dict(f); g['col'] = VE.BLACK; g['emit'] = True; g['mat'] = None; g['nobias'] = True; st.append(g)
    if hole: e = VE.edges(hole, only_dead=False) + V((0, 0.006, 0)); W.append((e, V(VE.LINE, float) + (V(VE.LINE_B, float) - V(VE.LINE, float)) * (0.5 + 0.5 * np.sin(5 * t + 3 * e[:, 0, 0] + 2 * e[:, 0, 2]))[:, None]))
    for nm, d, x in (('stall', stall_d, STALL), ('board', board_d, BOARD)):
        if nm not in show: continue
        if d is None: st += C[nm]; continue
        Q, cut = VE.corrupt(C[nm], (1.0, 0.10, 0.0), d + 0.10 * 1.2); st += Q; k = 0.65 + 0.35 * math.sin(21 * t); W.append((cut, np.tile(V(VE.LINE_W, float) * k, (len(cut), 1)))); e = VE.edges([f for f in Q if f.get('dead')], 5); W.append(VE.wires(e, (72, 118, 98)))
    W.append(wall.wires(t)); mid = wall.P[min(3, len(wall.P) - 1)]
    a = FOUNT; r = math.sin(t)                                                       # the fountain still runs, petals drift, a butterfly pair
    for k in range(6):
        for i in range(4):
            aa = 2 * PI * k / 6 + 0.3; u = (t * 1.4 + i / 4 + k * 0.13) % 1.0; p = a + V(((0.1 + 0.5 * u) * math.sin(aa), 2.0 + 0.4 * u - 0.75 * u * u, (0.1 + 0.5 * u) * math.cos(aa))); dy += fx.cube(p, 0.035, (206, 246, 250))
    for k in range(22):
        u = (t * 0.11 + _hsh(k, 5)) % 1.0; p = V((-4.0 + 4.6 * _hsh(k, 6) + 0.9 * u + 0.15 * math.sin(2 * t + k), 3.4 - 3.3 * u, 6.4 + 5 * _hsh(k, 7)))
        if wall.side(p[None])[0] > 0.3: dy += fx.cube(p, 0.018, ((255, 214, 120), (255, 170, 190), (255, 250, 220))[k % 3])
    return st, dy, W, [VE.deep_grid(mid[0] + 5, mid[1] + 6, t, 18, -0.35, C['ghosts'])]
def lights(t): return [((-9.0, 12.0, -7.0), (255, 240, 204), 11.0), ((5.0, 7.0, -7.0), (222, 236, 226), 3.6), ((-3.0, 6.0, 7.0), (255, 236, 190), 3.6), ((0.0, 5.0, 13.0), (255, 240, 204), 3.4), ((-5.0, 5.0, 13.0), (255, 240, 204), 2.6)]
# the catalog renderer (tools/scene_catalog.py) knows only static / dynamic / lights: it gets the picture without the wire pass
def static(): return world(0.0, VE.Wall(path()), stall_d=0.8)[0]
def dynamic(t): return world(t, VE.Wall(path()))[1]
DECALS = []
CAMS = {'9x16': dict(hook=shot((0.0, 1.45, -1.75), (0.05, 1.25, 1.4), 52), square=shot((-0.9, 1.6, 2.35), (-0.35, 1.2, 6.0), 54), board=shot((-0.2, 1.9, 2.4), (0.2, 1.7, 5.3), 50)), '16x9': dict(wide=shot((-1.0, 2.2, -3.0), (0.0, 1.4, 7.0), 74))}
