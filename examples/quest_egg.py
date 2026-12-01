"""QUEST EGG / GOREV YUMURTASI - "Why Can't You Drop Quest Items?" (Insert Disc 2, 1 Dec 2026). Horizontal 16:9 PS1 episode, 4-6 min.
Brief: briefs/quest_egg.md (Codex v2 assets, approved by Enes). Models / sets / HUD cards: examples/quest_egg_assets.py (A.*).
Staging: Claude. No narration: the story reads from picture, PS1 HUD cards and sound (bell, chains, two clicks, bird calls).

Step 1 (this file now): PREVIEW reel of three pieces before the full episode render (Enes 1 Dec):
  open  - 0:00-0:10 cold open: the egg is thrown away and snaps back into the knight's hands (CANNOT DROP), the city gate's brake
          releases, the knight starts to run, a giant shadow crosses the bridge behind him, a feather falls, title.
  gate  - the 2:35 beat in ONE shot: a knight-sized gap is still open, he looks into the city, the mother calls twice, the egg
          answers with two clicks, he turns back with the egg and the gate slams shut behind him.
  hatch - the 4:45 beat: two clicks, the shell opens, the chick hops out of the nest into the knight's helmet, NEW QUEST: BABYSIT,
          the knight lifts the helmet and presses ACCEPT himself.
Render (W x H internal 480x270, x4 = 1920x1080, 24 fps):
  TEST=open:1.0,gate:3.0 python examples/quest_egg.py        -> test_qe.png (stills, piece:seconds)
  python tools/render_seq.py examples/quest_egg.py --prefix qe_pv --project quest_egg/preview --seqs open,gate,hatch --speed 1.0 --master <out>
"""
import os, sys, math, subprocess
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..'))
sys.path[:0] = [ROOT, HERE]
import quest_egg_assets as A
from nightkit import hd, fx, sfx, font, look, motion, post
from nightkit.engine import Camera, Renderer
from nightkit.zraster import zrender
from nightkit.audio import Sound

PI = math.pi; TAU = math.tau; V = np.array; FPS = 24
W, H, S = 480, 270, 4
OUT = os.path.join(ROOT, 'out'); os.makedirs(OUT, exist_ok=True)
sm = motion.smooth
def seg01(t, a, b): return 0.0 if t <= a else (1.0 if t >= b else (t - a) / (b - a))
def ss(t, a, b): return sm(seg01(t, a, b))
def lerpv(a, b, u): return V(a, float) + (V(b, float) - V(a, float)) * u
def keys(t, ks, ease=sm):
    """piecewise interpolation through (time, value) keys; values are numbers or vectors"""
    if t <= ks[0][0]: return V(ks[0][1], float)
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t < t1: return lerpv(v0, v1, ease(seg01(t, t0, t1)))
    return V(ks[-1][1], float)
def kf(t, ks, ease=sm): return float(keys(t, ks, ease))
def yaw_to(p, q): return math.atan2(q[0] - p[0], q[2] - p[2])
def fwd(yaw): return V((math.sin(yaw), 0.0, math.cos(yaw)))
def right(yaw): return V((math.cos(yaw), 0.0, -math.sin(yaw)))

# ------------------------------------------------------------------ face-list helpers
def xform(Q, c, R, t=(0, 0, 0)):
    """rigid transform of a face list about c (rotation R, then translation t)"""
    c = V(c, float); t = V(t, float); out = []
    for q in Q:
        g = dict(q); g['p'] = [tuple(c + R @ (V(p) - c) + t) for p in q['p']]; g['c'] = c + R @ (V(q['c']) - c) + t
        if 'n' in q: g['n'] = R @ V(q['n'])
        out.append(g)
    return out
def respawn_out(Q, t, tx, life=0.5): return fx.dissolve(Q, t, tx, life=life, glow=(170, 230, 255), drift=(0, 1.1, 0)) if t >= tx else Q
def respawn_in(Q, t, ta, tb):
    if t >= tb: return Q
    if t < ta: return []
    life = tb - ta; return fx.dissolve(Q, life - (t - ta), 0.0, life=life, glow=(170, 230, 255), drift=(0, 1.1, 0))
def egg_at(c, yaw=0.0, opening=0.0, tumble=None):
    Q = A.egg(c, yaw, opening=opening)
    return xform(Q, c, tumble) if tumble is not None else Q
def egg_open(c, yaw=0.0, angle=0.0, drop=0.0):
    """A.egg's shell (same rings, seam and spots) with the lid hinged at the back by `angle` radians - past PI/2 it tips over
    behind the shell and comes to rest upside down (drop lowers it onto the nest floor)"""
    c, r = V(c, float), hd.Ry(yaw); q = []; wedges = 20
    jag = (0.03, -0.10, 0.07, -0.055, 0.084, -0.021, 0.04, -0.08, 0.03, -0.10); pivot = V((0, 0.02, -0.23))
    for top in (False, True):
        rings = []
        for i in range(9):
            ring = []
            for j in range(wedges):
                seam = 1.45 + jag[j % len(jag)]
                a_ = motion.lerp(0.015, seam, i / 8) if top else motion.lerp(seam, PI - 0.015, i / 8)
                ang = TAU * j / wedges; rad = 0.285 * math.sin(a_) * (1 - 0.19 * math.cos(a_))
                p = V((rad * math.sin(ang), 0.365 * math.cos(a_), rad * math.cos(ang)))
                if top: p = pivot + hd.Rx(-angle) @ (p - pivot) + V((0, min(angle, 1.4) * 0.05 - drop, -0.02 * drop))
                ring.append(c + r @ p)
            rings.append(ring)
        for i, (near, far) in enumerate(zip(rings, rings[1:])):
            for j in range(wedges):
                k = (j + 1) % wedges; height = i + 0.5 if top else i + 8.5
                col = hd.mix((228, 227, 192), (185, 209, 183), height / 16)
                if (5 * (i + (0 if top else 8)) + 7 * j) % 31 in (0, 1, 2) and i not in (0, 7): col = hd.mix(col, (103, 145, 122), .67)
                A.poly(q, [near[j], near[k], far[k]], col); A.poly(q, [near[j], far[k], far[j]], col)
                if angle > 0.3:                                      # the inside of the shell (seen once the lid is off)
                    A.poly(q, [near[j], far[k], near[k]], (160, 172, 140)); A.poly(q, [near[j], far[j], far[k]], (160, 172, 140))
        pole = rings[0] if top else rings[-1]
        A.poly(q, pole, (225, 225, 190) if top else (185, 205, 179))
    return q
def hatch_custom(progress, center, yaw):
    """A.hatch_layers' timing, but the lid tips over backwards into the nest as the chick stands up"""
    ang = motion.smooth((progress - 0.18) / 0.49) * 1.39 + motion.smooth((progress - 0.60) / 0.16) * (PI - 1.39)
    drop = 0.17 * motion.smooth((progress - 0.66) / 0.10)
    q = egg_open(center, yaw, ang, drop)
    if progress >= 0.53:
        rise = motion.smooth((progress - 0.51) / 0.34)
        base = center + hd.Ry(yaw) @ V((0.02, -0.254 + 0.227 * rise, 0.042))
        q += A.chick(base, yaw=0.25 + yaw, tilt=0.19 * math.sin(progress * 12), call=0.31 * rise)
    return q
