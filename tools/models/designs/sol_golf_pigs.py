"""A shelter of driftwood and palm leaf on an empty shore, with a trough in its shade.

Everything in it was washed up or cut near by: five crooked trunks, a roof that has sunk, a wall of wreck boards on the weather side, a log burnt and scraped hollow. It stands twice on
the map for two kinds of guests, so nothing says which; the one rule is painted on a hatch cover.
"""
import math

import numpy as np

from parts import beach, fittings, gardens, household, kitchen, lamps, shells, thatch
from shop import letters
from shop.order import model
from shop.solids import beam, box, lathe, rod, tube

from .sol_golf_things import hat

OLD = ("#b9b2a2", "#a39c8c", "#8fb0ad", "#c7bfae", "#b58d78", "#9aa39a", "#d8cfb8")          # wreck boards: bare, and with what is left of their paint
POSTS = ((-2.75, 1.45, 1.98), (2.7, 1.5, 1.92), (-2.8, -1.45, 1.9), (2.75, -1.4, 1.94), (.1, -1.55, 1.86))


@model("sol_pig_shelter_01", dirt=.7, ground=None)
def shelter(m, n):
    """All of it: frame, roof, wall, trough, the bench, the rule, and what the sea brought since."""
    _sand(m), _frame(m), _roof(m), _boards(m)
    with m.at(-.45, 1.35, .04, turn=3):
        _trough(m)
    _bench(m), _rule(m), _hung(m), _strewn(m)


def _sand(m):
    """The floor: trodden hollow in the middle, blown up against the boards, running out to nothing outside."""
    x, y = np.meshgrid(np.linspace(-3.7, 3.7, 27), np.linspace(-2.75, 2.75, 21))
    r = np.maximum(np.abs(x) / 3.7, np.abs(y) / 2.75)
    round_ = r / np.maximum((np.abs(x / 3.7) ** 3 + np.abs(y / 2.75) ** 3) ** (1 / 3), 1e-6)          # an oblong with its corners blown away
    x, y = x * round_, y * round_
    ripple = .05 * np.sin(x * 2.3 + 1) * np.sin(y * 2.9) * np.clip(r * 2 - 1, 0, 1)
    z = .1 * (1 - np.clip((r + ripple - .58) / .42, 0, 1) ** 1.6 * 2.3) - .05 * np.exp(-(x / 2.) ** 2 - ((y - .3) / 1.) ** 2)
    z = z + .2 * np.exp(-((y + 1.25) / .42) ** 2) * (.6 + .4 * np.sin(x * 1.1 + 1)) * (np.abs(x) < 3.1) + m.dice.uniform(-.012, .012, x.shape)
    m.grid("sand", np.stack([x, y, z], -1), tint="#fbf6ec", vary=.03)


def _frame(m):
    """Trunks in the ground with the beams in their forks, lashed."""
    for x, y, z in POSTS:
        foot = (x * 1.03 + m.rnd(-.06, .06), y * 1.04 + m.rnd(-.05, .05), -.35)
        beach.driftwood(m, foot, (x, y, z), .105, .07, 1)
        for s in (-1, 1):                                                  # the fork the beam lies in
            tube(m, "bare", [(x, y, z - .16), (x + .03, y + s * .11, z - .02), (x + .05, y + s * .16, z + .16)], np.array([.07, .055, .035]), 6, tint="#cbbfa6", vary=.08)
        fittings.rope(m, [(x + .1 * math.cos(t), y + .1 * math.sin(t), z - .1 + .012 * k) for k, t in enumerate(np.linspace(0, 13, 14))], .012, 4, tint="tan")
    for a, b in (((-3.25, 1.45, 1.96), (3.25, 1.5, 1.9)), ((-3.25, -1.45, 1.9), (3.25, -1.42, 1.93))):
        beach.driftwood(m, a, b, .085, .05, 0)
    for x in (-2.7, 2.65):
        beach.driftwood(m, (x, -1.55, 1.98), (x, 1.56, 2.02), .07, .04, 0)
        rod(m, "bare", (x, 0, 2.1), (x, 0, 2.95), .05, 6, tint="#b9ad95")


def _roof(m):
    """Palm leaf that has sunk in the middle, with a hole the sun comes through and some leaf that was new last year."""
    roof = thatch.Sunk(5.7, 3.0, 2.04, 1.02, over=.62, rake=.3, sag=.2)
    roof.draw(m, hole=(1, .65, 1.75, .42, .78), gap=1.1)
    roof.patch(m, 1, -2.2, -1.1, .12, .5)


