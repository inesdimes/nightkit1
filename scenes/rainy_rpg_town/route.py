"""The closed 10-minute first-person walking loop through OAKHAVEN (scenes/rainy_rpg_town, 16 Dec 2026).

A periodic cubic spline through hand-placed control points (plan view: x east, z north, y up), resampled by arc length.
Zone windows come from the brief (seconds of the 600 s loop); the walking speed inside each zone = that zone's path length / its
duration (all within 1.25-1.45 m/s), blended over 8 s at the joins so the pace never jumps. Camera height follows the ground
(route.ground_y) + 1.62 m eye height + a gentle head-bob at the step cadence (an integer number of steps per loop, so frame 0 and
frame 14,400 are the same pose). Yaw follows a heavily smoothed tangent (look-ahead) -> cushioned turns."""
import math
import numpy as np
from scipy.interpolate import CubicSpline

LOOP = 600.0; FPS = 24; NF = int(LOOP * FPS)
ZONES = [('gate', 0.0, 85.0), ('plaza', 85.0, 180.0), ('alley', 180.0, 270.0), ('bridge', 270.0, 360.0),
         ('tavern', 360.0, 450.0), ('tower', 450.0, 530.0), ('overlook', 530.0, 600.0)]
# control points (x, z) - zone markers say where each zone STARTS on the path
CTRL = [
    # 1 gate: on the road south of the wall, through the timber arch (z = 0), past the guardhouse, up the high street
    ('gate', (1.0, -20.0), 1.5), (0.7, -12.0), (0.2, -5.0), (0.0, 4.0), (0.4, 14.0), (-0.8, 26.0), (-1.4, 38.0), (0.2, 50.0), (1.8, 62.0),
    (2.6, 73.0),
    # 2 plaza: up the west side between the stalls, round the fountain at the north end, down the east side, out at the SE corner
    ('plaza', (3.9, 84.0), 3.0), (5.9, 96.0), (7.1, 110.0), (7.9, 123.0), (10.5, 134.5), (19.3, 142.5), (28.8, 136.5), (31.2, 124.0),
    (31.5, 110.0), (32.4, 97.0), (36.6, 88.5),
    # 3 the lantern alley, winding east then north-east
    ('alley', (44.5, 84.5)), (54.9, 83.5), (64.7, 86.0), (73.2, 90.5), (82.4, 92.5), (92.1, 92.0), (101.3, 94.5), (109.2, 100.0),
    (116.5, 106.0), (125.7, 109.0), (135.4, 111.5), (144.0, 116.0), (149.5, 123.0),
    # 4 canal: west along the south bank, over the arched stone bridge (north), round onto the north bank
    ('bridge', (151.3, 131.0), -2.0), (148.2, 138.0), (139.7, 141.5), (128.1, 142.5), (117.1, 142.5), (108.0, 143.0), (101.3, 145.0),
    (98.0, 149.0), (97.6, 155.0), (97.6, 161.0), (96.9, 166.5), (93.0, 171.0), (86.0, 173.2), (77.5, 173.5),
    # 5 tavern street, west, under the covered porch of THE SLEEPY SLIME INN, then round the village green
    ('tavern', (67.7, 173.0)), (58.0, 173.0), (48.2, 173.0), (38.4, 173.0), (28.7, 173.0), (18.9, 173.0), (9.5, 174.5), (1.5, 179.0),
    (-7.0, 182.0), (-16.0, 181.0), (-22.5, 175.5), (-26.5, 168.5),
    # 6 the stepping-stone path winding south past the mage tower
    (-31.0, 164.0), ('tower', (-37.5, 159.0), 6.0), (-42.0, 151.5), (-46.0, 143.0), (-50.0, 135.5), (-50.5, 127.0), (-51.5, 119.0),
    (-48.5, 111.0), (-45.0, 103.0), (-47.5, 94.0), (-51.5, 86.0), (-51.0, 77.0), (-48.5, 68.0),
    # 7 up the hillside overlook (south-west, outside the town), down round the end of the wall, back onto the gate road
    ('overlook', (-50.0, 49.0), 5.5), (-50.5, 38.0), (-47.0, 26.0), (-40.0, 14.0), (-31.0, 3.0), (-25.5, -6.0), (-20.0, -16.0),
    (-15.8, -24.5), (-11.4, -28.3), (-8.0, -29.0), (-4.6, -28.3), (-1.6, -26.4), (0.3, -23.4),
]
EYE = 1.62
TOWER_C = np.array([-58.5, 127.0])
FOUNTAIN_C = np.array([19.6, 134.0])