def wobble(t, t0, amp=0.12, life=0.22):
    """the little shake of a click from inside the shell"""
    if not (t0 <= t < t0 + life): return np.eye(3)
    u = (t - t0) / life; a = amp * math.sin(u * PI * 3) * (1 - u)
    return hd.Rz(a)

# ------------------------------------------------------------------ the knight carrying the egg
def hold_pose(base, yaw, c, **kw):
    """two hands under / around the egg at world point c (as in A.sample('knight'), turned with the body)"""
    R = hd.Ry(yaw); c = V(c, float)
    P = dict(base=tuple(base), yaw=yaw, lean=0.10, rgrip=0.35, lgrip=0.35, palm_local=False, rpalm_local=False, lpalm_local=False,
             rh_w=c + R @ V((0.25, -0.13, -0.06)), lh_w=c + R @ V((-0.25, -0.13, -0.06)),
             rpalm=tuple(R @ V((-1, 0.25, 0))), lpalm=tuple(R @ V((1, 0.25, 0))))
    P.update(kw); return P
def egg_hold_c(base, yaw, lift=0.0): return V(base, float) + hd.Ry(yaw) @ V((0, 1.20 + lift, 0.47))
def walk_keys(t, ks):
    """position along a path of (time, (x, z)) keys + a walk phase that only advances while the feet move"""
    p = keys(t, ks, ease=lambda u: u); dist = 0.0
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        seglen = float(np.linalg.norm(V(b, float) - V(a, float)))
        dist += seglen * (seg01(t, t0, t1))
    return V((p[0], 0.0, p[1])), dist

# ------------------------------------------------------------------ rendering (A.draw_scene, keeping the projection for overlays)
CUR_T = None                                                          # the episode sets the reel time here: a slow handheld drift keeps holds alive
def render(layers, pos, target, fov, outdoor=True, sun_x=0.78, grade=None):
    target, pos = V(target, float), V(pos, float)
    if CUR_T is not None:
        t_ = CUR_T; d_ = float(np.linalg.norm(pos - target)) / 4.0
        pos = pos + d_ * V((0.07 * math.sin(0.83 * t_), 0.05 * math.sin(0.61 * t_ + 1.3), 0.07 * math.sin(0.71 * t_ + 2.1)))
        target = target + d_ * V((0.03 * math.sin(0.57 * t_ + 0.4), 0.025 * math.sin(0.93 * t_ + 2.7), 0.03 * math.sin(0.67 * t_ + 1.1)))
    across = hd.nz(np.cross(hd.nz(pos - target), V((0, 1, 0))))
    key = target + hd.nz(pos - target) * 2.5 + across * 2.5 + V((0, 3.2, 0))
    rim = target - hd.nz(pos - target) * 2.3 - across * 2.1 + V((0, 2.1, 0))
    lights = ((tuple(key), (255, 221, 175), 1.50), (tuple(rim), (153, 198, 242), 0.83))
    fog = (149, 150, 158) if outdoor else (68, 83, 91)
    R = Renderer(W, H, fog=fog); cam = Camera.look(tuple(pos), tuple(target))
    near, far = (13.0, 36.0) if outdoor else (8.0, 18.0)
    img, vi, zb = zrender(R, cam, layers, lights, fov=fov, fog_start=near, fog_end=far, ambient=0.60 if outdoor else 0.58, return_z=True)
    arr = look.outline(np.asarray(img).astype(np.float32), zb, thr=0.13, dark=0.23, tint=(26, 29, 41))
    yy, xx = np.mgrid[0:H, 0:W]
    top, horizon = V((89, 110, 147)), V((233, 177, 142))
    u = np.clip(yy / (H * 0.83), 0, 1); sky = top + (horizon - top) * u[..., None]
    sky[((xx - sun_x * W) ** 2 + (yy - 0.28 * H) ** 2) < (H * 0.075) ** 2] = (247, 205, 150)
    arr[zb == 0] = sky[zb == 0]
    if grade is not None: arr = arr * V(grade, np.float32)
    return post.ps1(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), levels=6), (R, vi, np.asarray(zb, np.float32))
def to_screen(cf, p):
    R, vi = cf[:2]; q = R.project(tuple(V(p, float)), vi)
    return None if q is None else (q[0] * S, q[1] * S, q[2])

# ------------------------------------------------------------------ 2D overlays (pixel font, drawn at 1920x1080)
WHT = (244, 234, 211); GLD = (235, 187, 107)
def ctext(d, s, cx, y, sc, col, o=4):
    look.draw_cells(d, look.text_cells(s, int(cx - font.width(s, sc) / 2), int(y), sc, col), o)
def card(im, state, t, t0, t1, cx=None, y=None, press=None, occl=None):
    """A.quest_card with a pop-in (scale from the centre line) and a fade-out; press = time ACCEPT is pressed"""
    if not (t0 <= t < t1): return
    k = ss(t, t0, t0 + 0.14) * (1 - ss(t, t1 - 0.18, t1))
    if k <= 0.02: return
    layer = Image.new('RGB', im.size, (0, 0, 0)); mask = Image.new('L', im.size, 0)
    A.quest_card(layer, state, center_x=cx, y=y)
    ImageDraw.Draw(mask).rectangle((0, 0, im.width, im.height), fill=0)
    # the card is the only thing drawn on the black layer: its pixels become the mask
    m = (np.asarray(layer).max(axis=2) > 0).astype(np.uint8) * 255
    if press is not None and t >= press:
        a = np.asarray(layer).copy(); sc = max(2, round(im.width / 410)); top = round(im.height * .08) if y is None else y
        ys = slice(top + sc * 13, top + sc * 23); hit = m[ys] > 0
        flash = 1 - ss(t, press + 0.05, press + 0.5)
        a[ys][hit] = np.clip(a[ys][hit] * (1 - flash) + V((255, 255, 210)) * flash, 0, 255)
        layer = Image.fromarray(a.astype(np.uint8))
    if k < 1:                                                       # pop: squash the card vertically about its middle
        rows = np.where(m.any(axis=1))[0]
        if len(rows):
            r0, r1 = rows[0], rows[-1] + 1; mid = (r0 + r1) / 2; hh = max(1, int((r1 - r0) * k))
            box = (0, r0, im.width, r1)
            lay = layer.crop(box).resize((im.width, hh), Image.NEAREST); mk = Image.fromarray(m).crop(box).resize((im.width, hh), Image.NEAREST)
            layer = Image.new('RGB', im.size); layer.paste(lay, (0, int(mid - hh / 2))); mm = Image.new('L', im.size); mm.paste(mk, (0, int(mid - hh / 2))); m = np.asarray(mm)
    m = np.asarray(m, np.uint8)
    if occl is not None: m = np.where(occl, 0, m).astype(np.uint8)
    im.paste(layer, (0, 0), Image.fromarray(m))
def tracker(d, t, t0, t1, text, sub=None):
    """top-left objective tracker, game style"""
    if not (t0 <= t < t1): return
    k = ss(t, t0, t0 + 0.25); x = int(-500 + 560 * k); y = 70; sc = 4
    w = font.width(text, sc) + 60
    d.rectangle((x - 12, y - 14, x + w, y + 7 * sc + 14 + (40 if sub else 0)), fill=(22, 28, 36), outline=GLD, width=3)
    d.polygon([(x + 4, y + 14), (x + 14, y + 4), (x + 24, y + 14), (x + 14, y + 24)], fill=GLD)
    font.text(d, text, x + 40, y, WHT, sc)
    if sub: font.text(d, sub, x + 40, y + 40, (232, 130, 111), 3)
