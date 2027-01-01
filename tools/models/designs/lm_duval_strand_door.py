"""The Stranded at the height of your eyes: four pairs of glass doors between piers with cut corners, leaves and berries running up them, posters in bright
frames, and in the middle the little eight-sided house where the tickets came from. Its sign says five minutes and is from 1987.

In the frame of the front: u to the right, the street at -y.
"""
import numpy as np

from parts import mouldings, props, signs_more
from parts.wear import band, patches, stain
from shop import letters as writing
from shop.letters import lay, moved
from shop.solids import box, floor, lathe, panel, rod, sweep, tube

from .lm_duval_bits import gas, newsbox, showcase, upright, walls
from .lm_duval_strand import HALF, SOFFIT, WHITE, garland
from .lm_duval_things import bicycle, queue_rope, rolls

FLOOR, PAVE, KERB = .12, .1, -1.5                                   # the lobby, the pavement, where the lot ends
INNER, OUTER, INSIDE = 1.2, .8, 1.34                                # the planes of the doors, the inner face of the wall between them
LOW, HIGH, OCHRE = "#e2c67c", "#f3ecd6", "#b5842a"
MARBLE = "#7d4a42"
RAIL = 1.3                                                          # where the yellow changes


def lobby(m):
    """Everything under the canopy."""
    ground(m)
    for s in (1, -1):
        with m.at(mirror=s < 0):
            pier(m, [(2.85, INSIDE), (2.85, -.18), (3.01, -.34), (4.44, -.34), (4.6, -.18), (4.6, INSIDE)], (1, 3), (3.725, .5))
            pier(m, [(6.85, 1.), (6.85, .02), (7.01, -.14), (HALF, -.14)], (1,), (7.41, .31))
    walls(m, [(-.8, INNER), (.8, INNER)], [(FLOOR - .03, SOFFIT + .02, "stucco", HIGH)])
    for x, y, w, turns, card in ((1.83, INNER, 2.075, (0, 0), "open"), (-1.83, INNER, 2.075, (0, 74), "notice"), (5.73, OUTER, 2.275, (0, 0), None), (-5.73, OUTER, 2.275, (68, 0), "open")):
        doors(m, x, y, w, turns, card)
    with m.at(0, .55, 0):
        booth(m)
    posters(m)
    odds(m)


# under your feet ----------------------------------------------------------------------------------------------------------

def level(z):
    """Flat shapes laid on a floor, their upper side towards the building."""
    return lambda q: (np.stack([q[:, 0], q[:, 1], np.full(len(q), z)], -1), np.repeat([[0, 0, 1.]], len(q), 0))


def ground(m):
    """Slabs along the street, and a marble floor with brass lines, a sun in front of the ticket window and the name, for people who look down."""
    floor(m, "paving", [(-8., KERB + .2), (8., KERB + .2), (8., -.62), (-8., -.62)], PAVE, cut=.7, tint="#bdb7a9")
    box(m, "concrete", (-8., KERB, -.6), (8., KERB + .21, PAVE + .002), bevel=.015, cut=1.2, hide="bf", tint="#c9c6bd")
    edges(m)
    a = np.linspace(0, 2 * np.pi, 49)[:-1]
    rays = np.where(np.arange(48) % 2, .62, 1.)
    sun = lambda r: np.stack([np.cos(a) * rays * r, -.02 + np.sin(a) * rays * r * .62], -1)
    disc = lambda r: np.stack([np.cos(a[::2]) * r, -.02 + np.sin(a[::2]) * r * .62], -1)
    field = lambda by: np.array([(by - 7.3, -.62 + by), (7.3 - by, -.62 + by), (7.3 - by, 1.45 - by), (by - 7.3, 1.45 - by)])
    name = moved(lay("STRANDED", "slab", fit=(2.3, .26), space=.12, fine=.02), 3.72, -.48)
    cuts = [[(x, -2), (x, 2)] for x in np.arange(-6.4, 6.5, .8)] + [[(-8, .4), (8, .4)]]
    writing.flat(m, "marble", [(MARBLE, [[field(0.)]]), ("#c9a13d", [[field(.1)]]), ("#d9cbb0", [[field(.115)]]), ("#c9a13d", [[sun(1.3)]]), (MARBLE, [[sun(1.24)]]), ("#d9cbb0", [[disc(.62)]])], over=level(FLOOR), cuts=cuts)
    writing.flat(m, "brass", [("gold", name), ("gold", [[q - (7.44, 0) for q in word] for word in name])], over=level(FLOOR + .003))
    box(m, "marble", (-7.3, -.66, 0), (7.3, -.61, FLOOR - .003), bevel=.006, cut=1.2, hide="bf", tint=MARBLE)
    for _ in range(26):
        x, y = m.rnd(-7.6, 7.6), m.rnd(KERB + .2, .9)
        stain(m, m.pick(("blot", "mud", "blot", "oil")), x, y, m.rnd(.3, 1.3), m.rnd(.25, .7), m.rnd(.3, .7), (PAVE if y < -.66 else FLOOR) + .005, flat=True)


