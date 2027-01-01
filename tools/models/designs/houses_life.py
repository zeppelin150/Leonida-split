"""The people in the clapboard houses: what they plant, sit on, hang out to dry, ride, and bolt to the back wall."""
import math

import numpy as np

from parts import cloth, fittings, gardens, plants, plants_more, porch, props, rooftop
from shop.solids import beam, box, lathe, plate, rod, sweep, tube

from .houses_light import panelled
from .houses_shell import FLOOR

LOW_ONES = {"grass", "tuft", "straw", "weed", "dock", "arrow", "geranium", "oats", "reeds", "periwinkle"}


def plant(m, kind, x, y, size=.8, full=False, z=0., wide=1.25):
    """One plant in the ground. Most of a garden is drawn in the cheap form; full is for those beside the steps, where people pass."""
    with m.at(x, y, z, turn=m.rnd(0, 360)):
        if kind in LOW_ONES:
            gardens.tuft(m, kind, [(m.rnd(-.2, .2) * size, m.rnd(-.2, .2) * size, 0) for _ in range(3)], size, 4, .5, both=full)
        elif kind in gardens.SPIKY:
            gardens.spiky(m, kind, size * 1.3, size * .5 if kind in ("ti", "yucca") else 0, plain=not full)
        elif kind == "fern":
            gardens.fern(m, size * 1.5, plain=not full)
        elif kind in ("areca", "banana", "fanpalm", "traveller"):
            getattr(plants, kind)(m, size, plain=not full)
        elif kind in ("monstera", "heart", "striped"):
            gardens.leafy(m, kind, size, 9, size * .55, plain=not full)
        else:
            shrub(m, kind, size * wide, size, full)


def shrub(m, kind, wide, high, full=False):
    """A bush that one sees through here and there: loose canes out of one foot. full is for those one walks past; the others are two light ones in one
    another, for a single one is too thin to stand alone."""
    kind = {"white": "jasmine", "buttonwood": "silver", "ficus": "ixora"}.get(kind, kind)
    if full:
        return plants_more.shrub(m, kind, wide, high)
    plants_more.shrub(m, kind, wide, high, plain=True), plants_more.shrub(m, kind, wide * .8, high * .72, x=m.rnd(-.12, .12) * wide, y=m.rnd(-.12, .12) * wide, turn=60, plain=True)


def garden(m, spots, z=0.):
    """Several plants: (kind, x, y, size), with a fifth of True for a full one."""
    for kind, x, y, size, *full in spots:
        plant(m, kind, x, y, size, full == [True], z)


def border(m, a, b, deep=.62, edge="brick"):
    """The dug strip of a flower bed along a wall or a porch from a to b, edged with bricks on end, lumps of coral or a board."""
    wide = math.dist(a, b)
    with m.along(a, b):
        xs = np.linspace(0, wide, max(3, int(wide / .8) + 1))
        rows = [[(x, -deep * t, z + m.rnd(-.01, .01)) for x in xs] for t, z in ((1., .02), (.6, .1), (0, .07))]
        m.grid("soil", rows, uv=np.array(rows)[..., :2], tint="#9a8a74")
        if edge == "board":
            return beam(m, "dock", (-.02, -deep, .04), (wide + .02, -deep, .04), .04, .2, bevel=.004, cut=3, tint="grey")
        size, stuff = ((.2, "oldbrick") if edge == "brick" else (.3, "coral"))
        for k in range(round(wide / size)):
            x, high = (k + .5) * size, m.rnd(.07, .1) if edge == "brick" else m.rnd(.08, .15)
            beam(m, stuff, (x - size * .46, -deep, high / 2), (x + size * .46, -deep + m.rnd(-.02, .02), high / 2), .09 if edge == "brick" else m.rnd(.12, .2), high, bevel=0, hide="b",
                 tint=m.pick(("clean", "bone", "chalk")), vary=.12)


def trellis(m, x, wide=1.1, high=2.2, kind="magenta", tint="white", cover=.9, plain=False):
    """Crossed laths on a wall with something climbing up them, in the wall's own frame."""
    with m.at(x, -.05):
        porch.lattice(m, 0, .25, wide, high, tint, 0, .22, .035, frame=True)
        with m.at(0, -.03):
            plants.climber(m, wide, high, kind, cover, .12, plain=plain)


def pots(m, spots, z=FLOOR, plain=True):
    """Plants in pots: (plant, x, y) or (plant, x, y, pot, paint)."""
    for what, x, y, *how in spots:
        with m.at(x, y, z, turn=m.rnd(0, 360)):
            gardens.potted(m, what, *(how[:1] or [None]), tint=how[1] if len(how) > 1 else None, plain=plain)


