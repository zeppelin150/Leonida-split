"""The arcade of La Caracola and the shops under it: square piers that stick up through a skirt of tiles, green iron on top, and at the cut corner the hotel's own door."""
import numpy as np

from parts import arcades, lamps, signs, signs_more, tops
from parts.arched import Arched
from parts.porch_more import ceiling
from parts.shopfront import Opening, front, glassdoor, shutter
from parts.wear import band, stain
from parts.mouldings import blocks
from shop.solids import box, floor, panel

from .lm_hotels_cara_plan import CEIL, EAST, FRONT, GREEN, LOBBY, LOW, NIB, REAR, SHOP, SHOPS, STYLE, TERRACE, TRIM, WALK, WALL, WAY, WEST
from .lm_hotels_kit import canopy, knob, ledge, wall

BEAM, HALF, THICK = 3.42, .3, .5                                         # the underside of the beams, half a pier's width, and how thick it is
LOBBYWOOD = "#6a3a22"
MITRE = .414                                                             # the tangent of half the turn at the cut corner


def street(m):
    ground(m)
    for k, n in enumerate((6, 1, 9)):
        arcade(m, WAY[k], WAY[k + 1], n, k)
    gate(m)
    hung(m)
    shops(m)
    side(m)
    corner(m)


def ground(m):
    """The pavement with its kerb, the boards overhead, the tiles of the terrace on top."""
    out = np.array(WAY, float) + [(.3, 0), (.3, .12), (.12, .3), (0, .3)]
    for k, (a, b) in enumerate(zip(out, out[1:])):
        floor(m, "paving", [a, b, SHOPS[k + 1], SHOPS[k]], WALK, cut=1.5, tint="#dccbb0")
        ceiling(m, [WAY[k], WAY[k + 1], SHOPS[k + 1], SHOPS[k]], CEIL, .65, tint="#d9e6df", turn=(90, 45, 0)[k])
        long = float(np.hypot(*(b - a)))
        with m.along(a, b):
            box(m, "stone", (-.06, -.14, -.6), (long + .06, .02, WALK + .012), bevel=.02, hide="b", cut=1.5, tint="#cfc4ae")
    a, b, c, d, e = (EAST - .45, REAR), (EAST - .45, FRONT - 3.2), (EAST - 3.2, FRONT - .45), (WEST, FRONT - .45), (LOBBY, SHOP)
    for p in ([a, b, e, (LOBBY, REAR)], [b, c, e], [c, d, (WEST, SHOP), e]):
        floor(m, "terracotta", p, TERRACE, cut=1.6)
    for _ in range(18):
        q, r = m.rnd(-19, 19), m.rnd(SHOP + .7, FRONT - .2)
        stain(m, m.pick(("blot", "oil", "mud")), q, r, m.rnd(.5, 1.5), m.rnd(.3, .8), m.rnd(.2, .5), WALK + .001, flat=True)


def arcade(m, a, b, n, k):
    """n bays from a to b: beams, the skirt of tiles between the piers, a low wall and a rail behind it."""
    long = float(np.hypot(*(np.asarray(b) - a)))
    xs = np.linspace(0, long, n + 1)
    with m.along(a, b):
        piers(m, xs, k)
        box(m, "stucco", (0, 0, BEAM), (long - .01 * (k == 2), .4, CEIL + .02), bevel=.01, hide="t", cut=1.6, tint=WALL)
        ledge(m, 0, long, BEAM + .02, .1, .03, "string", TRIM, ends=True)
        skirt(m, long, k)
        a0, a1 = (.01 if k == 0 else .2), long - (.02 if k == 2 else .2)       # at a corner the two runs stop inside the pier
        box(m, "stucco", (a0, .43, TERRACE - .3), (a1, .62, TERRACE + .12), bevel=.015, hide="", cut=2., tint=WALL)
        box(m, "stucco", (0, .34, CEIL), (long, .44, TERRACE - .28), bevel=0, hide="tb", cut=3., tint=WALL)
        if k != 1:
            cheek(m, -.006 if k == 0 else long - .02)
        ends = [0, *xs[1:-1], long]
        for p, q in zip(ends, ends[1:]):
            arcades.ironrail(m, (p + .3, .53), (q - .3, .53), TERRACE + .1, .82, GREEN, gap=.16, bay=1.5)


