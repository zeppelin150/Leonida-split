"""What people take into the water: kayaks, paddle boards, surfboards, paddles, floats and rings, masks and fins, and the shower that rinses the salt off.

Boards and boats lie along y with the bow to +y, their bottom near z = 0; stand them up or hang them with m.at(tip=...).
"""
import math

import numpy as np

from parts import cloth, fittings, marine, props  # noqa: F401  marine brings the gelcoat of boats and the smoked glass, props the glass of bottles
from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import circle
from shop.solids import beam, box, lathe, plate, rod, sweep, tube


def _net(long, half, n, blunt):
    """Places over a board: how far along (-1 to 1), how far across (-1 to 1), and its half width there. More rows near the ends, where it narrows."""
    s = np.sin(np.linspace(-math.pi / 2, math.pi / 2, n[0]))
    s, t = np.meshgrid(s, np.linspace(-1, 1, n[1]), indexing="ij")
    stern, bow = blunt
    wide = half * np.where(s < 0, (1 - np.abs(s) ** stern), (1 - np.abs(s) ** bow)).clip(0) ** .62                        # none at the very ends, where deck and bottom meet
    return s, t, wide


def shaped(m, long=3.2, half=.4, thick=.11, rocker=.1, paint=None, under="white", n=(24, 9), blunt=(3.4, 2.4), sink=None, stuff="gelcoat", belly=.5):
    """A board or a boat: a crowned deck over a rounded bottom. paint(s, t) gives the deck's colours, sink(s, t) how far it is hollowed out, in metres; s runs
    from -1 at the stern to 1 at the bow, t across from left to right. 24 by 9 corners: 640 triangles."""
    s, t, wide = _net(long, half, n, blunt)
    y, bend = s * long / 2, rocker * np.abs(s) ** 2.6
    edge = thick * .55 + bend
    deck = edge + thick * .45 * (1 - t ** 2) * (1 - np.abs(s) ** 6) - (0 if sink is None else sink(s, t))
    tone = np.broadcast_to(light("white") if paint is None else paint(s, t), (*s.shape, 3))
    m.grid(stuff, np.stack([t * wide, y, deck], -1), tint=tone.reshape(-1, 3))
    keel = bend + edge * 0 + thick * .55 * np.abs(t) ** (1 / max(belly, .05) + 1)
    m.grid(stuff, np.stack([t * wide, y, keel], -1)[:, ::-1], tint=under)


def _well(s, t, at, long, wide, deep):
    """A hollow with soft sides in a deck."""
    rim = lambda d: 1 / (1 + np.exp(np.clip(d * 26, -40, 40)))
    return deep * rim(np.abs(s - at) - long) * rim(np.abs(t) - wide)


def kayak(m, long=3.5, tint="yellow", second="orange", seats=1, plain=False):
    """A sit-on-top kayak with moulded wells, a strap seat, a hatch and a cord over the stern. 1,000 triangles, plain 700."""
    spots = {1: (-.12,), 2: (-.36, .24)}[seats]
    sink = lambda s, t: sum(_well(s, t, at, .15, .62, .13) + _well(s, t, at + .29, .1, .5, .08) for at in spots) + _well(s, t, -.7, .12, .6, .07)
    a, b = light(tint), light(second)
    fade = lambda s, t: a + (b - a) * (1 / (1 + np.exp(-(np.abs(s) - .55) * 9 + 3 * np.sin(t * 5 + s * 9) * .25)))[..., None]
    shaped(m, long, .38, .3, .16, fade, tint, (22, 11) if plain else (28, 11), (2.2, 2.), sink, "plastic", .45)
    for at in spots:
        y = (at - .13) * long / 2
        with m.at(0, y, .24, tip=27):
            box(m, "canvas", (-.21, -.025, 0), (.21, .025, .3), bevel=.02, tint="charcoal")
    lathe(m, "plastic", [(.11, .27), (.11, .285), (.09, .295), (0, .295)], 0, .62 * long / 2, .0, 12, tint="charcoal")
    for s in (-1, 1):
        y = s * long * .485
        fittings.rope(m, [(-.05, y - s * .08, .3), (-.06, y, .36), (.06, y, .36), (.05, y - s * .08, .3)], .009, 5, tint="charcoal")


