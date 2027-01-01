"""The Cayo Hueso light: a white cone of brick among the trees of the town, a black lantern on it, and eighty-eight iron steps inside, a number nobody
who climbed them has ever agreed on. The lantern is in lm_houses3_lantern.py, the lens in lm_houses3_lens.py."""
import math

import numpy as np

from parts import birds, fittings, furniture_light, gardens, masonry, planting, porch, signs_more, steel, walls
from parts.wear import SPLASH, STREAKS, stain
from shop import letters
from shop.colour import tint as light
from shop.order import model
from shop.outline import circle, rounded
from shop.solids import beam, box, floor, lathe, panel, plate, rod

from .lm_houses3 import BLIND, TRIM, brass, lettered
from .lm_houses3_lantern import lantern

LIME, FLOOR, INSIDE = "#eae8e0", .58, 1.95                       # the whitewash, the floor behind the door, the radius of the room there
CONE = np.array([(-.6, 3.1), (0, 3.02), (.9, 2.9), (12.5, 1.86), (15.3, 1.79), (17.1, 1.75)])          # how wide the tower is at each height
BELTS = ((12.5, .11), (12.78, .09), (15.3, .1))                  # raised rings of brick: at what height, how far they stand out
GALLERY = 17.55


@model("cayo_cayo_hueso_light", dirt=.25, soil=.4)
def hueso_light(m, n):
    """Whitewashed every spring from a bosun's chair, as far as the rope reaches."""
    shaft(m)
    belts(m)
    openings(m)
    weather(m)
    chair(m)
    room(m)
    with m.at(0, 0, GALLERY):
        lantern(m)
    entrance(m)
    garden(m)


def wide(z):
    return np.interp(z, *CONE.T)


# the tower ----------------------------------------------------------------------------------------------------

# which way it looks (0 is the back, 180 the front, as m.at turns), its sill, its width and height, how deep it goes into the wall
DOOR = (180, FLOOR, 1.1, 2.15, .95)
SLITS = ((118, 4.3, .58, .8, .4), (20, 7.2, .58, .8, .4), (272, 7.9, .58, .8, .4), (186, 11.1, .62, .86, .4))
EYES = tuple((a, 16.0, .34, .34, .3) for a in (40, 130, 220, 310))


def shaft(m, cols=96):
    """One skin from the ground to the gallery, cut round its door and windows, whose sides run upright while the wall leans."""
    holes = (DOOR,) + SLITS + EYES
    stops = sorted({round(float(z), 4) for z in np.r_[np.arange(-.6, 17.2, .9), CONE[:, 0], 12.9] if z <= 17.1} | {round(v, 4) for h in holes for v in (h[1], h[1] + h[3])})
    z = np.array(stops)
    az, gone = _columns(z, holes, cols)
    r = wide(z)[:, None]
    p = np.stack([r * np.sin(az), -r * np.cos(az), np.repeat(z[:, None], cols + 1, 1)], -1)
    lean = np.gradient(wide(z), z)[:, None]
    n = np.stack([np.sin(az), -np.cos(az), np.repeat(-lean, cols + 1, 1)], -1)
    for i in range(len(z) - 1):
        stuff, across = ("smooth", 2.4) if z[i] < 12.5 else ("whitebrick", 1.82)
        drop = [j for lo, hi, j in gone if lo - 1e-3 < (z[i] + z[i + 1]) / 2 < hi]
        uv = np.stack([az[i:i + 2] * across, np.repeat(z[i:i + 2, None], cols + 1, 1)], -1)
        m.grid(stuff, p[i:i + 2], n[i:i + 2], uv, drop=drop, tint=_limed(m, az[i:i + 2], z[i:i + 2]))


def _columns(z, holes, cols):
    """The angles at which the skin's net is cut, row by row, and which of its squares are holes. Beside a hole two columns step aside to its edges."""
    step, gone = 2 * np.pi / cols, []
    az = np.repeat(np.arange(cols + 1)[None] * step, len(z), 0)
    for turn, low, w, h, _ in holes:
        mid, half = math.radians(turn), w / 2 / wide(low + h / 2)
        lo = int(round((mid - half) / step))
        hi = max(int(round((mid + half) / step)), lo + 1)
        rows = (z > low - .001) & (z < low + h + .001)
        reach = np.arcsin(w / 2 / wide(z[rows]))
        az[rows, lo], az[rows, hi] = mid - reach, mid + reach
        gone += [(low, low + h, j) for j in range(lo, hi)]
    return az, gone


