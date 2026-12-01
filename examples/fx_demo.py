"""FX DEMO REEL (1 Dec 2026): every effect in nightkit/fx.py + its sound from nightkit/sfx.py, one after the other,
on one small night courtyard with the series knight. Each segment is labelled (number, code name, Turkish name) so
Enes can say "use 07 in the next video". No voice, no speed-up.
Render:  python tools/render_seq.py examples/fx_demo.py --prefix fxd --seqs s1,s2,s3,s4 --speed 1.0 --master ../renders/fx_demo/fx_demo.mp4
Stills:  TEST=1.0,2.0 python examples/fx_demo.py -> test_fxd.png   (TEST=all -> one still per segment at its trigger)"""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera, tiled_plane, wall_region, box
from nightkit.zraster import zrender
from nightkit import post, look, hd, font, fx, sfx
from nightkit.audio import Sound, soft_fire

W, H, S = 270, 480, 4
FPS = 24; PI = math.pi; V = np.array
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'); os.makedirs(OUT, exist_ok=True)
seg, sm, lerp = fx.seg, fx.sm, fx.lerp

# ----------------------------------------------------------------------------------------------- segments
TRIG = 0.6
SEGS = [('intro', 'NIGHTKIT FX', 2.0),
        ('sparks', 'KIVILCIM', 2.4), ('puff', 'DUMAN PUF', 2.4), ('dust', 'TOZ HALKASI', 2.6), ('flames', 'ATEŞ + KOR', 2.8),
        ('shock_ring', 'ŞOK HALKASI', 2.4), ('pillar', 'SEVİYE ATLAMA IŞINI', 2.8), ('coins', 'ALTIN PATLAMASI', 2.8), ('heal', 'İYİLEŞME', 2.6),
        ('dissolve', 'PİKSELE DAĞILMA', 3.4), ('render_distance', 'DÜNYANIN KENARI', 4.0), ('rain', 'YAĞMUR', 2.6), ('snow', 'KAR', 2.6),
        ('fireflies', 'ATEŞBÖCEKLERİ', 2.8), ('lightning', 'YILDIRIM', 2.6), ('magic_circle', 'BÜYÜ ÇEMBERİ', 3.0), ('slash', 'KILIÇ İZİ', 2.4),
        ('fireball', 'ATEŞ TOPU', 3.0),
        ('flash_shake', 'FLAŞ + SARSINTI', 2.4), ('zoom_punch', 'ZOOM VURUŞU', 2.2), ('speed_lines', 'HIZ ÇİZGİLERİ', 2.4),
        ('impact', 'DARBE KARELERİ', 2.2), ('glitch', 'BOZULMA', 2.4), ('dither_wipe', 'PS1 GEÇİŞ', 2.8), ('iris', 'DAİRE GEÇİŞ', 2.6),
        ('heartbeat', 'KALP ATIŞI', 2.8), ('tape', 'KASET GERİ SARMA', 2.8), ('freeze', 'DONDURMA', 2.8), ('ripple', 'ŞOK DALGASI', 2.2),
        ('pixelate', 'MOZAİK', 2.6), ('letterbox', 'SİNEMA BANTLARI', 2.6), ('hold_time', 'VURUŞ DURMASI', 2.4), ('popnum', 'OYUN SAYILARI', 2.8)]
T0 = []; _acc = 0.0
for _k, _n, _d in SEGS: T0.append(_acc); _acc += _d
DUR = round(_acc, 3); N = int(round(DUR * FPS))
def seg_at(t):
    for i in range(len(SEGS) - 1, -1, -1):
        if t >= T0[i]: return i, SEGS[i][0], t - T0[i]
    return 0, SEGS[0][0], t
_b = [int(round(T0[i] * FPS)) for i in (9, 18, 26)]
SEQS = [('s1', 0, _b[0]), ('s2', _b[0], _b[1]), ('s3', _b[1], _b[2]), ('s4', _b[2], N)]

