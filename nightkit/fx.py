"""nightkit.fx - shared visual effects (1 Dec 2026).

Until now every short re-wrote its own sparks / dust / flash / shake (monsters_level, npc_line, wrong_item ...).
This module holds them once, plus new ones. Two kinds:

  WORLD effects  return zraster face lists -> append them as a layer. They live in the 3D scene, so they get the
                 fog, the outline and the PS1 dither like everything else. Emissive = glows in the dark.
  SCREEN effects take the final float32 frame (H*S, W*S, 3) after the upscale and return a new one. Put them
                 before the subtitles so the words stay readable.

Every effect is a pure function of time t (seconds) + a seed: no state, so any frame renders on its own
(PART / sequences) and loops stay seamless. Ambient ones (embers, rain, snow, fireflies) take loop=<video length>:
their cycles are snapped so the last frame flows into frame 0.
Matching sounds: nightkit/sfx.py.  Demo reel with every effect: examples/fx_demo.py."""
import math
import numpy as np
from PIL import Image, ImageDraw
from . import hd, font

PI = math.pi
I3 = np.eye(3)
V = np.array


# ===================================================================================================== helpers
def hsh(i, seed=0):
    """stable pseudo-random number in [0, 1) for particle i"""
    x = math.sin(i * 127.1 + seed * 311.7 + 0.5) * 43758.5453
    return x - math.floor(x)
def seg(t, a, b): return 0.0 if t <= a else (1.0 if t >= b else (t - a) / (b - a))
def sm(u): u = min(1.0, max(0.0, u)); return u * u * (3 - 2 * u)
def ease_out(u): u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** 2
def ease_in(u): u = min(1.0, max(0.0, u)); return u * u
def lerp(a, b, u): return a + (b - a) * u
def mixc(a, b, u): return hd.mix(a, b, min(1.0, max(0.0, u)))
def emit(Q):
    for q in Q:
        if q: q['emit'] = True
    return Q
def _cyc(period, loop):
    """period snapped so that a whole number of cycles fits the loop"""
    if not loop: return period
    return loop / max(1, round(loop / period))
def _rot_to(d):
    """rotation whose local z axis points along d"""
    d = hd.nz(np.asarray(d, float)); a = V((0, 1.0, 0)) if abs(d[1]) < 0.9 else V((1.0, 0, 0))
    x = hd.nz(np.cross(a, d)); y = np.cross(d, x); return np.column_stack([x, y, d])
def cube(p, s, col, glow=True, R=None):
    return hd.bx(tuple(p), I3 if R is None else R, (s, s, s), col, emit=glow)
def rod(p, q, w, col, glow=True):
    """thin box from p to q (lightning, rain streaks)"""
    p = V(p, float); q = V(q, float); L = float(np.linalg.norm(q - p))
    if L < 1e-6: return []
    return hd.bx(tuple((p + q) / 2), _rot_to(q - p), (w, w, L / 2), col, emit=glow)
def flat_seg(p, q, w, col, y=None, glow=True):
    """flat strip on the ground (xz plane) from p to q, width w (rune lines, rings). Two-sided."""
    p = V(p, float); q = V(q, float)
    if y is not None: p[1] = q[1] = y
    d = q - p; d[1] = 0.0; n = np.linalg.norm(d)
    if n < 1e-6: return []
    side = V((-d[2], 0.0, d[0])) / n * w / 2
    f = hd.face([p - side, q - side, q + side, p + side], col, emit=glow); return [f] if f else []
def light(c, col, k): return (tuple(float(x) for x in c), tuple(col), float(k))


# ===================================================================================================== WORLD
def sparks(t, t0, c, life=0.35, n=12, r=0.5, seed=0, hot=(255, 250, 200), cool=(255, 150, 50), gravity=0.4):
    """hit sparks: a burst of glowing chips that fly out, fall and cool from white-yellow to orange"""
    if not (t0 <= t < t0 + life): return []
    u = seg(t, t0, t0 + life); Q = []
    for i in range(n):
        a = 2 * PI * hsh(i, seed); b = (hsh(i, seed + 1) - 0.3) * 1.2; rr = r * u * (0.6 + 0.6 * hsh(i, seed + 2))
        p = V(c, float) + V((rr * math.cos(a) * math.cos(b), rr * math.sin(b) + 0.1 * u, rr * math.sin(a) * math.cos(b))) - V((0, gravity * u * u, 0))
        s_ = 0.025 * (1 - u) + 0.006
        Q += hd.bx(tuple(p), hd.Ry(a), (s_, s_, s_ * 2.5), mixc(hot, cool, u), emit=True)
    return Q

def puff(t, t0, c, life=0.6, n=12, r=0.4, col=(246, 244, 236), seed=0):
    """poof cloud (smoke / teleport / something disappears): balls that swell out and shrink"""
    if not (t0 <= t < t0 + life): return []
    u = seg(t, t0, t0 + life); Q = []
    for i in range(n):
        a = 2 * PI * (i + hsh(i, seed)) / n; b = hsh(i, seed + 3) - 0.3; rr = r * (1 - (1 - u) ** 2)
        p = V(c, float) + V((rr * math.cos(a), rr * b + 0.15 * u, rr * math.sin(a))); s_ = r * 0.35 * (1 - u) + 0.02
        Q += hd.ellip(tuple(p), I3, (s_, s_, s_), 6, 4, col)
    return Q