def title(im, t, t0, t1):
    if not (t0 <= t < t1): return im
    k = ss(t, t0, t0 + 0.3) * (1 - ss(t, t1 - 0.3, t1))
    a = np.asarray(im).astype(np.float32); a = a * (1 - 0.55 * k); im = Image.fromarray(a.astype(np.uint8)); d = ImageDraw.Draw(im)
    if k > 0.5:
        ctext(d, "WHY CAN'T YOU", 960, 380, 12, WHT, o=6)
        ctext(d, 'DROP QUEST ITEMS?', 960, 500, 14, (255, 214, 96), o=6)
    return im
for _s in ("WHY CAN'T YOU", 'DROP QUEST ITEMS?', 'REACH THE CITY GATE', 'GATE CLOSES AT SUNSET', 'OPENING', 'THE GATE', 'THE HATCH'):
    font.check(_s)

# ------------------------------------------------------------------ the gate (shared by the opening and the gate beat)
KNIGHT_SHIELD = False                                                 # the full episode (quest_egg_episode.py) sets it: shield on his back
def shield_back(P):
    """the round-top shield slung on his back (P must already be posed by A.knight)"""
    RW, ch = P['_RW'], P['_chest']
    return shield_full(ch + RW @ V((0.0, -0.12, -0.20)), RW @ hd.Ry(PI) @ hd.Rz(0.08) @ hd.Rx(-0.10))
def shield_full(c, r):
    """A.shield + a wooden back board (the asset is a single painted plate: from behind it read as a grey slab)"""
    c = V(c, float); border = [(-0.35, 0.34), (-0.24, 0.43), (0.24, 0.43), (0.35, 0.34), (0.32, -0.19), (0, -0.49), (-0.32, -0.19)]
    q = A.shield(c, r)
    f = hd.face([c + r @ V((x * 0.97, y * 0.97, -0.012)) for x, y in border], (104, 74, 52), inside=c + r @ V((0, 0, 0.3)))
    if f is not None: q.append(f)
    return q
def KN(P, helmet_on=True):
    q = A.knight(P, helmet_on)
    return q + shield_back(P) if KNIGHT_SHIELD else q
def gate_layers(open_amount, brake):
    return [A.gate_approach(), A.gate_walls(), A.gate(open_amount), A.gate_mechanism(open_amount, brake)]

# ================================================================== PIECE 1: the cold open (0:00 - 0:10)
O_TOSS = 0.95; O_LAND = 1.55; O_GONE = 1.95; O_SNAP = 2.12; O_BACK = (2.18, 2.62); O_CARD = 2.62
O_B = 3.30; O_C = 4.70; O_RUN = 5.05; O_SCREECH = 5.95; O_D = 6.45; O_D2 = 7.65; O_TITLE = 8.15; O_END = 10.4
O_LAND_P = V((-2.35, 0.37, 6.15))                                    # where the thrown egg lands (the grass beyond the road, his right)
O_YAW = PI - 0.55                                                     # walking to the gate (-Z), turned a little to the camera
def o_knight(t):
    """(faces, egg faces, knight base, pose) for shots A and C"""
    if t < O_C:
        bp, dist = walk_keys(t, [(0.0, (0.05, 7.45)), (0.62, (-0.05, 6.55))]); walking = t < 0.62
        base = bp; yaw = O_YAW; c_hold = egg_hold_c(base, yaw)
        Rk = hd.Ry(yaw)
        if t < 0.62:                                                  # walking with the egg
            P = hold_pose(base, yaw, c_hold, walk=dist * 9.0, stride=0.38, lift=0.12, mouth='grit', brow=0.4)
            return P, egg_at(c_hold, yaw), 'hold'
        # wind-up to his left, swing across to his right and let go (both hands)
        wind = base + Rk @ V((-0.30, 0.92, 0.32)); rel = base + Rk @ V((0.42, 1.38, 0.46))
        if t < O_TOSS:
            c = keys(t, [(0.62, c_hold), (0.80, wind), (O_TOSS, rel)], ease=lambda u: sm(u) if u < 1 else 1)
            tw = kf(t, [(0.62, 0.0), (0.80, 0.45), (O_TOSS, -0.42)])
            P = hold_pose(base, yaw, c, twist=tw, mouth='grit', brow=0.6, lean=0.16)
            return P, egg_at(c, yaw, tumble=hd.Rx(-1.2 * ss(t, 0.80, O_TOSS))), 'toss'
        # arms: follow-through, then down; hands snap back up at O_SNAP (the game takes his arms)
        if t < O_SNAP:
            ft = rel + Rk @ V((0.12, 0.05, 0.10))
            dn_r = base + Rk @ V((0.27, 0.86, 0.06)); dn_l = base + Rk @ V((-0.27, 0.86, 0.06))
            u = ss(t, O_TOSS + 0.15, O_TOSS + 0.55)
            rh = lerpv(ft + Rk @ V((0.2, -0.1, -0.05)), dn_r, u); lh = lerpv(ft + Rk @ V((-0.2, -0.1, -0.05)), dn_l, u)
            look_ = kf(t, [(O_TOSS, 0.0), (O_TOSS + 0.3, 0.75), (O_LAND + 0.3, 0.75), (O_GONE + 0.05, 0.55)])
            P = dict(base=tuple(base), yaw=yaw, twist=kf(t, [(O_TOSS, -0.42), (O_TOSS + 0.4, -0.1)]), lean=0.08, rh_w=rh, lh_w=lh,
                     rgrip=0.2, lgrip=0.2, head=(look_, -0.35, 0.0), mouth='smile' if t > O_LAND + 0.1 else 'grit', eyes='open',
                     brow=-0.1 if t > O_LAND + 0.1 else 0.5)
        else:
            snap = ss(t, O_SNAP, O_SNAP + 0.09)
            P = hold_pose(base, yaw, c_hold, eyes='wide', mouth='o' if t < O_CARD + 0.4 else 'neutral', brow=-0.35,
                          head=(kf(t, [(O_SNAP, 0.55), (O_SNAP + 0.25, 0.0)]), kf(t, [(O_SNAP, -0.35), (O_BACK[1], -0.45), (O_B, -0.25)]), 0.0))
            if snap < 1:
                dn_r = base + Rk @ V((0.27, 0.86, 0.06)); dn_l = base + Rk @ V((-0.27, 0.86, 0.06))
                P['rh_w'] = lerpv(dn_r, P['rh_w'], snap); P['lh_w'] = lerpv(dn_l, P['lh_w'], snap)
        # the thrown egg: flight, bounce, rest, dissolve - then it re-assembles in his hands
        if t < O_LAND:
            u = seg01(t, O_TOSS, O_LAND); T = O_LAND - O_TOSS; dt = t - O_TOSS
            v = (O_LAND_P - rel) / T + V((0, 0.5 * 9.8 * T, 0))
            p = rel + v * dt - V((0, 0.5 * 9.8 * dt * dt, 0)); p[1] = max(p[1], 0.37)
            eg = egg_at(p, yaw, tumble=hd.Rx(-1.2 - 7.0 * u))
        else:
            b = t - O_LAND; hop = 0.11 * abs(math.sin(min(b, 0.32) / 0.32 * PI)) if b < 0.32 else 0.0
            rock = hd.Rz(0.25 * math.sin(b * 16) * math.exp(-b * 5)) @ hd.Rx(-0.4 * math.exp(-b * 9))
            eg = respawn_out(egg_at(O_LAND_P + V((0.06 * min(b, 0.32), hop, 0)), yaw + 0.6, tumble=rock), t, O_GONE, life=0.45)
        if t >= O_BACK[0]:
            eg = eg + respawn_in(egg_at(c_hold, yaw), t, *O_BACK)
        return P, eg, 'free'
    # shot C: he starts to run for the gate, the screech makes him look back
    run_ks = [(O_C, (-0.05, 6.55)), (O_RUN, (-0.05, 6.55)), (O_SCREECH, (-0.1, 4.75)), (O_SCREECH + 0.35, (-0.1, 4.50))]
    bp, dist = walk_keys(t, run_ks); yaw = PI + 0.12
    running = O_RUN < t < O_SCREECH + 0.3
    hk = kf(t, [(O_SCREECH, 0.0), (O_SCREECH + 0.3, -1.15)])
    c = egg_hold_c(bp, yaw)
    P = hold_pose(bp, yaw, c, walk=dist * 6.5 if running or t > O_SCREECH else None, stride=0.55, lift=0.2,
                  lean=0.22 if running else 0.1, head=(hk, 0.1 * ss(t, O_SCREECH, O_SCREECH + 0.3), 0.0),
                  twist=-0.4 * ss(t, O_SCREECH, O_SCREECH + 0.35), mouth='grit', eyes='wide' if t > O_SCREECH else 'open')
    if P['walk'] is None: P.pop('walk')
    return P, egg_at(c, yaw), 'hold'

