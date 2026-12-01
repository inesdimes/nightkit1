"""Actor-vs-actor interpenetration check (1 Dec 2026, after Enes found Bram / Tam / the dragon walking through the sign and
each other in village_respawn v1). Voxelises every layer the script's world(t, cam, fov) returns (surface samples, `--vox` m
cells) and reports frames where two layers share more than `--min` cells. Layers bigger than `--big` m (sets, ground) are
skipped unless they are listed with --static (index into the layer list, e.g. the sign layer).

  python tools/qa/overlap_qa.py examples/village_respawn.py --static 2 --step 2 [--t0 0 --t1 99]
Prints one line per (scene, pair) window: time span, worst cell count, layer centres. Exit 1 when something overlaps."""
import os, sys, io, argparse, contextlib
import numpy as np
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scene_qa import load

def cells(Q, vox):
    pts = []
    for q in Q:
        if not q: continue
        P = np.asarray(q['p'], float)
        if len(P) < 3: continue
        a, b, c = P[0], P[1], P[2]; d = P[3] if len(P) > 3 else P[2]
        n = int(min(8, max(2, np.ceil(max(np.linalg.norm(b - a), np.linalg.norm(d - a), np.linalg.norm(c - b)) / vox) + 1)))
        u = np.linspace(0, 1, n)
        U, Vv = np.meshgrid(u, u); U = U.ravel()[:, None]; Vv = Vv.ravel()[:, None]
        pts.append((1 - U) * (1 - Vv) * a + U * (1 - Vv) * b + U * Vv * c + (1 - U) * Vv * d)
    if not pts: return set(), None
    X = np.concatenate(pts); k = np.floor(X / vox).astype(np.int64)
    return set(map(tuple, k)), (X.min(0), X.max(0))

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('script'); ap.add_argument('--step', type=int, default=2)
    ap.add_argument('--t0', type=float, default=0.0); ap.add_argument('--t1', type=float, default=1e9)
    ap.add_argument('--vox', type=float, default=0.06); ap.add_argument('--min', type=int, default=6); ap.add_argument('--big', type=float, default=14.0)
    ap.add_argument('--static', default='2'); ap.add_argument('--skip', default='0,1')
    a = ap.parse_args(); os.environ.pop('TEST', None)
    with contextlib.redirect_stdout(io.StringIO()): m = load(a.script)
    QA = m.QA; fps = QA['fps']; dur = min(QA['dur'], a.t1)
    static = {int(x) for x in a.static.split(',') if x}; skip = {int(x) for x in a.skip.split(',') if x}
    hits = {}
    f = int(round(a.t0 * fps))
    while f / fps < dur:
        t = f / fps; sc = m.scene(t); pos, tgt, fov = m.cam_shot(t)
        with contextlib.redirect_stdout(io.StringIO()): layers, _ = m.world(t, None, fov)
        C = []
        for i, Q in enumerate(layers):
            if i in skip: continue
            cs, bb = cells(Q, a.vox)
            if bb is None: continue
            if i not in static and max(bb[1] - bb[0]) > a.big: continue
            C.append((i, cs, bb))
        for x in range(len(C)):
            for y in range(x + 1, len(C)):
                i, ci, bi = C[x]; j, cj, bj = C[y]
                if np.any(bi[1] < bj[0]) or np.any(bj[1] < bi[0]): continue
                n = len(ci & cj)
                if n >= a.min:
                    key = (sc, i, j); h = hits.setdefault(key, [t, t, 0, (bi[0] + bi[1]) / 2, (bj[0] + bj[1]) / 2])
                    h[1] = t; h[2] = max(h[2], n)
        f += a.step
    for (sc, i, j), (ta, tb, n, ci, cj) in sorted(hits.items(), key=lambda kv: kv[1][0]):
        print(f'{sc:8s} {ta:6.2f}-{tb:6.2f}s (final {ta / 1.2:5.1f}-{tb / 1.2:5.1f})  layers {i}x{j}  cells {n:4d}  centres {np.round(ci, 1)} {np.round(cj, 1)}')
    print('overlap windows:', len(hits)); sys.exit(1 if hits else 0)

if __name__ == '__main__': main()
