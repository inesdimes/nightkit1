"""Procedural assets for Fast Travel. Run with --out PATH for a 270x480-panel preview.

Units are metres, +Y up. Portal faces local +Z, approach is from +Z toward
the threshold at Z=0. All base transforms use world position and Y yaw in
radians. Held props take a 3x3 local-to-world rotation. Characters face local
+Z; viewed from +Z toward -Z, +X is screen-left. Camera FOV is horizontal.
Only the preview writes files. All asset builders return NightKit face lists.
"""

from functools import lru_cache
import math

import numpy as np

from nightkit import hd
from nightkit.engine import transform

I = np.eye(3)
STONE = ((122, 132, 132), (141, 146, 139), (155, 151, 134), (100, 114, 120))
MORTAR = (88, 102, 107)
BRONZE = (130, 102, 63)
PORTAL_OPEN = (99, 246, 232)
PORTAL_COMBAT = (254, 86, 65)

PORTAL_INNER_RADIUS = 1.52
PORTAL_SPRING_Y = 1.60
PORTAL_CLEAR_HEIGHT = PORTAL_SPRING_Y + PORTAL_INNER_RADIUS
RING_RADIUS = 1.60
RING_CENTER = (0.0, 0.0, 1.76)
DECK_Y = 0.0
LANDING_HALF_WIDTH = 2.12
LANDING_EDGE_Z = 3.80
BRIDGE_HALF_WIDTH = 1.40
BRIDGE_JOIN_Z = 10.80
SLAB_BOUNDS = {"first": (5.12, 6.34), "last": (LANDING_EDGE_Z, 5.12)}

MEDAL_RADIUS = 0.13
MEDAL_BELT_TIE = (0.0, 0.325, 0.0)
MEDAL_WRIST_CENTER = (0.0, 0.228, 0.0)
MEDAL_HANDOFF_GRIPS = ((-0.116, 0.010, 0.0), (0.116, 0.010, 0.0))
CLUB_GRIP = (0.0, 0.0, 0.0)
CLUB_IMPACT = (0.0, 0.96, 0.0)
CLUB_GROUND_TIP = (0.0, 1.10, 0.0)


def _place(faces, base, rotation):
    origin = np.asarray(base, dtype=float)
    return transform([face.copy() for face in faces], lambda vertex: tuple(origin + rotation @ vertex))


def portal_anchors(base=(0, 0, 0), yaw=0.0):
    """World points for the threshold and two actors staged in depth in the ring."""
    origin, rotation = np.asarray(base, dtype=float), hd.Ry(yaw)
    points = {
        "threshold": (0.0, 0.0, 0.0),
        "ring_center": RING_CENTER,
        "knight_ready": (0.38, 0.0, 0.77),
        "troll_ready": (-0.55, 0.0, 2.49),
    }
    anchors = {name: tuple(origin + rotation @ point) for name, point in points.items()}
    anchors["front"] = tuple(rotation[:, 2])
    return anchors


@lru_cache(maxsize=1)
def _arch_mesh():
    faces = []
    for side in (-1, 1):
        x = side * 1.685
        for row in range(4):
            faces += hd.bx((x, 0.20 + 0.40 * row, 0), I, (0.172, 0.196, 0.285),
                           STONE[(row + (side > 0)) % len(STONE)])
        faces += hd.bx((side * 1.78, 0.087, 0), I, (0.26, 0.082, 0.37), STONE[1])
        for depth in (-0.306, 0.306):
            faces += hd.bx((x, 1.26, depth), hd.Rz(math.pi / 4), (0.077, 0.077, 0.020), BRONZE)
            faces += hd.bx((x, 0.98, depth), I, (0.060, 0.027, 0.015), STONE[3])
    for index in range(11):
        start = index * math.pi / 11 + 0.008
        end = (index + 1) * math.pi / 11 - 0.008
        polar = ((PORTAL_INNER_RADIUS, start), (1.86, start),
                 (1.86, end), (PORTAL_INNER_RADIUS, end))
        sides = [[(radius * math.cos(angle), PORTAL_SPRING_Y + radius * math.sin(angle), depth)
                  for radius, angle in polar] for depth in (-0.29, 0.29)]
        faces += hd.rings_mesh(sides, STONE[index % len(STONE)] if index != 5 else STONE[2])
    for depth in (-0.309, 0.309):
        faces += hd.bx((0, 3.27, depth), hd.Rz(math.pi / 4), (0.104, 0.104, 0.028), BRONZE)
    return faces


