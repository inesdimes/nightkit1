"""WHY DO ENEMIES FREEZE WHEN YOU PAUSE? - "Hold Still", Part 1 (Insert Disc 2, 6 Dec 2026). nightkit HD, 9:16, ONE take.
Brief: briefs/pause_freeze.md (story Claude + Enes, test short 3/6, first short under CODEX_RULES s.8: NARRATOR ONLY, Betul clone,
A/B card ending -> Part 2). Kit: examples/pausefreeze_assets.py, pausefreeze_environment.py, pausefreeze_music.py, pausefreeze_sfx.py
(Codex, handoff briefs/handoffs/PAUSEFREEZE_HANDOFF.md). Voice: tools/tts/pf.py.
The player paused mid-fight. Grik the goblin is stuck mid-leap: he is not frozen, he is HOLDING STILL (moving during pause = DELETED).
A skeleton scratches his nose -> deleted. The fly is not a monster, it flies free. The player sorts potions, reads every setting,
goes for a snack: PAUSED 38:12, GRIP 1 %, the fly lands on Grik's nose -> A/B card (unpause / keep him paused), the majority decides Part 2.
Times are BUILD seconds (1x); master SPEED 1.1x. Stills: TEST=seq python examples/pause_freeze.py -> test_pf.png"""
import os, sys, math, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path.insert(0, HERE); sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image, ImageDraw
from nightkit.engine import Renderer, Camera
from nightkit.zraster import zrender
from nightkit import post, look, motion, font, fx, cta
import examples.pausefreeze_assets as A
import examples.pausefreeze_environment as E

W, H, S = 270, 480, 4
PI = math.pi; V = np.array; FPS = 24; SPEED = 1.1
sm = motion.smooth
def seg01(t, a, b): return max(0.0, min(1.0, (t - a) / (b - a))) if b > a else (1.0 if t >= b else 0.0)
def ss(t, a, b): return sm(seg01(t, a, b))
def win(t, a, b, r=0.25): return sm(seg01(t, a, a + r)) * (1 - sm(seg01(t, b - r, b)))
def lerp(a, b, u): return a + (b - a) * u
def lerp3(a, b, u): return V(a, float) + (V(b, float) - V(a, float)) * u
def pulse(t, c, w): return max(0.0, 1.0 - abs(t - c) / w)

OUT = 'out'; os.makedirs(OUT, exist_ok=True)
TTS_DIR = os.environ.get('TTS_DIR', os.path.join(ROOT, 'tts'))
SCR = json.load(open(os.path.join(TTS_DIR, 'pf', 'script.json')))

# =====================================================================================================================
#                                                      TIMELINE (build s)
# =====================================================================================================================
LINES = [('00', 0.2), ('01', 4.5), ('02', 8.45), ('03', 11.6), ('04', 16.5), ('05', 21.0), ('06', 25.0), ('07', 27.9),
         ('08', 31.6), ('09', 34.8)]
T0 = dict(LINES)
def tend(k): return T0[k] + SCR['dur'][k]
T_TREM = 3.3                                   # STATE CHANGE: the arms start to shake, the GRIP bar appears
T_DROP = 3.65                                  # one sweat drop falls
T_SCR = (9.0, 10.2)                            # the skeleton scratches his nose
T_DEL = (10.3, 11.2)                           # ... and is deleted ("...and you're GONE")
T_EAR = (13.3, 14.9)                           # the fly sits on Grik's ear for a moment
T_LIKE = 15.9                                  # like toast, after the fly payoff
T_INV = 16.1                                   # menu cursor -> INVENTORY
T_SET = 20.7                                   # menu cursor -> SETTINGS
T_BRI = (22.6, 23.6, 24.5)                     # brightness up, peak, back down
T_SNACK = 24.9                                 # the menu closes: the player went for a snack
T_YAWN = 25.9
T_JUMP = 27.4                                  # PAUSED -> 38:12
T_LAND = (32.15, 32.65)                        # the fly lands on his nose ("...just LANDED")
T_CARD = 34.4                                  # A/B card
DUR = max(40.0, round(tend('09') + 1.3, 2)); N = int(round(DUR * FPS))
POTIONS = 9                                    # inventory slots that get sorted
SORT = [T_INV + 0.6 + i * 0.5 for i in range(8)]

def grip_at(t):
    """GRIP % (HUD + how badly he shakes)"""
    if t < T_TREM: return 100.0
    pts = [(T_TREM, 100), (T_DEL[0], 92), (T_INV, 70), (T_SNACK, 31), (T_JUMP - 0.01, 22), (T_JUMP, 8), (T_LAND[0], 3), (T_LAND[1], 1)]
    for (a, va), (b, vb) in zip(pts, pts[1:]):
        if t < b: return va + (vb - va) * seg01(t, a, b)
    return 1.0
def paused_secs(t):
    """the PAUSED counter: real time, then the menu hours fly by (x60 and up), 38:12 at the jump"""
    if t < T_INV: return t
    if t < T_JUMP:
        u = seg01(t, T_INV, T_JUMP); return T_INV + (21 * 60) * u ** 1.6
    return 38 * 60 + 12 + (t - T_JUMP)
