"""Reusable Quest Egg cast, props, sets and 16:9 NightKit asset previews."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from functools import lru_cache
import math
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(os.environ.get('NIGHTKIT_ROOT', Path(__file__).resolve().parents[1]))
sys.path[:0] = [str(ROOT), str(ROOT / 'examples')]

from nightkit import font, hd, look, motion, post
from nightkit.engine import Camera, Renderer, tiled_plane
from nightkit.zraster import zrender


I = np.eye(3)
TAU = math.tau
PI = math.pi
SLATE = (72, 100, 113)
FEATHERS = ((54, 89, 101), (72, 118, 124), (94, 139, 138), (107, 149, 139))
CREAM = (226, 198, 140)
BEAK = (222, 159, 63)
DARK = (42, 35, 31)
WOOD = ((112, 78, 54), (135, 92, 59), (151, 109, 73))
STONE = ((128, 124, 119), (143, 137, 126), (155, 148, 132), (112, 113, 109))
IRON = (82, 91, 99)
BRASS = (169, 124, 66)
GATE_LIFT = 2.30
DRUM_Y = 5.19
DRUM_Z = 0.72
DRUM_RADIUS = 0.235
CHAIN_Z = DRUM_Z + DRUM_RADIUS + 0.012
CHAIN_X = (-0.76, 0.76)
MERCHANT = hd.spec(
    h=1.71, build=1.16, skin=(216, 162, 115), hair=(63, 47, 36), hair_style='short',
    beard=(67, 43, 33), eye=(102, 79, 48), brow=(69, 45, 33),
    tunic=(153, 85, 57), tunic2=(125, 66, 49), skirt=0.34, pants=(74, 66, 66),
    boots=(72, 56, 48), belt=(73, 43, 35), buckle=(194, 144, 76), collar=(214, 172, 117),
    cloak=(111, 52, 69), cloak_len=0.64,
)


def vec(p):
    return np.asarray(p, dtype=float)


def poly(q, points, color, inside=None):
    face = hd.face(points, color, inside)
    if face is not None:
        q.append(face)


@lru_cache(maxsize=1)
def knight_assets():
    import dragon_taxes
    return dragon_taxes


def knight(pose, helmet_on=True):
    """Series knight. As in hd.human, pose receives the joint positions."""
    original = knight_assets()
    faces = original.knight(pose)
    from nightkit.textures import tag_nearest, KNIGHT_REFS
    tag_nearest(faces, KNIGHT_REFS, max_dist=26, force=True)       # material tags (textures, 10 Dec): his grey tunic is steel, not cloth
    if helmet_on:
        return faces
    return faces[:-len(original.knight_helmet(pose))]


def merchant(pose):
    q = hd.human(MERCHANT, pose)
    c, r = pose['_head'], pose['_RH']
    cap = c + r @ vec((0, 0.085, -0.017))
    q += hd.ellip(cap, r @ hd.Rz(-0.14), (0.119, 0.098, 0.124), 12, 6, (105, 49, 63),
                  v1=0.59 * PI, closed=False)
    q += hd.bx(cap + r @ vec((0.0, -0.004, 0.105)), r @ hd.Rx(0.08),
               (0.094, 0.016, 0.063), (113, 56, 67))
    q += hd.bx(cap + r @ vec((0.081, 0.032, 0.07)), r @ hd.Rz(0.3),
               (0.021, 0.021, 0.012), (211, 152, 74))
    chest, torso = pose['_chest'], pose['_RW']
    q += hd.bx(chest + torso @ vec((-0.082, 0.034, 0.113)), torso @ hd.Rz(-0.18),
               (0.027, 0.031, 0.013), (203, 147, 73))
    return q


def feather(q, root, tip, width, upper, color):
    """Tapered feather with a raised quill and two flat colour fields."""
    root, tip = vec(root), vec(tip)
    forward = hd.nz(tip - root)
    side = hd.nz(np.cross(forward, upper)) * width
    shoulder = root * 0.57 + tip * 0.43
    ridge = shoulder + vec(upper) * width * 0.31
    # The raised ridge makes each side non-planar. Triangles keep its depth local to the feather.
    for edge, shade in ((shoulder + side, color), (shoulder - side, hd.shade(color, 0.81))):
        poly(q, [root, edge, ridge], shade)
        poly(q, [edge, tip, ridge], shade)


def eye(q, c, r, side, size, color):
    normal = hd.nz(r @ vec((side * 0.83, 0.04, 0.55)))
    q += hd.ellip(c, r, (size * 1.08, size, size), 9, 5, (55, 48, 42))
    p = c + normal * size * 0.72
    q += hd.ellip(p, r, (size * 0.75, size * 0.79, size * 0.76), 9, 5, color)
    pupil = p + normal * size * 0.58
    q += hd.ellip(pupil, r, (size * 0.43, size * 0.59, size * 0.43), 8, 5, (35, 34, 36))
    q += hd.ellip(pupil + normal * size * 0.36 + r @ vec((0, size * 0.25, 0)), r,
                  (size * 0.15,) * 3, 6, 4, (251, 237, 198))


def beak(q, c, r, size, call):
    def w(x, y, z):
        return c + r @ (vec((x, y, z)) * size)

    left, right = w(-0.17, -0.045, 0.21), w(0.17, -0.045, 0.21)
    bridge, front, hook = w(0, 0.16, 0.27), w(0, 0.062, 0.56), w(0, -0.108, 0.53)
    for s, corner in enumerate((left, right)):
        poly(q, [corner, bridge, front], hd.shade(BEAK, 0.91 + 0.12 * s))
        poly(q, [corner, front, hook], hd.shade(BEAK, 0.83 + 0.13 * s))
    lower = w(0, -0.073 - 0.19 * call, 0.45)
    poly(q, [left, hook, right], hd.shade(BEAK, 0.65))
    poly(q, [left, lower, right], (151, 95, 51))
    poly(q, [left, lower, hook], (102, 59, 51))
    poly(q, [right, hook, lower], (102, 59, 51))
    for side in (-1, 1):
        q += hd.ellip(w(side * 0.086, 0.038, 0.369), r, (0.015 * size, 0.011 * size, 0.024 * size),
                      7, 4, (118, 78, 52))


def rock_bird(base=(0, 0, 0), yaw=0.0, *, turn=0.0, bow=0.0, call=0.0, wings=0.0, step=None):
    """Mother, facing local +Z. bow/call/wings are 0..1, turn and step are radians."""
    base, r = vec(base), hd.Ry(yaw)
    bob = 0 if step is None else 0.035 * math.cos(2 * step)

    def w(x, y, z):
        return base + r @ vec((x, y, z))

    def body_color(i, j, p):
        slate = hd.mix(FEATHERS[0], FEATHERS[2], motion.smooth((p[1] + 0.48) / 0.95))
        chest = motion.smooth((p[2] - 0.44) / 0.30) * motion.smooth((0.35 - p[1]) / 0.50)
        return hd.mix(slate, (178, 126, 85), chest * 0.82)

    q = hd.ellip(w(0, 1.16 + bob, -0.13), r @ hd.Rx(-0.14), (0.58, 0.59, 0.86),
                 16, 10, SLATE, colfn=body_color)
    for side in (-1, 1):
        phase = 0 if step is None else step + (PI if side < 0 else 0)
        stride = 0 if step is None else 0.23 * math.sin(phase)
        rise = 0 if step is None else 0.11 * max(0, math.cos(phase))
        knee, heel = w(side * 0.27, 0.59, -0.06), w(side * 0.32, 0.13 + rise, 0.16 + stride)
        q += hd.limb(w(side * 0.25, 0.90 + bob, -0.04), knee, 0.18, 0.108, FEATHERS[0], n=8, m=1)
        q += hd.limb(knee, heel, 0.083, 0.052, (166, 113, 66), n=7, m=1)
        for toe in (-1, 0, 1):
            end = w(side * 0.32 + toe * 0.10, 0.058 + rise, 0.40 + stride - 0.054 * abs(toe))
            q += hd.limb(heel, end, 0.045, 0.029, (184, 128, 72), n=6, m=1)
            q += hd.limb(end, end + r @ vec((0, -0.029, 0.062)), 0.030, 0.004, (59, 54, 50), n=5, m=1)
        shoulder = w(side * 0.43, 1.32 + bob, 0.14)
        wing = r @ hd.Ry(-side * (0.19 + wings * 0.67)) @ hd.Rz(side * (0.04 + wings * 0.24))
        q += hd.ellip(shoulder + wing @ vec((side * (0.10 + wings * 0.05), 0.015, -0.32)), wing,
                      (0.22 + 0.05 * wings, 0.235, 0.54), 12, 7, FEATHERS[1],
                      colfn=lambda i, j, p: hd.mix(FEATHERS[0], FEATHERS[2], motion.smooth((p[1] + .22) / .44)))
        for i in range(7):
            # Flight feathers leave from the back edge of the wing cover, with their roots buried inside it.
            a = shoulder + wing @ vec((side * (0.09 + i * 0.017), .11 - .033 * i, -.63 - .010 * i))
            b = shoulder + wing @ vec((side * (0.17 + i * (0.024 + wings * 0.023)), .14 - .060 * i, -1.18 + .021 * i))
            feather(q, a, b, .065, wing @ vec((side * .87, .43, 0)), hd.mix(FEATHERS[1], FEATHERS[0], i / 8))
    for i in range(-2, 3):
        feather(q, w(i * 0.081, 1.18 + bob, -0.73), w(i * 0.19, 1.36 + bob, -1.52 + 0.09 * abs(i)),
                0.13, r @ vec((0, 1, 0)), FEATHERS[(i + 2) % 4])
    head = w(0, 1.93 + bob - 0.61 * bow, 0.56 + 0.62 * bow)
    turn_r = r @ hd.Ry(turn) @ hd.Rx(0.61 * bow)
    neck = [w(0, 1.41 + bob, 0.30), w(0, 1.59 + bob - 0.23 * bow, 0.40 + 0.32 * bow), head]
    right = r @ vec((1, 0, 0))
    front = [hd.nz(np.cross(right, neck[min(i + 1, 2)] - neck[max(i - 1, 0)])) for i in range(3)]

    def throat(i, j):
        feather_color = hd.mix(FEATHERS[1], FEATHERS[2], 0.22 + max(0, i) * 0.22)
        band = motion.smooth((math.sin((j + 0.5) * TAU / 16) - 0.43) / 0.51)
        return hd.mix(feather_color, (172, 156, 110), band * (0.68 + 0.12 * max(0, i)))

    q += hd.loft(neck, [right] * 3, front, [(0.33, 0.33), (0.30, 0.29), (0.236, 0.224)],
                 16, FEATHERS[1], cap0=False, cap1=False, colfn=throat)
    q += hd.ellip(head, turn_r, (0.30, 0.32, 0.32), 13, 8, FEATHERS[2],
                  colfn=lambda i, j, p: hd.mix(hd.mix(FEATHERS[1], FEATHERS[2], 0.36 + .32 * max(0, p[1]) / .32),
                                               CREAM, motion.smooth((p[2] - 0.13) / .14) * motion.smooth((0.12 - p[1]) / .22)))
    for i in range(-2, 3):
        feather(q, head + turn_r @ vec((i * 0.056, 0.23, -0.07)),
                head + turn_r @ vec((i * 0.105, 0.50 - abs(i) * 0.056, -0.34 - abs(i) * 0.027)),
                0.078, turn_r @ vec((0, 0.9, 0.5)), FEATHERS[(i + 3) % 4])
    for side in (-1, 1):
        eye(q, head + turn_r @ vec((side * 0.237, 0.061, 0.172)), turn_r, side, 0.070, (247, 188, 95))
        a = head + turn_r @ vec((side * 0.209, 0.148, 0.243))
        b = head + turn_r @ vec((side * 0.30, 0.138, 0.119))
        q += hd.limb(a, b, 0.027, 0.020, FEATHERS[0], n=6, m=1)
    beak(q, head, turn_r, 1.0, call)
    return q


def chick(base=(0, 0, 0), yaw=0.0, *, tilt=0.0, call=0.0, pop=0.0):
    base, r = vec(base), hd.Ry(yaw)

    def w(x, y, z):
        return base + r @ vec((x, y, z))

    q = hd.ellip(w(0, 0.23 + pop, -0.036), r, (0.185, 0.20, 0.22), 12, 8, CREAM,
                 colfn=lambda i, j, p: CREAM if p[2] > 0.03 else (183, 151, 95))
    for side in (-1, 1):
        q += hd.ellip(w(side * 0.149, 0.245 + pop, -0.064), r @ hd.Rz(-side * 0.19),
                      (0.087, 0.10, 0.13), 9, 6, (151, 140, 104))
        q += hd.limb(w(side * 0.072, 0.105 + pop, 0), w(side * 0.080, 0.024 + pop, 0.12),
                     0.023, 0.02, (193, 129, 67), n=6, m=1)
    head, hr = w(0, 0.433 + pop, 0.095), r @ hd.Rz(tilt)
    q += hd.ellip(head, hr, (0.162, 0.161, 0.153), 13, 8, CREAM,
                  colfn=lambda i, j, p: (203, 168, 105) if p[1] > 0.09 or p[2] < -0.05 else CREAM)
    for i in (-1, 0, 1):
        feather(q, head + hr @ vec((0.037 * i, 0.12, 0.031)), head + hr @ vec((0.062 * i, 0.25 - 0.018 * abs(i), -0.041)),
                0.034, hr @ vec((0, 0.8, 0.6)), FEATHERS[2] if i == 0 else (195, 153, 99))
    for side in (-1, 1):
        eye(q, head + hr @ vec((side * 0.115, 0.035, 0.097)), hr, side, 0.041, (165, 132, 81))
    beak(q, head, hr, 0.40, call)
    # Scale about the ground anchor so the same model fits inside the hero's helmet.
    for face in q:
        face['p'] = [tuple(base + (vec(p) - base) * 0.74) for p in face['p']]
        face['c'] = base + (face['c'] - base) * 0.74
    return q


def egg(center, yaw=0.0, *, opening=0.0):
    """One shell geometry from intact (0) through cracked to open (1). Center is y=.37 at ground."""
    c, r = vec(center), hd.Ry(yaw)
    q = []
    wedges = 20
    jag = (0.03, -0.10, 0.07, -0.055, 0.084, -0.021, 0.04, -0.08, 0.03, -0.10)
    pivot = vec((0, 0.02, -0.23))
    opening = float(np.clip(opening, 0, 1))
    for top in (False, True):
        rings = []
        for i in range(9):
            ring = []
            for j in range(wedges):
                seam = 1.45 + jag[j % len(jag)]
                a = motion.lerp(0.015, seam, i / 8) if top else motion.lerp(seam, PI - 0.015, i / 8)
                angle = TAU * j / wedges
                rad = 0.285 * math.sin(a) * (1 - 0.19 * math.cos(a))
                p = vec((rad * math.sin(angle), 0.365 * math.cos(a), rad * math.cos(angle)))
                if top:
                    p = pivot + hd.Rx(-opening * 1.48) @ (p - pivot) + vec((0, opening * 0.07, 0))
                ring.append(c + r @ p)
            rings.append(ring)
        for i, (near, far) in enumerate(zip(rings, rings[1:])):
            for j in range(wedges):
                k = (j + 1) % wedges
                height = i + 0.5 if top else i + 8.5
                color = hd.mix((228, 227, 192), (185, 209, 183), height / 16)
                if (5 * (i + (0 if top else 8)) + 7 * j) % 31 in (0, 1, 2) and i not in (0, 7):
                    color = hd.mix(color, (103, 145, 122), .67)
                poly(q, [near[j], near[k], far[k]], color)
                poly(q, [near[j], far[k], far[j]], color)
        pole = rings[0] if top else rings[-1]
        poly(q, pole, (225, 225, 190) if top else (185, 205, 179))
        if opening > 0:
            rim = rings[-1] if top else rings[0]
            for j in range(wedges):
                a, b = rim[j], rim[(j + 1) % wedges]
                poly(q, [a, b, b + vec((0, -0.01, 0)), a + vec((0, -0.01, 0))], (113, 150, 128))
    return q


def hatch_layers(progress, center=(0, 0.37, 0)):
    """Start with an opaque shell, then lift its lid before the chick appears."""
    center = vec(center)
    opening = motion.smooth((progress - 0.18) / 0.49) * 0.94
    q = egg(center, opening=opening)
    if progress >= 0.53:
        rise = motion.smooth((progress - 0.51) / 0.34)
        base = center + vec((0.02, -0.254 + 0.227 * rise, 0.042))
        q += chick(base, yaw=0.25, tilt=0.19 * math.sin(progress * 12), call=0.31 * rise)
    return q


def helmet(center, yaw=0.0):
    """The series knight's helmet set down crown-first, opening up."""
    c = vec(center)
    r = hd.Ry(yaw) @ hd.Rz(PI)
    q = knight_assets().knight_helmet({'_head': c, '_RH': r})
    q += hd.ellip(c + vec((0, -0.079, 0)), I, (0.103, 0.035, 0.109), 14, 5, (67, 69, 82))
    return q


