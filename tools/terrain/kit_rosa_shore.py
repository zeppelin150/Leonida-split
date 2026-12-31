"""Houses on posts, and the fishmongers' and pearl divers' trades along the shore of Isla Rosa.

The stilt houses are boards, tin and whatever came ashore. Their posts go well down, so that the same
house stands on dry ground, on mud or over the shallows. +Y is the front.
"""
import math
import random

from kit_letters import write
from kit_owned import wall

BOARD = [(.26, .37, .39), (.46, .28, .18), (.27, .33, .23), (.47, .38, .21), (.33, .27, .24), (.21, .29, .40), (.45, .26, .27), (.35, .33, .29)]
TIN = [(.35, .36, .36), (.32, .17, .11), (.29, .29, .27), (.22, .30, .34), (.36, .21, .12)]
POST, PLANK, OLD = (.22, .17, .12), (.36, .29, .21), (.29, .25, .20)
CLOTH = [(.74, .72, .68), (.60, .20, .18), (.20, .34, .56), (.80, .62, .22), (.30, .50, .40), (.70, .46, .54)]
SHELL, NACRE, NET, FISH = (.74, .68, .60), (.80, .72, .74), (.12, .30, .32), (.52, .56, .58)
CEMENT, TILE, ICE = (.38, .365, .33), (.56, .66, .68), (.78, .84, .86)


# ---- stilt houses ----

def posts(b, x0, y0, x1, y1, top, across, deep, low=-3.0, thick=.11):
    for i in range(across):
        for j in range(deep):
            x, y = x0 + (x1 - x0) * i / (across - 1), y0 + (y1 - y0) * j / (deep - 1)
            b.box(POST, x - thick, y - thick, low, x + thick, y + thick, top)
    for y in (y0, y1):          # a brace along each end
        b.face(POST, (x0, y, top - .1), (x0, y, top - .3), (x1, y, top - 1.5), (x1, y, top - 1.3))


def patches(b, dice, x0, y0, x1, y1, z0, z1, count):
    """Odd sheets nailed over the walls."""
    for k in range(count):
        paint = dice.choice(TIN + BOARD)
        wide, tall = dice.uniform(.7, 1.6), dice.uniform(.6, 1.5)
        low = dice.uniform(z0, max(z0 + .05, z1 - tall))
        if k % 3 == 0:
            x = dice.uniform(x0, x1 - wide)
            b.box(paint, x, y0 - .05, low, x + wide, y0, low + tall)
        else:
            y, side = dice.uniform(y0, y1 - wide), k % 3 == 1
            b.box(paint, x0 - .05 if side else x1, y, low, x0 if side else x1 + .05, y + wide, low + tall)


def tin_roof(b, dice, x0, y0, x1, y1, low, high, over=.35):
    """One slope of tin in strips, some of them newer than others, held down with tyres."""
    count = max(3, round((x1 - x0 + over * 2) / 1.1))
    step = (x1 - x0 + over * 2) / count
    for k in range(count):
        u0, u1, lift = x0 - over + step * k, x0 - over + step * (k + 1) + .05, .03 * (k % 2)
        paint = TIN[dice.choice((0, 0, 2, 1, 3, 4))]
        for z in (0, .05):
            b.face(paint, (u0, y0 - over, high + lift + z), (u1, y0 - over, high + lift + z), (u1, y1 + over, low + lift + z), (u0, y1 + over, low + lift + z))
    b.box(POST, x0 - over, y1 + over - .08, low - .1, x1 + over, y1 + over, low)
    for _ in range(2):
        x, t = dice.uniform(x0 + .4, x1 - .4), dice.uniform(.2, .8)
        y, z = y0 + (y1 - y0) * t, high + (low - high) * t
        b.tube("rubber", x, y, z + .02, z + .2, .32, sides=8)


def treads(b, x, y, top, wide=.95):
    """Steps you can walk up, out from the porch."""
    count = max(2, math.ceil(top / .23))
    for k in range(count + 2):          # a couple more than needed, for ground that falls away
        z = top - (k + 1) * top / count
        b.box(PLANK, x - wide / 2, y + k * .2, z - .06, x + wide / 2, y + (k + 1) * .2 + .05, z)
    for s in (-wide / 2, wide / 2 - .06):
        b.face(POST, (x + s, y, top - .05), (x + s, y, top - .3), (x + s, y + count * .2, -.35), (x + s, y + count * .2, -.1))


