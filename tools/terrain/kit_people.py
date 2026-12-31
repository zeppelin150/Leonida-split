"""Simple people, facing +Y: standing, sitting or lying down.

The walk is done in the engine by swinging the legs (below .86 m) and the arms (beyond .2 m
from the middle), so standing figures must keep to those limits.
"""
SKIN = [(.72, .48, .34), (.42, .25, .16), (.56, .36, .24), (.80, .58, .44), (.24, .14, .09), (.64, .42, .28)]
HAIR = [(.05, .04, .03), (.18, .10, .05), (.45, .30, .12), (.10, .07, .05), (.40, .38, .36), (.30, .08, .03)]
SHIRTS = {"tourist": [(.80, .15, .20), (.10, .45, .60), (.90, .60, .10), (.85, .85, .80), (.20, .55, .30), (.75, .30, .55)], "local": [(.30, .35, .42), (.80, .78, .70), (.15, .25, .45), (.55, .20, .15), (.35, .45, .30), (.70, .55, .35)],
          "worker": [(.85, .40, .05), (.25, .30, .35), (.70, .75, .10), (.35, .28, .20), (.20, .25, .40), (.60, .60, .58)], "beach": [(.85, .20, .35), (.10, .55, .65), (.95, .75, .10), (.05, .05, .06), (.60, .15, .60), (.20, .60, .35)],
          "soldier": [(.07, .08, .07)] * 6, "coastguard": [(.05, .09, .22), (.80, .25, .05)] * 3, "police": [(.05, .07, .16)] * 6, "crew": [(.80, .85, .10), (.90, .45, .05)] * 3,
          "robber": [(.05, .05, .06), (.12, .12, .14), (.06, .07, .10)] * 2, "gangster": [(.08, .08, .09), (.78, .78, .76), (.30, .04, .05), (.10, .14, .10), (.55, .10, .10), (.16, .16, .20)],
          "hoodie": [(.13, .13, .15), (.20, .10, .28), (.08, .18, .16)] * 2, "passenger": [(.30, .35, .42), (.80, .78, .70), (.15, .25, .45), (.55, .20, .15), (.35, .45, .30), (.75, .30, .55)],
          "medic": [(.88, .88, .86), (.10, .16, .32)] * 3, "chemist": [(.86, .87, .84)] * 6, "suit": [(.045, .045, .055), (.07, .075, .10), (.12, .11, .10)] * 2,
          "guest": [(.86, .84, .78), (.62, .05, .12), (.05, .05, .06), (.78, .60, .22), (.80, .78, .72), (.06, .30, .36)]}
LEGS = {"tourist": [(.70, .62, .48), (.80, .78, .72), (.20, .25, .38), (.62, .55, .40), (.25, .30, .30), (.85, .82, .75)], "local": [(.12, .16, .28), (.10, .10, .11), (.45, .38, .28), (.15, .20, .32), (.30, .30, .30), (.12, .14, .22)],
        "worker": [(.12, .16, .28), (.25, .20, .14), (.10, .10, .11), (.32, .30, .24), (.14, .18, .30), (.20, .20, .20)], "beach": None, "soldier": [(.09, .10, .08)] * 6, "coastguard": [(.05, .08, .18)] * 6, "police": [(.05, .06, .12)] * 6, "crew": [(.12, .14, .22)] * 6,
        "robber": [(.06, .06, .07)] * 6, "gangster": [(.12, .16, .28), (.10, .10, .11), (.45, .38, .28), (.14, .14, .15), (.10, .12, .20), (.35, .30, .22)], "hoodie": [(.10, .10, .11), (.12, .15, .26)] * 3,
        "passenger": [(.12, .16, .28), (.45, .38, .28), (.15, .20, .32), (.20, .20, .22), (.62, .55, .40), (.25, .30, .30)], "medic": [(.08, .10, .20)] * 6, "chemist": [(.20, .22, .26)] * 6, "suit": [(.045, .045, .055), (.07, .075, .10), (.12, .11, .10)] * 2,
        "guest": [(.06, .06, .07), (.62, .05, .12), (.05, .05, .06), (.78, .60, .22), (.62, .55, .42), (.06, .30, .36)]}
SHORT = {"tourist", "beach"}
LONG = {"soldier", "police", "coastguard", "robber", "hoodie", "medic", "chemist", "suit"}          # sleeves to the wrist
HATS = {"robber": None, "gangster": None, "hoodie": None, "passenger": None, "medic": None, "chemist": None, "suit": None, "guest": None, "soldier": (.06, .07, .06), "coastguard": (.05, .08, .20), "police": (.04, .05, .10), "worker": (.80, .60, .05), "crew": None}


def colours(role, look):
    legs = LEGS[role]
    skin = SKIN[look]
    return dict(skin=skin, hair=HAIR[look], shirt=SHIRTS[role][look], legs=legs[look] if legs else SHIRTS[role][look], hat=HATS.get(role) or (.85, .82, .70), shoe=(.06, .06, .07) if role != "beach" else skin)