def paddle(m, a=(0, -1.1, 0), b=(0, 1.1, 0), tint="charcoal", blade="yellow", both=True):
    """A kayak's paddle from tip to tip, or with both=False a paddle board's: a handle at a and one blade at b. 130 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, long = unit(b - a), math.dist(a, b)
    side = unit(np.cross(way, (0, 0, 1) if abs(way[2]) < .9 else (0, 1, 0)))
    with m.facing(a, side, way):
        rod(m, "plastic", (0, .1, 0), (0, long - .1, 0), .015, 6, tint=tint)
        for base, s in ((long, 1),) + (((0, -1),) if both else ()):
            leaf = [(-.02, -.5), (.02, -.5), (.085, -.34), (.095, -.1), (.05, 0), (-.05, 0), (-.095, -.1), (-.085, -.34)]
            with m.at(0, base, 0, turn=0 if s > 0 else 180, tip=90):
                with m.at(0, 0, 0, tip=180):
                    plate(m, "plastic", np.array(leaf), .012, y=-.006, tint=blade)
        if not both:
            rod(m, "plastic", (-.06, .08, 0), (.06, .08, 0), .016, 6, tint=tint)


def rays(a, b, count=5):
    """Stripes along a board, turn about. Colours lie on the corners of the net, so lines along it come out sharp and slanting ones don't."""
    return lambda s, t: np.where((np.round((t + 1) * (count - 1) / 2) % 2 > 0)[..., None], light(a), light(b))


def bands(*paints):
    """Colours across a board from stern to bow, like an old postcard's sunset."""
    def paint(s, t):
        k = np.clip(((s + 1) / 2 * len(paints)).astype(int), 0, len(paints) - 1)
        return np.array([light(p) for p in paints])[k]
    return paint


def racer(ground, line, second=None):
    """One broad stripe down the middle with a thin one on either side."""
    def paint(s, t):
        far = np.abs(t)
        out = np.where((far < .2)[..., None], light(line), light(ground))
        return np.where(((far > .36) & (far < .55))[..., None], light(second or line), out)
    return paint


def halves(a, b, wave=.25):
    """Two colours that meet in a wave."""
    return lambda s, t: np.where((s + wave * np.sin(t * 3.2) > .08)[..., None], light(a), light(b))


def surfboard(m, long=2.1, paint=None, under="white", half=.27, n=(22, 11)):
    """A longboard lying on its bottom, with a wooden stringer down its deck and a fin. 860 triangles."""
    shaped(m, long, half, .075, .11, paint or racer("cream", "coral"), under, n, (3.2, 2.3), belly=.3)
    with m.at(0, -long / 2 + .28, .01, turn=90):
        plate(m, "gelcoat", [(-.07, 0), (.08, 0), (.0, -.18), (-.08, -.2)][::-1], .01, y=-.005, tint="charcoal")


# floats --------------------------------------------------------------------------------------------------------------

def hoop_of(m, r=.42, fat=.12, tints=("coral", "white"), parts=8, seg=8, stuff="plastic"):
    """A swimming ring lying at z = 0, in two colours by turns. 40 triangles for each part."""
    a = np.linspace(0, 2 * math.pi, seg + 1)
    shape = [(r + fat * math.cos(t), fat + fat * math.sin(t)) for t in a]
    for k in range(parts):
        lathe(m, stuff, shape, seg=max(1, round(18 / parts)), limit=80, first=k * 360 / parts, sweep=360 / parts, tint=tints[k % len(tints)])


