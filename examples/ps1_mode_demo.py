"""PS1 MODE TEST (10 Dec 2026, Enes asked "can you make a real PS1 engine?").
Renders Hold Still (examples/pause_freeze.py) with the stock zraster and with nightkit/ps1.py, same frames, same overlays.
  TEST=1.0,6.0 python examples/ps1_mode_demo.py            -> test_ps1.png (left stock, right PS1 mode)
  MODE=ps1|stock|split T0=0 T1=10 python examples/ps1_mode_demo.py  -> ../renders/ps1_mode/hold_still_<mode>.mp4 (silent)
OUTLINE=0 turns the depth outline off in PS1 mode (real PS1 games had none)."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
import examples.pause_freeze as pf
from nightkit.zraster import zrender
from nightkit.ps1 import ps1render
from nightkit import post, look, font
from nightkit import textures as TX

# ---- material tags for every Hold Still asset (MODE=tex): nearest palette colour -> texture; None = untextured -------
SKIN, CL, LE, ME, BO, WO = 'skin', 'cloth', 'leather', 'metal', 'bone', 'wood'
GOB = lambda skin, shirt, pants, boots, belt: [(skin, SKIN), (shirt, CL), (pants, CL), (boots, LE), (belt, LE)]
REFS = {
    'grik': GOB((91, 155, 71), (136, 74, 52), (93, 63, 58), (73, 52, 49), (98, 53, 43)) + [((83, 55, 34), LE), ((195, 147, 81), CL),
            ((221, 172, 86), CL), ((58, 82, 42), None), ((51, 36, 34), None)],
    'knight': [((150, 158, 172), ME), ((112, 118, 130), ME), ((178, 186, 200), ME), ((74, 78, 90), ME), ((135, 140, 151), ME),
               ((28, 61, 137), CL), ((36, 78, 176), CL), ((44, 88, 190), CL), ((112, 78, 54), LE), ((60, 44, 34), LE), ((49, 36, 28), LE),
               ((214, 170, 136), SKIN), ((196, 156, 124), SKIN), ((214, 185, 126), None), ((214, 184, 92), None), ((187, 184, 188), None)],
    'skeleton': [((223, 213, 180), BO), ((178, 161, 127), BO), ((181, 140, 75), WO), ((148, 100, 66), WO), ((122, 46, 56), CL),
                 ((75, 34, 44), CL), ((86, 92, 106), ME), ((83, 54, 43), LE), ((73, 56, 48), LE)],
    'bat': [((139, 102, 151), 'membrane'), ((112, 83, 129), 'membrane'), ((106, 79, 119), 'membrane')],
    'gob1': GOB((91, 150, 88), (122, 94, 74), (92, 86, 78), (78, 78, 72), (96, 79, 68)) + [((85, 80, 62), LE)],
    'gob2': GOB((107, 142, 78), (139, 85, 65), (109, 77, 69), (95, 70, 63), (112, 70, 59)) + [((102, 72, 52), LE)],
    'env': [((72, 96, 67), 'grass'), ((88, 111, 70), 'grass'), ((78, 106, 71), 'grass'), ((110, 122, 72), 'grass'),
            ((95, 79, 68), 'dirt'), ((111, 90, 72), 'dirt'), ((116, 98, 75), 'dirt'), ((102, 84, 64), 'dirt'),
            ((58, 76, 71), 'pine'), ((52, 71, 66), 'pine'), ((45, 70, 65), 'pine'), ((43, 63, 64), 'pine'), ((68, 89, 83), 'pine'),
            ((61, 83, 78), 'pine'), ((53, 82, 76), 'pine'), ((51, 74, 75), 'pine'), ((75, 67, 72), 'bark'), ((92, 76, 73), WO),
            ((99, 102, 107), 'rock'), ((123, 117, 103), 'rock'), ((93, 94, 105), 'rock'),
            ((107, 74, 56), 'bark'), ((81, 56, 43), 'bark'), ((91, 63, 48), 'bark'), ((112, 77, 59), 'bark'), ((102, 70, 53), 'bark'),
            ((163, 110, 69), 'canvas'), ((149, 110, 70), 'canvas'), ((122, 84, 64), 'canvas'), ((125, 87, 59), 'canvas'),
            ((162, 125, 78), 'canvas'), ((179, 147, 100), 'canvas'), ((206, 144, 88), 'canvas')],
}
def _wrap(mod, name, key, whole=None):
    f = getattr(mod, name)
    def g(*a, **k):
        out = f(*a, **k)
        if out is None: return out
        if whole: return TX.tag(out, whole)
        return TX.tag_nearest(out, REFS[key], max_dist=26)
    setattr(mod, name, g)
def tag_assets():
    A, E = pf.A, pf.E
    _wrap(A, 'grik', 'grik'); _wrap(A, 'knight', 'knight'); _wrap(A, 'skeleton', 'skeleton'); _wrap(A, 'bat', 'bat')
    _wrap(A, 'grik_club', None, whole=WO); _wrap(A, 'slime', None, whole='slime'); _wrap(E, 'camp_environment', 'env')
    gp = E._goblin_pair
    def pair(*a, **k):
        g1, g2 = gp(*a, **k); return TX.tag_nearest(g1, REFS['gob1'], max_dist=26), TX.tag_nearest(g2, REFS['gob2'], max_dist=26)
    E._goblin_pair = pair

OUTLINE = os.environ.get('OUTLINE', '1') == '1'
KW = dict(textures=os.environ.get('TEX', '1') == '1', smooth=os.environ.get('SMOOTH', '1') == '1',
          snap=float(os.environ.get('SNAP', '1')), texel=float(os.environ.get('TEXEL', '0.035')))

def make_low(mode):
    def frame_low(t):
        pos, tgt, fov = pf.cam_shot(t)
        lo = 2 if mode == 'ps1_240' else 1                   # ps1_240: 135x240 = the PS1's 240 lines, doubled to 270x480
        cam = pf.Camera.look(tuple(pos), tuple(tgt)); R_ = pf.Renderer(pf.W // lo, pf.H // lo, fog=pf.E.SKY)
        args = (R_, cam, pf.world_layers(t), pf.lights_for(t, pos))
        kw = dict(fov=fov, fog_start=3.5, fog_end=19.5, ambient=pf.E.AMBIENT, return_z=True)
        isp = mode.startswith('ps1'); kk = dict(KW); kk['texel'] = KW['texel'] * lo
        if mode == 'tex':
            img, vi, zb = ps1render(*args, **kw, snap=0, smooth=False, flat=True, persp=True, mats=True, textures=False, world_uv=(0,))
        else: img, vi, zb = (ps1render(*args, **kw, **kk) if isp else zrender(*args, **kw))
        arr = np.asarray(img).astype(np.float32)
        if not isp or OUTLINE: arr = look.outline(arr, zb, thr=0.16, dark=0.4, tint=(22, 20, 34))
        arr[zb == 0] = np.array(pf.E.SKY, np.float32)
        out = post.ps1(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), levels=8 if isp else 9)
        if lo > 1:                                           # upscale back to 270x480 for the overlays; the camera frame is the same
            out = out.resize((pf.W, pf.H), Image.NEAREST); R_ = pf.Renderer(pf.W, pf.H, fog=pf.E.SKY); vi = R_.view(cam, fov)
        return out, (R_, vi)
    return frame_low
MODES = ('stock', 'ps1', 'ps1_240', 'tex')
if 'tex' in os.environ.get('MODES', '') or os.environ.get('MODE') in ('tex', 'split_tex'): tag_assets()
LOW = {m: make_low(m) for m in MODES}
def frame(mode, t):
    pf.frame_low = LOW[mode]; return np.clip(pf.frame_final(t), 0, 255).astype(np.uint8)

def label(im, s, x, y, sc=4):
    d = ImageDraw.Draw(im); w = font.width(s, sc)
    d.rectangle((x - w // 2 - 12, y - 8, x + w // 2 + 12, y + 7 * sc + 8), fill=(0, 0, 0))
    font.text(d, s, x - w // 2, y, (255, 230, 60), sc)

def split(t):
    """1080x1920: the two versions side by side at 540x960, labels above, a 3x crop of the centre below."""
    a, b = frame('stock', t), frame('ps1', t)
    im = Image.new('RGB', (1080, 1920), (14, 14, 18))
    for i, (arr, name) in enumerate(((a, 'NOW'), (b, 'PS1 MODE'))):
        full = Image.fromarray(arr); im.paste(full.resize((538, 956), Image.LANCZOS), (i * 542, 120))
        crop = full.crop((270, 560, 270 + 538, 560 + 760)); im.paste(crop, (i * 542, 1110))
        label(im, name, i * 542 + 269, 40)
    label(im, 'ZOOM', 540, 1080 - 16, 3)
    return np.asarray(im)

if __name__ == '__main__':
    TEST = os.environ.get('TEST')
    if TEST:
        ts = [float(x) for x in TEST.split(',')]; tw = int(os.environ.get('TW', '540')); th = tw * 16 // 9
        nm = len(os.environ.get('MODES', 'stock,ps1,ps1_240').split(','))
        sheet = Image.new('RGB', (len(ts) * (nm * tw + 12), th), (0, 0, 0))
        for i, t in enumerate(ts):
            ms = os.environ.get('MODES', 'stock,ps1,ps1_240').split(',')
            for j, m in enumerate(ms):
                sheet.paste(Image.fromarray(frame(m, t)).resize((tw, th), Image.LANCZOS), (i * (nm * tw + 12) + j * tw, 0))
        sheet.save(os.environ.get('TEST_OUT', 'test_ps1.png')); print('written'); sys.exit()
    mode = os.environ.get('MODE', 'split'); t0 = float(os.environ.get('T0', '0')); t1 = float(os.environ.get('T1', '10'))
    a, b = int(round(t0 * pf.FPS)), int(round(t1 * pf.FPS))
    out = os.environ.get('OUTFILE') or os.path.join(ROOT, '..', 'renders', 'ps1_mode', f'hold_still_{mode}.mp4')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with post.Encoder(out, 1080, 1920, fps=pf.FPS, crf=18) as enc:
        for f in range(a, b):
            t = f / pf.FPS; enc.write(split(t) if mode == 'split' else frame(mode, t))
            if f % 24 == 0: print(mode, f, flush=True)
    print('done', out)
