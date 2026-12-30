"""npc_house_robbery geometry check, every STEP-th frame, + the jump_check.py rule (head / wrists > 0.15 m per frame) on every frame from the same solved poses (FRAMES=a:b ranges in parallel): blade x Tom / walls / furniture / floor, bodies x furniture / walls / each other."""
import os, sys
import numpy as np
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path[:0] = [os.path.join(R, 'examples'), R]
import npc_house_robbery as M
CC = M.CC; T = CC.TABLE; B = CC.BED; c = M.CH
BOX = {'table': (T[0], T[1], T[4] - 0.05, T[4], T[2], T[3]), 'chest': (c[0] - 0.40, c[0] + 0.40, 0, 0.40, c[2] - 0.25, c[2] + 0.25), 'bed': (B[0], B[1], 0, 0.5, B[2], B[3]), 'stand': (M.STAND[0] - 0.15, M.STAND[0] + 0.15, 0.1, 0.59, M.STAND[2] - 0.15, M.STAND[2] + 0.15)}
def hole(p): x, y = p[:, 0], p[:, 1]; d = CC.DOOR; w = CC.WIN; return ((x > d[0]) & (x < d[1]) & (y < d[2])) | ((x > w[0]) & (x < w[1]) & (y > w[2]) & (y < w[3]))
def inbox(p, b, m=0.015): return (p[:, 0] > b[0] + m) & (p[:, 0] < b[1] - m) & (p[:, 1] > b[2] + m) & (p[:, 1] < b[3] - m) & (p[:, 2] > b[4] + m) & (p[:, 2] < b[5] - m)
def verts(Q): return np.array([v for q in Q for v in q['p']], float).reshape(-1, 3)
a, b = (int(x) for x in os.environ.get('FRAMES', f'0:{M.N}').split(':')); out = {}
def hit(k, f, v): w = out.setdefault(k, [f, f, 0, 0.0]); w[1] = f; w[2] += 1; w[3] = max(w[3], v)
ST = int(os.environ.get('STEP', '2')); prev = {}
for f in range(max(0, a - 1), min(b, M.N)):
    t = f / 24.0
    for nm, fn in M.JUMP_ACTORS().items():
        P = fn(t); J = None if P is None else {k: np.asarray(P[k], float) for k in ('_head', '_rwrist', '_lwrist')}; ok = any(x <= t <= y + 1 / 24 for x, y in M.JUMP_ALLOW)
        if J and prev.get(nm) and not ok:
            for k in J:
                d = float(np.linalg.norm(J[k] - prev[nm][k])); hit(f'JUMP {nm}{k}', f, d) if d > 0.15 else None
        prev[nm] = J
    if f < a or (f - a) % ST: continue
    outside = M.T_OUT6 <= t < M.T_IN6; K = None; TQ = verts(M.tom_faces(t)[0]) if M.tom_on(t) else None; leaf = CC.DOOR_Z - 0.02
    if not outside:
        kq, _, P = M.knight_faces(t); K = verts(kq); s = P['_sw']
        if s is not None:
            u = np.linspace(0.08, M.BLADE, 28)[:, None]; bl = s[0] + s[1] * u
            for n, bx in BOX.items():
                h = inbox(bl, bx, 0.0)
                if h.any() and n != 'stand': hit('blade in ' + n, f, h.sum() * 0.036)
            wl = (bl[:, 2] > CC.ZB) & ~hole(bl); hit('blade in back wall', f, float((bl[wl, 2] - CC.ZB).max())) if wl.any() else None
            if t >= M.T_IN6 and (bl[:, 2] > leaf + 0.02).any(): hit('blade through door', f, float((bl[:, 2] - leaf).max()))
            if (bl[:, 1] < 0.0).any(): hit('blade in floor', f, float(-bl[:, 1].min()))
            if (bl[:, 1] > CC.HT).any(): hit('blade in ceiling', f, float(bl[:, 1].max() - CC.HT))
            if TQ is not None:
                d = np.sqrt(((bl[:, None] - TQ[None]) ** 2).sum(-1)).min()
                if d < 0.05: hit('blade in Tom', f, 0.05 - d)
            hc = np.asarray(P['_head'], float); d = np.sqrt(((bl - hc) ** 2).sum(-1)).min()
            if d < 0.12: hit('blade in own head', f, 0.12 - d)
        if TQ is not None:
            d = np.sqrt(((K[::3, None] - TQ[None, ::3]) ** 2).sum(-1)).min()
            if d < 0.03: hit('knight touches Tom', f, d)
    for nm, Q in (('knight', K), ('Tom', TQ)):
        if Q is None: continue
        for n, bx in BOX.items():
            h = inbox(Q, bx)
            if h.sum() > 2: hit(f'{nm} in {n}', f, float(h.sum()))
        wl = (Q[:, 2] > CC.ZB + 0.01) & (Q[:, 2] < CC.ZO - 0.01) & ~hole(Q)
        if wl.sum() > 2: hit(f'{nm} in the back wall', f, float(wl.sum()))
        if t >= M.T_SLAM and nm == 'knight' and (Q[:, 2] > leaf + 0.03).sum() > 2: hit('knight through door', f, float((Q[:, 2] - leaf).max()))
        if (Q[:, 1] < -0.05).any(): hit(f'{nm} in the floor', f, float(-Q[:, 1].min()))
for k, (x, y, n, v) in sorted(out.items(), key=lambda q: q[1][0]): print(f'{x / 24:6.2f}-{y / 24:6.2f}s {n:3d}x  {k}  ({v:.2f})')
print('range', a, b, 'windows', len(out))
