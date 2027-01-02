"""void_ep03_gatekeeper geometry check, every STEP-th frame (7 processes, chunks of 15 frames; FRAMES=a:b; SELFTEST=1) + the jump rule (head / wrists > 0.15 m per frame) on every frame:
swords / bow + arrow vs every other body, own head, booth, wall plane, floor; bodies vs each other, booth, ladder, rocks, wall plane, floor / plates."""
import os, sys, gc, contextlib
import numpy as np
from scipy.spatial import cKDTree
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path[:0] = [os.path.join(R, 'examples'), R]
import void_ep03_gatekeeper as M
IW = M.IW; ST = int(os.environ.get('STEP', '2')); out = {}; prev = {}
def hit(k, f, v): w = out.setdefault(k, [f, f, 0, 0.0]); w[1] = f; w[2] += 1; w[3] = max(w[3], v)
def verts(Q): return np.array([v for q in Q for v in q['p']], float).reshape(-1, 3)
def gap(A, B): return float(cKDTree(B).query(A)[0].min())
def seg(g, d, a_, b_, n=36): return np.asarray(g) + np.asarray(d) * np.linspace(a_, b_, n)[:, None]
X0, X1 = IW.BX - IW.BW, IW.BX + IW.BW
BOXES = [('counter', X0 - .09, X1 + .09, IW.COUNTER - .045, IW.COUNTER - .008, IW.BZ0 - .23, IW.BZ0 + .13), ('booth front', X0, X1, IW.FLOOR_B - .09, IW.COUNTER - .05, IW.BZ0 - .02, IW.BZ0 + .012), ('booth back', X0, X1, IW.FLOOR_B, IW.ROOF, IW.BZ1 - .02, IW.BZ1), ('ladder', X0 - .52, X0 - .06, 0, IW.FLOOR_B + .2, IW.BZ1 - .61, IW.BZ1 - .45)]
for px in (X0 + .05, X1 - .05): BOXES += [('booth post', px - .055, px + .055, 0, IW.ROOF, pz - .055, pz + .055) for pz in (IW.BZ0 + .05, IW.BZ1 - .05)]
BOXES += [('side wall', px - .02, px + .02, IW.FLOOR_B, IW.COUNTER - .05, IW.BZ0, IW.BZ1) for px in (X0, X1)] + [('rock', x - s * .8, x + s * .8, 0, .5 * s, z - s * .6, z + s * .6) for x, z, s in IW.ROCKS] + [('tree', x - .03 * h, x + .03 * h, 0, 2, z - .03 * h, z + .03 * h) for x, z, h, _ in IW.TREES]
def solid(p): return [(n, int(c)) for n, a, b, c0, c1, d, e in BOXES if (c := ((p[:, 0] > a) & (p[:, 0] < b) & (p[:, 1] > c0) & (p[:, 1] < c1) & (p[:, 2] > d) & (p[:, 2] < e)).sum()) > 0]
def floor(who, t): return IW.FLOOR_B if who == 'bob' else -9.0 if t >= M.T_LEAP[0] and who == 'vex' or t >= M.T_MJ and who == 'marrow' else 0.0
def scan(r):
    a, b = r; out.clear(); prev.clear(); gc.collect(); gc.disable()      # many small faces: the collector alone costs 15 %
    for f in range(max(0, a - 1), min(b, M.N)):
        t = f / 24.0; act = {}; full = f >= a and (f - a) % ST == 0; cm = contextlib.nullcontext() if full else M.nohead()          # jump-only frames need the joints, not the face meshes
        for nm, fn in M.JUMP_ACTORS().items():
            with cm: P = fn(t)
            act[nm] = P; J = None if P is None else {k: np.asarray(P[k], float).copy() for k in ('_head', '_rwrist', '_lwrist')}; ok = any(x <= t <= y + 1 / 24 for x, y in M.JUMP_ALLOW)
            if J and prev.get(nm) and not ok:
                for k in J:
                    d = float(np.linalg.norm(J[k] - prev[nm][k])); hit(f'JUMP {nm}{k}', f, d) if d > 0.15 else None
            prev[nm] = J
        if f < a or (f - a) % ST: continue
        body = {}; weap = {}; on = M.cast(t)
        if act['knight'] is not None: body['knight'] = verts(M.knight_faces(t)[0]); weap['knight'] = [('sword', seg(*act['knight']['_sw'], 0.10, 1.10))]
        if act['barnaby'] is not None: body['barnaby'] = verts(M.barnaby_faces(t)[0])
        if act['vex'] is not None:
            body['vex'] = verts(M.vex_faces(t)[0])
            if act['vex'].get('_sw') is not None: weap['vex'] = [('greatsword', seg(*act['vex']['_sw'], 0.25, M.SWORD_L))]
        if act['marrow'] is not None: q_, x_, _ = M.marrow_faces(t); body['marrow'] = verts(q_); weap['marrow'] = [('bow/arrow', verts(x_))]
        if act['bob'] is not None: q_, x_, _ = M.bob_faces(t); body['bob'] = verts(q_); weap['bob'] = [('mug/clipboard', verts(x_))]
        for who, WL in weap.items():
            for nm, bl in WL:
                for o, Q in body.items():
                    if o != who and (d := gap(bl, Q)) < 0.05: hit(f'{who} {nm} touches {o}', f, 0.05 - d)
                if nm not in ('bow/arrow', 'mug/clipboard'):
                    hc = np.asarray(act[who]['_head'], float); d = np.sqrt(((bl - hc) ** 2).sum(-1)).min(); lim = 0.19 if who == 'vex' else 0.15
                    if d < lim: hit(f'{who} {nm} in own head', f, lim - d)
                if bl[:, 1].min() < floor(who, t) - 0.03: hit(f'{who} {nm} in the floor', f, float(floor(who, t) - bl[:, 1].min()))
                for o, n_ in solid(bl): hit(f'{who} {nm} in the {o}', f, n_)
                if t < M.C5 and bl[:, 0].max() > 0.02: hit(f'{who} {nm} through the invisible wall', f, float(bl[:, 0].max()))
        W_ = [(w, n_, b_) for w, L in weap.items() for n_, b_ in L]
        for i, (w1, n1, b1) in enumerate(W_):
            for w2, n2, b2 in W_[i + 1:]:
                if (d := gap(b1, b2)) < 0.08: hit(f'{w1} {n1} x {w2} {n2}', f, 0.08 - d)
        N_ = list(body.items())
        for i, (w1, q1) in enumerate(N_):
            for w2, q2 in N_[i + 1:]:
                if (d := gap(q1[::2], q2[::2])) < 0.03: hit(f'{w1} touches {w2}', f, 0.03 - d)
            for o, n_ in solid(q1): hit(f'{w1} in the {o}', f, n_)
            if q1[:, 1].min() < floor(w1, t) - 0.03: hit(f'{w1} in the floor', f, float(floor(w1, t) - q1[:, 1].min()))
            if t < M.C5 and q1[:, 0].max() > 0.02: hit(f'{w1} through the invisible wall', f, float(q1[:, 0].max()))
    return r, {k: list(v) for k, v in out.items()}
if __name__ == '__main__':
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
