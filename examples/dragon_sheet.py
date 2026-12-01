"""Model sheet for the red series dragon (nightkit/dragon.py), laid out like Enes's sprite reference (1 Dec 2026):
front / top / side, flying + standing + roar + gallop. Writes ../renders/dragon/dragon_sheet.png (+ a 3 s turntable gif-like strip).
  python examples/dragon_sheet.py"""
import os, sys, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, hd, dragon as DG

PI = math.pi; V = np.array
W = H = 300
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'renders', 'dragon'); os.makedirs(OUT, exist_ok=True)
def shot(P, cam_pos, tgt, fov=50, fly=False):
    Q = DG.dragon(P); R = Renderer(W, H, fog=(236, 232, 226)); cam = Camera.look(tuple(cam_pos), tuple(tgt))
    c = V(tgt, float); L = [(tuple(c + V((4, 6, 5))), (255, 244, 230), 2.6), (tuple(c + V((-5, 3, -3))), (200, 210, 240), 1.0), (tuple(V(cam_pos, float) * 0.5 + c * 0.5), (255, 230, 210), 0.8)]
    img, vi, zb = zrender(R, cam, [Q], L, fov=fov, fog_start=60, fog_end=200, ambient=0.45, return_z=True)
    a = look.outline(np.asarray(img).astype(np.float32), zb)
    return Image.fromarray(np.clip(post.upscale(post.ps1(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), levels=6), 2), 0, 255).astype(np.uint8))
def fly_pose(flap=0.0):
    return dict(base=(0, 2.0, 0), fly=True, wing=1.0, flap=flap, head=(0.0, 2.3, 2.9), hpitch=0.1, tail=0.0, lie=0.3)
def stand_pose(): return dict(base=(0, 0, 0), wing=0.15, head=(0.0, 2.9, 2.3), hpitch=0.1, tail=0.25, lie=0.55)
def roar_pose():
    P = dict(base=(0, 0, 0), wing=0.85, flap=0.25, head=(0.0, 2.6, 2.6), hpitch=0.45, jaw=1.0, lie=0.6, tail=-0.3)
    P['rpaw'] = (1.0, 0.6, 2.0); return P
def run_pose(ph):
    P = dict(base=(0, 0, 0), wing=0.25, head=(0.0, 2.2, 2.9), hpitch=-0.05, tail=0.0, jaw=0.3, lie=0.4); return DG.run(P, ph, 1.0)
cells = [
    ('FLY FRONT', fly_pose(0.0), (0, 3.2, 15.0), (0, 2.6, 0), 52),
    ('FLY TOP', fly_pose(0.25), (0.01, 17.0, -0.5), (0, 2.0, -0.6), 50),
    ('FLY SIDE', fly_pose(0.3), (15.0, 3.0, -0.6), (0, 2.6, -0.8), 52),
    ('STAND FRONT', stand_pose(), (2.5, 2.4, 10.5), (0, 1.8, 0), 52),
    ('STAND SIDE', stand_pose(), (12.0, 2.3, -0.6), (0, 1.6, -0.8), 52),
    ('ROAR 3/4', roar_pose(), (7.5, 2.4, 8.5), (0, 2.2, 0), 54),
    ('RUN 1', run_pose(0.0), (12.0, 2.0, -0.4), (0, 1.5, -0.6), 52),
    ('RUN 2', run_pose(PI * 0.66), (12.0, 2.0, -0.4), (0, 1.5, -0.6), 52),
    ('RUN 3', run_pose(PI * 1.33), (12.0, 2.0, -0.4), (0, 1.5, -0.6), 52),
]
ims = []
for name, P, cp, tg, fov in cells:
    im = shot(P, cp, tg, fov); d = ImageDraw.Draw(im); d.text((8, 8), name, fill=(40, 30, 30)); ims.append(im)
sheet = Image.new('RGB', (3 * 602, 3 * 602), (250, 248, 244))
for i, im in enumerate(ims): sheet.paste(im, ((i % 3) * 602, (i // 3) * 602))
sheet.save(os.path.join(OUT, 'dragon_sheet.png')); print(os.path.join(OUT, 'dragon_sheet.png'))
