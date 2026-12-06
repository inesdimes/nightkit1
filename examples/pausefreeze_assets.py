"""Hold Still procedural cast. Metres, Y up, local +Z forward.

A camera at +Z looking -Z sees +X on the left. FOV is horizontal.
Like hd.human, character builders populate solved anchors in their pose dict.
"""
from itertools import chain
import math

import numpy as np

from examples import bossshop_assets, quest_egg_assets, skeleton_archer_assets as bones
from nightkit import face, facerig, fx, hd

V = np.array
I = np.eye(3)
TAU = math.tau
SKIN = (91, 155, 71)
GRIK = hd.spec(h=1.08, build=.76, skin=SKIN, hair=SKIN,
               hair_style="bald", eye=(119, 71, 38), brow=(53, 66, 32),
               tunic=(136, 74, 52), tunic2=(98, 53, 43), skirt=.12,
               collar=(195, 147, 81), sleeves="short", pants=(93, 63, 58),
               boots=(73, 52, 49), belt=(87, 56, 37), buckle=(221, 172, 86))
CLUB_TIP = .71
FLY_BODY_LENGTH = .08


def _clamp(x):
    return min(1., max(0., float(x)))


def grik_pose(mode="jump", base=None, yaw=0., *, t=0., tremble=0., flinch=0.):
    """Jump or exhausted Part 2 block. Jump base is about 1 m above ground."""
    if mode not in ("jump", "exhausted"):
        raise ValueError(f"Unknown Grik pose {mode!r}")
    wobble = _clamp(tremble)
    flinch = _clamp(flinch)
    p = dict(base=base if base is not None else (0., .92 if mode == "jump" else .09, 0.),
             yaw=yaw, t=t, tremble=wobble, mode=mode, head_scale=1.91,
             rpole=(1., -.32, -.39), lpole=(-1., -.26, -.64),
             rfingers="grip", lfingers="relaxed")
    if mode == "exhausted":
        p.update(pitch=-1.46, lean=-.06, head=(.22, -.15, -.09),
                 rh=(.37, .51, .05), lh=(-.34, .38, .10),
                 rf=(.20, .082, .025), lf=(-.19, .075, -.015),
                 strain=.22, squint=.58, rfingers="relaxed")
    else:
        p.update(lean=.12, twist=-.15, side=-.05,
                 head=(.13, -.12, .09),
                 rh=(.355, .933 + .034*flinch, .11),
                 lh=(-.389, .679 + .020*flinch, .209),
                 rf=(.156, .177, -.257),
                 lf=(-.157, .324, .259),
                 rkpole=(.39, .06, 1.), lkpole=(-.71, 0., 1.),
                 rpalm=(0., -.17, .99))
    return p


def _ear(q, head, r, scale, side, shake, droop):
    # The base is seated inside the temple. The rim folds forward around a
    # small, recessed cup, while the tapered outer half bends with the pose.
    outline = V((
        (.087, .035, -.011), (.114, .047, .005), (.145, .054, .001),
        (.174, .061, -.011), (.198, .068, -.032), (.192, .054, -.035),
        (.175, .029, -.023), (.146, .005, -.011), (.119, -.022, .005),
        (.092, -.026, .007),
    ))
    cup = V((.126, .015, -.006))
    rim = .70 * outline + .30 * cup + V((0., 0., .012))
    bowl = .31 * outline + .69 * cup
    back = V((.126, .013, -.035))

    def world(local):
        x, y, z = local
        bend = max(0., (x - .095) / .103)
        return head + r @ (V((side * x, y + bend**1.25 * (.015*shake - .093*droop),
                              z + .014*droop*bend)) * scale)

    outer = [world(p) for p in outline]
    lip = [world(p) for p in rim]
    inset = [world(p) for p in bowl]
    inside = world(back)
    fold = world(cup - V((0., 0., .010)))
    rim_colors = ((96, 153, 75), (102, 157, 77), (104, 157, 78),
                  (101, 154, 75), (96, 150, 72), (91, 143, 70),
                  (88, 139, 69), (88, 142, 71), (92, 147, 73), (92, 148, 73))
    for i, color in enumerate(rim_colors):
        j = (i + 1) % len(outer)
        q.append(hd.face((outer[i], outer[j], lip[j], lip[i]), color, inside, closed=False))
        pocket = hd.mix(color, (129, 107, 77), .31 + .04*(i % 3))
        q.append(hd.face((lip[i], lip[j], inset[j], inset[i]), pocket, inside, closed=False))
        q.append(hd.face((inset[i], inset[j], fold), hd.shade(pocket, .84), closed=False))
        q.append(hd.face((outer[j], outer[i], inside), hd.shade(color, .86), closed=False))
    return .63 * lip[2] + .37 * lip[3]