def _wheel(m, hub, r, tint, first):
    """A wheel in the plane of x and z: its tyre, twelve spokes, and the mudguard from the angle first on round to the back."""
    at = lambda a, k: (hub[0] + r * k * math.cos(a), 0, hub[2] + r * k * math.sin(a))
    tube(m, "rubber", [at(a, .95) for a in np.linspace(0, 2 * math.pi + .2, 17)], .02, 4, end="none")                # it overlaps itself
    for a in np.linspace(0, math.pi, 7)[:-1]:
        rod(m, "chrome", at(a + math.pi, .93), at(a, .93), .003, 3, end="none", tint="silver")
    guard = [at(a, 1.1) for a in np.linspace(first, 2.9, 6)]
    for a, b in zip(guard, guard[1:]):
        beam(m, "gloss", a, b, .05, .006, bevel=0, tint=tint)


def bicycle(m, x=0., y=0., z=0., turn=0., tint="red", size=1., tip=0., seat="charcoal", basket=True):
    """A town bicycle along x, leaning by tip: wheels with mudguards, a low frame, wide bars. size .72 is a child's. 900 triangles."""
    r, back, front = .33, (-.5, 0, .33), (.52, 0, .33)
    bars, crank, post = (.3, 0, .98), (-.06, 0, .29), (-.19, 0, .84)
    with m.at(x, y, z, turn=turn, lean=0., tip=tip, size=size):
        _wheel(m, back, r, tint, .2), _wheel(m, front, r, tint, .9)
        head = (.33, 0, .78)
        for a, b, t in ((crank, post, .015), (crank, (.36, 0, .66), .017), (head, (-.14, 0, .6), .014), (post, back, .009), (crank, back, .011), (head, front, .012), ((.38, 0, .62), bars, .015)):
            rod(m, "gloss", a, b, t, 6, end="flat" if b is bars else "none", tint=tint)
        tube(m, "chrome", [(.16, -.27, 1.02), (.24, -.25, 1.05), (.3, -.1, 1.), (.3, .1, 1.), (.24, .25, 1.05), (.16, .27, 1.02)], .011, 5, tint="silver")
        for s in (-1, 1):
            rod(m, "rubber", (.1, s * .275, 1.01), (.18, s * .265, 1.025), .016, 6, tint=seat)
            rod(m, "chrome", crank, (crank[0] + s * .1, s * .07, crank[2] - s * .12), .008, 5, tint="silver")
            box(m, "rubber", (crank[0] + s * .1 - .04, s * .115 - .045, crank[2] - s * .12 - .01), (crank[0] + s * .1 + .04, s * .115 + .045, crank[2] - s * .12 + .012), bevel=0, tint="charcoal")
        with m.at(-.2, 0, .86):
            lathe(m, "rubber", [(0, -.02), (.08, -.015), (.095, .01), (.07, .04), (0, .05)], seg=9, limit=70, tint=seat)
        if basket:
            with m.at(.46, 0, .74):
                lathe(m, "wicker", [(.1, 0), (.15, .2), (.145, .2), (.1, .01), (0, .01)], seg=9, limit=70, tint="sand")


def washing_post(m, x, y, high=1.95):
    """A post with an arm for the washing line."""
    beam(m, "dock", (x, y, -.3), (x, y, high + .06), .09, .09, up=(0, 1, 0), bevel=.006)
    beam(m, "dock", (x, y - .42, high), (x, y + .42, high), .06, .07, bevel=.004)


def water_tank(m, x, y, high=.5, tint="#8fa59a", r=.55, h=1.15):
    """A ribbed rainwater tank in the yard on two courses of blocks, in 300 triangles."""
    with m.at(x, y, 0, turn=m.rnd(-8, 8)):
        for s in (-1, 1):
            box(m, "cinder", (s * r * .62 - .1, -r * .9, -.1), (s * r * .62 + .1, r * .9, high - .06), bevel=0, hide="b")
        box(m, "concrete", (-r, -r, high - .06), (r, r, high), bevel=.008, tint="chalk")
        ribs = [(r * (1 if k % 2 else .955), high + .05 + (h - .2) * k / 8) for k in range(9)]
        lathe(m, "plastic", [(r * .94, high), *ribs, (r * .8, high + h - .05), (r * .36, high + h), (r * .36, high + h + .05), (0, high + h + .06)], seg=14, limit=50, tint=tint)
        tube(m, "plastic", [(0, -r * .96, high + .1), (0, -r - .12, high + .1), (0, -r - .14, .1)], .02, 5, tint="chalk")


