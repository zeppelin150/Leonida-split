"""What gathers round a house when nobody is in charge: a pool full of lilies, a painter's scaffold, a mainsail over the hole in the roof, furniture under sheets. And the lemons, which never stopped."""
import math

import numpy as np

from parts import gardens, plants
from parts.cloth import laid, sheet
from parts.mouldings import blocks
from shop.solids import beam, box, lathe, rod, tube

from .villas_shell import EDGE, FLOOR, FOOT, words
from .villas_things import chair, rags

SAIL = "#e6dcc3"
LEMON = ("#f2cf3a", "#eac22e", "#f6d95a")


def lemons(m, spots, r=.042):
    """Lemons lying where they fell. 16 triangles each."""
    for x, y, z in spots:
        with m.at(x, y, z + r, turn=m.rnd(0, 360), tip=m.rnd(60, 100)):
            lathe(m, "gloss", [(0, -r * 1.35), (r * .9, -r * .5), (r * .9, r * .5), (0, r * 1.35)], seg=5, limit=100, tint=m.pick(LEMON))


def lemon_tree(m, x, y, z=FLOOR, size=1., tiled=False, fruit=13):
    """A lemon tree with its first branches at a man's hip, and its fruit. tiled: it stands in a round hole in the floor with a kerb. 650 triangles."""
    with m.at(x, y, z, turn=m.rnd(0, 360)):
        if tiled:
            lathe(m, "stone", [(.52, 0), (.52, .1), (.42, .1), (.42, .03), (0, .05)], seg=12, limit=40, tint="#cdbd98")
        top = .95 * size
        tube(m, "stucco", [(0, 0, 0), (.04, .02, .5 * top), (-.03, .03, top)], .07 * size, 6, end="flat", tint="#7c6c58")
        for a in (20, 140, 260):
            a = math.radians(a)
            beam(m, "stucco", (-.02, .03, top * .85), (.42 * size * math.cos(a), .42 * size * math.sin(a), top + .45 * size), .06 * size, .06 * size, bevel=0, tint="#7c6c58")
        with m.at(0, 0, top):
            plants.bush(m, "ficus", 1.9 * size, 1.75 * size, plain=True)
        for _ in range(fruit):
            a, h = m.rnd(0, 2 * math.pi), m.rnd(.12, .8)
            far = .84 * size * math.sin(math.pi * (.16 + .68 * h)) + .02
            lathe(m, "gloss", [(0, -.055), (.038, -.02), (.038, .022), (0, .06)], far * math.cos(a), far * math.sin(a), top + h * 1.65 * size, 5, limit=100, tint=m.pick(LEMON))


def worn_steps(m, wide, x=0., y=EDGE, going=.32, tint="#d5c6a4"):
    """Broad stone steps that roots have lifted: no block lies level any more, one has lost a corner, which lies in the street, and grass stands in the joints. 350 triangles."""
    half = wide / 2
    for k, z in enumerate((.165, .03, -.11, -.25)):
        a, b = y + k * going, y + (k + 1) * going
        blocks(m, "stone", [(x - half + .05, a - .03, FOOT + .05)], [(x + half - .05, b - .05, z - .05)], "lrft", "#6d6350")
        stops = np.array([0, .3 + m.rnd(-.07, .07), .68 + m.rnd(-.07, .07), 1]) * wide + x - half
        for j, (p, q) in enumerate(zip(stops, stops[1:])):
            short = .42 if (k, j) == (1, 2) else 0.
            with m.at((p + q) / 2, (a + b) / 2, z, turn=m.rnd(-.8, .8), lean=m.rnd(-1.3, 1.3), tip=m.rnd(-1.6, 1.6)):
                box(m, "stone", (-(q - p) / 2 + .012, -going / 2 - .04, -.13), ((q - p) / 2 - .012 - short, going / 2, 0), bevel=.014, hide="b", tint=m.pick((tint, tint, "#c6b692")))
    with m.at(x + half + .12, y + 3.1 * going, -.1, turn=34, tip=14, lean=-9):
        box(m, "stone", (-.2, -.15, -.12), (.2, .13, .02), bevel=.02, tint=tint)
    n = 26
    step, side = m.dice.integers(0, 4, n), x + m.dice.uniform(-half, half, n)
    gardens.tuft(m, "grass", np.column_stack([side, y + step * going - .02, np.array((.165, .03, -.11, -.25))[step] - .01]), m.dice.uniform(.1, .24, n), 2)