def _boards(m):
    """The weather side: boards off three wrecks, no two alike, a porthole in one that somebody left there."""
    with m.along((2.75, -1.42), (-2.75, -1.42), .1):
        x = .0
        while x < 5.4:
            w, top = m.rnd(.17, .3), m.rnd(1.35, 1.78)
            if m.chance(.9):
                beam(m, "dock", (x + w / 2, -.07, -.28), (x + w / 2 + m.rnd(-.04, .04), -.07 + m.rnd(-.02, .02), top), w, .035, bevel=.006, tint=m.pick(OLD), vary=.08)
            x += w + m.rnd(.008, .03)
        for z in (.45, 1.25):
            beach.driftwood(m, (-.1, .02, z), (5.6, .02, z + .05), .05, .02, 0)
    rod(m, "bare", (-2.84, -.52, -.3), (-2.8, -.54, 1.5), .05, 6, 1, tint="#b9ad95", vary=.05)
    with m.along((-2.8, -1.4), (-2.8, -.4), .1):                         # round the corner, lying this time
        for k in range(5):
            beam(m, "dock", (m.rnd(-.15, .02), -.04 * (k % 2), .1 + .25 * k), (.98 + m.rnd(-.05, .2) - .05 * k, -.04 * (k % 2), .12 + .25 * k + m.rnd(-.03, .05)), .22, .035, bevel=.006, tint=m.pick(OLD), vary=.08)


def _trough(m, long=1.75, r=.3, sides=9):
    """A log scraped hollow, charred inside, on two rests, full of fresh water with peelings in it. 330 triangles."""
    t = np.linspace(-1, 1, 9)
    wild = m.dice.uniform(.94, 1.07, (9, sides))
    a = np.linspace(math.pi, math.tau, sides)
    swell = 1 - .16 * t ** 4 + .05 * np.sin(t * 4)
    net = lambda far, up, cut=1.: np.array([[(s * long * cut, k * far * w * math.cos(q), up + k * far * w * math.sin(q)) for q, w in zip(a, ws)] for s, k, ws in zip(t, swell, wild)])
    out, inner = net(r, .44), net(r - .065, .445, .93)
    m.grid("bare", out, tint="#cdbfa6"), m.grid("bare", inner[:, ::-1], tint="#6d5f50", vary=.1)
    for side in (0, -1):                                                   # the two rims
        strip = np.stack([out[:, side], inner[:, side]], 0)
        m.grid("bare", strip[::-1] if side else strip, tint="#c8b99c")
    _ends(m, out, inner)
    y = (r - .08) * .93
    m.quads("water", [[(-long * .91, -y, .385), (long * .91, -y, .385), (long * .91, y, .385), (-long * .91, y, .385)]], tint="#9db8a4")
    for x in (-1.15, 1.1):
        rod(m, "bare", (x, -.42, .07), (x, .42, .07), .085, 7, 1, tint="#a89a80", vary=.05)
    for x, v, t2, c, inside in ((-1.1, .02, 30, "#5f8f3f", "#e8705f"), (-.3, -.06, 200, "#6f9a48", "#ec8a78"), (.45, .07, 100, "#c88a34", "#f0c96a"), (1.05, -.03, 330, "#5f8f3f", "#e8705f")):
        _rind(m, x, v, .39, t2, c, inside)


def _ends(m, out, inner):
    """The solid ends of the trough, sawn, and where the hollow stops short of them."""
    for e in (0, -1):
        side = slice(None, None, -1 if e else 1)
        full, hollow = (np.broadcast_to(q[e].mean(0) * (1, 0, 0) + (0, 0, q[e][0, 2]), q[e].shape) for q in (out, inner))
        m.grid("bare", np.stack([out[e], full])[side][::-1], tint="#b7a88c"), m.grid("bare", np.stack([inner[e], hollow])[side], tint="#6d5f50")
        rim = [inner[e][0], inner[e][-1], out[e][-1], out[e][0]]
        m.quads("bare", [rim if e == 0 else rim[::-1]], tint="#c8b99c")


def _rind(m, x, y, z, turn, paint, inside, r=.11):
    """Half a rind, floating or dropped. 50 triangles."""
    with m.at(x, y, z, turn=turn, lean=m.rnd(-25, 25)):
        lathe(m, "paint", [(0, -.05), (r * .7, -.035), (r, .03)], seg=8, limit=80, tint=paint)
        lathe(m, "paint", [(r, .03), (r * .82, .028), (r * .5, -.005), (0, -.012)], seg=8, limit=80, tint=inside)


def _bench(m):
    """A plank on two rounds of palm trunk in the shade, looking out the open side; a can, a shell for a scoop, and a lantern for whoever stays."""
    with m.at(-.95, -.82, .1, turn=-2):
        for x in (-.7, .72):
            lathe(m, "bare", [(.17, -.1), (.16, .2), (.17, .36)], x, 0, 0, 9, limit=50, tint="#b5a58c"), lathe(m, "bare", [(.17, .36), (0, .362)], x, 0, 0, 9, limit=50, tint="#cbb994")
        beam(m, "dock", (-1.05, 0, .385), (1.05, .02, .385), .32, .05, bevel=.008, vary=.05)
        lamps.hurricane(m, -.72, .02, .41, 40, "#4f8a8c")
        shells.conch(m, .5, 0, .41, 210, .22, 0)
    kitchen.jerrycan(m, -2.38, -.7, .1, 70, "aqua"), kitchen.jerrycan(m, -2.33, -1.0, .1, 20, "#e7e2d4")


