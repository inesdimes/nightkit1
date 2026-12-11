"""WARNING SIGN - a staked wooden plank sign: ALARM = OVERTIME (Insert Disc 2, 10 Dec 2026; scenes/moonlit_courtyard).
The guards' union notice (a stealth game's alarm means the guards work late). Text = 2D decal.
    from assets.warning_sign import warning_sign, sign_corners, decal, LABEL
    warning_sign(c, yaw=0.0, s=1.0, tilt=0.06)   # c = floor point; the plank faces local +z; 1.6 m tall
    decal(c, yaw, s, tilt)                       # a ready scenes.kit.Decal"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
LABEL = ('ALARM =', 'OVERTIME')
POST = (96, 64, 40); PLANK = (176, 136, 82); PLANK_D = (150, 112, 66); PAINT_RED = (176, 40, 30)
PW, PH, PY = 1.0, 0.56, 1.22
def _R(yaw, tilt): return hd.Ry(yaw) @ hd.Rz(tilt)
def warning_sign(c, yaw=0.0, s=1.0, tilt=0.06):
    c = np.asarray(c, float); R = _R(yaw, tilt); L = lambda p: c + R @ (np.asarray(p, float) * s); Q = []
    Q += tag(hd.bx(L((0, 0.75, -0.06)), R, (0.05 * s, 0.75 * s, 0.05 * s), POST), 'wood')
    Q += tag(hd.bx(L((0, PY, 0)), R, (PW / 2 * s + 0.04 * s, PH / 2 * s + 0.04 * s, 0.025 * s), PAINT_RED), 'wood')
    Q += tag(hd.bx(L((0, PY, 0.012)), R, (PW / 2 * s, PH / 2 * s, 0.02 * s), PLANK), 'wood')
    Q += tag(hd.bx(L((0, PY, 0.034)), R, (PW / 2 * s, 0.006 * s, 0.002 * s), PLANK_D), None)          # plank seam
    return Q
def sign_corners(c, yaw=0.0, s=1.0, tilt=0.06):
    c = np.asarray(c, float); R = _R(yaw, tilt); L = lambda p: c + R @ (np.asarray(p, float) * s)
    w, h, z = PW / 2 - 0.04, PH / 2 - 0.04, 0.036
    return [L((w, PY + h, z)), L((-w, PY + h, z)), L((-w, PY - h, z)), L((w, PY - h, z))]   # reader's left = local +x
def decal(c, yaw=0.0, s=1.0, tilt=0.06):
    from scenes.kit import Decal, rows_centered
    return Decal(sign_corners(c, yaw, s, tilt), rows_centered(LABEL, (120, 64), (150, 26, 18), 2, cols=[(160, 28, 20), (40, 26, 18)]), (120, 64))