def portal_arch(base=(0, 0, 0), yaw=0.0):
    """Static two-sided masonry, shared by the bridge and the destination."""
    return _place(_arch_mesh(), base, hd.Ry(yaw))


@lru_cache(maxsize=1)
def _aperture_outline():
    radius = PORTAL_INNER_RADIUS - 0.032
    return ((radius, 0.07), *((radius * math.cos(angle), PORTAL_SPRING_Y + radius * math.sin(angle))
                             for angle in np.linspace(0, math.pi, 17)), (-radius, 0.07))


def _light_face(points, color):
    face = hd.face(points, color, emit=True)
    face["nobias"] = True
    return face


def portal_energy(base=(0, 0, 0), yaw=0.0, *, time=0.0, openness=1.0, combat=0.0):
    """Animated aperture plus floor ring. openness=0 leaves the aperture empty.

    combat=1 gives a red floor ring. The caller drives openness and combat
    independently when closing, reopening or showing the arrival portal.
    """
    openness = float(np.clip(openness, 0, 1))
    combat = float(np.clip(combat, 0, 1))
    edge_color = hd.mix(PORTAL_OPEN, PORTAL_COMBAT, combat)
    ring_x, _, ring_z = RING_CENTER
    faces = []
    for index in range(40):
        a, b = index * math.tau / 40, (index + 1) * math.tau / 40
        inner = RING_RADIUS - 0.072
        points = [(ring_x + radius * math.cos(angle), 0.012, ring_z + radius * math.sin(angle))
                  for radius, angle in ((inner, a), (RING_RADIUS, a), (RING_RADIUS, b), (inner, b))]
        pulse = 0.84 + 0.16 * math.sin(index * 0.65 - time * 5.5)
        faces.append(_light_face(points, hd.shade(edge_color, pulse)))

    if openness > 0.002:
        center = np.array((0.0, 1.48, 0.0))
        points = [center + openness * (np.array((x, y, 0.0)) - center)
                  for x, y in _aperture_outline()]
        for index, start in enumerate(points):
            end = points[(index + 1) % len(points)]
            band = 0.50 + 0.38 * math.sin(index * 0.95 - time * 3.7)
            inner_a = center + 0.945 * (start - center)
            inner_b = center + 0.945 * (end - center)
            faces.append(_light_face([center, inner_a, inner_b],
                                     hd.mix((25, 97, 119), (69, 180, 177), band)))
            faces.append(_light_face([inner_a, start, end, inner_b], hd.shade(edge_color, 0.86 + 0.14 * band)))
        for index in range(12):
            y = 0.28 + 2.17 * ((0.089 * index + time * 0.58) % 1)
            x = 0.92 * math.sin(index * 2.4 + time * 1.2)
            w = 0.013 + (index % 3) * 0.006
            for depth in (-0.008, 0.008):
                corners = ((x, y - 0.065), (x + w, y), (x, y + 0.065), (x - w, y))
                points = [center + openness * (np.array((px, py, depth)) - center) for px, py in corners]
                faces.append(_light_face(points, (159, 252, 226)))
    return _place(faces, base, hd.Ry(yaw))


def medallion_anchors(center=(0, 0, 0), rotation=I):
    """World tie, wrist opening, two handoff edges and the readable face normal."""
    origin = np.asarray(center, dtype=float)
    points = {"belt_tie": MEDAL_BELT_TIE, "wrist_opening": MEDAL_WRIST_CENTER,
              "left_edge_grip": MEDAL_HANDOFF_GRIPS[0], "right_edge_grip": MEDAL_HANDOFF_GRIPS[1]}
    result = {name: tuple(origin + rotation @ point) for name, point in points.items()}
    result["face_normal"] = tuple(rotation[:, 2])
    return result