def rail(b, x0, x1, y, z, skip=None):
    """Two poles and a few uprights, open where the steps are."""
    for u0, u1 in ([(x0, x1)] if skip is None else [(x0, skip - .55), (skip + .55, x1)]):
        if u1 - u0 > .3:
            for low in (.45, .9):
                b.box(POST, u0, y - .03, z + low - .04, u1, y + .03, z + low)
            for k in range(max(2, round((u1 - u0) / 1.2)) + 1):
                u = u0 + (u1 - u0) * k / max(2, round((u1 - u0) / 1.2))
                b.box(POST, u - .035, y - .035, z, u + .035, y + .035, z + .92)


def openings(b, x0, x1, y, z, paint, n):
    """The front wall: a doorway hung with cloth, and a window under a propped board."""
    door = x0 + (x1 - x0) * (.28 if n % 2 else .72)
    side = x0 + (x1 - x0) * (.70 if n % 2 else .30)
    b.box((.07, .06, .055), door - .45, y, z, door + .45, y + .03, z + 2.0)
    b.box(CLOTH[n % len(CLOTH)], door - .45, y + .03, z + .5, door + .05, y + .06, z + 1.98)
    b.box((.07, .06, .055), side - .55, y, z + .85, side + .55, y + .03, z + 1.75)
    b.face(BOARD[(n + 3) % len(BOARD)], (side - .6, y + .05, z + 1.8), (side + .6, y + .05, z + 1.8), (side + .6, y + .6, z + 1.45), (side - .6, y + .6, z + 1.45))
    return door


def palafito(b, w, d, h, n):
    """A small house on posts."""
    dice = random.Random(n * 17 + 5)
    floor, front = 1.7 + n % 3 * .25, d / 2 - 1.6
    x0, x1, eave = -w / 2 + .12, w / 2 - .12, floor + 2.25
    posts(b, x0 + .1, -d / 2 + .2, x1 - .1, d / 2 - .14, floor - .1, 3, 3)
    b.box(PLANK, -w / 2, -d / 2, floor - .14, w / 2, d / 2, floor)
    b.box(BOARD[n % len(BOARD)], x0, -d / 2 + .1, floor, x1, front, eave)
    patches(b, dice, x0, -d / 2 + .1, x1, front, floor, eave, 6)
    door = openings(b, x0, x1, front, floor, BOARD[n % len(BOARD)], n)
    tin_roof(b, dice, x0, -d / 2 + .1, x1, d / 2 - .2, eave + .1, min(h - .3, eave + .95))
    for x in (x0 + .05, x1 - .05):
        b.box(POST, x - .05, d / 2 - .2, floor, x + .05, d / 2 - .1, eave + .1)
    step = x1 - .7 if door > 0 else x0 + .7
    rail(b, x0, x1, d / 2 - .1, floor, step)
    treads(b, step, d / 2, floor)
    for y in (-d / 4, d / 8):
        for x, s in ((x0, -1), (x1, 1)):
            b.pane(("x", x, s), y, floor + .9, .7, .8)
    under(b, dice, x0, x1, d, floor, n)


def under(b, dice, x0, x1, d, floor, n):
    """What lives under a house: a barrel, floats, firewood, the wash."""
    b.tube((.08, .20, .42) if n % 2 else "rust", x0 + .9, -d / 2 + .9, floor, floor + 1.0, .3, sides=9)
    for k in range(4):
        x = x0 + .5 + k * (x1 - x0 - 1.2) / 4
        b.box(CLOTH[(n + k) % len(CLOTH)], x, d / 2 - 1.0, floor - 1.05 + k % 2 * .2, x + .7, d / 2 - .97, floor - .2)
    for k in range(3):
        b.tube(((.80, .30, .06), (.76, .74, .66), (.12, .34, .46))[(n + k) % 3], x1 + .06, -d / 4 + k * .5, floor + 1.2 + k % 2 * .3, floor + 1.5 + k % 2 * .3, .12, sides=6)