def dead_palm(m, x, y, high=6., z=FLOOR):
    """What is left of a royal palm when the beetles have been: the trunk, and a splintered top. 150 triangles."""
    line = [(.27, 0), (.23, .25), (.19, 1.2), (.2, high * .45), (.21, high * .6), (.15, high * .84), (.13, high)]
    lathe(m, "stone", line, x, y, z, 9, limit=70, tint="#a8a092"), lathe(m, "stone", [(.13, high), (0, high - .12)], x, y, z, 9, tint="#5d5346")
    for a in range(0, 360, 60):
        p = np.array([x + .11 * math.cos(math.radians(a)), y + .11 * math.sin(math.radians(a)), z + high - .06])
        beam(m, "dock", p, p + (.03 * math.cos(a), .03 * math.sin(a), m.rnd(.18, .5)), .07, .02, bevel=0, end="flat", tint="#8d7f6b")
    for h in (.5, .74):                                          # where woodpeckers lived
        with m.at(x, y, z + high * h, turn=150 - 170 * (h > .6)), m.at(0, -.2 if h < .6 else -.18, 0, tip=90):
            lathe(m, "stone", [(.055, 0), (0, .002)], seg=8, tint="#2a241d")


def old_ladder(m, x, y, turn=0., z=FLOOR, wide=.5, tint="#a4633f"):
    """The ladder of a pool, rusty by now, standing at its edge and going down to -y. 200 triangles; the shared one has 700."""
    with m.at(x, y, z, turn=turn):
        for s in (-wide / 2, wide / 2):
            tube(m, "steel", [(s, .32, 0), (s, .32, .62), (s, .2, .76), (s, .04, .74), (s, -.07, .6), (s, -.07, -.24)], .021, 6, end="none", tint=tint)
        blocks(m, "steel", [(-wide / 2, -.14, -.1)], [(wide / 2, -.05, -.075)], "ktbf", tint)


def lily_pond(m, mid, a, b, z, pads=23):
    """Lily pads and their flowers on a pool's water, and reeds in a corner of it. 700 triangles."""
    for k, (x, y, r) in enumerate(_apart(m, mid, a, b, pads)):
        t = np.radians(np.linspace(18, 342, 10) + m.rnd(0, 360))
        ring = [(x, y, z + .012), *((x + r * math.cos(v), y + r * math.sin(v), z + .012 + .02 * (k % 3 == 0) * math.sin(3 * v) ** 2) for v in t)]
        m.put("stucco", ring, [(0, i, i + 1) for i in range(1, 10)], tint=m.pick(("#4d7a38", "#5f8a3e", "#6f8f45", "#44693a")))
        if k % 5 == 0:
            with m.at(x, y, z):
                _water_lily(m)
    for x, y in ((mid[0] - a + .1, mid[1] + b - .05), (mid[0] + a - .5, mid[1] - b + .1)):
        with m.at(x, y, z - .05):
            gardens.reeds(m, 1.3, .5, 1.5, plain=True)


def _apart(m, mid, a, b, pads):
    """Places for so many pads, none over another and none where the lines of the pool's floor meet: (x, y, radius)."""
    spots = []
    for _ in range(pads * 4):
        x, y, r = mid[0] + m.rnd(-a, a), mid[1] + m.rnd(-b, b), m.rnd(.13, .27)
        if abs(x - mid[0] - .6) + abs(y - mid[1]) > .9 and all(math.hypot(x - p, y - q) > (r + s) * .86 for p, q, s in spots):
            spots.append((x, y, r))
    return spots[:pads]