def _limed(m, az, z):
    """The whitewash, a little thinner on the weather side, greened at the foot and grey under the belts and the gallery."""
    z = z[:, None]
    wave = .5 + .5 * np.sin(az * 3 + z * .7) * np.sin(az * 5 - z * .33 + 1.3)
    foot = np.clip(1 - (z + .1) / (.55 + .9 * wave), 0, 1)
    grey = np.clip(1 - (17.1 - z) / 1.6, 0, 1) * .5 + sum(np.clip(1 - (at - z) / .9, 0, 1) * (z < at) for at, _ in BELTS) * .35 * wave
    base, green, soot = light(LIME), light("#8e9473"), light("#a8a69c")
    new = np.clip((math.radians(34) - np.abs((az - math.radians(CHAIR[0]) + np.pi) % (2 * np.pi) - np.pi)) / .1, 0, 1) * np.clip((z - CHAIR[1] + .35) / .1, 0, 1)
    base = base * (.94 + .1 * new)[..., None]
    grey = grey * (1 - .7 * new)
    c = base + (green - base) * (foot * .75)[..., None]
    c = c + (soot - c) * np.clip(grey + .16 * wave, 0, .6)[..., None]
    return c.reshape(-1, 3)


def belts(m):
    """Two double rings of brick where the keepers of 1894 built the tower higher, and the courses that step out under the gallery."""
    for z, out in BELTS:
        r = float(wide(z))
        lathe(m, "smooth", [(r - .02, z - .1), (r + out * .55, z - .07), (r + out, z - .02), (r + out, z + .03), (r + out * .5, z + .08), (r - .02, z + .1)], seg=48, limit=50, tint=LIME)
    r = float(wide(17.1))
    line = [(r - .02, 16.75)]
    for k in range(5):
        line += [(r + .03 + .055 * k, 16.78 + .15 * k), (r + .03 + .055 * k, 16.93 + .15 * k)]
    lathe(m, "whitebrick", line, seg=48, limit=30, tint="#d9d7ce")


def openings(m):
    """Deep square holes with a little sash at the back of each and an iron shutter that has not closed since the war, and round eyes under the gallery."""
    for turn, low, w, h, deep in SLITS:
        with _at(m, turn, low + h / 2, low):
            _jambs(m, w, h, deep, low)
            with m.at(0, deep - .08, 0):
                _sash(m, w, h)
            box(m, "stone", (-w / 2 - .07, -.07, -.09), (w / 2 + .07, .16, .006), bevel=.012, hide="f", tint="#cfcbbd")
            with m.at(w / 2 + .01, -.03, .02, turn=-68):
                plate(m, "iron", [(0, 0), (w - .04, 0), (w - .04, h - .05), (0, h - .05)], .018, tint=BLIND)
                for z in (.14, h - .2):
                    beam(m, "iron", (.0, -.012, z), (w - .05, -.012, z), .05, .012, up=(0, -1, 0), bevel=0, tint=BLIND)
    for turn, low, w, h, deep in EYES:
        with _at(m, turn, low + h / 2, low):
            _jambs(m, w, h, deep, low)
            r = w / 2
            ring = circle(r - .015, 14, 0, r)
            plate(m, "smooth", [(-r - .02, -.02), (r + .02, -.02), (r + .02, h + .02), (-r - .02, h + .02)], .03, holes=[ring], y=-.005, back=False, tint=LIME)
            with m.at(0, -.005, r, tip=90):
                lathe(m, "smooth", [(r + .07, 0), (r + .05, .05), (r - .02, .05), (r - .02, 0)], seg=16, limit=40, tint=LIME)
            m.quads("glass", [[(-r, .06, 0), (r, .06, 0), (r, .06, h), (-r, .06, h)]], tint="#8fa9a6", fade=.5)
            m.quads("dark", [[(-r, .2, 0), (r, .2, 0), (r, .2, h), (-r, .2, h)]], tint="black")


def _at(m, turn, mid, z):
    """A wall's frame on the cone: x along it, its face at y = 0 at the height mid, and the wall leaning back from there."""
    a = math.radians(turn)
    r = float(wide(mid))
    return m.at(r * math.sin(a), -r * math.cos(a), z, turn=turn)