def shield(center, r=I):
    c = vec(center)
    border = [(-0.35, 0.34), (-0.24, 0.43), (0.24, 0.43), (0.35, 0.34),
              (0.32, -0.19), (0, -0.49), (-0.32, -0.19)]
    q = []
    for sx, z, shade in ((1.0, 0.0, (171, 174, 180)), (0.88, 0.017, (53, 93, 154))):
        poly(q, [c + r @ vec((x * sx, y * sx, z)) for x, y in border], shade)
    wings = [(-0.15, 0.07), (-0.04, 0.095), (0, 0.22), (0.04, 0.095), (0.15, 0.07),
             (0.061, 0.023), (0, -0.17), (-0.061, 0.023)]
    for a, b in zip(wings, wings[1:] + wings[:1]):
        poly(q, [c + r @ vec((0, 0.045, 0.025)), c + r @ vec((*a, 0.025)),
                 c + r @ vec((*b, 0.025))], (215, 174, 100))
    for x, y in border:
        q += hd.ellip(c + r @ vec((x * 0.92, y * 0.92, 0.029)), r, (0.020, 0.020, 0.012), 7, 4, (214, 185, 126))
    for side in (-1, 1):
        q += hd.bx(c + r @ vec((side * 0.13, 0.028, -0.044)), r, (0.027, 0.17, 0.042), WOOD[0])
    return q


