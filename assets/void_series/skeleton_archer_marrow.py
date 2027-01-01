"""MARROW - the recurring skeleton archer of THE UNRENDERED VOID (Insert Disc 2, 1 Jan 2027; first in void_ep02_alliance). Ten years of tower duty, no pay.
Cracked iron guard helmet, tattered dark cape, wooden bow, and a back quiver with exactly 3 wooden arrows (the Void deleted the infinite ammo).
Built on the Skeleton Archer rig (examples/skeleton_archer_assets.py: IK, bones, bow).
    from assets.void_series.skeleton_archer_marrow import Marrow, marrow, quiver, arrow, bow, aim_pose
    perf = Marrow([(t, pose, blend), ...])         # pose = dict(rh, lh (chest frame: x right, y up from the hip, z forward), lean, crouch, head=(yaw, nod, tilt), osc)
    rig = perf.at(t, base, yaw, walk=None, stride=0.3, ww=1, rh_w=None, lh_w=None)     # rh_w / lh_w = world hand targets (bow, nock)
    Q = marrow(rig, jaw=0.06, drop=0.0, arrows=3, sway=0.0, eyes=1.0, back=True)       # drop 0..1: the jaw falls off its hinge; back=False: quiver not on the back
    quiver(c, axis, arrows=3, rattle=0.0)          # the quiver alone (held in the hand); c = its closed end
    grip, nock, aim = aim_pose(base, yaw, target)  # bow hand + string hand for a shot at target
rig carries '_head', '_RH', '_rwrist', '_lwrist', 'base', '_chest' like a body.Performer pose (QA tools use them)."""
import os, sys, math
import numpy as np
_EX = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'examples'))
if _EX not in sys.path: sys.path.insert(0, _EX)
import skeleton_archer_assets as SKA
from nightkit import hd
from nightkit.textures import tag
PI = math.pi; V = np.array
IRON = (118, 122, 134); IRON_D = (84, 88, 102); IRON_L = (156, 160, 170); RUST = (150, 92, 58); CAPE = (58, 48, 72); CAPE_D = (42, 35, 55); LEATHER = (128, 78, 46); LEATHER_D = (92, 54, 34); BRASS = (206, 160, 84)
WOOD = (186, 130, 78); WOOD_D = (140, 92, 54); FLETCH = (226, 66, 52); FLETCH_B = (244, 232, 204); STEEL = (196, 200, 210); DARK = (20, 16, 22)
def sm(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def hsh(i, s=0): v = math.sin(i * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
def _two(f, mat):
    if f is not None: f['wind'] = None; f['mat'] = mat
    return [f] if f is not None else []
# ======================= arrows, quiver, bow =======================
def arrow(tip, d, length=0.66):
    """a plain wooden arrow: iron head at tip, red + cream feathers"""
    tip = V(tip, float); d = hd.nz(d); R = SKA.axis_frame(d); x, y = R[:, 0], R[:, 1]; tail = tip - d * length
    Q = tag(hd.limb(tuple(tail), tuple(tip - d * 0.06), 0.011, 0.011, WOOD, n=5, m=1), 'wood') + tag(hd.limb(tuple(tip - d * 0.085), tuple(tip), 0.026, 0.002, STEEL, n=4, m=1), 'metal')
    for k, f in enumerate((x, -0.5 * x + 0.866 * y, -0.5 * x - 0.866 * y)): Q += _two(hd.face([tuple(tail + d * 0.015), tuple(tail + d * 0.045 + f * 0.050), tuple(tail + d * 0.145 + f * 0.040), tuple(tail + d * 0.175)], FLETCH if k else FLETCH_B), None)
    return Q
Q_LEN = 0.50
def quiver(c, axis, arrows=3, rattle=0.0, up=(0, 0, -1)):
    """leather tube, brass lip, dark inside; `arrows` arrows stand in it feathers out, spread like a fan so that they can be counted"""
    c = V(c, float); d = hd.nz(axis); R = SKA.axis_frame(d, up); x, y = R[:, 0], R[:, 1]; Q = []
    Q += tag(hd.limb(tuple(c), tuple(c + d * Q_LEN), 0.070, 0.092, LEATHER, n=10, m=3, cap1=False), 'leather')
    for a, r, col in ((0.03, 0.078, LEATHER_D), (0.25, 0.086, LEATHER_D)): Q += tag(hd.limb(tuple(c + d * (a - 0.018)), tuple(c + d * (a + 0.018)), r, r + 0.002, col, n=10, m=1), 'leather')
    Q += tag(hd.limb(tuple(c + d * (Q_LEN - 0.03)), tuple(c + d * (Q_LEN + 0.012)), 0.099, 0.103, BRASS, n=10, m=1, cap0=False, cap1=False), 'metal')
    P = [c + d * (Q_LEN + 0.004) + 0.094 * (x * math.cos(2 * PI * k / 10) + y * math.sin(2 * PI * k / 10)) for k in range(10)]; Q += _two(hd.face([tuple(p) for p in P], DARK), None)
    for k in range(arrows):
        o = (k - (arrows - 1) / 2) if arrows > 1 else 0.0; j = 0.045 * rattle * math.sin(2.1 * k + 40 * rattle * (1 + 0.3 * k)); e = hd.nz(d + x * (0.26 * o + 0.10 * j) + y * 0.05 * (1 - abs(o)))
        s = c + d * 0.20 + x * 0.022 * o; out = 0.60 + 0.030 * (k % 2) + j; Q += arrow(s, -e, out)                                                        # head down in the tube, feathers outside
    return Q
def bow(grip, aim, draw=0.0, up=(0, 1, 0)):
    Q = SKA.bow(grip, aim, draw, up=V(up, float)); tag(Q, 'wood')
    for q in Q:
        r, g, b = q['col']
        if r > 170 and g > 150 and b < 140 and r - b < 75: q['col'] = (226, 216, 190); q['mat'] = None                                                        # the string stays visible in the dark
        elif r > g > b and r - b > 50: q['col'] = tuple(int(min(255, c * 1.28)) for c in (r, g, b))
    return Q
# ======================= the skull =======================
def _skull(c, R, jaw, drop, eyes):
    Q = SKA.skull(c, R, jaw=jaw); n = len(Q) - 78; J = list(range(n, n + 6)) + [n + 6 + 12 * i + 6 + k for i in range(6) for k in range(6)]; L = lambda x, y, z: c + R @ V((x, y, z), float); tag(Q, 'bone')
    Q = [q for q in Q if not q.get('emit')]; off = len(Q) - 78; J = [j - n + off for j in J]
    if drop > 0:                                                                                                                                              # off the hinge: falls and swings on one side
        h = L(0.085, -0.071, -0.013); Rj = R @ hd.Rz(-0.62 * drop) @ hd.Rx(-0.35 * drop) @ R.T; dv = R @ V((0.0, -0.125 * drop, 0.045 * drop))
        for j in J: f = dict(Q[j]); f['p'] = [tuple(h + Rj @ (V(p, float) - h) + dv) for p in f['p']]; f['c'] = np.mean(f['p'], 0); f['n'] = Rj @ np.asarray(f['n'], float); Q[j] = f
    for s in (-1, 1):                                                                                                                                         # ember eyes under angry bone brows
        e = tuple(int(min(255, k * (0.45 + 0.55 * eyes))) for k in (255, 190, 70)); E = hd.bx(L(s * 0.053, 0.014, 0.103), R, (0.017, 0.015, 0.004), e) + hd.bx(L(s * 0.053, 0.014, 0.1055), R, (0.008, 0.007, 0.003), (255, 246, 200))
        for f in E: f['emit'] = True; f['mat'] = None
        Q += E + tag(hd.bx(L(s * 0.056, 0.049, 0.108), R @ hd.Rz(s * 0.34), (0.041, 0.010, 0.012), SKA.OLD_BONE), 'bone')
    return Q
def _helm(c, R):
    """iron guard helmet: dome, flared brim, rivets, one plate bent open along a long crack"""
    L = lambda x, y, z: c + R @ V((x, y, z), float); Q = []
    def chip(i, j, cl): return RUST if (i * 7 + j * 3) % 11 == 0 else IRON_L if j % 5 == 2 else IRON
    Q += tag(hd.ellip(L(0, 0.066, -0.012), R, (0.142, 0.118, 0.150), 14, 7, IRON, v1=0.52 * PI, closed=False, colfn=chip), 'metal')
    Q += tag(hd.limb(tuple(L(0, 0.056, -0.012)), tuple(L(0, 0.078, -0.012)), 0.172, 0.146, IRON_D, n=14, m=1, ref=tuple(R @ V((0, 0, 1.0))), cap0=False, cap1=False), 'metal')
    Q += tag(hd.limb(tuple(L(0, 0.050, -0.012)), tuple(L(0, 0.058, -0.012)), 0.174, 0.174, IRON_L, n=14, m=1, ref=tuple(R @ V((0, 0, 1.0))), cap0=False, cap1=False), 'metal')
    Q += tag(hd.bx(L(0, 0.186, -0.012), R, (0.016, 0.014, 0.090), IRON_D), 'metal')
    def on(a, h): r = math.sqrt(max(0.0, 1 - h * h)); return V((0.1445 * r * math.sin(a), 0.066 + 0.1205 * h, -0.012 + 0.1525 * r * math.cos(a)))                     # a point just above the dome (a = angle from the front)
    cr = [(0.34, 0.10), (0.52, 0.30), (0.30, 0.48), (0.50, 0.66), (0.22, 0.84), (0.05, 0.93)]
    for (a0, h0), (a1, h1) in zip(cr, cr[1:]): Q += [dict(f, mat=None) for f in hd.limb(tuple(L(*on(a0, h0))), tuple(L(*on(a1, h1))), 0.0085 if h0 < 0.5 else 0.0065, 0.006, DARK, n=4, m=1)]
    for (a0, h0), (a1, h1) in (((0.30, 0.48), (0.02, 0.40)), ((0.50, 0.66), (0.74, 0.62))): Q += [dict(f, mat=None) for f in hd.limb(tuple(L(*on(a0, h0))), tuple(L(*on(a1, h1))), 0.006, 0.003, DARK, n=4, m=1)]
    for a in (-1.25, -0.62, 1.05, 1.7, 2.6, -2.2): Q += tag(hd.ellip(L(*on(a, 0.10)), R, (0.011, 0.011, 0.011), 5, 3, BRASS), 'metal')
    return Q
# ======================= the cape =======================
def _cape(rig, sway, t):
    """a torn dark cloth from the shoulders: ragged hem, two holes, swings with `sway`"""
    c, R, root = rig['hip'], rig['chest'], rig['root']; nu, nv = 10, 8; G = []; top = c + R @ V((0, 0.56, -0.05))
    for j in range(nv + 1):
        v = j / nv; row = []
        for i in range(nu + 1):
            u = 2 * i / nu - 1; ln = 0.98 + 0.20 * hsh(i, 4) - 0.16 * hsh(i, 9) * (i % 2); w = 0.205 + 0.10 * v; yy = ln * v; fold = 0.022 * math.sin(4.5 * u + 0.8) * v
            a = c + R @ V((u * w, 0.575 - 0.03 * abs(u) - yy, -0.070 - 0.055 * (1 - u * u))); g = V((a[0], top[1] - yy, a[2])); lag = root @ V((0.05 * sway * v * math.sin(2.2 * t + u), 0, -(0.05 + 0.20 * max(0, sway) * v + 0.06 * v + fold + 0.012 * math.sin(3.1 * t + 3 * u) * v)))
            b = a + lag; lo = (b - c) @ R                                                                                                                       # hangs straight down when he leans forward, never in front of the spine
            if lo[2] > -0.115 and v > 0.1: b = b + R[:, 2] * (-0.115 - lo[2])
            row.append(b + 0 * g)
        G.append(row)
    Q = []
    for j in range(nv):
        for i in range(nu):
            if (j == nv - 1 and hsh(i, 21) < 0.45) or (j == nv - 2 and hsh(i, 22) < 0.14) or (i, j) in ((3, 4), (7, 5)): continue                               # rags + holes
            f = hd.face([tuple(G[j][i]), tuple(G[j][i + 1]), tuple(G[j + 1][i + 1]), tuple(G[j + 1][i])], CAPE if (i + j // 3) % 2 else CAPE_D); Q += _two(f, 'cloth')
    for s in (-1, 1): Q += tag(hd.limb(tuple(c + R @ V((s * 0.215, 0.565, -0.060))), tuple(c + R @ V((s * 0.05, 0.560, 0.075))), 0.030, 0.022, CAPE, n=6, m=1), 'cloth')     # the collar roll, closed with a brass pin
    return Q + tag(hd.ellip(c + R @ V((0, 0.556, 0.082)), R, (0.026, 0.026, 0.014), 7, 4, BRASS), 'metal')
# ======================= body =======================
Q_BACK, Q_AXIS = V((0.085, 0.13, -0.295)), V((0.34, 0.93, -0.06))                                                                                                # the quiver on his back (chest frame)
def marrow(rig, jaw=0.06, drop=0.0, arrows=3, sway=0.0, eyes=1.0, back=True, rattle=0.0, t=0.0):
    parts = SKA.archer_parts(rig, removed=('quiver', 'pauldron', 'head'), jaw=jaw); Q = tag([q for v in parts.values() for q in v], 'bone'); hc, RH = np.asarray(rig['head'], float), rig['head_frame']
    for q in Q:
        r, g, b = q['col']
        if r > 1.5 * b and g < 80: q['col'] = CAPE; q['mat'] = 'cloth'                                                                                        # wine sash and strap -> dark cloth
    Q += _skull(hc, RH, jaw, drop, eyes) + _helm(hc, RH) + _cape(rig, sway, t)
    if back: Q += quiver(rig['hip'] + rig['chest'] @ Q_BACK, rig['chest'] @ Q_AXIS, arrows, rattle, up=rig['chest'] @ V((0, 0, -1.0)))
    return Q
def chest_pt(rig, p): return rig['hip'] + rig['chest'] @ V(p, float)
REST = dict(rh=(0.30, 0.02, 0.10), lh=(-0.30, 0.02, 0.10), lean=0.04, crouch=0.02, head=(0.0, 0.0, 0.0))
class Marrow:
    """keyframed poses with soft blends; every pose breathes: bones never stand still"""
    def __init__(self, keys, seed=0): self.k = [(k[0], dict(REST, **k[1]), k[2] if len(k) > 2 else 0.35) for k in keys]; self.seed = seed
    def pose(self, t):
        i = max([j for j, k in enumerate(self.k) if k[0] <= t] or [0]); t0, B, bl = self.k[i]; u = sm((t - t0) / bl) if bl > 0 else 1.0; A = self._st(i - 1, t0) if i else B; out = {}
        for c in ('rh', 'lh', 'head'): out[c] = V(A[c], float) * (1 - u) + V(B[c], float) * u
        for c in ('lean', 'crouch'): out[c] = A[c] * (1 - u) + B[c] * u
        for c in ('rh', 'lh'): d = float(np.linalg.norm(V(B[c], float) - V(A[c], float))); out[c] = out[c] + V((0, 0, 0.18 * min(1.0, d / 0.5))) * math.sin(PI * u) ** 2        # hands travel in front of the ribs
        for K_, w in ((B, sm((t - t0) / 0.3)), (A, 1 - sm((t - t0) / 0.3))) if i else ((B, 1.0),):
            for c, idx, amp, hz in K_.get('osc', ()):
                v = amp * w * math.sin(2 * PI * hz * t + self.seed)
                if idx is None: out[c] = out[c] + v
                else: out[c][idx] += v
        out['lean'] += 0.010 * math.sin(2 * PI * t / 2.9 + self.seed); out['head'][2] += 0.018 * math.sin(2 * PI * t / 2.3 + 1 + self.seed); return out
    def _st(self, i, t):
        if i <= 0: return self.k[max(0, i)][1]
        t0, B, bl = self.k[i]; u = sm((t - t0) / bl) if bl > 0 else 1.0; A = self._st(i - 1, t0); return dict(B, **{c: tuple(V(A[c], float) * (1 - u) + V(B[c], float) * u) for c in ('rh', 'lh', 'head')}, **{c: A[c] * (1 - u) + B[c] * u for c in ('lean', 'crouch')})
    def at(self, t, base, yaw, walk=None, stride=0.30, ww=1.0, rh_w=None, lh_w=None, extra=None):
        p = self.pose(t); p.update(extra or {}); base = V((base[0], 0.0, base[-1]), float); R0 = hd.Ry(yaw); bob = 0.0; ft = {}
        if walk is not None:
            feet, bob = hd.walk_cycle(walk, stride, 0.11)
            for key, s, (fz, up) in (('r', 1, feet[0]), ('l', -1, feet[1])): st = V((s * 0.17, 0.075, -s * 0.10)); wk = V((s * 0.12, 0.075 + up, 0.02 + fz)); ft[key] = base + R0 @ (st * (1 - ww) + wk * ww)
        else: ft = {k: base + R0 @ V((s * 0.17, 0.075, -s * 0.10)) for k, s in (('r', 1), ('l', -1))}
        cr = 0.03 + p['crouch'] - bob * ww; chest = R0 @ hd.Rx(p['lean']); hip = base + V((0, 0.91 - cr, 0)); W_ = lambda q: hip + chest @ V(q, float)
        rig = SKA.archer_rig(base, yaw, lean=p['lean'], crouch=cr, right_hand=W_(p['rh']) if rh_w is None else rh_w, left_hand=W_(p['lh']) if lh_w is None else lh_w, right_foot=ft['r'], left_foot=ft['l'])
        h = p['head']; rig['head_frame'] = chest @ hd.Ry(float(h[0])) @ hd.Rx(-float(h[1])) @ hd.Rz(float(h[2])); rig.update(_head=rig['head'], _RH=rig['head_frame'], _rwrist=rig['r']['wrist'], _lwrist=rig['l']['wrist'], _chest=W_((0, 0.4, 0)), yaw=yaw); return rig
def aim_pose(base, yaw, target, draw=0.7, lean=0.03, crouch=0.05, reach=0.56):
    """a shot at target: bow hand straight out from the left shoulder, string hand on the nock; the arrow line stays outside the ribs"""
    base = V((base[0], 0.0, base[-1]), float); chest = hd.Ry(yaw) @ hd.Rx(lean); sh = base + V((0, 0.88 - crouch, 0)) + chest @ V((-0.23, 0.55, 0)); aim = hd.nz(V(target, float) - sh); grip = sh + aim * reach; return grip, SKA.bow_nock(grip, aim, draw), aim
