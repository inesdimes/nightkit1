"""UNPICKED LOOT STORY - 16:9 thumbnail (1920x1080): crying Gary big in the foreground with a [TRASH] tag, the knight walks out into the light behind him.
No support group, no paint, no shop (twist kept). Run (repo root): python examples/uls_thumb.py [out.png]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import uls_act1 as A
from uls_common import *
import scenes.boss_loot_hall as BL
OUTP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ULS_RENDERS, 'unpicked_loot_story_thumb.png')
T = 13.2; sh = dict(cam=(0.75, 0.5, 5.1), tgt=(-6.0, 1.12, 5.35), fov=62)
G = V((-0.42, 0.0, 4.68)); R = hd.Ry(PI / 2 + 0.12) @ hd.Rz(0.05); f = Face(open=0.0, look=(-0.5, 0.35), brow=-1.0, smile=-1, wide=1.15, tear=0.45)
KW = Act(KS, [(-5.0, A.RUN)], [(0.0, (-1.0, 4.75)), (3.0, (-6.6, 4.8))], stride=0.42, seed=3); P = KW.P(2.3); kq = knight_q(P)
L = [(p, c, k * 0.6) for p, c, k in BL.lights(T, 1.0, 0.0, 0.0)] + [((0.6, 1.3, 4.3), (255, 226, 196), 0.9), ((-5.6, 1.8, 5.0), (255, 226, 160), 3.2)]
fr = Frame3D(A.RND, sh, [A.STATIC, BL.dynamic(T, 1.0, 0.0, 0.0), A.LOOT.faces(T, 0.0, beams=False), LF.gary(G, R, 1.15, f, t=1.0), kq], L, fog=BL.FOG_RANGE, ambient=BL.AMBIENT * 0.6)
img = Image.fromarray(np.clip(final_rgb(fr.img), 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
def big(s, x, y, sc, col, o=12):
    for ox in range(-o, o + 1, 4):
        for oy in range(-o, o + 5, 4): font.text(d, s, x + ox, y + oy, (0, 0, 0), sc, None)
    font.text(d, s, x, y, col, sc, None)
big('YOU LEFT', 1130, 80, 15, WHT); big('HIM HERE?!', 1010, 220, 14, YEL)
img.save(OUTP); print('wrote', OUTP)