def edges(m):
    """The cut ends of the slabs and the marble, which one sees from the alleys on either side."""
    for s in (-1, 1):
        with m.at(mirror=s < 0):
            for stuff, x, y0, y1, z0, z1, tint in (("concrete", 8., KERB + .2, -.9, -.6, PAVE, "#a39d90"), ("concrete", 8., -.9, -.62, .03, PAVE, "#a39d90"), ("marble", 7.3, -.64, -.1, .03, FLOOR, MARBLE)):
                m.quads(stuff, [[(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)]], tint=tint)
            m.quads("concrete", [[(8., -.62, .03), (7.3, -.62, .03), (7.3, -.62, PAVE), (8., -.62, PAVE)]], tint="#a39d90")


# the piers ------------------------------------------------------------------------------------------------------------------

def pier(m, path, cut, case):
    """One pier: marble at its foot, two yellows, a gilt line between them that stops at the poster, and a strip of leaves up each cut corner. cut: which legs of
    the path those are. case: the middle of the poster on the third leg and half its width."""
    (mid, half), y = case, path[2][1]
    walls(m, path, [(FLOOR - .04, .42, "marble", MARBLE), (.42, RAIL, "stucco", LOW), (RAIL, SOFFIT + .02, "stucco", HIGH)])
    mouldings.moulding(m, path, "string", .41, .025, .05, stuff="marble", tint=MARBLE, joint=0, ends=True)
    for part in (path[:3] + [(mid - half, y)], [(mid + half, y)] + path[3:]):
        mouldings.moulding(m, part, "string", RAIL - .03, .03, .06, stuff="gloss", tint=OCHRE, joint=0, ends=True)
    for k, (a, b) in enumerate(zip(path, path[1:])):
        long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
        with m.along(a, b):
            if k in cut:
                strip(m, long)
            elif long > .5:
                band(m, "splash", 0, long, FLOOR, .5, .7), band(m, "streaks", 0, long, SOFFIT, .9, .4)


def strip(m, long):
    """Plaster leaves between two gilt beads, from the line round the pier to the lamps."""
    x, half = long / 2, long * .42
    panel(m, "gloss", [(x - half, RAIL + .03), (x + half, RAIL + .03), (x + half, SOFFIT), (x - half, SOFFIT)], y=-.008, cut=9., tint="#eee3b8")
    for s in (-1, 1):
        rod(m, "gloss", (x + s * half, -.008, RAIL + .03), (x + s * half, -.008, SOFFIT), .012, 5, end="none", tint=OCHRE)
    garland(m, np.array([(x, RAIL + .08), (x, SOFFIT - .02)]), -.009, long * .74, .19)


# doors ------------------------------------------------------------------------------------------------------------------------