def palafito_row(b, w, d, h, n):
    """Three rooms on one deck, three families, one flight of steps."""
    dice = random.Random(n * 23 + 11)
    floor, front, step = 2.0, d / 2 - 1.5, w / 3
    posts(b, -w / 2 + .2, -d / 2 + .2, w / 2 - .2, d / 2 - .14, floor - .1, 6, 3)
    b.box(PLANK, -w / 2, -d / 2, floor - .14, w / 2, d / 2, floor)
    for k in range(3):
        x0, x1, back = -w / 2 + .1 + step * k, -w / 2 + step * (k + 1) - .1, -d / 2 + .1 + (k + n) % 3 * .4
        eave = floor + 2.15 + (k * 2 + n) % 3 * .2
        b.box(BOARD[(n + k * 3) % len(BOARD)], x0, back, floor, x1, front, eave)
        patches(b, dice, x0, back, x1, front, floor, eave, 4)
        openings(b, x0, x1, front, floor, BOARD[0], n + k)
        tin_roof(b, dice, x0, back, x1, d / 2 - .3, eave + .05, eave + .75, .22)
    rail(b, -w / 2 + .1, w / 2 - .1, d / 2 - .1, floor, 0)
    treads(b, 0, d / 2, floor)
    under(b, dice, -w / 2 + .2, w / 2 - .2, d, floor, n)


# ---- fishmongers ----

def fishmonger(b, w, d, h, n):
    """The stall is open to the street and the family lives over it."""
    front, up = d / 2 - 2.2, 3.1
    paint, dado = BOARD[(n * 3 + 1) % len(BOARD)], TILE if n % 2 else (.30, .44, .52)
    wall(b, paint, -w / 2, w / 2, front - .2, front, -1, up, ((-w / 2 + .5, w / 2 - 1.7, .95, 2.7), (w / 2 - 1.3, w / 2 - .4, 0, 2.3)))
    b.box(paint, -w / 2, -d / 2, -1, w / 2, front - 2.4, up)
    for x in (-w / 2, w / 2 - .2):
        b.box(paint, x, front - 2.4, -1, x + .2, front - .2, up)
    b.box(CEMENT, -w / 2 - .08, -d / 2 - .08, up, w / 2 + .08, d / 2 - .6, up + .2)
    b.box(paint, -w / 2, -d / 2, up + .2, w / 2, front - .4, h - 1.0)
    b.box(dado, -w / 2 + .5, front, 0, w / 2 - 1.7, front + .9, .82)
    b.box(ICE, -w / 2 + .5, front + .04, .82, w / 2 - 1.7, front + .86, .92)
    for k in range(9):
        x = -w / 2 + .8 + k * (w - 3.1) / 9
        b.box(FISH if (k + n) % 3 else (.66, .30, .24), x, front + .1 + k % 2 * .3, .92, x + .2, front + .5 + k % 2 * .3, 1.0)
    b.face(CLOTH[(n + 2) % len(CLOTH)], (-w / 2 + .1, front, 2.9), (w / 2 - .1, front, 2.9), (w / 2 - .1, d / 2 - .1, 2.35), (-w / 2 + .1, d / 2 - .1, 2.35))
    for x in (-w / 2 + .2, w / 2 - .2):
        b.box("metal", x - .03, d / 2 - .2, -.4, x + .03, d / 2 - .14, 2.38)
    write(b, (.82, .80, .72), ("PESCADO", "MARISCOS", "LANGOSTA")[n % 3], .36, lambda u, v: (.5 - u, front + .02, 2.98 + v))
    b.railing(-w / 2 + .05, d / 2 - .7, w / 2 - .05, d / 2 - .7, up + .2)
    b.pane(("y", front - .4, 1), -w / 4, up + .2, .9, 2.0, glass="door")
    b.pane(("y", front - .4, 1), w / 5, up + 1.1, 1.3, 1.1, "shutter")
    b.windows(("y", -d / 2, -1), -w / 2, w / 2, 2, up + 1.1, 1, 1.1)
    for s in (1, -1):
        b.windows(("x", s * w / 2, s), -d / 2 + .4, front - 1, 2, up + 1.1, .9, 1.1)
    b.box(CEMENT, -w / 2 - .12, -d / 2 - .12, h - 1.0, w / 2 + .12, front - .28, h - .78)
    b.tube((.05, .055, .06), w / 4, -d / 4, h - .78, h + .5, .62, sides=10)