def _nose(q, head, r, k, expression, twitch):
    # Sample the shared face surface, so the bridge starts at the brow and
    # the wings meet the cheeks in the same skin and at the same depth.
    profile = (
        (.025, .011, .000), (.016, .012, .004), (.006, .014, .010),
        (-.004, .017, .017), (-.014, .021, .024), (-.021, .022, .026),
        (-.025, .021, .023), (-.031, .017, .016), (-.040, .011, .000),
    )
    columns = V((-1., -.76, -.52, -.28, 0., .28, .52, .76, 1.))
    rows = []
    for i, (height, half_width, depth) in enumerate(profile):
        curve = np.maximum(0., 1. - columns**2)
        # A tiny side-to-side twitch at the tip. The bridge and perimeter hold.
        weight = depth / .026
        x = columns * half_width + .004 * twitch * curve * weight
        y = height + .002 * twitch * curve * weight
        recess = .0030 * np.exp(-((np.abs(columns)-.53) / .22)**2) if i == 6 else 0.
        lift = depth * curve**.68 - .0017*(1. - curve) - recess
        rows.append(facerig.on(np.column_stack((x,y)), lift, expression))

    mesh = facerig.Mesh(head, r * k)
    for i, (a, b) in enumerate(zip(rows, rows[1:])):
        for j in range(len(columns) - 1):
            inner = 2 <= j <= 5
            color = hd.shade(SKIN, 1.035 if inner and 1 <= i <= 4 else 1.)
            if i == 5 and j in (1, 6):
                color = (76, 108, 59)
            if i >= 6 and inner:
                color = hd.shade(SKIN, .90)
            mesh.tri(a[j], a[j+1], b[j+1], color)
            mesh.tri(a[j], b[j+1], b[j], color)
    q.extend(mesh.Q)
    # Contact stays on the upper tip while the nose twitches.
    return mesh.W(rows[4][4])


def _gaze(r, at, target):
    if target is None:
        return V((0., 0.))
    local = r.T @ (V(target) - at)
    return np.clip(local[:2] / max(.055, abs(local[2])*.67), -1., 1.)