def flamingo(m, size=1., tint="pink", dark="conch"):
    """A flamingo to lie on in the water: a fat ring, a neck like a question mark, wings. Looks to +y. 1,000 triangles."""
    with m.at(size=size):
        hoop_of(m, .5, .19, (tint,), 1, 9)
        bow = [(.0, .5, .3), (0, .66, .52), (0, .62, .86), (0, .46, 1.12), (0, .5, 1.36), (0, .68, 1.46), (0, .84, 1.4)]
        tube(m, "plastic", fittings.bend(bow, .09, 2), np.interp(np.linspace(0, 1, 17), (0, .2, .6, .8, 1), (.17, .13, .09, .1, .105)), 9, tint=tint)
        for s in (-1, 1):
            with m.at(s * .1, .8, 1.47):
                lathe(m, "plastic", [(0, -.02), (.02, 0), (0, .02)], seg=6, limit=90, tint="black")
        lathe_y(m, [(.1, 0), (.085, .07), (.055, .13), (0, .13)], (0, .83, 1.4), -12, "white")
        lathe_y(m, [(.056, 0), (.045, .06), (.02, .12), (0, .14)], (0, .955, 1.375), -42, "black")
        for s in (-1, 1):
            _wing(m, s, dark)
        with m.at(0, -.66, .3, tip=-48):
            lathe(m, "plastic", [(.0, -.1), (.17, 0), (.2, .12), (.11, .3), (0, .4)], seg=9, limit=80, tint=dark)


def duck(m, size=1., tint="yellow", bill="orange"):
    """A fat yellow duck to ride on in the water, looking to +y. 700 triangles."""
    with m.at(size=size):
        hoop_of(m, .46, .2, (tint,), 1, 9)
        tube(m, "plastic", [(0, .42, .28), (0, .47, .5), (0, .46, .7)], np.array([.2, .17, .16]), 10, tint=tint)
        a = np.linspace(-math.pi / 2, math.pi / 2, 8)
        lathe(m, "plastic", [(.27 * math.cos(t) + 1e-3, .25 * math.sin(t)) for t in a], 0, .5, .88, 12, limit=80, tint=tint)
        for dip, long in ((-16, .2), (12, .14)):
            lathe_y(m, [(.09, 0), (.1, .07), (.06, long * .8), (0, long)], (0, .7, .84 if dip < 0 else .8), dip, bill)
        for s in (-1, 1):
            lathe(m, "plastic", [(0, -.035), (.035, 0), (0, .035)], s * .15, .67, .96, 7, limit=90, tint="black")
            _wing(m, s, tint)
        with m.at(0, -.6, .32, tip=-40):
            lathe(m, "plastic", [(0, -.1), (.15, 0), (.12, .16), (0, .3)], seg=8, limit=80, tint=tint)


def slide(m, x=0., y0=0., z0=2.7, y1=-4.1, z1=.45, tint="yellow", legs="aqua"):
    """A plastic slide from a little tower at y0, z0 down to the water at y1, z1 (it runs to -y), on two hoops of pipe. 420 triangles."""
    shape = [(-.34, .25), (-.37, .24), (-.35, .0), (-.24, -.06), (.24, -.06), (.35, .0), (.37, .24), (.34, .25), (.3, .07), (.2, .0), (-.2, .0), (-.3, .07)]
    way = [(y0, z0), (y0 - .35, z0 - .05), (y0 - .7, z0 - .24), (y1 + 1.1, z1 + .34), (y1 + .5, z1 + .06), (y1, z1)]
    sweep(m, "plastic", shape, [(x, y, z) for y, z in way], smooth=True, limit=60, cut=1.5, tint=tint)
    for y, z, low in ((y1 + .55, z1 + .0, -5.5), ((y0 + y1) / 2, (z0 + z1) / 2 + .1, -5.5)):
        for s in (-1, 1):
            rod(m, "steel", (x + s * .4, y, low), (x + s * .4, y, z + .1), .03, 7, tint=legs)
        rod(m, "steel", (x - .4, y, z - .1), (x + .4, y, z - .1), .025, 6, tint=legs)