def doors(m, x, y, w, turns, card):
    """A pair of white doors with brass on them, and a dark light above with a fringe of blue glass. turns: how far each stands open. 1,000 triangles."""
    head, half = 2.44, w / 2
    with m.at(x, y, 0):
        for s in (-1, 1):
            a, b = sorted((s * half, s * (half - .09)))
            box(m, "gloss", (a, -.05, FLOOR), (b, .146 if y == INNER else .136, SOFFIT), bevel=.008, hide="bt", tint=WHITE)          # out past the wall beside it, inside as well
        for z0, z1 in ((head, head + .1), (SOFFIT - .1, SOFFIT)):
            box(m, "gloss", (.09 - half, -.045, z0), (half - .09, .13, z1), bevel=.008, hide="lr", tint=WHITE)
        m.quads("gloss", [[(.09 - half, .03, head + .1), (half - .09, .03, head + .1), (half - .09, .03, SOFFIT - .1), (.09 - half, .03, SOFFIT - .1)]], tint="#121c29")
        fringe(m, .09 - half, half - .09, SOFFIT - .1)
        m.quads("gloss", [[(half - .09, .034, head + .1), (.09 - half, .034, head + .1), (.09 - half, .034, SOFFIT - .1), (half - .09, .034, SOFFIT - .1)]], tint="#26323f")
        box(m, "brass", (.09 - half, -.02, FLOOR), (half - .09, .12, FLOOR + .014), bevel=.004, hide="b", tint="gold")
        for s, turn in zip((-1, 1), turns):
            with m.at(s * (half - .092), .03, FLOOR + .022, turn=-s * turn, mirror=s > 0):
                leaf(m, half - .095, head - FLOOR - .03)
        if card:
            with m.at(.092 - half, .03, 0, turn=turns[0]):           # on the glass of the first leaf, wherever that stands
                signs_more.notice(m, card, half / 2 - .122, 1.62, .26, hold="stuck", lean=0., y=-.0025)
                _, wide, tall, _ = signs_more.place(card)            # its other side, which one sees through the glass: as large as the card
                a, b, up = half / 2 - .2518, half / 2 + .0078, .13 * tall / wide - .0002
                m.quads("smooth", [[(b, -.0062, 1.62 - up), (a, -.0062, 1.62 - up), (a, -.0062, 1.62 + up), (b, -.0062, 1.62 + up)]], tint="#e9e4d6")


def fringe(m, x0, x1, top):
    """Scallops of blue glass that hang from the head of a light, like the edge of a tent."""
    count, a = round((x1 - x0) / .17), np.linspace(np.pi, 2 * np.pi, 7)
    step, bow = (x1 - x0) / count, np.stack([np.cos(a), np.sin(a)], -1)
    mids = [np.array([x0 + (k + .5) * step, top - .06]) for k in range(count)]
    hem = np.concatenate([mid + bow[:-1] * (step * .5, .14) for mid in mids] + [[(x1, top - .06), (x1, top), (x0, top)]])
    writing.flat(m, "gloss", [("#1d4c86", [[hem]]), ("#4aa6cc", [[mid - (0, .005) + bow * (step * .31, .07)] for mid in mids])], .022)


def leaf(m, w, h):
    """One leaf, hinged at 0: a white frame, a brass foot, a long brass pull."""
    look = dict(bevel=.006, tint=WHITE)
    for lo, hi, hide in (((0, -.022, 0), (.1, .022, h), "b"), ((w - .1, -.022, 0), (w, .022, h), "b"), ((.1, -.02, 0), (w - .1, .02, .27), "lrb"), ((.1, -.02, h - .11), (w - .1, .02, h), "lr")):
        box(m, "gloss", lo, hi, hide=hide, **look)
    m.quads("glass", [[(.1, -.004, .27), (w - .1, -.004, .27), (w - .1, -.004, h - .11), (.1, -.004, h - .11)]], tint=(.5, .62, .64), fade=.14)
    box(m, "brass", (.03, -.027, .03), (w - .03, -.019, .23), bevel=.002, hide="f", tint="gold")
    tube(m, "brass", [(w - .05, -.02, .86), (w - .05, -.07, .9), (w - .05, -.07, 1.28), (w - .05, -.02, 1.32)], .012, 6, tint="gold")
    box(m, "brass", (w - .09, -.026, .8), (w - .012, -.02, 1.38), bevel=.002, hide="f", tint="gold")


