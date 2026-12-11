"""HERO CLONE - extra adventure knights for crowds / queues (Insert Disc 2, 11 Dec 2026).
The series knight (quest_egg_assets.knight, hd + body.Performer pose) with another cape / plume colour, so a row of "Level 1 heroes"
reads as different people at 180x320. Colours: CAPES['red'] / ['green'] / ['purple'] / ['orange'] or any RGB.
    from assets.hero_clone import hero_clone, CAPES
    Q = hero_clone(P, 'red')                     # P = a pose dict (body.Performer.at(t) + base / yaw), like QEA.knight(P)
"""
import os, sys
_EX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'examples')
if _EX not in sys.path: sys.path.insert(0, _EX)
import quest_egg_assets as QEA

CAPES = dict(red=(196, 46, 40), green=(52, 150, 64), purple=(132, 66, 170), orange=(220, 120, 36))

def recolor(Q, tint):
    """every blue face (the series knight's cape, plume, tabard) -> tint, keeping its shading"""
    tr, tg, tb = tint
    for q in Q:
        r, g, b = q['col']
        if b > r + 25 and b > g + 10:
            k = (r + g + b) / 3.0 / 110.0
            q['col'] = (int(min(255, tr * k)), int(min(255, tg * k)), int(min(255, tb * k)))
    return Q

def hero_clone(P, cape='red'):
    tint = CAPES.get(cape, cape) if isinstance(cape, str) else cape
    return recolor(QEA.knight(P), tint)