def _jambs(m, w, h, deep, low, sides="lrtb", inner=None):
    """The sides of a hole, from where the wall's skin stands at their edge: it curves away from the middle, and leans. They end deep in the wall, or at the wall of a
    round room, inner from the tower's middle."""
    r, lines = float(wide(low + h / 2)), _edges(w, h, low)
    front = lambda x, z, out: (x, r - math.sqrt(float(wide(low + z)) ** 2 - x * x) - out, z)
    back = lambda x, z: (x, r - math.sqrt(inner ** 2 - x * x) if inner else deep, z)
    for key in sides:
        line, out = lines[key], .0016 if key in "tb" else .0003          # between its columns the skin runs straight, and up to that much further in
        m.quads("smooth", [[front(*a, out), front(*b, out), back(*b), back(*a)] for a, b in zip(line, line[1:])], tint=LIME)


def _edges(w, h, low):
    """The four edges of a hole as points (x, z), in the order its sides need them. The upright ones start a little lower, behind the sill."""
    xs = np.linspace(-w / 2, w / 2, 7)
    ups = [-.02] + [float(z) - low for z in CONE[:, 0] if low < z < low + h] + [h]
    return dict(b=[(x, 0) for x in xs], r=[(w / 2, z) for z in ups], t=[(x, h) for x in xs[::-1]], l=[(-w / 2, z) for z in ups[::-1]])


def _sash(m, w, h):
    m.quads("dark", [[(-w / 2, .075, 0), (w / 2, .075, 0), (w / 2, .075, h), (-w / 2, .075, h)]], tint="black")
    m.quads("glass", [[(-w / 2, .05, 0), (w / 2, .05, 0), (w / 2, .05, h), (-w / 2, .05, h)]], tint="#90a8a6", fade=.5)
    for a, b in (((-w / 2 + .02, 0), (-w / 2 + .02, h)), ((w / 2 - .02, 0), (w / 2 - .02, h)), ((0, 0), (0, h)), ((-w / 2, .02), (w / 2, .02)), ((-w / 2, h - .02), (w / 2, h - .02)), ((-w / 2, h / 2), (w / 2, h / 2))):
        beam(m, "gloss", (a[0], .03, a[1]), (b[0], .03, b[1]), .04, .035, up=(0, -1, 0), bevel=0, end="none", tint=TRIM)


def weather(m):
    """Rust from the gallery's bolts, grey runs under the sills, a green foot, and brick where the lime did not hold."""
    girdle(m, "splash", .04, .8, .8)
    girdle(m, "streaks", 12.4, 2.6, .55)
    girdle(m, "streaks", 15.2, 1.4, .5)
    for turn, z, w, h in ((147, .5, 1.3, .8), (60, .62, 1.9, 1.1), (112, 3.75, 1.1, .9), (235, 1.0, 1.0, 1.3), (318, 2.9, 1.5, 1.), (262, 7.35, 1.1, .8), (30, 9.2, 1.2, 1.5)):
        fallen(m, turn, z, w, h, m.rnd(.42, .55))
    for k in range(13):
        mark(m, m.rnd(0, 360), m.rnd(16.1, 16.7), m.rnd(.18, .34), m.rnd(.7, 2.2), m.pick(("rustrun", "drip", "rustwide")), .45)
    for z, _ in BELTS[:1] + BELTS[2:]:
        for k in range(9):
            mark(m, m.rnd(0, 360), z - .1, m.rnd(.2, .4), m.rnd(.6, 1.9), "drip", .4)
    under_sills(m)
    for a, b in zip(CONE, CONE[1:]):          # the lightning's way down, a strap of copper gone green
        t = math.radians(338)
        p, q = ((r + .012) * np.array([math.sin(t), -math.cos(t), 0]) + (0, 0, z) for z, r in (a, b))
        beam(m, "paint", p, q, .05, .02, up=(math.sin(t), -math.cos(t), 0), bevel=0, cut=3., tint="#7fa593")
    for k in range(7):
        mark(m, 150 + m.rnd(-170, 210), m.rnd(3., 9.), m.rnd(.3, .5), m.rnd(.8, 1.6), "drip", .3)


def under_sills(m):
    """What runs off both ends of each window sill, and the rust of the shutter's hinges."""
    for turn, low, w, _, _ in SLITS:
        for s in (-1, 1):
            mark(m, turn + math.degrees(s * (w / 2 + .03) / wide(low)), low - .1, .2, m.rnd(.9, 1.8), "drip", .6)
        mark(m, turn + math.degrees((w / 2 + .1) / wide(low)), low - .05, .22, m.rnd(.6, 1.2), "rustrun", .6)


