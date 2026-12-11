"""QUEST BOARD - tavern notice board on two posts, a little plank roof, pinned paper notes (Insert Disc 2, 10 Dec 2026; scenes/tavern_inn).
The big note in the middle reads URGENT: 5 RATS (the oldest RPG quest); the text is a 2D decal (3D text is unreadable at 180x320).
    from assets.quest_board import quest_board, note_corners, LABEL, decal
    quest_board(c, yaw=0.0, s=1.0)        # c = floor centre between the posts; the board faces local +z; ~1.5 m wide, 2.3 m tall
    note_corners(c, yaw=0.0, s=1.0)       # TL, TR, BR, BL of the big note (world)
    decal(c, yaw, s)                      # a ready scenes.kit.Decal for the big note"""
import math
import numpy as np
from nightkit import hd
from nightkit.textures import tag
PI = math.pi
POST = (104, 66, 38); BOARD = (150, 104, 62); BOARD_D = (128, 86, 50); ROOF = (82, 52, 30)
PAPER = (232, 220, 186); PAPER_B = (214, 196, 150); PAPER_R = (226, 206, 176); PIN = (200, 40, 40)
LABEL = ('URGENT:', '5 RATS')
BW, BH, BY = 1.4, 0.95, 1.05          # board width, height, bottom edge height
NOTE_C, NOTE_W, NOTE_H = (0.0, 1.52), 0.5, 0.42
def _L(c, yaw, s): R = hd.Ry(yaw); c = np.asarray(c, float); return R, (lambda p: c + R @ (np.asarray(p, float) * s))
def quest_board(c, yaw=0.0, s=1.0):
    R, L = _L(c, yaw, s); Q = []
    for sx in (-1, 1):
        Q += tag(hd.bx(L((sx * (BW / 2 + 0.06), 1.15, -0.02)), R, (0.06 * s, 1.15 * s, 0.06 * s), POST), 'wood')
    Q += tag(hd.bx(L((0, BY + BH / 2, -0.03)), R, (BW / 2 * s, BH / 2 * s, 0.03 * s), BOARD), 'wood')
    for k in range(3):                                                                    # plank seams
        Q += tag(hd.bx(L((0, BY + 0.2 + k * 0.28, 0.0)), R, (BW / 2 * s, 0.008 * s, 0.004 * s), BOARD_D), None)
    Q += tag(hd.bx(L((0, BY + BH + 0.2, 0.05)), R @ hd.Rx(0.45), (BW / 2 * s + 0.12 * s, 0.025 * s, 0.2 * s), ROOF), 'wood')
    # small notes (blank, slightly crooked) round the big one
    for k, (x, y, w, h, a, col) in enumerate(((-0.5, 1.28, 0.26, 0.3, 0.1, PAPER_B), (0.48, 1.25, 0.24, 0.32, -0.12, PAPER_R), (-0.47, 1.72, 0.22, 0.2, -0.08, PAPER),
                                               (0.5, 1.7, 0.2, 0.24, 0.15, PAPER_B), (0.05, 1.16, 0.3, 0.14, 0.02, PAPER_R))):
        Q += tag(hd.bx(L((x, y, 0.006)), R @ hd.Rz(a), (w / 2 * s, h / 2 * s, 0.003 * s), col), 'canvas')
        Q += hd.bx(L((x, y + h / 2 - 0.03, 0.012)), R, (0.012 * s, 0.012 * s, 0.006 * s), PIN)
    Q += tag(hd.bx(L((NOTE_C[0], NOTE_C[1], 0.008)), R, (NOTE_W / 2 * s + 0.02 * s, NOTE_H / 2 * s + 0.02 * s, 0.003 * s), PAPER), 'canvas')
    for sx in (-1, 1): Q += hd.bx(L((sx * 0.2, NOTE_C[1] + 0.2, 0.014)), R, (0.014 * s, 0.014 * s, 0.006 * s), PIN)
    return Q
def note_corners(c, yaw=0.0, s=1.0):
    R, L = _L(c, yaw, s); x, y = NOTE_C; w, h = NOTE_W / 2, NOTE_H / 2
    return [L((x + w, y + h, 0.013)), L((x - w, y + h, 0.013)), L((x - w, y - h, 0.013)), L((x + w, y - h, 0.013))]   # reader's left = local +x
def decal(c, yaw=0.0, s=1.0):
    from scenes.kit import Decal, rows_centered
    return Decal(note_corners(c, yaw, s), rows_centered(LABEL, (100, 84), (150, 24, 18), 2, cols=[(170, 26, 20), (40, 30, 24)]), (100, 84))
