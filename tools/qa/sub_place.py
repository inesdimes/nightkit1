"""Word-pop subtitle height per narrator line (11 Dec 2026): for every placed line of an sh_common Short, sample its speech every --step s,
collect the face boxes and the other 2D boxes (qa_frame), and test candidate heights; prints the best height per line (no face, no 2D box,
above the bottom 15 % UI zone), nearest to the default 0.62. Paste the result into the episode's voice_subs(line_y=...).
    python tools/qa/sub_place.py examples/prison_start.py [--step 0.2]"""
import os, sys, argparse, importlib.util
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')); sys.path.insert(0, os.path.join(ROOT, 'examples')); sys.path.insert(0, ROOT)
ap = argparse.ArgumentParser(); ap.add_argument('script'); ap.add_argument('--step', type=float, default=0.2); ap.add_argument('--lines', help='only these ids (comma list); prints every candidate')
ap.add_argument('--table', action='store_true', help='per sample time: the clear heights (to split one line with [(from t, y), ...])')
a = ap.parse_args()
sys.argv = [sys.argv[0]]
spec = importlib.util.spec_from_file_location('ep', a.script); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
from sh_common import face_box, sub_box, _hit
CAND = [0.62, 0.66, 0.70, 0.74, 0.78, 0.56, 0.50, 0.44, 0.38, 0.32]
subs = m.SUBS; wp = getattr(subs, 'wp', subs); base_y = getattr(subs, 'y0', wp.y)
res = {}
for k, (lid, c0, c1, s0, s1) in enumerate(m.VOICE):
    if a.lines and lid not in a.lines.split(','): continue
    hits = {y: [] for y in CAND}; t = c0 + 0.05; t_end = m.VOICE[k + 1][1] - 0.15 if k + 1 < len(m.VOICE) else s1 + 0.3
    while t < t_end:
        wp.y = base_y; so = wp.at(t)
        if so:
            fr, info = m.qa_frame(t); im, (x0, y0) = so
            fb = [(w, face_box(fr, c, r)) for w, c, r in info['heads'] if fr.depth_ok(c, 1.15)]
            others = [(n, b) for n, b in info['boxes'] if b is not None and n != 'subtitle'] + [(f'{w} face', b) for w, b in fb if b is not None]
            h = im.height / m.FH; xa, xb = x0 / m.FW, (x0 + im.width) / m.FW
            for y in CAND:
                bx = (xa, y - h / 2, xb, y + h / 2)
                for n, b in others:
                    if _hit(bx, b): hits[y].append(f'{t:.2f} {n}')
                if bx[3] > 0.85: hits[y].append(f'{t:.2f} bottom zone')
            if a.table: print(f'   {t:6.2f}  clear: {" ".join(f"{y:.2f}" for y in CAND if not any(x.startswith(f"{t:.2f} ") for x in hits[y]))}', flush=True)
        t += a.step
    ok = [y for y in CAND if not hits[y]]
    best = ok[0] if ok else min(CAND, key=lambda y: len(hits[y]))
    res[lid] = best
    if a.lines:
        for y in CAND: print(f'   {y:.2f}: {len(hits[y])} hits {sorted(set(x.split(" ", 1)[1] for x in hits[y]))}')
    print(f'{lid:16s} {s0:6.2f}-{s1:6.2f}  best y {best:.2f}  ({len(hits[best])} hits)  0.62: {len(hits[0.62])} hits {sorted(set(x.split(" ", 1)[1] for x in hits[0.62]))}', flush=True)
print('line_y =', {k: v for k, v in res.items() if abs(v - 0.62) > 1e-6})