def tower(m, x=0., y=0., w=.84, d=.8, floor=1.1, tint="aqua", rail="yellow", deck=1.6):
    """The platform a slide starts from, with a ladder on its +y side. y is the middle of the platform. 500 triangles."""
    z = deck + floor
    for sx in (-1, 1):
        for sy in (-1, 1):
            beam(m, "gloss", (x + sx * w / 2, y + sy * d / 2, deck - .1), (x + sx * w / 2, y + sy * d / 2, z + .95), .07, .07, up=(0, 1, 0), bevel=.008, tint=tint)
        for up in (.45, .88):
            rod(m, "gloss", (x + sx * w / 2, y - d / 2, z + up), (x + sx * w / 2, y + d / 2, z + up), .022, 6, tint=rail)
        beam(m, "gloss", (x + sx * (w / 2 - .09), y + d / 2 + .48, deck), (x + sx * (w / 2 - .09), y + d / 2 + .02, z + .02), .05, .1, bevel=.006, tint=tint)
    box(m, "gloss", (x - w / 2, y - d / 2, z - .05), (x + w / 2, y + d / 2, z), bevel=.006, tint=rail)
    for k in range(1, 5):
        t = k / 5
        beam(m, "gloss", (x - w / 2 + .1, y + d / 2 + .48 - .46 * t, deck + floor * t), (x + w / 2 - .1, y + d / 2 + .48 - .46 * t, deck + floor * t), .1, .035, bevel=.005, tint=rail)


def lathe_y(m, profile, at, dip, tint, stuff="plastic", seg=8):
    """A turned piece that points along +y and down by dip degrees."""
    with m.at(*at, tip=-90 + dip):
        lathe(m, stuff, profile, seg=seg, limit=80, tint=tint)


def _wing(m, side, tint):
    """A flat wing of blown plastic lying along a float's flank."""
    shape = np.array([(-.42, 0), (.3, -.06), (.36, .1), (.16, .24), (-.1, .3), (-.34, .4), (-.52, .3)])
    with m.at(side * .47, 0, .3, turn=90, tip=42 * side):
        plate(m, "plastic", shape, .08, y=-.04, limit=60, tint=tint)


def mask(m, tint="aqua", lens="#1d262b"):
    """A diving mask with its snorkel, hanging from its strap at z = 0. 130 triangles."""
    box(m, "gelcoat", (-.085, -.075, -.2), (.085, -.015, -.1), bevel=.02, tint=tint)
    box(m, "gelcoat", (-.07, -.08, -.187), (.07, -.07, -.115), bevel=0, hide="f", tint=lens)
    fittings.rope(m, [(-.08, -.03, -.15), (-.03, -.02, -.03), (0, -.012, 0), (.03, -.02, -.03), (.08, -.03, -.15)], .006, 4, tint="black")
    tube(m, "gelcoat", [(.1, -.04, .16), (.1, -.04, -.18), (.07, -.05, -.24), (.02, -.06, -.23)], .011, 5, tint=tint)


def fins(m, tint="aqua", foot="charcoal"):
    """A pair of fins hanging by their heels from z = 0. 110 triangles."""
    for s in (-1, 1):
        with m.at(s * .1, -.03, 0, lean=s * 4):
            plate(m, "plastic", [(-.045, -.02), (-.05, -.25), (-.095, -.62), (.095, -.62), (.05, -.25), (.045, -.02)], .014, y=-.02, tint=tint)
            box(m, "plastic", (-.045, -.06, -.25), (.045, -.005, -.02), bevel=.02, tint=foot)


# the shower ----------------------------------------------------------------------------------------------------------