def grik(p, *, tremble=None, sweat=None, squint=None, eyes_track=None,
         nose_twitch=None, strain=None, cheeks_puff=None, sneeze=None):
    """Draw Grik. Controls are 0..1, eyes_track is a world point or a callable of the solved pose.

    sweat_drop is the travel of a released drop and panic is the widened stare.
    sneeze is the progress of one sneeze, with 0 as rest and 1 as recovery.
    """
    t = p.get("t", 0.)
    controls = dict(tremble=tremble, sweat=sweat, squint=squint,
                    nose_twitch=nose_twitch, strain=strain, cheeks_puff=cheeks_puff, sneeze=sneeze)
    levels = {key: _clamp(p.get(key, 0.) if value is None else value) for key, value in controls.items()}
    target = p.get("eyes_track") if eyes_track is None else eyes_track
    panic = _clamp(p.get("panic", 0.))
    chest = levels["cheeks_puff"]
    effort = levels["strain"]
    burst = math.sin(math.pi * levels["sneeze"])**4
    lids = levels["squint"]
    # The independent eyes below handle close convergence on the nose.
    e = face.expr(browR=.23 + .51*panic - .4*effort, browL=.38 + .5*panic - .4*effort,
                  innerR=.63*effort, innerL=.73*effort, furrow=.56*effort,
                  eye_size=1.36, eyesR=0., eyesL=0., squintR=1., squintL=1.,
                  cheekR=.86*chest, cheekL=.86*chest,
                  smR=-.22-.26*effort, smL=-.23-.25*effort,
                  press=chest*.8, wide=.8*effort, teeth=effort*(1.-chest*.66),
                  open=.08+.26*effort*(1.-chest)+.66*burst, jaw=.83*burst)
    rig = {"rfingers": "grip", "lfingers": "relaxed", **p, "face": e}
    wobble = levels["tremble"]
    a = math.sin(TAU*6.4*t)*wobble
    b = math.sin(TAU*8.1*t+1.8)*wobble
    rig["side"] = p.get("side",0.)+.018*b
    rig["lean"] = p.get("lean",0.)+.010*a
    for key,delta in (("rh",(.022*a,.030*b,.016*b)), ("lh",(.023*b,.027*a,-.014*a)),
                      ("rf",(.016*b,.014*b,-.013*a)), ("lf",(.015*a,.031*a,.016*b))):
        if rig.get(key) is not None and rig.get(key+"_w") is None:
            rig[key] = V(rig[key])+V(delta)
    if burst:
        heading = p.get("head",0.)
        hy, hp, ht = ((heading,p.get("nod",0.),p.get("tilt",0.))
                      if np.isscalar(heading) else heading)
        rig["head"] = (hy, hp - .34*burst, ht)
    q = hd.human(GRIK, rig)
    p.update({key: value for key, value in rig.items() if key.startswith("_")})
    origin, r = p["_head"], p["_RH"]
    x, y, z = r.T
    shake = math.sin(TAU*7.7*t) * levels["tremble"]
    ear_scale = p["_hk"] / (GRIK["h"] / 1.78 * 1.91)
    p["_ear_r"] = _ear(q, origin, r, ear_scale, 1, shake, .12*levels["tremble"])
    p["_ear_l"] = _ear(q, origin, r, ear_scale, -1, -shake, _clamp(p.get("ear_droop", 0.)))
    nose_motion = levels["nose_twitch"] * math.sin(TAU * 4.6 * t)
    p["_nose"] = _nose(q, origin, r, p["_hk"], e, nose_motion)
    for i,(x0,y0,z0) in enumerate(((-.041,.097,.032),(-.021,.112,.029),(.005,.120,.022),(.026,.111,.008))):
        root = origin+r@V((x0,y0,z0))
        tip = root+r@V((.019+i*.004,.058-.006*i,-.041))
        q += hd.limb(root,tip,.026,.002,(47+i*4,59+i*4,36+i*3),n=5,m=1)
    target = target(p) if callable(target) else target
    for sign in (-1., 1.):
        eye_r = r @ hd.Ry(sign*.28)
        center = origin + r @ V((sign*.044, .024, .106))
        h = max(.0014, .021*(1. + .24*panic - .83*lids - .90*burst))
        q += hd.ellip(center-eye_r[:,2]*.002, eye_r, (.027, h+.0026, .009), 10, 5, (58, 82, 42))
        q += hd.ellip(center, eye_r, (.024, h, .011), 10, 5,
                      (244, 230, 181), colfn=lambda i, j, loc: (227, 213, 163) if i >= 4 else (244, 230, 181))
        gaze = _gaze(r, center, target)
        pupil = center + .011*z + .011*gaze[0]*x + .43*h*gaze[1]*y
        q += hd.ellip(pupil, eye_r, (.0105, min(.012, h*.82), .005), 10, 5, (83, 55, 34))
        q += hd.ellip(pupil + z*.003, eye_r, (.005, min(.007, h*.55), .0025), 8, 4, (30, 26, 25))
        if h > .005:
            q += hd.ellip(pupil + z*.005 + y*.003 + x*.003, eye_r,
                          (.0029, .0029, .0017), 6, 3, (255, 253, 224))
        if chest > .01:
            cheek = origin + r @ V((sign*.056, -.045, .067 + .011*chest))
            q += hd.ellip(cheek, eye_r, (.026+.010*chest, .019+.013*chest, .014+.013*chest),
                          9, 5, (106, 162, 76))
    p["_sweat"] = origin + r @ V((.069, .073, .085))
    if levels["sweat"] > .001:
        drop = _clamp(p.get("sweat_drop", 0.))
        place = p["_sweat"] + V((.024*drop, -.51*drop*drop, .045*drop))
        size = .46 + .54*levels["sweat"]
        q += hd.ellip(place, r, V((.011, .026, .011))*size, 8, 5, (144, 216, 242))
        q += hd.ellip(place + (.010*size)*z + (.006*size)*y, r,
                      V((.005, .011, .004))*size, 6, 4, (219, 248, 251))
    axis = hd.nz(p["_rdir"]*.10 - p["_rpalm"]*.24 + r @ V((.69, .83, -.22)))
    p["_club_axis"] = axis
    p["_club_tip"] = p["_rgrip"] + axis*CLUB_TIP
    return [f for f in q if f is not None]