def tension(t):
    return min(1.0, 0.25 * ss(t, T_TREM, T_TREM + 1.0) + 0.75 * (1 - grip_at(t) / 100) + 0.15 * ss(t, T_DEL[0], T_DEL[0] + 0.5))
def brightness(t):
    return 1.0 + 1.6 * ss(t, T_BRI[0], T_BRI[1]) * (1 - ss(t, T_BRI[1] + 0.4, T_BRI[2]))
def dim(t):
    """the screen dims while the player is away (the TV's idle look)"""
    return 0.62 * ss(t, T_SNACK + 0.3, T_SNACK + 1.2) * (1 - ss(t, T_JUMP - 0.15, T_JUMP + 0.1))
def ear_land(t): return ss(t, T_EAR[0], T_EAR[0] + 0.35) * (1 - ss(t, T_EAR[1] - 0.3, T_EAR[1]))
def nose_land(t): return ss(t, *T_LAND)
def flinch(t):
    k = 0.0
    for ts in SORT: k = max(k, pulse(t, ts + 0.05, 0.18))
    return k

# =====================================================================================================================
#                                                      CAST
# =====================================================================================================================
_CACHE = {}
def cast(t):
    """solved poses for time t (cached: the overlays need the anchors of the same frame)"""
    key = round(t, 4)
    if key in _CACHE: return _CACHE[key]
    tn = tension(t)
    p = A.grik_pose(base=E.GRIK_SPOT, yaw=-.11, t=t, tremble=min(1.0, 0.18 + 0.82 * tn) * ss(t, T_TREM - 0.2, T_TREM + 0.3), flinch=flinch(t))
    ear = ear_land(t); land = nose_land(t)
    p['panic'] = max(.17, 0.8 * win(t, T_DEL[0], T_DEL[0] + 1.6, 0.2), land)
    p['ear_droop'] = .69 * ss(t, T_SNACK, T_JUMP)
    p['sweat_drop'] = seg01(t, T_DROP, T_DROP + .49) if T_DROP <= t < T_DROP + .51 else 0.
    sq = ss(t, T_BRI[0] + 0.2, T_BRI[1]) * (1 - ss(t, T_BRI[1] + 0.4, T_BRI[2] + 0.2))
    controls = dict(sweat=.93 * ss(t, 0.0, 0.4) + .07, strain=.28 + .69 * tn, cheeks_puff=tn * .5 + .49 * land, squint=.95 * sq,
                    nose_twitch=max(land, 0.6 * ear) * (0.75 + 0.25 * math.sin(t * 23)))
    perch = 'ear_l' if ear > 0.001 else 'nose'
    def fly_target(solved): return A.fly_position(solved, t, land=max(ear, land), perch=perch)
    gq = A.grik(p, eyes_track=fly_target, **controls)
    ftgt = fly_target(p)
    kp = A.knight_pose(E.KNIGHT_SPOT, .02, eyes_track=ftgt, blink=max(pulse(t, 1.38, .09), pulse(t, 6.2, .09), pulse(t, 11.0, .09),
                       pulse(t, 17.4, .09), pulse(t, 21.9, .09), pulse(t, 31.2, .09), pulse(t, 36.0, .09)) * .96,
                       yawn=pulse(t, T_YAWN, 0.75))
    R = dict(p=p, grik=gq, fly=ftgt, knight=kp, tn=tn, land=max(ear, land))
    if len(_CACHE) > 64: _CACHE.clear()
    _CACHE[key] = R
    return R
def world_layers(t):
    c = cast(t); tn = c['tn']
    L = [E.camp_environment(t, dust=True), c['grik'], A.grik_club(c['p']['_rgrip'], c['p']['_club_axis']),
         A.fly(c['fly'], t, land=c['land'], yaw=.18), A.knight(c['knight'])]
    if t < T_DEL[1]: L.append(A.skeleton(E.SKELETON_SPOT, -.11, scratch=seg01(t, *T_SCR), delete=seg01(t, *T_DEL)))
    L += [A.slime(E.SLIME_SPOT, t, tremble=.20 + .55 * tn), A.bat(E.BAT_SPOT, t, yaw=-.22, tremble=.24 + .66 * tn)]
    L += list(E._goblin_pair(t, .24 + .65 * tn))
    return [l for l in L if l]