def shower(m, high=2.15, kind="post", tint=None, tray=True, paint=None):
    """An outdoor shower: a riser with a wide rose, a tap, a foot tap, on a timber post, on a painted surfboard stood on end, or free as a bent pipe. It stands
    with its back to +y. tray puts slats under the feet. 600 triangles, with a board 1,400."""
    if kind == "post":
        beam(m, "dock" if tint is None else "gloss", (0, .09, 0), (0, .09, high - .02), .13, .07, up=(0, 1, 0), bevel=.01, tint=tint)
    elif kind == "board":
        with m.at(0, .13, 1.16, tip=90):
            with m.at(0, 0, 0, lean=180):
                surfboard(m, 2.3, paint, n=(14, 9))
        beam(m, "dock", (0, .2, 0), (0, .2, 1.5), .1, .06, up=(0, 1, 0), bevel=.008)
    path = [(0, .03, .25), (0, .03, high + .06), (0, -.42, high + .06), (0, -.42, high - .04)]
    tube(m, "chrome", fittings.bend(path, .1, 3), .0125, 7, tint="silver")
    lathe(m, "chrome", [(0, -.03), (.11, -.03), (.115, -.02), (.03, .015), (.02, .05)], 0, -.42, high - .05, 14, tint="silver")
    for z in (.45, 1.05, high - .15):
        box(m, "chrome", (-.03, .018, z - .012), (.03, .06, z + .012), bevel=.003, tint="silver")
    lathe_y(m, [(.03, 0), (.03, .03), (.012, .035), (.012, .06), (.035, .065), (.035, .08), (0, .085)], (0, .03, 1.05), 180, "silver", "chrome")
    if tray:
        for x in np.linspace(-.36, .36, 8):
            beam(m, "dock", (x, -.82, .035), (x, -.06, .035), .075, .025, bevel=.004, vary=.08)
        for y in (-.7, -.18):
            beam(m, "dock", (-.4, y, .012), (.4, y, .012), .05, .024, bevel=0)


def towel_pegs(m, n=3, gap=.2, wide=.7, tint="white"):
    """A board with pegs on a wall, its middle at 0, 0."""
    beam(m, "gloss", (-wide / 2, -.012, 0), (wide / 2, -.012, 0), .09, .024, up=(0, -1, 0), bevel=.005, hide="b", tint=tint)
    for k in range(n):
        x = (k - (n - 1) / 2) * gap
        rod(m, "varnish", (x, -.02, -.005), (x, -.1, .02), .011, 6)


def disc(m, stuff, r, z, seg=14, **look):
    """A flat round piece facing up."""
    p = np.column_stack([circle(r, seg), np.full(seg, z)])
    m.put(stuff, np.concatenate([[(0, 0, z)], p]), [(0, k + 1, (k + 1) % seg + 1) for k in range(seg)], np.repeat([(0, 0, 1.)], seg + 1, 0), **look)


def daybed(m, x=0., y=0., z=0., turn=0., w=1.9, d=1.6, wood=("varnish", "#c08a5a"), pad="white", cushions=("orange", "white", "charcoal"), high=.3):
    """A low platform with a thick mattress and cushions along its back, which is at -y. 700 triangles."""
    stuff, tint = wood
    with m.at(x, y, z, turn):
        for sx in (-1, 1):
            for sy in (-1, 1):
                box(m, stuff, (sx * (w / 2 - .12) - .05, sy * (d / 2 - .12) - .05, 0), (sx * (w / 2 - .12) + .05, sy * (d / 2 - .12) + .05, high - .1), bevel=0, hide="tb", tint=tint)
        box(m, stuff, (-w / 2, -d / 2, high - .1), (w / 2, d / 2, high), bevel=.008, tint=tint)
        box(m, "canvas", (-w / 2 + .04, -d / 2 + .04, high), (w / 2 - .04, d / 2 - .04, high + .17), bevel=.04, cut=.5, hide="b", tint=pad)
        for k, paint in enumerate(cushions):
            at = (k - (len(cushions) - 1) / 2) * w / len(cushions) * .95
            cloth.cushion(m, at, -d / 2 + .26, high + .36, w / len(cushions) * .95, .46, .17, tint=paint, turn=m.rnd(-6, 6), tip=-62)