def skirt(m, long, k):
    """The slope of tiles over the walk, mitred with its neighbour at the cut corner."""
    c0, c1 = MITRE * (k > 0), MITRE * (k < 2)                          # at the cut corner the slopes of two runs meet
    rise = [(-.5 * c0, -.5, CEIL + .05), (long + .5 * c1, -.5, CEIL + .05), (long - .52 * c1, .52, TERRACE - .07), (.52 * c0, .52, TERRACE - .07)]
    tops.slope(m, STYLE, rise, 1.3, high=.12)          # boarded below all the way up: from the street one looks over the beam at it
    for p, q in ((rise[0], rise[3]), (rise[1], rise[2])) if k == 1 else ():
        tops.ridgetiles(m, np.array(p) + (0, 0, .02), np.array(q) + (0, 0, .02), "#cf9f88")
        knob(m, p, "#cf9f88")
    tops.tails(m, rise[0], rise[1], .88, .5, TRIM, gap=.8)


def cheek(m, x):
    """The open end of the skirt, closed with a cheek of plaster."""
    side = [[(x + dx, .44, CEIL - .1), (x + dx, -.5, CEIL - .1), (x + dx, -.5, CEIL + .2), (x + dx, .44, TERRACE)] for dx in (0, .03)]
    rim = [[side[0][i], side[0][j], side[1][j], side[1][i]][::-1] for i, j in ((0, 1), (1, 2), (2, 3))]
    m.quads("stucco", [side[0], side[1][::-1], *rim], tint=WALL)


def gate(m):
    """The end of the arcade to the yard: one more beam, and the rail of the terrace over it; and the end of the wall beside it, where that is higher than the terrace."""
    box(m, "stucco", (LOBBY - .03, REAR + .01, CEIL), (LOBBY + .004, REAR + .2, TERRACE + .54), bevel=0, hide="tbl", tint=WALL)
    long = EAST - LOBBY
    with m.along((LOBBY, REAR), (EAST, REAR)):
        box(m, "stucco", (0, 0, BEAM), (long - .42, .3, TERRACE + .12), bevel=.01, cut=1.6, hide="", tint=WALL)
        box(m, "smooth", (0, -.04, TERRACE + .1), (long - .5, .34, TERRACE + .17), bevel=.01, hide="lr", tint=TRIM)
        arcades.ironrail(m, (.05, .15), (long - .6, .15), TERRACE + .15, .78, GREEN, gap=.16, bay=1.5)


def hung(m):
    """Little boards on irons, square to the wall, for those who walk along under the arches and see no windows."""
    for line, x, text, tint in ((2, 5.35, "HUMO", "#3d2a20"), (2, 10.55, "BAR", "#2f6a63"), (2, 24.4, "HELADO", "#c9607a"), (0, 6.5, "CAFÉ", "#2f7f7a")):
        with m.along(SHOPS[line], SHOPS[line + 1]), m.at(x, -.75, 0, turn=90):
            signs.hanging(m, text, .85, .42, tint=tint, z=CEIL - .3, arm=False, drop=.3, plain=True)
    with m.along(SHOPS[2], SHOPS[3]):
        for x in (4.9, 14.45, 24.4):
            lamps.ceiling_fan(m, x, -1.9, CEIL, drop=.35, r=.7, light=False, plain=True, tint="#f4e9d6")
        for x in (10.55, 19.4, 29.6):
            lamps.globe(m, x, -1.9, CEIL, .13, 0, .28, lights=x < 20)


def pier(m, x):
    """A square pier from the pavement up through the tiles, with a stepped cap."""
    box(m, "stucco", (x - HALF, -.06, WALK - .02), (x + HALF, THICK, TERRACE + .28), bevel=.02, hide="bt", cut=1.5, tint=WALL)
    box(m, "stucco", (x - HALF - .035, -.095, WALK - .01), (x + HALF + .035, THICK + .03, WALK + .5), bevel=.02, hide="b", tint=LOW)
    box(m, "smooth", (x - HALF - .06, -.12, TERRACE + .24), (x + HALF + .06, THICK + .06, TERRACE + .36), bevel=.02, tint=TRIM)
    blocks(m, "smooth", (x - HALF + .04, .0, TERRACE + .36), (x + HALF - .04, THICK - .06, TERRACE + .5), "lrfkt", TRIM)
    band(m, "splash", x - HALF, x + HALF, WALK + .5, .5, .55, y=-.06)
    stain(m, m.pick(("drip", "moss", "soot")), x, TERRACE + .2, .5, 1.2, m.rnd(.2, .6), -.061)


