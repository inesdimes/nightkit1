"""SCENE CATALOG - test stills of the modular sets in scenes/ + one overview collage (Insert Disc 2, 10 Dec 2026).
    python tools/scene_catalog.py                       # all catalog sets: <set>_16x9.png + <set>_9x16.png + catalog_overview_v2.png
    python tools/scene_catalog.py tavern_inn --all      # every camera preset of one set (<set>_<aspect>_<preset>.png)
    python tools/scene_catalog.py --t 2.5               # another moment (fire / screens / swing animate with t)
Out: ../renders/catalog/ (outside the repo, like every render). Each still = scenes.kit.render_still: 180x320 / 320x180 internal,
render_textured, post.ps1 dither, x6 nearest -> 1080x1920 / 1920x1080, signs as 2D decals."""
import os, sys, time, argparse, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, ROOT)
from PIL import Image, ImageDraw
from scenes.kit import render_still
from nightkit import font

SETS = ['tavern_inn', 'dungeon_prison', 'moonlit_courtyard', 'item_shop', 'hud_control_room',
        'snowy_mountain_pass', 'save_crystal_shrine', 'boss_waiting_lobby']          # v2 (11 Dec): + 3 sets
OUT = os.path.abspath(os.path.join(ROOT, '..', 'renders', 'catalog'))

def label(im, text, sc=4):
    d = ImageDraw.Draw(im); s = text.upper().replace('_', ' '); w = font.width(s, sc)
    d.rectangle([0, 0, w + 4 * sc, 7 * sc + 4 * sc], fill=(0, 0, 0)); font.text(d, s, 2 * sc, 2 * sc, (255, 214, 70), sc, None)
    return im
def overview(paths, out):
    """one column per set: the 16:9 still on top, the 9:16 still under it; the set name in each tile's corner"""
    TW, TH = 640, 360; VW, VH = 360, 640; pad = 16; head = 70
    W = len(paths) * (TW + pad) + pad; H = head + TH + VH + 3 * pad
    im = Image.new('RGB', (W, H), (14, 14, 18)); d = ImageDraw.Draw(im)
    font.text(d, 'INSERT DISC 2 - SET CATALOG', pad, 20, (255, 255, 255), 4, (0, 0, 0))
    for i, (name, p169, p916) in enumerate(paths):
        x = pad + i * (TW + pad)
        a = Image.open(p169).resize((TW, TH), Image.LANCZOS); im.paste(label(a, name + '  16:9', 3), (x, head))
        b = Image.open(p916).resize((VW, VH), Image.LANCZOS); im.paste(label(b, '9:16', 3), (x + (TW - VW) // 2, head + TH + pad))
    im.save(out); return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('sets', nargs='*', default=SETS); ap.add_argument('--all', action='store_true')
    ap.add_argument('--t', type=float, default=1.0); ap.add_argument('--out', default=OUT); ap.add_argument('--no-overview', action='store_true')
    ap.add_argument('--overview-name', default='catalog_overview_v2.png', help='collage file name (v1 = catalog_overview.png, 5 sets)')
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); done = []
    for name in a.sets:
        mod = importlib.import_module('scenes.' + name); res = {}
        for aspect in ('16x9', '9x16'):
            presets = list(mod.CAMS[aspect]) if a.all else [next(iter(mod.CAMS[aspect]))]
            for pr in presets:
                t0 = time.time(); im = render_still(mod, aspect, pr, a.t)
                fn = os.path.join(a.out, f'{name}_{aspect}.png' if not a.all else f'{name}_{aspect}_{pr}.png'); im.save(fn)
                res.setdefault(aspect, fn); print(f'{name:<18} {aspect} {pr:<8} {time.time() - t0:5.1f} s  {fn}')
        done.append((name, res['16x9'], res['9x16']))
    if not a.no_overview and not a.all and len(done) > 1:
        print('overview', overview(done, os.path.join(a.out, a.overview_name)))

if __name__ == '__main__':
    main()