def crate(base, yaw=0.0, *, opening=1.0):
    base, r = vec(base), hd.Ry(yaw)
    q = hd.bx(base + r @ vec((0, 0.038, 0)), r, (0.49, 0.038, 0.38), WOOD[0])
    for i in range(4):
        y = 0.105 + 0.103 * i
        for side in (-1, 1):
            q += hd.bx(base + r @ vec((0, y, side * 0.352)), r, (0.475, 0.047, 0.025), WOOD[i % 3])
            q += hd.bx(base + r @ vec((side * 0.464, y, 0)), r, (0.026, 0.047, 0.329), WOOD[(i + 1) % 3])
    for x in (-0.43, 0.43):
        for z in (-0.374, 0.374):
            q += hd.bx(base + r @ vec((x, 0.249, z)), r, (0.049, 0.243, 0.036), WOOD[2])
    hinge = base + r @ vec((0, 0.505, -0.371))
    lid = r @ hd.Rx(-1.72 * opening)
    for i in range(6):
        q += hd.bx(hinge + lid @ vec(((i - 2.5) * 0.164, 0.018, 0.375)), lid,
                   (0.078, 0.026, 0.376), WOOD[i % 3])
    return q


def nest(base=(0, 0, 0), radius=1.05):
    c = vec(base)
    q = hd.ellip(c + vec((0, 0.035, 0)), I, (radius * 0.94, 0.15, radius * 0.78), 15, 6, (108, 85, 58))
    for i in range(72):
        a = i * 2.39996
        band = i % 5
        y = 0.095 + band * 0.047
        r = radius * (0.71 + 0.050 * band)
        p = c + vec((r * math.cos(a), y, r * 0.83 * math.sin(a)))
        end = c + vec((r * math.cos(a + 0.52), y + 0.035 * math.sin(i), r * 0.83 * math.sin(a + 0.52)))
        q += hd.limb(p, end, 0.026 + 0.009 * (i % 3), 0.020, WOOD[i % 3], n=5, m=1)
    return q


