"""SHIFT BOARD - a wall whiteboard in an aluminium frame: SHIFT ENDS AT GAME OVER (Insert Disc 2, 10 Dec 2026; scenes/hud_control_room).
A marker tray, two magnets and a sticky note make it read as an office board even before the text resolves.
    from assets.shift_board import shift_board, board_corners, decal, LABEL
    shift_board(c, n, w=1.6, h=0.95)   # c = board centre ON the wall, n = wall normal
    decal(c, n, w, h)                  # a ready scenes.kit.Decal"""
import numpy as np
from nightkit import hd
from nightkit.textures import tag
LABEL = ('SHIFT ENDS AT', 'GAME OVER')
WHITE = (226, 228, 222); FRAME = (150, 154, 160); TRAY = (120, 124, 130); NOTE = (240, 220, 80); MAG = (40, 90, 200)
def _axes(n): n = hd.nz(np.asarray(n, float)); up = np.array([0, 1.0, 0]); r = hd.nz(np.cross(n, up)); return n, up, r      # r = the reader's right
def shift_board(c, n, w=1.6, h=0.95):
    c = np.asarray(c, float); n, up, r = _axes(n); Q = []
    R = np.column_stack([r, up, n])
    Q += tag(hd.bx(c + n * 0.02, R, (w / 2 + 0.04, h / 2 + 0.04, 0.02), FRAME), 'metal')
    Q += tag(hd.bx(c + n * 0.025, R, (w / 2, h / 2, 0.02), WHITE), None)
    Q += tag(hd.bx(c + n * 0.07 - up * (h / 2 + 0.03), R, (w * 0.35, 0.02, 0.05), TRAY), 'metal')
    Q += hd.bx(c + n * 0.1 - up * (h / 2 + 0.0) + r * 0.1, R, (0.07, 0.012, 0.012), (200, 30, 30))       # a red marker in the tray
    Q += hd.bx(c + n * 0.048 + r * (w / 2 - 0.2) - up * (h / 2 - 0.18), R @ hd.Rz(0.12), (0.11, 0.11, 0.003), NOTE)   # sticky note
    for sx in (-1, 1): Q += hd.bx(c + n * 0.05 + r * sx * (w / 2 - 0.12) + up * (h / 2 - 0.1), R, (0.03, 0.03, 0.012), MAG)
    return Q
def board_corners(c, n, w=1.6, h=0.95):
    c = np.asarray(c, float); n, up, r = _axes(n); m = c + n * 0.047; ww, hh = w / 2 - 0.06, h / 2 - 0.12
    m = m + up * 0.05
    return [m - r * ww + up * hh, m + r * ww + up * hh, m + r * ww - up * hh, m - r * ww - up * hh]
def decal(c, n, w=1.6, h=0.95):
    from scenes.kit import Decal, rows_centered
    return Decal(board_corners(c, n, w, h), rows_centered(LABEL, (150, 64), (30, 40, 120), 2, cols=[(30, 40, 120), (200, 30, 30)]), (150, 64))