def fish_hall(b, w, d, h, n):
    """The auction hall: a folded concrete roof on posts, tiled slabs, drains, and nobody asking where it was caught."""
    b.box(CEMENT, -w / 2, -d / 2, -1, w / 2, d / 2, .16)
    folded_roof(b, w, d, h, 8)
    for i in range(4):
        for j in (-1, 1):
            slab_of_fish(b, -w / 2 + 4.4 + i * (w - 8.8) / 3, j * d / 4.6, i)
    b.box((.30, .44, .52), -4.6, d / 2 - .2, h - 2.9, 4.6, d / 2 - .06, h - 1.95)
    write(b, (.86, .84, .76), "LONJA", .72, lambda u, v: (-u, d / 2 - .045, h - 2.42 + v))


def slab_of_fish(b, x, y, i):
    b.box(TILE, x - 2.2, y - .8, .16, x + 2.2, y + .8, .98)
    b.box(ICE, x - 2.1, y - .7, .98, x + 2.1, y + .7, 1.06)
    for k in range(7):
        b.box(FISH if (k + i) % 4 else (.66, .30, .24), x - 1.9 + k * .56, y - .5 + k % 2 * .4, 1.06, x - 1.55 + k * .56, y + k % 2 * .4, 1.16)


def folded_roof(b, w, d, h, count):
    """Posts down both sides and a concrete roof folded like paper."""
    for k in range(count + 1):
        x = -w / 2 + .4 + (w - .8) * k / count
        for y in (-d / 2 + .5, d / 2 - .5):
            b.box((.60, .57, .52), x - .2, y - .2, .16, x + .2, y + .2, h - 1.9)
    for k in range(count):
        x0 = -w / 2 + .4 + (w - .8) * k / count
        x1, mid = x0 + (w - .8) / count, x0 + (w - .8) / count / 2
        for a, c, za, zc in ((x0, mid, h - 1.9, h - .4), (mid, x1, h - .4, h - 1.9)):
            for lift in (0, .16):
                b.face(CEMENT, (a, -d / 2 - .9, za + lift), (c, -d / 2 - .9, zc + lift), (c, d / 2 + .9, zc + lift), (a, d / 2 + .9, za + lift))
        for y in (-d / 2 - .9, d / 2 + .9):
            b.face((.30, .44, .52), (x0, y, h - 1.9), (x1, y, h - 1.9), (mid, y, h - .4))


def smokehouse(b, w, d, h, n):
    """Block walls black at the top, a louvred ridge and racks of kingfish inside."""
    b.box("block", -w / 2, -d / 2, -1, w / 2, d / 2, h - 2.2)
    for y, s in ((d / 2, 1), (-d / 2, -1)):
        b.face((.13, .12, .11), (s * w / 2, y + s * .01, h - 3.2), (-s * w / 2, y + s * .01, h - 3.2), (-s * w / 2, y + s * .01, h - 2.2), (s * w / 2, y + s * .01, h - 2.2))
    b.gable(TIN[1], (.20, .18, .16), -w / 2, -d / 2, w / 2, d / 2, h - 2.2, h - .7)
    b.box((.09, .08, .075), -w / 4, -.45, h - 1.1, w / 4, .45, h - .5)
    b.gable(TIN[n % len(TIN)], (.2, .18, .16), -w / 4, -.45, w / 4, .45, h - .5, h - .1, over=.2)
    b.box((.05, .045, .04), -.7, d / 2, 0, .7, d / 2 + .04, 2.0)
    b.box(PLANK, .75, d / 2 + .02, 0, .85, d / 2 + 1.3, 2.0)
    for k in range(5):
        b.box(POST, -w / 2 - .7, -d / 2 + .4 + k * .3, 0, -w / 2 - .1, -d / 2 + .65 + k * .3, .3 + k % 2 * .3)


