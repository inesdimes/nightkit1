"""Japanese thumbnail for levelup_fairy (30 Nov 2026): SUB_LANG=ja TTS_DIR=../renders/levelup_fairy/ja_tts python tools/thumb_lf_ja.py 22.6 ../renders/levelup_fairy/thumbnail_ja.png"""
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'examples')); os.chdir(ROOT)
import numpy as np
from PIL import Image, ImageDraw
import levelup_fairy as m
from nightkit import font, post
t = float(sys.argv[1]); out = sys.argv[2]
img, vi, R, poses, zb, kind = m.frame_low(t); arr = post.upscale(img, m.S); arr = m.lights2d(arr, t, vi, R, poses, kind)
im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA'); ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
d.rectangle([0, 60, 1080, 520], fill=(0, 0, 0, 150)); im = Image.alpha_composite(im, ov).convert('RGB'); d = ImageDraw.Draw(im)
for s, y, col, px in (('なぜレベルアップで', 100, (255, 255, 255), 112), ('全回復するの？', 280, (255, 214, 40), 138)):
    px = min(px, int(px * 1000 / font.jp_width(s, px, 10))); w = font.jp_width(s, px, 10); font.jp_text(d, s, (1080 - w) // 2, y, col, px, 10)
im.save(out); print(out)
