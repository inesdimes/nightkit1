"""PUNCH - TRUE ENDING (Insert Disc 2, 16 Dec 2026): a wordless 16:9 PS1-style tribute film for Punch, the orphaned Japanese macaque of
Ichikawa City Zoo who carried an orange orangutan plush everywhere (Jul 2025 - 11 Dec 2026). 3:55, 1920x1080 (look B: 480x270 x4), 24 fps.

Acts (global seconds):  boot 0-10 (pte_2d.boot) | act 1 rain 10-50 (pte_act1) | act 2 warm days 50-115 (pte_act2) |
act 3 quiet sunset 115-165 (pte_act3) | act 4 insert disc 2 165-182 (pte_2d.disc2) | act 5 true ending + outro 182-235 (pte_act5).
Crossfades: boot->1 8.6-10.2, 1->2 49.0-51.0, 2->3 114.0-116.0, white->5 181.0-183.6 (act 3 ends in black by itself).
Music: audio/home_sweet_home_ps1.py (original PS1 SPU-style arrangement of Bishop's 1823 public-domain melody).

Run (repo root):  TEST=5,20,30 python examples/punch_true_ending.py   (sheet)  |  PART=a:b  |  PART=audio  |  PART=qa
Full render:      python tools/render_parts.py examples/punch_true_ending.py --prefix pte --audio pte.wav --out ../renders/punch_true_ending/x.mp4 --parts 8"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pte_common import *
import pte_2d as D2
import dns_common as DC
from dns_common import _hit

_MODS = {}
def act(name):
    if name not in _MODS: _MODS[name] = __import__(name)
    return _MODS[name]
XF = [('boot', 'pte_act1', 8.6, 10.2), ('pte_act1', 'pte_act2', 49.0, 51.0), ('pte_act2', 'pte_act3', 114.0, 116.0), ('disc2', 'pte_act5', 181.0, 183.6)]
SPAN = [('boot', 0.0, 8.6), ('pte_act1', 10.2, 49.0), ('pte_act2', 51.0, 114.0), ('pte_act3', 116.0, 165.0), ('disc2', 165.0, 181.0), ('pte_act5', 183.6, DUR + 1)]
def draw(name, t):
    if name == 'boot': return D2.boot(t)
    if name == 'disc2': return D2.disc2(t)
    return act(name).render(t)
def frame_final(t):
    for a, b, t0, t1 in XF:
        if t0 <= t < t1:
            u = sm(seg01(t, t0, t1)); A = draw(a, t); B = draw(b, t); return A * (1 - u) + B * u
    for nm, t0, t1 in SPAN:
        if t0 <= t < t1: return draw(nm, t)
    return np.zeros((FH, FW, 3), np.float32)
N = N
def qa_frame(t):
    for nm, t0, t1 in SPAN:
        if t0 <= t < t1 and nm.startswith('pte_act'): return act(nm).qa(t)
    for a, b, t0, t1 in XF:
        if t0 <= t < t1:
            nm = b if b.startswith('pte_act') else a
            if nm.startswith('pte_act'): return act(nm).qa(t)
    return None, None
def qa_run(step=6):
    issues = []
    for f in range(0, N, step):
        t = f / FPS; fr, info = qa_frame(t)
        if fr is None: continue
        for nm, b in info.get('boxes', []):
            for who, c, r in info.get('heads', []):
                if not fr.depth_ok(c, 1.15): continue
                fb = face_box(fr, c, r)
                if fb is not None and _hit(b, fb): issues.append((t, 'face', f'{nm} over {who}'))
        for who, Q in info.get('near', []):
            d = near_dist(fr, Q)
            if d < info.get('near_min', 0.25): issues.append((t, 'near', f'{who} {d:.2f} m from the lens'))
    w = {}
    for t, k, m in issues:
        e = w.setdefault((k, m.split(' ')[0] + m.split(' ')[-1] if k == 'near' else m), [t, t, 0, m]); e[1] = t; e[2] += 1
    for (k, _), (a, b, n_, m) in sorted(w.items(), key=lambda kv: kv[1][0]): print(f'{k:6s} {a:7.2f}-{b:7.2f}s {n_:4d} checks  {m}')
    print('QA issue windows:', len(w))
def build_audio(path):
    import pte_audio
    return pte_audio.build(path)
if __name__ == '__main__':
    if os.environ.get('PART') == 'qa': qa_run(int(os.environ.get('STEP', '6'))); sys.exit()
    DC.run(sys.modules[__name__], 'pte')