def drying_rack(b, w, d, h, n):
    """Split fish on lines, high enough to keep the cats honest."""
    for x in (-w / 2 + .1, 0, w / 2 - .1):
        for y in (-d / 2 + .1, d / 2 - .1):
            b.box(POST, x - .05, y - .05, -.6, x + .05, y + .05, h)
    for j in range(4):
        y = -d / 2 + .1 + (d - .2) * j / 3
        b.box("metal", -w / 2, y - .012, h - .2, w / 2, y + .012, h - .18)
        for k in range(int(w / .5)):
            if (k * 3 + j + n) % 7:
                x = -w / 2 + .25 + k * .5
                b.face((.62, .54, .42) if (k + j) % 3 else (.54, .40, .32), (x, y, h - .2), (x + .24, y, h - .2), (x + .17, y, h - .75), (x + .07, y, h - .75))


def net_frame(b, w, d, h, n):
    """A net hung up to be mended."""
    for x in (-w / 2 + .1, w / 2 - .1):
        b.box(POST, x - .06, -.06, -.6, x + .06, .06, h)
    b.box(POST, -w / 2, -.05, h - .1, w / 2, .05, h)
    for k in range(12):
        x = -w / 2 + .15 + k * (w - .3) / 12
        b.face(NET, (x, .03, h - .1), (x + .05, .03, h - .1), (x + (w - .3) / 12, .25, .1), (x + (w - .3) / 12 - .05, .25, .1))
        b.face(NET, (x + (w - .3) / 12, .03, h - .1), (x + (w - .3) / 12 - .05, .03, h - .1), (x, .25, .1), (x + .05, .25, .1))
    b.box(NET, -w / 2 + .3, .1, 0, w / 2 - .3, d / 2, .22)
    for k in range(6):
        b.tube(((.80, .30, .06), (.76, .74, .66))[k % 2], -w / 2 + .5 + k * (w - 1) / 6, d / 2 - .2, .2, .42, .13, sides=6)


# ---- pearl divers ----

def pearl_house(b, w, d, h, n):
    """A stilt house with the work underneath: opening tables, baskets, and shell pressed into the front."""
    dice = random.Random(n * 13 + 2)
    floor, front = 2.5, d / 2 - 1.7
    posts(b, -w / 2 + .2, -d / 2 + .2, w / 2 - .2, d / 2 - .14, floor - .1, 4, 3, thick=.13)
    b.box(PLANK, -w / 2, -d / 2, floor - .16, w / 2, d / 2, floor)
    paint = ((.72, .68, .62), (.60, .68, .70), (.72, .60, .56), (.62, .66, .56))[n % 4]
    b.box(paint, -w / 2 + .1, -d / 2 + .1, floor, w / 2 - .1, front, h - 1.4)
    for k in range(int((w - .4) / .34)):          # shells in a band across the front
        for low in (.12, .44):
            x = -w / 2 + .3 + k * .34
            b.face(NACRE if (k + n) % 3 else SHELL, (x + .24, front + .02, floor + low), (x, front + .02, floor + low), (x + .04, front + .03, floor + low + .22), (x + .20, front + .03, floor + low + .22))
    b.gable(TIN[(n * 2) % len(TIN)], paint, -w / 2 + .1, -d / 2 + .1, w / 2 - .1, front, h - 1.4, h, over=.5)
    b.lean(TIN[(n + 3) % len(TIN)], -w / 2, w / 2, front, d / 2 + .2, h - 1.5, h - 2.05)
    b.pane(("y", front, 1), w / 5, floor, .9, 2.0, glass="door")
    b.pane(("y", front, 1), -w / 5, floor + .95, 1.3, 1.0, "shutter")
    for s in (1, -1):
        b.windows(("x", s * (w / 2 - .1), s), -d / 2 + .4, front, 2, floor + .95, .9, 1.0, "shutter")
    rail(b, -w / 2 + .1, w / 2 - .1, d / 2 - .1, floor, -w / 2 + .8)
    treads(b, -w / 2 + .8, d / 2, floor)
    opening_tables(b, dice, w, d, n)