def _pts():
    P = []; marks = {}
    for c in CTRL:
        if isinstance(c[0], str): marks[c[0]] = (len(P), c[2] if len(c) > 2 else 0.0); P.append(c[1])
        else: P.append(c)
    return np.array(P, float), marks

class Route:
    def __init__(self, ground_y=None):
        P, self.marks = _pts(); self.ctrl = P
        Pc = np.vstack([P, P[:1]]); d = np.r_[0, np.cumsum(np.hypot(*np.diff(Pc, axis=0).T))]
        self.sp = CubicSpline(d, Pc, bc_type='periodic'); self.Lc = d[-1]
        # dense arc-length table
        u = np.linspace(0, self.Lc, 40001); xy = self.sp(u); seg = np.hypot(*np.diff(xy, axis=0).T); s = np.r_[0, np.cumsum(seg)]
        self.L = s[-1]; self.u_of_s = lambda ss: np.interp(np.mod(ss, self.L), s, u)
        self.ctrl_s = np.interp(d[:-1], u, s)
        self.zone_s = {nm: self.ctrl_s[i] + off for nm, (i, off) in self.marks.items()}
        self.ground_y = ground_y or (lambda x, z: 0.0)
        # time -> arc length: piecewise-constant speed per zone, blended (8 s) -> integrate
        names = [z[0] for z in ZONES]; self.s_origin = self.zone_s['gate']
        s0 = [self.zone_s[n] for n in names] + [self.L + self.s_origin]
        self.zone_len = {n: s0[i + 1] - s0[i] for i, n in enumerate(names)}
        self.zone_speed = {n: self.zone_len[n] / (ZONES[i][2] - ZONES[i][1]) for i, n in enumerate(names)}
        tt = np.arange(0, LOOP, 1.0 / (FPS * 4)); v = np.zeros_like(tt)
        for i, (n, a, b) in enumerate(ZONES): v[(tt >= a) & (tt < b)] = self.zone_speed[n]
        k = int(8.0 * FPS * 4); ker = np.hanning(k); ker /= ker.sum()
        vv = np.convolve(np.r_[v[-k:], v, v[:k]], ker, 'same')[k:-k]
        ds = np.r_[0, np.cumsum((vv[:-1] + vv[1:]) / 2 / (FPS * 4))]; ds *= self.L / (ds[-1] + vv[-1] / (FPS * 4))
        self._tt, self._ss, self._vv = tt, ds, vv
        # smoothed heading (circular): average the tangent over +-HEAD_WIN metres ahead-biased
        self.n_s = 8192; ss = np.linspace(0, self.L, self.n_s, endpoint=False); xy = self.sp(self.u_of_s(ss))
        tg = self.sp(self.u_of_s(ss), 1); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
        dsm = self.L / self.n_s
        def circ_smooth(a, metres):
            k = max(3, int(metres / dsm)) | 1; ker = np.hanning(k + 2)[1:-1]; ker /= ker.sum()
            ap = np.r_[a[-k:], a, a[:k]]; return np.convolve(ap, ker, 'same')[k:-k]
        ahead = int(2.5 / dsm)                                   # look a little ahead (turns start before the corner)
        tx = np.roll(tg[:, 0], -ahead); tz = np.roll(tg[:, 1], -ahead)
        tx, tz = circ_smooth(tx, 9.0), circ_smooth(tz, 9.0)
        self.yaw_tab = np.unwrap(np.arctan2(tx, tz)); self.ss_tab = ss; self.xy_tab = xy
        self._circ_smooth = circ_smooth

    def s_at(self, t):
        t = np.mod(t, LOOP); return np.interp(t, self._tt, self._ss) + self.s_origin
    def speed_at(self, t): return np.interp(np.mod(t, LOOP), self._tt, self._vv)
    def xz(self, s): return self.sp(self.u_of_s(s))
    def yaw_at_s(self, s):
        s = np.mod(s, self.L); y = np.interp(s, np.r_[self.ss_tab, self.L], np.r_[self.yaw_tab, self.yaw_tab[0] + (self.yaw_tab[-1] - self.yaw_tab[0]) + (self.yaw_tab[1] - self.yaw_tab[0])])
        return y
    def zone(self, t):
        t = np.mod(t, LOOP)
        for n, a, b in ZONES:
            if a <= t < b: return n
        return ZONES[-1][0]

if __name__ == '__main__':
    r = Route()
    print('loop length %.1f m' % r.L)
    for n, a, b in ZONES: print('%-9s %5.1f m  %4.2f m/s' % (n, r.zone_len[n], r.zone_speed[n]))