def bird_shadow(t, t0, t1, a, b, deck):
    """the mother's shadow: her flying silhouette (wings open) flattened onto the ground and the bridge deck, sweeping a -> b"""
    if not (t0 <= t < t1): return []
    u = seg01(t, t0, t1); p = lerpv(a, b, u); yaw = yaw_to(a, b)
    Q = A.rock_bird((0, 0, 0), yaw, wings=1.0, turn=0.0)
    out = []; sc = 2.6; flap = 0.85 + 0.15 * math.sin(u * TAU * 2)
    Rr = hd.Ry(yaw)
    for q in Q:
        pts = []
        for pp in q['p']:
            lp = Rr.T @ V(pp); lp[0] *= flap
            w_ = Rr @ lp * sc
            x, z = p[0] + w_[0] - 0.55 * w_[1], p[2] + w_[2]          # a low sun: the shadow leans away from it
            pts.append((x, deck(x, z) + 0.035, z))
        ys_ = [pp_[1] for pp_ in pts]
        if max(ys_) - min(ys_) > 0.25: continue                     # straddles the deck edge: skip (no vertical shadow walls)
        cx_ = sum(pp_[0] for pp_ in pts) / len(pts); cz_ = sum(pp_[2] for pp_ in pts) / len(pts)
        f = hd.face(pts, (20, 26, 32), inside=(cx_, deck(cx_, cz_) - 5.0, cz_))
        if f is not None: out.append(f)
    return out
FP = None
def _fp():
    global FP
    if FP is None:
        import forget_potion as fp_; FP = fp_
    return FP
def bridge_ground(x, z):
    fp_ = _fp(); y = max(-0.32, fp_.bank_y(x, z) if fp_.bank_y.__code__.co_argcount > 1 else fp_.bank_y(x))
    if abs(z) <= fp_.BW and -7.0 <= x <= 7.0: y = max(y, fp_.deck_y(x))
    return y
def feather_fall(t, t0, t1, start, land, yb):
    """one long slate feather see-sawing down onto the deck"""
    if t < t0: return []
    u = seg01(t, t0, t1); s_, l_ = V(start, float), V(land, float)
    p = lerpv(s_, l_, 1 - (1 - u) ** 1.5) + V((0.35 * math.sin(u * TAU * 1.5) * (1 - u), 0, 0.15 * math.cos(u * TAU * 1.2) * (1 - u)))
    p[1] = max(p[1], yb + 0.02)
    ang = 0.6 * math.sin(u * TAU * 1.5) * (1 - u) + (0 if u < 1 else 0.0)
    Rr = hd.Ry(0.7) @ hd.Rz(ang * (1 - u) if u < 1 else 0.0) @ hd.Rx(-PI / 2 + 0.25 * (1 - u))
    q = []; root = p - Rr @ V((0, 0.0, 0.0)) - Rr @ V((0, 0.42, 0)); tip = p + Rr @ V((0, 0.42, 0))
    if u >= 1: root[1] = tip[1] = yb + 0.02
    A.feather(q, root, tip, 0.11, Rr @ V((0, 0, 1)), A.FEATHERS[3])
    q += hd.limb(root - (tip - root) * 0.12, root + (tip - root) * 0.15, 0.012, 0.01, (226, 220, 196), n=5, m=1)
    return q

def open_frame(t):
    """returns (lowres image, projection, overlay function)"""
    if t < O_B:                                                       # A: the road outside the gate, side-on
        P, eg, _ = o_knight(t)
        layers = gate_layers(1.0, 0.0) + [KN(P), eg, A.contact_shadow(P['base'][0], P['base'][2], 0.34, 0.2, y=0.006)]
        if O_LAND <= t < O_GONE + 0.45: layers.append(A.contact_shadow(O_LAND_P[0], O_LAND_P[2], 0.22, 0.2, y=0.007))
        k = motion.creep(t, 0.0, rate=0.0012)
        pos = V((3.45, 1.55, 4.15)); tgt = V((-0.75, 1.0, 6.55))
        pos = tgt + (pos - tgt) * (1 - 0.07 * ss(t, O_SNAP, O_B))
        img, cf = render(layers, pos, tgt, 54, sun_x=0.12)
        def ov(im, d):
            card(im, 'cannot_drop', t, O_CARD, O_B + 1.3)
        return img, cf, ov
    if t < O_C:                                                       # B: the gate's brake lets go, the drum unwinds
        br = ss(t, O_B + 0.10, O_B + 0.24); op = 1 - 0.14 * kf(t, [(O_B + 0.25, 0.0), (O_C, 1.0)], ease=motion.ease_in)
        layers = gate_layers(op, br)
        u = seg01(t, O_B, O_C)
        pos = lerpv((3.1, 2.7, 8.6), (2.7, 2.75, 7.6), sm(u)); tgt = V((0.25, 3.05, 0.3))
        img, cf = render(layers, pos, tgt, 50, sun_x=0.9)
        def ov(im, d):
            card(im, 'cannot_drop', t, O_CARD, O_B + 1.3)
        return img, cf, ov
    if t < O_D:                                                       # C: behind him, the gate far ahead coming down
        P, eg, _ = o_knight(t); op = 0.86 - 0.03 * seg01(t, O_C, O_D)
        layers = gate_layers(op, 1.0) + [KN(P), eg, A.contact_shadow(P['base'][0], P['base'][2], 0.34, 0.2, y=0.006)]
        pos = V((1.25, 2.35, 10.4)) + V((0, 0, -0.4 * seg01(t, O_C, O_D))); tgt = V((-0.1, 1.45, 3.0))
        img, cf = render(layers, pos, tgt, 52)
        def ov(im, d):
            tracker(d, t, O_C + 0.15, O_D, 'REACH THE CITY GATE', 'GATE CLOSES AT SUNSET')
        return img, cf, ov
    # D1: the bridge behind him - a giant shadow sweeps over it (wide); D2: one feather comes down onto the deck, the title lands
    fp_ = _fp(); FL = (0.35, -0.25); yb = fp_.deck_y(FL[0])
    feather = feather_fall(t, O_D + 0.75, O_D2 + 1.6, (0.9, yb + 2.6, 0.1), (FL[0], yb, FL[1]), yb)
    if t < O_D2:
        layers = [A.stone_bridge(), bird_shadow(t, O_D + 0.05, O_D + 1.2, V((-7.0, 0, 7.0)), V((11.0, 0, -7.5)), bridge_ground), feather]
        u = seg01(t, O_D, O_D2)
        pos = lerpv((8.4, 4.0, -10.1), (7.6, 3.7, -9.2), sm(u)); tgt = V((0, 0.68, 0.6))
        img, cf = render(layers, pos, tgt, 60)
    else:
        layers = [A.stone_bridge(), feather]
        u = seg01(t, O_D2, O_END)
        pos = lerpv((2.3, fp_.deck_y(2.3) + 1.15, -0.75), (1.95, fp_.deck_y(1.95) + 0.95, -0.65), sm(u)); tgt = V((FL[0] - 0.2, yb + 0.25, FL[1]))
        img, cf = render(layers, pos, tgt, 50)
    def ov(im, d): pass
    return img, cf, ov