def opening_tables(b, dice, w, d, n):
    for x in (-w / 4 + .3, w / 4):
        b.box(PLANK, x - 1.1, -.6, .78, x + 1.1, .5, .86)
        for u in (x - 1.0, x + .95):
            b.box(POST, u, -.5, -.6, u + .07, -.43, .78)
            b.box(POST, u, .35, -.6, u + .07, .42, .78)
        for k in range(8):
            y = dice.uniform(-.5, .3)
            b.box(SHELL if k % 3 else NACRE, x - .95 + k * .24, y, .86, x - .79 + k * .24, y + .15, .92)
    for k in range(4):
        b.tube((.42, .33, .20), -w / 2 + .9 + k * .75, -d / 2 + .9, -.1, .42, .26, .32, 8)
        b.tube(SHELL, -w / 2 + .9 + k * .75, -d / 2 + .9, .42, .55, .28, .1, 8)


def pearl_office(b, w, d, h, n):
    """Where pearls are weighed, sorted and paid for: the only painted building on the west shore."""
    b.box(CEMENT, -w / 2 - .1, -d / 2 - .1, -1, w / 2 + .1, d / 2, .35)
    b.box((.74, .70, .72), -w / 2, -d / 2, .35, w / 2, d / 2 - 1.8, h - .9)
    b.box(NACRE, -w / 2 - .1, -d / 2 - .1, h - .9, w / 2 + .1, d / 2 - 1.7, h - .55, "flatroof")
    b.lean(TIN[3], -w / 2, w / 2, d / 2 - 1.8, d / 2, h - 1.6, h - 2.0)
    for k in range(4):
        x = -w / 2 + .2 + (w - .4) * k / 3
        b.box((.74, .70, .72), x - .12, d / 2 - .3, .35, x + .12, d / 2 - .06, h - 2.0)
    b.pane(("y", d / 2 - 1.8, 1), 0, .35, 1.2, 2.2, glass="door")
    for x in (-w / 3.2, w / 3.2):
        b.pane(("y", d / 2 - 1.8, 1), x, 1.2, 1.5, 1.2, (.30, .36, .46))
    b.windows(("y", -d / 2, -1), -w / 2, w / 2, 4, 1.3, 1, 1.1)
    write(b, (.22, .26, .36), "PERLAS", .52, lambda u, v: (-u, d / 2 - 1.79, h - 1.22 + v))
    b.tube(NACRE, w / 2 - 1.2, d / 2 - .9, .35, .75, .24, .3, 10)


def shell_heap(b, w, d, h, n):
    """Forty years of opened oysters."""
    ring = 11
    for (r0, z0), (r1, z1), paint in (((1.0, -.3), (.72, h * .5), SHELL), ((.72, h * .5), (.34, h * .85), NACRE), ((.34, h * .85), (0, h), SHELL)):
        for k in range(ring):
            a, c = math.tau * k / ring, math.tau * (k + 1) / ring
            bump = [1 + .14 * math.sin(k * 5 + n * 2 + j) for j in (0, 5)]
            corners = [(math.cos(t) * w / 2 * r * m, math.sin(t) * d / 2 * r * m, z) for t, r, z, m in ((a, r0, z0, bump[0]), (c, r0, z0, bump[1]), (c, r1, z1, bump[1]), (a, r1, z1, bump[0]))]
            b.face(paint if (k + n) % 3 else (.60, .54, .50), *(corners if r1 else corners[:3]))


def oyster_lines(b, w, d, h, n):
    """Rows of stakes and floats with the baskets hanging under them. Sea level is at zero."""
    rows = 5
    for i in range(rows):
        x = -w / 2 + .5 + (w - 1) * i / (rows - 1)
        for k in range(int(d / 4) + 1):
            y = -d / 2 + k * 4.0
            b.box(POST, x - .05, y - .05, -4.0, x + .05, y + .05, .45 + (i + k) % 3 * .14)
        b.box((.10, .09, .08), x - .015, -d / 2, .06, x + .015, d / 2, .09)
        for k in range(int(d / 2)):
            y = -d / 2 + 1 + k * 2.0
            b.tube((.08, .09, .10) if (k + i) % 5 else (.80, .30, .06), x, y, -.12, .16, .17, sides=7)
            b.box((.16, .18, .16), x - .26, y - .3, -1.3, x + .26, y + .3, -.5)


