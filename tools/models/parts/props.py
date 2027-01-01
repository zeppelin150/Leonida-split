"""Small scanned things people leave about: chairs, bins, drums, lamps, crates, tools, and a few we make ourselves.

Each stands on z = 0 with its middle at the origin and its front to +y.
    props.prop(m, "chair_plastic", 1.2, .8, turn=20, tint="seafoam")
    props.pile(m, ["binbag", "binbag", "carton", "tyre"], 3, 1)     # a heap that has settled
    props.bins(m, 4, 0)                        # ready groups: a wall behind them at y = 0, and they stand towards +y
On a wall, in the wall's own frame (outside is -y):
    props.hang(m, "aircon", 2., 2.6)
    props.lean(m, "spade", 3.)
    props.bins(m, 4, 0, turn=180)
Run forge.py textures props once; it makes the meshes in build/props and the pictures.
"""
import functools
import math

import numpy as np

from shop import stuffs
from shop.colour import shade as darker
from shop.mesh import spin, unit
from shop.places import PROPS as FOLDER
from shop.solids import box, lathe, tube

from .household import OWNERS, aside, bottles, broom, coil, coolbox, crate, floats, pail, pallet, plastic_crate, trap, trap_float  # noqa: F401 (they are called as props. too)

stuffs.add("atlas_props", "props", 1., gain=1.1, metal=1., two=True)

