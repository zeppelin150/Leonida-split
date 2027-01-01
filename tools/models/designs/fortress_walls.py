"""What the whole fortress on Cayo Secreto is made of: coral stone that the Spanish and the English left behind, a concrete jacket the boss's people cast round it,
and the paint, wire and cable they put on top. The other files of this family take their walls from here."""
import numpy as np

from parts import fittings, lamps, masonry, steel_more, yard_fences
from parts.wear import band, patches, stain
from shop.letters import flat, lay, moved
from shop.solids import beam, box, rod

CORAL = ("#d8d4cc", "#c8c6c0", "#e9e6de", "#b4b2ad", "#d6d0c8", "#a09f9c")          # old stone, sun on one and mould on the next
MORTAR = "#a79b86"
CAST = "#ddd6c8"                  # laid over the board-marked concrete, which is darker by nature
GREY, GREEN = "#6f7672", "#5d6a5c"          # the two paints the garrison has barrels of
RED, CREAM, BLACK, YELLOW = "#a8332b", "#e2dac4", "#2a2a2a", "#d3a535"


def coral(m, path, high, z=0., holes=(), closed=False, plain=False, size=(.46, .3)):
    """Coral stone laid in rough courses along path, the outside on its right."""
    masonry.rubble(m, path, high, z, holes, closed, paints=CORAL, mortar=MORTAR, size=size, joint=.03, out=.03, stuff="coral", plain=plain)


def jacket(m, long, top, feet, deep=.07, y=0., tint=CAST, seams=(1.2,), lid=False):
    """Concrete cast against an older wall, in its frame: one slab beside another, each with its own ragged foot (feet are their lower edges), a lip at every pour.
    It stands out from y by deep."""
    cuts = np.linspace(0, long, len(feet) + 1)
    for k, (a, b, low) in enumerate(zip(cuts, cuts[1:], feet)):
        sides = ("l" if k and feet[k - 1] <= low else "") + ("r" if k < len(feet) - 1 and feet[k + 1] <= low else "")
        box(m, "form", (a, y - deep, low), (b, y, top), .004, cut=.8, hide="f" + sides + ("" if lid else "t"), tint=tint, vary=.05)
        for z in np.arange(top - seams[0], low + .25, -seams[0]):
            beam(m, "form", (a, y - deep - .004, z + .01 * (k % 2)), (b, y - deep - .004, z + .01 * (k % 2)), .018, .02, (0, 0, 1), .004, tint="#c6bfb0")


def ties(m, long, low, high, y=0., holes=(), gap=1.1, rusty=.5):
    """The holes left by the bars that held the shuttering, each with a plug, some with a tear of rust under it."""
    for x in np.arange(gap / 2, long, gap):
        for z in np.arange(low + .3, high - .2, .9):
            if any(a - .1 < x < c + .1 and b - .1 < z < d + .1 for a, b, c, d in holes):
                continue
            rod(m, "iron", (x, y + .004, z), (x, y - .004, z), .024, 6, tint="#4f4a43")
            if m.chance(rusty):
                stain(m, "rustrun", x, z, m.rnd(.08, .16), m.rnd(.4, .9), m.rnd(.35, .6), y)


def stencil(m, text, x, z, fit, tint=BLACK, y=0., font="stencil", fade=.94, turn=0., stuff="wallpaint"):
    """Words sprayed through a stencil or painted by hand on a wall, in its frame."""
    flat(m, stuff, [(tint, moved(lay(text, font, fit=fit, fine=.05), x, z, turn))], y - .0095, fade=fade)


def weather(m, long, top, y=0., foot=0., holes=(), age=.5, moss=True):
    """Rain from the coping, damp and green from the ground."""
    band(m, "streaks", .02, long - .02, top, min(1.5, (top - foot) * .6), age, y, holes)
    band(m, "splash", .02, long - .02, foot, .6, age + .1, y, holes)
    if moss:
        for _ in range(max(1, round(long / 2.5))):
            stain(m, "moss", m.rnd(.3, long - .3), foot + m.rnd(.3, .8), m.rnd(.4, .9), m.rnd(.3, .8), .5, y)