def fan(m, x, y, z, r=.62, tint="white"):
    """A porch fan on its rod, hanging from a ceiling at z: 190 triangles."""
    with m.at(x, y, z, turn=m.rnd(0, 72)):
        rod(m, "steel", (0, 0, -.28), (0, 0, 0), .014, 5, end="none", tint=tint), lathe(m, "steel", [(.02, -.05), (.07, 0)], seg=8, limit=50, tint=tint)
        lathe(m, "steel", [(0, -.43), (.1, -.4), (.115, -.33), (.02, -.26)], seg=10, limit=50, tint=tint)
        lathe(m, "lamp", [(0, -.51), (.065, -.475), (.055, -.425)], seg=9, limit=80)
        for k in range(5):
            a = math.radians(72 * k)
            c, s = math.cos(a), math.sin(a)
            beam(m, "gloss", (c * .1, s * .1, -.35), (c * r, s * r, -.34), .125, .008, up=(-s * .2, c * .2, 1), bevel=0, tint=tint)


def service(m, x, z=1.6, top=3.6, wires=True):
    """The electric box on a wall with its pipes, and the wire coming down to it from the pole, in the wall's own frame."""
    props.hang(m, "fusebox", x, z, light=True)
    for a, b in ((z + .24, top), (.05, z - .24)):
        rod(m, "steel", (x, -.05, a), (x, -.05, b), .024, 6, end="none", tint="silver")
    lathe(m, "steel", [(.028, -.02), (.055, .01), (.05, .07), (0, .1)], x, -.06, top, 8, limit=60, tint="silver")
    for k in (-1, 1) if wires else ():
        tube(m, "rubber", [(x + k * .02, -.1, top - .01), (x + k * .04, -.2, top - .12), (x + k * .04, -.3, top - .1), (x + k * .03, -.36, top + .06)], .007, 4, end="none", tint="black")


def gas(m, x, n=1, y=-.3, tint="white", tall=True, cage=False):
    """Gas bottles by a kitchen wall, in the wall's own frame."""
    with m.at(x, y):
        fittings.gas_bottles(m, n=n, tall=tall, cage=cage, tint=tint)


def rag_line(m, a, b, what=("towel", "shirt", "shorts"), sag=.07, full=1.):
    """A short line under a porch roof with what has to dry by tonight."""
    cloth.washing(m, a, b, sag, what, full)


def mended(m, x0, x1, z, rows=2, rise=.13):
    """New boards nailed over a rotten place in a wall, in the wall's own frame, one yellow still and the next one grey already. Nobody got round to painting them."""
    for k in range(rows):
        a, b, tint = x0 + m.rnd(-.25, .2), x1 + m.rnd(-.2, .3), m.pick(("#e3cfa6", "#c9b48d", "#bdb3a0", None))
        beam(m, "bare", (a, -.034, z + k * rise + rise / 2), (b, -.034, z + k * rise + rise / 2), rise - .004, .02, up=(0, -1, .09), bevel=.002, cut=2, hide="b", tint=tint, vary=.1)


def conga(m, x, y, z=FLOOR, high=.76, r=.15, tint="oxblood"):
    """A tall drum of staves with a skin, an iron rim and its tuning rods."""
    lathe(m, "gloss", [(r * .72, 0), (r * 1.02, high * .45), (r * 1.06, high * .62), (r * .9, high * .97)], x, y, z, 12, limit=50, tint=tint)
    lathe(m, "chrome", [(r * .92, high * .9), (r * 1., high * .905), (r * 1., high * .95), (r * .94, high * .955)], x, y, z, 12, limit=50, tint="silver")
    lathe(m, "canvas", [(r * .97, high * .95), (r * .94, high + .002), (r * .84, high + .008), (0, high + .008)], x, y, z, 12, limit=50, tint="bone")
    for a in np.linspace(0, 2 * math.pi, 7)[:-1]:
        c, s = math.cos(a) * r, math.sin(a) * r
        rod(m, "chrome", (x + c * 1.06, y + s * 1.06, z + high * .68), (x + c * 1.02, y + s * 1.02, z + high * .95), .005, 3, end="none", tint="silver")


