"""The two verandas of the Conch House: six turned posts on each floor with sawn brackets, a rail of boards sawn into bottles, pale blue boards overhead, and what
people do there: a swing with a striped pillow, rockers, a hammock upstairs, ferns, a bicycle that is never locked, and forty years of queen conchs along the steps.
"""
import math


from parts import animals, cloth, fittings, furniture_light, gardens, household, lamps, porch, porch_more, roofs, shells, wear, wheels
from parts.household_more import sandals
from parts.signs import lettered
from parts.tin import verge
from shop.solids import beam, box

from .owned_conch_plan import EDGE, FLOOR, FRONT, GREEN, HAINT, HALF, TIN, TOP, UP, WHITE

POSTS = (-6.33, -3.8, -1.27, 1.27, 3.8, 6.33)
LINE, BOARDS = EDGE - .15, "#8b9a93"                          # where the posts stand, and the grey green of the floor


def verandas(m):
    floors(m)
    for z0, z1, low in ((FLOOR, UP - .42, True), (UP, TOP - .28, False)):
        storey(m, z0, z1, low)
    steps(m)
    downstairs(m), upstairs(m)


def floors(m):
    """Painted boards on joists, brick piers below, and the beam between the floors with its little drops."""
    for z, rim in ((FLOOR, .22), (UP, .0)):
        porch_more.decking(m, (-HALF, FRONT + .03, HALF, EDGE), z, .11, tint=BOARDS, stuff="paint", soft=.006, rim=rim, bare=(0,), vary=.05, walked=((0, EDGE), (0, FRONT)) if rim else ())
    for x in POSTS:
        porch.pier(m, x * .985, LINE - .03, -.55, FLOOR - .2, .42, "redbrick", None, cap=False)
    gaps = [(a, b) for a, b in zip(POSTS[:-1], POSTS[1:]) if abs(a + b) > .1]
    for a, b in gaps:
        porch.skirt(m, (b * .985 - .2, EDGE - .07), (a * .985 + .2, EDGE - .07), -.05, FLOOR - .18, "trellis", GREEN, .1)
    for s in (-1, 1):
        ends = ((s * (HALF - .05), FRONT), (s * (HALF - .05), EDGE - .3))
        porch.skirt(m, *(ends if s > 0 else ends[::-1]), -.05, FLOOR - .18, "trellis", GREEN, .1)


def storey(m, z0, z1, low):
    """Posts, brackets, beam, rail and ceiling of one floor."""
    size = .46 if low else .4
    for x in POSTS:
        porch.column(m, x, LINE, z0, z1, "turned", .15, WHITE)
        for way in {-6.33: (1,), 6.33: (-1,)}.get(x, (-1, 1)):
            porch.bracket(m, x + way * .07, LINE, z1, (way, 0), size, "scroll", WHITE)
    beam(m, "gloss", (-HALF, LINE, z1 + .1), (HALF, LINE, z1 + .1), .14, .2, bevel=.008, cut=3., tint=WHITE)
    for s in (-1, 1):
        beam(m, "gloss", (s * (HALF - .07), FRONT, z1 + .1), (s * (HALF - .07), EDGE - .225, z1 + .1), .14, .2, bevel=.008, cut=3., tint=WHITE)
        porch.bracket(m, s * 6.33, LINE - .08, z1, (0, -1), size, "scroll", WHITE)
        rail(m, (s * 6.4, LINE - .08, z0), (s * 6.4, FRONT + .02, z0))
    gaps = list(zip(POSTS, POSTS[1:]))
    for a, b in gaps[:2] + gaps[2 + low:]:          # below, the steps come up in the middle
        rail(m, (a + .08, LINE, z0), (b - .08, LINE, z0))
    porch_more.ceiling(m, (-HALF + .02, FRONT, HALF - .02, EDGE - .1), (UP - .06) if low else TOP - .07, .42, tint=HAINT)
    if low:
        rim(m)


def rail(m, a, b):
    porch_more.openwork(m, a, b, figure="bottles", high=.95, gap=.23, tint=WHITE, top=GREEN)


def rim(m):
    """The edge of the upper floor: a broad board with drops under it, and a moulding."""
    for a, b, ends in (((HALF, EDGE), (-HALF, EDGE), .03), ((-HALF, EDGE), (-HALF, FRONT), 0), ((HALF, FRONT), (HALF, EDGE), 0)):
        with m.along(a, b):
            long = math.dist(a, b)
            box(m, "gloss", (-ends, -.03, UP - .24), (long + ends, 0, UP - .006), bevel=.006, cut=3., tint=WHITE), box(m, "gloss", (-ends, -.052, UP - .05), (long + ends, -.03, UP - .003), bevel=.004, hide="f", cut=3., tint=WHITE)
            drops(m, long, UP - .24)


def drops(m, long, z):
    """A row of small drops sawn into a board under the edge of the upper floor."""
    verge(m, (0, -.028, z), (long, -.028, z), "drops", WHITE, .15, .55, .022, plain=True)


