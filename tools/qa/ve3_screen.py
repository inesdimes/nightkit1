"""void_ep03_gatekeeper on-screen overlap check (what the 3D clipping check cannot see): weapons and hands that pass IN FRONT of a face, every STEP-th frame, 7 processes."""
import os, sys
import numpy as np
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path[:0] = [os.path.join(R, 'examples'), R]
import void_ep03_gatekeeper as M
def scan(r):
    out = []
    for f in range(r[0], r[1], int(os.environ.get('STEP', '3'))):
        t = f / 24; sh = M.cam_at(t); fr = M.Frame3D(M.RND, sh, [[], M.shadow(0, 5, 0.1, 0.1)], [], fog=M.IW.FOG_RANGE, ambient=0.4); cam = np.array(sh['cam']); A = {}; T = {}
        k_, x_, m_, b_, g_ = M.cast(t)
        if k_: P = M.knight_faces(t)[2]; A['knight'] = (P, 0.125); T['knight sword'] = (P['_sw'], 0.1, 1.1)
        if b_: A['barnaby'] = (M.barnaby_faces(t)[2], 0.115)
        if x_: P = M.vex_faces(t)[2]; A['vex'] = (P, 0.18); T['greatsword'] = (P['_sw'], -0.25, M.SWORD_L) if P['_sw'] else None
        if m_: A['marrow'] = (M.marrow_faces(t)[2], 0.12)
        if g_: A['bob'] = (M.bob_faces(t)[2], 0.10)
        S_ = [(n, np.asarray(v[0][0]) + np.asarray(v[0][1]) * np.linspace(v[1], v[2], 40)[:, None]) for n, v in T.items() if v]
        if m_: S_.append(('bow/arrow', np.array([v for q in M.marrow_faces(t)[1] for v in q['p']], float)))
        S_ += [(f'{n} {k} hand', (np.asarray(P[f'_{k}wrist'], float) + np.asarray(P.get(f'_{k}dir', (0, 0, 0)), float) * 0.07)[None]) for n, (P, _) in A.items() for k in 'rl']
        for who, (P, rad) in A.items():
            hc = np.asarray(P['_head'], float); fwd = P['_RH'] @ np.array([0, 0, 1.0]); face = hc + fwd * 0.08; dh = np.linalg.norm(face - cam); ph = fr.proj(tuple(face))
            if ph is None or not (0 < ph[0] < M.W and 0 < ph[1] < M.H) or fwd @ (cam - hc) < 0: continue          # off screen or facing away
            px = rad * fr.vi[7] / dh
            for n, Q in S_:
                k = 0
                for q in Q:
                    if np.linalg.norm(q - cam) > dh: continue
                    p = fr.proj(tuple(q)); k += p is not None and (p[0] - ph[0]) ** 2 + (p[1] - ph[1]) ** 2 < px * px
                if k: out.append((f, f'{n} over the {who} face'))
    return out
if __name__ == '__main__':
    from multiprocessing import Pool
    A_, B_ = (int(x) for x in os.environ.get('FRAMES', f'0:{M.N}').split(':')); B_ = min(B_, M.N)
    with Pool(int(os.environ.get('PROCS', '7'))) as p: L = sorted(x for o in p.imap_unordered(scan, [(k, min(k + 15, B_)) for k in range(A_, B_, 15)]) for x in o)
    W_ = {}
    for f, k in L:
        w = W_.setdefault(k, [])
        if w and f - w[-1][1] <= 6: w[-1][1] = f; w[-1][2] += 1
        else: w.append([f, f, 1])
    for k, w in W_.items():
        for a, b, n in w: print(f'{a / 24:6.2f}-{b / 24:6.2f}s {n:3d}x  {k}')
    print('checked', M.N, 'frames; overlap kinds', len(W_))
