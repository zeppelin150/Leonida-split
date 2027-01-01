"""The shrine from which three slides leave, with a roof comb over it that has a sun in it: by day painted, after dark the only thing on the islands brighter than the casino."""
import math

import numpy as np

from parts import gardens, lamps
from parts.wear import stain
from shop import letters as writing
from shop.letters import grown, lay, moved
from shop.solids import box, floor, lathe, plate, rod

from .resort_kit import bulbs
from .resort_temple_plan import CAP, GOLD, LINTEL, OCHRE, PALE, RED, SHRINE, STONE, TEAL, TIERS, TOP

DOOR = 1.45                                                             # half as wide as a doorway
COMB = 25.4


def shrine(m):
    for turn in range(0, 360, 90):
        with m.at(turn=turn), m.along((SHRINE, SHRINE), (-SHRINE, SHRINE)):
            wall(m, turn)
    roof(m)
    comb(m)
    floor(m, "pooltiles", [(-3.2, -3.2), (3.2, -3.2), (3.2, 3.2), (-3.2, 3.2)], TOP + .006, cut=2., tint="#79bdb4")
    for turn in (0, 90, -90):
        with m.at(turn=turn):
            start(m)
    ledge(m)
    lamps.globe(m, 0, 0, LINTEL - .6, .24, drop=.5)


def start(m):
    """Where one sits down: two steps, a shelf of tiles at the height of the slide's floor, a mat, and the bar one swings out from."""
    half, high = DOOR - .03, .88
    for k, (y, w) in enumerate(((1.4, 1.08), (1.7, 1.08))):
        box(m, "pooltiles", (-w, y, TOP + .3 * k - .02 * k), (w, 2.02, TOP + .3 * (k + 1)), bevel=.012, hide="bf", tint="#f0e2bd")
        m.quads("paint", [[(w - .03, y - .002, TOP + .3 * k + .24), (.03 - w, y - .002, TOP + .3 * k + .24), (.03 - w, y - .002, TOP + .3 * k + .285), (w - .03, y - .002, TOP + .3 * k + .285)][::-1]], tint="#d9b23c")
    box(m, "pooltiles", (-half, 2., TOP), (half, 3.21, TOP + high), bevel=.015, hide="b", tint="#f0e2bd")
    box(m, "rubber", (-.5, 2.2, TOP + high), (.5, 3.1, TOP + high + .018), bevel=.004, hide="b", tint="#3f8fa8")
    rod(m, "chrome", (-DOOR, 3.05, TOP + 2.05), (DOOR, 3.05, TOP + 2.05), .03, 7)


def ledge(m):
    """The way out to La Caida: along the edge of the top step, with a rail, and for those who read, an arrow over the door."""
    for h in (.55, 1.05):
        rod(m, "steel", (1.75, 4.08, TOP + h), (3.95, 4.08, TOP + h), .025, 6, tint="#e8b52e")
    for x in (1.75, 2.85, 3.95):
        rod(m, "steel", (x, 4.08, TOP), (x, 4.08, TOP + 1.05), .025, 5, end="none", tint="#e8b52e")
    with m.along((1.45, 2.85), (2.85, 2.85)):                           # on the inside of the front wall
        plate(m, "gloss", [(.1, TOP + 2.36), (1.4, TOP + 2.36), (1.4, TOP + 2.66), (.1, TOP + 2.66)], .03, y=-.035, tint="#1f5f7a")
        writing.flat(m, "paint", [("#ffe07a", moved(lay("LA CAIDA", "heavy", fit=(1., .17)), .75, TOP + 2.51))], -.038)


