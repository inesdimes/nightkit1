"""UNPICKED LOOT STORY - OUTRO (12 s): deep midnight-blue PS1 menu screen, drifting pixel sparkles, INSERT DISC 2 / CHECK YOUR GROUND LOOT NEXT RUN.
The left and right thirds stay empty for the YouTube end cards."""
import os, sys, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from uls_common import *
DUR = 12.0; N = int(round(DUR * FPS))
_y = np.linspace(0, 1, FH, dtype=np.float32)[:, None, None]; BG = np.repeat(V([[[10, 14, 54]]], np.float32) * (1 - _y) + V([[[20, 34, 104]]], np.float32) * _y, FW, 1)
def frame_final(t):
    arr = BG.copy(); im = Image.new('RGBA', (CW, C.CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(70):
        sp = 3 + 7 * hsh(i, 1); x = (hsh(i, 2) * CW + 6 * math.sin(t * 0.6 + i)) % CW; y = (hsh(i, 3) * C.CH - sp * t) % C.CH; tw = 0.5 + 0.5 * math.sin(t * (1.2 + hsh(i, 4)) + i * 2.1); a = int(40 + 170 * tw); c = ((150, 190, 255), (255, 232, 160), (214, 160, 255))[i % 3]
        d.point((x, y), fill=c + (a,))
        if i % 4 == 0 and tw > 0.6: d.line([(x - 2, y), (x + 2, y)], fill=c + (a // 2,)); d.line([(x, y - 2), (x, y + 2)], fill=c + (a // 2,)); d.point((x, y), fill=(255, 255, 255, a))
    b = np.asarray(im.resize((FW, FH), Image.NEAREST)).astype(np.float32); arr = arr * (1 - b[..., 3:4] / 255) + b[..., :3] * b[..., 3:4] / 255
    cv = Canvas(); k = sm(seg01(t, 0.7, 1.5))
    if k > 0:
        cv.ct('INSERT DISC 2', 34 + int(8 * (1 - k)), YEL, 4)
        if t > 1.6: cv.ct('CHECK YOUR GROUND LOOT', 82, WHT, 2); cv.ct('NEXT RUN.', 104, WHT, 2)
    tx = cv.apply(arr); arr = arr * (1 - k) + tx * k; arr = fade(arr, 1 - sm(seg01(t, 0, 0.8)), (8, 10, 40)); return fade(arr, sm(seg01(t, 11.2, 11.95)))
def build_audio(path):
    m = Aud(DUR, 13)
    for t0, ch in ((0.3, (53, 60, 65, 69)), (2.7, (50, 57, 62, 65)), (5.1, (46, 58, 62, 65)), (7.0, (48, 60, 64, 67)), (8.9, (41, 53, 60, 65, 69))):
        L = 2.6 if t0 < 8 else 2.8; m.note(t0, ch[0] - 12, L, 0.05, 'bass'); [m.note(t0 + 0.05 * j, n_, L, 0.02, 'reed') for j, n_ in enumerate(ch)]; [m.note(t0 + 0.3 * j, n_ + 12, 1.6, 0.05, 'bell') for j, n_ in enumerate(ch[1:])]
    for t0, n_ in ((1.5, 81), (2.1, 79), (3.9, 77), (4.5, 74), (6.0, 77), (6.5, 74), (7.9, 76), (8.4, 79), (8.9, 81)): m.note(t0, n_, 1.8, 0.045, 'bell')
    e = np.clip((11.9 - m.t) / 0.7, 0, 1); m.mus *= e; return m.save_raw(path)
if __name__ == '__main__': run(sys.modules[__name__], 'uls5')
