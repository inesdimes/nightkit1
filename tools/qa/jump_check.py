"""Joint-jump check for the sh_common Shorts (11 Dec 2026): head + both wrists of every main character, frame to frame.
Flags any joint that moves more than LIMIT metres in one frame (24 fps) outside the windows the episode marks as intended
(hidden cuts, a trip, a lid flying...). CLAUDE.md 7: "kafa/bilek sıçraması > ~0.15 m/kare yok".
    python tools/qa/jump_check.py prison_start | tavern_rats | escort_speed"""
import os, sys, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'examples')); sys.path.insert(0, ROOT)
import numpy as np
LIMIT = 0.15

def actors(mod_name, M):
    import loading_tips as LT
    from sh_common import knight_q, goblin_q
    if mod_name == 'prison_start':
        def kn(t): P = M.kstate(t); knight_q(P); return P
        def bob(t): P = M.bstate(t); goblin_q(LT.BOB, P); return P
        return {'knight': kn, 'bob': bob}, []
    if mod_name == 'tavern_rats':
        from assets.tavern_keeper import keeper
        def kn(t): P = M.kstate(t); knight_q(P); return P
        def inn(t):
            P, vis = M.istate(t)
            if not vis: return None
            keeper(P); return P
        def bob(t):
            Q, P = M.bob_faces(t); return P
        return {'knight': kn, 'innkeeper': inn, 'bob': bob}, [(M.T_DOWN - 0.05, M.T_DOWN + 0.05), (M.T_UP - 0.05, M.T_UP + 0.05)]
    if mod_name == 'escort_speed':
        from assets.escort_npc import escort_npc
        def kn(t): P = M.kstate(t); knight_q(P); return P
        def npc(t): P = M.nstate(t); escort_npc(P, t); return P
        return {'knight': kn, 'npc': npc}, []
    if hasattr(M, 'JUMP_ACTORS'):                                   # 13 Dec 2026: episodes declare their own (name -> fn(t) -> solved pose or None)
        return M.JUMP_ACTORS(), list(getattr(M, 'JUMP_ALLOW', []))
    raise SystemExit('unknown episode')

def main(name):
    M = importlib.import_module(name); fps = 24; acts, allow = actors(name, M)
    prev = {}; issues = []
    a_, b_ = (int(x) for x in os.environ.get('FRAMES', f'0:{M.N}').split(':'))         # 26 Dec 2026: FRAMES=a:b -> run ranges in parallel (overlap by 1 frame)
    for f in range(a_, min(b_, M.N)):
        t = f / fps
        for who, fn in acts.items():
            P = fn(t)
            if P is None: prev.pop(who, None); continue
            pts = {'head': np.asarray(P['_head'], float), 'rwrist': np.asarray(P['_rwrist'], float), 'lwrist': np.asarray(P['_lwrist'], float)}
            if who in prev and not any(a <= t <= b for a, b in allow):
                for j, p in pts.items():
                    d = float(np.linalg.norm(p - prev[who][j]))
                    if d > LIMIT: issues.append((round(t, 3), who, j, round(d, 3)))
            prev[who] = pts
    wins = {}
    for t, who, j, d in issues:
        key = (who, j); w = wins.setdefault(key, []);
        if not w or t - w[-1][1] > 0.1: w.append([t, t, d])
        else: w[-1][1] = t; w[-1][2] = max(w[-1][2], d)
    print(f'{name}: {len(issues)} jumps > {LIMIT} m/frame')
    for (who, j), ws in wins.items():
        for a, b, d in ws: print(f'  {who:10s} {j:7s} {a:6.2f}-{b:6.2f}s  max {d:.2f} m/frame')
    return issues

if __name__ == '__main__':
    main(sys.argv[1])
