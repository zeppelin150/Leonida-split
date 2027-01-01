"""What makes Playa Papi loud: a roof folded like paper, flamingos in neon, striped cabanas with scalloped edges, a DJ's corner with a mirror ball, machines of
coloured ice, a paddling pool, confetti that nobody sweeps up."""
import math

import numpy as np

from parts import cloth, signs
from parts.wear import band
from shop import letters
from shop.colour import shade
from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, plate, rod, tube

from .lagoon_club import FLOOR
from .lagoon_things import speaker

PINK, YELLOW, AQUA, ORANGE, WHITE = "#f0609c", "#fbce43", "#3cc2bd", "#f5873f", "#f6efe2"


# the roof ------------------------------------------------------------------------------------------------------------

def folded(m, xs, zs, y0, y1, rise=0., tops=(PINK, YELLOW), under=("#ffc2d6", "#ffe9a8"), thick=.11, edge=AQUA, rows=7):
    """A roof folded like paper: the line of points (x, z) from left to right as the beach sees them from behind, drawn out from y0 at the back to y1 in front,
    where it is rise higher. tops and under are the paints the folds take in turn. 75 triangles a fold."""
    ys = np.linspace(y0, y1, rows)
    spot = lambda k, y, off=0.: (xs[k], y, zs[k] + rise * (y - y0) / (y1 - y0) + off)
    for k in range(len(xs) - 1):
        m.grid("gloss", [[spot(k, y), spot(k + 1, y)] for y in ys], tint=tops[k % 2], vary=.02)
        m.grid("gloss", [[spot(k + 1, y, -thick), spot(k, y, -thick)] for y in ys], tint=under[k % 2])
        for y, a, b in ((y1, k + 1, k), (y0, k, k + 1)):
            m.quads("gloss", [[spot(a, y, -thick), spot(b, y, -thick), spot(b, y), spot(a, y)]], tint=edge)
        low, high = sorted((k, k + 1), key=lambda j: zs[j])
        for off, side, paint in ((0., 1, tops[k % 2]), (-thick, -1, under[k % 2])):
            _sheets(m, spot(low, y0, off), spot(low, y1, off), spot(high, y0, off), side, paint)
    for k, row in ((0, ys[::-1]), (len(xs) - 1, ys)):
        m.grid("gloss", [[spot(k, y, off) for y in row] for off in (-thick, 0)], tint=edge)


def _sheets(m, a, b, top, side, paint):
    """What shows that a fold is made of sheets: a strip over each joint; above also what the rain washes down and leaves in the valley. a to b is the valley, top
    the ridge over a, side 1 the upper skin and -1 the one below."""
    a, b = np.array(a), np.array(b)
    way, up = unit(b - a), np.array(top) - a
    up = up - (up @ way) * way
    out = np.cross(way, up)
    out *= side * np.sign(out[2])
    right = unit(np.cross(up, out))
    long, high = math.dist(a, b), np.linalg.norm(up)
    with m.facing(a if right @ way > 0 else b, right, -out):
        for x in np.linspace(0, long, 5)[1:-1]:
            box(m, "gloss", (x - .035, -.016, .03), (x + .035, 0, high - .07), bevel=0, hide="f", tint=shade(paint, .8))
        if side > 0:
            band(m, "streaks", .05, long - .05, high - .07, high * .8, .38), band(m, "splash", .05, long - .05, .02, .46, .62, -.0015)


# neon ----------------------------------------------------------------------------------------------------------------

BODY = np.array([(-.8, 1.3), (-.5, 1.11), (-.15, 1.01), (.18, 1.04), (.4, 1.17), (.5, 1.38), (.45, 1.57), (.28, 1.67), (.02, 1.71), (-.25, 1.63), (-.5, 1.52), (-.68, 1.47)])
NECK = np.array([(.3, 1.42), (.53, 1.53), (.66, 1.74), (.59, 1.95), (.42, 2.1), (.33, 2.28), (.39, 2.45), (.54, 2.53)])
WING = np.array([(-.6, 1.36), (-.3, 1.2), (.02, 1.2), (.2, 1.34), (.18, 1.5), (-.02, 1.55)])