def wall(m, turn):
    """One side: two piers, a lintel, and between them a doorway that narrows upwards in steps, as the Maya built before anybody told them about arches."""
    long, deep = 2 * SHRINE, .55
    cut = .56 if turn % 180 else 0                                      # the corners belong to the front and the back
    out = [(cut, .75), (1.65, SHRINE - DOOR)] if turn == 0 else [(cut, SHRINE - DOOR)]          # in front there is a door to the bridge as well
    for a, b in out + [(SHRINE + DOOR, long - cut)]:
        box(m, "ashlar", (a, 0, TOP), (b, deep, LINTEL - .9), bevel=.02, hide="tb", cut=1.6, tint=STONE)
        box(m, "smooth", (a - .0, -.08, TOP), (b, 0, TOP + .32), bevel=.02, hide="bf", tint=RED)
    if turn == 0:
        box(m, "ashlar", (.74, .01, TOP + 2.12), (1.66, deep - .01, LINTEL - .9), bevel=.01, hide="t", cut=1.6, tint=STONE)
        box(m, "smooth", (.6, -.07, TOP + 2.1), (1.8, deep + .05, TOP + 2.3), bevel=.02, tint=TEAL)
    box(m, "ashlar", (cut, 0, LINTEL - .92), (long - cut, deep, LINTEL), bevel=0, hide="t", cut=1.6, tint=STONE)
    for k in range(3):
        for s in (-1, 1):
            a, b = sorted((SHRINE + s * (DOOR - .24 * (k + 1)), SHRINE + s * DOOR))
            box(m, "ashlar", (a, .02, LINTEL - 1.62 + .24 * k), (b, deep - .02, LINTEL - 1.38 + .24 * k), bevel=.012, tint=PALE)
    box(m, "smooth", (cut - .0, -.1, LINTEL - .78), (long - cut, 0, LINTEL - .68), bevel=.015, hide="f", tint=PALE)
    for k in range(9):                                                  # a fret along the lintel
        x = .62 + .7 * k
        box(m, "smooth", (x - .24, -.06, LINTEL - .56), (x + .24, 0, LINTEL - .46), bevel=0, hide="f", tint=TEAL), box(m, "smooth", (x + .12, -.06, LINTEL - .46), (x + .24, 0, LINTEL - .18), bevel=0, hide="f", tint=TEAL)
        box(m, "smooth", (x - .24, -.06, LINTEL - .28), (x + .02, 0, LINTEL - .18), bevel=0, hide="f", tint=OCHRE)
    if turn:
        stain(m, "drip", .9, LINTEL - .9, 1., 1.6, .7)
    stain(m, "drip", long - 1.1, LINTEL - .9, 1.3, 2., .7)


def roof(m):
    for z0, z1, out in ((LINTEL, LINTEL + .26, 3.62), (LINTEL + .24, CAP - .1, 3.95), (CAP - .1, CAP, 4.05)):
        box(m, "smooth" if out != 3.95 else "ashlar", (-out, -out, z0), (out, out, z1), bevel=.03, cut=2., tint=PALE if out != 3.95 else STONE)
    for turn in range(0, 360, 90):
        with m.at(turn=turn), m.along((3.95, 3.95), (-3.95, 3.95)):
            stain(m, "blot", m.rnd(1, 6.5), m.rnd(1.2, 2.6), 2.2, 1.5, .5, CAP + .002, flat=True), stain(m, "moss", m.rnd(1.3, 6.), .5, 2.2, .7, .7, CAP + .005, flat=True)
            for k in range(11):
                lathe_disc(m, .4 + .715 * k, (LINTEL + CAP) / 2 + .08)


def lathe_disc(m, x, z):
    """A round of painted stone on the cornice."""
    with m.at(x, 0, z, tip=90):
        lathe(m, "smooth", [(.15, 0), (.14, .06), (0, .06)], seg=8, limit=50, tint=RED)