# =====================================================================================================================
#                                                      CAMERA (one take)
# =====================================================================================================================
CK = {
    'open': (V((0.8, 1.1, 2.5)), V((0.25, 1.62, 0.3)), 50),                  # the knight right foreground, Grik mid-air in the middle
    'grip': (V(E.GRIK_CLOSE[0]), V(E.GRIK_CLOSE[1]), E.GRIK_CLOSE[2]),   # waist-up on Grik: the shaking + sweat
    'skel': (V(E.SKELETON_CLOSE[0]), V(E.SKELETON_CLOSE[1]), E.SKELETON_CLOSE[2]),
    'ear': (V(E.EAR_CLOSE[0]), V(E.EAR_CLOSE[1]), E.EAR_CLOSE[2]),
    'study': (V((0.46, 1.38, 2.05)), V((0.36, 1.22, 0.37)), 52),        # face in the upper half, the menu panels below
    'wide': (V(E.WIDE[0]), V(E.WIDE[1]), E.WIDE[2]),
    'fly': (V(E.FLY_CLOSE[0]), V(E.FLY_CLOSE[1]), E.FLY_CLOSE[2]),
    'card': (V((0.40, 1.62, 1.62)), V((0.33, 1.48, 0.46)), 42),         # face above the A/B card
}
CAMKEYS = [(0.0, 'open'), (3.0, 'open'), (4.5, 'grip'), (7.8, 'grip'), (9.0, 'skel'), (11.25, 'skel'), (12.3, 'ear'), (15.3, 'ear'),
           (16.5, 'study'), (24.7, 'study'), (25.9, 'wide'), (27.3, 'wide'), (28.8, 'fly'), (33.9, 'fly'), (34.9, 'card'), (DUR + 1, 'card')]
def cam_key(nm, t):
    p, g, f = CK[nm]; d = V((0.03 * math.sin(t * 0.5), 0.02 * math.sin(t * 0.7), 0.03 * math.cos(t * 0.45)))
    if nm == 'open':
        tt = t if t < 20 else t - DUR
        p = p + V((0.05, 0.08, -0.35)) * seg01(tt, -3.0, 3.0)
    if nm == 'study': p = p + V((-0.06, 0.0, -0.25)) * ss(t, 16.5, 24.7)
    if nm == 'wide': p = p + V((0.0, 0.05, 0.3)) * ss(t, 24.7, 27.3)
    if nm == 'fly': p = p + V((0.0, -0.02, -0.18)) * ss(t, 28.8, 33.5)
    return p + d, g, f
def cam_shot(t):
    for (ta, a), (tb, b) in zip(CAMKEYS, CAMKEYS[1:]):
        if ta <= t < tb:
            if a == b: return cam_key(a, t)
            w = ss(t, ta, tb); pa, ga, fa = cam_key(a, t); pb, gb, fb = cam_key(b, t)
            return lerp3(pa, pb, w), lerp3(ga, gb, w), lerp(fa, fb, w)
    return cam_key('card', t)

# =====================================================================================================================
#                                                      RENDER
# =====================================================================================================================
def lights_for(t, pos):
    c = cast(t); head = c['p']['_head']
    close = 1.0 - min(1.0, max(0.0, (np.linalg.norm(V(pos) - head) - 1.3) / 1.5))
    ex = (((head + V((.54, .51, .76))), (251, 226, 197), .16 * close),)
    return E.camp_lights(brightness=brightness(t), extra=ex)
def frame_low(t):
    pos, tgt, fov = cam_shot(t)
    if os.environ.get('TESTCAM'):
        c_ = [float(x) for x in os.environ['TESTCAM'].split(',')]; pos, tgt, fov = V(c_[:3]), V(c_[3:6]), c_[6]
    cam = Camera.look(tuple(pos), tuple(tgt))
    R_ = Renderer(W, H, fog=E.SKY)
    img, vi, zb = zrender(R_, cam, world_layers(t), lights_for(t, pos), fov=fov, fog_start=3.5, fog_end=19.5, ambient=E.AMBIENT, return_z=True)
    arr = look.outline(np.asarray(img).astype(np.float32), zb, thr=0.16, dark=0.4, tint=(22, 20, 34))
    arr[zb == 0] = V(E.SKY, np.float32)
    return post.ps1(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)), levels=9), (R_, vi)

# =====================================================================================================================
#                                                      OVERLAYS (1080 x 1920)
# =====================================================================================================================
def tw(s, sc): return font.width(s, sc)
def ctext(d, s, y, sc, col, o=4, x=None):
    x = int(540 - tw(s, sc) / 2) if x is None else x
    look.draw_cells(d, look.text_cells(s, x, y, sc, col), o)
TX = dict(q=('WHY DO ENEMIES', 'FREEZE WHEN', 'YOU PAUSE?'), paused='PAUSED', menu=('RESUME', 'INVENTORY', 'SETTINGS', 'QUIT'),
          tag='HOLD STILL - PART 1', grip='GRIP', deleted='DELETED', fly='FLY: NOT AN ENEMY', sort='SORTING POTIONS: 14 MIN',
          inv='INVENTORY', set='SETTINGS', bri='BRIGHTNESS', snack='PLAYER: GETTING SNACK',
          set_rows=('SUBTITLE SIZE', 'CAMERA SHAKE', 'VIBRATION', 'MUSIC VOLUME', 'BRIGHTNESS', 'LANGUAGE', 'CREDITS'),
          a='A  UNPAUSE', b='B  KEEP HIM PAUSED', com='COMMENT A OR B', maj='THE MAJORITY DECIDES PART 2')
for _v in TX.values():
    for _s in ((_v,) if isinstance(_v, str) else _v): font.check(_s)