# width, depth, height in metres, and triangles. The light form of each has about a quarter of them.
PROPS = {
    # walls, roofs and lights
    "aircon": (0.8, 0.37, 0.93, 1999), "aircon_clean": (0.8, 0.37, 0.93, 1999), "hose": (0.47, 0.25, 0.56, 2000), "powerbox": (0.52, 0.43, 1.12, 1000),
    "powerbox_wide": (0.92, 0.43, 1.12, 1099), "fusebox": (0.35, 0.1, 0.5, 400), "camera": (0.14, 0.39, 0.21, 900), "yardlight": (0.32, 0.41, 0.53, 900),
    "lamp_bulkhead": (0.21, 0.1, 0.32, 899), "lamp_barn": (0.15, 0.25, 0.34, 899), "lamp_cage": (0.21, 0.21, 0.38, 1100), "lamp_bracket": (0.38, 0.81, 1.67, 1400),
    "lamppost": (0.7, 0.38, 3.87, 1799), "lamp_hang": (0.54, 0.54, 1.36, 999), "floodlight": (0.27, 0.28, 0.18, 800), "fan": (1.47, 1.47, 0.52, 1299),
    # seats and tables
    "chair_plastic": (0.64, 0.63, 0.88, 900), "chair_white": (0.43, 0.54, 0.96, 724), "chair_blue": (0.51, 0.53, 1.01, 1000), "chair_cafe": (0.6, 0.47, 0.86, 1400),
    "table_cafe": (0.69, 0.69, 0.73, 900), "chair_school": (0.51, 0.61, 0.91, 1000), "desk_school": (0.61, 0.47, 0.76, 999), "rocker": (0.71, 0.83, 0.99, 1899),
    "bench": (0.93, 0.4, 0.71, 630), "daybed": (1.97, 0.85, 1.13, 1498), "stool_bar": (0.49, 0.49, 0.75, 1199), "stool_leather": (0.3, 0.31, 0.76, 1299),
    "stool_steel": (0.46, 0.47, 1.02, 999), "stool_white": (0.38, 0.41, 0.58, 498), "table_long": (1.92, 0.91, 0.77, 600), "table_fold": (0.53, 0.55, 0.44, 1000),
    "picnic": (3.02, 2.24, 0.74, 1300),
    # things that hold things
    "bin": (0.53, 0.46, 0.8, 1000), "bin_rusty": (0.63, 0.45, 0.74, 1300), "binbag": (0.53, 0.47, 0.57, 900), "drum": (0.63, 0.64, 0.93, 700),
    "drum_red": (0.56, 0.56, 0.88, 600), "drum_plastic": (0.49, 0.48, 0.88, 700), "drum_rust": (0.59, 0.59, 0.86, 1199), "barrel": (0.74, 0.76, 0.87, 800),
    "crate_wood": (0.82, 0.41, 0.35, 899), "crate_chest": (1.17, 0.53, 0.46, 800), "crate_plastic": (0.51, 0.41, 0.25, 1200), "carton": (0.39, 0.52, 0.34, 500),
    "tote": (0.89, 0.63, 0.43, 1000), "jerrycan": (0.35, 0.17, 0.45, 799), "jerrycan_green": (0.36, 0.17, 0.5, 799), "fuelcan": (0.27, 0.34, 0.32, 700),
    "gas": (0.33, 0.34, 0.55, 899), "gas_small": (0.29, 0.29, 0.45, 900), "jug": (0.17, 0.13, 0.27, 498), "bucket": (0.37, 0.34, 0.55, 800),
    "tub": (0.61, 0.62, 0.35, 899), "pot_clay": (0.27, 0.26, 0.22, 600), "planter": (0.91, 0.41, 0.42, 800), "planter_long": (1.25, 0.46, 0.45, 899),
    "planter_tall": (0.91, 0.65, 0.85, 900), "crate_army": (0.81, 0.47, 0.3, 899), "ammo_box": (0.26, 0.09, 0.18, 599), "sack_cement": (0.46, 0.7, 0.18, 400),
    # by the sea
    "lifering": (0.78, 0.16, 0.84, 899), "lifejacket": (0.45, 0.12, 0.65, 1000), "buoy": (1.06, 0.95, 2.66, 1500), "marker": (3, 3, 6.83, 1799),
    # yards, sheds and bars
    "stepladder": (0.5, 0.96, 1.33, 998), "ladder": (0.66, 0.1, 2.13, 1200), "tyre": (0.6, 0.6, 0.17, 700), "barrier": (1.54, 0.63, 0.83, 500),
    "barrier_plain": (1.56, 0.44, 1.11, 500), "cannon": (0.94, 2.3, 0.78, 2199), "shark": (0.76, 0.35, 0.43, 1400), "lion": (0.32, 0.21, 0.44, 1400),
    "gnome": (0.26, 0.21, 0.6, 1200), "cat": (0.15, 0.25, 0.28, 900), "firepit": (1.44, 1.43, 0.39, 1099), "generator": (0.81, 0.57, 0.58, 2200),
    "compressor": (0.58, 1.68, 1.18, 2399), "handtruck": (0.59, 0.69, 1.4, 1300), "spade": (0.17, 0.05, 1.1, 498), "wateringcan": (0.19, 0.45, 0.2, 899),
    "hydrant": (0.27, 0.32, 0.8, 1500), "toolbox": (0.4, 0.22, 0.23, 700), "lantern": (0.12, 0.1, 0.29, 1500), "car_cover": (1.8, 4.37, 1.41, 2000),
    "chalkboard": (0.7, 0.58, 1.15, 600), "sign_wet": (0.3, 0.36, 0.63, 228), "tv": (0.4, 0.35, 0.41, 700), "radio": (0.59, 0.15, 0.39, 1000),
    "boots": (0.29, 0.27, 0.37, 898), "dartboard": (0.45, 0.04, 0.45, 299), "rack": (0.92, 0.6, 1.9, 1100), "ball": (0.22, 0.22, 0.22, 400),
    "chest": (0.96, 0.52, 0.62, 1300),
}

# Pale things that were made to take any paint, and what they wear when nobody says.
PALE = {
    "crate_plastic": ("#c9502a", "#2f5f9e", "#b0302c", "#3b7f58", "#d3a72f", "#d8d6cc"), "drum": ("#2f5f9e", "#3f6f63", "#b0452c", "#c9a23a", "#4c5358"),
    "gas": ("#e4e2da", "#e4e2da", "#b9c2c4", "#a33a2c"), "table_long": ("#5b7f92", "#e4e0d4", "#6f9a8a"),
}
PLAIN = {"crate_wood": crate, "crate_plastic": plastic_crate}  # the light form of these is made by hand: the one scan turns to a polished chest, the other stays dear
LYING = ("tyre",)  # these lie on their side until they are hung up
BOARDS = ("chair_white", "fan", "planter_long", "planter_tall", "crate_army", "tub")  # both sides of their boards look the same, and the light form needs only one


FOOT = .003  # how far above its floor a thing's flat underside lies, so that the two don't flicker