def _ribbon(line, wide):
    """The outline of a line that is wide[k] across at each of its points."""
    way = np.gradient(line, axis=0)
    off = np.column_stack([-way[:, 1], way[:, 0]]) / np.hypot(*way.T)[:, None] * np.reshape(wide, (-1, 1)) / 2
    return np.concatenate([line - off, (line + off)[::-1]])


def neon_flamingo(m, high=2.6, tint=PINK, tube_="white"):
    """A flamingo sawn out of sheet iron with neon tubes along its edge, in a wall's frame: its feet at 0, 0, looking to +x and out to -y. 1,100 triangles."""
    with m.at(size=high / 2.6):
        plate(m, "gloss", BODY, .05, back=True, tint=tint)
        plate(m, "gloss", _ribbon(NECK, np.linspace(.22, .12, 8)), .05, y=-.004, back=True, tint=tint)
        plate(m, "gloss", circle(.115, 12, .58, 2.5), .05, y=-.008, back=True, tint=tint)
        plate(m, "gloss", [(.64, 2.42), (.77, 2.4), (.84, 2.43), (.82, 2.5), (.65, 2.58)], .04, y=-.012, back=True, tint="white")
        plate(m, "gloss", [(.84, 2.43), (.79, 2.33), (.86, 2.25), (.91, 2.38), (.82, 2.5)], .04, y=-.012, back=True, tint="black")
        for line in ([(.0, 1.05), (.03, .55), (0, 0)], [(.16, 1.08), (.47, .76), (.1, .62)]):
            tube(m, "gloss", [(x, .025, z) for x, z in line], .032, 6, tint=tint)
        beam(m, "steel", (.1, .09, -.1), (.1, .09, 1.5), .05, .05, bevel=0, tint="charcoal")
        ring = (BODY - BODY.mean(0)) * .9 + BODY.mean(0)
        signs._glass(m, [np.concatenate([ring[6:], ring[:6]]), NECK[1:], np.array([(0, 1.), (.03, .55), (0, .06)])], tube_, -.012, .016)
        signs._glass(m, [WING], "pink", -.012, .016)


def big_letter(m, letter, high, tint=PINK, glow="white", deep=.1, font="retro"):
    """One letter to stand against a wall, its middle at 0, 0, with a tube along its strokes, or without if it has had its day."""
    word = letters.lay(letter, font, high)
    letters.raised(m, "gloss", word, deep, 0, tint, WHITE, soft=0, back=True)
    if glow:
        signs._glass(m, letters.strokes(word, high, .02), glow, -deep, .014)


def big_name(m, text, fit, posts=((-3., -1.), (3., -1.)), paints=(PINK, YELLOW, AQUA), font="retro", glow="white", side=WHITE, deep=.12):
    """Letters a man could stand in on a steel frame, each another paint, with tubes along their middles. In a wall's frame, their middle at 0, 0. posts: where
    the frame stands, as (x, height of its foot)."""
    words = letters.lay(text, font, fit=fit)
    for k, letter in enumerate(words):
        letters.raised(m, "gloss", [letter], deep, 0, paints[k % len(paints)], side, soft=0, back=True)
        signs._glass(m, letters.strokes([letter], fit[1], .03), glow, -deep, .014)
    for z in (-fit[1] * .36, fit[1] * .36):
        beam(m, "steel", (-fit[0] / 2, .05, z), (fit[0] / 2, .05, z), .06, .06, up=(0, -1, 0), bevel=0, tint="charcoal")
    for x, foot in posts:
        beam(m, "steel", (x, .11, foot), (x, .11, fit[1] * .4), .06, .06, bevel=0, tint="charcoal")
        beam(m, "steel", (x, .95, foot - .04), (x, .14, fit[1] * .3), .045, .045, bevel=0, end="none", tint="charcoal")


# the cabanas ---------------------------------------------------------------------------------------------------------