def girdle(m, kind, z, h, strength, cols=96):
    """Streaks down from z, or splash up from it, all round the cone but for the door."""
    (v0, v1), (low, high) = (STREAKS, (z - h, z)) if kind == "streaks" else (SPLASH, (z, z + h))
    a = np.linspace(0, 2 * np.pi, cols + 1)
    zs = np.linspace(low, high, 3)
    net = np.array([np.stack([(wide(q) + .006) * np.sin(a), -(wide(q) + .006) * np.cos(a), np.full(cols + 1, q)], -1) for q in zs])
    turns = max(1, round(2 * np.pi * wide(z) / h / 4))
    uv = np.array([np.stack([a / (2 * np.pi) * turns, np.full(cols + 1, v)], -1) for v in np.linspace(v0 + .004, v1 - .004, 3)])
    door = [k for k in range(cols) if abs((a[k] + a[k + 1]) / 2 - np.pi) * wide(z) < DOOR[2] / 2 + .2] if low < DOOR[1] + DOOR[3] and high > DOOR[1] else None
    m.grid("atlas_grime", net, np.broadcast_to(np.stack([np.sin(a), -np.cos(a), 0 * a], -1), net.shape), uv, drop=door, fade=strength)


def fallen(m, turn, z, w, h, much=.5):
    """A place where the lime has come away in the salt and the brick of 1848 looks out. It follows the cone."""
    xs, zs = np.linspace(-w / 2, w / 2, 9), np.linspace(z - h / 2, z + h / 2, 7)
    gx, gz = np.meshgrid(xs, zs)
    a, r = math.radians(turn) + gx / wide(z), np.interp(gz, *CONE.T) + .005
    far = np.hypot(gx / (w / 2), (gz - z) / (h / 2)) + m.dice.normal(0, .16, gx.shape)
    edge = (abs(gx) > w * .49) | (abs(gz - z) > h * .49)
    fade = np.where(edge, .2, .3 + much * np.clip(1.25 - far, 0, 1))
    net = np.stack([r * np.sin(a), -r * np.cos(a), gz], -1)
    m.grid("spallbrick", net, np.stack([np.sin(a), -np.cos(a), 0 * a], -1), np.stack([gx, gz], -1) + m.dice.uniform(0, 5, 2), fade=fade.ravel(), tint="#e6ded2")


def mark(m, turn, z, w, h, kind, strength):
    """A stain that lies on the leaning wall."""
    slope = float(wide(z - h) - wide(z)) / h
    with _at(m, turn, z, z), m.at(0, -.006, 0, tip=-math.degrees(math.atan(slope))):
        stain(m, kind, 0, 0, w, h, strength)


CHAIR = (213, 9.4)                                               # where the man with the brush has got to


def chair(m):
    """A bosun's chair on two ropes from the gallery: this year's whitewash has come down as far as its plank, and the man has gone to lunch."""
    turn, z = CHAIR
    with m.at(0, 0, 0, turn=turn):
        y = -2.5
        beam(m, "bare", (0, -1.9, GALLERY + .1), (0, -2.7, GALLERY + .1), .09, .09, tint="#b9a98a")
        lathe(m, "iron", [(0, -.05), (.05, -.05), (.07, 0), (.05, .05), (0, .05)], 0, y, GALLERY - .03, 8, tint="black")
        rod(m, "rope", (0, y, GALLERY), (0, y, z + .95), .012, 5, end="none", tint="#cbbf9f")
        rod(m, "rope", (.05, y, GALLERY), (.07, y + .1, 1.4), .01, 4, end="none", tint="#cbbf9f")
        for s in (-1, 1):
            rod(m, "rope", (0, y, z + .95), (s * .3, y, z), .011, 5, end="none", tint="#cbbf9f")
        box(m, "bare", (-.36, y - .13, z - .03), (.36, y + .13, z + .01), bevel=.006, tint="#d8cbb0")
        rod(m, "rope", (.3, y, z), (.42, y, z - .25), .006, 4, end="none", tint="#cbbf9f")
        lathe(m, "zinc", [(0, 0), (.1, 0), (.14, .26), (.145, .27), (.13, .26), (.12, .2), (0, .2)], .42, y, z - .58, 12, limit=40)
        lathe(m, "paint", [(0, .21), (.122, .21)][::-1], .42, y, z - .58, 12, tint="clean")
        rod(m, "bare", (.38, y, z - .42), (.5, y - .02, z - .1), .014, 5, tint="#b08d5c")