@functools.lru_cache(None)
def shape(name, light=False):
    """A thing's points, normals, uv and triangles, without those that lie on others."""
    if name not in PROPS:
        raise KeyError(f"no prop called {name}; there are {', '.join(PROPS)}")
    file = FOLDER / f"{name}.npz"
    if not file.exists():
        raise FileNotFoundError(f"{file} is missing: run forge.py textures props")
    with np.load(file) as d:
        p, n, uv, t = (d[("l" if light else "") + k] for k in ("p", "n", "uv", "t"))
    p = p * np.array([1, 1, 1 - FOOT / p[:, 2].max()]) + (0, 0, FOOT)
    return p, n, uv, _single(p, t, .001 if not light else .006 if name in BOARDS else .003)


def _single(p, t, near):
    """Triangles without those covered by another less than near away. Thin boards shrink to nothing in a light form, and as this stuff is drawn
    from both sides their two faces would flicker. Of each two the one goes that looks down or inwards."""
    a, b, c = (p[t[:, k]] for k in range(3))
    f, mid, keep = unit(np.cross(b - a, c - a)), (a + b + c) / 3, np.ones(len(t), bool)
    over, under = np.nonzero((np.abs(f @ f.T) > .97) & (np.abs(f @ mid.T - (f * a).sum(1)[:, None]) < near) & ~np.eye(len(t), dtype=bool))
    spots, hit = np.stack([mid] + [.3 * mid + .7 * q for q in (a, b, c)], 1)[under], np.ones((len(under), 4), bool)
    for u, v in ((a, b), (b, c), (c, a)):
        hit &= np.einsum("psj,pj->ps", spots - u[over, None], np.cross(f, v - u)[over]) > -1e-7
    todo, seen = np.unique(under[hit.any(1)]), f[:, 2] + 2 * (f[:, :2] * mid[:, :2]).sum(1)
    for k in todo[np.argsort(seen[todo], kind="stable")]:
        keep[k] = not hit[(under == k) & keep[over]].any(0).all()
    return t[keep]


def _wear(m, name, tint):
    return m.pick(PALE[name]) if tint is None and name in PALE else tint


def _skinned(p, n, uv, t):
    """The same thing for a stuff that is laid on by the metre: every triangle takes the picture from the side it faces, and corners where two sides meet are doubled."""
    a, b, c = (p[t[:, k]] for k in range(3))
    key, t = np.unique(t * 3 + np.abs(np.cross(b - a, c - a)).argmax(1)[:, None], return_inverse=True)
    at, way = key // 3, np.array([(1, 2), (0, 2), (0, 1)])[key % 3]
    return p[at], t.reshape(-1, 3), n[at], p[at[:, None], way]


def _draw(m, name, light, tint, stuff=None):
    """A thing in the frame it is given."""
    if light and name in PLAIN:
        with aside(m):
            return PLAIN[name](m, **({} if tint is None else {"tint": tint if name == "crate_wood" else darker(tint, .6)}))         # as dark as the scan
    p, n, uv, t = shape(name, light)
    if stuff:
        return m.put(stuff, *_skinned(p, n, uv, t), tint=tint)
    m.put("atlas_props", p, t, n, uv, tint=tint)


def prop(m, name, x=0., y=0., z=0., turn=0., size=1., tint=None, light=False, tip=0., lean=0., stuff=None):
    """One thing, standing at x, y on z with its front to +y. light is the cheap form, for models with many copies. 400 to 2,000 triangles,
    light about a quarter of that; PROPS says what each one has.
    Pale ones (chair_plastic, chair_white, stool_white, jug and those in PALE) take any paint; on the others a tint only darkens or warms. With a stuff
    of its own a thing loses its picture and takes every paint: "jerrycan" or "binbag" in "plastic", "bucket" in "tin", "ball" in "smooth", "lion" in "stone" or "brass". A car under a pale cover is in wheels_more."""
    with m.at(x, y, z, turn, tip, lean, size):
        _draw(m, name, light, _wear(m, name, tint), stuff)


def hang(m, name, x=0., z=1.5, y=0., turn=0., size=1., tint=None, light=False, roll=0.):
    """A thing on a wall, in the wall's own frame (outside is -y): its back against the wall at y, its middle at x and z. roll turns it like a wheel.
    It costs what the thing itself costs."""
    flat = name in LYING
    _, d, h, _ = PROPS[name]
    deep, high = (h, d) if flat else (d, h)
    with m.at(x, y - deep / 2 * size - .002, z, turn=180 + turn), m.at(lean=roll), m.at(0, deep / 2 * size if flat else 0, 0 if flat else -high / 2 * size):
        prop(m, name, size=size, tint=tint, light=light, tip=90 if flat else 0)


