"""What has gathered on the two lighthouses: a privy over the sea, iron cisterns, a lobsterman's camp; slats to be seen by day, an osprey on its heap of sticks, a plank
on ropes from which somebody has begun to scrape the paint."""
import functools
import math

import numpy as np

from parts import cloth, furniture_light, household, marine_more, site
from parts.bodies import bead, draw, limb, mix, outside, put, soft
from shop.colour import tint as light
from shop.mesh import Model
from shop.solids import beam, box, lathe, rod, tube

from .reef_lights_birds import fouled
from .reef_lights_iron import DECK, rusting


def privy(m, edge):
    """Two boards wide, a moon in the door, and nothing under it but fifty feet of air."""
    x0, x1, half, high = edge - .62, edge + .62, .6, 2.25
    for s in (-1, 1):
        beam(m, "steel", (edge - 1.4, s * .5, DECK - .1), (x1, s * .5, DECK - .1), .09, .16, bevel=0, tint="#8a4331")
        beam(m, "steel", (edge - .08, s * .5, DECK - 1.25), (x1 - .1, s * .5, DECK - .15), .07, .07, bevel=0, tint="#8a4331")
    box(m, "dock", (x0, -half, DECK + .004), (x1, half, DECK + .06), bevel=.01, tint="#8d8678")
    tone = ("#8fa39b", "#9aaca3", "#87998f")
    for a, b, door in (((x0, half), (x0, -half), True), ((x0, -half), (x1, -half), False), ((x1, -half), (x1, half), False), ((x1, half), (x0, half), False)):
        long = math.dist(a, b)
        with m.along(a, b, DECK + .06):
            n = round(long / .2)
            for k in range(n):
                if not door or k in (0, n - 1):
                    box(m, "paint", (k * long / n + .003, -.02, 0), ((k + 1) * long / n - .003, .01, high - m.rnd(0, .03)), bevel=.003, tint=m.pick(tone), vary=.08)
            if door:
                moon(m, long / 2, long - .44, high - .35)
                box(m, "paint", (.2, -.02, high - .35), (long - .2, .01, high), bevel=.003, tint=tone[1])
    for s in (-1, 1):
        box(m, "seam", (x0 - .15, min(0, s * .78), DECK + high + .1), (x1 + .12, max(0, s * .78), DECK + high + .13), bevel=.004, tint="#8a4b38")
    fouled(m, [(edge, .2, .25)], DECK + high + .131, (.2, .5), 5)


def moon(m, x, w, h):
    """A door of boards with a moon sawn in it."""
    for k in range(4):
        u = x - w / 2 + k * w / 4
        box(m, "paint", (u + .003, -.045, .03), (u + w / 4 - .003, -.015, h - .03), bevel=.003, tint="#c8b46a", vary=.07)
    for z in (.3, h - .4):
        box(m, "paint", (x - w / 2, -.065, z), (x + w / 2, -.046, z + .11), bevel=.004, tint="#b39f59")
    t = np.linspace(-1.25, 1.25, 9)
    big, small = np.stack([.1 * np.cos(t + math.pi), .1 * np.sin(t + math.pi)], -1), np.stack([.045 + .085 * np.cos(t * 1.15 + math.pi), .085 * np.sin(t * 1.15 + math.pi)], -1)
    m.quads("dark", [[(x + .04 + big[k][0], -.0475, h - .78 + big[k][1]), (x + .04 + small[k][0], -.0475, h - .78 + small[k][1]), (x + .04 + small[k + 1][0], -.0475, h - .78 + small[k + 1][1]),
                      (x + .04 + big[k + 1][0], -.0475, h - .78 + big[k + 1][1])][::-1] for k in range(8)], tint="#1d1d1b")
    rod(m, "iron", (x + w / 2 - .09, -.07, 1.0), (x + w / 2 - .09, -.07, 1.16), .01, 5, tint="charcoal")


