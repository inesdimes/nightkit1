"""Props vs bodies for examples/monsters_level.py (v2, 30 Nov 2026 - Enes: 'the pot goes into Pip', 'ladle and pot go into each other',
'the dragon and the baby look mixed'). Every frame, no render:
  pot  vs Pip / the bully / the knight (vertices inside the pot's iron body)
  ladle vs pot (bowl + shaft samples inside the pot)
  KLANG contact: how far the ladle bowl is from the pot wall at each KLANG (should be ~0, i.e. touching)
  the tiny dragon vs the baby (vertex distance)
  python tools/qa/props_ml.py [--step 1] [--t0 0 --t1 99]"""
import os, sys, io, argparse, contextlib
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'examples'))
import numpy as np
ap = argparse.ArgumentParser(); ap.add_argument('--step', type=int, default=1); ap.add_argument('--t0', type=float, default=0.0); ap.add_argument('--t1', type=float, default=1e9)
a = ap.parse_args()
os.environ.pop('TEST', None)
with contextlib.redirect_stdout(io.StringIO()): import monsters_level as M
V = np.array
def verts(Q):
    out = [np.asarray(q['p'] if 'p' in q else q['pts'], float).reshape(-1, 3) for q in Q if q]
    return np.concatenate(out) if out else np.zeros((0, 3))
def in_pot(c, R, X, m=-0.01):
    L = (X - c) @ R; r = np.hypot(L[:, 0], L[:, 2]); y = L[:, 1]
    prof = np.interp(y, [0.0, 0.07, 0.18, 0.29, M.POT_H], [0.17, 0.24, M.POT_R, 0.24, 0.235])
    return (r < prof + m) & (y > 0.0 - m) & (y < M.POT_H + m)
hits = {}
def hit(name, t):
    hits.setdefault(name, []).append(t)
ts = [i / M.FPS for i in range(0, M.N, a.step) if a.t0 <= i / M.FPS <= a.t1]
kl = {}
for t in ts:
    with contextlib.redirect_stdout(io.StringIO()):
        C = M.cast(t); sc = M.scene(t)
        if sc == 'kitchen': continue
        potp = M.pot_place(C, t)
        if potp is not None and C['pot'] == 'held': M._HELD_MID[0] = tuple(potp[0] + potp[1] @ V((0, M.POT_H / 2, 0)))
        lq, bowl = M.ladle_faces(C, t, potp)
    if potp is not None:
        c, R, _ = potp
        for nm in ('pip', 'bully', 'knight'):
            Q = C[nm + '_q']
            if Q:
                X = verts(Q)
                if in_pot(c, R, X).sum() > 2: hit('pot in ' + nm, t)
        st = C['pot']
        if lq and not (isinstance(C['lad'], tuple) and C['lad'][0] in ('stir',)) and not (isinstance(C['lad'], tuple) and C['lad'][0] == 'pull' and C['lad'][2] == 0):
            X = verts(lq)
            if in_pot(c, R, X, m=-0.005).sum() > 0: hit('ladle in pot', t)
        for tk in (M.T_KL1, M.T_KL2, M.T_KL3):
            if abs(t - tk) < 0.5 / M.FPS + 1e-6 and bowl is not None:
                L = R.T @ (V(bowl) - c); r = np.hypot(L[0], L[2]); kl[round(tk, 2)] = (round(r - M.POT_R - 0.085, 3), round(L[1], 3), sc)
    if sc == 'baby' and C.get('dmini_q'):
        B = verts(C['baby_q']); D = verts(C['dmini_q'])
        if len(B) and len(D):
            d = np.min(np.linalg.norm(B[::3, None, :] - D[None, ::3, :], axis=2))
            if d < 0.03: hit('dragon touches baby', t)
for k, v in hits.items():
    seg = []; s0 = v[0]; pr = v[0]
    for x in v[1:]:
        if x - pr > 1.5 / M.FPS: seg.append((s0, pr)); s0 = x
        pr = x
    seg.append((s0, pr))
    print('%-22s %3d frames  ' % (k, len(v)) + '  '.join('%.2f-%.2f' % s for s in seg[:12]))
if not hits: print('no prop hits')
print('KLANG bowl gap to pot wall (m, bowl height in pot, scene):', kl)