# ----------------------------------------------------------------------------------------------- set + knight
def _ground(i, j): v = 6 * ((i * 7 + j * 13) % 5); return (86 + v, 84 + v, 92 + v) if (i + j) % 2 else (78 + v, 76 + v, 84 + v)
GROUND = tiled_plane(-9, 9, -5, 12, 0.0, 0.6, _ground)
WALL = wall_region('z', 6.0, -9, 9, 0, 4.2, 0.9, 0.45, lambda i, j, y: (92 + 8 * ((i + j) % 3), 88 + 6 * ((i * 3 + j) % 3), 100), facing=-1)
CRATE_P = V((-1.25, 0.0, 1.5))
CRATE = box(-1.6, -0.9, 0.0, 0.7, 1.15, 1.85, (150, 104, 60)) + box(-1.62, -0.88, 0.3, 0.4, 1.13, 1.87, (110, 74, 40))
SIGN = box(2.25, 2.35, 0.0, 1.5, 2.9, 3.0, (110, 80, 50)) + box(1.9, 2.7, 1.15, 1.55, 2.88, 2.92, (170, 130, 84))
BRAZ_P = V((1.3, 0.0, 1.9))
BRAZIER = box(1.05, 1.55, 0.0, 0.55, 1.65, 2.15, (60, 56, 64)) + box(0.95, 1.65, 0.55, 0.65, 1.55, 2.25, (80, 74, 84))
K_POS = V((0.0, 0.0, 0.6))
KNIGHT = hd.spec(h=1.84, build=1.08, skin=(214, 170, 136), hair=(60, 44, 34), hair_style='short', eye=(70, 110, 150),
                 tunic=(150, 158, 172), tunic2=(122, 130, 146), skirt=0.26, pants=(112, 118, 130), boots=(74, 78, 90),
                 belt=(70, 50, 36), buckle=(210, 180, 90), gloves=(150, 156, 168), cloak=(36, 78, 176), cloak_len=1.05, collar=(186, 194, 206))
K_YAW = PI
def drop_y(tl): return 1.8 * (1 - fx.ease_in(seg(tl, 0.15, TRIG)))           # the knight falls from 1.8 m and lands on TRIG
def knight_q(t, key, tl):
    y = 0.0; crouch = 0.0
    if key in ('dust', 'hold_time'): y = drop_y(tl)
    if key == 'tape': y = drop_y(max(0.0, TRIG - max(0.0, tl - TRIG) * 1.4) if tl > TRIG else tl)      # after TRIG time runs backwards
    if key == 'freeze': y = drop_y(min(tl, 0.42))                                                     # frozen mid-air
    if key in ('dust', 'hold_time', 'tape'):
        crouch = 0.25 * max(0.0, 1 - abs(tl - TRIG - 0.1) / 0.25) if y < 0.01 else 0.0
    br = math.sin(t * 2.2) * 0.02
    P = dict(base=(K_POS[0], y, K_POS[2]), yaw=K_YAW, eyes='open', mouth='neutral', crouch=crouch, head=(0.0, br, 0.0), cape_sway=0.1 * math.sin(t * 1.7))
    if key == 'pillar' and tl > TRIG: P['eyes'] = 'wide'; P['mouth'] = 'open'
    if key in ('heal',) and tl > TRIG: P['mouth'] = 'smile'
    Q = hd.human(KNIGHT, P); return Q, P

# ----------------------------------------------------------------------------------------------- camera
def cam_shot(t, key=None, tl=0.0, alt=False):
    i, k_, l_ = seg_at(t); key = key or k_; a = 0.22 * math.sin(i * 1.7) + 0.05 * math.sin(t * 0.6)
    d, h, fov = 3.9, 1.55, 46.0
    if key in ('pillar', 'lightning', 'rain', 'snow'): d, h, fov = 6.4, 2.0, 56.0
    if key in ('render_distance',): d, h, fov = 7.5 + 1.0 * sm(seg(tl, 0.0, 1.0)), 3.4, 58.0
    if key == 'fireball': d, h, fov = 6.6, 1.9, 60.0; a = 0.0
    if key == 'speed_lines': d = 3.9 - 1.3 * sm(seg(tl, 0.3, 2.2))
    if alt: a, d, h, fov = -0.9, 3.0, 1.6, 44.0
    pos = V((K_POS[0] + d * math.sin(a), h, K_POS[2] - d * math.cos(a))); tgt = V((0.0, 1.05, K_POS[2] + 0.3))
    return pos, tgt, fov