def piers(m, xs, k):
    """The piers of one run. At a corner, where two runs meet, there is one for both, set halfway between the two ways."""
    for x in xs[1:-1]:
        pier(m, x)
    if k == 0:
        pier(m, HALF + .01)
    else:
        with m.at(turn=22.5), m.at(0, .1, 0):
            pier(m, 0)
    if k == 2:
        pier(m, xs[-1] - HALF - .01)


# the shops --------------------------------------------------------------------------------------------------------------------

def foot(m, long, doors):
    """The painted foot of the wall, between the openings that reach the ground: (middle, width) of each."""
    x = 0.
    for mid, w in [*sorted(doors), (long + 1, 2)]:
        if mid - w / 2 - x > .1:
            ledge(m, x, mid - w / 2, WALK, .22, .03, "foot", LOW, ends=True)
        x = mid + w / 2


def sign(m, x, text, tint, ink="cream", font="roman", w=3.2):
    """A painted board over a shop window, under its awning's foot."""
    with m.at(x, 0, 3.52):
        signs.board(m, text, w, .5, font=font, ink=ink, tint=tint, edge="line", solid=False, hold="wall", lift=-.24, age=.4, plain=True)


def shops(m):
    """Along the front, from the corner: cigars, three open arches of a bar, ices, pictures, and a shop that has been about to open for some time."""
    with m.along(SHOPS[1 + 1], SHOPS[3]):
        long = SHOPS[2][0] - WEST
        units = [(2.9, WALK, Opening(4.2, 2.85, front, door=.5, room="cigars", trim=LOBBYWOOD, tint="#3d2a20", goods=("carton", "jar"))),
                 (21.9, WALK, Opening(4.2, 2.85, front, door=1., room="icecream", trim="white", tint="#e58fa0", base="tiles")),
                 (27.0, WALK, Opening(4.2, 2.85, front, door=0., room="gallery", trim="charcoal", tint="#d8d2c4")),
                 (32.2, WALK, Opening(4.0, 2.85, front, door=.5, room="workshop", trim="grey", tint="#9a948a"))]
        units += [(x, WALK, arch()) for x in BARS]
        wall(m, long, -.1, CEIL, units, WALL, .35)
        foot(m, long, [(x, u.w + (.36 if x in BARS else 0)) for x, _, u in units])
        with m.at(32.2, 0, WALK):
            shutter(m, 4.0, 2.85, .62, "#8fa39a", out=.1)
        sign(m, 2.9, "HUMO Y MEMORIA", "#3d2a20", "#f0d48c"), sign(m, 21.9, "HELADOS LUCERO", "#e58fa0", "white", "script")
        sign(m, 27., "ARTE, MORE OR LESS", "#2b2f33", "white"), sign(m, 32.2, "OPENING SOON, 2019", "#b9b2a2", "#6b6459")
        for x, tint, second in ((2.9, "#5a2f26", None), (21.9, "#e58fa0", "white"), (27., "#33383c", None)):
            with m.at(x, 0, 3.24):
                canopy(m, 4.3, .8, .42, tint, second, stripes=14)
        for x, piece in ((30.0, "poster_music"), (34.6, "poster_regatta"), (19.5, "poster_marlin")):
            signs_more.notice(m, piece, x=x, z=1.7)


BARS = (8.6, 12.5, 16.4)


def arch():
    """One of the bar's three ways in. People stand under it, so its curve is cut finer than a plain one's."""
    u = Arched(3.1, 2.98, "open", wall=("stucco", WALL), case="band", trim=TRIM, wide=.17, key=True, deep=.34, through=True, plain=True)
    u.steps = 18
    return u