WHT = (246, 242, 230); YEL = (255, 214, 90); RED = (232, 52, 46); GREEN = (110, 236, 120); PUR = (176, 132, 255)
PANEL = (18, 16, 30); EDGE = (255, 214, 90)
def pop(t, t0, d=0.14): return min(1.0, max(0.0, (t - t0) / d))
def proj(cf, p):
    R_, vi = cf; q = R_.project(tuple(p), vi)
    return None if q is None else (q[0] * S, q[1] * S)
def box(im, xy, fill=PANEL, alpha=0.82, edge=None, ew=4):
    x0, y0, x1, y1 = [int(v) for v in xy]
    ov = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    d.rectangle([x0, y0, x1, y1], fill=fill + (int(255 * alpha),))
    if edge: d.rectangle([x0, y0, x1, y1], outline=edge + (255,), width=ew)
    im.alpha_composite(ov)
def question(d, t):
    if not (0 <= t < 2.95): return
    y = 190
    for s, col in zip(TX['q'], (WHT, WHT, YEL)):
        c = min(12, int(1000 / (len(s) * 6 - 1))); ctext(d, s, y, c, col, o=7); y += 8 * c + 26
def counter(im, d, t):
    s_ = paused_secs(t); hh, mm, sc_ = int(s_ // 3600), int(s_ // 60) % 60, int(s_) % 60
    txt = f"{TX['paused']} {hh:02d}:{mm:02d}:{sc_:02d}"
    big = 1.0 + 0.6 * (1 - pop(t, T_JUMP, 0.5)) if t >= T_JUMP else 1.0
    sc = int(round(5 * big)); w_ = tw(txt, sc); x = 1080 - 40 - w_; y = 70
    box(im, (x - 16, y - 14, 1080 - 26, y + 7 * sc + 14), alpha=0.75)
    d = ImageDraw.Draw(im)
    col = YEL if T_JUMP <= t < T_JUMP + 1.2 and int(t * 8) % 2 == 0 else WHT
    ctext(d, txt, y, sc, col, o=3, x=x)
    # the pause bars icon
    d.rectangle([x - 70, y, x - 56, y + 7 * sc], fill=WHT); d.rectangle([x - 46, y, x - 32, y + 7 * sc], fill=WHT)
def series_tag(d, t):
    if t >= 3.0: ctext(d, TX['tag'], 82, 4, (200, 196, 220), o=2, x=40)
def menu(im, t):
    """the PAUSE menu (0 -> the snack); the inventory / settings panels open from it"""
    if t >= T_SNACK + 0.25: return
    a = 1 - ss(t, T_SNACK, T_SNACK + 0.25)
    if t < T_INV + 0.25:
        x0, y0, x1, y1 = 300, 1390, 780, 1820
        box(im, (x0, y0, x1, y1), alpha=0.78 * a, edge=EDGE)
        d = ImageDraw.Draw(im); ctext(d, TX['paused'], y0 + 30, 8, YEL, o=4)
        cur = 1 if t >= T_INV else 0
        for i, s_ in enumerate(TX['menu']):
            y = y0 + 125 + i * 72; ctext(d, s_, y, 6, WHT if i == cur else (170, 168, 190), o=3)
            if i == cur and int(t * 2.5) % 2 == 0: ctext(d, '>', y, 6, YEL, o=3, x=540 - tw(s_, 6) // 2 - 60)
        return
    if t < T_SET:
        inventory(im, t, a); return
    settings(im, t, a)
def potion(d, cx, cy, col, s=1.0):
    w_, h_ = int(34 * s), int(46 * s)
    d.rectangle([cx - 8, cy - h_ // 2 - 14, cx + 8, cy - h_ // 2], fill=(150, 110, 80))
    d.ellipse([cx - w_ // 2, cy - h_ // 2, cx + w_ // 2, cy + h_ // 2], fill=col, outline=(20, 18, 28), width=4)
    d.ellipse([cx - w_ // 4, cy - h_ // 3, cx - w_ // 4 + 8, cy - h_ // 3 + 8], fill=(255, 255, 255))
P_COL = [(220, 60, 60), (70, 140, 240), (90, 210, 110), (220, 60, 60), (240, 200, 70), (70, 140, 240), (90, 210, 110), (220, 60, 60), (240, 200, 70)]
P_ORDER = [0, 3, 7, 1, 5, 2, 6, 4, 8]                        # sorted by colour, one swap per tick
def inventory(im, t, a):
    x0, y0, x1, y1 = 120, 1330, 960, 1830
    box(im, (x0, y0, x1, y1), alpha=0.85 * a, edge=EDGE); d = ImageDraw.Draw(im)
    ctext(d, TX['inv'], y0 + 26, 7, YEL, o=3)
    n_done = sum(1 for ts in SORT if t >= ts)
    order = list(range(POTIONS))
    for k in range(min(n_done, len(SORT))):              # selection sort towards P_ORDER, one swap per tick
        want = P_ORDER[k]; j = order.index(want); order[k], order[j] = order[j], order[k]
    for slot in range(POTIONS):
        cx = x0 + 120 + (slot % 5) * 150; cy = y0 + 190 + (slot // 5) * 150
        d.rectangle([cx - 58, cy - 58, cx + 58, cy + 58], outline=(90, 86, 120), width=4)
        moving = any(ts <= t < ts + 0.35 for ts in SORT) and slot == min(n_done - 1, len(SORT) - 1)
        potion(d, cx, cy + (-14 if moving else 0), P_COL[order[slot]], 1.15 if moving else 1.0)
    if t >= T_INV + 0.6:
        k = pop(t, T_INV + 0.6, 0.18); sc = 5
        box(im, (60, 990, 60 + tw(TX['sort'], sc) + 40, 1064), fill=(40, 30, 10), alpha=0.9, edge=YEL)
        d = ImageDraw.Draw(im); ctext(d, TX['sort'], 1004 + int(10 * (1 - k)), sc, YEL, o=3, x=80)
def settings(im, t, a):
    x0, y0, x1, y1 = 120, 1330, 960, 1830
    box(im, (x0, y0, x1, y1), alpha=0.85 * a, edge=EDGE); d = ImageDraw.Draw(im)
    ctext(d, TX['set'], y0 + 26, 7, YEL, o=3)
    scroll = 60 * ss(t, T_SET + 0.4, T_BRI[0] - 0.2) + 60 * ss(t, T_BRI[2], T_SNACK - 0.3)
    rows = TX['set_rows']; bri_i = rows.index('BRIGHTNESS')
    for i, s_ in enumerate(rows):
        y = y0 + 120 + i * 62 - int(scroll)
        if y < y0 + 100 or y > y1 - 50: continue
        hot = i == bri_i and T_BRI[0] - 0.4 <= t < T_BRI[2] + 0.4
        ctext(d, s_, y, 5, YEL if hot else WHT, o=3, x=x0 + 50)
        lvl = 0.5 if i != bri_i else 0.5 + 0.5 * ss(t, T_BRI[0], T_BRI[1]) * (1 - ss(t, T_BRI[1] + 0.4, T_BRI[2])) + (0.05 if t > T_BRI[2] else 0)
        bx = x0 + 520; d.rectangle([bx, y + 4, bx + 260, y + 30], fill=(60, 56, 80))
        d.rectangle([bx, y + 4, bx + int(260 * min(1.0, lvl)), y + 30], fill=YEL if hot else (150, 146, 190))
def grip_bar(im, t, cf):
    if t < T_TREM or t >= T_CARD + 0.4: return
    c = cast(t); q = proj(cf, A.anchors(c['p'])['grip_bar'])
    if q is None: return
    g = grip_at(t); k = pop(t, T_TREM, 0.2)
    bw, bh = 230, 30; x = int(q[0] - bw / 2); y = int(q[1] - 70)
    x = max(30, min(1080 - bw - 30, x)); y = max(240, min(1150, y))
    box(im, (x - 10, y - 50, x + bw + 10, y + bh + 10), alpha=0.75 * k)
    d = ImageDraw.Draw(im)
    col = GREEN if g > 50 else (YEL if g > 15 else RED)
    blink = g < 5 and int(t * 6) % 2 == 0
    ctext(d, f"{TX['grip']} {int(round(g))}%", y - 42, 4, RED if blink else WHT, o=2, x=x)
    d.rectangle([x, y, x + bw, y + bh], fill=(50, 46, 60)); d.rectangle([x, y, x + int(bw * g / 100), y + bh], fill=WHITE if blink else col)
WHITE = (255, 255, 255)
def stamp(im, t, cf):
    if not (T_DEL[0] <= t < T_DEL[0] + 1.6): return
    q = proj(cf, A.skeleton_anchors(E.SKELETON_SPOT, -.11)['deleted'])
    if q is None: return
    k = pop(t, T_DEL[0], 0.12); a = 1 - ss(t, T_DEL[0] + 1.25, T_DEL[0] + 1.6); sc = 9
    w_ = tw(TX['deleted'], sc) + 60; h_ = 7 * sc + 50
    lay = Image.new('RGBA', (w_ + 20, h_ + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle([10, 10, 10 + w_, 10 + h_], outline=RED + (255,), width=10)
    look.draw_cells(d, look.text_cells(TX['deleted'], 40, 35, sc, RED + (255,)), 0)
    z = 1.0 + 0.7 * (1 - k); lay = lay.resize((int(lay.size[0] * z), int(lay.size[1] * z)), Image.NEAREST).rotate(12, expand=True, resample=Image.NEAREST)
    al = lay.split()[3].point(lambda v: int(v * a)); lay.putalpha(al)
    x = int(q[0] - lay.size[0] / 2); y = int(q[1] - lay.size[1] / 2)
    im.alpha_composite(lay, (max(0, min(1080 - lay.size[0], x)), max(0, min(1900 - lay.size[1], y))))
def fly_label(im, t, cf):
    if not (12.15 <= t < T0['03'] + 2.9): return
    q = proj(cf, cast(t)['fly'])
    if q is None: return
    k = pop(t, 12.15, 0.15); sc = 5; w_ = tw(TX['fly'], sc)
    x, y = 80, 1040
    box(im, (x - 20, y - 18, x + w_ + 20, y + 7 * sc + 18), fill=(30, 30, 12), alpha=0.88 * k, edge=YEL)
    d = ImageDraw.Draw(im); ctext(d, TX['fly'], y, sc, YEL, o=3, x=x)
    if k > 0.5:
        sx, sy = x + w_ // 2, y - 20; d.line([sx, sy, q[0], q[1] + 30], fill=YEL, width=6)
        d.ellipse([q[0] - 46, q[1] - 46, q[0] + 46, q[1] + 46], outline=YEL, width=5)
def snack_label(im, t):
    if not (T_SNACK + 0.2 <= t < T_JUMP): return
    k = pop(t, T_SNACK + 0.2, 0.2); sc = 6; w_ = tw(TX['snack'], sc)
    box(im, (540 - w_ // 2 - 26, 1560, 540 + w_ // 2 + 26, 1560 + 7 * sc + 44), alpha=0.85 * k, edge=(170, 168, 190))
    ctext(ImageDraw.Draw(im), TX['snack'], 1582, sc, WHT, o=3)
def card(im, t):
    if t < T_CARD: return
    k = sm(seg01(t, T_CARD, T_CARD + 0.35)); yoff = int(520 * (1 - k))
    x0, y0, x1 = 90, 1350 + yoff, 990
    box(im, (x0, y0, x1, y0 + 150), fill=(14, 60, 30), alpha=0.92, edge=GREEN, ew=6)
    box(im, (x0, y0 + 180, x1, y0 + 330), fill=(40, 22, 70), alpha=0.92, edge=PUR, ew=6)
    d = ImageDraw.Draw(im)
    ctext(d, TX['a'], y0 + 50, 7, WHT, o=4, x=x0 + 30)
    ctext(d, TX['b'], y0 + 230, 7, WHT, o=4, x=x0 + 30)
    ix = x1 - 82; iy = y0 + 40                                 # play / pause icons
    d.polygon([(ix, iy), (ix + 64, iy + 36), (ix, iy + 72)], fill=GREEN)
    d.rectangle([ix, iy + 180, ix + 20, iy + 252], fill=PUR); d.rectangle([ix + 40, iy + 180, ix + 60, iy + 252], fill=PUR)
    if t >= T_CARD + 0.5:
        ctext(d, TX['com'], y0 + 370, 7, YEL, o=4)
        ctext(d, TX['maj'], y0 + 450, 4, WHT, o=3)
def overlays(im, t, cf):
    d = ImageDraw.Draw(im); question(d, t); series_tag(d, t)
    counter(im, d, t); menu(im, t); grip_bar(im, t, cf); stamp(im, t, cf); fly_label(im, t, cf); snack_label(im, t); card(im, t)
SUBS = look.WordPop(SCR, LINES, W, H, S, {'N': (244, 240, 58)}, sub_y=0.64,
                    hil={'PAUSE', 'DELETED', 'GONE', 'FLY', 'MONSTER', 'POTIONS', 'SNACK', 'THIRTY-EIGHT', 'LANDED', 'FALLS', 'PAUSED', 'STILL'}) \
    if 'words' in SCR else None
CTA = cta.Achievement(t0=T_LIKE, lang='en', dur=1.5 * SPEED, y=330)
CTA.x = 1080 - CTA.card[0].size[0] - 36
def frame_final(t):
    if t >= DUR: t = t - DUR
    img, cf = frame_low(t); arr = post.upscale(img, S)
    b = brightness(t)
    if b > 1.0: arr = arr + (255 - arr) * min(0.85, (b - 1.0) / 1.9)          # the brightness gag: the picture washes out
    dm = dim(t)
    if dm > 0: arr = arr * (1 - 0.55 * dm)
    if T_JUMP - 0.05 <= t < T_JUMP + 0.25: arr = fx.flash(arr, t, T_JUMP - 0.05, 0.25, (255, 255, 255), 0.6)
    if T_DEL[0] <= t < T_DEL[0] + 0.2: arr = fx.shake(arr, t, T_DEL[0], 0.18, 6)
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA'); overlays(im, t, cf)
    arr = np.asarray(im.convert('RGB')).astype(np.float32)
    if SUBS: arr = SUBS.apply(arr, t)
    arr = CTA.apply(arr, t)
    return arr

SB = [int(round(x * FPS)) for x in (8.8, 16.4, 24.8, 31.0)]                 # 5 sequences (render_seq rule)
SEQS = [('s1', 0, SB[0]), ('s2', SB[0], SB[1]), ('s3', SB[1], SB[2]), ('s4', SB[2], SB[3]), ('s5', SB[3], N)]

TEST = os.environ.get('TEST')
if TEST and __name__ == '__main__':
    if TEST == 'seq': ts = [0.0, 1.5, 3.0, 3.8, 5.5, 8.0, 9.6, 10.5, 11.0, 12.4, 13.8, 15.0, 16.0, 17.5, 19.6, 21.2, 23.6, 24.6, 25.4, 26.4,
                            27.6, 28.6, 30.4, 32.4, 33.4, 34.6, 35.6, 37.0, 38.5, round(DUR - 0.05, 2)]
    elif TEST == 'loop': ts = [round(DUR - 0.5, 2), round(DUR - 0.05, 2), 0.0, 0.3]
    elif TEST == 'sheet': ts = [round(x, 2) for x in np.arange(0, DUR, float(os.environ.get('STEP', '0.6')))]
    else: ts = [float(x) for x in TEST.split(',')]
    tw_ = int(os.environ.get('TW', '200')); th = tw_ * 16 // 9
    ims = [Image.fromarray(np.clip(frame_final(x), 0, 255).astype(np.uint8)).resize((tw_, th), Image.LANCZOS) for x in ts]
    per_ = int(os.environ.get('PER', '8')); rows = (len(ims) + per_ - 1) // per_
    shp = Image.new('RGB', (min(per_, len(ims)) * (tw_ + 2), rows * (th + 18)), (30, 30, 30)); dd = ImageDraw.Draw(shp)
    for i, (im, x) in enumerate(zip(ims, ts)):
        shp.paste(im, ((i % per_) * (tw_ + 2), (i // per_) * (th + 18))); dd.text(((i % per_) * (tw_ + 2) + 4, (i // per_) * (th + 18) + th + 3), f'{x:.2f} {x / SPEED:.1f}f', fill=(255, 255, 0))
    shp.save(os.environ.get('TEST_OUT', 'test_pf.png')); print('test written', DUR, round(DUR / SPEED, 2)); sys.exit()

QA = dict(fps=FPS, dur=DUR, W=W, frame=lambda t: Image.fromarray(np.clip(frame_final(t), 0, 255).astype(np.uint8)).resize((W, H), Image.BOX), chars={},
          geom=lambda t, name, st, V_: [], camera=lambda t: cam_shot(t)[0], min_cam_dist=0.3, camera_ok=lambda p: True, allow_jump=[], weapon_events=[],
          scenes=[dict(id=n_, t0=a / FPS, t1=b / FPS, action=n_) for n_, a, b in SEQS],
          texts=lambda: [('hud', s, 10) for s in TX['q']])
def world(t, cam=None, fov=None): return world_layers(t), None

# =====================================================================================================================
#                                                      AUDIO
# =====================================================================================================================
def music_cues():
    return [('menu', 0.0, T_JUMP), ('tape_slow', T_JUMP, T_LAND[0]), ('choice', T_CARD, DUR)]
def sfx_cues():
    import examples.pausefreeze_sfx as PS
    C = PS.Cue
    c = [C('pause_blip', 0.04, .44, 0.), C('tremble_creak', T_TREM - 0.1, .23, -.17), C('sweat_drip', T_DROP + 0.47, .34, -.14),
         C('held_breath', T_TREM + 1.1, .16, -.16), C('tremble_creak', T_SCR[0] + 0.3, .18, .3),
         C('deleted_glitch', T_DEL[0], .36, .41), C('pixel_dissolve', T_DEL[0] + 0.12, .26, .41),
         C('nose_squeak', T_EAR[0] + 0.3, .2, -.1), C('menu_tick', T_INV, .45, 0.)]
    for i, ts in enumerate(SORT):
        c += [C('inventory_slide', ts - 0.1, .3, (.1, -.1)[i % 2]), C('inventory_tick', ts + 0.15, .3, (.12, -.12)[i % 2])]
        if i % 3 == 1: c.append(C('tremble_creak', ts + 0.1, .15, -.2))
    c += [C('menu_tick', T_SET, .43, 0.), C('page_turn', T_SET + 0.5, .34, .07), C('page_turn', T_SET + 1.1, .25, -.07),
          C('brightness_slider', T_BRI[0], .36, .13), C('brightness_slider', T_BRI[2] - 0.6, .25, .13), C('sweat_drip', T_BRI[1] + 0.3, .27, -.21),
          C('menu_tick', T_SNACK, .35, 0.), C('knight_yawn', T_YAWN - 0.5, .34, .35), C('snack_crunch', T_SNACK + 0.9, .33, -.39),
          C('snack_crunch', T_SNACK + 2.0, .19, -.36), C('tremble_creak', T_SNACK + 1.6, .2, -.16),
          C('time_whoosh', T_JUMP - 0.08, .54, 0.), C('tremble_creak', T_JUMP + 1.4, .25, -.13), C('held_breath', T_JUMP + 2.2, .18, -.10),
          C('tremble_creak', T_LAND[0] - 0.6, .27, -.10), C('nose_squeak', T_LAND[1] + 0.1, .35, -.09), C('held_breath', T_LAND[1] + 0.5, .25, -.09),
          C('tremble_creak', T_LAND[1] + 1.4, .25, -.08), C('nose_squeak', T_CARD - 0.4, .26, -.09), C('card_pop', T_CARD, .46, 0.),
          C('nose_squeak', T_CARD + 2.0, .22, -.08)]
    return [x for x in c if 0 <= x.time < DUR]
def fly_pan(t0, t1, n=8):
    """(fraction, pan) pairs from the fly's screen x"""
    out = []
    for i in range(n):
        u = i / (n - 1); t = lerp(t0, t1, u); pos, tgt, fov = cam_shot(t)
        R_ = Renderer(W, H); vi = Camera.look(tuple(pos), tuple(tgt)).view() if hasattr(Camera, 'view') else None
        try:
            cam = Camera.look(tuple(pos), tuple(tgt)); fw = V(tgt) - V(pos); fw = fw / np.linalg.norm(fw)
            rt = np.cross(fw, V((0, 1, 0))); rt = rt / np.linalg.norm(rt); x = float(np.dot(V(cast(t)['fly']) - V(pos), rt))
            pan = max(-0.6, min(0.6, x * 1.5))
        except Exception: pan = 0.0
        out.append((u, pan))
    return tuple(out)
def build_audio(path):
    import soundfile as _sf
    from nightkit import sfx
    from nightkit.audio import Sound, duck_envelope
    import examples.pausefreeze_music as PM
    import examples.pausefreeze_sfx as PS
    s = Sound(DUR, loop=False, seed=93); sr = s.sr; n = s.n; t = s.t
    def fit(x):
        x = x.astype(float); return x[:n] if len(x) >= n else np.vstack([x, np.zeros((n - len(x), 2))])
    def put(buf, x, t0, v=1.0):
        i = int(round(t0 * sr))
        if i >= n or i + len(x) <= 0: return
        if i < 0: x = x[-i:]; i = 0
        j = min(n, i + len(x)); buf[i:j] += (x * v)[:j - i]
    # the paused world: almost silent, a soft room tone (the TV hum) that drops out while the player is away
    FX = sfx.bandpass(np.random.default_rng(702).normal(0, 1, n), 60, 300) * 0.02
    put(FX, cta.chime(sr), CTA.t0, 1.0)
    buzz = (PS.Buzz(0., T_EAR[0], .126, fly_pan(0.0, T_EAR[0])), PS.Buzz(T_EAR[0], T_EAR[1], .09, -.1, True),
            PS.Buzz(T_EAR[1], T_LAND[0] + 0.2, .098, fly_pan(T_EAR[1], T_LAND[0])), PS.Buzz(T_LAND[0] + 0.2, DUR, .156, .10, True))
    cf = fit(PS.mix(sfx_cues(), DUR, buzz=buzz))
    sc_ = PM.score(music_cues(), DUR, sr); mus = fit(sc_['music'] + sc_['stings'])
    NB = np.zeros(n); wins = []
    for k_, t0 in LINES:
        a_, ar = _sf.read(os.path.join(TTS_DIR, 'pf', f'{k_}.wav')); a_ = a_ if a_.ndim == 1 else a_.mean(1)
        a_ = np.interp(np.arange(int(len(a_) * sr / ar)) / sr, np.arange(len(a_)) / ar, a_)
        act = np.abs(a_) > 0.02 * np.abs(a_).max(); g_ = 0.12 / np.sqrt((a_[act] ** 2).mean())
        put(NB, a_ * g_, t0); wins.append((t0, t0 + len(a_) / sr))
    gd = duck_envelope(n, sr, wins, -14.0, 0.04, 0.3)
    mg = 0.08 + 0.34 * np.clip((gd - 0.2) / 0.8, 0, 1) ** 2
    cg = 0.2 + 0.8 * gd
    L = FX + mus[:, 0] * mg + cf[:, 0] * cg; R_ = np.roll(FX, 200) + mus[:, 1] * mg + cf[:, 1] * cg
    pk0 = max(np.abs(L).max(), 1e-6); gv = pk0 * 1.7 / np.abs(NB).max()
    if os.environ.get('MIXREPORT'):
        for k_, t0 in LINES:
            i0, i1 = int(t0 * sr), int(min(DUR, t0 + SCR['dur'][k_]) * sr); v_ = NB[i0:i1] * gv; b_ = (L[i0:i1] + R_[i0:i1]) / 2
            print('mix', k_, 'voice/back %+.1f dB' % (20 * np.log10(np.sqrt((v_ ** 2).mean()) / (np.sqrt((b_ ** 2).mean()) + 1e-9))))
    s.L = L + NB * gv; s.R = R_ + NB * gv; s.reverb(0.08, length=1.0, decay=2.6)
    fi = np.clip(t / 0.008, 0, 1); s.L = s.L * fi; s.R = s.R * fi
    return s.save(path, peak=0.9)
if __name__ == '__main__' and os.environ.get('PART') == 'audio':
    print(build_audio(os.path.join(OUT, os.environ.get('AUDIO_NAME', 'pause_freeze.wav')))); sys.exit()

if __name__ == '__main__' and os.environ.get('PART') and os.environ.get('PART') != 'audio':
    a, b = map(int, os.environ['PART'].split(':'))
    import subprocess
    p = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W * S}x{H * S}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', os.path.join(OUT, f"{os.environ.get('PART_PREFIX', 'pf')}_{a:05d}.mp4")], stdin=subprocess.PIPE)
    vhs = post.VHS(W * S, H * S, S, grade='none', chroma=0, scan_dark=1.0, vignette=0.45, grain=1.2, band_period=1e9)
    for f in range(a, min(b, N)): p.stdin.write(vhs(frame_final(f / FPS), f, f / FPS).tobytes())
    p.stdin.close(); p.wait(); print('part done', a, b); sys.exit()