def egg_chair(m, x=0., y=0., z=0., turn=0., top=2.6, tint="#d9b98a", pad="orange"):
    """A woven chair like half an egg, hung from above, open to +y; its seat .45 over z, its chain up to top. 640 triangles."""
    a = np.linspace(-80, 62, 9) * math.pi / 180
    shape = [(.06 + .47 * math.cos(t) ** .8 * (1 if t < 0 else 1 - .25 * t), .98 + .62 * math.sin(t)) for t in a]
    with m.at(x, y, z, turn):
        for side, near in ((1, 1.), (-1, .975)):
            lathe(m, "wicker", [(r * near, h) for r, h in shape[::side]], seg=16, limit=80, first=142, sweep=256, tint=tint)
        for s in (-1, 1):
            b = math.radians(90 + s * 52)
            tube(m, "varnish", [(r * math.cos(b), r * math.sin(b), h) for r, h in shape], .016, 6, tint=tint)
        r, h = shape[-1]
        tube(m, "wicker", [(r * .99 * math.cos(b), r * .99 * math.sin(b), h) for b in np.radians(np.linspace(142, 398, 9))], .013, 5, tint=tint)      # the rim, where the two skins meet
        rod(m, "chrome", (0, -.05, 1.56), (0, 0, top), .01, 6, end="none", tint="silver")
        cloth.cushion(m, 0, .02, .52, .72, .66, .2, tint=pad, soft=.8), cloth.cushion(m, 0, -.22, .86, .6, .5, .16, tint=pad, tip=-68)


def bath(m, x=0., y=0., z=0., turn=0., long=1.75, wide=.82, high=.58, tint="white"):
    """A bathtub that stands free, oval, its rim rolled. 360 triangles."""
    rows = [(.72, 0), (.84, .06), (.95, .3), (1., high - .03), (1.02, high), (.97, high + .008), (.9, high - .05), (.8, .2), (.66, .1), (.0, .09)]
    a = np.linspace(0, 2 * math.pi, 21)
    with m.at(x, y, z, turn):
        m.grid("gelcoat", [np.column_stack([r * long / 2 * np.cos(a), r * wide / 2 * np.sin(a), np.full(len(a), h)]) for r, h in rows], tint=tint)


def bucket(m, glasses=2, tint="silver", ice=True):
    """A wine cooler with a bottle in it and glasses beside it. 330 triangles."""
    lathe(m, "chrome", [(.075, 0), (.08, .01), (.105, .19), (.112, .2), (.104, .2), (.095, .15)], seg=14, limit=50, tint=tint)
    if ice:
        disc(m, "plastic", .097, .155, 12, tint="#d9e6ea")
    with m.at(.01, 0, .1, tip=12, lean=14):
        lathe(m, "plastic", [(.043, 0), (.043, .13), (.03, .18), (.015, .22), (.014, .27), (0, .27)], seg=9, limit=60, tint="#24432c")
        lathe(m, "chrome", [(.0155, .2), (.0165, .275), (0, .28)], seg=8, limit=60, tint="gold")
    for k in range(glasses):
        x, y = .2 + .1 * k, -.05 + .1 * (k % 2)
        lathe(m, "glass", [(.032, 0), (.006, .008), (.005, .09), (.026, .12), (.03, .19)], x, y, 0, 9, limit=60, tint="clean", fade=.4)


def strap(m, a, b, wide=.04, tint="charcoal"):
    """A flat strap pulled tight from a to b."""
    beam(m, "canvas", a, b, wide, .004, bevel=0, end="none", tint=tint)