def grik_club(grip, axis):
    """Knotted wooden cudgel with a wrapped grip and worn brass bands."""
    c = V(grip)
    axis = hd.nz(V(axis))
    r = bones.axis_frame(axis)
    wood = (145, 96, 58)
    q = hd.limb(c-axis*.128, c+axis*.165, .028, .035, (79, 53, 46), n=8, m=1)
    q += hd.limb(c+axis*.14, c+axis*.65, .041, .093, wood, n=8, m=3,
                 colfn=lambda i, j: hd.shade(wood, .84+.07*(j%4)))
    q += hd.limb(c+axis*.65, c+axis*CLUB_TIP, .093, .063, (159, 111, 72), n=8, m=1)
    for at in (-.098, -.066, -.034, -.002, .030, .062, .094, .126):
        q += hd.limb(c+at*axis, c+(at+.011)*axis, .035, .035, (169, 117, 77), n=8, m=1)
    for at, width in ((.36, .068), (.60, .094)):
        q += hd.limb(c+axis*at, c+axis*(at+.033), width, width,
                     (163, 134, 75), n=8, m=1)
    q += hd.ellip(c + .49*axis + r[:, 1]*.079, r, (.022, .014, .032), 7, 4, (90, 58, 44))
    return q


SKELETON_POSE = dict(lean=.10, crouch=.066, head_yaw=.11, head_pitch=-.025)


def skeleton_anchors(base=(0., 0., 0.), yaw=0.):
    """World points for tracking the skull, scratch socket and DELETED stamp."""
    rig = bones.archer_rig(base,yaw,**SKELETON_POSE)
    head, frame = rig["head"], rig["head_frame"]
    return {"head": head, "nose_socket": head+frame@V((.015,-.035,.125)),
            "deleted": head+V((0.,.19,0.))}


def skeleton(base=(0., 0., 0.), yaw=0., *, scratch=0., delete=0.):
    """Paused warrior, with one right index finger tracing the nose socket.

    scratch is one gesture's progress through rest, contact, rub and return.
    delete is a monotone dissolve from 0 (intact) to 1 (invisible).
    """
    gone = _clamp(delete)
    if gone >= 1.:
        return []
    amount = _clamp(scratch)
    approach = fx.sm(fx.seg(amount, .0, .30)) * (1. - fx.sm(fx.seg(amount, .75, 1.)))
    r = hd.Ry(yaw)
    b = V(base)
    pose = dict(**SKELETON_POSE,
                left_hand=b+r@V((-.38, 1.16, .33)))
    neutral = bones.archer_rig(base, yaw, **pose)
    head = neutral["head"]
    hr = neutral["head_frame"]
    socket = head + hr @ V((.015, -.035, .125))
    rub = math.sin(TAU*3.0*fx.seg(amount, .30, .75))*.021
    tip = socket + hr @ V((.007, rub, .022))
    wrist_contact = tip + hr @ V((.099, -.047, .076))
    wrist_ready = b + r @ V((.43, 1.47, .29))
    right = wrist_ready*(1.-approach) + wrist_contact*approach
    right += hr[:, 2] * (.14 * math.sin(math.pi*approach))
    rig = bones.archer_rig(base, yaw, right_hand=right, **pose)
    hide = ("quiver", "hand_r")
    q = list(chain.from_iterable(bones.archer_parts(rig, removed=hide).values()))
    wrist = rig["r"]["wrist"]
    default_axis = hd.nz(wrist-rig["r"]["elbow"])
    contact_axis = hd.nz(tip-wrist)
    fingers = hd.nz(default_axis*(1.-approach)+contact_axis*approach)
    fr = bones.axis_frame(fingers, hr[:, 1])
    palm = wrist + fingers*.035
    q += hd.bx(palm, fr, (.033, .021, .037), bones.OLD_BONE)
    end = palm + fingers*.061
    q += bones.bone_segment(palm, end, .012)
    for i in (-1, 1):
        root = palm + i*.022*fr[:, 0]
        q += bones.bone_segment(root, root+fingers*.039, .010)
    arm = rig["l"]
    up = hd.nz(arm["wrist"]-arm["elbow"])
    out = r @ V((-.23, .02, 1.))
    normal = hd.nz(out-up*(out@up))
    shield_frame = np.column_stack((hd.nz(np.cross(up, normal)), up, normal))
    center = arm["elbow"]*.35+arm["wrist"]*.65+normal*.119
    q += bones.shield(center, shield_frame, damage=.46)
    if gone == 0.:
        return [f for f in q if f is not None]
    return fx.dissolve(q, gone*1.36, 0., axis=(.18, -.98, 0.), glow=(159, 231, 243),
                       drift=(.18, 1.32, .06), voxel=.033, max_vox=215, seed=19)