def lean(m, name, x=0., out=.3, z=0., y=0., size=1., tint=None, light=False):
    """A tall thing leaning on a wall, in the wall's own frame (outside is -y): its foot stands so far out on the floor at z, its top rests on the wall at y.
    It costs what the thing itself costs."""
    _, d, h, _ = PROPS[name]
    d, a = d * size, math.asin(min(out / (h * size), .7))
    with m.at(x, y - out - d / 2 * math.cos(a) - .002, z + d / 2 * math.sin(a), turn=180):
        prop(m, name, size=size, tint=tint, light=light, tip=math.degrees(a))


def top(name, x=0., y=0., r=.05):
    """How high a thing is at a place, seen from its own middle: what stands on it goes there."""
    q = _dots(name)
    near = np.hypot(q[:, 0] - x, q[:, 1] - y) < r
    return float(q[near, 2].max()) if near.any() else 0.


# heaps and rows -----------------------------------------------------------------------------------------------

STEP = .025  # the side of one square of a heap's height map


@functools.lru_cache(None)
def _dots(name):
    """Places all over a thing's skin, no further apart than a square of the height map."""
    p, _, _, t = shape(name)
    out = []
    for a, b, c in p[t].astype(float):
        k = int(max(np.linalg.norm(b - a), np.linalg.norm(c - a), np.linalg.norm(c - b)) / STEP) + 1
        i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1))
        in_it = i + j <= k
        out.append(a + (b - a) * (i[in_it] / k)[:, None] + (c - a) * (j[in_it] / k)[:, None])
    return np.concatenate(out)


