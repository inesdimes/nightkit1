"""void_ep02_alliance geometry check, every STEP-th frame (7 processes, chunks of 15 frames; FRAMES=a:b; SELFTEST=1) + the jump rule (head / wrists > 0.15 m per frame) on every frame:
swords / bow + arrow vs every other body, own head, table, floor; bodies vs each other, table, door leaf, walls, floor."""
import os, sys, contextlib
import numpy as np
from scipy.spatial import cKDTree
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path[:0] = [os.path.join(R, 'examples'), R]
import void_ep02_alliance as M
RT = M.RT; ST = int(os.environ.get('STEP', '2')); out = {}; prev = {}
def hit(k, f, v): w = out.setdefault(k, [f, f, 0, 0.0]); w[1] = f; w[2] += 1; w[3] = max(w[3], v)
def verts(Q): return np.array([v for q in Q for v in q['p']], float).reshape(-1, 3)
def gap(A, B): return float(cKDTree(B).query(A)[0].min())
def seg(g, d, a_, b_, n=36): return np.asarray(g) + np.asarray(d) * np.linspace(a_, b_, n)[:, None]
def in_table(p, m=0.012): return (np.hypot(p[:, 0], p[:, 2]) < RT.T_R - m) & (p[:, 1] < RT.T_TOP - 0.006) & (p[:, 1] > RT.T_TOP - 0.07) | (np.hypot(p[:, 0], p[:, 2]) < 0.12) & (p[:, 1] < RT.T_TOP)
def scan(r):
    a, b = r; out.clear(); prev.clear()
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
        for who, WL in weap.items():
            for nm, bl in WL:
                for o, Q in body.items():
                    if o != who and (d := gap(bl, Q)) < 0.05: hit(f'{who} {nm} touches {o}', f, 0.05 - d)
                if nm != 'bow/arrow':
                    hc = np.asarray(act[who]['_head'], float); d = np.sqrt(((bl - hc) ** 2).sum(-1)).min(); lim = 0.19 if who == 'vex' else 0.15
                    if d < lim: hit(f'{who} {nm} in own head', f, lim - d)
                if bl[:, 1].min() < -0.03: hit(f'{who} {nm} in the floor', f, float(-bl[:, 1].min()))
                if (n_ := int(in_table(bl).sum())) > 0: hit(f'{who} {nm} in the table', f, n_)
                if bl[:, 2].max() > RT.ZB and not (who == "marrow" and bl[bl[:, 2] > RT.ZB][:, 0].max() < RT.DOOR[1]): hit(f'{who} {nm} in the back wall', f, float(bl[:, 2].max() - RT.ZB))
        W_ = [(w, n_, b_) for w, L in weap.items() for n_, b_ in L]
        for i, (w1, n1, b1) in enumerate(W_):
            for w2, n2, b2 in W_[i + 1:]:
                if (d := gap(b1, b2)) < 0.08: hit(f'{w1} {n1} x {w2} {n2}', f, 0.08 - d)
        N_ = list(body.items())
        for i, (w1, q1) in enumerate(N_):
            for w2, q2 in N_[i + 1:]:
                if (d := gap(q1[::2], q2[::2])) < 0.03: hit(f'{w1} touches {w2}', f, 0.03 - d)
            if (n_ := int(in_table(q1).sum())) > 0: hit(f'{w1} in the table', f, n_)
            if q1[:, 1].min() < -0.03: hit(f'{w1} in the floor', f, float(-q1[:, 1].min()))
            wall = (q1[:, 2] > RT.ZB - 0.02) & (q1[:, 2] < RT.ZB + 0.1) & ((q1[:, 0] < RT.DOOR[0]) | (q1[:, 0] > RT.DOOR[1]) | (q1[:, 1] > RT.DOOR[2]))
            if wall.sum() > 2: hit(f'{w1} in the back wall', f, int(wall.sum()))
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