def tanks(m, tint):
    """Two cisterns of riveted iron that caught the rain from the roof."""
    for x, y, paint in ((-5.0, -1.1, tint), (-5.0, 1.15, "#8d8a80")):
        with m.at(x, y, DECK), rusting(m, .55, size=.5, seed=7):
            for s in (-1, 1):
                box(m, "dock", (-.6, s * .35 - .08, .002), (.6, s * .35 + .08, .16), bevel=.01, tint="#8d8678")
            lathe(m, "steel", [(.62, .16), (.62, .66), (.636, .68), (.636, .76), (.62, .78), (.62, 1.72), (.645, 1.74), (.645, 1.82), (.3, 1.93), (.14, 1.95), (.14, 2.02), (0, 2.02)], seg=18, limit=40, tint=paint)
            rod(m, "iron", (.6, .1, .3), (.78, .1, .3), .025, 6, tint="#6d6a5f")
    tube(m, "steel", [(-5.0, -1.1, DECK + 2.0), (-5.0, -1.1, DECK + 2.35), (-4.5, -1.1, DECK + 2.7), (-4.3, -1.1, DECK + 2.85)], .045, 7, tint="#8d8a80")


def poacher(m):
    """Traps, floats, a hammock between two legs, a grill out of a drum: the man who lives here does not want to be asked about his licence."""
    marine_more.traps(m, 2.6, 4.75, DECK, 2, 2, 2, turn=-24)
    for k in range(5):
        marine_more.trap_float(m, 3.55 + .17 * k, 4.15 - .1 * k, DECK, lie=True, tint=m.pick(("#d9a23a", "#c8553d")), band="white")
    marine_more.coil(m, 4.4, 3.55, DECK, .28, 4, 2, .018)
    a = math.radians(-22.5)
    p, q = (5.35 * math.cos(a), 5.35 * math.sin(a) - .05, 1.75), (5.35 * math.cos(3 * a), 5.35 * math.sin(3 * a), 1.7)
    with m.at(0, 0, DECK):
        furniture_light.hammock(m, p, q, .75, 1.2, "#2f7f8a", "#e4d8b4")
    household.crate(m, 3.55, -3.45, DECK)
    household.coolbox(m, 2.3, -4.9, DECK, turn=12)
    cloth.washing(m, (-2.35, -5.1, DECK + 2.3), (-4.95, -2.1, DECK + 2.25), .14, ("shirt", "trousers", "towel", "shirt", "shorts"), order=True)


# the square one -----------------------------------------------------------------------------------------------

def daymark(m, plan, z0, z1, tint, pitch=.42):
    """Slats across four sides of the tower, which make it look solid from far off. Some have blown away, one hangs by a nail."""
    zs = np.arange(z0, z1, pitch)
    gone, hanging = {(0, 5), (0, 6), (1, 14), (2, 3), (2, 11), (2, 12), (3, 8), (3, 17)}, {(0, 13): 9, (2, 16): -12, (1, 4): 7}
    for side in range(4):
        with m.at(turn=90 * side):
            for k, z in enumerate(zs):
                if (side, k) in gone:
                    continue
                half = plan.far(z) + .06
                with m.at(0, -half - .1, z, lean=hanging.get((side, k), 0), tip=4):
                    box(m, "paint", (-half, -.015, -.12), (half, .015, .12), bevel=0, cut=1.1, tint=tint, vary=.09)
            for x in (-.45, .45):
                a, b = plan.far(z0), plan.far(z1)
                beam(m, "steel", (x * a, -a - .05, z0 - .2), (x * b, -b - .05, z1), .07, .05, (0, 1, 0), 0, 2.5, tint="#dedad0")


def nest(m, x, y):
    """A platform on the corner of the deck, a cartload of sticks, and the lady of the house."""
    z = DECK + 2.1
    post = [(x - .1, y - .1, DECK), (x - .1, y - .1, z)]
    beam(m, "dock", *post, .14, .14, (0, 1, 0), tint="#8d8678")
    for a, b in ((-.55, 0), (.55, 0), (0, -.55), (0, .55)):
        beam(m, "dock", (x - .1, y - .1, z - .65), (x - .1 + a, y - .1 + b, z - .02), .07, .07, bevel=0, tint="#7f786a")
    box(m, "dock", (x - .75, y - .75, z), (x + .55, y + .55, z + .05), bevel=.01, tint="#948c7c")
    for k in range(170):
        a, lay, up = m.rnd(0, 6.3), m.rnd(.15, .68), m.rnd() ** .8
        r, way = lay * (.75 + .3 * up), a + m.rnd(1.1, 2.0)
        mid, half = np.array([x - .1 + r * math.cos(a), y - .1 + r * math.sin(a), z + .07 + .5 * up]), m.rnd(.22, .55)
        d = np.array([math.cos(way), math.sin(way), m.rnd(-.25, .25)]) * half
        rod(m, "bare", mid - d, mid + d, m.rnd(.009, .019), 3, taper=.5, tint=m.pick(("#d8ccb2", "#b9ab90", "#e4dac4", "#a39477")))
    lathe(m, "bare", [(.4, .0), (.5, .2), (.46, .4), (.3, .36), (0, .33)], x - .1, y - .1, z + .05, 10, limit=80, tint="#b5a88c")
    m.place(_osprey(), [(x - .1, y - .05, z + .45, -35, 1.)], shift=False)
    tube(m, "rope", [(x - .6, y - .3, z + .3), (x - .8, y - .45, z), (x - .78, y - .5, z - .7)], .008, 4, tint="#3f8f6a")
    fouled(m, [(x - .6, y - .6, .9)], DECK + .004, (.3, 1.), 8)