def dust(t, t0, c, life=1.0, n=22, r0=0.8, r1=3.6, size=0.32, col0=(200, 170, 130), col1=(230, 210, 180), seed=7):
    """landing / stomp dust ring that rolls outward along the ground"""
    if not (t0 <= t < t0 + life): return []
    u = seg(t, t0, t0 + life); Q = []; c = V(c, float)
    for i in range(n):
        a = 2 * PI * (i + 0.5 * hsh(i, seed)) / n; rr = lerp(r0, r1, 1 - (1 - u) ** 2) * (0.85 + 0.3 * hsh(i, seed + 1)); s_ = size * (1 - u) + 0.04
        p = c + V((rr * math.sin(a), 0.15 + 0.5 * u * hsh(i, seed + 2), rr * math.cos(a)))
        Q += hd.bx(tuple(p), hd.Ry(a), (s_, s_ * 0.7, s_), mixc(col0, col1, u))
    return Q

def flames(t, c, w=0.6, k=1.0, n=5, h=0.7, seed=0):
    """flickering fire tongues (campfire, torch, burning roof). k = size 0..1 (grow / die out)"""
    if k <= 0.01: return []
    Q = []
    for i in range(n):
        x = (i / max(1, n - 1) - 0.5) * w; ph = t * (7 + 3 * hsh(i, seed)) + 6 * hsh(i, seed + 1)
        hh = h * k * (0.6 + 0.4 * abs(math.sin(ph))); b = V(c, float) + V((x, 0, 0.1 * math.sin(ph * 0.7)))
        for col, sc_ in (((255, 120, 40), 1.0), ((255, 200, 80), 0.55)):
            for ax in ((1, 0, 0), (0, 0, 1)):
                e = V(ax, float) * 0.16 * sc_ * k
                q = hd.face([tuple(b - e), tuple(b + V((0.04 * math.sin(ph), hh * sc_, 0))), tuple(b + e)], col, emit=True)
                if q: Q.append(q)
    return Q

def embers(t, c, box=(1.0, 2.2, 1.0), n=24, period=2.4, loop=None, seed=0, hot=(255, 210, 90), cool=(200, 50, 20)):
    """glowing bits rising out of a fire and fading (ambient, loop-safe)"""
    per = _cyc(period, loop); Q = []
    for i in range(n):
        ph = (t / per + hsh(i, seed)) % 1.0
        x = (hsh(i, seed + 1) - 0.5) * box[0] + 0.15 * math.sin(2 * PI * (ph * 2 + hsh(i, seed + 2)))
        z = (hsh(i, seed + 3) - 0.5) * box[2] + 0.1 * math.cos(2 * PI * (ph * 2 + hsh(i, seed + 4)))
        p = V(c, float) + V((x * (0.4 + ph), ph * box[1], z * (0.4 + ph))); s_ = 0.022 * (1 - ph) + 0.006
        Q += cube(p, s_, mixc(hot, cool, ph))
    return Q

def shock_ring(t, t0, c, life=0.6, r0=0.2, r1=3.0, w=0.18, col=(255, 240, 200), n=40, y=0.03, fade=(60, 50, 40)):
    """flat ring on the ground racing outward (landings, explosions, a boss slam)"""
    if not (t0 <= t < t0 + life): return []
    u = seg(t, t0, t0 + life); r = lerp(r0, r1, ease_out(u)); ww = w * (1 - u) + 0.02; cl = mixc(col, fade, ease_in(u))
    c = V(c, float); Q = []
    for i in range(n):
        a0 = 2 * PI * i / n; a1 = 2 * PI * (i + 1) / n
        pts = [c + V((rr * math.sin(a), 0, rr * math.cos(a))) for rr, a in ((r - ww, a0), (r, a0), (r, a1), (r - ww, a1))]
        for p in pts: p[1] = c[1] + y
        f = hd.face(pts, cl, emit=True)
        if f: Q.append(f)
    return Q

def pillar(t, t0, c, life=1.6, r=0.55, h=7.0, col=(255, 236, 150), n=12, seed=0):
    """LEVEL UP / holy beam: light bars around a spot, dropping from the sky, with motes rising inside"""
    if not (t0 <= t < t0 + life): return []
    u = seg(t, t0, t0 + life); c = V(c, float); Q = []
    drop = ease_out(seg(u, 0.0, 0.15)); thin = 1 - sm(seg(u, 0.7, 1.0)); rr = r * (0.6 + 0.4 * thin)
    bot = c[1] + h * (1 - drop)
    for i in range(n):
        a = 2 * PI * i / n + t * 1.2; ww = 0.035 * thin * (0.6 + 0.8 * hsh(i, seed)) + 0.004
        p = V((c[0] + rr * math.sin(a), bot, c[2] + rr * math.cos(a))); q = V((p[0], c[1] + h, p[2]))
        Q += rod(p, q, ww, mixc((255, 255, 240), col, hsh(i, seed + 1)))
    for i in range(14):
        ph = (u * 2.2 + hsh(i, seed + 5)) % 1.0; a = 2 * PI * hsh(i, seed + 6)
        p = c + V((0.7 * rr * math.sin(a), ph * h * 0.6, 0.7 * rr * math.cos(a)))
        if p[1] >= bot - c[1] + c[1] - 1e-6 or drop >= 1: Q += cube(p, 0.03 * (1 - ph) * thin + 0.005, col)
    Q += shock_ring(t, t0 + 0.12, c, life=0.5, r0=0.3, r1=1.6, w=0.12, col=col)
    return Q