def guitar(m, x, y, z=FLOOR, turn=0., tip=14., tint="#b06a2c", size=1.):
    """A guitar leaning back against something, its front to -y."""
    half = [(0, 0), (.13, .01), (.185, .07), (.185, .15), (.13, .25), (.115, .29), (.14, .37), (.135, .44), (.08, .485), (.028, .49)]
    body = np.array(half + [(-u, v) for u, v in half[:0:-1]])
    with m.at(x, y, z, turn=turn, size=size), m.at(tip=-tip):
        plate(m, "gloss", body, .09, y=-.045, limit=40, tint=tint)
        plate(m, "dark", [(.045 * math.cos(a), .33 + .045 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 11)[:-1]], .002, y=-.0475, tint="black")
        beam(m, "varnish", (0, -.05, .36), (0, -.05, .86), .05, .022, up=(0, -1, 0), bevel=0, tint="umber")
        beam(m, "varnish", (0, -.045, .86), (0, -.02, 1.03), .07, .02, up=(0, -1, 0), bevel=0, tint="umber"), box(m, "varnish", (-.06, -.053, .1), (.06, -.045, .125), bevel=0, tint="umber")


def trestle(m, x, y, z, planks=4, long=2., high=.78, turn=0.):
    """A carpenter's bench for the day: boards across two trestles."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            at = s * long * .3
            beam(m, "bare", (at, -.36, high - .05), (at, .36, high - .05), .07, .09, bevel=0)
            for d in (-1, 1):
                for e in (-1, 1):
                    beam(m, "bare", (at + e * .05, d * .27, high - .06), (at + e * .17, d * .33, 0), .035, .07, bevel=0)
        for k in range(planks):
            a, off = (k + .5) * .17 - planks * .085, m.rnd(-.1, .1)
            beam(m, "bare", (-long / 2 + off, a, high + .015), (long / 2 + off, a, high + .015), .16, .03, up=(0, 0, 1), bevel=0, cut=3, vary=.14)


def sandals(m, spots, tints):
    """Sandals kicked off at the spots (x, y, z), a pair for each of tints: 24 triangles a pair."""
    for (x, y, z), tint in zip(spots, tints):
        with m.at(x, y, z, turn=m.rnd(-40, 40), size=m.rnd(.8, 1.1)):
            for s in (-1, 1):
                with m.at(s * .075 + m.rnd(-.02, .02), m.rnd(-.05, .05), 0, turn=m.rnd(-12, 12)):
                    beam(m, "rubber", (0, -.13, .011), (0, .13, .011), .09, .022, up=(0, 0, 1), bevel=0, hide="b", tint="charcoal")
                    beam(m, "plastic", (-.045, .03, .045), (.045, .03, .045), .03, .006, up=(0, .3, 1), bevel=0, hide="b", end="none", tint=tint)


def cabinet(m, x, y, z=FLOOR, turn=0., w=1., h=1.75, tint="#d09a5c"):
    """A linen cupboard with two panelled doors over a drawer, its front to +y: 230 triangles."""
    with m.at(x, y, z, turn=turn + 180):
        box(m, "paint", (-w / 2, -.5, .08), (w / 2, 0, h), bevel=.006, hide="f", tint=tint), box(m, "paint", (-w / 2 - .04, -.55, h), (w / 2 + .04, .02, h + .05), bevel=.008, tint=tint)
        for s in (-1, 1):
            box(m, "paint", (s * (w / 2 - .04) - .04, -.48, 0), (s * (w / 2 - .04) + .04, -.4, .1), bevel=0, hide="bt", tint=tint)
            with m.at(-.005 if s > 0 else -w / 2 + .035, -.5, .42):
                panelled(m, w / 2 - .03, h - .48, tint)
            rod(m, "brass", (s * .045, -.56, 1.05), (s * .045, -.5, 1.05), .014, 6, tint="gold")
        box(m, "paint", (-w / 2 + .05, -.52, .14), (w / 2 - .05, -.5, .37), bevel=.004, hide="f", tint=tint)


def lie(m, name, x, y, z=FLOOR, turn=0., light=True, **more):
    """A scanned thing standing about."""
    props.prop(m, name, x, y, z, turn, light=light, **more)


def kennel(m, x, y, turn=0., tint=None, roof="#8a6444"):
    """A dog's house of leftover boards, its door to +y, and the bowl. 110 triangles."""
    with m.at(x, y, 0, turn=turn):
        for a, b in (((.36, .46), (-.36, .46)), ((-.36, .46), (-.36, -.46)), ((-.36, -.46), (.36, -.46)), ((.36, -.46), (.36, .46))):
            wide = math.dist(a, b)
            with m.along(a, b):
                low, top = .06, [(0, .62), (wide / 2, .92 if wide < .8 else .62), (wide, .62)]
                shape = [(0, low), (wide, low), *top[::-1]]
                m.put("paint", [(u, 0, v) for u, v in shape], [(0, k, k + 1) for k in range(1, 4)], tint=tint)
        door = [(-.17, .1)] + [(-.17 * math.cos(a), .4 + .17 * math.sin(a)) for a in np.linspace(0, math.pi, 7)] + [(.17, .1)]
        m.put("dark", [(-u, .464, v) for u, v in door], [(0, k + 1, k) for k in range(1, len(door) - 1)], tint="black")
        for s in (-1, 1):
            beam(m, "paint", (s * .23, .52, .751), (s * .23, -.52, .751), .03, .58, up=(-s * .768, 0, .64), bevel=0, tint=roof)
        lathe(m, "steel", [(.13, 0), (.1, .07), (.09, .07), (.08, .02), (0, .02)], -.35, .62, 0, 9, limit=50, tint="silver")