# ----------------------------------------------------------------------------------------------- world
FB_A = V((-4.2, 1.4, 4.2)); FB_B = V((1.75, 1.2, 4.2)); FB_T = (TRIG - 0.4, TRIG + 0.5)
def world(t, key, tl):
    KQ, KP = knight_q(t, key, tl); set_ = [GROUND, WALL, SIGN, BRAZIER]
    L = [((-6.0, 10.0, -4.0), (150, 170, 230), 1.0), ((-1.5, 2.6, -1.8), (255, 214, 176), 0.9), ((3.5, 3.0, 5.0), (120, 110, 190), 0.6)]
    fxq = []; T = T0[seg_at(t)[0]] + TRIG                                           # absolute trigger time of this segment
    crate = CRATE
    if key == 'puff' and tl > TRIG + 0.12: crate = []
    if key == 'render_distance':
        r = lerp(12.0, 1.7, sm(seg(tl, 0.3, 2.0))) if tl < 2.6 else lerp(1.7, 12.0, sm(seg(tl, 2.6, 3.9)))
        set_ = [fx.render_distance(Q, K_POS, r, band=1.2, voxel=0.14, t=t) for Q in set_]; crate = fx.render_distance(crate, K_POS, r, band=1.2, voxel=0.14, t=t)
    layers = set_ + [crate]
    if key == 'dissolve': KQ = fx.dissolve(KQ, t, T, life=1.8)
    layers.append(KQ)
    if key == 'sparks':
        for k, dt in enumerate((0.0, 0.7)): fxq += fx.sparks(t, T + dt, (0.35, 1.25, 0.1), seed=k * 7)
        if T <= t < T + 0.12 or T + 0.7 <= t < T + 0.82: L.append(((0.35, 1.3, 0.0), (255, 200, 120), 1.6))
    if key == 'puff': fxq += fx.puff(t, T, CRATE_P + V((0, 0.4, 0)), life=0.7, r=0.6, n=16)
    if key in ('dust', 'tape', 'hold_time'):
        tt = t if key != 'tape' else (T0[seg_at(t)[0]] + (TRIG - max(0.0, tl - TRIG) * 1.4 if tl > TRIG else tl))
        fxq += fx.dust(tt, T, K_POS, life=1.0, n=28, r0=0.35, r1=2.2, size=0.13)
    if key == 'hold_time':
        src = fx.hold_time(t, [(T + 0.05, 0.2)]); fxq += fx.sparks(src, T, (0.0, 0.4, 0.3), life=0.4, n=16, r=0.7, seed=3)
    if key == 'flames':
        k = sm(seg(tl, TRIG, TRIG + 0.6)); fxq += fx.flames(t, BRAZ_P + V((0, 0.62, 0)), w=0.5, k=k, n=5, h=0.8) + (fx.embers(t, BRAZ_P + V((0, 0.8, 0)), n=int(24 * k) + 1) if k > 0.05 else [])
        L.append((tuple(BRAZ_P + V((0, 1.4, -0.4))), (255, 140, 60), 2.2 * k * (0.85 + 0.15 * math.sin(t * 13))))
    if key == 'shock_ring':
        fxq += fx.shock_ring(t, T, K_POS, life=0.7, r1=4.0) + fx.shock_ring(t, T + 0.18, K_POS, life=0.7, r1=3.0, col=(160, 220, 255))
    if key == 'pillar':
        fxq += fx.pillar(t, T, K_POS, life=1.9, r=0.6, h=7.0)
        if T <= t < T + 1.9: L.append(((0.0, 2.4, 0.2), (255, 230, 150), 1.6 * (1 - seg(t, T + 1.2, T + 1.9))))
    if key == 'coins': fxq += fx.coins(t, T, CRATE_P + V((0, 0.75, 0)), n=14, life=2.1, up=3.4, spread=1.4)
    if key == 'heal':
        fxq += fx.heal(t, T, K_POS + V((0, 1.0, 0)), life=1.6, n=14, r=0.55)
        if T <= t < T + 1.6: L.append(((0.0, 1.6, -0.3), (110, 255, 140), 0.9 * (1 - seg(t, T + 1.0, T + 1.6))))
    if key == 'dissolve' and T <= t < T + 2.0: L.append(((0.0, 1.5, -0.3), (150, 230, 255), 0.7))
    if key == 'rain': fxq += fx.rain(t, K_POS + V((0, 0, 1.0)), box=(9, 6, 8), n=200)
    if key == 'snow': fxq += fx.snow(t, K_POS + V((0, 0, 1.0)), box=(9, 6, 8), n=150)
    if key == 'fireflies':
        fxq += fx.fireflies(t, K_POS + V((0, 0, 1.2)), box=(6, 2.2, 5), n=22); L[0] = ((-6.0, 10.0, -4.0), (110, 130, 200), 0.5); L[1] = ((-1.5, 2.6, -1.8), (255, 214, 176), 0.4)
    if key == 'lightning':
        fxq += fx.lightning(t, T, (3.0, 9.0, 4.6), (2.4, 0.0, 3.6), life=0.35, seed=4)
        if T <= t < T + 0.35: L.append(((2.6, 4.0, 3.5), (220, 230, 255), 4.0 * (int((t - T) * 48) % 3 != 1)))
        fxq += fx.puff(t, T + 0.05, (2.4, 0.15, 3.6), life=0.9, r=0.5, col=(90, 90, 100))
    if key == 'magic_circle':
        fxq += fx.magic_circle(t, T, K_POS, r=1.4, life=2.2)
        if T <= t < T + 2.2: L.append(((0.0, 0.6, 0.2), (120, 200, 255), 1.5 * win(t, T, T + 2.2)))
    if key == 'slash':
        R = hd.Ry(K_YAW + PI)                                                     # the swing plane faces the camera
        fxq += fx.slash(t, T, K_POS + V((0.55, 1.75, -0.4)), R, r=1.15, a0=PI * 0.92, a1=PI * 1.62, life=0.24, w=0.17, col=(170, 210, 255))
        fxq += fx.slash(t, T + 0.7, K_POS + V((-0.55, 1.75, -0.4)), R, r=1.15, a0=PI * 0.08, a1=-PI * 0.62, life=0.24, w=0.17, col=(255, 210, 150))
    if key == 'fireball':
        u = seg(t, *[T0[seg_at(t)[0]] + x for x in FB_T])
        if 0 < u < 1:
            p = FB_A + (FB_B - FB_A) * u + V((0, 0.4 * math.sin(PI * u), 0)); fxq += fx.fireball(t, p, 0.6, vel=(FB_B - FB_A) / 0.9)
            L.append((tuple(p), (255, 130, 50), 2.0))
        th = T0[seg_at(t)[0]] + FB_T[1]
        fxq += fx.sparks(t, th, FB_B, life=0.5, n=20, r=1.0, seed=9) + fx.puff(t, th, FB_B, life=0.9, r=0.7, col=(70, 60, 60)) + fx.shock_ring(t, th, (FB_B[0], 0.0, FB_B[2]), life=0.6, r1=2.6, col=(255, 170, 80))
        if th <= t < th + 0.5: L.append((tuple(FB_B + V((0, 0.5, -0.6))), (255, 150, 60), 3.0 * (1 - seg(t, th, th + 0.5))))
    if key in ('flash_shake', 'zoom_punch', 'impact', 'ripple'):
        fxq += fx.sparks(t, T, (0.3, 1.2, 0.1), life=0.4, n=16, r=0.7, seed=5)
    layers.append(fxq)
    return layers, L, KP
