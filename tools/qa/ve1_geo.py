"""void_ep01_silence geometry check, every STEP-th frame (7 processes, chunks of 15 frames; FRAMES=a:b; SELFTEST=1) + the jump rule (head / wrists > 0.15 m per frame) on every frame:
swords / broom vs every other body, vs their own head, vs the floor; bodies vs each other, vs the living side of the void wall, stall, board post, floor."""
import os, sys
import numpy as np
from scipy.spatial import cKDTree
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path[:0] = [os.path.join(R, 'examples'), R]
import void_ep01_silence as M
VQ = M.VQ; ST = int(os.environ.get('STEP', '2')); out = {}; prev = {}
def hit(k, f, v): w = out.setdefault(k, [f, f, 0, 0.0]); w[1] = f; w[2] += 1; w[3] = max(w[3], v)
def verts(Q): return np.array([v for q in Q for v in q['p']], float).reshape(-1, 3)
def gap(A, B): return float(cKDTree(B).query(A)[0].min())
def seg(g, d, a_, b_, n=36): return np.asarray(g) + np.asarray(d) * np.linspace(a_, b_, n)[:, None]
s = VQ.STALL; PS = VQ.PS; STALL = (s[0] - PS.W / 2, s[0] + PS.W / 2, 0, PS.TOP, s[2] - PS.D / 2, s[2] + PS.D / 2)
def inbox(p, q, m=0.015): return (p[:, 0] > q[0] + m) & (p[:, 0] < q[1] - m) & (p[:, 1] > q[2] + m) & (p[:, 1] < q[3] - m) & (p[:, 2] > q[4] + m) & (p[:, 2] < q[5] - m)
def scan(r):
    a, b = r; out.clear(); prev.clear()
    for f in range(max(0, a - 1), min(b, M.N)):
        t = f / 24.0; act = {}
        for nm, fn in M.JUMP_ACTORS().items():
            P = fn(t); act[nm] = P; J = None if P is None else {k: np.asarray(P[k], float).copy() for k in ('_head', '_rwrist', '_lwrist')}; ok = any(x <= t <= y + 1 / 24 for x, y in M.JUMP_ALLOW)
            if J and prev.get(nm) and not ok:
                for k in J:
                    d = float(np.linalg.norm(J[k] - prev[nm][k])); hit(f'JUMP {nm}{k}', f, d) if d > 0.15 else None
            prev[nm] = J
        if f < a or (f - a) % ST: continue
        body = {}; weap = {}
        if act['knight'] is not None:
            body['knight'] = verts(M.knight_faces(t)[0])
            if act['knight'].get('_sw') is not None: weap['knight'] = ('sword', seg(*act['knight']['_sw'], 0.10, 1.10))
        if act['barnaby'] is not None:
            body['barnaby'] = verts(M.barnaby_faces(t)[0])
            if act['barnaby'].get('_br') is not None: weap['barnaby'] = ('broom', seg(*act['barnaby']['_br'], -0.42, 0.98))
        if act['villager'] is not None: body['villager'] = verts(M.villager_faces(t)[0])
        if act['vex'] is not None: body['vex'] = verts(M.vex_faces(t)[0]); weap['vex'] = ('greatsword', seg(*act['vex']['_sw'], 0.25, M.SWORD_L))
        for who, (nm, bl) in weap.items():
            for o, Q in body.items():
                if o != who and (d := gap(bl, Q)) < 0.06: hit(f'{who} {nm} touches {o}', f, 0.06 - d)
            hc = np.asarray(act[who]['_head'], float); d = np.sqrt(((bl - hc) ** 2).sum(-1)).min(); lim = 0.19 if who == 'vex' else 0.15
            if d < lim: hit(f'{who} {nm} in own head', f, lim - d)
            y = bl[:, 1].min()
            if y < (-0.30 if who == 'vex' and t >= M.T_PLANT - 0.05 else -0.03): hit(f'{who} {nm} in the floor', f, float(-y))
        W_ = list(weap.items())
        for i, (w1, (n1, b1)) in enumerate(W_):
            for w2, (n2, b2) in W_[i + 1:]:
                if (d := gap(b1, b2)) < 0.12: hit(f'{w1} {n1} x {w2} {n2}', f, 0.12 - d)
        N_ = list(body.items()); wall = M.wall_at(t)
        for i, (w1, q1) in enumerate(N_):
            for w2, q2 in N_[i + 1:]:
                if (d := gap(q1[::2], q2[::2])) < 0.03: hit(f'{w1} touches {w2}', f, 0.03 - d)
            if t < M.T_C2 and inbox(q1, STALL).sum() > 2: hit(f'{w1} in the stall', f, float(inbox(q1, STALL).sum()))
            if w1 != 'vex' and (sd := wall.side(q1[::5]).min()) < 0.12: hit(f'{w1} in the void wall', f, 0.12 - sd)
            if q1[:, 1].min() < -0.03: hit(f'{w1} in the floor', f, float(-q1[:, 1].min()))
    return r, {k: list(v) for k, v in out.items()}
def selftest():
    """the episode's fast face builder against the original one, on real frames"""
    worst = 0.0; n = 0; H = M.hd
    for t in (1.0, 12.0, 23.0):
        res = []
        for q_, f_ in ((M._fast_quad, M._fast_face), (M._slow_quad, M._slow_face)):
            H.quad, H.face = q_, f_; [c.clear() for c in (M._KC, M._BC, M._XC)]; res.append(M.knight_faces(t)[0] + (M.barnaby_faces(t)[0] if M.b_on(t) else []) + (M.vex_faces(t)[0] if M.x_on(t) else []))
        A, B = res; assert len(A) == len(B); n += len(A)
        for x, y in zip(A, B): assert x['col'] == y['col'] and x.get('mat') == y.get('mat') and x.get('wind') == y.get('wind'); worst = max(worst, np.abs(np.array(x['p']) - np.array(y['p'])).max(), np.abs(x['n'] - y['n']).max(), np.abs(x['c'] - y['c']).max())
    print(f'selftest: {n} faces, same colours / materials / winding, largest difference {worst:.1e}')
if __name__ == '__main__':
    if os.environ.get('SELFTEST'): selftest(); sys.exit()
    from multiprocessing import Pool
    a, b = (int(x) for x in os.environ.get('FRAMES', f'0:{M.N}').split(':')); R_ = [(k, min(k + 15, b)) for k in range(a, b, 15)]; tot = {}; seen = 0
    with Pool(int(os.environ.get('PROCS', '7'))) as p:
        for (x, y), o in p.imap_unordered(scan, R_):
            seen += y - x
            for k, (f0, f1, n, v) in o.items(): tot.setdefault(k, []).append([f0, f1, n, v])
    for k, L in sorted(tot.items(), key=lambda q: min(q[1])[0]):
        L.sort(); m = [L[0]]
        for f0, f1, n, v in L[1:]:
            if f0 - m[-1][1] <= 6: m[-1][1] = f1; m[-1][2] += n; m[-1][3] = max(m[-1][3], v)
            else: m.append([f0, f1, n, v])
        for f0, f1, n, v in m: print(f'{f0 / 24:6.2f}-{f1 / 24:6.2f}s {n:3d}x  {k}  ({v:.2f})')
    print(f'frames covered {seen} of {b - a}, issue kinds {len(tot)}')