def coins(t, t0, c, n=10, life=1.8, up=3.2, spread=1.3, ground=0.0, size=0.075, seed=0, col=(250, 206, 70), rim=(190, 130, 30)):
    """gold coins popping out (loot, a sale, a reward): they arc, spin, bounce once and lie flat"""
    if not (t0 <= t < t0 + life): return []
    c = V(c, float); Q = []; g = 9.8
    for i in range(n):
        tau = t - t0 - i * 0.03
        if tau < 0: continue
        a = 2 * PI * (i / n + 0.3 * hsh(i, seed)); vh = spread * (0.4 + 0.6 * hsh(i, seed + 1)); vy = up * (0.7 + 0.3 * hsh(i, seed + 2))
        h0 = c[1] - ground - size; disc = vy * vy + 2 * g * h0; tl = (vy + math.sqrt(max(0.0, disc))) / g        # first landing
        if tau < tl:
            y = c[1] + vy * tau - 0.5 * g * tau * tau; dist = vh * tau; R = hd.Ry(a + tau * 14) @ hd.Rx(0.4)
        else:
            vb = 0.3 * (vy - g * tl) * -1; t2 = tau - tl; tb = 2 * vb / g
            if t2 < tb: y = ground + size + vb * t2 - 0.5 * g * t2 * t2; dist = vh * tl + 0.3 * vh * t2; R = hd.Ry(a + tau * 10) @ hd.Rx(0.4 + t2 * 6)
            else: y = ground + 0.012; dist = vh * tl + 0.3 * vh * tb; R = hd.Ry(a) @ hd.Rx(PI / 2)
        p = c + V((dist * math.sin(a), 0, dist * math.cos(a))); p[1] = y
        glint = (int((t + hsh(i, seed + 3)) * 12) % 5 == 0)
        face_col = (255, 250, 210) if glint else col
        Q += emit(hd.ellip(tuple(p), R, (size, size, size * 0.22), 10, 4, face_col,
                           colfn=lambda ii, jj, cl, fc=face_col: rim if abs(cl[2]) < 0.09 * size else fc))
    return [q for q in Q if q]

def heal(t, t0, c, life=1.4, n=10, r=0.5, col=(120, 255, 140), seed=0):
    """healing: green plus signs rising around a body and shrinking away"""
    if not (t0 <= t < t0 + life): return []
    c = V(c, float); Q = []; pl = life * 0.6
    for i in range(n):
        d0 = hsh(i, seed) * (life - pl); u = seg(t, t0 + d0, t0 + d0 + pl)
        if u <= 0 or u >= 1: continue
        a = 2 * PI * (i / n + 0.2 * hsh(i, seed + 1)); rr = r * (0.7 + 0.5 * hsh(i, seed + 2))
        p = c + V((rr * math.sin(a), -0.6 + 1.6 * ease_out(u), rr * math.cos(a))); s_ = 0.07 * (1 - u * 0.7) * min(1.0, u * 6)
        w = s_ * 0.33
        for half in ((s_, w, w), (w, s_, w), (w, w, s_)): Q += hd.bx(tuple(p), I3, half, col, emit=True)
    return Q