@lru_cache(maxsize=1)
def stone_bridge():
    """The Thornwood bridge from Forget Potion. Traffic runs on the X axis."""
    from forget_potion import bridge_set
    return bridge_set()


@lru_cache(maxsize=1)
def gate_walls():
    q = []
    for side in (-1, 1):
        for row in range(12):
            y = 0.21 + 0.42 * row
            for col in range(5):
                x = side * (1.56 + col * 0.69)
                q += hd.bx((x, y, 0), I, (0.337, 0.199, 0.43), STONE[(row + 2 * col + side) % 4])
        for y in (0.19, 2.12):
            q += hd.bx((side * 1.25, y, 0), I, (0.15, 0.15, 0.55), STONE[2])
        for x in (2.25, 3.8):
            q += hd.bx((side * x, 5.29, 0), I, (0.26, 0.28, 0.46), STONE[1])
        q += hd.bx((side * 2.57, 3.11, 0.53), I, (0.23, 0.72, 0.034), (128, 72, 71))
        q += hd.decal((side * 2.57, 3.16, 0.573), (0, 0, 1), (0, 1, 0), 0.13, 0.20, (202, 163, 91))
        # The uprights capture the two outside runners of the wooden gate.
        for depth in (-0.21, 0.22):
            q += hd.bx((side * 1.111, 1.72, depth), I, (0.048, 1.72, 0.065), IRON)
        for y in (0.47, 1.41, 2.35):
            q += hd.bx((side * 1.13, y, 0.29), I, (0.082, 0.079, 0.048), (124, 120, 113))
    for i in range(12):
        a = PI * (i + 0.5) / 12
        cs = (1.31 * math.cos(a), 1.96 + 1.31 * math.sin(a), 0.01)
        q += hd.bx(cs, hd.Rz(a - PI / 2), (0.185, 0.18, 0.52), STONE[i % 4])
    # An enclosed pocket accepts the full-height gate. Narrow chain guides remain in front of the pocket.
    for i in range(6):
        x = (i - 2.5) * 0.427
        for j, y in enumerate((3.57, 3.94, 4.31, 4.68, 5.03)):
            q += hd.bx((x, y, 0.416), I, (0.214, 0.186, 0.137), STONE[(i + 3 * j) % 4])
        q += hd.bx((x, 4.32, -0.39), I, (0.214, 0.88, 0.12), STONE[(i + 1) % 4])
    q += hd.bx((0, 5.38, 0.24), I, (1.32, 0.13, 0.94), STONE[2])
    for x in CHAIN_X:
        for offset in (-0.086, 0.086):
            q += hd.bx((x + offset, 4.24, CHAIN_Z - 0.08), I, (0.018, 0.74, 0.035), IRON)
    for x in (-1.115, 1.115):
        q += hd.bx((x, DRUM_Y - 0.15, DRUM_Z), I, (0.12, 0.14, 0.18), WOOD[0])
    q += hd.bx((1.70, 1.38, .566), I, (.155, .24, .088), (106, 99, 86))
    return q


def gate(open_amount=1.0):
    """Oak portcullis, 0 sealed and 1 high enough for an unobstructed approach."""
    q, rise = [], GATE_LIFT * float(np.clip(open_amount, 0, 1))
    for i in range(-4, 5):
        x = i * 0.245
        q += hd.bx((x, 1.29 + rise, 0), I, (0.060, 1.17, 0.071), WOOD[(i + 1) % 3])
        q += hd.limb((x, 0.205 + rise, 0), (x, 0.016 + rise, 0), 0.069, 0.005, IRON, n=6, m=1)
        if i < 4:
            q += hd.bx((x + 0.1225, 0.50 + rise, 0), I, (0.120, 0.032, 0.062), WOOD[1])
    for y in (0.62, 1.43, 2.36):
        q += hd.bx((0, y + rise, 0.043), I, (1.103, 0.073, 0.077), WOOD[0])
        q += hd.bx((0, y + rise, 0.126), I, (1.105, 0.035, 0.014), IRON)
        for i in range(-4, 5):
            q += hd.bx((i * .245, y + rise, .148), hd.Rz(PI / 4), (.021, .021, .012), (149, 137, 112))
    return q