def head(b, x, y, z, role, look):
    b.box("skin", x - .085, y - .1, z, x + .085, y + .1, z + .24)
    b.box("hair", x - .095, y - .115, z + .1, x + .095, y + .04, z + .27)
    if role in HATS and HATS[role] or role == "tourist" and look % 2:
        b.box("hat", x - .11, y - .12, z + .2, x + .11, y + .12, z + .31)
        b.box("hat", x - .1, y + .1, z + .2, x + .1, y + .22, z + .225)


def mask(b, look):
    b.box("shoe", -.09, -.105, 1.52, .09, .115, 1.80)
    b.box("skin", -.07, .11, 1.67, .07, .12, 1.72)


def hood(b, look):
    b.box("shirt", -.115, -.13, 1.5, .115, .07, 1.83)
    b.box("shirt", -.115, -.13, 1.72, .115, .12, 1.83)
    b.box("shirt", -.16, -.16, 1.36, .16, -.1, 1.52)


def bandana(b, look):
    if look % 2 == 0:
        b.box((.55, .05, .06) if look else (.06, .12, .40), -.1, -.12, 1.68, .1, .115, 1.76)


def life_vest(b, look):
    for s in (1, -1):
        x0, x1 = sorted((s * .03, s * .205))
        b.box((.90, .34, .04), x0, .09, 1.0, x1, .17, 1.46)
    b.box((.90, .34, .04), -.205, -.16, 1.1, .205, -.1, 1.5)


def shirt_and_tie(b, look, tie=(.30, .03, .05)):
    b.box("hull", -.06, .1, 1.18, .06, .112, 1.47)
    b.box(tie, -.02, .112, 1.2, .02, .118, 1.44)


def evening_wear(b, look):
    """A dinner jacket for half of them and a long dress for the other half."""
    if look % 2 == 0:
        shirt_and_tie(b, look, (.05, .05, .06))
        return
    b.box("shirt", -.21, -.13, .62, .21, .13, 1.0)
    b.box("skin", -.2, -.107, 1.30, .2, .107, 1.465)


def face_mask(b, look):
    b.box("hull", -.075, .1, 1.53, .075, .125, 1.63)


# what marks out some of the people
DRESS = {"robber": mask, "hoodie": hood, "gangster": bandana, "passenger": life_vest, "suit": shirt_and_tie, "guest": evening_wear, "chemist": face_mask}


def dress(b, role, look):
    if role in DRESS:
        DRESS[role](b, look)


def arm(b, side, top, role):
    x0, x1 = sorted((side * .215, side * .305))
    cut = top - .26
    b.box("shirt", x0, -.055, cut, x1, .055, top)
    b.box("shirt" if role in LONG else "skin", x0 + .01, -.045, top - .62, x1 - .01, .045, cut)


def stand(b, role, look):
    for s in (1, -1):
        x0, x1 = sorted((s * .02, s * .165))
        knee = .46 if role in SHORT else .1
        b.box("legs", x0, -.075, knee, x1, .075, .86)
        if knee > .1:
            b.box("skin", x0 + .015, -.06, .08, x1 - .015, .06, knee)
        b.box("shoe", x0, -.08, 0, x1, .17, .09)
        arm(b, s, 1.42, role)
    b.box("skin" if role == "beach" and look % 2 else "shirt", -.2, -.105, .86, .2, .105, 1.46)
    b.box("skin", -.05, -.05, 1.46, .05, .05, 1.54)
    head(b, 0, .01, 1.52, role, look)
    dress(b, role, look)
    if role == "soldier":
        b.box("legs", -.21, -.15, 1.0, .21, .15, 1.4)
        b.box("shoe", -.12, .16, 1.08, .34, .2, 1.16)


def sit(b, role, look):
    seat = .46
    for s in (1, -1):
        x0, x1 = sorted((s * .02, s * .16))
        b.box("legs", x0, -.08, seat, x1, .42, seat + .15)
        b.box("skin" if role in SHORT else "legs", x0 + .01, .3, .06, x1 - .01, .42, seat)
        b.box("shoe", x0, .3, 0, x1, .54, .08)
        x0, x1 = sorted((s * .2, s * .285))
        b.box("shirt", x0, -.06, seat + .42, x1, .06, seat + .68)
        b.box("skin", x0, -.04, seat + .3, x1, .3, seat + .4)
    b.box("shirt", -.2, -.11, seat + .02, .2, .1, seat + .7)
    b.box("skin", -.05, -.05, seat + .7, .05, .05, seat + .78)
    head(b, 0, .01, seat + .76, role, look)


def lie(b, role, look):
    for s in (1, -1):
        x0, x1 = sorted((s * .02, s * .15))
        b.box("skin", x0, -.95, 0, x1, -.05, .13)
        x0, x1 = sorted((s * .21, s * .29))
        b.box("skin", x0, -.1, .02, x1, .5, .11)
    b.box("shirt", -.18, -.12, .01, .18, .06, .17)
    b.box("shirt" if look % 2 else "skin", -.2, .06, .02, .2, .56, .19)
    b.box("skin", -.085, .6, .08, .085, .84, .27)
    b.box("hair", -.095, .72, .06, .095, .87, .2)


POSES = {"stand": stand, "sit": sit, "lie": lie}
