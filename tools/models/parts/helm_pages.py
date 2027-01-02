"""What is drawn on a helm: the small signs on its switches, and what its screens show until the game draws on them itself.

Everything lies in a face's own frame: x to the right, y up, z out towards the eye.
"""
import numpy as np

from shop import letters
from shop.mesh import unit
from shop.outline import arc, circle, fill, oblong

LIT, DIM, SEA, SHOAL, LAND, NIGHT = "#c4ced0", "#60747c", "#08304a", "#1b5d78", "#8d7d50", "#060c10"
LAYER = .7          # metres between two layers whose numbers differ by 1
GREEN, AMBER, RED, BLUE = "#2a9c4c", "#c4821a", "#c8301e", "#2472ab"


def of(plain, few, many):
    """How many corners and the like: few if a thing is drawn plainly."""
    return few if plain else many


def stroke(m, line, w, z=0., closed=False, stuff="led", tint=LIT):
    """A line of even width w through points (x, y)."""
    p = np.asarray(line, float)
    q = np.concatenate([p[-1:], p, p[:1]]) if closed else np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    a, b = unit(q[1:-1] - q[:-2]), unit(q[2:] - q[1:-1])
    mid = unit(a + b + 1e-9)
    off = np.column_stack([-mid[:, 1], mid[:, 0]]) * (w / 2 / np.maximum((mid * a).sum(1), .5))[:, None]
    left, right = (np.column_stack([v, np.full(len(p), z)]) for v in (p + off, p - off))
    if closed:
        left, right = np.append(left, left[:1], 0), np.append(right, right[:1], 0)
    m.quads(stuff, np.stack([right[:-1], right[1:], left[1:], left[:-1]], 1), tint=tint)


def area(m, outline, z=0., stuff="led", tint=LIT, holes=()):
    """A flat patch of any shape."""
    p, t = fill(np.asarray(outline, float), holes)
    m.put(stuff, np.column_stack([p, np.full(len(p), z)]), t, np.tile((0, 0, 1.), (len(p), 1)), tint=tint)


def words(m, text, x, y, high, z=0., tint=LIT, stuff="led", fine=.07):
    """Writing with its middle at x, y."""
    with m.at(x, y, 0, tip=-90):
        letters.flat(m, stuff, [(tint, letters.lay(text, "plain", high=high, fine=fine))], -z)


# signs on switches, in a square from -1 to 1 ------------------------------------------------------------------

def _rays(a, b, ways):
    return [(False, [(a * np.cos(w), a * np.sin(w)), (b * np.cos(w), b * np.sin(w))]) for w in np.radians(ways)]


def _waves(y):
    return False, [(x, y + .13 * (-1) ** k) for k, x in enumerate(np.linspace(-.85, .85, 7))]


def _blade(turn):
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
    return True, np.array([(0, .12), (.34, .5), (.2, .92), (-.16, .8)]) @ np.array([(c, s), (-s, c)])


SIGNS = dict(
    nav_lights=[(True, circle(.4, 10)), *_rays(.62, .98, range(0, 360, 45))],
    deck_lights=[(True, [(-.34, .85), (.34, .85), (.62, .25), (-.62, .25)]), (False, [(-.5, 0), (-.85, -.8)]), (False, [(0, 0), (0, -.8)]), (False, [(.5, 0), (.85, -.8)])],
    cabin_lights=[(False, [(-.26, -.35), *arc(.56, 235, -55, 9, 0, .28), (.26, -.35)]), (False, [(-.26, -.58), (.26, -.58)]), (False, [(-.18, -.82), (.18, -.82)])],
    blower=[_blade(0), _blade(120), _blade(240)],
    bilge=[_waves(-.75), _waves(-.35), (False, [(0, -.1), (0, .85)]), (False, [(-.32, .5), (0, .88), (.32, .5)])],
    horn=[(True, [(-.85, -.22), (-.85, .22), (-.35, .22), (.25, .68), (.25, -.68), (-.35, -.22)]), (False, arc(.4, -50, 50, 4, .25, 0)), (False, arc(.7, -50, 50, 5, .25, 0))],
    windlass=[(False, [(0, .5), (0, -.85)]), (True, circle(.2, 7, 0, .7)), (False, [(-.42, .26), (.42, .26)]), (False, arc(.78, 195, 345, 7, 0, -.08))],
    wipers=[(False, arc(1.35, 48, 132, 6, 0, -.75)), (False, arc(.5, 48, 132, 4, 0, -.75)), (False, [(.34, -.38), (.9, .26)]), (False, [(-.34, -.38), (-.9, .26)]), (False, [(0, -.75), (.42, .48)])],
    autopilot=[(True, circle(.85, 12)), (True, [(0, .6), (.3, -.45), (0, -.2), (-.3, -.45)])],
)