def _under(ground, q):
    """Which squares of a height map these places stand over."""
    i = np.clip((q[..., :2] / STEP + len(ground) // 2).astype(int), 0, len(ground) - 1)
    return i[..., 0], i[..., 1]


def _rise(ground, q):
    """How far a thing at these places has to be lifted to lie on what is there."""
    return (ground[_under(ground, q)] - q[..., 2]).max(-1)


def _add(ground, q):
    """Puts a thing into the height map, a square wider all round so that the next one keeps clear of it."""
    i, j = _under(ground, q)
    for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        np.maximum.at(ground, (np.clip(i + a, 0, len(ground) - 1), np.clip(j + b, 0, len(ground) - 1)), q[:, 2])


def _settle(m, ground, dots, turned, spot, wall):
    """Lets a thing come down from above and find its rest: small shoves and tips for as long as its middle sinks. How it lies then, and where."""
    few = dots[::max(1, len(dots) // 300)]

    def high(at):
        q = np.einsum("kij,nj->kni", np.stack([spin(0, *a[:2]) @ turned for a in at]), few)
        q[..., :2] += at[:, None, 2:]
        return _rise(ground, q) + q[..., 2].mean(1) + np.clip(wall - q[..., 1].min(1), 0, None) * 30
    now, push = np.array([0., 0., *spot]), np.array([12., 12., .12, .12])
    best = high(now[None])[0]
    while push[0] > .7:
        tries = now + push * np.concatenate([np.eye(4), -np.eye(4), m.dice.normal(0, .6, (8, 4))])
        heights = high(tries)
        k = int(np.argmin(heights))
        if heights[k] < best - 2e-4:
            best, now = heights[k], tries[k]
        else:
            push = push / 2
    return spin(0, *now[:2]) @ turned, now[2:]


def _steady(ground, q, wall):
    """Whether what holds a thing up lies all round its middle. If not it would fall over."""
    at = (q[:, 2] - ground[_under(ground, q)] < .03) | (q[:, 1] < wall + .03)
    x, y = (q[at, :2] - q[:, :2].mean(0)).T
    a = np.sort(np.arctan2(y, x))
    return len(a) > 2 and np.diff(np.append(a, a[0] + 2 * math.pi)).max() < math.pi


def _rest(m, ground, name, wide, deep, lying, wall):
    """Drops a thing on a heap some times over and keeps the best: lying firmly, low down, and not too far out. How it is turned, and where."""
    dots, tries = _dots(name), []
    for _ in range(9):
        r, a = math.sqrt(m.rnd()), m.rnd(0, 2 * math.pi)
        fallen = m.pick(((90, 0), (-90, 0), (0, 90), (0, -90))) if m.chance(lying) and name not in LYING else (0, 0)
        turned, (x, y) = _settle(m, ground, dots, spin(m.rnd(0, 360)) @ spin(0, *fallen), (r * math.cos(a) * wide / 2, r * math.sin(a) * deep / 2), wall)
        q = dots @ turned.T + (x, y, 0)
        q[:, 2] += _rise(ground, q) + .002
        astray = max(0., (2 * x / wide) ** 2 + (2 * y / deep) ** 2 - 1)
        tries.append((q[:, 2].mean() + astray * .25 + (not _steady(ground, q, wall)), turned, (x, y, q[0, 2] - (turned @ dots[0])[2]), q))
    _, turned, spot, q = min(tries, key=lambda t: t[0])
    _add(ground, q)
    return turned, spot


def pile(m, names, x=0., y=0., z=0., wide=1.3, deep=None, tints=None, light=True, lying=.4, wall=-99., near=()):
    """A loose heap, about wide by deep metres round x, y. Things come down one after another, in the order given (big ones first), and each
    finds its own rest on the ground or on the others. lying is how many of them have fallen over. tints: paints to pick from.
    wall: nothing lies behind this y. near: (name, x, y, turn) of what stands there already, for the heap to lie against.
    It costs what its things cost, 100 to 500 triangles for each light one."""
    deep = deep or wide
    ground = np.zeros((int(max(wide, deep) / STEP) + 160,) * 2)
    for name, x1, y1, turn in near:
        _add(ground, _dots(name) @ spin(turn).T + (x1 - x, y1 - y, 0))
    with m.at(x, y, z):
        for name in names:
            turned, spot = _rest(m, ground, name, wide, deep, lying, wall - y + .02)
            with m.facing(spot, turned[:, 0], turned[:, 1]):
                _draw(m, name, light, _wear(m, name, m.pick(tints) if tints else None))


def row(m, name, n, step, x=0., y=0., z=0., turn=0., loose=1., size=1., tints=None, light=False):
    """n of the same thing side by side from x on, step metres apart. loose is how carelessly they stand: 0 for a shop, 2 after a party."""
    for k in range(n):
        prop(m, name, x + k * step + m.rnd(-.03, .03) * loose, y + m.rnd(-.05, .05) * loose, z, turn + m.rnd(-7, 7) * loose, size, m.pick(tints) if tints else None, light)


EARTH = {  # how high the earth stands in them, and how far it reaches from the middle: one number for round ones, two for boxes
    "pot_clay": (.17, .116), "tub": (.27, .29), "bucket": (.27, .158), "tyre": (.135, .262), "drum_rust": (.72, .288),
    "planter": (.34, .425, .175), "planter_long": (.36, .565, .176), "planter_tall": (.76, .424, .268),
}


def planted(m, name="pot_clay", x=0., y=0., z=0., turn=0., size=1., tint=None, light=False, soil="#8a7460"):
    """A pot or planter with earth in it. Gives back how high the earth stands, for a plant to grow there. 30 triangles more than the prop."""
    prop(m, name, x, y, z, turn, size, tint, light)
    high, *far = EARTH[name]
    with m.at(x, y, z, turn, size=size):
        if len(far) == 1:
            lathe(m, "soil", [(far[0], high), (far[0] * .55, high + .012), (.0, high + .018)], seg=12, tint=soil)
        else:
            u, v = (np.linspace(-w, w, n) for w, n in zip(far, (5, 3)))
            m.grid("soil", [[(a, b, high + m.rnd(0, .03)) for a in u] for b in v], tint=soil)
    return z + (high + .01) * size


# groups: a wall behind them at y = 0, and they stand towards +y. In a wall's own frame, give turn=180 ------------

def _set(m, things, light):
    """Puts down (name, x, y, turn) each, and hands the list back for a heap to lie against."""
    for name, x, y, turn in things:
        prop(m, name, x, y, 0, turn, light=light)
    return things


def _round(points, n=3):
    """A cable's path: a smooth line through all of these, with n steps from each to the next, and never lower than the lowest."""
    p = np.array([points[0], *points, points[-1]], float)
    u = np.linspace(0, 1, n, endpoint=False)[:, None]
    bits = [((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3) / 2 for a, b, c, d in zip(p, p[1:], p[2:], p[3:])]
    out = np.concatenate([*bits, p[-1:]])
    return np.maximum(out, (-np.inf, -np.inf, p[:, 2].min()))


def _apart(m, n, x0, x1, y0, y1, far):
    """n places on the floor, none nearer than far to another while there is room."""
    out = []
    for _ in range(n):
        tries = [(m.rnd(x0, x1), m.rnd(y0, y1)) for _ in range(12)]
        out.append(max(tries, key=lambda p: min([far] + [math.dist(p, q) for q in out])))
    return out


def bins(m, x=0., y=0., z=0., turn=0., light=False):
    """Two bins against a wall and what didn't go in: bags, a carton, a crate, empties. 3.8 wide. 7,600 triangles, light 1,800."""
    with m.at(x, y, z, turn):
        here = _set(m, [("bin", -.32, .32, m.rnd(-15, 15)), (m.pick(("bin", "bin_rusty")), .4, .38, m.rnd(-25, 25))], light)
        pile(m, ["binbag", "binbag", "carton", "binbag"], -1.15, .5, wide=1.1, deep=.6, light=light, lying=.3, wall=0, near=here)
        pile(m, ["crate_plastic", "carton", m.pick(("jug", "fuelcan", "pot_clay"))], 1.12, .46, wide=.6, deep=.5, light=light, lying=.4, wall=0, near=here)


def cargo(m, x=0., y=0., z=0., turn=0., light=False):
    """What gets left on a dock: crates on crates, a drum, a tote, a coil of rope, a can. 3.4 wide. 7,400 to 8,700 triangles, light 1,700."""
    under, drum = m.pick(("crate_wood", "crate_wood", "crate_army")), m.pick(("drum_plastic", "drum_plastic", "drum", "barrel"))
    with m.at(x, y, z, turn):
        _set(m, [(under, 0, .34, m.rnd(-5, 5)), (drum, -.86, .4, m.rnd(0, 360)), (m.pick(("fuelcan", "jerrycan", "toolbox")), -.5, .98, m.rnd(-60, 60)),
                 (m.pick(("tote", "tote", "crate_army")), 1.68, .42, m.rnd(-8, 8))], light)
        prop(m, "crate_plastic", -.1, .34, top(under, -.1, r=.2), m.rnd(-14, 14), light=light)
        for k in range(m.pick((2, 3))):
            prop(m, "crate_plastic", .84 + m.rnd(-.02, .02), .36 + m.rnd(-.02, .02), k * (PROPS["crate_plastic"][2] - .012), m.rnd(-4, 4), light=light)
        coil(m, .35, 1.05)


SEATS = {  # the table, the chair, how far its middle stands from the table's, and paints
    "cafe": ("table_cafe", "chair_cafe", .66, None), "plastic": ("table_cafe", "chair_plastic", .74, ("clean", "clean", "seafoam", "green", "blue")),
    "barrel": ("barrel", "stool_leather", .62, None), "low": ("table_fold", "chair_plastic", .72, None),
}


def seats(m, x=0., y=0., z=0., turn=0., kind="cafe", n=4, left=.6, under=None, light=False):
    """Up to four chairs round a small table, as people got up from them. kind: cafe, plastic, barrel or low. left: the chance of bottles
    on the table. under: paints for an umbrella over it. 4,700 to 6,800 triangles, light 1,400 to 2,300."""
    table, chair, far, paints = SEATS[kind]
    paint = m.pick(paints) if paints else None
    with m.at(x, y, z, turn):
        prop(m, table, light=light)
        for k in range(n):
            a, r = 360 / max(n, 2) * k + m.rnd(-8, 8), far + m.rnd(0, .16)
            prop(m, chair, r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0, a + 90 + m.rnd(-20, 20), tint=paint, light=light)
        if m.chance(left):
            bottles(m, m.pick((-.13, .13)), m.rnd(-.06, .06), top(table, .1, .1), m.pick((1, 2, 3)), .2, light=light)
        if under:
            from .furniture import umbrella
            umbrella(m, tints=under, plain=light, foot=False)


def shade(m, x=0., y=0., z=0., turn=0., light=False):
    """A cool box with a lantern on it, a chair beside it and the empties. 1.5 wide. 3,700 triangles, light 1,900."""
    with m.at(x, y, z, turn):
        coolbox(m, 0, .28, 0, m.rnd(-6, 6), tint=m.pick(("royal", "red", "royal", "teal")))
        prop(m, "lantern", -.13, .27, .372, m.rnd(0, 360), light=light)
        bottles(m, .12, .28, .372, 2, .2, .1, light=light)
        prop(m, m.pick(("chair_plastic", "chair_plastic", "chair_white", "chair_blue", "chair_school")), .84, .5, turn=m.rnd(5, 35), light=light)
        for u, v in _apart(m, 3, -.25, .36, .62, .95, .14):
            bottles(m, u, v, 0, 1, .01, light=light)


def power(m, x=0., y=0., z=0., turn=0., light=False):
    """A generator with its drum, its cans and the cable going off to the wall. 2.5 wide. 5,500 triangles, light 1,600."""
    with m.at(x, y, z, turn):
        _set(m, [("generator", 0, .55, m.rnd(-6, 6)), (m.pick(("drum", "drum", "drum_rust", "drum_plastic")), -.94, .42, m.rnd(0, 360)), ("fuelcan", -.6, 1.05, m.rnd(-60, 60)),
                 ("jerrycan", .7, .24, m.rnd(-12, 12)), ("jerrycan_green", .72, .56, m.rnd(-20, 20))], light)
        tube(m, "plastic", _round([(.16, .83, .41), (.17, .9, .22), (.3, 1.02, .012), (.62, 1.06, .012), (.98, .84, .012), (1.08, .4, .012), (1.14, .09, .012), (1.15, .02, .2), (1.15, .014, .88)]),
             .009, 5, tint="orange")
        box(m, "plastic", (1.11, .001, .86), (1.19, .045, .98), .005, tint="silver")


def catch(m, x=0., y=0., z=0., turn=0., n=7, light=False):
    """Lobster traps stacked for the season, with floats and a coil of rope. 2.8 wide. 5,500 triangles, light 2,300."""
    with m.at(x, y, z, turn):
        for k in range(n):
            up, place = divmod(k, 3)
            trap(m, (place - 1) * .84 + up * .06 + m.rnd(-.03, .03), .34 + m.rnd(-.03, .03), up * .44, m.rnd(-5, 5), light=light)
        for u, v in _apart(m, 6, -1.1, .35, .85, 1.25, .33):
            trap_float(m, u, v, .066, m.pick(OWNERS), tip=90, turn=m.rnd(0, 360), light=light)
        coil(m, .95, 1.05)


BROKEN = ("bucket", "carton", "fuelcan", "pot_clay", "crate_plastic", "tub", "tv", "chair_white", "stool_white", "jerrycan", "gas_small", "tyre", "tyre")


def junk(m, x=0., y=0., z=0., turn=0., light=True):
    """The heap behind the shed: a rusted drum, tyres, and whatever else broke: a chair, a set, a tub, cans. 2.5 wide. 2,000 triangles, 7,100 with light=False."""
    rest = sorted(m.dice.permutation(BROKEN)[:6].tolist(), key=lambda name: -math.prod(PROPS[name][:3]))
    with m.at(x, y, z, turn):
        pile(m, ["drum_rust", "tyre", "tyre", *rest], 0, .7, wide=1.3, deep=.8, light=light, lying=.5, wall=0)


POTS = ((("pot_clay", 1.72, .3, 1.2), ("pot_clay", 1.68, .66, .85)), (("tub", 1.83, .36, 1.),), (("bucket", 1.72, .26, 1.), ("pot_clay", 1.66, .68, 1.)))


def porch(m, x=0., y=0., z=0., turn=0., light=False):
    """A corner where somebody sits every evening: a chair, a lantern and a bottle on a stool, boots or a toolbox, a cool box, pots. Every one is
    furnished differently. 3.8 wide. 6,000 triangles, light 2,400."""
    seat, side = m.pick(("rocker", "rocker", "chair_blue", "chair_white", "chair_plastic")), m.pick(("stool_white", "stool_white", "table_fold"))
    with m.at(x, y, z, turn):
        _set(m, [(seat, -.25, .62, m.rnd(-4, 20)), (side, .5, .42, m.rnd(-12, 12)), (m.pick(("boots", "toolbox", "jug")), -.98, .22, m.rnd(-25, 25)),
                 (m.pick(("wateringcan", "bucket", "fuelcan")), -1.45, .36, m.rnd(60, 110))], light)
        prop(m, "lantern", .44, .38, top(side), m.rnd(0, 360), light=light)
        bottles(m, .58, .5, top(side), 1, .03, light=light)
        coolbox(m, 1.15, .3, 0, m.rnd(-5, 5), tint=m.pick(("royal", "royal", "red", "teal")))
        for name, u, v, size in m.pick(POTS):
            planted(m, name, u, v, size=size, light=light)