def pearl_raft(b, w, d, h, n):
    """The divers' raft: a deck on drums, a tin roof, baskets, and the air pump nobody trusts."""
    for x in (-w / 2 + .7, 0, w / 2 - .7):
        for k in range(3):
            y = -d / 2 + 1 + k * (d - 2) / 2
            b.tube((.08, .20, .42), x, y, -.45, .22, .42, sides=9)
    b.box(PLANK, -w / 2, -d / 2, .22, w / 2, d / 2, .36)
    for x in (-w / 2 + .3, w / 2 - .3):
        for y in (-d / 2 + .3, d / 2 - 2.0):
            b.box(POST, x - .06, y - .06, .36, x + .06, y + .06, h - .4)
    tin_roof(b, random.Random(n + 4), -w / 2 + .3, -d / 2 + .3, w / 2 - .3, d / 2 - 2.0, h - .5, h - .1)
    b.box((.62, .20, .10), -w / 2 + .6, -d / 2 + .7, .36, -w / 2 + 1.5, -d / 2 + 1.3, 1.0)
    for k in range(5):
        b.tube((.42, .33, .20), w / 2 - .8 - k * .7, -d / 2 + .8, .36, .84, .24, .3, 8)
        b.tube(SHELL, w / 2 - .8 - k * .7, -d / 2 + .8, .84, .95, .26, .1, 8)
    b.box("wood", -1.0, d / 2 - 1.4, .36, 1.0, d / 2 - 1.0, .8)


def skiff(b, w, d, h, n):
    """A plank boat with a fish-shaped name nobody can read any more. Sits as well on sand as on water."""
    paint = BOARD[(n * 3 + 1) % len(BOARD)]
    ribs = [(-d / 2, .62, .30), (-d / 4, .95, .12), (d / 8, 1.0, .10), (d / 3, .74, .20), (d / 2, .06, .55)]
    for (y0, k0, z0), (y1, k1, z1) in zip(ribs, ribs[1:]):
        rise = [.62 + .34 * max(0, y / d * 2) ** 2 for y in (y0, y1)]
        for s in (1, -1):
            a, c = s * w / 2 * k0, s * w / 2 * k1
            b.face(paint, (a, y0, rise[0]), (c, y1, rise[1]), (c * .62, y1, z1), (a * .62, y0, z0))
            b.face(PLANK, (a * .92, y0, rise[0]), (a * .58, y0, z0 + .06), (c * .58, y1, z1 + .06), (c * .92, y1, rise[1]))
            b.face(CLOTH[n % len(CLOTH)], (a * 1.03, y0, rise[0] + .03), (c * 1.03, y1, rise[1] + .03), (c * .90, y1, rise[1] + .03), (a * .90, y0, rise[0] + .03))
        b.face(PLANK, (-w / 2 * k0 * .6, y0, z0 + .06), (w / 2 * k0 * .6, y0, z0 + .06), (w / 2 * k1 * .6, y1, z1 + .06), (-w / 2 * k1 * .6, y1, z1 + .06))
    b.box(paint, -w / 2 * .62, -d / 2 - .04, .28, w / 2 * .62, -d / 2 + .04, .64)
    for y in (-d * .28, d * .06):
        b.box(PLANK, -w / 2 * .9, y - .14, .46, w / 2 * .9, y + .14, .51)
    if n % 2:
        b.box((.10, .10, .11), -.16, -d / 2 - .34, .5, .16, -d / 2 - .04, 1.02)
    else:
        b.tube((.42, .33, .20), 0, -d * .12, .2, .5, .26, .3, 8)


def salt_heap(b, w, d, h, n):
    """Salt raked up to dry, with the rake still standing in it."""
    ring, paints = 12, ((.80, .79, .78), (.74, .72, .72), (.82, .76, .76))
    for (r0, z0), (r1, z1) in (((1.0, -.2), (.62, h * .52)), ((.62, h * .52), (.2, h * .9)), ((.2, h * .9), (0, h))):
        for k in range(ring):
            a, c = math.tau * k / ring, math.tau * (k + 1) / ring
            corners = [(math.cos(t) * w / 2 * r, math.sin(t) * d / 2 * r, z) for t, r, z in ((a, r0, z0), (c, r0, z0), (c, r1, z1), (a, r1, z1))]
            b.face(paints[(k + n) % 3], *(corners if r1 else corners[:3]))
    b.box(POST, w * .2, d * .2, .4, w * .2 + .05, d * .2 + .05, 2.4)
