"""PS1 FIREFLIES - soft golden pixel particles (Insert Disc 2, 16 Dec 2026; punch_true_ending).
Each firefly = a tiny emissive diamond in 3D (the pixel core, z-buffered like the set) + a soft additive glow drawn at full resolution
by the episode (examples/pte_common.glow). Brightness pulses slowly so they read as alive, never as static dots.

    from assets.ps1_fireflies import Swarm, one
    sw = Swarm(n, centre, spread=(sx, sy, sz), seed=0, mode='drift' | 'rise', speed=1.0)
    sw.points(t) -> [(pos, brightness 0..1)]      sw.faces(t, size=0.012) -> emissive quads      sw.glows(t, r=0.05) -> glow list
    one(p, b, size) -> faces of a single firefly at p (paths written by hand in the act)"""
import math
import numpy as np
from nightkit.engine import quad

PI = math.pi
CORE = (255, 236, 150); GLOW = (255, 200, 90)

def one(p, b=1.0, size=0.012, col=CORE):
    p = np.asarray(p, float); s = size * (0.7 + 0.3 * b); c = tuple(int(255 - (255 - x) * (1 - b) * 0.5) for x in col)
    f = quad([tuple(p + (-s, 0, 0)), tuple(p + (0, s, 0)), tuple(p + (s, 0, 0)), tuple(p + (0, -s, 0))], c, True); f['wind'] = None; f['mat'] = None
    g = quad([tuple(p + (0, 0, -s)), tuple(p + (0, s, 0)), tuple(p + (0, 0, s)), tuple(p + (0, -s, 0))], c, True); g['wind'] = None; g['mat'] = None
    return [f, g]
class Swarm:
    def __init__(self, n, centre, spread=(1.0, 0.6, 1.0), seed=0, mode='drift', speed=1.0, height=2.5):
        r = np.random.default_rng(seed); self.n = n; self.c = np.asarray(centre, float); self.sp = np.asarray(spread, float)
        self.ph = r.uniform(0, 2 * PI, (n, 6)); self.fr = r.uniform(0.15, 0.45, (n, 3)) * speed; self.pulse = r.uniform(0.6, 1.4, n)
        self.off = r.uniform(-1, 1, (n, 3)); self.mode = mode; self.h = height; self.rise = r.uniform(0.0, 1.0, n); self.speed = speed
    def points(self, t):
        out = []
        for i in range(self.n):
            ph, fr, o = self.ph[i], self.fr[i], self.off[i]
            if self.mode == 'rise':                                                  # spiral slowly upwards round the centre, loop
                u = (self.rise[i] + t * 0.035 * self.speed) % 1.0; a = ph[0] + t * fr[0] * 0.6
                rr = self.sp[0] * (0.35 + 0.65 * abs(o[0])) * (1.0 + 0.4 * u)
                p = self.c + np.array([rr * math.cos(a), self.h * u + 0.15 * math.sin(t * fr[1] + ph[1]), rr * math.sin(a)])
                fade = min(1.0, u / 0.12) * min(1.0, (1.0 - u) / 0.25)
            else:
                p = self.c + self.sp * np.array([o[0] + 0.35 * math.sin(t * fr[0] + ph[0]), o[1] * 0.5 + 0.35 * math.sin(t * fr[1] + ph[1]),
                                                 o[2] + 0.35 * math.sin(t * fr[2] + ph[2])])
                fade = 1.0
            b = (0.55 + 0.45 * math.sin(t * 2.1 * self.pulse[i] + ph[3])) * fade
            out.append((p, max(0.0, b)))
        return out
    def faces(self, t, size=0.012):
        Q = []
        for p, b in self.points(t):
            if b > 0.05: Q += one(p, b, size)
        return Q
    def glows(self, t, r=0.05, k=1.0):
        return [(p, GLOW, r, b * k) for p, b in self.points(t) if b > 0.05]