def fly_position(p, t, *, path=None, land=0., perch="nose"):
    """World flight center. path is a head-local offset or a phase in radians."""
    head, r = p["_head"], p["_RH"]
    if path is None or np.isscalar(path):
        a = TAU*.94*t if path is None else float(path)
        path = (.265*math.sin(a), .055+.108*math.sin(2*a+.4), .245+.055*math.cos(a+.3))
    orbit = head + r @ V(path)
    if perch not in ("nose", "ear_r", "ear_l"):
        raise ValueError(f"Unknown fly perch {perch!r}")
    above = p["_"+perch] + r[:, 1]*.031 + r[:, 2]*.007
    u = fx.sm(_clamp(land))
    return orbit*(1.-u)+above*u


def fly(center, t, *, yaw=.20, land=0.):
    """Dark .08 m body, big amber eyes and bright wing flashes at phone size."""
    c = V(center)
    rest = _clamp(land)
    buzz = math.sin(TAU*8.5*t)  # Preview cadence keeps wing direction visible at 24 fps.
    r = hd.Ry(yaw) @ hd.Rz(.23*buzz*(1.-rest))
    q = hd.ellip(c-r[:, 2]*.012, r, (.018, .017, .030), 9, 5, (41, 35, 46))
    q += hd.ellip(c+r[:, 2]*.024, r, (.025, .020, .016), 9, 5, (61, 48, 52))
    for side in (-1., 1.):
        eye = c + r @ V((side*.016, .004, .034))
        q += hd.ellip(eye, r, (.010, .011, .009), 8, 4, (246, 150, 55))
        q += hd.ellip(eye + r[:, 2]*.007, r, (.004, .005, .004), 6, 3, (69, 36, 37))
        wr = r @ hd.Rz(side*(.32 + (.60-.31*rest)*buzz))
        root = c + r @ V((side*.010, .011, -.009))
        p0 = root + wr @ V((side*.034, .002, .019))
        p1 = root + wr @ V((side*.067, .004, .004))
        p2 = root + wr @ V((side*.056, .003, -.018))
        g = hd.face((root, p0, p1, p2), (255, 223, 114), emit=True)
        if g is not None:
            g["nobias"] = True
            q.append(g)
        q += hd.limb(root, p1, .0019, .0014, (255, 246, 182), n=4, m=1)
        if rest > .05:
            for shift in (-.019, 0., .016):
                root = c + r @ V((side*.011, -.010, shift))
                foot = root + r @ V((side*.015, -.026, .005))
                q += hd.limb(root, foot, .0017, .0012, (44, 35, 39), n=4, m=1)
    return q


def slime(base, t, *, tremble=0.):
    """One airborne, squeezed green blob. base is the bottom of its silhouette."""
    b = V(base)
    jit = _clamp(tremble)*math.sin(TAU*5.9*t)
    center = b + V((.014*jit, .25, 0.))
    q = hd.ellip(center, I, (.337+.019*jit, .25-.019*jit, .255), 14, 8, (107, 163, 112),
                 colfn=lambda i, j, c: hd.shade((107,163,112), 1.12-.052*i+.017*(j%3)))
    for side in (-1, 1):
        eye = center + V((side*.09, .032, .230))
        q += hd.ellip(eye, I, (.045, .053, .024), 9, 5, (229, 227, 175))
        q += hd.ellip(eye + V((.010, 0., .022)), I, (.017, .023, .008), 8, 4, (40, 56, 54))
    q += hd.ellip(center + V((0., -.067, .247)), I, (.040, .015, .013), 8, 4, (49, 77, 61))
    return q