def _water_lily(m):
    """Two rings of seven petals. 28 triangles."""
    at = lambda far, a, z: (far * math.cos(a), far * math.sin(a), z)
    for turn, far, up in ((0, .11, .05), (26, .07, .1)):
        for a in np.radians(turn + np.arange(7) * 51.4):
            rags(m, [[(0, 0, .02), at(.6 * far, a - .5, .03 + up * .4), at(far, a, .03 + up), at(.6 * far, a + .5, .03 + up * .4)]], m.pick(("#f3a9c4", "#f7c9d8", "#ef8fb2")))


def scaffold(m, long=4.4, deep=1., lifts=(2., 4., 6.), bays=3):
    """A painter's scaffold of rusty tube, in the frame of the wall it stands before: boards, a ladder, a bucket on a rope, a tin of paint left open. 1,000 triangles."""
    look, top = dict(tint="#9a5a3c"), lifts[-1] + 1.2
    xs, (near, far) = np.linspace(.1, long - .1, bays + 1), (-.3, -.3 - deep)
    for x in xs:
        for y, high in ((near, lifts[-1] + .3), (far, top + m.rnd(-.3, .5))):      # the inner ones end under the eave
            rod(m, "steel", (x, y, .03), (x, y, high), .026, 5, **look)
            blocks(m, "steel", [(x - .08, y - .08, 0)], [(x + .08, y + .08, .03)], "klrft", "#9a5a3c")
        for z in lifts:
            rod(m, "steel", (x, near + .15, z - .05), (x, far - .2, z - .05), .024, 5, **look)
    for z in lifts:
        for y in (near, far):
            rod(m, "steel", (-.15, y, z - .1), (long + .2, y, z - .1), .024, 5, **look)
        rod(m, "steel", (-.1, far, z + .95), (long + .1, far, z + .95), .024, 5, **look)
        for y in (near - .18, near - .48, near - .78):
            box(m, "dock", (-.25 + m.rnd(-.15, .1), y - .13, z - .02), (long + m.rnd(0, .3), y + .13, z + .02), bevel=0, cut=3., tint=m.pick(("#d9c8ab", "#c2b194", None)))
    for k, z in enumerate(lifts):                                # a brace across each bay, one way and then the other
        a, b = (xs[k], xs[k + 1]) if k % 2 else (xs[k + 1], xs[k])
        rod(m, "steel", (a, far - .03, z - 2.), (b, far - .03, z - .05), .022, 5, **look)
    _ladder(m, np.array([xs[1] + .2, far - .5, 0]), np.array([xs[1] + .2, far - .06, lifts[0] + .9]))
    x, z = long - .55, 3.1
    rod(m, "dock", (x, far - .28, z + .2), (x, far - .28, lifts[-1] + .9), .008, 3), lathe(m, "steel", [(0, 0), (.1, 0), (.13, .24), (.13, .25), (.115, .24), (0, .2)], x, far - .28, z, 9, limit=50, tint="silver")
    _paint_tin(m, 1.2, near - .3, lifts[1] + .02, "#f8c63c"), _paint_tin(m, 1.55, near - .3, lifts[1] + .02, "#e9e4d4")


def _paint_tin(m, x, y, z, paint):
    """Left open, and dried out long since."""
    lathe(m, "steel", [(0, 0), (.11, 0), (.11, .2), (.1, .2), (.1, .17)], x, y, z, 9, limit=50, tint="silver"), lathe(m, "gloss", [(.1, .17), (0, .17)], x, y, z, 9, tint=paint)


def _ladder(m, foot, head, wide=.4, rungs=10):
    """Of wood, tied to whatever it leans on."""
    for s in (0, wide):
        rod(m, "dock", foot + (s, 0, 0), head + (s, 0, 0), .026, 5)
    for t in np.linspace(.08, .95, rungs):
        p = foot + (head - foot) * t
        rod(m, "dock", p, p + (wide, 0, 0), .015, 4, end="none")