# ================================================================== PIECE 2: the gate beat (one shot)
G_ARRIVE = 1.9; G_PEEK = (2.3, 3.9); G_CALLS = (4.05, 4.4); G_LOOKBACK = (4.25, 4.85); G_CLICKS = (5.25, 5.55); G_TURN = (6.05, 6.85)
G_DROP = (8.05, 8.4); G_END = 10.8
G_STOP = V((0.05, 0.0, 1.05))
def g_gate(t):
    """gap: 0.6 (one person can still duck through) creeping down, the last third falls at G_DROP"""
    op = kf(t, [(0.0, 0.66), (G_TURN[1], 0.52), (G_DROP[0], 0.47)], ease=lambda u: u)
    if t >= G_DROP[0]: op = 0.47 * (1 - motion.ease_in(seg01(t, *G_DROP)))
    return op, 1.0
def g_knight(t):
    if t < G_TURN[0]:
        bp, dist = walk_keys(t, [(0.0, (0.75, 6.2)), (G_ARRIVE - 0.35, (0.42, 1.45)), (G_ARRIVE, (0.40, 1.05))])
        yaw = PI + 0.04; c = egg_hold_c(bp, yaw)
        peek = ss(t, G_PEEK[0], G_PEEK[0] + 0.5) * (1 - ss(t, G_PEEK[1], G_PEEK[1] + 0.4))
        look_back = ss(t, *G_LOOKBACK) * (1 - ss(t, G_CLICKS[0] - 0.1, G_CLICKS[1] + 0.1))
        down = ss(t, G_CLICKS[0] - 0.1, G_CLICKS[0] + 0.2)
        P = hold_pose(bp, yaw, c, walk=dist * 6.5 if t < G_ARRIVE + 0.1 else dist * 6.5, stride=0.5 if t < G_ARRIVE - 0.4 else 0.3, lift=0.16,
                      lean=0.18 * (1 - ss(t, G_ARRIVE - 0.4, G_ARRIVE)) + 0.42 * peek, crouch=0.16 * peek,
                      head=(1.15 * look_back, 0.25 * peek - 0.5 * down, 0.0), twist=0.3 * look_back,
                      eyes='wide' if t > G_CALLS[0] else 'open', mouth='o' if G_CALLS[0] < t < G_CLICKS[1] else 'neutral',
                      brow=0.5 * look_back + 0.3 * down)
        if peek > 0:                                                 # bending down: the egg comes down a little with the hands
            P = hold_pose(bp, yaw, c + V((0, -0.16 * peek, 0)) + hd.Ry(yaw) @ V((0, 0, 0.06 * peek)), **{k: v for k, v in P.items() if k not in ('base', 'yaw', 'rh_w', 'lh_w', 'rpalm', 'lpalm', 'rgrip', 'lgrip', 'palm_local')})
        ew = wobble(t, G_CLICKS[0], 0.10) @ wobble(t, G_CLICKS[1], 0.10)
        return P, egg_at(c + (V((0, -0.16 * peek, 0)) + hd.Ry(yaw) @ V((0, 0, 0.06 * peek)) if peek > 0 else 0), yaw, tumble=ew)
    # the turn (in place, small steps) and the walk back toward the camera
    yaw = kf(t, [(G_TURN[0], PI + 0.04), (G_TURN[1], 0.42)])
    bp, dist = walk_keys(t, [(G_TURN[1], (0.40, 1.05)), (G_END, (1.55, 4.15))])
    turn_steps = seg01(t, *G_TURN) * 2.4
    c = egg_hold_c(bp, yaw)
    P = hold_pose(bp, yaw, c, walk=(dist * 8.0 + turn_steps) if t > G_TURN[0] else None, stride=0.36 if t > G_TURN[1] else 0.12, lift=0.12,
                  head=(0.0, -0.1, 0.0), mouth='neutral', eyes='open', brow=-0.2)
    if P['walk'] is None: P.pop('walk')
    return P, egg_at(c, yaw)
def gate_frame(t):
    op, br = g_gate(t); P, eg = g_knight(t)
    layers = gate_layers(op, br) + [KN(P), eg, A.contact_shadow(P['base'][0], P['base'][2], 0.34, 0.2, y=0.006)]
    if t >= G_DROP[1]: layers.append(fx.puff(t, G_DROP[1], (0, 0.10, 0.35), life=0.8, n=16, r=0.8, col=(150, 138, 116)))
    k = seg01(t, 0, G_END)
    pos = lerpv((5.6, 1.95, 7.1), (5.2, 1.8, 6.7), sm(k)); tgt = lerpv((-0.35, 1.45, 0.6), (0.45, 1.35, 1.7), ss(t, G_TURN[0], G_END))
    img, cf = render(layers, pos, tgt, 50, sun_x=0.86)
    def ov(im, d): pass
    return img, cf, ov