def chain_link(q, center, angle):
    center = vec(center)
    r = hd.Ry(angle)
    outer, inner = [], []
    for i in range(8):
        u = TAU * i / 8
        outer.append(center + r @ vec((0.046 * math.cos(u), 0.079 * math.sin(u), 0)))
        inner.append(center + r @ vec((0.024 * math.cos(u), 0.056 * math.sin(u), 0)))
    for i in range(8):
        j = (i + 1) % 8
        tone = (136, 137, 128) if i in (0, 1, 2) else (75, 81, 87)
        poly(q, [outer[i], outer[j], inner[j], inner[i]], tone)


def brake_grip(brake):
    return vec((1.70, 1.42, .71)) + hd.Rz(-0.45 - 0.72 * brake) @ vec((-.34, .07, 0))


def gate_mechanism(open_amount=1.0, brake=0.0):
    """A released brake lets the gate descend on two tracks and unwind the visible chains."""
    rise = GATE_LIFT * float(np.clip(open_amount, 0, 1))
    rim = DRUM_RADIUS
    shaft_angle = rise / rim
    q = hd.limb((-1.11, DRUM_Y, DRUM_Z), (1.43, DRUM_Y, DRUM_Z), .058, .058, IRON, n=9, m=1)
    for x in CHAIN_X:
        origin = vec((x, DRUM_Y, DRUM_Z))
        q += hd.limb(origin - vec((.115, 0, 0)), origin + vec((.115, 0, 0)), rim, rim, WOOD[0], n=13, m=1)
        for side in (-1, 1):
            start = origin + vec((side * .115, 0, 0))
            q += hd.limb(start, start + vec((side * .034, 0, 0)), rim + .025, rim + .025, IRON, n=13, m=1)
        for i in range(8):
            r = hd.Rx(shaft_angle + TAU * i / 8)
            q += hd.bx(origin + r @ vec((0, rim, 0)), r, (.107, .016, .031), BRASS if i == 0 else WOOD[1])

        bottom = 2.42 + rise
        q += hd.bx((x, bottom - .045, .49), I, (.038, .026, .39), IRON)
        q += hd.limb((x, bottom - .046, .82), (x, bottom + .027, CHAIN_Z), .028, .028, IRON, n=7, m=1)
        chain = np.arange(bottom + .062, DRUM_Y - .055, .117)
        for j, y in enumerate(chain):
            chain_link(q, (x, float(y), CHAIN_Z), .38 + (j % 2) * PI / 2)
        if DRUM_Y - float(chain[-1]) > .115:
            chain_link(q, (x, DRUM_Y - .038, CHAIN_Z), .38 + (len(chain) % 2) * PI / 2)
        for j in range(5):
            a = shaft_angle + 0.38 * j
            r = hd.Rx(a)
            p = origin + r @ vec((0, rim + .011, 0))
            q += hd.bx(p, r, (.035, .012, .022), (132, 129, 113))

    wheel = vec((1.33, DRUM_Y, DRUM_Z))
    q += hd.limb(wheel - vec((.06, 0, 0)), wheel + vec((.13, 0, 0)), .235, .235, BRASS, n=14, m=1)
    for i in range(12):
        r = hd.Rx(shaft_angle + TAU * i / 12)
        q += hd.bx(wheel + r @ vec((.057, .255, 0)), r, (.084, .041, .038), BRASS)
        if i % 3 == 0:
            q += hd.bx(wheel + r @ vec((.159, .109, 0)), r, (.012, .11, .016), (198, 155, 85))
    q += hd.limb(wheel + vec((.13, 0, 0)), wheel + vec((.205, 0, 0)), .070, .064, IRON, n=8, m=1)

    pivot = vec((1.70, 1.42, .71))
    gr = hd.Rz(-0.45 - 0.72 * brake)
    grip = brake_grip(brake)
    q += hd.limb(pivot, grip, .033, .027, IRON, n=7, m=1)
    q += hd.ellip(grip, gr, (.064, .042, .048), 8, 5, BRASS)
    q += hd.bx(pivot, I, (.046, .044, .04), BRASS)
    q += hd.limb(pivot + vec((.04, .02 * brake, -.025)), (1.50, DRUM_Y - .12, .69), .021, .021, IRON, n=5, m=1)
    return q


@lru_cache(maxsize=2)
def bridge_span(broken=True):
    """Short timber deck for the climax. Crossing runs along X; the gap is centered at X=0."""
    q = []
    for i in range(-11, 12):
        if broken and abs(i) <= 1:
            if i:
                q += hd.bx((i * .435, -.081, 0), I, (.068, .075, .62), WOOD[i % 3])
            continue
        q += hd.bx((i * 0.34, -0.081, 0), hd.Rz(0.009 * math.sin(i * 15)),
                   (0.158, 0.075, 0.62), WOOD[(i + 1) % 3])
    for side in (-1, 1):
        for x in (0.65, 1.75, 3.35):
            q += hd.bx((side * x, -0.72, -0.41), I, (0.09, 0.68, 0.098), WOOD[0])
            q += hd.bx((side * x, -0.72, 0.41), I, (0.09, 0.68, 0.098), WOOD[0])
        for z in (-0.46, 0.46):
            q += hd.bx((side * 2.03, -0.19, z), I, (1.62, 0.085, 0.07), WOOD[0])
    return q


def contact_shadow(x, z, rx, rz, y=0.005, color=(52, 62, 63)):
    points = [(x + rx * math.cos(TAU * i / 20), y, z + rz * math.sin(TAU * i / 20)) for i in range(20)]
    return [hd.face(points, color)]


@lru_cache(maxsize=1)
def studio_floor():
    return tiled_plane(-14, 14, -11, 11, -0.012, 2.4,
                       lambda i, j: ((83, 96, 94), (80, 92, 92), (84, 94, 94))[(i * 7 + j * 3) % 3])