@lru_cache(maxsize=1)
def _medallion_mesh():
    body, rim, bare = (188, 129, 58), (124, 77, 42), (220, 174, 89)
    profile = (MEDAL_RADIUS, MEDAL_RADIUS, 0.109) + (MEDAL_RADIUS,) * 13
    angles = np.linspace(0, math.tau, len(profile), endpoint=False)
    outline = [(r * math.cos(a), r * math.sin(a)) for r, a in zip(profile, angles)]
    rings = [[(x * scale, y * scale, depth) for x, y in outline]
             for scale, depth in ((0.91, -0.024), (1.0, -0.014), (1.0, 0.014), (0.91, 0.024))]
    faces = hd.rings_mesh(rings, rim, cap0=False, cap1=False)
    for sign in (-1, 1):
        boundary = rings[0] if sign < 0 else rings[-1]
        for index, current in enumerate(boundary):
            following = boundary[(index + 1) % len(boundary)]
            faces.append(hd.face([(0, 0, sign * 0.024), current, following],
                                 bare if index % 5 != 2 else body, (0, 0, 0)))
    boot = (77, 52, 38)
    for outline in (
        ((-0.062, -0.047), (0.054, -0.047), (0.071, -0.031), (0.061, -0.012), (-0.060, -0.012)),
        ((-0.058, -0.014), (0.027, -0.015), (0.010, 0.012), (0.009, 0.062), (-0.051, 0.061)),
    ):
        # Split the L-shaped stamp into convex pieces for the z-raster.
        first = outline[0]
        for index in range(1, len(outline) - 1):
            triangle = (first, outline[index], outline[index + 1])
            faces.append(hd.face([(x, y, 0.026) for x, y in triangle], boot, (0, 0, 0)))
    faces += hd.bx((0, 0.132, 0), I, (0.030, 0.023, 0.025), rim)
    for index in range(12):
        start, end = index * math.tau / 12, (index + 1) * math.tau / 12
        a, b = [(0.090 * math.cos(u), 0.230 + 0.090 * math.sin(u), 0.0)
                for u in (start, end)]
        faces += hd.limb(a, b, 0.009, 0.009, (90, 58, 40), n=5, m=1, cap0=False, cap1=False)
    return [face for face in faces if face is not None]


def medallion(center=(0, 0, 0), rotation=I):
    """One crested medallion and its closed leather wrist loop."""
    return _place(_medallion_mesh(), center, rotation)


@lru_cache(maxsize=1)
def _club_mesh():
    profile = ((0.038, -0.14), (0.055, -0.105), (0.045, 0.16), (0.069, 0.54),
               (0.118, 0.81), (0.137, 0.98), (0.095, 1.10))
    rings = [[((r * (1.04 if i % 2 == 0 else 0.96)) * math.cos(i * math.tau / 7), y,
               r * math.sin(i * math.tau / 7)) for i in range(7)] for r, y in profile]
    wood = ((120, 81, 48), (140, 97, 55), (155, 110, 64))
    faces = hd.rings_mesh(rings, wood[0], colfn=lambda i, j: wood[(i + j * 2) % len(wood)])
    for y in (-0.067, -0.015, 0.036, 0.088):
        faces += hd.limb((0, y - 0.011, 0), (0, y + 0.011, 0), 0.054, 0.054,
                         (80, 54, 37), n=7, m=1)
    return faces


def troll_club(grip=(0, 0, 0), rotation=I):
    """Troll's club, +Y from the grip toward the head; use CLUB_IMPACT for contact."""
    return _place(_club_mesh(), grip, rotation)


def bridge_anchors(base=(0, 0, 0), yaw=0.0):
    """Static deck edges and the two independent slab pivots in world coordinates."""
    origin, rotation = np.asarray(base, dtype=float), hd.Ry(yaw)
    points = {"shore_join": (0, DECK_Y, BRIDGE_JOIN_Z), "landing_edge": (0, DECK_Y, LANDING_EDGE_Z)}
    points.update({name + "_pivot": (0, -0.18, (start + end) / 2)
                   for name, (start, end) in SLAB_BOUNDS.items()})
    return {name: tuple(origin + rotation @ point) for name, point in points.items()}


