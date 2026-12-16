"""punch_true_ending thumbnail (16:9, 1280x720): a clean frame (no PS1 text box) + pixel title + a small blue PS1 tag.
  python tools/pte_thumb.py [t=215.9] [out]"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'examples')); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
import punch_true_ending as M
from nightkit import font
from dns_common import ps1_panel
t = float(sys.argv[1]) if len(sys.argv) > 1 else 215.9
out = sys.argv[2] if len(sys.argv) > 2 else os.path.abspath(os.path.join(ROOT, '..', 'renders', 'punch_true_ending', 'punch_true_ending_thumb.png'))
for nm in ('pte_act1', 'pte_act2', 'pte_act3', 'pte_act5'): M.act(nm).POEMS[:] = []
arr = np.clip(M.frame_final(t), 0, 255).astype(np.uint8)
im = Image.fromarray(arr).resize((1280, 720), Image.LANCZOS).convert('RGBA')
ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
def ot(s, cx, y, col, sc, o):
    x = cx - font.width(s, sc) // 2
    for dx in range(-o, o + 1):
        for dy in range(-o, o + 2):
            if dx or dy: font.text(d, s, x + dx, y + dy, (20, 12, 10, 255), sc, None)
    font.text(d, s, x, y, col + (255,), sc, None)
ot('PUNCH', 330, 70, (255, 250, 240), 13, 6)
ot('TRUE ENDING', 330, 190, (255, 206, 96), 7, 4)
ps1_panel(d, 160, 585, 500, 650, alpha=235); ot('[ INSERT DISC 2 ]', 330, 606, (250, 250, 255), 3, 1)
im = Image.alpha_composite(im, ov).convert('RGB'); os.makedirs(os.path.dirname(out), exist_ok=True); im.save(out); print('thumb ->', out)