def hose_reel(m, x, y, z=0.):
    """A coil of garden hose left on the ground."""
    tube(m, "plastic", [(x + .22 * math.cos(a) * (1 + .03 * a), y + .22 * math.sin(a) * (1 + .03 * a), z + .02 + .006 * a) for a in np.linspace(0, 15, 34)], .011, 4, tint="green")


def wreath(m, x, z, r=.17):
    """A ring of shells and rope on a door, in the wall's frame."""
    ring = [(x + r * math.cos(a), -.05, z + r * math.sin(a)) for a in np.linspace(-.1, 2 * math.pi + .1, 13)]
    tube(m, "rope", ring, .03, 5, end="none")
    for k, (px, _, pz) in enumerate(ring[:-1:2]):
        with m.at(px, -.07, pz, tip=90):
            lathe(m, "gloss", [(.036, 0), (.03, .014), (0, .03)], seg=6, limit=90, tint=("peach", "chalk", "coral")[k % 3])


# a pilot's things ----------------------------------------------------------------------------------------------

def dinghy(m, x, y, z=.3, turn=0., long=2.7, wide=1.15, deep=.44, tint="white", bottom="navy"):
    """A rowing boat lying keel up with its bow to +x, its gunwales at z. 330 triangles."""
    t = np.linspace(0, 1, 8)
    half = wide / 2 * np.where(t < .4, .8 + .2 * np.sin(t / .4 * math.pi / 2), 1 - .97 * (np.maximum(t - .4, 0) / .6) ** 2.3)
    high = deep * (1 - .22 * (2 * t - 1) ** 2)
    shape = [(-1, 0), (-.95, .42), (-.62, .84), (0, 1), (.62, .84), (.95, .42), (1, 0)]
    with m.at(x, y, z, turn=turn):
        p = np.array([[(long * (t[k] - .5), a * half[k], b * high[k]) for k in range(8)] for a, b in shape])
        for stuff, rows, paint in (("gloss", p[:2], tint), ("gloss", p[1:6], bottom), ("gloss", p[5:], tint)):
            m.grid(stuff, rows, uv=rows[..., [0, 2]] + rows[..., [1]] * .7, tint=paint, vary=.02)
        inner = p[::-1, :7] * (.985, .95, .93)                                       # not into the bow, where there is no room for it inside the hull
        m.grid("varnish", inner, uv=inner[..., [0, 1]])
        stern = p[:, 0]
        m.quads("gloss", [[stern[6], stern[0], stern[1], stern[5]], [stern[5], stern[1], stern[2], stern[4]]], tint=tint)
        m.put("gloss", [stern[4], stern[2], stern[3]], [(0, 1, 2)], tint=tint)
        beam(m, "varnish", p[0, 7] * (.99, 0, 1) - (0, 0, .012), p[3, 7] * (.99, 0, 1), .05, .09, up=(1, 0, 0), bevel=0)
        for row in (p[0] * (1, .97, 1), p[6] * (1, .97, 1)):                         # the gunwales reach from the hull over its lining
            sweep(m, "varnish", [(-.035, -.0175), (.035, -.0175), (.035, .0175), (-.035, .0175)], row, cut=3)
        beam(m, "varnish", stern[0] + (.012, 0, 0), stern[6] + (.012, 0, 0), .05, .035, bevel=0, end="none")
        for a, b in ((0, 2), (2, 4), (4, 6), (6, 7)):
            beam(m, "gloss", p[3, a] + (0, 0, .025), p[3, b] + (0, 0, .025), .04, .05, bevel=0, tint=tint)