def tree(x, z, h, tone):
    base = vec((x, 0, z))
    q = hd.bx(base + vec((0, h * 0.26, 0)), I, (h * 0.041, h * 0.27, h * 0.042), (93, 76, 58))
    for i in range(3):
        p = base + vec((0, h * (0.31 + 0.19 * i), 0))
        q += hd.lathe(p, hd.Ry(0.72 * i), [(h * (0.27 - 0.049 * i), 0), (0.018, h * 0.48)], 6,
                      hd.shade(tone, 0.9 + 0.12 * i))
    return q


@lru_cache(maxsize=1)
def gate_approach():
    q = tiled_plane(-12, 12, -10, 13, -0.012, 1.38,
                    lambda i, j: ((107, 111, 82), (117, 115, 85), (103, 106, 80))[(3 * i + j) % 3])
    q += tiled_plane(-1.64, 1.64, -9, 12, 0.002, 0.53,
                     lambda i, j: ((153, 138, 111), (143, 133, 111), (161, 146, 117))[(i * 5 + j) % 3])
    for side in (-1, 1):
        for row in (0, 1, 2):
            x = side * (3.25 + row * 2.35)
            z = -4.4 - 1.25 * (row % 2)
            y = 1.47 + 0.25 * row
            q += hd.bx((x, y * 0.57, z), I, (1.0, y * 0.57, 1.05), (175, 151, 115))
            for sx in (-1, 1):
                q += hd.bx((x + 0.57 * sx, y * 1.24, z), hd.Rz(-0.49 * sx), (0.69, 0.072, 1.19), (126, 77, 65))
                q += hd.bx((x + 0.50 * sx, y * 0.74, z + 1.057), I, (0.071, 0.10, 0.008), (234, 177, 96), emit=True)
            q += tree(side * (4.3 + row * 2.6), -1.5 - 1.9 * row, 2.2 + 0.5 * row, (91, 117, 88))
    for x in (-4.4, 4.4):
        q += hd.ellip((x, -0.23, 3.0), I, (0.85, 0.61, 1.01), 9, 5, STONE[1])
    return q


@lru_cache(maxsize=1)
def ridge():
    """Dry nest terrace. World origin is a flat resting point inside the nest."""
    q = tiled_plane(-6, 6, -4.0, 5, -0.014, 0.99,
                    lambda i, j: ((122, 119, 97), (124, 125, 102), (117, 119, 94))[(2 * i + j) % 3])
    for i in range(13):
        x = (i - 6) * 0.97
        q += hd.ellip((x, 0.21, -2.0 - 0.35 * math.sin(i)), hd.Ry(i * 0.8),
                      (0.78 + 0.14 * (i % 3), 0.65 + 0.23 * (i % 4), 0.69), 8, 6,
                      STONE[i % 4], colfn=lambda j, k, p: STONE[(j + 2 * k) % 4])
    for i in range(18):
        x = math.sin(4.3 * i) * 4.4
        z = -0.65 + math.cos(2.8 * i) * 2.1
        if abs(x) + abs(z) < 1.8:
            continue
        for blade in (-1, 0, 1):
            p = (x + 0.032 * blade, 0.002, z)
            end = (p[0] + 0.10 * blade, 0.20 + 0.038 * (i % 4), p[2] + 0.073)
            q += hd.limb(p, end, 0.023, 0.004, (122, 127, 80), n=3, m=1)
    for side in (-1, 1):
        q += tree(4.25 * side, -3.4, 3.5, (80, 112, 99))
    return q


@lru_cache(maxsize=1)
def stream_banks():
    q = tiled_plane(-7, 7, -7, 7, -0.92, 0.6,
                    lambda i, j: ((55, 93, 102), (60, 98, 105), (70, 108, 110), (63, 102, 107))[(i + 3 * j) % 4])
    for s in (-1, 1):
        q += hd.bx((4.55 * s, -0.64, 0), I, (0.83, 0.63, 5.4), (107, 108, 94))
        for k in range(10):
            z = 0.85 * (k - 5)
            q += hd.ellip((s * (3.74 + 0.28 * math.sin(k)), -0.64, z), hd.Ry(k),
                          (0.51, 0.33 + 0.065 * (k % 4), 0.39), 8, 5, STONE[(k + 2) % 4])
    return q


def draw_scene(layers, pos, target, fov, *, w=480, h=270, outdoor=False, sun_x=0.78):
    """Native internal PS1 grid. Upscale with nearest-neighbour for review."""
    target, pos = vec(target), vec(pos)
    across = hd.nz(np.cross(hd.nz(pos - target), vec((0, 1, 0))))
    key = target + hd.nz(pos - target) * 2.5 + across * 2.5 + vec((0, 3.2, 0))
    rim = target - hd.nz(pos - target) * 2.3 - across * 2.1 + vec((0, 2.1, 0))
    lights = ((tuple(key), (255, 221, 175), 1.50), (tuple(rim), (153, 198, 242), 0.83))
    fog = (149, 150, 158) if outdoor else (68, 83, 91)
    renderer = Renderer(w, h, fog=fog)
    near, far = (13.0, 36.0) if outdoor else (8.0, 18.0)
    img, _, zb = zrender(renderer, Camera.look(pos, target), layers, lights, fov=fov, fog_start=near,
                         fog_end=far, ambient=0.60 if outdoor else 0.58, return_z=True)
    arr = look.outline(np.asarray(img).astype(np.float32), zb, thr=0.13, dark=0.23, tint=(26, 29, 41))
    yy, xx = np.mgrid[0:h, 0:w]
    if outdoor:
        top, horizon = vec((89, 110, 147)), vec((233, 177, 142))
        u = np.clip(yy / (h * 0.83), 0, 1)
        sky = top + (horizon - top) * u[..., None]
        sun = ((xx - sun_x * w) ** 2 + (yy - 0.28 * h) ** 2) < (h * 0.075) ** 2
        sky[sun] = (247, 205, 150)
    else:
        radius = np.sqrt(((xx - w * 0.48) / (w * 0.70)) ** 2 + ((yy - h * 0.42) / h) ** 2)
        sky = vec((86, 104, 113)) - np.clip(radius, 0, 1)[..., None] * vec((44, 47, 45))
    arr[zb == 0] = sky[zb == 0]
    return post.ps1(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), levels=6)