# the ticket booth -------------------------------------------------------------------------------------------------------------

def booth(m, flat=.66):
    """Eight sides: plaster panels, bright metal and glass, a stepped metal hat. What is in it now is towels and a card. 2,600 triangles."""
    a = np.radians(22.5 + 45 * np.arange(8) + 90)
    pts = np.stack([np.cos(a), np.sin(a)], -1) * flat / np.cos(np.pi / 8)
    for p, q in zip(pts, pts[1:]):
        with m.along(tuple(p), tuple(q)):
            side(m, float(np.hypot(*(q - p))))
    ring = [(*p, 0.) for p in pts]
    at = lambda z: [(x, y, z) for x, y, _ in ring]
    look = dict(closed=True, tint="#cfd2d2")
    sweep(m, "chrome", [(0, 0), (.03, 0), (.08, .03), (.08, .06), (.05, .075), (-.03, .08)], at(1.04), **look)
    sweep(m, "chrome", [(-.02, .03), (-.02, 0), (.05, 0), (.06, .02), (.06, .07), (.015, .09), (.015, .24), (.07, .26), (.07, .31), (-.05, .34), (-.05, .41), (-.02, .43), (-.02, .47), (-.14, .49), (-.14, .55), (-.6, .6)], at(2.13), ring_closed=False, **look)
    for x, y, _ in ring:
        rod(m, "chrome", (x, y, 1.1), (x, y, 2.15), .024, 8, end="none", tint="#cfd2d2")
    filling(m)
    with m.at(0, -flat, 0):
        box(m, "gloss", (-.25, -.045, 2.235), (.25, -.012, 2.36), bevel=.005, tint="cream")
        writing.flat(m, "gloss", [("red", moved(lay("TICKETS", "block", fit=(.43, .08)), 0, 2.298))], -.0465)
        with m.at(0, -.004, 1.62, tip=90):
            lathe(m, "brass", [(.062, 0), (.085, 0), (.085, .012), (.066, .016), (.062, 0)], seg=16, tint="gold")
        for k in range(4):
            rod(m, "brass", (-.062, -.01, 1.585 + k * .024), (.062, -.01, 1.585 + k * .024), .005, 4, end="none", tint="gold")
        arch = np.stack([.13 * np.cos(np.linspace(0, np.pi, 9)), 1.125 + .1 * np.sin(np.linspace(0, np.pi, 9))], -1)
        tube(m, "brass", upright(arch, -.01), .012, 5, tint="gold")


def side(m, long):
    """One flat of the booth: a sunk panel below, glass above."""
    panel(m, "marble", [(0, FLOOR - .03), (long, FLOOR - .03), (long, .34), (0, .34)], cut=9., tint=MARBLE)
    mouldings.sunk(m, 0, .34, long, 1.05, .07, .016, tint=HIGH, stuff="stucco")
    m.quads("glass", [[(0, 0, 1.11), (long, 0, 1.11), (long, 0, 2.15), (0, 0, 2.15)]], tint=(.5, .62, .64), fade=.12)
    band(m, "splash", 0, long, FLOOR, .4, .6, y=-.002)


