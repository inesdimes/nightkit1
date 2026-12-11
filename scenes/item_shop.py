"""ITEM SHOP - modular set (Insert Disc 2, 10 Dec 2026). Palette: warm gold lantern light + dark burgundy and wood shelves.
The RPG merchant's shop: burgundy walls over a wood wainscot, the counter across the room, tall shelves of glowing potions behind
it (plus a shield and crossed swords on display), a brass lantern hanging over the counter, the NO REFUNDS sign on an iron arm.
Under the counter, behind it: the trapdoor where every piece of sold junk goes (open a crack, a cold glow inside).
Props: assets/shop_counter (+ trapdoor), assets/trash_pile_props (the junk pile you just sold), assets/shop_sign (NO REFUNDS).
Easter egg board over the shelves: WE BUY ANYTHING (see Mimic Shop, 26 Nov).

World: floor y = 0, room x in [-XW, XW], z in [0, ZD] (the shelf wall is z = ZD), ceiling CEIL.
    import scenes.item_shop as IS
    IS.static()  IS.dynamic(t, trap=0.22)  IS.lights(t)  IS.DECALS  IS.CAMS[...]
    IS.COUNTER_C (yaw PI: customers stand at z < COUNTER_C[2])  IS.TRAP_C  IS.PILE_C  IS.LANTERN
Stills: python tools/scene_catalog.py item_shop"""
import math
import numpy as np
from nightkit import hd
from scenes import kit
from scenes.kit import box, q, shot, Decal, rows_centered
from assets.shop_counter import shop_counter, trapdoor, TOP_Y
from assets.trash_pile_props import trash_pile, broken_bucket
from assets.shop_sign import shop_sign, decal as sign_decal

PI = math.pi
NAME = 'item_shop'
PALETTE = 'warm gold lantern light + dark burgundy and wood shelves'
XW, ZD, CEIL = 4.5, 8.0, 3.7
BURG = (104, 34, 46); BURG_D = (84, 26, 38); WOOD = (96, 58, 34); WOOD_D = (70, 42, 24); WOOD_L = (128, 82, 48)
PLANK_A = (92, 58, 36); PLANK_B = (78, 48, 30); GOLD = (232, 186, 90)
POTIONS = ((220, 40, 50), (60, 120, 240), (70, 210, 90), (240, 190, 50), (170, 70, 220))
FOG = (26, 12, 12); FOG_RANGE = (9.0, 24.0); AMBIENT = 0.2
COUNTER_C = np.array([0.0, 0.0, 5.0]); COUNTER_W = 4.2
TRAP_C = np.array([1.1, 0.0, 6.0]); PILE_C = np.array([-1.0, 0.0, 3.9])
LANTERN = np.array([1.6, 2.45, 4.4])
SIGN_C = np.array([XW, 2.75, 3.2]); SIGN_YAW = PI                                     # right wall, the board reads from the door
EGG = kit.plate_z(-2.2, 2.2, 3.05, 3.5, ZD - 0.06, -1)