def sign(m, what, size=.006, z=0., tint=LIT, stuff="led", w=.17):
    """A small white sign about 0, 0, twice size across."""
    for closed, line in SIGNS[what]:
        stroke(m, np.asarray(line, float) * size, w * size, z, closed, stuff, tint)


# what a screen shows, w by h ----------------------------------------------------------------------------------

def page(m, what, w, h, plain=False):
    """A picture of a chart, a radar, the engines or her systems, in front of a screen's face. 100 to 700 triangles, plain 30 to 120."""
    with m.at(0, 0, 0, size=h / 2):
        m.turned = m.turned @ np.diag([1, 1, LAYER * 2 / h])          # the layers as far apart on a small screen as on a large one, or they would flicker
        dict(chart=_chart, radar=_radar, engine=_engine, systems=_systems)[what](m, w / h, plain)


def _bar(m, a, title, figures, plain):
    """The line along the top with what matters."""
    area(m, oblong(2 * a, .2, 0, .9), .004, tint=NIGHT)
    if not plain:
        words(m, title, -a + .07 * len(title), .9, .08, .007, DIM), words(m, figures, a - .055 * len(figures), .9, .09, .007)


def _shore(m, a, plain):
    """Land to port, and the shallows off it."""
    y = np.linspace(-1, .8, of(plain, 11, 46))
    coast = a * (-.42 - .2 * y + .05 * np.sin(3.1 * y + 1) + .035 * np.sin(7.3 * y) + .018 * np.sin(17 * y + 2))
    for k, (off, tint) in enumerate(((.3, "#0e4562"), (.14, SHOAL), (0, LAND))[plain:]):
        x = coast + off * a * (1 + .25 * np.sin(5 * y + k))
        m.grid("led", np.array([[(-a, v, .0015 + .0015 * k), (u, v, .0015 + .0015 * k)] for u, v in zip(x, y)]), tint=tint)


def _chart(m, a, plain):
    area(m, oblong(2 * a, 2), 0, tint=SEA)
    _shore(m, a, plain)
    u = np.linspace(0, 2 * np.pi, of(plain, 10, 33))[:-1]
    isle = np.column_stack([np.cos(u) * 1.5, np.sin(u)]) * (.15 * (1 + .16 * np.sin(3 * u) + .08 * np.sin(5 * u + 1)))[:, None]
    area(m, isle * 1.5 + (a * .58, .36), .002, tint=SHOAL), area(m, isle + (a * .58, .36), .0045, tint=LAND)
    stroke(m, [(a * .12, -.95), (a * .1, -.35), (a * .2, .2), (a * .05, .78)], .018, .006, tint="#a83f78")
    area(m, [(a * .1, -.2), (a * .1 + .075, -.42), (a * .1, -.36), (a * .1 - .075, -.42)], .009, tint=LIT)
    if not plain:
        for r in (.3, .6):
            stroke(m, circle(r, 26) + (a * .1, -.3), .006, .007, True, tint="#5f93a4")
        for x, y, tint in ((.34, -.55, RED), (.3, .1, GREEN), (.42, -.15, RED), (.17, .5, GREEN)):
            area(m, circle(.024, 6) + (a * x, y), .008, tint=tint)
        for x, y, n in ((.62, -.5, "18"), (.75, -.1, "24"), (.3, .55, "9"), (.85, .25, "31"), (.35, -.8, "12")):
            words(m, n, a * x, y, .055, .006, "#6f9cac")
    _bar(m, a, "CHART", "HDG 012  SOG 0.0", plain)