# ================================================================== PIECE 3: the hatch (the ending)
NEST = V((0.0, 0.0, 0.0)); EGG_N = V((0.08, 0.46, 0.16)); BIRD_P = V((-0.96, 0.0, -0.73)); BIRD_YAW = 0.39
K_BASE = V((1.55, 0.0, -0.75)); K_YAW_NEST = yaw_to(K_BASE, (0.8, 0, 0.6))
CAM_C = V((3.6, 1.5, 3.1)); K_YAW_CAM = yaw_to(K_BASE, CAM_C)
HELM = K_BASE + hd.Ry(K_YAW_NEST) @ V((0.0, 0.19, 0.55))             # set down by the knight before the handoff (crown down, open side up)
_dir = hd.nz(V((HELM[0], 0.0, HELM[2])))
H_CLICK = (0.65, 0.95); H_CRACK = (1.55, 4.6); H_B = 5.6; H_HOPS = [(5.9, 6.25), (6.6, 6.95), (7.35, 7.75)]; H_C = 8.4
H_GRAB = (8.9, 9.7); H_LIFT = (9.7, 10.6); H_TURN = (10.6, 11.35); H_CARD = 11.45; H_POINT = (12.3, 12.85); H_PRESS = 12.85; H_END = 15.0
EGG_YAW = 0.55                                                        # the lid tips over backwards, away from the cameras
HOP_PTS = [EGG_N + hd.Ry(EGG_YAW) @ V((0.02, -0.027, 0.042)), V((_dir[0] * 0.82, 0.30, _dir[2] * 0.82 * 0.83)), HELM * V((1, 0, 1)) - _dir * 0.26,
           HELM + V((0, -0.099, -0.012))]
def hatch_p(t):
    """shell progress with holds: knocks, a pause, a push, the lid, the chick"""
    return kf(t, [(H_CRACK[0], 0.10), (H_CRACK[0] + 0.5, 0.26), (H_CRACK[0] + 1.1, 0.26), (H_CRACK[0] + 1.6, 0.42), (H_CRACK[0] + 2.1, 0.45),
                  (H_CRACK[1], 1.0)])
def chick_state(t):
    """(base, yaw, tilt, call) of the chick once it is out of the shell"""
    for i, (a, b) in enumerate(H_HOPS):
        if t < a:
            p = HOP_PTS[i]; nxt = HOP_PTS[i + 1]
            return p, yaw_to(p, nxt), 0.15 * math.sin(t * 7), 0.0
        if t < b:
            u = seg01(t, a, b); p0, p1 = HOP_PTS[i], HOP_PTS[i + 1]
            p = lerpv(p0, p1, u) + V((0, 0.2 * math.sin(PI * u), 0)); return p, yaw_to(p0, p1), 0.0, 0.0
    p = HOP_PTS[-1]; return p, yaw_to(p, K_BASE), 0.18 * math.sin(t * 5) * (1 - ss(t, 8.2, 8.8)), 0.0
def k_yaw(t): return kf(t, [(H_TURN[0], K_YAW_NEST), (H_TURN[1], K_YAW_CAM)])
def held_helm(t): return K_BASE + hd.Ry(k_yaw(t)) @ V((0.0, 1.12, 0.36))
BTN = K_BASE + hd.Ry(K_YAW_CAM) @ V((0.40, 1.40, 0.62))              # where ACCEPT floats (in front of him, his right = screen left)
def h_knight(t):
    """kneels to the helmet, lifts it to his chest, turns to us, frees the right hand and presses ACCEPT"""
    yaw = k_yaw(t); R = hd.Ry(yaw)
    cr = ss(t, H_GRAB[0], H_GRAB[1]) * (1 - ss(t, *H_LIFT))
    helm = HELM.copy()
    if t >= H_LIFT[0]: helm = lerpv(HELM, held_helm(t), ss(t, *H_LIFT))
    if t >= H_LIFT[1]: helm = held_helm(t)
    P = dict(base=tuple(K_BASE), yaw=yaw, crouch=0.42 * cr, lean=0.12 + 0.55 * cr, mouth='smile', eyes='open',
             head=(0.0, -0.55 + 0.4 * ss(t, *H_LIFT) + 0.15 * ss(t, *H_TURN), 0.0), brow=-0.2)
    if H_TURN[0] < t < H_TURN[1] + 0.2: P['walk'] = seg01(t, *H_TURN) * 2.6; P['stride'] = 0.1; P['lift'] = 0.08
    if t < H_GRAB[0]:
        P.update(head=(0.0, -0.5, 0.0)); return P, helm                # watching the chick, hands at rest
    reach = ss(t, H_GRAB[0], H_GRAB[1] - 0.2)
    rest_r = K_BASE + R @ V((0.27, 0.86, 0.06)); rest_l = K_BASE + R @ V((-0.27, 0.86, 0.06))
    rh = lerpv(rest_r, helm + R @ V((0.15, -0.02, -0.02)), reach); lh = lerpv(rest_l, helm + R @ V((-0.15, -0.02, -0.02)), reach)
    P.update(rh_w=rh, lh_w=lh, rgrip=0.4, lgrip=0.4, palm_local=False, rpalm_local=False, lpalm_local=False, rpalm=tuple(R @ V((-1, 0.3, 0))), lpalm=tuple(R @ V((1, 0.3, 0))))
    if t >= H_POINT[0]:                                              # the left hand takes the helmet from below, the right one points
        u = ss(t, *H_POINT)
        P['lh_w'] = lerpv(helm + R @ V((-0.15, -0.02, -0.02)), helm + R @ V((-0.03, -0.11, 0.0)), u)
        P['lpalm'] = tuple(lerpv(R @ V((1, 0.3, 0)), V((0, 1, 0)), u))
        press = ss(t, H_PRESS - 0.12, H_PRESS) * (1 - ss(t, H_PRESS + 0.1, H_PRESS + 0.45))
        P['rh_w'] = lerpv(helm + R @ V((0.15, -0.02, -0.02)), BTN - R @ V((0, 0, 0.16)) + R @ V((0, 0, 0.1 * press)), u)
        P['rfingers'] = 'point'; P['rpalm'] = tuple(R @ V((-0.9, 0, 0.0)) + V((0, -0.3, 0)))
        P['head'] = (-0.3 * u, 0.0, 0.0)
    return P, helm