def win(t, a, b, r=0.25): return sm(seg(t, a, a + r)) * (1 - sm(seg(t, b - r, b)))

def frame_low(t, alt=False, src=None):
    i, key, tl = seg_at(t); ts = t if src is None else src
    pos, tgt, fov = cam_shot(t, key, tl, alt); cam = Camera.look(tuple(pos), tuple(tgt))
    layers, L, KP = world(ts, key, tl if src is None else tl - (t - ts))
    R = Renderer(W, H, fog=(16, 18, 30))
    img, vi, zb = zrender(R, cam, layers, L, fov=fov, fog_start=10, fog_end=32, ambient=0.32, return_z=True)
    a = look.outline(np.asarray(img).astype(np.float32), zb)
    a = np.clip((a - 100) * 1.15 + 108, 0, 255)
    head = R.project(KP['_head'], vi) if '_head' in KP else None
    return post.ps1(Image.fromarray(a.astype(np.uint8)), levels=6), head

# ----------------------------------------------------------------------------------------------- final frame
WHT = (250, 248, 240); GLD = (255, 214, 80)
def label(d, i, key, tr):
    if key == 'intro': return
    y0 = 1560
    fx.outline_text(d, f'{i:02d}/{len(SEGS) - 1}  FX.' + key.upper(), 60, y0, GLD, 6)
    fx.outline_text(d, tr, 60, y0 + 70, WHT, 8)