def _radar(m, a, plain):
    area(m, oblong(2 * a, 2), 0, tint=NIGHT)
    area(m, np.concatenate([[(0, -.1)], arc(.86, 62, 100, 5, 0, -.1)]), .002, tint="#103a24")
    for r in (.29, .575, .86):
        stroke(m, circle(r, of(plain, 14, 40)) + (0, -.1), .008, .004, True, tint="#2a8a50")
    stroke(m, [(0, -.1), (0, .76)], .01, .005, tint=LIT)
    echoes = [(-.5, .28, .1), (-.42, .42, .08), (-.6, .1, .07), (.3, .2, .035), (.16, -.48, .03), (.55, -.3, .04)]
    for k, (x, y, r) in enumerate(echoes):
        area(m, circle(r, 7) * (1 + .5 * (k % 2), 1) + (x, y), .006, tint=AMBER if k < 3 else "#c8ac30")
    if not plain:
        stroke(m, [(-.86, -.1), (.86, -.1)], .005, .004, tint="#1d5c38")
        for k, text in enumerate(("RNG", "1.5", "GAIN", "AUTO", "SEA", "40")):
            words(m, text, -a + .2, .6 - .2 * k - .06 * (k % 2 == 0), .07, .004, DIM if k % 2 == 0 else LIT)
    _bar(m, a, "RADAR", "HDG UP", plain)


def _dial(m, x, y, r, share, tint, text, plain):
    """Three quarters of a circle that fills up."""
    n = of(plain, 8, 24)
    stroke(m, arc(r, 225, -45, n, x, y), r * .13, .002, tint="#24343a")
    stroke(m, arc(r, 225, 225 - max(270 * share, 8), max(2, round(n * share)), x, y), r * .13, .004, tint=tint)
    if not plain:
        words(m, text[0], x, y, r * .42, .004), words(m, text[1], x, y - r * .62, r * .17, .004, DIM)


def _engine(m, a, plain):
    area(m, oblong(2 * a, 2), 0, tint=NIGHT)
    for s in (-1, 1):
        _dial(m, s * a * .5, .22, min(.46, a * .36), .02, BLUE, ("0", "RPM"), plain)
        for k, (share, tint) in enumerate(((.08, GREEN), (.1, GREEN), (.82, LIT))):
            x0, x1, y = s * a * .5 - a * .34, s * a * .5 + a * .34, -.5 - .17 * k
            area(m, [(x0, y - .03), (x1, y - .03), (x1, y + .03), (x0, y + .03)], .002, tint="#24343a")
            area(m, [(x0, y - .03), (x0 + (x1 - x0) * share, y - .03), (x0 + (x1 - x0) * share, y + .03), (x0, y + .03)], .004, tint=tint)
            if not plain:
                words(m, ("OIL", "TEMP", "FUEL")[k], x0 + .1, y + .075, .05, .004, DIM)
    stroke(m, [(0, -.9), (0, .7)], .008, .002, tint="#24343a")
    _bar(m, a, "ENGINES", "P      S", plain)


def _systems(m, a, plain):
    area(m, oblong(2 * a, 2), 0, tint=NIGHT)
    half = np.array([(0, .74), (.13, .5), (.2, .15), (.21, -.5), (.18, -.8)])
    stroke(m, np.concatenate([half, (half * (-1, 1))[::-1]]), .016, .002, tint=LIT)
    for k, (share, tint) in enumerate(((.82, AMBER), (.64, BLUE), (.3, DIM), (.91, GREEN))):
        s, x = (-1, 1)[k % 2], (-1, 1)[k % 2] * a * .63
        y = .32 if k < 2 else -.48
        area(m, oblong(a * .42, .46, x, y), .002, tint="#1a262b")
        area(m, oblong(a * .42, .46 * share, x, y - .23 * (1 - share)), .004, tint=tint)
        stroke(m, [(x - s * a * .24, y), (s * .22, y)], .006, .002, tint="#3a4c52")
        if not plain:
            words(m, ("FUEL", "WATER", "WASTE", "BATTERY")[k], x, y + .31, .06, .004, DIM), words(m, f"{share * 100:.0f}%", x, y - .1, .09, .006, NIGHT if share > .5 else LIT)
    _bar(m, a, "SYSTEMS", "SHORE POWER", plain)