def cabana(m, x, y, paints=(PINK, WHITE), wide=2.3, deep=2.6, high=2.35, n=6, tied=(.5, .5, .5, .5), flag=YELLOW):
    """A tent for two on four posts: a striped top that swings up to a point, a scalloped edge, a curtain at each corner, tied back by the share tied (0 hangs free).
    1,500 triangles."""
    a, b = wide / 2, deep / 2
    corners = np.array([(a, b), (-a, b), (-a, -b), (a, -b)])
    with m.at(x, y, FLOOR, m.rnd(-1, 1)):
        for c in corners:
            rod(m, "gloss", (*c * .97, 0), (*c * .97, high), .032, 7, end="none", tint=WHITE)
        for p, q in zip(corners, np.roll(corners, -1, 0)):
            _side(m, p * 1.04, q * 1.04, high, paints, n)
        lathe(m, "gloss", [(0, high + .78), (.05, high + .78), (.06, high + .84), (.018, high + .9), (.018, high + 1.22), (0, high + 1.23)], seg=7, limit=50, tint=WHITE)
        m.quads("canvas", [[(0, 0, high + .98), (.34, .03, high + 1.06), (.36, .03, high + 1.1), (0, 0, high + 1.2)], [(0, 0, high + 1.2), (.36, .03, high + 1.1), (.34, .03, high + 1.06), (0, 0, high + .98)]], tint=flag)
        for k, c in enumerate(corners):
            out = np.sign(c)
            with m.at(c[0] * .97 - out[0] * .2, c[1] * .9, 0, turn=180 if out[1] > 0 else 0):
                cloth.drape(m, .4, high - .04, .95, tied[k], int(out[0] * (-1 if out[1] > 0 else 1)), "plain", paints[k % 2 if tied[k] else 0], flag, plain=True)


def _side(m, p, q, z, paints, n):
    """One side of a tent's top from corner p to q, counter-clockwise, seen from above and from below, and its scallops."""
    edge = p + (q - p) * np.linspace(0, 1, n + 1)[:, None]
    rows = [np.column_stack([edge * r, np.full(n + 1, z + h)]) for r, h in ((1, 0), (.55, .24), (.22, .56), (.02, .86))]
    for k in range(n):
        paint = paints[k % len(paints)]
        strip = [r[k:k + 2] for r in rows]
        m.grid("canvas", strip, tint=paint)
        m.grid("canvas", [s[::-1] - (0, 0, .012) for s in strip], tint=paint)
        _scallop(m, rows[0][k], rows[0][k + 1], paint)


def _scallop(m, a, b, paint):
    """A rounded flap hanging from a to b, with a front and a back."""
    u = np.linspace(0, 1, 5)[:, None]
    high = a + (b - a) * u
    low = high - np.column_stack([0 * u, 0 * u, .14 + .1 * np.sin(u * math.pi)])
    back = np.array([b[1] - a[1], a[0] - b[0], 0]) / math.dist(a, b) * -.012
    m.grid("canvas", [low, high], tint=paint), m.grid("canvas", [(low + back)[::-1], (high + back)[::-1]], tint=paint)


# the music -----------------------------------------------------------------------------------------------------------