def old_sail(m, x0, y0, x1, y1, eave, slope, high=.165):
    """The mainsail of a boat that was sold long ago, over the front end of a hipped roof whose walls are x0…x1 and end at y1: it goes over the hips, hangs down in
    front, and planks and blocks hold it. It still has its number, one blue cloth and one red. 700 triangles."""
    step, half, mid = (x1 - x0) / 12, (x1 - x0) / 2, (x0 + x1) / 2
    first = m.rnd(0, 6)

    def roof(x, y):
        """The sheet's height: a finger over the tiles, and higher where a hip or the ridge runs under it."""
        side, front = np.minimum(x - x0, x1 - x), y1 - y
        crease = np.where(front > half, half - side, np.abs(side - front))
        return eave + high + slope * np.minimum(side, front) + .13 * np.clip(1 - crease / step, 0, 1)

    ys = np.concatenate([[y1 + .57, y1 + .53, y1 + step], np.arange(y1, y0 - .01, -step)])
    hem = m.dice.uniform(.12, .46, 19)
    for way, edge in ((1, x0), (-1, x1)):                        # two halves, for their triangles have to run along the hip on either side
        x, y = np.meshgrid(np.concatenate([[edge - way * .47, edge - way * step], edge + way * step * np.arange(7)]), ys)
        calm = (np.abs(x - mid) < 1.1) & (np.abs(y1 - .8 - y) < .9)          # where the number stands
        z = roof(x, y) + (.045 * np.sin(x * 8 + y * 3 + first) ** 2 + .02 * np.sin(x * 21 - y * 17)) * ~calm
        z[0], z[-1], z[:, 0] = z[1] - np.interp(x[0], np.linspace(x0 - .5, x1 + .5, 19), hem), z[-1] - .05, z[:, 0] - .03
        p = np.stack([x, y, z], -1)
        for a, b, paint in ((0, 10, SAIL), (9, 12, "#7d97b4"), (11, 13, SAIL), (12, 14, "#b8705c"), (13, None, SAIL)):
            sheet(m, np.swapaxes(p[a:b], 0, 1) if way > 0 else p[a:b], "plain", paint, fold=.1)
    with m.along((x1, y1), (x0, y1), eave + high), m.at(tip=math.degrees(math.atan(slope)) - 90):
        words(m, "17", half, .92, .86, "block", "#55708f", -.014)
    for a, b in (((x0 + .5, y1 - .1), (x1 - .7, y1 - .02)), ((x1 - .62, y1 - 1.25), (x1 - .7, y0 + .25))):
        beam(m, "dock", (*a, roof(*a) + .08), (*b, roof(*b) + .08), .16, .04, bevel=0, cut=9.)
    tip = -math.degrees(math.atan(slope))
    for a, b, turn, lie in ((x0 + .6, y0 + .5, 90, tip), (x0 + .75, y1 - 1.7, 90, tip), (mid, y0 + .2, 20, 0)):
        with m.at(a, b, roof(a, b) + .02, turn=turn + m.rnd(-14, 14), tip=lie):
            box(m, "block", (-.2, -.1, 0), (.2, .1, .2), bevel=0, hide="b", tint="#b9b2a4")


def sheeted(m, x, y, turn=0., w=2.1, d=1.3):
    """Garden furniture under a dust sheet: one can only guess at the chairs round a table. 290 triangles."""
    under = lambda u, v: np.where((np.abs(np.abs(u) - w * .4) < w * .085) & (np.abs(v) < d * .24), .92, np.where((np.abs(u) < w * .3) & (np.abs(v) < d * .42), .74, 0))
    with m.at(x, y, FLOOR + .01, turn=turn):
        laid(m, w * 1.2, d * 1.22, under, "plain", "#d9d1bd", 12, 14)
        rod(m, "dock", (-w * .5, -d * .3, .12), (w * .5, -d * .28, .12), .012, 3, end="none", tint="#b9a888")


def canary(m, x, y, z, top, r=.17):
    """The aunt's canary in a cage of white wire, hung from the ceiling at top. 250 triangles."""
    with m.at(x, y, z):
        lathe(m, "gloss", [(0, 0), (r, 0), (r, .035), (0, .035)], seg=9, limit=40, tint="white")
        for k in range(9):
            a = k * math.tau / 9
            tube(m, "steel", [(s * r * math.cos(a), s * r * math.sin(a), h) for s, h in ((.96, .03), (.96, .3), (.6, .41), (.05, .45))], .005, 3, tint="white")
        rod(m, "steel", (0, 0, .44), (0, 0, top - z), .006, 3, end="none", tint="charcoal"), rod(m, "dock", (-r * .9, 0, .15), (r * .9, 0, .15), .007, 4, end="none")
        lathe(m, "gloss", [(0, .15), (.036, .18), (.03, .235), (.022, .27), (0, .29)], .02, 0, 0, 6, limit=70, tint="#f2c92e")


