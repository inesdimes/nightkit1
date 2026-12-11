"""GUARD TORCH POST - a free-standing wooden post with an iron fire basket on top (Insert Disc 2, 10 Dec 2026; scenes/moonlit_courtyard).
The warm orange answer to the cold moonlight: a readable glow at the source + a soft light pool on the ground (house rule, 28 Nov).
    from assets.guard_torch_post import torch_post, torch_light, FIRE_Y
    torch_post(c, t=0.0, k=1.0, s=1.0)   # c = floor point; 2.1 m tall; k = fire size 0..1 (0 = out)
    torch_light(c, t, k=1.0, s=1.0)      # [(pos, colour, intensity)] for the scene's lights()"""
import math
import numpy as np
from nightkit import hd, fx
from nightkit.textures import tag
PI = math.pi
POST = (96, 62, 36); IRON = (54, 50, 50); FOOT = (84, 80, 78)
FIRE_Y = 2.05
def torch_post(c, t=0.0, k=1.0, s=1.0):
    c = np.asarray(c, float); Q = []
    Q += tag(hd.limb(tuple(c), tuple(c + np.array([0, 1.9 * s, 0])), 0.07 * s, 0.06 * s, POST, n=6, m=2), 'wood')
    Q += tag(hd.bx(c + np.array([0, 0.08 * s, 0]), np.eye(3), (0.22 * s, 0.08 * s, 0.22 * s), FOOT), 'stone')
    b = c + np.array([0, 1.9 * s, 0])
    Q += tag(hd.lathe(b, np.eye(3), [(0.06 * s, 0.0), (0.2 * s, 0.12 * s), (0.22 * s, 0.17 * s)], 8, IRON, cap1=False), 'metal')
    for a in range(4):                                                                    # basket ribs
        d = np.array([math.cos(a * PI / 2 + 0.4), 0, math.sin(a * PI / 2 + 0.4)])
        Q += tag(hd.limb(tuple(b + d * 0.08 * s), tuple(b + d * 0.24 * s + np.array([0, 0.24 * s, 0])), 0.012 * s, 0.012 * s, IRON, n=4, m=1), 'metal')
    Q += fx.flames(t, b + np.array([0, 0.15 * s, 0]), w=0.3 * s, k=k, n=5, h=0.55 * s, seed=int(abs(c[0] * 13 + c[2] * 7)) % 50)
    Q += fx.embers(t, b + np.array([0, 0.2 * s, 0]), box=(0.3, 1.0, 0.3), n=6 if k > 0.1 else 0, period=1.8, seed=3)
    return Q
def torch_light(c, t, k=1.0, s=1.0):
    if k <= 0.01: return []
    c = np.asarray(c, float); f = 0.88 + 0.12 * math.sin(t * 13 + c[0]) * math.sin(t * 7.3 + c[2])
    return [(tuple(c + np.array([0, FIRE_Y * s - 0.2, 0])), (255, 150, 60), 1.6 * k * f)]