def comb(m):
    """The roof comb: a wall with windows for the wind to go through, painted, and on both its sides the sun."""
    long = 6.2
    rows = ((CAP, 1.05), (CAP + 1.05, .95), (CAP + 2.0, .8))
    for j, (z, h) in enumerate(rows):
        half = long / 2 - .55 * j
        n = 7 - j
        xs = np.linspace(-half, half, n + 1)
        box(m, "smooth", (-half - .12, -.34, z + h - .22), (half + .12, .34, z + h), bevel=.03, cut=3., tint=PALE)
        for k, x in enumerate(xs):
            box(m, "ashlar", (x - .17, -.26, z), (x + .17, .26, z + h - .2), bevel=.015, hide="bt", tint=(RED, TEAL, OCHRE)[j])
    for k in range(5):
        x = -1.7 + .85 * k
        plate(m, "smooth", [(x - .34, COMB - .42), (x + .34, COMB - .42), (x + .34, COMB - .1), (x + .17, COMB - .1), (x + .17, COMB + .2), (x - .17, COMB + .2), (x - .17, COMB - .1), (x - .34, COMB - .1)], .5, y=-.25, tint=STONE)
    for turn in (0, 180):
        with m.at(0, 0, 0, turn=turn + 180):
            sun(m)
    with m.at(-2.9, -2.9, CAP):                                         # an aerial, and what the birds have planted
        rod(m, "chrome", (0, 0, 0), (0, 0, 2.6), .025, 5), [rod(m, "chrome", (-.4 + .05 * k, 0, 1.6 + .22 * k), (.4 - .05 * k, 0, 1.6 + .22 * k), .012, 4) for k in range(5)]
    gardens.tuft(m, "tuft", [(3.2, 2.9, CAP), (2.8, 3.2, CAP), (-3.3, 2.6, CAP), (1., -.5, CAP)], .5)
    for s in (-1, 1):
        rod(m, "rust", (s * 2.4, .3, CAP + 1.6), (s * 2.4, 2.9, CAP), .04, 5), rod(m, "rust", (s * 2.4, -.3, CAP + 1.6), (s * 2.4, -2.9, CAP), .04, 5)


def sun(m, r=1.05, z=CAP + 1.52):
    a = np.linspace(0, math.tau, 65)[:-1]
    far = r * np.where(np.arange(64) % 4 < 2, 1.45, 1.12) * np.where(np.arange(64) % 8 < 2, 1.12, 1)
    disc = np.column_stack([far * np.cos(a), z + far * np.sin(a)])
    plate(m, "brass", disc, .16, y=-.5, limit=30, tint=GOLD)
    round_ = lambda s: np.column_stack([s * np.cos(a[::2]), z + s * np.sin(a[::2])])
    writing.flat(m, "led", [("#ffc14d", [[round_(r)]]), ("#a8321f", [[round_(r * .84), round_(r * .78)[::-1]]])], -.506)
    face = [np.column_stack([x + w * np.cos(a[::4]), z + y + h * np.sin(a[::4])]) for x, y, w, h in ((-.33, .2, .15, .09), (.33, .2, .15, .09), (0, -.06, .09, .2), (0, -.44, .34, .09))]
    writing.flat(m, "gloss", [("#7a2417", [[q] for q in face])], -.512)
    v = np.linspace(0, math.tau, 25)[:-1]
    bulbs(m, np.stack([r * 1.0 * np.cos(v), 0 * v - .506, z + r * 1.0 * np.sin(v)], -1), (0, -1, 0), .05, ("#fff0c4",))


def front_sign(m):
    """The name on the third step, in letters one reads from the beach. It had an accent until the storm."""
    r = TIERS[2]
    with m.along((r, r), (-r, r)):
        for s, word in ((-1, "TEMPLO"), (1, "DEL AGUA")):
            mid = r + s * 8.15
            letters = moved(lay(word, "carved", fit=(4.1, 1.1)), mid, 7.05)
            plate(m, "smooth", [(mid - 2.35, 6.28), (mid + 2.35, 6.28), (mid + 2.35, 7.82), (mid - 2.35, 7.82)], .12, y=-.3, tint="#1f5f5b")
            writing.flat(m, "led", [("#ffdf9a", grown(letters, .06))], -.306)
            writing.raised(m, "gloss", letters, .07, -.33, tint=OCHRE, edge="#8a5f1c", soft=0)
            stain(m, "drip", mid + 1.1, 6.3, 1.4, 1.3, .6, -.12)