def raw(m, x0, x1, z0, z1, y=0., much=.45, holes=()):
    """Where the skin of the concrete has burst off over bars that rust."""
    patches(m, "spallraw", x0, x1, z0, z1, much, y=y, big=1., low=.3, holes=holes)


def bars(m, spots, way, long=(.25, .6), bend=.5, r=.009):
    """Ends of bars that stick out of broken concrete, bent by whatever broke it."""
    from shop.solids import tube
    for p in spots:
        d = np.array(way, float) * m.rnd(*long)
        off = m.dice.uniform(-1, 1, 3) * bend * np.linalg.norm(d)
        p = np.array(p, float)
        tube(m, "rust", [p, p + d * .45 + off * .1, p + d * .8 + off * .45, p + d + off], r, 5)


def lamp(m, x, z, y=0., tint=GREEN, age=.5):
    """The garrison's lamp: a round glass behind its cage under a little roof of bent plate."""
    lamps.bulkhead(m, x, y, z, .13, tint, age=age)
    for s in (-1, 1):
        beam(m, "steel", (x, y - .11, z + .26), (x + s * .24, y - .11, z + .17), .24, .008, None, 0, tint=tint)
    stain(m, "rustwide", x, z - .12, .22, .7, .45, y)


def camera(m, x, y, z, turn=0., tip=12., tint="#d8d5ca"):
    """A camera on its arm, out of a wall that looks to -y: a hood, a dark eye, a pilot light, its cable."""
    with m.at(x, y, z):
        box(m, "steel", (-.05, -.015, -.07), (.05, 0, .07), .003, tint=tint), rod(m, "steel", (0, 0, 0), (0, -.2, .03), .014, 6, tint=tint)
        with m.at(0, -.2, .08, turn=turn, tip=tip):
            box(m, "plastic", (-.045, -.24, -.045), (.045, .08, .045), .01, tint=tint)
            box(m, "plastic", (-.055, -.3, .047), (.055, .09, .058), .003, tint=tint)
            rod(m, "plastic", (0, -.238, 0), (0, -.252, 0), .032, 10, tint=BLACK), box(m, "led", (.025, -.242, -.035), (.035, -.2405, -.028), 0, tint="#ff3326")


def wire(m, a, b, z, loops=3.4, r=.3, stakes=2, plain=False):
    """A coil of razor wire along the top of something, held by angle irons."""
    yard_fences.razor(m, [(*a, z), (*b, z)], r, loops, plain=plain)
    for t in np.linspace(.12, .88, stakes):
        p = np.array(a) * (1 - t) + np.array(b) * t
        beam(m, "iron", (*p, z - .08), (*p, z + .42), .035, .035, (0, 1, 0), 0, tint="#6a5b4e")


def cable(m, points, r=.011, tint="#2b2a28", straps=True):
    """A rubber cable along a wall, clipped to it."""
    from shop.solids import tube
    way = fittings.bend(points, .07)
    tube(m, "rubber", way, r, 5, tint=tint)
    for p in fittings.spaced(points, .8, True) if straps else ():
        box(m, "zinc", np.subtract(p, (.02, .012, .008)), np.add(p, (.02, .014, .008)), 0)


def rusty(m, x0, x1, z0, z1, much=.4, y=0., holes=(), low=.5):
    """Rust on a steel face, from its foot and from every seam."""
    patches(m, "rustspots", x0, x1, z0, z1, much, y=y, cut=.3, low=low, holes=holes)


def marks(m, spots, y=0., size=.1, on="steel"):
    """Bullet marks at (x, z), in steel or in render."""
    for x, z in spots:
        steel_more.mark(m, f"{on}{int(m.dice.integers(4))}", x, z, size * m.rnd(.8, 1.3), y=y - .002, flip=m.chance(.5))