# the foot of the stair ------------------------------------------------------------------------------------------

def room(m):
    """What one sees through the open door: a round room, checkered, with the iron stair winding up out of sight."""
    z0, z1 = FLOOR, 4.4
    with _at(m, 180, FLOOR + DOOR[3] / 2, FLOOR):
        _, _, w, h, deep = DOOR
        _jambs(m, w, h, deep, FLOOR, "lrt", INSIDE)
        box(m, "stone", (-w / 2 - .0, -.22, -.1), (w / 2 + .0, .62, .006), bevel=.012, hide="b", tint="#bdb7a8")
    gap = math.asin(.55 / INSIDE)
    for lo, hi, foot in ((gap, 2 * np.pi - gap, z0), (-gap, gap, z0 + DOOR[3])):          # the wall all round, and the piece over the door
        b = (np.linspace(hi, lo, 21) if foot == z0 else np.arcsin(np.linspace(.55, -.55, 7) / INSIDE)) + np.pi / 2          # over the door cut like the lintel
        net = np.array([np.stack([INSIDE * np.cos(b), INSIDE * np.sin(b), np.full(len(b), z)], -1) for z in (foot, z1)])
        m.grid("smooth", net, -net * (1, 1, 0) / INSIDE, np.array([np.stack([b * 2, np.full(len(b), z)], -1) for z in (foot, z1)]), tint="#d8d5c8")
    floor(m, "checker", circle(2.5, 24), FLOOR, cut=1.)
    floor(m, "dark", circle(INSIDE + .1, 20), z1, flip=True, tint="charcoal")
    with m.at(0, -.3, FLOOR):
        steel.spiral(m, 3.7, 1.35, turn=330, tint="#2c2f30", first=100, landing=False)
    fittings.bulb(m, .55, .55, 3.35, .05, cord=1.)


# at the door -------------------------------------------------------------------------------------------------------

def entrance(m):
    """Brick steps, the iron door folded back against the wall, and what visitors should know."""
    masonry.bricksteps(m, 1.62, 3, 0, 2.86, 0, 0, FLOOR / 3, .29, .12)
    r = float(wide(FLOOR + 1))
    with m.along((2, r), (-2, r)):
        with m.at(2 + .58, -.06, FLOOR + .03, turn=-7):          # the leaf, hinged on its right, swung round to the wall
            _iron_leaf(m, 1.02, 2.08)
    for turn, draw in ((157, _hours), (133, lambda q: brass(q, 0, 0, .46, .3, [("CAYO HUESO LIGHT", "roman", .085, .38, .04), ("FIRST LIT 1848", "roman", .03, .28, .032), ("DIMMED 1969", "roman", -.02, .24, .028),
                                                                                     ("COMPLAINTS ABOUT THE GLARE", "typed", -.07, .36, .02), ("ARE NO LONGER TAKEN", "typed", -.1, .28, .02)]))):
        with _at(m, turn, 1.6, 1.6), m.at(0, -.01, 0, tip=-5):
            draw(m)
    with _at(m, 197, 2.75, 2.72):
        fittings.gooseneck(m, .18, .03, .55, .5, .17, "black", plain=False)
    with _at(m, 322, .7, .7), m.at(0, -.005, 0, tip=-7.6):
        fittings.tap_and_hose(m, 0, 0, 0, plain=True)
    tally(m, -1.95, 3.45)
    birds.cock(m, .48, 3.28, FLOOR * 2 / 3, 250, "standing")


def _iron_leaf(m, w, h):
    """A door of sheet iron with strap hinges and rows of rivets."""
    plate(m, "iron", [(0, 0), (w, 0), (w, h), (0, h)], .03, y=-.015, tint=BLIND)
    for side, y in ((1, -.022), (-1, .022)):
        for z in (.1, h * .5, h - .1):
            beam(m, "iron", (.01, y, z), (w - .01, y, z), .09, .014, up=(0, -1, 0), bevel=.003, tint=BLIND)
        for x in (.05, w - .05):
            beam(m, "iron", (x, y, .0), (x, y, h), .08, .012, up=(0, -1, 0), bevel=.003, tint=BLIND)
        steel.nuts(m, [(x, y * 1.35, z) for z in (.1, h * .5, h - .1) for x in np.linspace(.12, w - .12, 6)], (0, -side, 0), .013, BLIND)
    lathe(m, "iron", [(0, 0), (.03, .01), (.03, .03), (0, .04)], w - .12, 0, h * .46, 8, tint="black")