def bat(center, t, *, yaw=0., tremble=0.):
    """A held upsweep with independent trembling finger bones and membranes."""
    c = V(center)
    r = hd.Ry(yaw)
    jit = _clamp(tremble)*math.sin(TAU*6.1*t+.6)
    q = hd.ellip(c, r, (.115, .135, .080), 10, 6, (82, 66, 94))
    for side in (-1., 1.):
        w = r @ hd.Rz(side*(.30+.095*jit))
        root = c + r @ V((side*.08, .02, 0.))
        points = [root + w @ V((side*x, y, z)) for x,y,z in
                  ((.29,.15,.03), (.57,.044,-.047), (.40,-.094,.010), (.26,-.183,.016))]
        last = c+r@V((side*.07,-.11,.012))
        for i,(a,b) in enumerate(zip(points,points[1:]+[last])):
            q.append(hd.face((root,a,b), ((139, 102, 151), (112, 83, 129))[i%2]))
            q += hd.limb(root,a,.009,.004,(79, 61, 101),n=5,m=1)
        ear = c + r @ V((side*.072,.123,.010))
        q += hd.limb(ear, ear+r@V((side*.034,.107,-.01)), .037,.003,(106, 79, 119),n=5,m=1)
        q += hd.ellip(c+r@V((side*.041,.038,.076)),r,(.022,.021,.012),8,4,(252, 188, 84))
    return [f for f in q if f is not None]


def background_goblin(p, t, *, tremble=0., eyes_track=None, color=(97, 130, 81)):
    """Darkened camp goblin sharing the Grik ears/face, without his prop."""
    q = grik(dict(p, t=t, mode="background", head_scale=1.77,
                  tremble=tremble, sweat=0., eyes_track=eyes_track, strain=.29, panic=.23))
    for f in q:
        f["col"] = hd.mix(f["col"], color, .30)
    return q


def knight_pose(base=(0., 0., 0.), yaw=0., *, blink=0., eyes_track=None, yawn=0.):
    """Frozen sword-up hero pose. Only the performance face moves."""
    return dict(base=base, yaw=yaw, lean=.11, twist=.14, head=(-.34, .18, -.04),
                rh=(.245, 1.85, .14), lh=(-.31, 1.23, .32),
                rf=(.21,.077,-.29), lf=(-.24,.075,.26),
                rpole=(.56,-.43,-.86), lpole=(-1.,-.25,-.54), cape_sway=.12,
                rfingers="grip", lfingers="grip", blink=blink, eyes_track=eyes_track, yawn=yawn)


def knight(p, *, blink=None, eyes_track=None, yawn=None):
    """Series hero plus sword and forearm-mounted shield. Rig dict receives anchors."""
    shut = _clamp(p.get("blink", 0.) if blink is None else blink)
    mouth = _clamp(p.get("yawn", 0.) if yawn is None else yawn)
    target = p.get("eyes_track") if eyes_track is None else eyes_track
    heading = p.get("head",0.)
    r = hd.Ry(p.get("yaw",0.)+(heading if np.isscalar(heading) else heading[0]))
    eye = V(p.get("base",(0.,0.,0.))) + V((0.,1.66,0.))
    look = tuple(_gaze(r, eye, target))
    open_ = (1.-shut)*(1.-.69*mouth)
    p["face"] = face.expr(eyesR=open_, eyesL=open_, look=look, eye_size=1.13,
                          browL=.28*mouth, browR=.24*mouth, open=.87*mouth,
                          round=.79*mouth, jaw=.63*mouth)
    p.setdefault("rfingers","grip")
    p.setdefault("lfingers","grip")
    q = quest_egg_assets.knight(p)
    axis = hd.nz(hd.Ry(p.get("yaw", 0.))@V((.21,.96,-.14)))
    p["_sword_axis"] = axis
    p["_sword_grip"] = p["_rgrip"]
    q += bossshop_assets.knight_sword(p, axis)
    q += bossshop_assets.knight_shield(p, facing=hd.Ry(p.get("yaw",0.))@V((-.29, .12, 1.)))
    return [f for f in q if f is not None]


def anchors(p):
    """Named world-space HUD, contact and prop points after solving Grik."""
    result = {"head": p["_head"], "grip_bar": p["_head"]+V((0.,.24,0.))}
    for key in ("nose", "ear_r", "ear_l", "sweat", "club_tip", "club_axis", "rgrip", "lgrip",
                "sword_grip", "sword_axis"):
        if "_"+key in p:
            result[key] = p["_"+key]
    return result


if __name__ == "__main__":
    from examples.pausefreeze_environment import main
    main()