def intro(d, tl):
    for s, y, sc, col in (('NIGHTKIT FX', 520, 13, GLD), ('EFEKT KATALOĞU', 650, 9, WHT), (f'{len(SEGS) - 1} EFEKT + SES', 760, 7, (150, 220, 255))):
        if tl > 0.1 + y / 4000: fx.outline_text(d, s, (1080 - font.width(s, sc)) // 2, y, col, sc)

def frame_final(t):
    i, key, tl = seg_at(t); T = T0[i] + TRIG; src = None
    if key == 'hold_time': src = fx.hold_time(t, [(T + 0.05, 0.2)])
    img, head = frame_low(t, src=src); arr = post.upscale(img, S)
    if key == 'dither_wipe':
        u1 = seg(tl, TRIG, TRIG + 0.6); u2 = seg(tl, TRIG + 1.2, TRIG + 1.8)
        if u1 > 0:
            b = post.upscale(frame_low(t, alt=True)[0], S)
            arr = fx.dither_wipe(arr, b, u1, mode='flat') if u2 <= 0 else fx.dither_wipe(b, arr, u2, mode='radial')
    hx, hy = ((head[0] * S, head[1] * S) if head else (540, 700))
    # world-linked screen effects
    if key == 'lightning': arr = fx.flash(arr, t, T, 0.1, (230, 236, 255), 0.7); arr = fx.flash(arr, t, T + 0.17, 0.06, (230, 236, 255), 0.5)
    if key == 'fireball':
        th = T0[i] + FB_T[1]; arr = fx.flash(arr, t, th, 0.08, (255, 200, 140), 0.5); arr = fx.shake(arr, t, th, 0.4, 26)
    if key == 'dust': arr = fx.shake(arr, t, T, 0.3, 18)
    if key == 'flash_shake':
        for dt in (0.0, 0.8): arr = fx.flash(arr, t, T + dt, 0.08); arr = fx.shake(arr, t, T + dt, 0.35, 22)
    if key == 'zoom_punch':
        for dt in (0.0, 0.8): arr = fx.zoom_punch(arr, t, T + dt, 0.3, 0.12, hx / 1080, hy / 1920)
    if key == 'speed_lines': arr = fx.speed_lines(arr, t, k=0.55 * sm(seg(tl, 0.3, 0.6)) * (1 - sm(seg(tl, 2.1, 2.4))), cx=hx / 1080, cy=hy / 1920)
    if key == 'impact': arr = fx.impact(arr, t, T)
    if key == 'glitch': arr = fx.glitch(arr, t, T, 1.0, seed=2)
    if key == 'iris':
        u = 1 - sm(seg(tl, TRIG, TRIG + 0.5)) + sm(seg(tl, TRIG + 0.8, TRIG + 1.4)); arr = fx.iris(arr, min(1.0, u), hx / 1080, hy / 1920)
    if key == 'heartbeat' and tl > TRIG:
        k = sm(seg(tl, TRIG, TRIG + 0.3)); hb = fx.heartbeat(t - T); arr = fx.vignette(arr, k * (0.45 + 0.55 * hb)); arr = fx.zoom(arr, 1 + 0.015 * hb * k, hx / 1080, hy / 1920)
    if key == 'tape' and tl > TRIG: arr = fx.tape(arr, t, T, T0[i] + SEGS[i][2], 'REWIND')
    if key == 'freeze' and tl > 0.42: arr = fx.freeze(arr, sm(seg(tl, 0.42, 0.5)))
    if key == 'ripple': arr = fx.ripple(arr, t, T, hx / 1080, hy / 1920 + 0.1, life=0.8)
    if key == 'pixelate':
        b = 48 if tl < TRIG + 0.5 else (24 if tl < TRIG + 0.9 else (12 if tl < TRIG + 1.2 else 1))
        if tl > TRIG: arr = fx.pixelate(arr, b, (int(hx - 230), int(hy - 140), int(hx + 230), int(hy + 980)))
    if key == 'letterbox': arr = fx.letterbox(arr, sm(seg(tl, TRIG, TRIG + 0.4)) * (1 - sm(seg(tl, 2.1, 2.5))))
    if key == 'hold_time': arr = fx.zoom_punch(arr, t, T + 0.05, 0.35, 0.08, hx / 1080, (hy + 700) / 1920)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    if key == 'popnum':
        fx.popnum(d, t, T, '-12', hx + 160, hy, WHT); fx.popnum(d, t, T + 0.6, 'CRIT! -48', hx - 120, hy - 40, (255, 90, 70), sc=11)
        fx.popnum(d, t, T + 1.2, '+50 GOLD', hx, hy + 200, GLD, life=1.2)
    if key == 'heal': fx.popnum(d, t, T + 0.3, '+25', hx + 150, hy + 60, (120, 255, 140), life=1.1)
    if key == 'pillar': fx.popnum(d, t, T + 0.25, 'LEVEL UP!', 540, hy - 60, GLD, life=1.5, sc=11, rise=80)
    if key == 'intro': intro(d, tl)
    label(d, i, key, SEGS[i][1])
    arr = np.asarray(im).astype(np.float32)
    fi = min(1.0, t / 0.3); return arr * fi

# ----------------------------------------------------------------------------------------------- audio
def build_audio(path):
    s = Sound(DUR, loop=False, seed=3); n = s.n; sr = s.sr
    air = s.filt(np.random.default_rng(1).normal(0, 1, n), lo=60, hi=500); air *= 0.012 / np.sqrt((air ** 2).mean()); s.bed(air)
    def P(x, t0, v=0.5, pan=0.0): s.place(x, t0, v, pan)
    for i, (key, _, d) in enumerate(SEGS):
        a = T0[i]; T = a + TRIG
        if key == 'intro': P(sfx.level_up(), 0.4, 0.3)
        if key == 'sparks': P(sfx.impact(0.5, 160, 90, 1, 0.4), T, 0.3); P(sfx.sparkle(0.5, 8, 1, 3000, 8000), T, 0.25); P(sfx.impact(0.5, 160, 90, 2, 0.4), T + 0.7, 0.3); P(sfx.sparkle(0.5, 8, 2, 3000, 8000), T + 0.7, 0.25)
        if key == 'puff': P(sfx.poof(), T, 0.45, -0.3)
        if key == 'dust': P(sfx.whoosh(0.45, 1800, 300), T - 0.45, 0.25); P(sfx.impact(), T, 0.55)
        if key == 'flames':
            m = np.zeros(n); i0, i1 = int(T * sr), int((a + d) * sr); m[i0:i1] = np.clip(np.arange(i1 - i0) / (0.4 * sr), 0, 1); m[i1 - 4800:i1] *= np.linspace(1, 0, 4800)
            f = soft_fire(s, 0.05, 5.0, m); s.L += f; s.R += np.roll(f, 300)
        if key == 'shock_ring': P(sfx.shockwave(), T, 0.5); P(sfx.shockwave(0.8, 20), T + 0.18, 0.3)
        if key == 'pillar': P(sfx.level_up(), T, 0.45)
        if key == 'coins': P(sfx.coins(14, 2.0), T, 0.4, -0.3)
        if key == 'heal': P(sfx.heal(), T, 0.45)
        if key == 'dissolve': P(sfx.dissolve(1.9), T, 0.5)
        if key == 'render_distance': P(sfx.dissolve(1.6, 21), a + 0.3, 0.35); P(sfx.glitch(0.3, 22), a + 1.9, 0.25); P(sfx.riser(1.2), a + 2.6, 0.25)
        if key == 'rain':
            r = sfx.rain_bed(d); r[:4800] *= np.linspace(0, 1, 4800); r[-4800:] *= np.linspace(1, 0, 4800); P(r, a, 0.3)
        if key == 'snow':
            w = s.filt(np.random.default_rng(5).normal(0, 1, int(d * sr)), lo=200, hi=900); w = w / np.abs(w).max() * np.sin(np.pi * np.arange(len(w)) / len(w)); P(w, a, 0.15)
        if key == 'fireflies': P(sfx.sparkle(d - 0.2, 8, 30, 2000, 4000), a + 0.2, 0.12)
        if key == 'lightning': P(sfx.zap(), T, 0.6, 0.3); P(sfx.boom(2.0, 31), T + 0.05, 0.35, 0.3)
        if key == 'magic_circle': P(sfx.magic(2.2), T, 0.4)
        if key == 'slash': P(sfx.slash(), T - 0.03, 0.5, -0.2); P(sfx.slash(0.28, 9), T + 0.67, 0.5, 0.2)
        if key == 'fireball': P(sfx.whoosh(0.9, 200, 1400, 4), a + FB_T[0], 0.4, -0.5); P(sfx.boom(), a + FB_T[1], 0.6, 0.4)
        if key == 'flash_shake': P(sfx.impact(), T, 0.55); P(sfx.impact(0.9, 95, 38, 7), T + 0.8, 0.55)
        if key == 'zoom_punch': P(sfx.impact(), T, 0.5); P(sfx.impact(0.9, 95, 38, 8), T + 0.8, 0.5)
        if key == 'speed_lines': P(sfx.riser(1.6), a + 0.3, 0.3); P(sfx.whoosh(0.5, 600, 4000, 6), a + 1.8, 0.4)
        if key == 'impact': P(sfx.whoosh(0.3, 900, 3000, 7), T - 0.3, 0.3); P(sfx.boom(1.4), T, 0.6)
        if key == 'glitch': P(sfx.glitch(1.0), T, 0.35)
        if key == 'dither_wipe': P(sfx.whoosh(0.6, 2000, 600, 8), T, 0.25); P(sfx.whoosh(0.6, 600, 2000, 9), T + 1.2, 0.25)
        if key == 'iris': P(sfx.whoosh(0.5, 2500, 500, 10), T, 0.3); P(sfx.whoosh(0.6, 500, 2500, 11), T + 0.8, 0.3)
        if key == 'heartbeat': P(sfx.heartbeat(80, 3), T, 0.6)
        if key == 'tape': P(sfx.rewind(d - TRIG - 0.1), T, 0.3)
        if key == 'freeze': P(sfx.whoosh(0.4, 1800, 300), a + 0.1, 0.25); P(sfx.scratch(), a + 0.42, 0.55)
        if key == 'ripple': P(sfx.shockwave(), T, 0.5)
        if key == 'pixelate': P(sfx.glitch(0.25, 40), T, 0.2); P(sfx.coin(41, 0.7), T + 1.2, 0.2)
        if key == 'letterbox': P(sfx.whoosh(0.5, 300, 900, 12), T, 0.3); P(sfx.boom(2.0, 42), T + 0.4, 0.25)
        if key == 'hold_time': P(sfx.impact(0.9, 110, 40, 13, 1.2), T + 0.05, 0.6); P(sfx.sparkle(0.6, 10, 14), T + 0.25, 0.2)
        if key == 'popnum': P(sfx.impact(0.5, 140, 60, 15, 0.6), T, 0.35); P(sfx.impact(0.7, 120, 40, 16, 1.0), T + 0.6, 0.5); P(sfx.coins(6, 1.0, 17), T + 1.2, 0.35)
    fi = np.clip(s.t / 0.3, 0, 1); s.L *= fi; s.R *= fi; s.reverb(0.15, length=1.4, decay=3.0)
    return s.save(path, peak=0.9)

# ----------------------------------------------------------------------------------------------- entry points
TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    ts = [T0[i] + (TRIG + 0.15 if SEGS[i][0] not in ('intro', 'rain', 'snow', 'fireflies') else 1.0) for i in range(len(SEGS))] if TEST == 'all' else [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)).resize((tw_, th), Image.LANCZOS) for x in ts]
    per_ = int(os.environ.get('PER', '9')); rows = (len(ims) + per_ - 1) // per_; shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30)); dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)): shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {seg_at(x)[1]}', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_fxd.png')); print('test written', DUR, N, SEQS); sys.exit()
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'fx_demo.wav')))); sys.exit()
if __name__ == '__main__' and os.environ.get('PART'):
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'fxd')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