def hatch_frame(t):
    bird_bow = kf(t, [(0.0, 0.55), (H_CRACK[1], 0.62), (H_B, 0.35), (H_C, 0.2)])
    bird_call = 0.5 * math.sin(PI * seg01(t, H_CRACK[1] + 0.25, H_CRACK[1] + 0.55))
    layers = [A.ridge(), A.nest(NEST), A.rock_bird(BIRD_P, BIRD_YAW, turn=0.25 * ss(t, H_B, H_C), bow=bird_bow, call=bird_call, wings=0.15)]
    ew = wobble(t, H_CLICK[0], 0.10) @ wobble(t, H_CLICK[1], 0.10)
    P, helm = h_knight(t)
    if t < H_HOPS[0][0] - 0.25:
        layers.append(xform(hatch_custom(hatch_p(t), EGG_N, EGG_YAW), EGG_N - V((0, 0.37, 0)), ew))
    else:
        layers.append(egg_open(EGG_N, EGG_YAW, PI, 0.17))
        cb, cy, tl, cl = chick_state(t)
        if t >= H_LIFT[0]: cb = helm + V((0, -0.099, -0.012)); cy = k_yaw(t)
        layers.append(A.chick(cb, cy, tilt=tl, call=0.35 * math.sin(PI * seg01(t, H_HOPS[-1][1], H_HOPS[-1][1] + 0.3)) + cl))
    layers += [A.knight(P, helmet_on=False), A.helmet(helm, yaw=-0.3 + (k_yaw(t) - K_YAW_NEST)), A.contact_shadow(K_BASE[0], K_BASE[2], 0.34, 0.2, y=0.004)]
    if t < H_B:                                                       # A: the shell, the mother bowing over it
        pos = lerpv((0.55, 1.3, 3.4), (0.45, 1.22, 3.05), ss(t, 0, H_B)); tgt = V((-0.45, 0.9, -0.25)); fov = 48
    elif t < H_C:                                                     # B: the hops to the helmet
        pos = V((2.45, 1.65, 3.35)) + V((0.1, 0, -0.15)) * seg01(t, H_B, H_C); tgt = V((0.85, 0.6, -0.3)); fov = 54
    else:                                                             # C: the knight, the helmet and the card
        pos = lerpv(CAM_C, CAM_C + V((-0.25, -0.05, -0.25)), seg01(t, H_C, H_END)); tgt = V((1.05, 0.95, -0.35)); fov = 50
    img, cf = render(layers, pos, tgt, fov, sun_x=0.42)
    def ov(im, d):
        if t >= H_CARD:
            xy = to_screen(cf, BTN)
            if xy:
                sc = max(2, round(im.width / 410))
                zb = cf[2]; occl = (zb > 1.0 / max(0.1, xy[2])) if len(xy) > 2 else None
                if occl is not None: occl = occl.repeat(S, 0).repeat(S, 1)
                card(im, 'babysit', t, H_CARD, H_END + 1, cx=int(xy[0]), y=int(xy[1] - sc * 18), press=H_PRESS, occl=occl)
    return img, cf, ov

# ================================================================== the preview reel
PIECES = [('open', O_END, open_frame, 'OPENING'), ('gate', G_END, gate_frame, 'THE GATE'), ('hatch', H_END, hatch_frame, 'THE HATCH')]
T0 = {}; _a = 0.0
for _n, _d, _f, _l in PIECES: T0[_n] = _a; _a += _d
DUR = round(_a, 3); N = int(round(DUR * FPS))
def fr(x): return int(round(x * FPS))
SEQS = [(n, fr(T0[n]), fr(T0[n] + d)) for n, d, _, _ in PIECES]
def piece(t):
    for n, d, f, l in PIECES:
        if t < T0[n] + d: return n, t - T0[n], f, l
    n, d, f, l = PIECES[-1]; return n, d - 1e-3, f, l