def truss(m, a, b, w=.2, tint="silver"):
    """A square lattice of aluminium from a to b. About 110 triangles a metre."""
    a, b = np.array(a, float), np.array(b, float)
    way = (b - a) / math.dist(a, b)
    u = np.cross(way, (0, 1., 0)) if abs(way[1]) < .9 else np.array([1., 0, 0])
    u = u / np.linalg.norm(u)
    corners = [(u * i + np.cross(way, u) * j) * w / 2 for i, j in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    for c in corners:
        rod(m, "chrome", a + c, b + c, .016, 5, end="none", tint=tint)
    n = max(2, round(math.dist(a, b) / w / 1.3))
    for c, d in zip(corners, corners[1:] + corners[:1]):
        line = np.array([a + way * math.dist(a, b) * k / n + (c if k % 2 else d) for k in range(n + 1)])
        for p, q in zip(line, line[1:]):
            rod(m, "chrome", p, q, .008, 3, end="none", tint=tint)


def mirror_ball(m, x, y, z, r=.3, top=.5):
    """A ball of little mirrors on a wire. 260 triangles."""
    a, b = np.linspace(0, 2 * math.pi, 15), np.linspace(-math.pi / 2, math.pi / 2, 10)
    p = np.stack([np.stack([r * math.cos(t) * np.cos(a), r * math.cos(t) * np.sin(a), np.full(15, r * math.sin(t))], -1) for t in b]) + (x, y, z)
    faces = np.stack([p[:-1, :-1], p[:-1, 1:], p[1:, 1:], p[1:, :-1]], 2).reshape(-1, 4, 3)
    shades = light("white") * m.dice.uniform(.35, 1, (len(faces), 1))
    m.quads("chrome", faces, tint=np.repeat(shades, 4, 0))
    rod(m, "steel", (x, y, z + r), (x, y, z + r + top), .008, 4, end="none", tint="charcoal")


def spotlight(m, x, y, z, colour="pink", tip=35, turn=0.):
    """A stage lamp hung from a bar, shining to +y and tip degrees up from straight down. A white one only glows, to leave lights for the rest. 150 triangles."""
    with m.at(x, y, z, turn, tip=tip - 180):
        lathe(m, "steel", [(0, -.14), (.07, -.13), (.085, -.1), (.085, .12), (.1, .17), (.092, .17), (.08, .128)], seg=9, limit=60, tint="charcoal")          # and back into the hood, down to the lens
        disc = [(0, 0, .13)] + [(.083 * math.cos(t), .083 * math.sin(t), .13) for t in np.linspace(0, 2 * math.pi, 9)[:-1]]
        m.put("led" if colour == "white" else f"neon_{colour}", disc, [(0, k + 1, (k + 1) % 8 + 1) for k in range(8)], np.repeat([(0, 0, 1.)], 9, 0))


def decks(m, high=1.05, wide=2.5):
    """A DJ's table looking to +y: a sun going down painted on its front, two turntables, a mixer, a laptop, a microphone. 900 triangles."""
    box(m, "gloss", (-wide / 2, -.4, 0), (wide / 2, .4, high), bevel=.012, cut=.9, hide="b", tint=PINK)
    with m.at(0, .405, 0, turn=180):
        a = np.linspace(0, math.pi, 12)
        reach = np.minimum((wide / 2 - .03) / np.maximum(np.abs(np.cos(a)), 1e-6), (high - .1) / np.maximum(np.sin(a), 1e-6))
        for k in range(11):
            p, q = ((reach[j] * math.cos(a[j]), 0, .05 + reach[j] * math.sin(a[j])) for j in (k, k + 1))
            m.put("gloss", [(0, 0, .05), p, q], [(0, 1, 2)], np.repeat([(0, -1., 0)], 3, 0), tint=(YELLOW, ORANGE)[k % 2])
        plate(m, "gloss", [(.36 * math.cos(t), .05 + .36 * math.sin(t)) for t in a], .02, y=-.022, tint=WHITE)
    for s in (-1, 1):
        box(m, "gloss", (s * .72 - .24, -.2, high), (s * .72 + .24, .2, high + .08), bevel=.01, hide="b", tint="charcoal")
        lathe(m, "gloss", [(.17, 0), (.17, .018), (.05, .02), (.05, .024), (0, .024)], s * .72 - .04, 0, high + .08, 16, limit=40, tint="black")
        lathe(m, "gloss", [(.0, .0), (.05, 0), (.05, .003), (0, .003)], s * .72 - .04, 0, high + .105, 10, limit=40, tint=ORANGE)
        tube(m, "chrome", [(s * .72 + .19, .14, high + .12), (s * .72 + .17, -.02, high + .125), (s * .72 + .06, -.08, high + .115)], .007, 5, tint="silver")
    box(m, "gloss", (-.22, -.2, high), (.22, .2, high + .1), bevel=.01, hide="b", tint="charcoal")
    for k in range(8):
        lathe(m, "gloss", [(.014, 0), (.012, .025), (0, .026)], -.16 + .107 * (k % 4), -.1 + .11 * (k // 4), high + .1, 6, tint=(PINK, AQUA, YELLOW, WHITE)[k % 4])
    with m.at(.0, .29, high):
        box(m, "gloss", (-.17, -.11, 0), (.17, .1, .018), bevel=0, hide="b", tint="silver")
    tube(m, "chrome", [(-1.1, -.1, high), (-1.1, -.1, high + .3), (-.95, -.18, high + .42)], .009, 5, tint="silver")
    lathe(m, "iron", [(0, -.05), (.022, -.04), (.032, .01), (.02, .045), (0, .05)], -.93, -.19, high + .43, 8, limit=60, tint="charcoal")


def stacks(m, x, y, turn=0., paints=(YELLOW, AQUA)):
    """Two loudspeakers on top of each other with their cones in loud paint."""
    with m.at(x, y, FLOOR, turn):
        speaker(m, 0, 0, 0, 0, .74, 1.0, "charcoal", paints[0], paints[1]), speaker(m, .02, 0, 1.002, 5, .6, .85, "charcoal", paints[1], paints[0])


# small things --------------------------------------------------------------------------------------------------------

def slush(m, x, y, z, paints=("#e8324b", "#2f74d6", "#f5a623")):
    """A machine that turns coloured ice, a tub for each flavour, its taps to +y. 130 triangles a tub."""
    w = .22 * len(paints)
    box(m, "steel", (x - w / 2, y - .22, z), (x + w / 2, y + .2, z + .3), bevel=.008, hide="b", tint="silver")
    for k, paint in enumerate(paints):
        c = x - w / 2 + .11 + .22 * k
        box(m, "gloss", (c - .085, y - .18, z + .3), (c + .085, y + .2, z + .56), bevel=.02, hide="b", tint=paint)
        box(m, "gloss", (c - .092, y - .19, z + .58), (c + .092, y + .21, z + .62), bevel=.008, tint=WHITE)
        rod(m, "gloss", (c, y + .24, z + .27), (c, y + .24, z + .36), .018, 6, tint="black")
    box(m, "steel", (x - w / 2 + .02, y + .2, z), (x + w / 2 - .02, y + .34, z + .03), bevel=0, hide="b", tint="silver")


def keg(m, x, y, z=FLOOR, tint="silver"):
    """A steel barrel of beer. 130 triangles."""
    lathe(m, "steel", [(.15, 0), (.19, .01), (.195, .12), (.205, .14), (.195, .16), (.195, .42), (.205, .44), (.195, .46), (.19, .57), (.17, .58), (.16, .53), (0, .53)], x, y, z, 11, limit=50, tint=tint)


def pool(m, x, y, r=1.25, paints=(PINK, YELLOW, AQUA)):
    """A paddling pool of three blown-up rings. 420 triangles."""
    a = np.linspace(-math.pi * .5, math.pi * .5, 5)
    for k, paint in enumerate(paints):
        for side in (1, -1):
            lathe(m, "plastic", [(r + side * .13 * math.cos(t), .12 + .2 * k + .13 * math.sin(t) * side) for t in a], x, y, FLOOR, 20, limit=90, tint=paint)
    floor(m, "pooltiles", circle(r - .04, 20, x, y), FLOOR + .36, cut=.8, tint="white")


def confetti(m, x0, y0, x1, y1, n=70, paints=(PINK, YELLOW, AQUA, WHITE, ORANGE)):
    """Last night's paper on the floor, thicker towards the middle. 2 triangles each."""
    at = np.column_stack([m.dice.normal((x0 + x1) / 2, (x1 - x0) / 4, n).clip(x0, x1), m.dice.normal((y0 + y1) / 2, (y1 - y0) / 4, n).clip(y0, y1)])
    turn, size = m.dice.uniform(0, math.pi, n), m.dice.uniform(.02, .045, n)
    ring = np.stack([np.stack([np.cos(turn + k * math.pi / 2) * size * (1 if k % 2 else .6), np.sin(turn + k * math.pi / 2) * size * (1 if k % 2 else .6)], -1) for k in range(4)], 1)
    q = np.concatenate([at[:, None] + ring, np.full((n, 4, 1), FLOOR + .006)], -1)
    q[:, :, 2] += np.arange(n)[:, None] % 5 * .0012
    m.quads("gloss", q, tint=np.repeat(np.array([light(m.pick(paints)) for _ in range(n)]), 4, 0))


def cups(m, x, y, z, n=5, spread=.5, tint="#d8333f"):
    """Plastic cups, some fallen over. 30 triangles each."""
    for _ in range(n):
        down = m.chance(.5)
        with m.at(x + m.rnd(-spread, spread), y + m.rnd(-spread, spread), z + (.036 if down else 0), turn=m.rnd(0, 360), tip=90 if down else 0):
            lathe(m, "plastic", [(0, 0), (.028, 0), (.041, .11)], seg=8, limit=50, tint=tint), lathe(m, "plastic", [(.0, .02), (.026, .02), (.039, .108)][::-1], seg=8, limit=50, tint=WHITE)