def studio(layers, pos, target, fov, w, h):
    # The studio floor gives the figures scale without adding objects behind their silhouettes.
    return draw_scene([studio_floor(), *layers], pos, target, fov, w=w, h=h)


def handoff(t=1.0, *, w=480, h=270):
    u = motion.smooth(t)
    center = vec((-0.54 + 0.12 * u, 1.18 + 0.02 * u, 0.073))
    pose = dict(base=(-0.95, 0, 0), yaw=PI / 2, lean=0.10, eyes='open', mouth='smile',
                rgrip=0.35, lgrip=0.35, rh_w=center + vec((-0.13, -0.14, -0.226)),
                lh_w=center + vec((-0.13, -0.14, 0.226)), rpalm=(0, 0.8, 0.4),
                lpalm=(0, 0.82, -0.44), palm_local=False)
    layers = [ridge(), nest((1.62, -0.006, -0.62), 0.73), knight(pose),
              egg(center, yaw=0.1, opening=0.03 + u * 0.04),
              rock_bird((1.46, 0, -0.02), -PI / 2, bow=0.32 + u * 0.52, call=max(0, math.sin(t * 8)) * 0.27)]
    return draw_scene(layers, (0.06, 2.20, 5.25), (0.05, 1.13, 0.0), 47, w=w, h=h, outdoor=True, sun_x=0.48)


def gate_position(progress):
    release = motion.smooth((progress - .04) / .15) * (1 - motion.smooth((progress - .83) / .17))
    opening = 1 - motion.smooth((progress - .16) / .72)
    return opening, release


def sample(shot, u=0.0, w=480, h=270):
    if shot == 'lineup':
        layers = [contact_shadow(-1.85, 0, .34, .19), contact_shadow(-.70, 0, .35, .19),
                  contact_shadow(.93, -.18, .55, .64), contact_shadow(2.12, .24, .23, .20),
                  knight(dict(base=(-1.85, 0, 0), yaw=-0.14, mouth='neutral')),
                  merchant(dict(base=(-0.69, 0, 0), yaw=0.08, mouth='smile')),
                  rock_bird((0.93, 0, -0.15), yaw=-0.32, turn=0.22, wings=0.19),
                  chick((2.13, 0.0, 0.25), yaw=-0.26, tilt=-0.12)]
        return studio(layers, (0.40, 1.96, 5.60), (0.05, 1.05, 0.0), 54, w, h)
    if shot == 'knight':
        center = vec((0, 1.20, 0.47))
        p = dict(base=(0, 0, 0), yaw=0.0, lean=0.10, rgrip=.35, lgrip=.35,
                 rh_w=center + vec((.25, -.13, -.06)), lh_w=center + vec((-.25, -.13, -.06)),
                 rpalm=(-1, .25, 0), lpalm=(1, .25, 0), palm_local=False)
        return studio([contact_shadow(0, 0, .37, .20), knight(p), egg(center)], (1.89, 1.70, 3.45), (0, 1.05, 0.10), 54, w, h)
    if shot == 'merchant':
        p = dict(base=(0.07, 0, 0.05), yaw=-0.13, mouth='smile', eyes='half',
                 lh=(-0.35, 1.14, 0.31), rh=(0.39, 1.06, 0.20), lgrip=0.03)
        return studio([contact_shadow(.07, .05, .39, .20), merchant(p), crate((-0.74, 0, 0.38), 0.13)],
                      (1.22, 1.86, 3.35), (-.24, .94, .07), 57, w, h)
    if shot in ('bird', 'bird_profile'):
        angle = (0.26 + motion.smooth(u) * 0.75) if shot == 'bird' else 1.88
        b = rock_bird(turn=0.18 + u * .26, bow=0.08 + 0.40 * math.sin(PI * u) ** 2,
                      call=0.57 * math.sin(PI * u * 2.0) ** 2, wings=0.31 + .53 * math.sin(PI * u) ** 2)
        pos = (math.sin(angle) * 4.5, 1.98, math.cos(angle) * 4.5)
        return studio([contact_shadow(0, -0.14, .69, .74), b], pos, (0, 1.11, -0.14), 52, w, h)
    if shot == 'chick':
        layers = [contact_shadow(0, 0, .94, .40), hatch_layers(u, (-.36, .37, 0.0)), helmet((.43, .19, .08), yaw=-.32),
                  chick((.43, .091, .068), yaw=-.39, tilt=-.26 + .17 * math.sin(u * 9))]
        return studio(layers, (0.67, .84, 2.04), (0.02, .39, .02), 54, w, h)
    if shot == 'hatch':
        return studio([contact_shadow(0, 0, .43, .38), hatch_layers(u)], (.50, 1.07, 1.82), (0, .52, 0), 50, w, h)
    if shot == 'props':
        layers = [contact_shadow(0, 0, 2.30, .69), egg((-1.68, .37, .13), 0.25),
                  egg((-.88, .37, .13), 0.25, opening=.18), egg((-.06, .37, .08), .12, opening=.91),
                  helmet((.55, .17, .26), yaw=.22), shield((1.17, .51, -.05), hd.Rx(-.22) @ hd.Ry(-.17)),
                  crate((1.98, 0, -.16), .12, opening=.72)]
        return studio(layers, (0.47, 2.53, 4.73), (.21, .31, 0), 57, w, h)
    if shot == 'stone_bridge':
        return draw_scene([stone_bridge()], (8.4, 4.0, -10.1), (0, 0.68, .6), 60, w=w, h=h, outdoor=True)
    if shot == 'gap':
        return draw_scene([stream_banks(), bridge_span(),
                           shield((-.02, .002, 0), hd.Ry(PI / 2) @ hd.Rx(-PI / 2))],
                          (2.25, 3.20, 5.2), (0, -.28, .05), 65, w=w, h=h, outdoor=True)
    if shot in ('gate', 'gate_gears', 'gate_brake'):
        gap, brake = gate_position(u)
        structure = [gate_walls(), gate(gap), gate_mechanism(gap, brake)]
        if shot == 'gate_gears':
            return draw_scene(structure, (2.65, 5.11, 4.95), (.21, 4.33, .58), 47, w=w, h=h, outdoor=True)
        p = dict(base=(1.76, 0, .99), yaw=-2.05, mouth='neutral', lgrip=.66,
                 lh_w=brake_grip(brake) + vec((.018, -.012, .062)))
        layers = [gate_approach(), *structure, merchant(p), crate((2.61, 0, 1.40), .23)]
        if shot == 'gate_brake':
            return draw_scene(layers, (1.29, 1.89, 3.31), (1.58, 1.55, .68), 46, w=w, h=h, outdoor=True)
        return draw_scene(layers, (3.74, 3.39, 10.4), (.12, 2.74, 0), 61, w=w, h=h, outdoor=True)
    if shot == 'nest':
        return draw_scene([ridge(), nest(), rock_bird((-.96, 0, -.73), yaw=.39, turn=.48, bow=.39),
                           hatch_layers(.80, (.08, .46, .16))],
                          (1.46, 2.40, 4.41), (-.17, .85, -.04), 54, w=w, h=h, outdoor=True)
    if shot == 'handoff':
        return handoff(u, w=w, h=h)
    raise ValueError(shot)


