"""DUNGEON NIGHT SHIFT - 16:9 thumbnail (1920x1080), staged once on the lava bridge from the episode's own models:
left = the knight frozen mid-jump inside a PAUSED frame, right = the tired Final Boss on the tiny plastic chair (ice pack + PHASE 3 SURVIVOR
mug), behind = Goblin Bob with a broom, top centre = THE NIGHT SHIFT. No NEW GAME spoiler.
Run (repo root): python examples/dns_thumb.py [out.png]"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dns_common import *
import scenes.obsidian_lava_bridge as LB
import scenes.backstage_breakroom as BR
import dns_act0 as A0
from assets.ice_pack import ice_pack
from assets.coffee_mug_boss import mug, label_corners as mug_label
from assets.night_shift_props import broom
from assets.goblin_clipboard import HAT_Y
OUTP = sys.argv[1] if len(sys.argv) > 1 else os.path.join(RENDERS, 'thumbnail_16x9.png')
# staging: knight frozen at its act-0 place; the boss sits on the tiny chair facing the lens (3/4), Bob sweeps behind
KP = A0.kstate(A0.T_FREEZE + 1.0); KP['base'] = (-1.3, 0.95, 11.4); KP['yaw'] = PI + 0.35; KQ = QEA.knight(KP)
g = KP.get('_rgrip'); g = grip_pt(KP, 'r', 0.05, 0.0) if g is None else np.asarray(g, float)
sw = hd.sword(tuple(g), tuple(KP['_RW'] @ nz(np.array((0.0, 0.55, -0.85)))), KP['_rpalm'], length=0.85)
for q in sw: q['mat'] = 'metal'
KQ = KQ + sw
for q in KQ:
    if q.get('mat') == 'metal': q['col'] = tuple(int(min(255, c * k)) for c, k in zip(q['col'], (0.8, 0.92, 1.15)))
CHAIR = np.array([1.5, 0.0, 12.3]); CYAW = PI - 1.05; SIT = 0.98
rh = (0.42, 2.2, 0.78); lh = (-0.55, 1.95, -0.58)
BQ = boss_q(tuple(CHAIR), CYAW, rh=rh, lh=lh, lean=0.2, head=0.3, sword='back', sit=SIT)
chairQ = BR.chair(CHAIR, CYAW)
hw_r = boss_world(tuple(CHAIR), CYAW, rh, 0.2, SIT); mugR = hd.Ry(-2.75)
mugQ = mug(hw_r + np.array([0, -0.16, 0]), mugR, 1.0, steam_t=0.4)
packQ = ice_pack(boss_world(tuple(CHAIR), CYAW, (-0.0, 1.98, -0.55), 0.2, SIT), hd.Ry(CYAW) @ hd.Rx(PI / 2 - 0.1))
SWEEP = dict(r=body.arm(0.16, -0.22, 0.33, palm=(-1, 0, 0.2), pole=(1, -0.6, -0.4), fingers='fist'), l=body.mirror(body.arm(-0.02, 0.02, 0.3, palm=(-1, 0, 0.2), pole=(1, -0.6, -0.4), fingers='fist')),
             lean=0.22, face=('deadpan', dict(eyesR=0.6, eyesL=0.6, look=(0.0, 0.2))), head=(0.0, 0.0, 0.0))
perf = body.Performer(LT.BOB, [(-5, SWEEP)], seed=1); P = perf.at(0.0); P['base'] = (0.05, 0.0, 14.4); P['yaw'] = PI - 0.1
BobQ = goblin_q(LT.BOB, P, hat=HAT_Y); ga = grip_pt(P, 'l', 0.04, 0.0); gb = grip_pt(P, 'r', 0.04, 0.0); d = nz(gb - ga)
BobQ += broom(ga, d, (0, 1.0, 0), L=max(0.6, (ga[1] - 0.12) / max(0.2, -d[1])))
sh = shot((0.1, 1.7, 6.9), (0.15, 1.85, 12.4), 72)
RND = Renderer(W, H, fog=LB.FOG)
L = LB.lights(3.0) + [((sh['cam'][0], sh['cam'][1] + 1.5, sh['cam'][2]), (150, 172, 255), 1.3), ((0.5, 3.0, 7.5), (255, 220, 180), 1.2)]
fr = Frame3D(RND, sh, [LB.static() + LB.staff_wall(), LB.lava(3.0), LB.embers(3.0), LB.braziers(3.0), LB.secret_door(1.0), LB.door_glow(1.0),
                       KQ, BQ, chairQ, mugQ, packQ, BobQ], L, fog=(14, 44), ambient=0.3)
arr = final_rgb(fr.img)
MUG_TEX = text_tex([('PHASE 3', (196, 52, 40), 1, 4), ('SURVIVOR', (196, 52, 40), 1, 14)], (60, 24), bg=(236, 232, 222))
arr = decal(arr, fr, mug_label(hw_r + np.array([0, -0.16, 0]), mugR, 1.0), MUG_TEX, front=mugR @ np.array([0, 0, 1.0]), kmin=0.9)
# warm the boss side, cool the knight side a little (contrast), then the 2D layer: PAUSED frame round the knight + the title
img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
pts = [fr.proj(p) for q in KQ for p in q['p']]; pts = [p for p in pts if p is not None]
xs = [p[0] * S for p in pts]; ys = [p[1] * S for p in pts]; x0, x1, y0, y1 = min(xs) - 40, max(xs) + 40, min(ys) - 30, max(ys) + 40
x0 = max(30, x0); y0 = max(300, y0); y1 = min(FH - 30, y1)
for k in range(3): d.rectangle([x0 - k * 6, y0 - k * 6, x1 + k * 6, y1 + k * 6], outline=(255, 255, 255) if k == 1 else (0, 0, 0), width=6)
def big(s, x, y, sc, col, o=8):
    for ox in range(-o, o + 1, 4):
        for oy in range(-o, o + 5, 4): font.text(d, s, x + ox, y + oy, (0, 0, 0), sc, None)
    font.text(d, s, x, y, col, sc, None)
lab = 'PAUSED'; sc = 6; bx = int((x0 + x1) / 2 - font.width(lab, sc) / 2); by = int(y0 - 7 * sc - 26)
d.rectangle([bx - 18, by - 14, bx + font.width(lab, sc) + 18, by + 7 * sc + 14], fill=(24, 36, 140)); d.rectangle([bx - 18, by - 14, bx + font.width(lab, sc) + 18, by + 7 * sc + 14], outline=(240, 240, 250), width=5)
font.text(d, lab, bx, by, (255, 255, 255), sc, None)
t1 = 'THE NIGHT SHIFT'; sc = 14; tx = (FW - font.width(t1, sc)) // 2; big(t1, tx, 46, sc, (255, 214, 60), o=12)
img.save(OUTP); print('wrote', OUTP)
