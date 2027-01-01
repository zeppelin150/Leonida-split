"""The grounds of Hacienda Tapia: which model is which, and the two smallest of them, the tub with the painted tiles and the helipad.

The stone, the blue tiles, the iron and the gilding are those of the house (hacienda_plan.py), so that all of it looks as if one man had ordered and paid for it.
"""
from parts import gardens, mouldings, planting, wear
from shop.order import model
from shop.solids import box, floor, lathe, panel

from .hacienda_plan import BLUE, GOLD, PALE

HALF, RIM, LOW, EDGE = .54, .67, .115, .09                   # the tub: half its width, how high it stands, where its tiles begin, and how wide its corner posts are


@model("cayo_tiled_planter_01", dirt=.9)
def planter(m, n):
    """A square tub between stone corners, its sides set with painted tiles; here and there one has been replaced by what the mason had left."""
    for k in range(4):
        with m.at(turn=90 * k):
            side(m, k)
    ring = [(HALF, -HALF), (HALF, HALF), (-HALF, HALF), (-HALF, -HALF)]
    mouldings.moulding(m, ring, [(1, 0), (1, .42), (.7, .5), (.55, .8, "hollow"), (0, 1)], .015, LOW - .01, .055, closed=True, tint=PALE, joint=0, steps=2)
    mouldings.moulding(m, ring, [(-.1, 0), (.3, .12, "hollow"), (.8, .42), (1, .5), (1, .84), (.85, 1), (-1.75, 1), (-1.75, .3)], RIM - .11, .11, .08, closed=True, tint=PALE, joint=0, steps=2)
    for x in (-1, 1):
        for y in (-1, 1):
            box(m, "stone", (x * .5 - .1, y * .5 - .1, -.02), (x * .5 + .1, y * .5 + .1, .02), bevel=0, hide="tb", tint=PALE)
    box(m, "stone", (-HALF - .03, -HALF - .03, -.14), (HALF + .03, HALF + .03, .03), bevel=0, hide="tb", tint="#8f8068")        # its foot goes into the ground, which is not level everywhere
    floor(m, "soil", [(-.42, -.42), (.42, -.42), (.42, .42), (-.42, .42)], RIM - .045, cut=.45, tint="#a08c78")
    growth(m)


def side(m, k):
    """One side of the tub, looking to -y: the corner post at its left, whole tiles under a darker row, a gilded rose on a blue stone in their middle."""
    box(m, "stone", (-HALF, -HALF, LOW - .03), (-HALF + EDGE, -HALF + EDGE, RIM - .09), bevel=.014, hide="tb", tint=PALE, vary=.04)
    wide = HALF - EDGE
    with m.at(0, -HALF + .018, LOW):
        m.still = True
        for stuff, a, b in (("azulejo", 0, .3), ("azulejoband", .3, .45)):
            panel(m, stuff, [(-wide, a), (wide, a), (wide, b), (-wide, b)], cut=1.)
        if k % 2:
            c = -.3 if k > 1 else .15
            m.quads("azulejoband" if k > 1 else "azulejo", [[(c, -.002, 0), (c + .15, -.002, 0), (c + .15, -.002, .15), (c, -.002, .15)]], uv=[(.05, .05), (.2, .05), (.2, .2), (.05, .2)], tint="#f1e2b8")
        m.still = False
        for z in (.3, 0):
            box(m, "gloss", (-wide, -.008, z - .006), (wide, .01, z + .006), bevel=0, hide="flrb", tint=BLUE)
        with m.at(0, -.001, .15, tip=90):
            lathe(m, "gloss", [(.1, 0), (.1, .008), (.088, .014), (0, .016)], seg=16, limit=40, tint=BLUE)
        mouldings.carved(m, "rose", 0, .15, .15, y=-.018, bulge=.012, tint=GOLD)
    wear.stain(m, "drip", -.2 + .13 * k, RIM - .1, .3, .36, .35, y=-HALF + .012)


def growth(m):
    """An old agave with its young at its foot, red flowers round them, and something green over two of the corners."""
    with m.at(.02, -.02, RIM - .07, turn=20):
        gardens.spiky(m, "agave", 1.58)
    for x, y, wide, turn in ((-.3, .27, .42, 0), (.31, .24, .34, 70), (.27, -.3, .3, 130)):
        with m.at(x, y, RIM - .05, turn=turn):
            gardens.spiky(m, "agave", wide, plain=True)
    spots = [(-.33, -.28), (-.12, -.36), (.1, -.35), (.37, -.1), (.36, .08), (.1, .36), (-.1, .36), (-.36, .05), (-.36, -.1)]
    gardens.tuft(m, "geranium", [(x, y, RIM - .05) for x, y in spots], .25, 3, .5, heads=True)
    r = HALF + .04
    planting.spill(m, [(-r, .2, RIM), (-r, -r, RIM), (-.22, -r, RIM)], ("ivy", "vine"), .34, 1.1)
    planting.spill(m, [(r, .3, RIM), (r, r, RIM), (.3, r, RIM)], ("vine", "ivy"), .26)