def filling(m):
    """A red curtain, a shelf of towels, a lamp somebody forgot to switch off, and the card."""
    a = np.linspace(np.radians(8), np.radians(172), 42)
    far = .55 + .028 * np.sin(np.arange(42) * 1.9)
    p = [np.stack([np.cos(a) * far, np.sin(a) * far, 0 * a + z], -1) for z in (1.1, 2.16)]
    m.grid("canvas", np.array([p[0][::-1], p[1][::-1]]), None, None, tint="#8c2430")
    disc = [(np.cos(t) * .7, np.sin(t) * .7) for t in np.radians(22.5 + 45 * np.arange(8))]
    floor(m, "canvas", disc, 1.1, cut=9., tint="#54303a"), floor(m, "smooth", disc, 2.14, cut=9., flip=True, tint="cream")
    lathe(m, "lamp", [(0, 2.06), (.1, 2.08), (.12, 2.13)], seg=12, tint="#ffd9a0")
    for x, y, n, wide in ((-.29, -.02, 6, .39), (.3, .03, 5, .39), (.02, .31, 10, .52)):
        rolls(m, x, y, 1.1, n, wide)
    with m.at(.2, -.47, 1.1, lean=0, tip=-14, turn=-8):
        box(m, "smooth", (-.15, -.006, 0), (.15, 0, .21), bevel=0, hide="b", tint="#eadfba")
        writing.flat(m, "smooth", [("oxblood", moved(lay("BACK IN", "block", fit=(.22, .04)), 0, .165)), ("black", moved(lay("5", "slab", .09), -.085, .09)), ("oxblood", moved(lay("MINUTES", "block", fit=(.15, .035)), .045, .09)),
                                   ("slate", moved(lay("june 87", "hand", fit=(.1, .03)), 0, .03))], -.0075)


# posters ------------------------------------------------------------------------------------------------------------------------

def posters(m):
    """What is on, in the frames that once said what was on."""
    showcase(m, -3.725, .62, 1.06, 1.72, -.342, lambda w, h: towels(m, w, h))
    showcase(m, 3.725, .62, 1.06, 1.72, -.342, lambda w, h: eventually(m, w, h))
    showcase(m, -7.41, .78, .68, 1.5, -.142, lambda w, h: ferry(m, w, h))
    showcase(m, 7.41, .78, .68, 1.5, -.142, lambda w, h: hats(m, w, h))
    writing.flat(m, "gloss", [("black", moved(lay("77", "roman", .17), -3.725, 2.72))], -.3435)


def print_(m, w, h, ground, layers):
    """A poster: a coloured sheet, and words and shapes on it, each (paint, text, font, width, height, x, z) in shares of the sheet."""
    out = [(ground, [[np.array([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)])]])]
    for paint, what, font, wide, high, x, z in layers:
        out.append((paint, moved(lay(what, font, fit=(wide * w, high * h), fine=.05), x * w, z * h) if font else [[q * (wide * w, high * h) + (x * w, z * h) for q in what]]))
    writing.flat(m, "smooth", out, -.001)


SLAB = [np.array([(-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5)])]
BURST = [np.stack([np.cos(t), np.sin(t)], -1) * np.where(np.arange(32) % 2, .38, .5)[:, None] for t in (np.linspace(0, 2 * np.pi, 33)[:-1],)]
BALL = [np.stack([np.cos(t), np.sin(t)], -1) * .5 for t in (np.linspace(0, 2 * np.pi, 25)[:-1],)]


def towels(m, w, h):
    print_(m, w, h, "#f0cf24", [("navy", "QUALITY", "block", .8, .09, 0, .4), ("red", "TOWELS", "heavy", .9, .15, 0, .26), ("navy", "DRY", "heavy", .62, .17, 0, .06), ("navy", "FAST", "heavy", .62, .17, 0, -.13),
                                ("navy", SLAB, None, 1., .17, 0, -.415), ("white", "2 FOR 15", "heavy", .8, .09, 0, -.415), ("red", "or not at all", "hand", .5, .05, .14, -.265)])


def eventually(m, w, h):
    print_(m, w, h, "#22406f", [("#e8b62a", BURST, None, .98, .6, 0, .12), ("#22406f", "EVERYTHING", "heavy", .68, .07, 0, .24), ("red", "MUST GO", "heavy", .7, .13, 0, .11), ("#22406f", "eventually", "script", .56, .09, 0, -.03),
                                ("white", "SUN CREAM", "block", .7, .08, 0, -.27), ("aqua", "ALL FACTORS", "block", .7, .07, 0, -.37), ("white", SLAB, None, .8, .006, 0, -.43)])