def side(m):
    """To the main street: a café, a shop of things that say where one has been, and two windows of the lobby."""
    with m.along(SHOPS[0], SHOPS[1]):
        long = SHOPS[1][1] - REAR
        units = [(3.3, WALK, Opening(4.6, 2.85, front, door=.5, double=True, room="cafe", trim="teal", tint="#2f7f7a", base="tiles")),
                 (9.4, WALK, Opening(4.8, 2.85, front, door=1., room="gallery", trim="white", tint="#e7b04a", goods=("shirts", "sunhat", "shirts"))),
                 (14.6, WALK + .5, Arched(1.8, 2.7, "sash", panes=(2, 3), room="lobby", wall=("stucco", WALL), trim=TRIM, wide=.15, key=True, plain=True)),
                 (18.4, WALK + .5, Arched(1.8, 2.7, "sash", panes=(2, 3), room="lobby", wall=("stucco", WALL), trim=TRIM, wide=.15, key=True, plain=True))]
        wall(m, long, -.1, CEIL, units, WALL, .35)
        foot(m, long, [(3.3, 4.6), (9.4, 4.8)])
        sign(m, 3.3, "CAFÉ DEL CARACOL", "#2f7f7a"), sign(m, 9.4, "I WAS HERE TOO", "#d9992f", "white", "slab")
        for x, tint, second in ((3.3, "#2f7f7a", "white"), (9.4, "#d9992f", "white")):
            with m.at(x, 0, 3.24):
                canopy(m, 4.7, .8, .42, tint, second, stripes=14)
        with m.at(20.45, 0, 1.62):
            signs.lettered(m, (("TALLEST IN TOWN", "roman", "#3a2a18", 0, .13, .5, .07), ("SINCE 1926", "roman", "#3a2a18", 0, .03, .36, .05),
                               ("The town was not asked.", "roman", "#3a2a18", 0, -.07, .48, .04), ("Neither were the stairs.", "roman", "#3a2a18", 0, -.14, .48, .04)), .6, .42, tint="#b08d4a", stuff="brass")
        for x in (.45, 6.3, 12.6, 16.5):
            lamps.coach_lantern(m, x, 0, 2.5, lights=False)
        for x in (6.3, 14.6):
            lamps.globe(m, x, -1.8, CEIL, .13, 0, .28)


# the corner -------------------------------------------------------------------------------------------------------------------

def corner(m):
    """Two glass doors under the tower's corner, and on the beam before them the green sign everybody is photographed with."""
    long = NIB * 2 ** .5
    with m.along(SHOPS[1], SHOPS[2]):
        wall(m, long, -.1, CEIL, [(long / 2, WALK, Opening(2.4, 3., glassdoor, double=True, room="lobby", trim=LOBBYWOOD, riser=.5))], WALL, .1)
        for s in (-1, 1):
            lamps.coach_lantern(m, long / 2 + s * 1.48, 0, 2.15, .38)
        box(m, "rubber", (long / 2 - 1., -1.25, WALK + .001), (long / 2 + 1., -.2, WALK + .018), bevel=.005, hide="b", tint="#2c6350")
        with m.at(long / 2, -.55, CEIL):
            lamps.spanish_lantern(m, 0, 0, 0, .55, 1.15)
    x0, y0 = WAY[1]
    wide = float(np.hypot(*(np.asarray(WAY[2]) - WAY[1])))
    with m.along(WAY[1], WAY[2]), m.at(wide / 2, -.53, 0):
        rim = np.array([(-1.62, 3.0), (1.62, 3.0), (1.62, 3.72), (1.3, 3.95), (.5, 4.08), (-.5, 4.08), (-1.3, 3.95), (-1.62, 3.72)])
        for y, flip in ((-.05, False), (.05, True)):
            with m.at(0, y, 0):
                panel(m, "gloss", rim, flip=flip, cut=3., tint=GREEN)
        edge = np.vstack([rim, rim[:1]])
        m.grid("gloss", np.stack([np.column_stack([edge[:, 0], np.full(len(edge), y), edge[:, 1]]) for y in (.05, -.05)]), tint="#d9b45c")
        signs.raised(m, "HOTEL", .24, 0, 3.78, "roman", "#f2e3b8", fit=(.95, .2), deep=.02, off=.051, rust=0)
        signs.raised(m, "La Caracola", .5, 0, 3.36, "script", "#f2e3b8", fit=(2.7, .5), deep=.03, off=.051, rust=0)
        for s in (-1, 1):
            box(m, "iron", (s * 1.3 - .02, -.02, 4.), (s * 1.3 + .02, .53, 4.04), bevel=0, tint="#26332e")