def static():
    Q = []
    Q += kit.tiles_floor(-XW, XW, 0, ZD, 0.0, 0.45, lambda i, j: PLANK_A if (i + j // 4) % 2 else PLANK_B, 'wood')
    Q += kit.tiles_ceiling(-XW, XW, 0, ZD, CEIL, 1.5, lambda i, j: WOOD_D, 'wood')
    wain = lambda i, j: WOOD if i % 2 else WOOD_D; paper = lambda i, j: BURG if i % 2 else BURG_D           # striped wallpaper
    for x in (-XW, XW):
        Q += kit.wall_x(x, 0, ZD, 0, 1.0, 0.5, 1.0, wain, 'wood'); Q += kit.wall_x(x, 0, ZD, 1.0, CEIL, 0.35, 2.7, paper, 'cloth')
    Q += kit.wall_z(ZD, -XW, XW, 0, 1.0, 0.5, 1.0, wain, 'wood'); Q += kit.wall_z(ZD, -XW, XW, 1.0, CEIL, 0.35, 2.7, paper, 'cloth')
    Q += kit.wall_z(0.0, -XW, XW, 0, CEIL, 0.5, 3.7, paper, 'cloth')
    for z in (2.0, 4.6, 7.2): Q += box(-XW, XW, CEIL - 0.25, CEIL, z - 0.12, z + 0.12, WOOD_D, mat='wood')
    # the shelf wall: uprights, five boards, potions, crates, a display shield + crossed swords
    for x in (-3.9, -1.3, 1.3, 3.9): Q += box(x - 0.07, x + 0.07, 0, 3.0, ZD - 0.55, ZD - 0.02, WOOD_D, mat='wood')
    for k, y in enumerate((0.35, 0.9, 1.45, 2.0, 2.55)):
        Q += box(-3.95, 3.95, y - 0.05, y, ZD - 0.55, ZD - 0.02, WOOD_L, mat='wood')
        if k == 0:
            for x in (-3.2, -2.3, 2.3, 3.2): Q += box(x - 0.36, x + 0.36, y, y + 0.48, ZD - 0.5, ZD - 0.08, WOOD, top=WOOD_L, mat='wood')       # crates
            continue
        for j in range(11):
            x = -3.6 + j * 0.72 + 0.12 * (k % 2)
            col = POTIONS[(j * 3 + k) % 5]
            Q += hd.potion(np.array([x, y, ZD - 0.3]), None, liquid=col, fill=0.55 + 0.4 * ((j + k) % 3) / 2, glow=0.8, scale=2.3)
    sh = np.array([-XW + 0.12, 2.15, 2.6]); Rs = hd.Rz(PI / 2)                                    # display shield + crossed swords, left wall
    for a in (-0.65, 0.65):
        d = np.array([0, math.cos(a), math.sin(a)]); Q += hd.sword(sh + np.array([-0.04, 0, 0]) - d * 0.55, d, np.array([1.0, 0, 0]), length=1.0)
    Q += kit.retag(hd.ellip(sh + np.array([0.04, 0, 0]), Rs, (0.06, 0.42, 0.5), 10, 3, (170, 40, 40)), {}, 'metal')
    Q += kit.retag(hd.ellip(sh + np.array([0.09, 0, 0]), Rs, (0.03, 0.12, 0.14), 6, 2, GOLD), {}, 'metal')
    Q += box(-2.3, 2.3, 3.0, 3.55, ZD - 0.08, ZD - 0.03, (40, 22, 14), mat='wood')                # the easter egg board
    # the counter (customers at z < 5), a bucket on it, the junk pile at its foot, a stool, a barrel of swords
    Q += shop_counter(COUNTER_C, PI, COUNTER_W)
    Q += broken_bucket(np.array([-1.2, TOP_Y, 4.95]), 0.5, 0.9)
    Q += trash_pile(PILE_C, 0.3, 1.1)
    Q += kit.cyl((2.9, 0, 3.0), 0.32, 0.0, 0.62, 8, WOOD, top=WOOD_L, mat='wood')
    for k in range(5):
        a = k * 1.25; Q += hd.sword(np.array([2.9 + 0.12 * math.cos(a), 0.55, 3.0 + 0.12 * math.sin(a)]), np.array([0.08 * math.cos(a), 1.0, 0.08 * math.sin(a)]), np.array([1.0, 0, 0]), length=0.7)
    Q += box(-XW + 0.05, -XW + 0.6, 0, 0.9, 6.3, 7.6, WOOD, top=WOOD_L, mat='wood')               # a chest-high cabinet back left
    return Q
def dynamic(t, trap=0.22):
    Q = trapdoor(TRAP_C, 0.0, trap)
    if trap > 0.05: Q += kit.box(TRAP_C[0] - 0.4, TRAP_C[0] + 0.4, 0.004, 0.006, TRAP_C[2] - 0.3, TRAP_C[2] + 0.3, (60, 90, 120), emit=True)  # cold glow below
    Q += shop_sign(SIGN_C, SIGN_YAW, t)
    f = 0.92 + 0.08 * math.sin(t * 7) * math.sin(t * 3.1)
    c = LANTERN
    Q += kit.box(c[0] - 0.14, c[0] + 0.14, c[1] - 0.2, c[1] + 0.16, c[2] - 0.14, c[2] + 0.14, tuple(int(v * f) for v in (255, 214, 120)), emit=True)
    for sy in (-1, 1): Q += kit.box(c[0] - 0.18, c[0] + 0.18, c[1] + sy * 0.2 - 0.03, c[1] + sy * 0.2 + 0.03, c[2] - 0.18, c[2] + 0.18, (120, 90, 40), mat='metal')
    Q += kit.box(c[0] - 0.01, c[0] + 0.01, c[1] + 0.23, CEIL, c[2] - 0.01, c[2] + 0.01, (40, 30, 20))
    return Q
def lights(t, trap=0.22):
    f = 0.92 + 0.08 * math.sin(t * 7) * math.sin(t * 3.1)
    L = [(tuple(LANTERN - np.array([0, 0.3, 0])), (255, 196, 110), 2.6 * f), ((0.0, 2.6, 7.0), (255, 180, 100), 1.1), ((-3.0, 2.5, 2.5), (255, 170, 90), 0.8)]
    if trap > 0.05: L.append((tuple(TRAP_C + np.array([0, 0.3, 0])), (90, 140, 200), 0.6 * trap / 0.22))
    return L

DECALS = [sign_decal(SIGN_C, SIGN_YAW, 1.0), Decal(EGG, rows_centered(('WE BUY ANYTHING',), (200, 30), GOLD, 2), (200, 30))]
CAMS = {
    '16x9': dict(wide=shot((-0.8, 1.9, 0.5), (0.2, 1.15, 7.9), 78),
                 behind=shot((2.9, 1.7, 7.4), (0.6, 0.3, 4.6), 70),
                 counter=shot((-1.6, 1.4, 2.2), (0.2, 1.3, 6.0), 62)),
    '9x16': dict(hook=shot((-0.9, 1.5, 1.6), (-0.1, 1.2, 7.9), 62),
                 trapdoor=shot((2.4, 1.6, 7.3), (1.1, 0.1, 5.7), 58),
                 sign=shot((1.2, 1.7, 0.8), (3.6, 2.3, 3.2), 54)),
}
