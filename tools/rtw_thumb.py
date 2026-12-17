"""ps1_rainy_town_walk_1h thumbnail (16:9, 1280x720): one frame of the walk (optionally a custom camera via RTW_CAM) + pixel title.
  python tools/rtw_thumb.py <global T> [out.png] [variant]
  RTW_CAM=x,y,z,yaw_deg,pitch_deg RTW_FOV=60 python tools/rtw_thumb.py 2183 out.png porch"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'examples')); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
import ps1_rainy_town_walk_1h as M
from nightkit import font
from dns_common import ps1_panel
T = float(sys.argv[1]) if len(sys.argv) > 1 else 800.0
out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(M.RENDERS, f'{M.SLUG}_thumb.png')
low = M.frame_low(T)
im = M.upscale(low).resize((1280, 720), Image.LANCZOS).convert('RGBA')
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
def ot(s, cx, y, col, sc, o):
    x = cx - font.width(s, sc) // 2
    for dx in range(-o, o + 1):
        for dy in range(-o, o + 2):
            if dx or dy: font.text(d, s, x + dx, y + dy, (12, 10, 20, 255), sc, None)
    font.text(d, s, x, y, col + (255,), sc, None)
ot('RAINY PS1 TOWN', 640, 52, (255, 238, 200), 11, 5)
ot('1 HOUR WALK - SLEEP & STUDY', 640, 150, (170, 212, 255), 5, 3)
ps1_panel(d, 470, 636, 810, 698, alpha=235); ot('[ INSERT DISC 2 ]', 640, 656, (250, 250, 255), 3, 1)
im = Image.alpha_composite(im, ov).convert('RGB'); os.makedirs(os.path.dirname(out), exist_ok=True); im.save(out); print('thumb ->', out)
