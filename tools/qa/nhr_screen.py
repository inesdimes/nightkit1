"""npc_house_robbery v2: on-screen clearance knight / blade vs Tom (T=a:b seconds): gap = Tom's torso left edge - knight's torso right edge (px of 1080), blade px inside Tom's head box."""
import os, sys
import numpy as np
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path[:0] = [os.path.join(R, 'examples'), R]
import npc_house_robbery as M
a, b = (float(x) for x in os.environ.get('T', '4.5:6.55').split(':')); worst = 9e9; hits = own = 0
for f in range(int(np.ceil(a * 24)), int(b * 24) + 1):
    t = f / 24; fr = M.Frame3D(M.RND, M.cam_at(t), [[], M.stand_q()], M.CC.lights(t, 1.0), fog=M.CC.FOG_RANGE, ambient=M.CC.AMBIENT); KQ, KX, KP = M.knight_faces(t); TQ, TX, TP = M.tom_faces(t)
    pr = lambda p: np.array(fr.proj(tuple(p))[:2]) * M.S
    # torso = every vertex within 0.20 m of the pelvis-chest line
    def torso(Q, P):
        p0, p1 = np.asarray(P['_pel'], float), np.asarray(P['_chest'], float); v = np.array([x for q in Q for x in q['p']], float); d = p1 - p0; u = np.clip(((v - p0) @ d) / (d @ d), 0, 1); return np.array([pr(x) for x in v[np.linalg.norm(v - p0 - u[:, None] * d, axis=1) < 0.20][::5]])
    k, m = torso(KQ, KP), torso(TQ, TP); gap = m[:, 0].min() - k[:, 0].max(); g, d = KP['_sw']; bl = np.array([pr(g + d * u) for u in np.linspace(0, M.BLADE, 40)]); hc = pr(M.head_c(TP)); r = 0.17 * abs(pr(M.head_c(TP) + M.V((1, 0, 0)))[0] - hc[0])
    hh = pr(M.head_c(KP)); n = int((np.linalg.norm(bl - hc, axis=1) < r).sum()); worst = min(worst, gap); hits += n; o = int((np.linalg.norm(bl - hh, axis=1) < 0.12 * r / 0.17).sum()); own += o
    if f % 4 == 0 or n or gap < 40: print(f'{t:5.2f} torso gap {gap:6.0f} px  head gap {hc[0] - hh[0]:5.0f}  blade max x {bl[:, 0].max():5.0f} (Tom head {hc[0] - r:4.0f}-{hc[0] + r:4.0f})  blade in Tom {n} own {o}')
print('worst torso gap', round(worst), 'px, blade points inside Tom head', hits, '; inside his own head', own)