STILLS = (('01_cast', 'lineup', 0), ('02_knight', 'knight', 0), ('03_merchant', 'merchant', 0),
          ('04_rock_bird', 'bird', .19), ('05_bird_profile', 'bird_profile', .35), ('06_chick_and_helmet', 'chick', .85),
          ('07_props', 'props', 0), ('08_stone_bridge', 'stone_bridge', 0), ('09_city_gate', 'gate', .53),
          ('10_broken_span', 'gap', 0), ('11_nest', 'nest', 0), ('12_handoff', 'handoff', 1),
          ('14_gate_mechanism', 'gate_gears', .65), ('15_closed_egg', 'hatch', 0))
MOTION_SHOTS = (('bird', 'KAYA KUŞU', 2.5, 0, 1), ('hatch', 'KABUĞUN AÇILMASI', 2.5, 0, 1),
                ('gate_brake', 'FREN MANDALI', 1.0, 0, .25),
                ('gate_gears', 'ZİNCİR VE TAMBUR', 2.0, .25, .73),
                ('gate', 'KIZAKLARDA İNİŞ', 1.5, .73, 1),
                ('handoff', 'TESLİM POZU', 2.5, 0, 1))
FPS = 24
QUEST_CARDS = {
    'return': ('QUEST ITEM', 'RETURN TO OWNER', (235, 187, 107)),
    'cannot_drop': ('CANNOT DROP', 'QUEST ITEM', (232, 130, 111)),
    'complete': ('QUEST COMPLETE', 'EGG RETURNED', (142, 211, 166)),
    'babysit': ('NEW QUEST: BABYSIT', 'ACCEPT', (125, 182, 233)),
}


def quest_card(img, state, *, center_x=None, y=None):
    """Draw an optional pixel-font UI card onto a full-resolution frame in place."""
    heading, detail, color = QUEST_CARDS[state]
    sc = max(2, round(img.width / 410))
    xc = img.width // 2 if center_x is None else center_x
    top = round(img.height * .08) if y is None else y
    half = max(font.width(heading, sc), font.width(detail, sc)) // 2 + sc * 8
    bottom = top + sc * 26
    d = ImageDraw.Draw(img)
    d.rectangle((xc - half, top, xc + half, bottom), fill=(29, 37, 47), outline=color, width=sc)
    d.rectangle((xc - half, top, xc + half, top + 2 * sc), fill=color)
    font.text(d, heading, xc - font.width(heading, sc) // 2, top + sc * 5, color, sc)
    font.text(d, detail, xc - font.width(detail, sc) // 2, top + sc * 15, (244, 234, 211), sc)


def cards_reference(size=(1920, 1080)):
    img = Image.new('RGB', size, (46, 54, 64))
    for i, status in enumerate(QUEST_CARDS):
        quest_card(img, status, center_x=img.width * (1 + 2 * (i % 2)) // 4,
                   y=img.height * (1 + 2 * (i // 2)) // 5)
    return img


def asset_font(size):
    for name in ('C:/Windows/Fonts/consolab.ttf', 'DejaVuSansMono-Bold.ttf'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def annotate(img, label):
    d = ImageDraw.Draw(img)
    f = asset_font(round(img.width * .020))
    x, y = int(img.width * .043), int(img.height * .069)
    d.text((x, y), label, fill=(247, 237, 214), font=f, stroke_width=2, stroke_fill=(25, 33, 38))


def motion_frame(i):
    offset = 0
    for shot, label, duration, start, stop in MOTION_SHOTS:
        count = round(duration * FPS)
        if i < offset + count:
            progress = motion.lerp(start, stop, (i - offset) / (count - 1))
            im = sample(shot, progress, 320, 180).resize((1280, 720), Image.Resampling.NEAREST)
            annotate(im, label)
            return im.tobytes()
        offset += count
    raise ValueError(i)


def render_motion(output, workers):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '1280x720',
           '-r', str(FPS), '-i', '-', '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18',
           '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(output)]
    n = round(FPS * sum(row[2] for row in MOTION_SHOTS))
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as encoder, ProcessPoolExecutor(max_workers=workers) as executor:
        for index, data in enumerate(executor.map(motion_frame, range(n), chunksize=3), 1):
            encoder.stdin.write(data)
            if index % 60 == 0:
                print(f'Motion frames {index}/{n}', flush=True)
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError('FFmpeg was unable to encode the asset preview')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out', type=Path, required=True)
    cli.add_argument('--motion', action='store_true')
    cli.add_argument('--workers', type=int, default=6)
    cli.add_argument('--shot', choices=[entry[0] for entry in STILLS])
    args = cli.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    if args.motion:
        render_motion(args.out / 'quest_egg_motion.mp4', args.workers)
        return
    for name, shot, time in STILLS:
        if args.shot is None or args.shot == name:
            im = sample(shot, time).resize((1920, 1080), Image.Resampling.NEAREST)
            im.save(args.out / f'{name}.png', optimize=True)
            print(name, flush=True)
    if args.shot is None:
        cards_reference().save(args.out / '13_hud.png', optimize=True)
        print('13_hud', flush=True)


if __name__ == '__main__':
    main()