def telescope(m, x, y, z=FLOOR, turn=0., tip=-6.):
    """A brass telescope on a tripod, looking along +y. 150 triangles."""
    with m.at(x, y, z, turn=turn):
        for k in range(3):
            a = math.radians(90 + 120 * k)
            beam(m, "varnish", (.03 * math.cos(a), .03 * math.sin(a), 1.12), (.33 * math.cos(a), .33 * math.sin(a), 0), .03, .03, bevel=0)
        lathe(m, "iron", [(.045, 1.1), (.045, 1.17), (0, 1.19)], seg=8, limit=50, tint="black")
        with m.at(0, 0, 1.24, tip=tip):
            for a, b, r, tint in ((-.42, .05, .026, "gold"), (.05, .5, .038, "#3a2a20"), (.5, .6, .046, "gold")):
                rod(m, "brass" if tint == "gold" else "rubber", (0, a, 0), (0, b, 0), r, 9, tint=tint)


def bell(m, x, z, size=1.):
    """A ship's bell on its iron arm, in a wall's own frame."""
    with m.at(x, 0, z, size=size):
        beam(m, "iron", (0, 0, .03), (0, -.17, .03), .025, .02, bevel=0, tint="black"), beam(m, "iron", (0, -.01, -.1), (0, -.12, .02), .02, .015, bevel=0, tint="black")
        lathe(m, "brass", [(0, 0), (.03, -.004), (.05, -.03), (.06, -.1), (.07, -.135), (.095, -.165), (.085, -.165), (.05, -.1), (0, -.06)][::-1], 0, -.14, 0, 11, limit=50, tint="gold")
        rod(m, "rope", (0, -.14, -.12), (.004, -.142, -.34), .009, 4)


def sidelight(m, x, y, z, turn, tint):
    """A ship's side lamp, red or green, on a black board."""
    with m.at(x, y, z, turn=turn):
        box(m, "gloss", (-.11, -.03, -.13), (.11, -.005, .15), bevel=0, tint="black")
        lathe(m, "neon", [(.055, -.07), (.062, 0), (.055, .07)], 0, -.1, 0, 9, limit=70, tint=tint)
        for a, b, r in ((-.11, -.07, .07), (.07, .1, .075), (.1, .14, .03)):
            lathe(m, "brass", [(0, a), (r, a), (r, b), (0, b)], 0, -.1, 0, 9, limit=50, tint="gold")


def vane(m, kind="ship", h=.8, size=.55, tint="black"):
    """A weather vane on its rod, in 110 triangles."""
    rod(m, "iron", (0, 0, -.05), (0, 0, h), .012, 5, tint=tint), lathe(m, "brass", [(0, -.045), (.045, 0), (0, .045)], 0, 0, h * .22, 8, limit=100, tint="gold")
    for a in (0, 90):
        with m.at(turn=a):
            rod(m, "iron", (-.24, 0, h * .42), (.24, 0, h * .42), .008, 4, tint=tint)
    with m.at(0, 0, h - .06 * size, turn=m.rnd(20, 70)):
        plate(m, "iron", np.array(rooftop.VANES[kind])[::-1] * size, .014, y=-.007, tint=tint)


def flamingo(m, x, y, turn=0., feeding=False, tint="#e58a9a"):
    """A plastic flamingo on two wires, in 150 triangles."""
    with m.at(x, y, 0, turn=turn):
        for s in (-1, 1):
            rod(m, "steel", (s * .03, 0, -.05), (s * .025, .02, .5), .005, 4, end="none", tint="black")
        with m.at(0, .03, .58, tip=-68):
            lathe(m, "plastic", [(0, -.26), (.05, -.2), (.1, -.05), (.1, .06), (.05, .16), (0, .19)], seg=9, limit=80, tint=tint)
        neck = [(0, .18, .64), (0, .27, .78), (0, .22, .92), (0, .29, 1.), (0, .36, .97)] if not feeding else [(0, .18, .62), (0, .3, .62), (0, .36, .45), (0, .33, .25), (0, .36, .15)]
        tube(m, "plastic", neck, [.03, .022, .02, .03, .022], 6, tint=tint)
        (_, y0, z0), (_, y1, z1) = neck[-2:]
        rod(m, "plastic", (0, y1, z1), (0, y1 + (y1 - y0) * .8, z1 + (z1 - z0) * .8 - .03), .014, 5, taper=.3, tint="black")