@functools.lru_cache(None)
def _osprey(count=420):
    kit = Model("osprey", 1)
    limbs = dict(body=limb([(0, -.16, .12), (0, -.06, .2), (0, .03, .3), (0, .05, .37)], (.04, .085, .085, .05), (.04, .08, .085, .05)),
                 head=limb([(0, .05, .4), (0, .09, .455), (0, .125, .455)], (.045, .046, .026), (.045, .045, .03), n=3), tail=limb([(0, -.15, .12), (0, -.3, .04)], (.04, .045), (.016, .01), n=3))
    for s, side in ((-1, "left"), (1, "right")):
        limbs[side + " wing"] = limb([(s * .075, .03, .34), (s * .1, -.05, .25), (s * .07, -.18, .13), (s * .02, -.33, .05)], (.018, .026, .02, .007), (.03, .08, .055, .012))

    def coat(p, n, lot):
        c = mix(np.broadcast_to(light("#e9e4d6"), p.shape), light("#3d2f24"), soft(-p[:, 1] + .35 * np.abs(p[:, 0]), .0, .04) * (p[:, 2] < .42))
        return mix(c, light("#33271e"), soft(lot["head"][1], .4, .6) * soft(.012 - np.abs(p[:, 2] - .452), .0, .004) * (p[:, 1] < .12))
    far = outside(limbs, .012)
    put(kit, "fur", draw(limbs, coat, count, .012, .009))
    tube(kit, "plastic", [(0, .14, .455), (0, .17, .447), (0, .176, .425)], np.array([.016, .011, .003]), 5, tint="#232325")
    for s in (-1, 1):
        bead(kit, far, (s * .06, .11, .462), (-s, 0, 0), .008, .008, ("#0c0a08", "#e0b020"))
    return kit


def scaffold(m, plan):
    """A plank on four ropes beside the stair tube, two tins of paint, and the patch of fresh red lead that somebody got done before the money ran out."""
    z, y = 16.9, 1.45
    site.paint_tins(m, [(.4, y, z + .046), (.62, y + .03, z + .046)])
    box(m, "freshply", (-1.5, y - .17, z), (1.5, y + .17, z + .045), bevel=.004)
    for s in (-1, 1):
        beam(m, "bare", (s * 1.25, y - .25, z - .03), (s * 1.25, y + .25, z - .03), .06, .05, bevel=0)
        for e in (-1, 1):
            rod(m, "rope", (s * 1.25, y + e * .2, z - .02), (s * 1.25, y + e * .012, z + .9), .012, 4, end="none")
        rod(m, "rope", (s * 1.25, y, z + .88), (s * .9, 1.0, 20.55), .014, 4, end="none")
    rod(m, "iron", (1.1, y, z + .05), (1.1, y, z + .3), .012, 4)
    for k, (a, b) in enumerate(((15.3, 18.9), (15.4, 18.3), (15.2, 17.6))):
        t = (k - 1) * .36
        n = 5
        for j in range(n):
            u, v = t - .18 + .36 * j / n, t - .18 + .36 * (j + 1) / n
            top = b + .15 * math.sin(j * 2.3 + k)
            q = [(r * math.sin(w), r * math.cos(w), h) for w, h, r in ((u, a, 1.025), (u, top, 1.032 - .0065 * (top - 15)), (v, top, 1.032 - .0065 * (top - 15)), (v, a, 1.025))]
            m.quads("steel", [q], tint="#b5522f")