def dissolve(Q, t, t0, life=1.2, axis=(0, -1, 0), glow=(150, 230, 255), drift=(0, 1.0, 0), voxel=0.045, max_vox=260, seed=0):
    """the thing breaks into glowing pixels and drifts away (vanishing past the map edge, teleport, death).
    axis = sweep direction ((0,-1,0) = top first, (1,0,0) = left to right). Faces before the sweep stay, the band at
    the sweep glows, faces behind it become voxels that fly off along `drift` and shrink."""
    Q = [q for q in Q if q]
    if not Q or t < t0: return Q
    ax = hd.nz(V(axis, float)); key = V([float(np.asarray(q['c']) @ ax) for q in Q]); k0, k1 = key.min(), key.max()
    key = (key - k0) / max(1e-6, k1 - k0)
    stride = max(1, -(-len(Q) // max_vox)); edge = 0.08 * life; plife = 0.55 * life; dr = V(drift, float); out = []
    for i, q in enumerate(Q):
        tf = t0 + life * 0.8 * (key[i] * 0.85 + 0.15 * hsh(i, seed))
        if t < tf - edge: out.append(q); continue
        if t < tf:
            g = dict(q); g['col'] = mixc(q['col'], glow, 0.75); g['emit'] = True; out.append(g); continue
        if i % stride: continue
        age = t - tf
        if age >= plife: continue
        v = age / plife; c = V(q['c'], float)
        p = c + dr * (0.9 * age + 0.6 * age * age) + V(((hsh(i, seed + 1) - 0.5), 0.3 * hsh(i, seed + 2), (hsh(i, seed + 3) - 0.5))) * 0.6 * age
        out += cube(p, voxel * (1 - v) + 0.004, mixc(glow, q['col'], v * 0.6))
    return out

def render_distance(Q, centre, r, band=1.0, voxel=0.12, t=0.0, glow=(120, 200, 255), flat=True, seed=0):
    """the world only exists near a point: faces farther than r are gone, the band before r crumbles into floating
    glowing cubes (the map edge / render distance / 'only what the hero sees is real')"""
    c = V(centre, float); out = []
    for i, q in enumerate(Q):
        if not q: continue
        p = V(q['c'], float); d = p - c
        if flat: d[1] = 0.0
        dist = float(np.linalg.norm(d))
        if dist < r - band: out.append(q); continue
        if dist >= r: continue
        u = (dist - (r - band)) / band
        if u < 0.25:
            g = dict(q); g['col'] = mixc(q['col'], glow, u * 2.4); out.append(g); continue
        s_ = voxel * (1 - u) + 0.01
        pp = p + V((0, 0.35 * u + 0.06 * math.sin(t * 3 + i), 0))
        out += cube(pp, s_, mixc(q['col'], glow, u))
    return out

def render_zones(Q, zones, band=1.0, voxel=0.12, t=0.0, glow=(120, 200, 255), drift=0.35, seed=0):
    """render_distance with several loaded zones (the village patch + the hero's ring ...): a face exists if it is inside ANY zone.
    zones = [(centre, r), ...] (flat distance). The band before the nearest edge crumbles into rising glowing cubes."""
    Z = [(V(c, float), float(r)) for c, r in zones if r > 0.01]; out = []
    if not Z: return out
    for i, q in enumerate(Q):
        if not q: continue
        p = V(q['c'], float); m = min(math.hypot(p[0] - c[0], p[2] - c[2]) - r for c, r in Z)     # signed: < 0 inside the nearest zone
        if m < -band: out.append(q); continue
        if m >= 0: continue
        u = (m + band) / band
        if u < 0.25:
            g = dict(q); g['col'] = mixc(q['col'], glow, u * 2.4); out.append(g); continue
        s_ = voxel * (1 - u) + 0.01
        pp = p + V((0, drift * u + 0.06 * math.sin(t * 3 + i), 0))
        out += cube(pp, s_, mixc(q['col'], glow, u))
    return out

def rain(t, c, box=(8.0, 6.0, 8.0), n=140, speed=9.0, loop=None, col=(130, 150, 190), wind=0.15, seed=0, streak=0.35):
    """falling rain streaks in a box around c (put c at the camera's subject). Loop-safe."""
    per = _cyc(box[1] / speed, loop); c = V(c, float); Q = []; dirn = hd.nz(V((wind, -1.0, 0.0)))
    for i in range(n):
        ph = (t / per + hsh(i, seed)) % 1.0
        p = c + V(((hsh(i, seed + 1) - 0.5) * box[0], box[1] * (1 - ph), (hsh(i, seed + 2) - 0.5) * box[2]))
        Q += rod(p, p + dirn * streak, 0.008, col)
    return Q

def snow(t, c, box=(8.0, 6.0, 8.0), n=110, speed=0.8, loop=None, col=(236, 240, 250), seed=0):
    """slow snowflakes with sway (loop-safe)"""
    per = _cyc(box[1] / speed, loop); c = V(c, float); Q = []
    for i in range(n):
        ph = (t / per + hsh(i, seed)) % 1.0; sw = 2 * PI * (ph * 3 + hsh(i, seed + 3))
        p = c + V(((hsh(i, seed + 1) - 0.5) * box[0] + 0.25 * math.sin(sw), box[1] * (1 - ph), (hsh(i, seed + 2) - 0.5) * box[2] + 0.2 * math.cos(sw)))
        Q += cube(p, 0.018 + 0.012 * hsh(i, seed + 4), col)
    return Q

def fireflies(t, c, box=(6.0, 2.0, 6.0), n=16, loop=None, col=(220, 255, 120), seed=0):
    """night ambience: slow wandering, blinking glow dots (loop-safe)"""
    per = _cyc(6.0, loop); c = V(c, float); Q = []
    for i in range(n):
        w = 2 * PI * t / per
        p = c + V(((hsh(i, seed) - 0.5) * box[0] + 0.5 * math.sin(w + 6 * hsh(i, seed + 1)),
                   0.3 + hsh(i, seed + 2) * box[1] + 0.25 * math.sin(2 * w + 6 * hsh(i, seed + 3)),
                   (hsh(i, seed + 4) - 0.5) * box[2] + 0.5 * math.cos(w + 6 * hsh(i, seed + 5))))
        b = 0.5 + 0.5 * math.sin(3 * w + 6 * hsh(i, seed + 6))
        if b < 0.25: continue
        Q += cube(p, 0.018 + 0.014 * b, mixc((70, 90, 30), col, b))
    return Q

def lightning(t, t0, a, b, life=0.32, seed=0, col=(225, 232, 255), jag=0.35, segs=10, branches=2, w=0.03):
    """jagged bolt from a (sky) to b (ground), flickering; pair with screen flash() + sfx.zap()"""
    if not (t0 <= t < t0 + life): return []
    f = int((t - t0) * 48)
    if f % 3 == 1: return []                                                    # flicker
    a = V(a, float); b = V(b, float); d = b - a; L = float(np.linalg.norm(d)); R = _rot_to(d); sd = seed + (0 if f < 6 else 17)  # re-strike
    pts = [a]
    for i in range(1, segs):
        u = i / segs; off = R @ V(((hsh(i, sd) - 0.5) * 2 * jag, (hsh(i, sd + 1) - 0.5) * 2 * jag, 0)) * math.sin(PI * u) * (L / 6)
        pts.append(a + d * u + off)
    pts.append(b); Q = []
    for p, q in zip(pts[:-1], pts[1:]): Q += rod(p, q, w, col)
    for k in range(branches):                                                   # side branches
        j = 2 + int(hsh(k, sd + 3) * (segs - 4)); p = pts[j]; dirb = hd.nz(d + R @ V(((hsh(k, sd + 4) - 0.5) * 3 * L, 0, 0)) * 0.5) * L * 0.18
        q1 = p + dirb * 0.5 + R @ V((0.2, 0, 0)); q2 = p + dirb
        Q += rod(p, q1, w * 0.6, col) + rod(q1, q2, w * 0.5, col)
    return Q

def magic_circle(t, t0, c, r=1.2, life=2.2, col=(120, 200, 255), spin=0.8, y=0.03, seed=0):
    """rune circle on the ground: grows in, rings + rotating ticks + a turning hexagram, shrinks away"""
    if not (t0 <= t < t0 + life): return []
    c = V(c, float); grow = ease_out(seg(t, t0, t0 + 0.3)); fade = 1 - sm(seg(t, t0 + life - 0.35, t0 + life)); s = r * grow
    wk = fade; Q = []; yy = c[1] + y
    def ring(rr, w, n=48):
        for i in range(n):
            a0, a1 = 2 * PI * i / n, 2 * PI * (i + 1) / n
            Q.extend(flat_seg(c + V((rr * math.sin(a0), 0, rr * math.cos(a0))), c + V((rr * math.sin(a1), 0, rr * math.cos(a1))), w * wk, col, yy))
    ring(s, 0.05); ring(s * 0.84, 0.03); ring(s * 0.62, 0.035, 36)
    a_sp = (t - t0) * spin
    for i in range(24):                                                          # ticks between the outer rings
        a = 2 * PI * i / 24 + a_sp; L = 0.08 if i % 3 else 0.14
        Q.extend(flat_seg(c + V(((s * 0.86) * math.sin(a), 0, (s * 0.86) * math.cos(a))), c + V(((s * 0.86 + L * s) * math.sin(a), 0, (s * 0.86 + L * s) * math.cos(a))), 0.03 * wk, col, yy))
    for k in range(2):                                                           # hexagram, turning the other way
        pts = [c + V((s * 0.6 * math.sin(-a_sp * 1.3 + 2 * PI * (i / 3) + k * PI / 3), 0, s * 0.6 * math.cos(-a_sp * 1.3 + 2 * PI * (i / 3) + k * PI / 3))) for i in range(3)]
        for i in range(3): Q.extend(flat_seg(pts[i], pts[(i + 1) % 3], 0.03 * wk, col, yy))
    return Q

def slash(t, t0, c, R=None, r=0.9, a0=-1.3, a1=1.5, life=0.22, col=(235, 245, 255), w=0.28, n=16):
    """sword trail: a crescent that sweeps through the arc and thins out. R = plane rotation (local x/y = the swing plane)"""
    if not (t0 <= t < t0 + life): return []
    u = seg(t, t0, t0 + life); R = I3 if R is None else R; c = V(c, float)
    ah = lerp(a0, a1, ease_out(min(1.0, u / 0.55))); at = lerp(a0, a1, ease_in(u)); Q = []
    if abs(ah - at) < 1e-3: return []
    for i in range(n):
        v0, v1 = i / n, (i + 1) / n; b0, b1 = lerp(at, ah, v0), lerp(at, ah, v1)
        th0 = w * math.sin(PI * v0) * (1 - u) + 0.005; th1 = w * math.sin(PI * v1) * (1 - u) + 0.005
        P = lambda a, rr: c + R @ V((rr * math.cos(a), rr * math.sin(a), 0))
        f = hd.face([P(b0, r - th0), P(b1, r - th1), P(b1, r), P(b0, r)], mixc((255, 255, 255), col, v0 * 0.5), emit=True)
        if f: Q.append(f)
    return Q

def fireball(t, p, k=1.0, vel=(0, 0, 0), seed=0):
    """glowing fire blob at p (move it yourself), with a short trail against its velocity"""
    p = V(p, float); vd = V(vel, float); Q = []
    for i in range(8):
        j = V((math.sin(i * 2.1 + t * 19), math.cos(i * 1.7 + t * 23), math.sin(i * 1.3 + t * 17))) * 0.08 * k
        s_ = (0.32 - 0.03 * i) * k; Q += emit(hd.ellip(tuple(p + j - vd * 0.02 * i), I3, (s_, s_, s_), 8, 5, mixc((255, 245, 170), (255, 80, 20), i / 7)))
    return Q


# ===================================================================================================== SCREEN
_GRID = {}
def _grid(H, W):
    if (H, W) not in _GRID: _GRID[(H, W)] = np.mgrid[0:H, 0:W].astype(np.float32)
    return _GRID[(H, W)]
def _shift(arr, dx, dy):
    """integer shift with edge pixels held (np.roll wrapped the bottom of the frame to the top)"""
    H, W = arr.shape[:2]; dx, dy = int(dx), int(dy)
    if dx == 0 and dy == 0: return arr
    ys = np.clip(np.arange(H) - dy, 0, H - 1); xs = np.clip(np.arange(W) - dx, 0, W - 1); return arr[ys][:, xs]
def _remap(arr, sy, sx):
    H, W = arr.shape[:2]; return arr[np.clip(sy, 0, H - 1).astype(np.int32), np.clip(sx, 0, W - 1).astype(np.int32)]
def lum(arr): return arr @ np.array([0.3, 0.59, 0.11], np.float32)

def flash(arr, t, t0, dur=0.08, col=(255, 255, 255), k=0.6):
    """full-screen flash (hit, lightning, camera pop)"""
    if not (t0 <= t < t0 + dur): return arr
    kk = k * (1 - 0.5 * seg(t, t0, t0 + dur)); return arr + (V(col, np.float32) - arr) * kk

def shake(arr, t, t0, dur=0.35, amp=20, seed=0):
    """screen shake that dies out"""
    if not (t0 <= t < t0 + dur): return arr
    a = amp * (1 - seg(t, t0, t0 + dur)); return _shift(arr, a * math.sin(t * 97 + seed), a * math.cos(t * 71 + seed))

def zoom(arr, k, cx=0.5, cy=0.5):
    """scale the frame by k (>1 = in) about (cx, cy) in frame fractions"""
    if abs(k - 1) < 1e-4: return arr
    H, W = arr.shape[:2]; gy, gx = _grid(H, W); px, py = cx * W, cy * H
    return _remap(arr, py + (gy - py) / k, px + (gx - px) / k)

def zoom_punch(arr, t, t0, dur=0.3, amt=0.1, cx=0.5, cy=0.5):
    """snap zoom-in on an impact, easing back out"""
    if not (t0 <= t < t0 + dur): return arr
    return zoom(arr, 1 + amt * (1 - ease_out(seg(t, t0, t0 + dur))), cx, cy)

def speed_lines(arr, t, k=1.0, cx=0.5, cy=0.45, n=70, inner=0.3, col=(255, 255, 255), seed=0, fps=24):
    """anime speed / focus lines converging on (cx, cy). k = strength 0..1 (fade it in/out yourself)"""
    if k <= 0.01: return arr
    H, W = arr.shape[:2]; m = Image.new('L', (W // 2, H // 2), 0); d = ImageDraw.Draw(m); key = int(t * fps / 2) + seed * 1000
    px, py = cx * W / 2, cy * H / 2; R0 = inner * H / 2; R1 = H
    for i in range(n):
        a = 2 * PI * hsh(i, key); wa = 0.006 + 0.014 * hsh(i, key + 1); r0 = R0 * (0.85 + 0.5 * hsh(i, key + 2))
        pts = [(px + r0 * math.cos(a), py + r0 * math.sin(a)), (px + R1 * math.cos(a - wa), py + R1 * math.sin(a - wa)), (px + R1 * math.cos(a + wa), py + R1 * math.sin(a + wa))]
        d.polygon(pts, fill=255)
    mm = np.asarray(m.resize((W, H), Image.NEAREST), np.float32)[..., None] / 255.0 * min(1.0, k)
    return arr * (1 - mm) + V(col, np.float32) * mm

def impact(arr, t, t0, frames=3, fps=24, col=(255, 40, 40)):
    """anime impact frames: 1-3 frames of hard black/white silhouettes (inverted, normal, then red)"""
    f = int((t - t0) * fps + 1e-6)
    if not (0 <= f < frames) or t < t0: return arr
    L = lum(arr); m = (L > np.percentile(L, 55))[..., None]
    if f == 0: return np.where(m, 0.0, 255.0) * np.ones(3, np.float32)
    if f == 1: return np.where(m, 255.0, 0.0) * np.ones(3, np.float32)
    return np.where(m, V(col, np.float32), V((10, 0, 0), np.float32))

def glitch(arr, t, t0, dur=0.5, k=1.0, seed=0, fps=24):
    """digital glitch: RGB split, torn slices, mosaic blocks, noise rows (the world 'breaking', a bugged NPC)"""
    if not (t0 <= t < t0 + dur): return arr
    f = int(t * fps); rng = np.random.default_rng(seed * 1009 + f)
    if rng.random() < 0.2: return arr                                              # a clean frame now and then = jittery
    H, W = arr.shape[:2]; o = arr.copy(); s = int(rng.integers(6, 30) * k)
    o[:, s:, 0] = arr[:, :-s, 0]; o[:, :-s, 2] = arr[:, s:, 2]
    for _ in range(int(rng.integers(3, 8) * k)):
        y0 = int(rng.integers(0, H - 80)); h = int(rng.integers(8, 90)); o[y0:y0 + h] = np.roll(o[y0:y0 + h], int(rng.integers(-80, 80) * k), axis=1)
    for _ in range(int(rng.integers(2, 5) * k)):
        bw, bh = int(rng.integers(80, 300)), int(rng.integers(40, 180)); x0, y0 = int(rng.integers(0, W - bw)), int(rng.integers(0, H - bh)); b = 24
        blk = o[y0:y0 + bh, x0:x0 + bw]; sm_ = blk[::b, ::b].repeat(b, 0).repeat(b, 1)[:bh, :bw]; o[y0:y0 + bh, x0:x0 + bw] = sm_ * V((1.1, 0.8, 1.2), np.float32)
    for _ in range(int(rng.integers(1, 4))):
        y0 = int(rng.integers(0, H - 6)); o[y0:y0 + 4] = rng.choice([0, 255], size=(4, W, 3)).astype(np.float32)
    return np.clip(o, 0, 255)

_BAY = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16.0 + 1 / 32
def dither_wipe(a, b, u, cell=8, mode='flat', cx=0.5, cy=0.5):
    """PS1 ordered-dither transition from frame a to frame b, u 0..1. mode 'flat' | 'down' | 'radial'"""
    if u <= 0: return a
    if u >= 1: return b
    H, W = a.shape[:2]; th = np.tile(np.kron(_BAY, np.ones((cell, cell), np.float32)), (H // (4 * cell) + 1, W // (4 * cell) + 1))[:H, :W]
    if mode == 'down': th = th * 0.35 + 0.65 * (np.arange(H, dtype=np.float32) / H)[:, None]
    elif mode == 'radial':
        gy, gx = _grid(H, W); r = np.sqrt(((gx - cx * W) / W) ** 2 + ((gy - cy * H) / W) ** 2); th = th * 0.35 + 0.65 * np.clip(r / r.max(), 0, 1)
    m = (th < u)[..., None]; return np.where(m, b, a)

def iris(arr, u, cx=0.5, cy=0.45, col=(0, 0, 0), step=8):
    """classic game circle wipe: u=1 fully open, u=0 closed on (cx, cy). Pixel-stepped edge."""
    if u >= 1: return arr
    H, W = arr.shape[:2]; gy, gx = _grid(H, W); gy = (gy // step) * step; gx = (gx // step) * step
    R = u * math.hypot(max(cx, 1 - cx) * W, max(cy, 1 - cy) * H); m = (((gx - cx * W) ** 2 + (gy - cy * H) ** 2) > R * R)[..., None]
    return np.where(m, V(col, np.float32), arr)

def vignette(arr, k, col=(150, 0, 0), size=0.55):
    """coloured edge glow (damage, low HP, dread). k 0..1"""
    if k <= 0.01: return arr
    H, W = arr.shape[:2]; gy, gx = _grid(H, W); r = np.sqrt(((gx / W - 0.5) / 0.5) ** 2 + ((gy / H - 0.5) / 0.5) ** 2)
    m = (np.clip((r - size) / (1.25 - size), 0, 1) ** 1.5 * k)[..., None]; return arr * (1 - m) + V(col, np.float32) * m

def heartbeat(t, bpm=80):
    """0..1 pulse with a lub-dub shape (drive vignette / zoom with it; sfx.heartbeat() matches)"""
    ph = (t * bpm / 60.0) % 1.0; return max(math.exp(-((ph - 0.0) / 0.05) ** 2), 0.7 * math.exp(-((ph - 0.22) / 0.05) ** 2))

def tape(arr, t, a, b, label=None, fwd=False, paused=False, S=4, sepia=False):
    """VHS tape look for flashbacks / rewinds / flash-forwards (v2, 1 Dec: Enes asked for a stronger rewind).
    Washed VHS colour with chroma bleed, scanlines, the torn tracking band at the bottom, white dropout streaks racing
    across, a vertical roll on the way in/out, << REWIND / >> label with a running timecode. sepia=True = old-photo tint."""
    H, W = arr.shape[:2]; g = lum(arr)[..., None]; key = int(t * 24)
    run = not paused; spd = (1.0 if run else 0.0)
    if sepia: out = np.concatenate([g * 1.08 + 18, g * 0.9 + 6, g * 0.66 - 4], -1)
    else:                                                                        # VHS colour: washed, cyan-ish shadows, warm highlights
        out = g + (arr - g) * 0.55; out = out * V((1.02, 1.0, 1.06), np.float32) + V((6, 4, 14), np.float32)
        c = np.ascontiguousarray(out - g)                                        # chroma bleed: smear colour sideways, keep luma sharp
        k = 14; cs = np.cumsum(np.pad(c, ((0, 0), (k, 0), (0, 0)), mode='edge'), axis=1); c = (cs[:, k:] - cs[:, :-k]) / k
        out = g + c; out[..., 0] = np.roll(out[..., 0], 6, axis=1); out[..., 2] = np.roll(out[..., 2], -4, axis=1)
    out = out * (1 - 0.22 * ((np.arange(H) // 3) % 2)).astype(np.float32)[:, None, None]
    if run:                                                                      # line jitter: every row slips a little
        rng = np.random.default_rng(key); off = (rng.normal(0, 1.5, H // 8 + 1).repeat(8)[:H]).astype(int)
        out = out[np.arange(H)[:, None], (np.arange(W)[None, :] - off[:, None]) % W]
    w = max(1 - seg(t, a, a + 0.35), seg(t, b - 0.3, b))                         # in / out: vertical roll + heavy wobble
    if w > 0:
        out = np.roll(out, int(w * w * H * 0.6), axis=0)
        rows = np.arange(H); off = (w * 70 * np.sin(rows / 41.0 + t * 37)).astype(int); out = out[rows[:, None], (np.arange(W)[None, :] - off[:, None]) % W]
    if run:
        hb = int(H * 0.86); band = out[hb:].copy()                              # torn tracking band at the bottom (the rewind look)
        rng = np.random.default_rng(key + 7); sh = np.cumsum(rng.normal(0, 9, H - hb)).astype(int) + int(40 * math.sin(t * 13))
        band = band[np.arange(H - hb)[:, None], (np.arange(W)[None, :] - sh[:, None]) % W]
        band = band * 0.7 + rng.normal(110, 60, (H - hb, W // 6 + 1, 1)).repeat(6, 1)[:, :W] * 0.3
        out[hb:] = band
        for i in range(5):                                                       # dropout streaks racing down the frame
            y0 = int(((t * (900 + 300 * hsh(i, 3)) * (1 if not fwd else 1.4) + hsh(i, 5) * H) % H)); x0 = int(hsh(i + key, 9) * W * 0.7); ln = int(W * (0.15 + 0.4 * hsh(i + key, 11)))
            out[y0:y0 + 4, x0:x0 + ln] = out[y0:y0 + 4, x0:x0 + ln] * 0.2 + 235
    out = np.clip(out * (1 - 0.35 * _vig(H, W))[..., None], 0, 255)
    if label is not None and (int(t * 2.5) % 2 == 0 or paused):
        im = Image.fromarray(out.astype(np.uint8)); d = ImageDraw.Draw(im); x0, y0 = 60, 70; wc = (250, 248, 240)
        if paused:
            d.rectangle([x0, y0, x0 + 22, y0 + 60], fill=wc, outline=(0, 0, 0)); d.rectangle([x0 + 40, y0, x0 + 62, y0 + 60], fill=wc, outline=(0, 0, 0))
        else:
            for k_ in range(2):
                xo = x0 + k_ * 40
                tri = [(xo, y0), (xo + 38, y0 + 30), (xo, y0 + 60)] if fwd else [(xo + 38, y0), (xo, y0 + 30), (xo + 38, y0 + 60)]
                d.polygon(tri, fill=wc, outline=(0, 0, 0))
        if label: outline_text(d, label, x0 + 100, y0 + 6, wc, 7)
        out = np.asarray(im).astype(np.float32)
    im = Image.fromarray(out.astype(np.uint8)); d = ImageDraw.Draw(im)           # timecode, always on, runs fast while the tape moves
    sec = 754 + (t - a) * (-37 if not fwd else 37) * spd; sec = max(0, int(sec))
    tc = f'SP {sec // 3600}:{(sec // 60) % 60:02d}:{sec % 60:02d}'; outline_text(d, tc, W - 60 - font.width(tc, 6), int(H * 0.80), (250, 248, 240), 6)
    return np.asarray(im).astype(np.float32)
_VIGC = {}
def _vig(H, W):
    if (H, W) not in _VIGC:
        gy, gx = _grid(H, W); _VIGC[(H, W)] = np.clip(((gx / W - 0.5) / 0.55) ** 2 + ((gy / H - 0.5) / 0.55) ** 2, 0, 1).astype(np.float32)
    return _VIGC[(H, W)]

def freeze(arr, k=1.0, tint=(1.06, 1.0, 0.9), zoom_by=0.04):
    """'record scratch' freeze-frame look: desaturated, punchier, slightly pushed in. Hold the world time yourself
    (see hold_time) and play sfx.scratch()."""
    if k <= 0.01: return arr
    g = lum(arr)[..., None]; o = arr + (g - arr) * 0.8 * k; m = float(g.mean())
    o = np.clip((o - m) * (1 + 0.35 * k) + m + 14 * k, 0, 255) * V(tint, np.float32) ** k
    return zoom(np.clip(o, 0, 255), 1 + zoom_by * k)

def hold_time(t, events):
    """hit-stop / freeze: world time stops at each (t0, hold) for `hold` seconds, then runs on (shifted by the holds).
    Returns the source time for frame_low(). Keep holds short (2-5 frames) when a voice track is synced."""
    src = t
    for t0, hold in sorted(events):
        if t >= t0 + hold: src -= hold
        elif t >= t0: src -= (t - t0)
    return src

def ripple(arr, t, t0, cx=0.5, cy=0.5, life=0.7, amp=46, width=150, speed=1500, rim=(255, 240, 210)):
    """shockwave ring spreading over the screen (v2, 1 Dec: v1 was too faint): strong refraction in a wide band,
    a bright leading rim, RGB split inside the band and a short flash at the centre"""
    if not (t0 <= t < t0 + life): return arr
    H, W = arr.shape[:2]; gy, gx = _grid(H, W); dx = gx - cx * W; dy = gy - cy * H; r = np.sqrt(dx * dx + dy * dy) + 1e-3
    u = seg(t, t0, t0 + life); R = speed * (t - t0) + 40; fall = (1 - u) ** 1.3
    x = (r - R) / width; band = np.clip(1 - np.abs(x), 0, 1) ** 0.7
    d = amp * fall * np.sin(PI * x) * band; ux, uy = dx / r, dy / r
    o = _remap(arr, gy - uy * d, gx - ux * d)
    sp = (10 * fall * band); o[..., 0] = _remap(arr, gy - uy * (d + sp), gx - ux * (d + sp))[..., 0]; o[..., 2] = _remap(arr, gy - uy * (d - sp), gx - ux * (d - sp))[..., 2]
    lead = np.clip(1 - np.abs(r - R - width * 0.55) / 18, 0, 1)[..., None] * 0.55 * fall
    o = o + (V(rim, np.float32) - o) * lead
    if u < 0.15: o = o + (V(rim, np.float32) - o) * (np.clip(1 - r / (W * 0.35), 0, 1)[..., None] * 0.6 * (1 - u / 0.15))
    return np.clip(o, 0, 255)

def pixelate(arr, block=24, box=None):
    """mosaic (a bugged / censored / loading area). box = (x0, y0, x1, y1) or the whole frame"""
    if block <= 1: return arr
    H, W = arr.shape[:2]; x0, y0, x1, y1 = box or (0, 0, W, H); o = arr.copy(); reg = arr[y0:y1, x0:x1]
    o[y0:y1, x0:x1] = reg[::block, ::block].repeat(block, 0).repeat(block, 1)[:y1 - y0, :x1 - x0]; return o

def letterbox(arr, k, frac=0.11, col=(0, 0, 0)):
    """cinematic bars sliding in (k 0..1)"""
    if k <= 0.01: return arr
    H = arr.shape[0]; h = int(H * frac * ease_out(k)); o = arr.copy(); o[:h] = col; o[H - h:] = col; return o

def fade(arr, k, col=(0, 0, 0)): return arr + (V(col, np.float32) - arr) * min(1.0, max(0.0, k))

def chroma(arr, px=6):
    """static RGB split"""
    o = arr.copy(); o[:, px:, 0] = arr[:, :-px, 0]; o[:, :-px, 2] = arr[:, px:, 2]; return o

def outline_text(d, s, x, y, col, sc, o=None, ocol=(0, 0, 0)):
    """pixel-font text with a thick outline (readable on any background)"""
    o = o or max(2, sc // 2)
    for ox in (-o, 0, o):
        for oy in (-o, 0, o):
            if ox or oy: font.text(d, s, x + ox, y + oy, ocol, sc, shadow=None)
    font.text(d, s, x, y, col, sc, shadow=None)

def popnum(d, t, t0, text, x, y, col=(255, 220, 60), life=0.9, sc=10, rise=150):
    """floating game number ('-12', '+50 GOLD', 'CRIT!'): pops big, rises, blinks out. d = ImageDraw on the full frame, x = centre"""
    if not (t0 <= t < t0 + life): return
    u = seg(t, t0, t0 + life)
    if u > 0.8 and int(t * 20) % 2: return
    s = sc + (4 if t - t0 < 0.06 else (2 if t - t0 < 0.12 else 0))
    outline_text(d, text, int(x - font.width(text, s) / 2), int(y - rise * ease_out(u) - 3.5 * s), col, s)