def cover(m):
    """The low tin roof over the upper veranda."""
    with m.at(0, (FRONT + EDGE) / 2):
        roofs.shed(m, 2 * HALF, EDGE - FRONT - .1, TOP - .02, TOP + .52, roofs.Style("tin", tint=TIN, trim=WHITE, under=HAINT, age=.3, open_=False), over=.3, side=.16)
    y0, y1, z = FRONT + .02, EDGE - .06, TOP - .13          # the cheeks at its two ends
    for x, way in ((-HALF, 1), (HALF, -1)):
        m.both("paint", [[(x, y0, z), (x, y1, z)][::way], [(x, y0, TOP + .6), (x, y1, TOP + .07)][::way]], tint=WHITE)


def steps(m):
    """Wide steps with a curved rail, conchs along them, and the name on a brass-coloured plate."""
    porch.steps(m, 2.2, FLOOR + .1, 0, EDGE, -.1, 0, stuff="paint", tint=BOARDS, closed=True, worn=.5)
    for s in (-1, 1):
        box(m, "redbrick", (s * 1.3 - .19, EDGE + .02, -.4), (s * 1.3 + .19, EDGE + 1.1, .34), bevel=.01, hide="b"), box(m, "concrete", (s * 1.3 - .23, EDGE + .004, .34), (s * 1.3 + .23, EDGE + 1.15, .42), bevel=.014, tint="#d5cebd")
        shells.conches(m, (s * 1.3, EDGE + .18, .42), (s * 1.3, EDGE + .95, .42), 3, .25, turn=-90 * s + 90)


# what is on them ----------------------------------------------------------------------------------------------

def downstairs(m):
    with m.at(0, 0, FLOOR):
        furniture_light.swing(m, 4.6, 7.95, 0, top=UP - .07 - FLOOR, w=1.5, turn=0, tint=GREEN, pad="cream")
        for k, paint in enumerate(("coral", "mustard")):
            cloth.cushion(m, 4.2 + .8 * k, 7.78, .5, .4, .4, .13, "aloha" if k else "plain", paint, turn=-8 + 20 * k, tip=62)
        furniture_light.rocker(m, -2.9, 7.85, 0, 12, "#e8e4d6", "teal"), furniture_light.rocker(m, -4.7, 7.8, 0, -14, "#e8e4d6", "teal")
        furniture_light.round_table(m, -3.8, 7.7, 0, .26, .5, "white", "gloss", "black", 2)
        household.door_mat(m, 0, 7.35, 0, .95, .55, turn=180), sandals(m, .95, 7.25, 0, 190, "coral", n=2)
        animals.cat(m, -5.75, 8.75, 0, 40, "curled", "ginger")
        with m.at(-6.0, 7.3):
            gardens.potted(m, "monstera", "glazed", tint="teal")
        with m.at(1.55, 7.2):
            gardens.potted(m, "snake", "clay")
        with m.at(-1.55, 7.2):
            gardens.potted(m, "snake", "clay")
        with m.at(5.95, 7.25):
            gardens.potted(m, "areca", "bowl", plain=True)
    for x, plant in ((-5.07, "fern"), (-2.54, "fern"), (2.54, "fern")):
        gardens.hanging_basket(m, x, LINE - .12, UP - .44, plant, .36, .34, plain=x < -5)
    lamps.ceiling_fan(m, -3.8, 8.1, UP - .07, .3, .6, tint=WHITE, lights=False), lamps.ceiling_fan(m, 3.8, 8.35, UP - .07, .3, .6, tint=WHITE, light=False)
    with m.along((HALF, FRONT), (-HALF, FRONT)):
        for s in (-1, 1):
            lamps.coach_lantern(m, HALF + s * 1.29, 0, 2.55, .36)
        with m.at(HALF + 1.29, -.045, 1.98):
            lettered(m, (("1889", "slab", "cream", 0, 0, .24, .11),), .3, .2, tint=GREEN)
        fittings.letter_box(m, HALF + 1.29, -.02, 1.5, tint="#2c2f2e")
        wear.stain(m, "drip", 1.2, 3.2, .5, .8, .25, y=-.03)
    with m.at(0, EDGE + .012, UP - .135, turn=180):
        lettered(m, (("THE CONCH HOUSE", "slab", "cream", 0, 0, 1.9, .2),), 2.2, .3, tint=GREEN, rim="gold")
    wheels.bicycle(m, 3.1, EDGE + .42, 0, 86, "aqua", "cruiser", basket="wicker")


def upstairs(m):
    """A hammock across one corner, a table that is set for breakfast, and a flag."""
    with m.at(0, 0, UP):
        furniture_light.hammock(m, (-6.25, 7.15, 1.75), (-3.85, LINE, 1.75), .62, 1.15, "teal", "cream")
        furniture_light.round_table(m, 3.3, 8.1, 0, .4, .72, WHITE, "marble", "black", 3)
        for x, y, turn in ((2.55, 8.0, -95), (4.05, 8.15, 90)):
            furniture_light.chair(m, x, y, 0, turn, GREEN, "slats")
        with m.at(5.8, 7.4):
            gardens.potted(m, "bougainvillea", "glazed", tint="sky")
        with m.at(-1.6, 7.25):
            gardens.potted(m, "ti", "clay", plain=True)
        cloth.towel(m, 5.1, LINE, .97, 180, .7, .5, .42, tint="white", second="teal")
    lamps.ceiling_fan(m, 0, 8.15, TOP - .07, .3, .6, tint=WHITE, lights=True)