def _hours(m):
    """A small enamel board about hours and heart conditions."""
    with m.at(0, -.01, 0):
        lettered(m, rounded(.5, .62, .03), [("OPEN", "roman", BLIND, 0, .22, .3, .07), ("sunrise to lunch", "script", "#8d3a30", 0, .13, .4, .06), ("NO HEELS", "plain", BLIND, 0, .03, .3, .05),
                                            ("NO PARROTS", "plain", BLIND, 0, -.045, .34, .05), ("NO REFUNDS HALF WAY", "plain", BLIND, 0, -.12, .42, .05), ("the keeper", "script", BLIND, 0, -.21, .28, .05)], "#eceadf", rim=BLIND, thick=.018, age=.3, back=True)


def tally(m, x, y):
    """The board by the steps: how many there are, and what those who counted made of it."""
    with m.at(x, y, 0, turn=168):
        for s in (-1, 1):
            beam(m, "gloss", (s * .5, .03, -.3), (s * .5, .03, 1.62), .08, .08, tint=TRIM)
            porch.plate_cap(m, s * .5, .03, 1.62, .1, TRIM, .05)
        with m.at(0, 0, 1.06):
            lettered(m, [(-.46, -.5), (.46, -.5), (.46, .5), (-.46, .5)], [("88 STEPS", "slab", TRIM, 0, .33, .76, .17), ("says the keeper", "script", "#d9b45a", 0, .19, .5, .08), ("You say:", "plain", TRIM, -.26, .06, .28, .065)], BLIND, rim="#d9b45a", age=.5, back=True)
            for k, (name, score) in enumerate((("87", 13), ("88", 4), ("89", 11), ("never again", 9))):
                z = -.05 - k * .115
                _name(m, name, -.28 if k < 3 else -.2, z, .1 if k < 3 else .34)
                _strokes(m, -.14 if k < 3 else .05, z, score)


def _name(m, text, x, z, w):
    letters.flat(m, "paint", [("#e9e6da", letters.moved(letters.lay(text, "hand", fit=(w, .075), fine=.05), x, z))], -.0335)


def _strokes(m, x, z, count):
    """Chalk strokes in fives."""
    q = []
    for k in range(count):
        five, one = divmod(k, 5)
        a = x + five * .13 + one * .02
        b = (a, z - .03, a + m.rnd(-.004, .004), z + .03) if one < 4 else (a - .09, z - .02, a - .005, z + .022)
        way = np.array([b[3] - b[1], -(b[2] - b[0])]) / math.hypot(b[2] - b[0], b[3] - b[1]) * .0035
        q.append([(b[0] - way[0], -.0375, b[1] - way[1]), (b[0] + way[0], -.0375, b[1] + way[1]), (b[2] + way[0], -.0375, b[3] + way[1]), (b[2] - way[0], -.0375, b[3] - way[1])])
    m.quads("paint", q, tint="#e9e6da")


# round the foot -----------------------------------------------------------------------------------------------------

def garden(m):
    """A ring of old paving bricks round the foot, beds in it that have filled up with whatever likes shade, and a bench to get one's breath back on."""
    lathe(m, "concrete", [(3.96, -.6), (3.96, .04), (3.86, .045)], seg=40, limit=40, tint="#a79f90")
    floor(m, "brickfloor", circle(3.87, 40), .035, cut=1.1, tint="#d9c6b4")
    for a0, a1, mix in ((196, 250, "shade"), (286, 335, "show"), (8, 36, "yard")):
        t = np.radians(np.linspace(a0, a1, 6))
        ring = [(2.9 * math.cos(v), 2.9 * math.sin(v)) for v in t] + [(3.75 * math.cos(v), 3.75 * math.sin(v)) for v in t[::-1]]
        for q in ([ring[i], ring[11 - i], ring[10 - i], ring[i + 1]] for i in range(5)):
            floor(m, "soil", q, .05, cut=3., tint="#8a7460")
        planting.thicket(m, [ring[0], ring[11], ring[6], ring[5]], mix, .8, (), .9, rim=None, ground=None, plain=True)
        masonry.edging(m, ring[6:], "tooth")
    with m.at(3.1 * math.cos(2.45), 3.1 * math.sin(2.45), .035):
        gardens.spiky(m, "yucca", 1.1, .5, plain=True)
    furniture_light.bench(m, 3.35 * math.cos(1.0), 3.35 * math.sin(1.0) - .1, .035, 1.3, -32, tint=BLIND)