def _rule(m):
    """NO RUM: on a hatch cover nailed to a trunk, a bottle struck through under it, and lettered once more, smaller, for those who ask."""
    with m.at(2.85, 2.35, .0, turn=180 - 12):
        beach.driftwood(m, (0, .06, -.4), (.04, .05, 2.02), .085, .04, 2)
        with m.at(0, 0, 1.28, lean=-3):
            for k in range(4):
                z = -.36 + .24 * k
                box(m, "paint", (-.78 + .03 * (k % 2), -.06, z - .121), (.78 - .05 * (k == 1), -.025, z + .121), bevel=.006, tint=("#ece3cc", "#e4dac0", "#efe7d2", "#e6dcc4")[k], vary=.04)
            for x in (-.55, .55):
                box(m, "bare", (x - .05, -.025, -.45), (x + .05, .01, .45), bevel=0, tint="#a89a80")
            ink = "#a5372f"
            letters.flat(m, "gloss", [(ink, letters.moved(letters.lay("NO RUM", "marker", .34, fit=1.42), z=.18))], y=-.064)
            letters.flat(m, "gloss", [("#2f5a55", letters.moved(letters.lay("por favor", "hand", .15), x=-.3, z=-.27))], y=-.064)
            with m.at(.43, -.064, -.24):
                _bottle(m), _struck(m, ink)
            fittings.bolts(m, [(x, -.06, -.36 + .24 * k) for x in (-.55, .55) for k in range(4)], plain=True)


def _bottle(m):
    """Painted flat: shoulders, neck and a label."""
    half = [(.055, -.13), (.06, -.12), (.06, .03), (.022, .08), (.022, .14)]
    loop = [*half, *[(-x, z) for x, z in half[::-1]]]
    letters.flat(m, "gloss", [("#3a5a3c", [[np.array(loop)]]), ("#e9d9a8", [[np.array([(-.05, -.08), (.05, -.08), (.05, .0), (-.05, .0)])]])], y=-.001)


def _struck(m, ink):
    a = np.linspace(0, math.tau, 21)[:-1]
    ring = lambda r: np.column_stack([r * np.cos(a), r * np.sin(a)])
    bar = np.array([(-.13, .1), (-.1, .13), (.13, -.1), (.1, -.13)])[::-1]
    letters.flat(m, "gloss", [(ink, [[ring(.175), ring(.145)[::-1]]])], y=-.004), letters.flat(m, "gloss", [(ink, [[bar]])], y=-.005)


def _hung(m):
    """Along the front beam: buckets on hooks, two floats in their net, a string of shells that knocks in the wind."""
    for x, z, c in ((-1.95, 1.2, "#d9822f"), (-1.5, 1.08, "#dfe3dc")):
        rod(m, "iron", (x, 1.5, 2.0), (x, 1.5, z + .56), .007, 4, tint="black")
        for s in (-1, 1):
            rod(m, "iron", (x, 1.5, z + .57), (x + s * .145, 1.5, z + .33), .004, 3, end="none", tint="silver")
        household.pail(m, x, 1.5, z, m.rnd(0, 90), c)
    household.pail(m, 1.75, 1.15, .07, 20, "#4f93a8", "#6f9a8a")
    beach.glass_float(m, 2.05, 1.62, 1.42, .12, "aqua", .5), beach.glass_float(m, 2.3, 1.55, 1.56, .09, "green", .38)
    beach.hung_net(m, (2.35, -1.6, 1.5), (.3, -1.62, 1.42), .75, .2, n=3)                  # put out to dry on the weather side
    with m.at(.1, -1.36, 1.55, turn=10, tip=62):                            # somebody's hat on the middle trunk
        hat(m, 0, 0, 0)
    for x in (.75, 1.0):
        rod(m, "rope", (x, 1.5, 1.95), (x, 1.5, 1.2), .004, 3, end="none", tint="cream")
        for k in range(3):
            shells.conch(m, x, 1.5, 1.22 + .22 * k, m.rnd(0, 360), .12, 0)


def _strewn(m):
    """What lies about: a trunk to sit on, rinds, husks, weed on the sand, grass where nobody treads."""
    beach.driftwood(m, (-3.35, 2.25, .1), (-1.55, 2.5, .12), .12, .12, 2)
    for x, y, c, i in ((.9, 2.05, "#c88a34", "#f0c96a"), (-1.9, .6, "#5f8f3f", "#e8705f"), (.4, .35, "#8a6a48", "#ece4d0")):
        _rind(m, x, y, .12, m.rnd(0, 360), c, i)
    gardens.tuft(m, "grass", [(-3.3, -2.2, .0), (-2.2, -2.3, .05), (3.2, -2.1, .0), (1.2, -2.4, .02), (3.35, .4, 0)], .42, 3)
    gardens.tuft(m, "straw", [(-3.5, -.6, .0), (.3, -2.35, .03), (2.4, -2.3, .03)], .36, 3)