def ferry(m, w, h):
    """The last film that was shown here. Nobody has found the key of this frame."""
    hull = [np.array([(-.5, .1), (-.36, -.5), (.38, -.5), (.5, .2), (.2, .1), (.14, .5), (-.02, .5), (-.08, .1)])]
    print_(m, w, h, "#3f8f93", [("#eecf96", BALL, None, .8, .36, .05, .1), ("#e28a4a", BALL, None, .66, .3, .05, .1), ("#1f3a4a", SLAB, None, 1., .2, 0, -.14), ("#3a2026", hull, None, .6, .12, .02, -.02), ("#d8e2dc", SLAB, None, .5, .008, .02, -.09),
                                ("#f2e3bd", "LAST", "marker", .5, .09, -.12, .41), ("#f2e3bd", "FERRY TO", "marker", .7, .07, .0, .32), ("#c5352b", "HUESO", "marker", .84, .12, 0, -.3), ("#f2e3bd", "held over since 1961", "small", .8, .035, 0, -.42)])


def hats(m, w, h):
    brim = [np.array([(-.5, 0), (-.4, -.25), (.4, -.25), (.5, 0), (.24, .02), (.2, .5), (-.2, .5), (-.24, .02)])]
    print_(m, w, h, "#d9567a", [("#f2dfa8", brim, None, .8, .22, 0, .06), ("#4a2a38", SLAB, None, .36, .03, 0, .085), ("white", "HATS", "heavy", .8, .15, 0, .36), ("white", "FOR HEADS", "block", .8, .08, 0, -.18),
                                ("#4a2a38", "heads not included", "small", .74, .035, 0, -.27), ("#f2dfa8", SLAB, None, 1., .1, 0, -.42), ("#4a2a38", "AISLE ONE", "heavy", .6, .05, 0, -.42)])


# the rest ------------------------------------------------------------------------------------------------------------------------

def odds(m):
    """A rope for the queue there isn't, a bin, a neon word over the open door."""
    queue_rope(m, (-2.55, .55, FLOOR), (-1.2, -.5, FLOOR))
    bicycle(m, -3.55, KERB + .62, PAVE, 176, lean=8)
    for x, tint, title, free in ((4.35, "#2c6e8f", "EL PELÍCANO", False), (4.93, "#c9962f", "THE SUNBURN", True)):
        newsbox(m, x, -.72, PAVE, 180 + m.rnd(-4, 4), tint, title, free=free)
    wedge(m, 1.55, KERB + .55, 8)
    props.prop(m, "bin", 4.95, .25, FLOOR + .003, 180, light=True, tint="#7fa39a")
    word = moved(lay("Open", "tubescript", .26), -1.83, 2.76)
    gas(m, writing_lines(word, .26), "neon_pink", -.02, .01, .05, closed=False)
    patches(m, "chips", 3.05, 4.4, .45, 1.25, .25, y=-.341, tint="#a99567", cut=.5)
    patches(m, "chips", -7.75, -7.05, .45, 1.25, .35, y=-.141, tint="#a99567", cut=.5)


def wedge(m, x, y, turn):
    """Two boards hinged at the top, with what the boy was told to write on them. 500 triangles."""
    for side in (0, 180):
        with m.at(x, y, PAVE, turn=turn + side):
            with m.at(0, -.24, 0, tip=-13):
                box(m, "varnish", (-.31, -.02, 0), (.31, .01, 1.06), bevel=.005, tint="#8a5a38")
                box(m, "smooth", (-.26, -.026, .1), (.26, -.02, .99), bevel=0, hide="f", tint="#2e3a36")
                layers = [("white", "TOWELS", "marker", .42, .15, .84), ("yellow", "THIS WAY", "hand", .4, .12, .66), ("white", "no sand", "hand", .34, .1, .48), ("coral", "no refunds", "hand", .4, .1, .33), ("white", "no wifi", "hand", .3, .08, .2)]
                writing.flat(m, "smooth", [(ink, moved(lay(text, font, fit=(w, h), fine=.05), 0, z)) for ink, text, font, w, h, z in layers], -.0275)


def writing_lines(word, high):
    return [q for w in word for q in writing.strokes([w], high, .03)]
