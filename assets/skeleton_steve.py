"""SKELETON STEVE - the breakroom skeleton who tapes his ribs back on (Insert Disc 2, 10 Dec 2026; Dungeon Night Shift acts 2 + 4).
Built on the Skeleton Archer rig (examples/skeleton_archer_assets.py: archer_rig IK + archer_parts), without quiver / pauldron.
    from assets.skeleton_steve import steve, steve_rig, loose_rib, tape_roll, tape_strip, RIBS
    rig = steve_rig(base, yaw, sit=0.0, lean=0.05, right_hand=None, left_hand=None, head_yaw=0, head_pitch=0, feet=None)
    steve(rig, off=(), taped=(), jaw=0.06, arm_off=False)   # off = ribs not on the body; taped = ribs with a grey tape strip
    loose_rib(rig_or_points, c=None, R=None)                  # one rib on its own: at its body place moved to world c with rotation R
    tape_roll(c, R)  tape_strip(a, b, w)                      # duct tape roll / a stretched strip between two world points"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
import skeleton_archer_assets as SKA

PI = math.pi
RIBS = SKA.RIB_ORDER
TAPE = (168, 172, 176); TAPE_D = (128, 132, 138)
def steve_rig(base, yaw=0.0, sit=0.0, lean=0.05, right_hand=None, left_hand=None, head_yaw=0.0, head_pitch=0.0, feet=None):
    """sit = hips drop (m); feet default forward of the chair when sitting"""
    base = np.asarray(base, float); R = hd.Ry(yaw)
    rf = lf = None
    if sit > 0:
        rf = base + R @ np.array([0.16, 0.075, 0.42]); lf = base + R @ np.array([-0.16, 0.075, 0.4])
    if feet is not None: rf, lf = feet
    return SKA.archer_rig(base, yaw, lean=lean, crouch=sit, head_yaw=head_yaw, head_pitch=head_pitch,
                          right_hand=right_hand, left_hand=left_hand, right_foot=rf, left_foot=lf)
def steve(rig, off=(), taped=(), jaw=0.06, arm_off=False):
    removed = tuple(off) + ('quiver', 'pauldron') + (('arm_l', 'hand_l') if arm_off else ())
    parts = SKA.archer_parts(rig, removed=removed, jaw=jaw)
    Q = [q for v in parts.values() for q in v]; tag(Q, 'bone')
    for name in taped:
        if name in off: continue
        p = SKA.rib_points(rig, name); Q += tape_strip(p[1] + (p[2] - p[1]) * 0.35, p[1] + (p[2] - p[1]) * 0.65, 0.05, out=rig['chest'] @ np.array([0, 0, 1.0]))
    return Q
def rib_points(rig, name): return SKA.rib_points(rig, name)
def loose_rib(points, c=None, R=None):
    P = [np.asarray(p, float) for p in points]; cen = np.mean(P, axis=0)
    if c is not None:
        R = np.eye(3) if R is None else np.asarray(R, float); P = [np.asarray(c, float) + R @ (p - cen) for p in P]
    Q = SKA.rib_faces(tuple(P)); tag(Q, 'bone'); return Q
def tape_strip(a, b, w=0.05, out=(0, 0, 1.0)):
    a = np.asarray(a, float); b = np.asarray(b, float); d = hd.nz(b - a); o = hd.nz(np.asarray(out, float)); sd = hd.nz(np.cross(d, o)) * w / 2
    a = a + o * 0.028; b = b + o * 0.028
    Q = [q for q in (hd.face([a - sd, b - sd, b + sd, a + sd], TAPE, closed=False), hd.face([a + sd, b + sd, b - sd, a - sd], TAPE_D, closed=False)) if q]
    for q in Q: q['wind'] = None; q['mat'] = 'canvas'
    return Q
def arm_bones(shoulder, elbow, wrist):
    Q = SKA.bone_segment(shoulder, elbow, .038) + SKA.bone_segment(elbow, wrist, .028); tag(Q, 'bone'); return Q
def tape_roll(c, R=None):
    c = np.asarray(c, float); R = np.eye(3) if R is None else np.asarray(R, float)
    Q = hd.lathe(c - R @ np.array([0, 0.025, 0]), R, [(0.065, 0.0), (0.065, 0.05)], 12, TAPE)
    Q += hd.lathe(c - R @ np.array([0, 0.026, 0]), R, [(0.035, 0.0), (0.035, 0.052)], 10, (120, 96, 70), cap0=False, cap1=False)
    tag(Q, 'canvas'); return Q