def _masonry_deck(width, length, rows, columns):
    faces = hd.bx((0, -0.207, 0), I, (width, 0.135, length / 2), MORTAR)
    dx, dz = 2 * width / columns, length / rows
    for row in range(rows):
        for column in range(columns):
            x = -width + (column + 0.5) * dx
            z = -length / 2 + (row + 0.5) * dz
            color = STONE[(row * 3 + column * 2 + row // 2) % len(STONE)]
            faces += hd.bx((x, -0.039, z), I, (dx / 2 - 0.008, 0.039, dz / 2 - 0.008), color)
    return faces


@lru_cache(maxsize=1)
def _bridge_mesh():
    faces = _place(_masonry_deck(LANDING_HALF_WIDTH, 5.22, 10, 8), (0, 0, 1.19), I)
    far_start = SLAB_BOUNDS["first"][1]
    far_length = BRIDGE_JOIN_Z - far_start
    faces += _place(_masonry_deck(BRIDGE_HALF_WIDTH, far_length, 8, 5),
                    (0, 0, far_start + far_length / 2), I)
    # Abutment edges end before the moving deck. The river stays visible through a gap.
    faces += hd.bx((0, -1.35, 0.88), I, (2.04, 1.06, 2.45), STONE[3])
    faces += hd.bx((0, -1.43, 9.25), I, (1.32, 1.15, 1.53), STONE[3])
    for side in (-1, 1):
        for row in range(7):
            faces += hd.bx((side * 1.35, 0.155, 6.66 + row * 0.57), I, (0.112, 0.155, 0.272), STONE[row % 4])
        for z in (-1.02, 3.53):
            faces += hd.bx((side * 1.95, 0.145, z), I, (0.16, 0.145, 0.16), STONE[1])
    return faces


def bridge_static(base=(0, 0, 0), yaw=0.0):
    """Portal landing and shore-side approach with a genuine gap for the loose slabs."""
    return _place(_bridge_mesh(), base, hd.Ry(yaw))


@lru_cache(maxsize=2)
def _slab_mesh(name):
    start, end = SLAB_BOUNDS[name]
    length = end - start - 0.018
    faces = _place(_masonry_deck(BRIDGE_HALF_WIDTH, length, 3, 5), (0, 0.18, 0), I)
    for x, z in ((-1.05, -0.36), (-0.45, 0.29), (0.61, -0.30), (1.03, 0.27)):
        faces += hd.bx((x, -0.22, z), hd.Rz(0.13 * x), (0.235, 0.10, 0.108), STONE[3])
    return faces


def bridge_slab(name, base=(0, 0, 0), yaw=0.0, *, offset=(0, 0, 0), pitch=0.0, roll=0.0):
    """First/last loose deck slab. Offset is portal-local in metres; angles in radians."""
    if name not in SLAB_BOUNDS:
        raise ValueError("slab name must be 'first' or 'last'")
    start, end = SLAB_BOUNDS[name]
    pivot = np.array((0.0, -0.18, (start + end) / 2)) + offset
    rotation = hd.Ry(yaw)
    origin = np.asarray(base, dtype=float) + rotation @ pivot
    return _place(_slab_mesh(name), origin, rotation @ hd.Rz(roll) @ hd.Rx(pitch))


def _preview(output):
    from PIL import Image, ImageDraw
    from nightkit.engine import Camera, Renderer, tiled_plane
    from nightkit.zraster import zrender
    from examples import bridge_troll, quest_egg_assets, skeleton_archer_assets

    renderer = Renderer(270, 480, fog=(171, 198, 215))
    light = ((-3, 8, 4), (255, 240, 215), 5.2)
    floor = tiled_plane(-6, 6, -4, 12, -0.018, 1.1,
                        lambda i, j: ((143, 143, 121), (135, 140, 120))[(i + j) % 2])

    def frame(pos, target, layers, fov=53):
        picture, _ = zrender(renderer, Camera.look(pos, target), layers,
                          lights=[light], fov=fov, ambient=0.72, fog_start=9, fog_end=42)
        return picture

    architecture = portal_arch()
    bridge = bridge_static()
    all_slabs = [bridge_slab(name) for name in SLAB_BOUNDS]
    river = tiled_plane(-18, 18, -5, 14, -2.65, 3.0,
                        lambda i, j: ((80, 146, 163), (90, 156, 170))[(i + 2 * j) % 2])
    knight_yaw = 2.18
    knight_base = np.array((0.32, 0.0, 1.35))
    knight_rotation = hd.Ry(knight_yaw)
    shield_center = knight_base + knight_rotation @ np.array((-0.30, 0.89, 0.21))
    shield_rotation = hd.Ry(knight_yaw - 0.32)
    shield_grip = shield_center + shield_rotation @ np.array((-0.16, 0.0, -0.112))
    knight_pose = dict(base=tuple(knight_base), yaw=knight_yaw, lean=0.12, eyes='open', mouth='grit',
                       lf=(-0.15, 0.045, 0.27), rf=(0.14, 0.08, -0.25),
                       lh_w=tuple(shield_grip), lpalm=tuple(-shield_rotation[:, 2]),
                       lpalm_local=False, lpole_c=(-1, -0.35, 0), lgrip=0.66)
    troll_yaw = 2.48
    troll_pose = dict(base=(-0.79, 0.0, 2.31), yaw=troll_yaw, lean=0.10, eyes='open', mouth='neutral',
                      lf=(-0.22, 0.05, -0.20), rf=(0.23, 0.08, 0.25),
                      rh=(0.40, 1.27, 0.35), lh=(-0.45, 1.14, 0.27), rgrip=0.76)
    knight = quest_egg_assets.knight(knight_pose)
    troll = bridge_troll.troll(troll_pose)
    shield = skeleton_archer_assets.shield(shield_center, shield_rotation, damage=0)
    posed_gift = medallion(knight_base + knight_rotation @ np.array((0.25, 0.71, 0.13)),
                           knight_rotation @ hd.Rz(0.24))
    club_rotation = hd.Ry(troll_yaw) @ hd.Rz(-0.36) @ hd.Rx(-0.54)
    club_grip = troll_pose['_rwrist'] + 0.09 * troll_pose['_rdir']
    held_club = troll_club(club_grip, club_rotation)

    shots = [
        ("PORTAL OPEN / FRONT", frame((0, 1.95, 6.0), (0, 1.45, 0), [floor, architecture, portal_energy()])),
        ("COMBAT LOCK / SIDE", frame((5.35, 2.5, 4.75), (0, 1.25, 0.75),
                                    [floor, architecture, portal_energy(openness=0, combat=1)])),
        ("MEDALLION / FACE + EDGE", frame((0.04, 0.13, 1.32), (0, 0.075, 0),
                                         [medallion((-0.19, 0, 0)), medallion((0.19, 0, 0), hd.Ry(1.43))], 40)),
        ("CLUB / FRONT + SIDE", frame((0, 0.47, 2.25), (0, 0.45, 0),
                                     [troll_club((-0.28, 0, 0)), troll_club((0.28, 0, 0), hd.Ry(math.pi / 2))], 39)),
        ("BRIDGE / BOTH SLABS", frame((7.3, 5.8, 9.3), (0, -0.15, 4.4),
                                     [river, bridge, *all_slabs, architecture, portal_energy()], 62)),
        ("BRIDGE / FIRST FALL", frame((7.3, 5.8, 9.3), (0, -0.15, 4.4),
                                     [river, bridge, bridge_slab("last"),
                                      bridge_slab("first", offset=(0.16, -0.98, 0.10), pitch=0.53, roll=0.19),
                                      architecture, portal_energy(openness=0, combat=1)], 62)),
        ("BRIDGE / BOTH FALLEN", frame((7.3, 5.8, 9.3), (0, -0.15, 4.4),
                                      [river, bridge, bridge_slab("last", offset=(0.08, -1.10, 0.06), pitch=-0.51),
                                       architecture, portal_energy(openness=0, combat=1)], 62)),
        ("9:16 / FRAME-ONE MOCK", frame((1.93, 1.50, 1.02), (0, 1.30, 1.34),
                                      [river, bridge, *all_slabs, architecture, portal_energy(),
                                       troll, held_club, knight, shield, posed_gift], 67)),
    ]
    sheet = Image.new("RGB", (4 * 270, 2 * 503), (24, 25, 29))
    draw = ImageDraw.Draw(sheet)
    for index, (label, picture) in enumerate(shots):
        x, y = index % 4 * 270, index // 4 * 503
        if index == 7:
            cover = ImageDraw.Draw(picture)
            for row, line in enumerate(("WHY DO FIGHTS", "BLOCK FAST", "TRAVEL?")):
                cover.text((135, 20 + 16 * row), line, fill="white", stroke_width=2,
                           stroke_fill=(30, 43, 50), anchor="mt")
        sheet.paste(picture, (x, y))
        draw.text((x + 9, y + 484), label, fill=(235, 242, 242))
    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output)


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("out/fast_travel_assets.png"))
    _preview(parser.parse_args().out)