def oven(m, x, y, turn=0.):
    """A white-washed dome to bake bread in, on a block with firewood under it, its mouth to +y and black from seventy years of smoke. 330 triangles."""
    with m.at(x, y, FLOOR, turn=turn):
        blocks(m, "stucco", [(-.85, -.75, 0), (.55, -.75, 0), (-.55, -.75, 0)], [(-.55, .7, .72), (.85, .7, .72), (.55, -.5, .72)], "klrf", "#eadfc4")
        box(m, "stone", (-.92, -.82, .72), (.92, .86, .84), bevel=.015, tint="#cdbd98")
        t = np.radians(np.linspace(0, 90, 6))
        lathe(m, "stucco", [(.74 * math.cos(v), .84 + .7 * math.sin(v)) for v in t], 0, -.05, 0, 14, limit=60, tint="#f0e8d6")
        arch = [(-.27, .84), (-.27, 1.06), (-.19, 1.22), (0, 1.3), (.19, 1.22), (.27, 1.06), (.27, .84)]
        m.put("stucco", [(u, .705, v) for u, v in arch], [(0, k, k + 1) for k in range(1, 6)], tint="#14100d")
        m.quads("stucco", [[(a, .82, b), (c, .82, d), (c, .705, d), (a, .705, b)] for (a, b), (c, d) in zip(arch, arch[1:])] + [[(.27, .82, .846), (.27, .705, .846), (-.27, .705, .846), (-.27, .82, .846)][::-1]], tint="#2a221c")
        for (a, b), (c, d) in zip(arch, arch[1:]):
            m.quads("stucco", [[(a * 1.35, .78, .84 + (b - .84) * 1.2), (c * 1.35, .78, .84 + (d - .84) * 1.2), (c, .82, d), (a, .82, b)], [(a * 1.35, .4, .84 + (b - .84) * 1.2), (c * 1.35, .4, .84 + (d - .84) * 1.2), (c * 1.35, .78, .84 + (d - .84) * 1.2), (a * 1.35, .78, .84 + (b - .84) * 1.2)]], tint="#8a7c6b")
        tube(m, "steel", [(.1, -.4, 1.35), (.1, -.4, 2.3)], .07, 8, tint="#3b352f"), lathe(m, "steel", [(0, 2.27), (.14, 2.28), (.02, 2.4)], .1, -.4, 0, 8, limit=40, tint="#3b352f")
        for k in range(9):
            u, v = -.42 + .21 * (k % 5) + .1 * (k // 5), .09 + .16 * (k // 5)
            rod(m, "dock", (u, -.45, v), (u + m.rnd(-.03, .03), .62, v), .08, 6, end="flat", tint=m.pick(("#9a7d5e", "#b59572", "#83694e")))
        beam(m, "dock", (1.1, .6, 0), (.78, -.1, 1.9), .035, .03, bevel=0), beam(m, "dock", (.79, -.08, 1.84), (.725, -.22, 2.22), .27, .025, up=(0, 1, .3), bevel=0)


def rocker(m, x, y, z, turn=0., tint="white"):
    """A rocking chair with a tall back, somebody's cushion still on it. 220 triangles; the shared one has 1,500."""
    with m.at(x, y, z + .07, turn=turn, tip=-6):
        chair(m, 0, 0, 0, tint, "coral", 0, back=1.15)
        for s in (-.225, .225):
            line = [(s, -.52, .07), (s, -.26, -.02), (s, 0, -.045), (s, .24, -.02), (s, .46, .05)]
            for a, b in zip(line, line[1:]):
                beam(m, "gloss", a, b, .035, .035, bevel=0, tint=tint)


def raw_gap(m, x1, x0, y, tint="#dccfae"):
    """Where the balustrade has gone over the edge: two scaffold tubes in its place, the stumps, and what the sea gave back lying about."""
    for z in (.48, .95):
        rod(m, "steel", (x1 + .1, y, FLOOR + z), (x0 - .1, y, FLOOR + z + m.rnd(-.06, .06)), .026, 6, tint="#9a5a3c")
    for x in np.linspace(x0, x1, 3)[1:-1]:
        rod(m, "steel", (x, y, FLOOR), (x, y, FLOOR + 1.02), .026, 6, tint="#9a5a3c")
    for k, x in enumerate(np.arange(x0 + .25, x1 - .1, .36)):
        box(m, "stone", (x - .08, y - .08, FLOOR), (x + .08, y + .08, FLOOR + m.rnd(.04, .2)), bevel=.02, hide="b", tint=tint)
    for x, t in ((x0 + .5, 30), (x0 + 1.3, -60), (x1 - .5, 75)):
        with m.at(x, y + m.rnd(.5, 1.), FLOOR + .09, turn=t, tip=90):
            lathe(m, "stone", [(0, 0), (.08, 0), (.08, .07), (.045, .1), (.09, .28), (.04, .5), (.075, .56), (.075, .66), (0, .66)], seg=6, limit=60, tint=tint)
    box(m, "stone", (x0 + .7, y + .25, FLOOR), (x0 + 1.5, y + .55, FLOOR + .14), bevel=.02, hide="b", tint=tint)


def crate(m, x, y, z, turn=0., w=.52, d=.36, h=.26, full=10):
    """A fruit crate of thin slats, heaped with lemons. 300 triangles."""
    with m.at(x, y, z, turn=turn):
        for row in range(3):
            b = .01 + row * .09
            blocks(m, "dock", [(-w / 2, -d / 2, b), (-w / 2, d / 2 - .012, b), (-w / 2, -d / 2 + .012, b), (w / 2 - .012, -d / 2 + .012, b)], [(w / 2, .012 - d / 2, b + .07), (w / 2, d / 2, b + .07), (.012 - w / 2, d / 2 - .012, b + .07), (w / 2, d / 2 - .012, b + .07)], "kftlr", "#dcc79c")
        m.quads("stucco", [[(-w / 2 + .01, -d / 2 + .01, h * .7), (w / 2 - .01, -d / 2 + .01, h * .7), (w / 2 - .01, d / 2 - .01, h * .7), (-w / 2 + .01, d / 2 - .01, h * .7)]], tint="#8d6f1f")
        for k in range(full):
            lemons(m, [(-w / 2 + .07 + (w - .14) * (k % 5) / 4 + m.rnd(-.02, .02), -d / 2 + .07 + (d - .14) * (k // 5) / 2 + m.rnd(-.02, .02), h * .7 - .02 + m.rnd(0, .05))], .042)


def stall(m, x, y):
    """A table by the steps with lemons for whoever passes, and a tin for the money."""
    with m.at(x, y, FLOOR + .1, turn=-4):
        box(m, "dock", (-.75, -.28, .68), (.75, .28, .72), bevel=0), blocks(m, "dock", [(s * .66 - .03, t * .2 - .03, 0) for s in (-1, 1) for t in (-1, 1)], [(s * .66 + .03, t * .2 + .03, .68) for s in (-1, 1) for t in (-1, 1)], "klrf")
        crate(m, -.42, 0, .72, 4), crate(m, .2, .02, .72, -6)
        lathe(m, "steel", [(.05, .72), (.05, .86), (.04, .86), (.04, .8), (0, .8)], .62, .05, 0, 9, limit=50, tint="silver")
        with m.at(0, .29, 0, turn=180):
            box(m, "gloss", (-.5, 0, .3), (.5, .012, .64), bevel=0, tint="#efe6cf"), words(m, "LIMONES", 0, .45, .14, "hand", "#2c6a3a", -.004), words(m, "5 X 1", 0, .33, .09, "hand", "#a8321f", -.004)