def frame_final(t):
    n, lt, f, label = piece(t)
    img, cf, ov = f(lt)
    im = Image.fromarray(np.clip(post.upscale(img, S), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    ov(im, d)
    if n == 'open': im = title(im, lt, O_TITLE, O_END)
    arr = np.asarray(im).astype(np.float32)
    if n == 'open':
        arr = fx.flash(arr, lt, O_BACK[1], 0.08, (200, 236, 255), 0.35)
        if O_D <= lt: arr = fx.shake(arr, lt, O_D + 0.45, 0.4, 10)
        if O_B <= lt < O_C: arr = fx.shake(arr, lt, O_B + 0.12, 0.25, 8)
    if n == 'gate': arr = fx.shake(arr, lt, G_DROP[1], 0.4, 16)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    if lt < 1.2:                                                     # preview label (review only)
        font.text(d, label, 1920 - font.width(label, 3) - 40, 1040, (255, 255, 255), 3)
    return np.asarray(im).astype(np.float32)

# ================================================================== audio
def build_audio(path):
    import soundfile as sf_
    s = Sound(DUR + 0.5, loop=False, seed=17); sr = s.sr; n = s.n
    BED = np.zeros(n); FX = np.zeros(n); MUS = np.zeros(n)
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    def tone(t0, m, d, v, dec=3.0, att=0.005, buf=None, harm=(1.0,)):
        f = 440 * 2 ** ((m - 69) / 12); tt = s.T(d); x = sum(a * np.sin(2 * np.pi * f * (k + 1) * tt) for k, a in enumerate(harm))
        put(FX if buf is None else buf, x * np.minimum(1, tt / att) * np.exp(-tt * dec), t0, v)
    def thud(t0, f=60, v=0.1, d=0.3, buf=None): tt = s.T(d); put(FX if buf is None else buf, np.sin(2 * np.pi * f * tt * (1 - 0.3 * tt / d)) * np.exp(-tt * 14), t0, v)
    def step(t0, v=0.035, seed=0):
        x = s.filt_short(s.noise(0.09, 900 + seed), lo=120, hi=1400) * np.exp(-s.T(0.09) * 45); put(FX, x, t0, v); thud(t0, 70, v * 1.4, 0.12)
    def click(t0, v=0.09):                                            # the knock from inside the shell: a dry, high "tik"
        tt = s.T(0.03); x = (np.sin(2 * np.pi * 2900 * tt) + 0.6 * np.sin(2 * np.pi * 4700 * tt)) * np.exp(-tt * 260)
        x += s.filt_short(s.noise(0.03, int(t0 * 100)), lo=2500, hi=9000) * np.exp(-tt * 300) * 0.5; put(FX, x, t0, v)
    def call(t0, v=0.10, f0=1250, f1=720, d=0.24):                    # the mother: a short falling, throaty call
        tt = s.T(d); f = f0 + (f1 - f0) * (tt / d) ** 0.7; ph = 2 * np.pi * np.cumsum(f) / sr
        x = (np.sin(ph) + 0.45 * np.sin(2 * ph) + 0.25 * np.sin(3 * ph)) * np.sin(np.pi * tt / d) ** 0.6 * (1 + 0.25 * np.sin(2 * np.pi * 38 * tt))
        put(FX, x, t0, v)
    def peep(t0, v=0.06, f0=2600, f1=3400, d=0.12):
        tt = s.T(d); f = f0 + (f1 - f0) * tt / d; ph = 2 * np.pi * np.cumsum(f) / sr; put(FX, np.sin(ph) * np.sin(np.pi * tt / d), t0, v)
    def bell(t0, v=0.09):
        tt = s.T(3.5); x = sum(a * np.sin(2 * np.pi * f * tt) * np.exp(-tt * dk) for f, a, dk in ((220, 1, 1.0), (440, 0.6, 1.6), (587, 0.45, 2.2), (880, 0.3, 3.0), (1174, 0.2, 4)))
        put(FX, x * np.minimum(1, tt / 0.004), t0, v)
    def chains(t0, t1, rate=14, v=0.035, seed=3):
        x = t0; k = 0
        while x < t1:
            tt = s.T(0.04); f = 1800 + 900 * fx.hsh(k, seed)
            put(FX, np.sin(2 * np.pi * f * tt) * np.exp(-tt * 120) + s.filt_short(s.noise(0.04, k + seed), lo=2000, hi=7000) * np.exp(-tt * 160) * 0.6, x, v)
            x += 1.0 / rate * (0.7 + 0.6 * fx.hsh(k, seed + 1)); k += 1
    def crack(t0, v=0.08, seed=0):
        x = s.filt_short(s.noise(0.06, 300 + seed), lo=1500, hi=8000) * np.exp(-s.T(0.06) * 70); put(FX, x, t0, v)
    def music(a, b, v=1.0, bpm=96, mel=(72, 74, 76, 79, 76, 74, 72, 67), bass=(48, 43, 45, 41)):
        bt = 60 / bpm; x = a; k = 0
        while x < b - bt:
            tone(x, mel[k % len(mel)], bt * 0.95, 0.013 * v, dec=5, harm=(1.0, 0.0, 0.3), buf=MUS)
            if k % 2 == 0: tone(x, bass[(k // 2) % len(bass)], bt * 1.9, 0.02 * v, dec=2.5, harm=(1.0, 0.5, 0.25), buf=MUS)
            x += bt; k += 1
    BED += s.filt(s.rng.normal(0, 1, n), lo=90, hi=900) * 0.016                       # outdoor air
    o = T0['open']
    for i in range(3): step(o + 0.05 + i * 0.21, seed=i)
    put(FX, sfx.whoosh(0.35, 300, 1800, seed=1), o + O_TOSS - 0.12, 0.10)
    thud(o + O_LAND, 85, 0.12, 0.2); thud(o + O_LAND + 0.3, 95, 0.05, 0.15)
    put(FX, sfx.dissolve(0.6, 4), o + O_GONE, 0.18)
    tt = s.T(0.25); put(FX, np.sin(2 * np.pi * (500 + 1400 * tt / 0.25) * tt) * np.exp(-tt * 10), o + O_BACK[1] - 0.12, 0.08)   # the "bloop" back
    for i, m in enumerate((50, 47)): tone(o + O_CARD + 0.02 + i * 0.13, m, 0.12, 0.06, dec=6, harm=(1, 0, 0.5, 0, 0.3))         # error buzz
    bell(o + O_B); put(FX, sfx.impact(0.4, 220, 90, seed=5, body=0.6), o + O_B + 0.12, 0.12)
    chains(o + O_B + 0.25, o + O_D, rate=16)
    music(o + O_C, o + O_SCREECH, v=1.0, bpm=150, mel=(76, 79, 81, 79, 76, 74, 76, 79))
    for i in range(int((O_SCREECH - O_RUN) / 0.19)): step(o + O_RUN + 0.05 + i * 0.19, 0.04, seed=10 + i)
    call(o + O_SCREECH, 0.16, 1500, 600, 0.55)
    put(FX, sfx.whoosh(0.9, 160, 900, seed=7), o + O_D + 0.15, 0.22)
    for i in range(3): put(FX, sfx.whoosh(0.22, 120, 500, seed=20 + i), o + O_D + 0.2 + i * 0.28, 0.08)                         # wing beats
    tt = s.T(O_TITLE - O_D + 0.3); env_ = np.minimum(1, tt / 0.4) * np.minimum(1, (tt[-1] - tt) / 0.3)          # wind over the bridge after the shadow
    put(BED, s.filt_short(s.noise(len(tt) / sr, 77), lo=150, hi=1200) * env_ * (0.8 + 0.2 * np.sin(2 * np.pi * 0.7 * tt)), o + O_D, 0.05)
    tone(o + O_D2 - 0.2, 45, 2.6, 0.05, dec=0.8, att=0.4, buf=MUS, harm=(1.0, 0.5, 0.25))                                  # a low held note under the feather
    put(MUS, sfx.riser(1.0, 12) * 0.5, o + O_TITLE - 0.9, 0.06); thud(o + O_TITLE, 55, 0.18, 0.5)
    music(o + O_TITLE, o + O_END, v=1.1, bpm=96)
    g = T0['gate']
    for i in range(int(G_ARRIVE / 0.2)): step(g + 0.05 + i * 0.2, 0.04, seed=40 + i)
    chains(g, g + G_DROP[1], rate=9, v=0.025, seed=9)
    music(g + G_PEEK[0], g + G_CALLS[0] - 0.1, v=0.8, bpm=84, mel=(79, 81, 83, 86, 83, 81), bass=(55, 52))                   # the warm town tune inside
    call(g + G_CALLS[0], 0.10); call(g + G_CALLS[1], 0.10)
    click(g + G_CLICKS[0]); click(g + G_CLICKS[1])
    for i in range(int((G_END - G_TURN[1]) / 0.34)): step(g + G_TURN[1] + i * 0.34, 0.035, seed=60 + i)
    put(FX, sfx.impact(1.0, 80, 35, seed=2, body=1.2), g + G_DROP[1], 0.30); chains(g + G_DROP[0], g + G_DROP[1], rate=40, v=0.04)
    music(g + G_DROP[1] + 0.4, g + G_END, v=0.9, bpm=72, mel=(67, 72, 74, 76, 74, 72))
    h = T0['hatch']
    click(h + H_CLICK[0]); click(h + H_CLICK[1])
    for i, x in enumerate((0.0, 0.5, 1.6, 2.1, 2.6)): crack(h + H_CRACK[0] + x, 0.07 + 0.02 * (i % 2), seed=i)
    peep(h + H_CRACK[1] - 0.3); peep(h + H_CRACK[1] + 0.2); call(h + H_CRACK[1] + 0.25, 0.06, 900, 700, 0.3)
    for a, b in H_HOPS: peep(h + a, 0.04, 2800, 3600, 0.08); thud(h + b, 160, 0.03, 0.08)
    peep(h + H_HOPS[-1][1] + 0.1, 0.06)
    put(FX, sfx.level_up(1.2, 9), h + H_CARD, 0.08)
    tone(h + H_PRESS, 84, 0.08, 0.06, dec=20); tone(h + H_PRESS + 0.07, 91, 0.25, 0.05, dec=6, harm=(1, 0, 0.3))
    peep(h + H_PRESS + 0.5, 0.06)
    music(h + H_CRACK[1] - 0.5, h + H_END, v=1.0, bpm=88, mel=(72, 76, 79, 84, 79, 76, 74, 77))
    # music dips under the clicks (brief: "iki tik aninda muzigi asagi cek")
    env = np.ones(n)
    for c0 in (g + G_CLICKS[0], h + H_CLICK[0]):
        tt = s.t; env *= 1 - 0.8 * np.clip(np.minimum((tt - (c0 - 0.35)) / 0.2, ((c0 + 0.9) - tt) / 0.3), 0, 1)
    mix = BED + FX + MUS * env
    mix = mix / max(1e-9, np.abs(mix).max()); mix = np.tanh(mix * 2.2) / np.tanh(2.2)            # soft limiter: the slam and the bell stop setting the level
    st = np.stack([mix, mix], 1); st = st / max(1e-9, np.abs(st).max()) * 0.85
    sf_.write(path, st, sr); return path

# ================================================================== entry points
TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    ts = []
    for tok in TEST.split(','):
        n_, x = tok.split(':'); ts.append(T0[n_] + float(x))
    tw_ = int(os.environ.get('TW', '480')); th = tw_ * 9 // 16
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)).resize((tw_, th), Image.LANCZOS) for x in ts]
    per_ = int(os.environ.get('PER', '4')); rows = (len(ims) + per_ - 1) // per_
    shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30)); dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)):
        shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18)))
        n_, lt, _, _ = piece(x); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{n_} {lt:.2f}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_qe.png')); print('test written', DUR, SEQS); sys.exit()
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'quest_egg_preview.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p',
                          os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'qe')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    for i in range(a, b):
        p.stdin.write(np.clip(frame_final(i / FPS), 0, 255).astype(np.uint8).tobytes())
    p.stdin.close(); p.wait(); sys.exit()
