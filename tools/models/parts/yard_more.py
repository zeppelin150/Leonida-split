"""What stands and lies about in a yard: floodlight masts, portable cabins, barrier poles, drums, cable reels, skips, tyres, pallets; and its ground: kerbs, humps, painted lines,
oil, cracked slabs. Metres, standing at x, y on z. Containers are in yard.py, fences in yard_fences.py. Gas bottles: props.prop(m, "gas") and fittings.gas_bottles.
"""
import math

import numpy as np

from shop.mesh import unit
from shop.outline import area, cut_line, grow
from shop.solids import beam, box, lathe, plate, rod, sweep, tube

from . import rooms, rooftop, steel
from .fittings import bend, spaced
from .lamps import glow
from .steel import CONCRETE, foot, nuts
from .steel_more import BLOOMS, mark, sheeting, steel_door
from .walls import aside
from .wear import patches, stain

LAMPS = "charcoal"


# lights -------------------------------------------------------------------------------------------------------

def lamp_head(m, x=0., y=0., z=3., w=.46, tilt=35., turn=0., tint=LAMPS, plain=False, lights=True):
    """A yard floodlight: a deep box with fins, its glass looking down and out to the front, in a fork. 170 triangles, plain 34. lights=False: it only glows itself."""
    glass, warm = glow(lights)
    with m.at(x, y, z, turn=turn + 180):
        if not plain:
            tube(m, "steel", bend([(-w * .56, -.02, w * .3), (-w * .56, -.02, -.02), (w * .56, -.02, -.02), (w * .56, -.02, w * .3)], .02, 2), .014, 4, tint=tint)
        with m.at(0, -.04, w * .34, tip=tilt):
            box(m, "steel", (-w / 2, -.07, -w * .36), (w / 2, .05, w * .36), 0 if plain else .012, 9., tint=tint)
            box(m, glass, (-w * .44, -.078, -w * .3), (w * .44, -.066, w * .3), 0, 9., hide="f", tint=warm)
            box(m, "steel", (-w / 2, -.17, w * .36), (w / 2, .05, w * .38), 0, 9., tint=tint)
            for c in np.linspace(-w * .36, w * .36, 5) if not plain else ():
                box(m, "steel", (c - .006, .05, -w * .3), (c + .006, .1, w * .3), 0, 9., hide="k", tint=tint)


def mast(m, h=12., heads=4, kind="pole", x=0., y=0., z=0., turn=0., tint="silver", wide=1.9, spread=70., plain=False, lights=True):
    """A floodlight mast, its lights to the front. kind: pole (tapered steel on a bolted foot, rungs up it, 1,250 triangles, plain 200) or lattice (a tower with a caged ladder and a
    railed stand for the lights, 6,000, plain 2,500). spread: how far the outer lights turn aside, in degrees. lights=False: they only glow."""
    with m.at(x, y, z, turn):
        if kind == "pole":
            r = .05 + h * .009
            lathe(m, "duct", [(r, 0), (r * .8, h * .5), (r * .55, h)], seg=8 if plain else 10, limit=60, tint=tint if tint != "silver" else None)
            foot(m, 0, 0, 0, r * 4, tint="silver", plain=plain)
            box(m, "steel", (-r * .55, r * .6, .55), (r * .55, r + .012, 1.05), 0, tint="grey")
            for k in range(0 if plain else int((h - 3) / .32)):
                s = k % 2 * 2 - 1
                rod(m, "steel", (s * r * .5, 0, 2.8 + k * .32), (s * (r + .13), 0, 2.8 + k * .32), .009, 4, tint="silver")
            _lights(m, h, heads, wide, spread, plain, lights)
        else:
            steel.lattice(m, h, 1.5 + h * .06, 1., tint=tint, leg=.08, web=.045, bolted=1, plain=plain)
            _stand(m, h, tint, plain)
            _lights(m, h + 1.25, heads, wide, spread, plain, lights)


def _lights(m, h, heads, wide, spread, plain, lights):
    """A cross arm with its lights, the outer ones turned aside."""
    beam(m, "duct", (-wide / 2, 0, h - .08), (wide / 2, 0, h - .08), .08, .08, None, 0, 3.)
    for s in np.linspace(-1, 1, heads) if heads > 1 else (0,):
        lamp_head(m, s * (wide / 2 - .12), .05, h - .04, tilt=32 + m.rnd(-4, 4), turn=-s * spread / 2, plain=plain, lights=lights)


def _stand(m, h, tint, plain):
    """The platform at the top of a lattice mast, and the ladder up its back."""
    steel.grating(m, -.95, -.95, .95, .95, h + .05, plain=plain, tint=tint)
    steel.guard(m, [(.3, -.95, h + .05), (.95, -.95, h + .05), (.95, .95, h + .05), (-.95, .95, h + .05), (-.95, -.95, h + .05), (-.3, -.95, h + .05)], 1.05, tint=tint, plain=True, feet=False)
    for s in (-1, 1):
        rod(m, "steel", (s * .5, .9, h), (s * .5, .9, h + 1.2), .03, 6, tint=tint), rod(m, "steel", (s * .5, .9, h + 1.17), (s * .5, 0, h + 1.17), .03, 6, tint=tint)
    with m.at(0, -.98, 0):
        steel.caged(m, h + .05, out=.12, over=1., tint=tint, plain=True, tie=99.)


# cabins and barriers ------------------------------------------------------------------------------------------

def cabin(m, long=6., wide=2.6, high=2.55, x=0., y=0., z=0., turn=0., tint="white", trim="royal", windows=2, back=1, bars=True, aircon=True, up=.3, age=.5, plain=False):
    """A portable cabin on blocks: ribbed steel walls in a painted frame, a steel door with its steps, windows behind bars, a cooler on the end wall. back: windows in its
    rear wall. 6,100 triangles, plain 2,400."""
    glass = lambda a, b, n: [(c - .55, .95, c + .55, 1.95) for c in a + (b - a) * (np.arange(n) + .5) / max(n, 1)]
    with m.at(x, y, z, turn):
        for a, b in np.ndindex(3, 2):
            mid = np.array([(a - 1) * (long / 2 - .3), (b - .5) * (wide - .4)])
            box(m, "cinder", (*(mid - (.2, .1)), -.05), (*(mid + (.2, .1)), up - .14), 0)
        with m.at(0, 0, up):
            c = np.array([(long / 2, wide / 2), (-long / 2, wide / 2), (-long / 2, -wide / 2), (long / 2, -wide / 2)])
            for k, holes in enumerate((glass(1.4, long - .1, windows), [], glass(.1, long - .1, back), [])):
                with m.along(c[k], c[(k + 1) % 4]):
                    door = [(.3, -.006, 1.25, 2.1)] * (k == 0)                     # its sill in the rail, not on it
                    sheeting(m, .05, math.dist(c[k], c[(k + 1) % 4]) - .05, 0, high - .1, "rib", door + holes, .03, tint, age=age, dents=.3, screws=0, plain=plain)
                    for h in holes:
                        _cabin_window(m, h, bars and not plain, trim)
            with m.along(c[0], c[1]):
                steel_door(m, .775, .02, .86, 2.0, .0, trim, tint, louvre=False, age=age)
            _cabin_frame(m, c, high, trim)
            if aircon:
                with m.along(c[1], c[2]):
                    rooftop.split(m, wide / 2, 1.2, drop=.9)
        with m.at(long / 2 - .775, wide / 2):
            _cabin_steps(m, up, plain)


def _cabin_steps(m, up, plain):
    """Two treads between plates, hooked on below the door."""
    for k in range(2):
        with m.at(0, .18 + .28 * k, (up - .026) * (2 - k) / 2 + .02):
            steel.tread(m, 1., .27, "charcoal", plain)
    for s in (-1, 1):
        beam(m, "steel", (s * .5, -.02, up - .06), (s * .5, .68, .02), .012, .14, None, 0, tint="charcoal")


def _cabin_window(m, h, bars, trim):
    """A sliding window in a cabin's wall, the office behind it, and bars over it."""
    x0, z0, x1, z1 = h
    for a, b in (((x0, z0), (x1, z0)), ((x1, z0), (x1, z1)), ((x1, z1), (x0, z1)), ((x0, z1), (x0, z0))):
        beam(m, "steel", (a[0], -.005, a[1]), (b[0], -.005, b[1]), .07, .05, (0, 1, 0), 0, tint=trim)
    mid = (x0 + x1) / 2
    place = rooms.cell(m, "work")
    for a, b, y in ((x0, mid + .02, .02), (mid - .02, x1, .035)):
        rooms.pane(m, place, a, z0, b, z1, h, y)
    beam(m, "steel", (mid, .012, z0), (mid, .012, z1), .04, .03, (0, 1, 0), 0, tint="silver")
    for x in np.arange(x0 + .09, x1 - .04, .13) if bars else ():
        rod(m, "steel", (x, -.055, z0 - .05), (x, -.055, z1 + .05), .007, 4, 9., "none", tint="charcoal")
    for z in (z0 + .1, z1 - .1) if bars else ():
        beam(m, "steel", (x0 - .05, -.05, z), (x1 + .05, -.05, z), .008, .03, None, 0, tint="charcoal")


def _cabin_frame(m, c, high, trim):
    """Posts, the rails top and bottom, a flat roof with its edge, four lifting eyes."""
    for a, b in zip(c, np.roll(c, -1, 0)):
        for z, tall in ((-.07, .14), (high - .02, .2)):
            beam(m, "steel", (*a, z), (*b, z), .09, tall, None, 0, 3., tint=trim)
        box(m, "steel", (*(a - .05), -.144), (*(a + .05), high + .084), 0, 3., tint=trim)
        tube(m, "steel", [(a[0] - .05 * np.sign(a[0]), a[1] - .05 * np.sign(a[1]), high + .07), (a[0] - .05 * np.sign(a[0]), a[1] - .05 * np.sign(a[1]), high + .16)], .03, 6, tint="charcoal")
    box(m, "seam", (*(c.min(0) + .04), high + .02), (*(c.max(0) - .04), high + .06), 0, 1.5, hide="b", tint="silver")


def boom(m, long=4.6, up=0., x=0., y=0., z=0., turn=0., tints=("red", "white"), high=1.02, rest=True, plain=False):
    """A barrier pole across a road, x along it from its post, with a weight of concrete on its short end, a stop sign and a forked rest. up in degrees. 540 triangles, plain 440."""
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            beam(m, "steel", (0, s * .09, 0), (0, s * .09, high + .1), .12, .05, (0, 1, 0), 0, tint="charcoal")
        box(m, "concrete", (-.28, -.25, -.1), (.28, .25, .12), .02, tint=CONCRETE)
        with m.at(0, 0, high, lean=-up):
            rod(m, "steel", (0, -.15, 0), (0, .15, 0), .02, 6, tint="silver")
            n = max(4, round(long / .55))
            for k in range(n):
                a, b = k / n * (long + .9) - .9, (k + 1) / n * (long + .9) - .9
                tube(m, "steel", [(a, 0, 0), (b, 0, 0)], [.046 - .018 * max(0, e) / long for e in (a, b)], 6 if plain else 8, tint=tints[k % 2])
            box(m, "concrete", (-.95, -.15, -.24), (-.6, .15, .16), 0 if plain else .025, tint=CONCRETE)
            with m.at(long * .5, 0, -.26):
                _no_way(m, .23)
        if rest and up < 8:
            rod(m, "steel", (long - .1, 0, -.1), (long - .1, 0, high - .08), .035, 6, tint="charcoal")
            tube(m, "steel", bend([(long - .1, -.07, high + .08), (long - .1, -.07, high - .07), (long - .1, .07, high - .07), (long - .1, .07, high + .08)], .03, 2), .014, 4, tint="charcoal")


def _no_way(m, r):
    """A round red plate with a white bar, hung from a pole: no way through."""
    with m.at(tip=90):
        lathe(m, "steel", [(0, -.008), (r, -.008), (r, .008), (0, .008)], seg=16, limit=20, tint="red")
    for s in (-1, 1):
        box(m, "steel", (-r * .72, s * .012 - .003, -.045), (r * .72, s * .012 + .003, .045), 0, hide="fk"[s > 0], tint="white")


# drums, reels, skips ------------------------------------------------------------------------------------------

DRUMS = ("#3b6f93", "#a8482f", "#5f7d5b", "#c99a35", "#6b6f70", "#8a4a35")


def drum(m, x=0., y=0., z=0., tint=None, lying=False, turn=0., fill=None, rusty=.5, plain=False):
    """An oil drum, standing or lying with its axis along x. fill: None (shut), concrete, water or empty (its lid cut out). 370 triangles, plain 72."""
    r, h, paint = .292, .88, tint or m.pick(DRUMS)
    with m.at(x, y, z + (r + .01) * lying, turn=turn, lean=90 * lying), m.at(z=-h / 2 * lying):
        lathe(m, "steel", _drum_line(r, h, fill, plain), seg=9 if plain else 14, limit=35, tint=paint, vary=.05)
        if fill:
            deep = .05 if fill == "empty" else h - .09
            lathe(m, {"concrete": "cement", "water": "tar"}.get(fill, "rust"), [(r - .01, deep), (r * .5, deep + .012 * (fill == "concrete")), (0, deep)], seg=9 if plain else 14, limit=60)
        if plain:
            return
        for a, s in ((.6, .03), (3.9, .018)) if not fill else ():
            lathe(m, "steel", [(s, 0), (s, .016), (0, .016)], .2 * math.cos(a), .2 * math.sin(a), h - .02, 6, limit=30, tint="charcoal")
        _drum_rust(m, r, h, rusty)


def _drum_line(r, h, fill, plain):
    """A drum's outline from its bottom to its lid, or to the inside of its rim when the lid is gone."""
    hoops = [] if plain else [(r, .27), (r + .012, .29), (r, .31), (r, .57), (r + .012, .59), (r, .61)]
    lid = [(r - .012, h), (r - .014, h - .02), (0, h - .02)] if not fill else [(r - .008, h), (r - .01, .04 if fill == "empty" else h - .09)]
    return [(0, .004), (r, .0), *hoops, (r, h)] + lid


def _drum_rust(m, r, h, rusty):
    """Rust round a drum's foot and under its rim, on the drum's own flat sides."""
    a = np.linspace(0, 2 * math.pi, 15)
    n, slide = np.stack([np.cos(a), np.sin(a), 0 * a], -1), m.dice.uniform(0, 5, 2)
    for z0, z1, up in ((.02, .26, 1), (.62, h - .02, 0)):
        net = np.stack([n * (r + .004) + (0, 0, z) for z in (z0, z1)])
        fade = np.stack([.5 / (1 - np.clip(m.dice.uniform(0, .5, 15) * rusty * (k == up) * 1.6, 0, .49)) for k in (1, 0)])
        m.grid("rustspots", net, np.stack([n, n]), np.stack([np.stack([a * r, 0 * a + z], -1) for z in (z0, z1)]) + slide, fade=fade.ravel())


def drums(m, n=6, x=0., y=0., z=0., wide=3, tints=None, up=.25, plain=False):
    """A cluster of oil drums, some stacked on others, the odd one on its side: n stand on the ground. One or two stand alone. 370 triangles each, plain 72."""
    wide = min(wide, n)
    for k in range(n):
        a, b = x + (k % wide - (wide - 1) / 2) * .63 + m.rnd(-.03, .03), y - (k // wide) * .62 + m.rnd(-.03, .03)
        paint = m.pick(tints or DRUMS)
        drum(m, a, b, z, paint, turn=m.rnd(0, 360), plain=plain)
        if m.chance(up) and n > 2:
            drum(m, a + m.rnd(-.04, .04), b + m.rnd(-.04, .04), z + .885, m.pick(tints or DRUMS), plain=plain)
    if m.chance(.6) and n > 2:
        drum(m, x + (wide / 2 + .55) * .63 + .35, y + .2, z, m.pick(tints or DRUMS), True, m.rnd(40, 130), plain=plain)


def reel(m, x=0., y=0., z=0., r=.85, wide=.8, lying=False, turn=0., cable="black", full=.75, tint=None, plain=False):
    """A cable drum of planks, standing on its rims with its axis along x, or lying as a table. cable=None leaves it empty. 1,000 triangles, plain 320."""
    seg, thick = 12 if plain else 18, .05
    with m.at(x, y, z + (0 if lying else r), turn=turn, lean=0 if lying else 90):
        with m.at(z=wide / 2 * lying):
            for s in (-1, 1):
                with m.at(z=s * (wide / 2 - thick / 2)):
                    _flange(m, r, thick, seg, tint, plain)
            lathe(m, "ply", [(r * .42, -wide / 2 + thick), (r * .42, wide / 2 - thick)], seg=10, limit=20, tint=tint)
            if cable:
                far, rows = r * (.42 + .5 * full), 2 if plain else 5
                edge = wide / 2 - thick - .004
                z_ = np.linspace(-edge, edge, rows * 2 + 1)
                lathe(m, "rubber", [(r * .42, -edge), *[(far - .02 * (k % 2 == 0), c) for k, c in enumerate(z_)], (r * .42, edge)], seg=seg, limit=70, tint=cable)


def _flange(m, r, thick, seg, tint, plain):
    """One wooden disc of a reel: planks across, battens and bolts on its outside."""
    lathe(m, "dock", [(0, -thick / 2), (r, -thick / 2), (r, thick / 2), (0, thick / 2)], seg=seg, limit=20, tint=tint)
    for s in (-1, 1) if not plain else ():
        for c in np.arange(-3, 4) * r * .29:
            e = math.sqrt(max(0, r * r * .96 - c * c))
            z = s * (thick / 2 + .003)
            m.quads("dark", [[(c - .005, -e, z), (c + .005, -e, z), (c + .005, e, z), (c - .005, e, z)][::s]], tint="black")
        nuts(m, [(r * .3 * math.cos(a), r * .3 * math.sin(a), s * thick / 2) for a in np.arange(6) * 1.047], (0, 0, s), .02, "rust", "rust")
    rod(m, "iron", (0, 0, -thick * .7), (0, 0, thick * .7), .06, 8, tint="rust")


def skip(m, x=0., y=0., z=0., turn=0., long=3.6, wide=1.75, high=1.35, tint="yellow", load="rubble", age=.8, plain=False):
    """A builder's skip with sloping ends, ribs, lugs and a load: rubble, scrap or None. 740 triangles, plain 530."""
    a, b, d, rim = long / 2, long * .28, wide / 2, dict(tint=tint, vary=.03)
    side = np.array([(-b, 0), (b, 0), (a, high * .62), (a, high), (-a, high), (-a, high * .62)])
    with m.at(x, y, z, turn):
        for s in (0, 180):
            with m.at(0, 0, 0, s), m.at(0, -d, .06):
                plate(m, "steel", side, .012, tint=tint)
                for c in (-.27, 0, .27) if not plain else (0,):
                    beam(m, "steel", (c * long * .8, -.035, .02), (c * long, -.035, high - .05), .09, .07, (0, 1, 0), 0, tint=tint)
                for e in (-1, 1):
                    rod(m, "steel", (e * long * .36, 0, high * .78), (e * long * .36, -.13, high * .78), .035, 7, tint="charcoal")
                if age:
                    mark(m, m.pick(BLOOMS), m.rnd(-.8, .8) * b, .42, 1., .8, fade=age)
                    patches(m, "rustspots", -b, b, .02, high * .7, age * .5, -.007, low=age * .6), stain(m, "drip", m.rnd(-1, 1), high - .05, .6, .8, age, -.004)
        _trough(m, np.array([(-a, high), (-a, high * .62), (-b, 0), (b, 0), (a, high * .62), (a, high)]), d - .012, tint)          # between the side plates
        tube(m, "steel", bend([(0, -d, high + .05), (a, -d, high + .05), (a, d, high + .05), (-a, d, high + .05), (-a, -d, high + .05), (0, -d, high + .05)], .05, 2), .03, 6, end="none", **rim)
        for c in (-b * .8, b * .8):
            beam(m, "steel", (c, -d, .03), (c, d, .03), .1, .06, None, 0, tint=tint)
        if load:
            _load(m, a - .03, d - .02, high, load, plain)


def _trough(m, line, d, tint):
    """The ends and floor of a skip, seen from both sides: plates along a line (x, z), d either way."""
    for p, q in zip(line, line[1:]):
        for thick, flip in ((0, 1), (.012, -1)):
            x, z = np.array([p, p, q, q]).T + np.array([[-(q - p)[1]], [(q - p)[0]]]) / math.dist(p, q) * thick
            m.quads("steel", [np.stack([x, (-d, d, d, -d), z + .06], -1)[::flip]], tint=tint)


def _load(m, a, d, high, load, plain):
    """A heap in a skip, and what sticks out of it."""
    nx, ny = (7, 4) if plain else (11, 6)
    u, v = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny))
    lump = m.dice.uniform(-.09, .09, u.shape) * (np.abs(u) < 1) * (np.abs(v) < 1)
    p = np.stack([u * a, v * d, high * .88 + .34 * (1 - u ** 2) * (1 - v ** 2) + lump], -1)
    m.grid("gravel" if load == "rubble" else "soil", p, tint="#c9b9a3" if load == "rubble" else None)
    for _ in range(5 if plain else 10):
        at, way = np.array([m.rnd(-.7, .7) * a, m.rnd(-.6, .6) * d, high + .1]), unit((m.rnd(-1, 1), m.rnd(-1, 1), m.rnd(.1, .9)))
        kind = m.pick(("dock", "cinder", "steel", "paint") if load == "rubble" else ("steel", "rust", "duct"))
        if kind == "cinder":
            box(m, kind, at - (.2, .1, .05), at + (.2, .1, .14), 0)
        else:
            beam(m, kind, at - way * .3, at + way * m.rnd(.3, .9), m.rnd(.04, .14), .03, None, 0, tint=m.pick(("grey", "sky", "white")) if kind in ("steel", "paint") else None)


# tyres and pallets --------------------------------------------------------------------------------------------

TYRE = ((.58, .5), (.84, 0), (1, .22), (1, .78), (.84, 1), (.58, .5))         # round the rubber, as shares of its radius and its width


def tyres(m, n=4, x=0., y=0., z=0., r=.33, wide=.2, tints=None, loose=.04, seg=12):
    """A stack of tyres, one on another, a little out of line; n=1 for a single one. 120 triangles each. tints paints them in turn."""
    for k in range(n):
        a, b = (m.rnd(-loose, loose), m.rnd(-loose, loose)) if k else (0, 0)
        whole = k == n - 1 or loose > .02
        lathe(m, "plastic" if tints else "rubber", np.array(TYRE if whole else TYRE[1:-1]) * (r, wide), x + a, y + b, z + k * wide, seg, limit=50, vary=.1,
              tint=tints[k % len(tints)] if tints else None)
    if n > 1 and loose <= .02:
        lathe(m, "rubber", [(.58 * r, (n - .5) * wide), (.58 * r, 0)], x, y, z, seg)                                # the hole down the middle, for those without an inside of their own


def tyre_wall(m, points=((-3, 0), (3, 0)), rows=4, r=.33, wide=.2, tints=("white", "red"), deep=1, bolted=True):
    """A wall of tyres in columns along points, painted by the metre, with a strap along it: 460 triangles a metre. tints=None leaves them black."""
    spots = np.array(spaced([(*q, 0.)[:3] for q in points], 2 * r + .005))
    way = unit(np.gradient(spots, axis=0))
    right = np.stack([way[:, 1], -way[:, 0], 0 * way[:, 0]], -1)
    for k, j in np.ndindex(len(spots), deep):
        tyres(m, rows, *(spots[k] - right[k] * j * r * 1.8 + way[k] * r * (j % 2)), r, wide, [tints[k // 3 % len(tints)]] if tints else None, 0, 10)
    if bolted:
        tube(m, "rubber", spots + right * (r + .006) + (0, 0, wide * (rows - .5)), .02, 4, tint="black")


def pallets(m, n=5, x=0., y=0., z=0., turn=0., tint=None, loose=3., plain=False):
    """A stack of empty pallets, each slewed a little: 144 triangles each, plain 68."""
    with m.at(x, y, z, turn):
        for k in range(n):
            with m.at(m.rnd(-.03, .03), m.rnd(-.03, .03), k * .144, turn=m.rnd(-loose, loose)):
                _pallet(m, tint or m.pick(("#c9b493", "#b39f80", "#a8977c", "#c4a57c")), plain)


def _pallet(m, tone, plain):
    """One pallet of 1.2 x .8 m: three bearers, boards across the top, three skids below."""
    for c in (-.36, 0, .36):
        box(m, "dock", (-.6, c - .05, .02), (.6, c + .05, .12), 0, 9., tint=tone)
    wide = .2 if plain else .09
    for c in np.linspace(-.54, .54, 3 if plain else 6):
        box(m, "dock", (c - wide / 2, -.4, .12), (c + wide / 2, .4, .142), 0, 9., hide="b" * plain, tint=tone, vary=.08)
    for c in (-.5, 0, .5) if not plain else ():
        box(m, "dock", (c - .05, -.4, 0), (c + .05, .4, .02), 0, 9., tint=tone)


# the ground ---------------------------------------------------------------------------------------------------

def kerb(m, points=((-3, 0), (3, 0)), high=.14, wide=.15, tint=CONCRETE, paint=(), stone=.9, close=False):
    """Kerb stones along points, each set a little differently, the left side low against the pavement, paint changing from stone to stone. 20 triangles a metre."""
    spots = np.array(spaced([(*q, 0.)[:3] for q in (*points, *points[:close])], stone))
    for k, (a, b) in enumerate(zip(spots, spots[1:])):
        way, sink = unit(b - a) * .004, m.rnd(-.008, .004)
        ring = [(wide / 2, -.12), (wide / 2, high - .03), (wide / 2 - .03, high), (-wide / 2, high), (-wide / 2, -.12)]
        sweep(m, "concrete", np.array(ring) + (m.rnd(-.005, .005), sink), [a + way, b - way], limit=20, tint=paint[k % len(paint)] if paint else tint, vary=.06)


def hump(m, wide=5., long=.9, high=.065, x=0., y=0., z=0., turn=0., tints=("yellow", "black"), piece=.5):
    """A speed hump of rubber pieces bolted to the road, x across the road. 44 triangles a piece."""
    with m.at(x, y, z, turn):
        n = max(2, round(wide / piece))
        for k in range(n):
            a, b = -wide / 2 + wide * k / n + .003, -wide / 2 + wide * (k + 1) / n - .003
            t = np.linspace(-1, 1, 6)
            ring = [(-c * long / 2, high * (1 - c * c) + .004) for c in t]
            sweep(m, "rubber", ring, [(a, 0, 0), (b, 0, 0)], limit=40, tint=tints[k % len(tints)], vary=.05)
            nuts(m, [((a + b) / 2, s * long * .25, high * .75 + .004) for s in (-1, 1)], r=.016)


def line(m, a=(0, 0), b=(0, 5), wide=.1, z=0., tint="white", worn=.5, ground="#8d8a84"):
    """A painted line on the ground from a to b, worn through in places. 2 triangles, and 4 a metre where it is worn."""
    a, b = (np.array([*q, z + .004]) for q in (a, b))
    way, long = unit(b - a), math.dist(a, b)
    with m.facing(a, way, (-way[1], way[0], 0)):
        m.quads("steel", [[(0, -wide / 2, 0), (long, -wide / 2, 0), (long, wide / 2, 0), (0, wide / 2, 0)]], tint=tint)
        if worn:
            with m.at(tip=-90):
                patches(m, "spallraw", 0, long, -wide / 2, wide / 2, worn * .7, -.002, ground)


def bays(m, n=5, w=2.5, long=5., x=0., y=0., z=0., turn=0., tint="white", worn=.5, ground="#8d8a84"):
    """Parking bays side by side, open to the front: lines between them and along the back. 32 triangles a bay."""
    with m.at(x, y, z, turn):
        for k in range(n + 1):
            line(m, ((k - n / 2) * w, -long / 2), ((k - n / 2) * w, long / 2), tint=tint, worn=worn, ground=ground)
        line(m, (-n / 2 * w, -long / 2), (n / 2 * w, -long / 2), tint=tint, worn=worn, ground=ground)


def oil(m, x=0., y=0., z=0., size=1.2, strength=.9):
    """Oil that has dripped on the ground for years: a big stain and a few small ones. 8 triangles."""
    stain(m, "oil", x, y, size, size * m.rnd(.6, 1.), strength, z, flat=True)
    for k in range(3):
        s = size * m.rnd(.15, .4)
        stain(m, "oil", x + m.rnd(-1, 1) * size * .8, y + m.rnd(-1, 1) * size * .8, s, s, strength * m.rnd(.5, 1.), z + .001 * k + .001, flat=True)


def slab(m, w=9., d=6., z=.06, x=0., y=0., piece=3., tint=CONCRETE, cracked=.5, stained=.6, stuff="concrete"):
    """Old concrete laid in squares: joints full of dirt, squares that have sunk or tipped, some broken across, cracks, oil. Its top is at z. 20 triangles a square, 60 a broken one.
    Gives back where weeds would grow: (x, y, how far they spread), for the plants people."""
    weeds, nx, ny = [], max(1, round(w / piece)), max(1, round(d / piece))
    with m.at(x, y, z):
        m.quads("soil", [[(-w / 2, -d / 2, -.035), (w / 2, -d / 2, -.035), (w / 2, d / 2, -.035), (-w / 2, d / 2, -.035)]], tint="#a89880")
        for i, j in np.ndindex(nx, ny):
            a, b = -w / 2 + w * i / nx, -d / 2 + d * j / ny
            weeds += _square(m, a, b, a + w / nx, b + d / ny, tint, cracked, stuff)
        for _ in range(int(w * d / 14 * stained + m.rnd())):
            oil(m, m.rnd(-w * .4, w * .4), m.rnd(-d * .4, d * .4), .012, m.rnd(.5, 1.4), m.rnd(.3, .75))
    return [(x + a, y + b, r) for a, b, r in weeds]


def _square(m, x0, y0, x1, y1, tint, cracked, stuff):
    """One square of a slab, whole, cracked or in two pieces. Gives back spots for weeds."""
    ring, mid = np.array([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), np.array([(x0 + x1) / 2, (y0 + y1) / 2])
    half = np.array([x1 - x0, y1 - y0]) / 2
    pieces, weeds = _broken(m, ring, mid) if m.chance(cracked) else ([grow(ring, -.014)], [])
    for q in pieces:
        if len(q) < 3 or area(q) < .05:
            continue
        sink, tip, lean = m.rnd(-.012, .004), *np.radians((m.dice.normal(0, .35), m.dice.normal(0, .35))) * np.minimum(1, 1.5 / half[::-1])          # a wide one tips less
        sink = max(sink, half @ np.abs((np.sin(lean), np.sin(tip))) - .03)                                                     # no corner lower than the dirt in the joints
        with m.at(*mid, sink, tip=-90 + np.degrees(tip), lean=np.degrees(lean)):
            plate(m, stuff, q - mid, .12, back=False, tint=tint, vary=(.08, .015)[len(pieces) - 1])                   # two halves were cast in one
            if len(pieces) == 1 and m.chance(.7):                                                             # dust and tyre black, more on some squares than on others
                w, h = (x1 - x0) * m.rnd(.6, .96), (y1 - y0) * m.rnd(.6, .96)
                stain(m, m.pick(("soot", "blot")), 0, h / 2, w, h, m.rnd(.15, .5), 0, "#8d7c62")
    if m.chance(cracked * .8):
        name, size = m.pick(("crack1", "crack1", "crack2")), min(x1 - x0, y1 - y0) * m.rnd(.4, .66)      # never so long that it runs off its square, whichever way it lies
        with m.at(*mid, .004, turn=m.rnd(0, 360)), m.at(tip=-90):
            mark(m, name, 0, 0, size * (.45 if name == "crack2" else 1), y=-.004, fade=.9)
    corner = ring[int(m.dice.integers(4))]
    return weeds + [(*(corner * .97 + mid * .03), m.rnd(.08, .2))] * m.chance(.5)


def _broken(m, ring, mid):
    """A square that has broken in two near its middle: both pieces, a ragged joint apart, and two spots for weeds along the break."""
    a = m.rnd(0, math.pi)
    c = np.array([math.cos(a), math.sin(a)])
    off = c @ (mid + m.dice.uniform(-.5, .5, 2))
    weeds = [(*(mid + c * (off - c @ mid) + np.array([-c[1], c[0]]) * t), m.rnd(.1, .3)) for t in (m.rnd(-.9, 0), m.rnd(0, .9))]
    ring = grow(ring, -.014)                                                                                  # before the cut: a thin piece would turn inside out if it were narrowed after it
    with aside(m):
        knots = np.arange(-3, 3, .3) * math.hypot(*np.ptp(ring, axis=0)) / 4 + m.dice.uniform(-.1, .1, 20)
        jags = np.column_stack([knots, m.dice.normal(0, .035, 20)])
    return [_ragged(cut_line(ring, *c, off - .014), c, off - .014, mid, jags), _ragged(cut_line(ring, *-c, -off - .014), c, off + .014, mid, jags)], weeds


def _ragged(q, c, off, mid, jags):
    """A piece whose edge on the line c, off is no clean cut: it follows the jags, points (how far along the line from the middle, how far off it)."""
    way = np.array([-c[1], c[0]])
    for k in range(len(q)):
        p, r = q[k - 1], q[k]
        if abs(c @ p - off) < 1e-6 and abs(c @ r - off) < 1e-6:
            a, b = way @ (p - mid), way @ (r - mid)
            u, out = jags[(jags[:, 0] > min(a, b) + .1) & (jags[:, 0] < max(a, b) - .1)].T
            out = out * np.minimum(1, np.minimum(abs(u - a), abs(u - b)) * 2)                                # calmer near its ends, where the piece may be thin
            between = (mid - c * (c @ mid) + c * off) + np.outer(u, way) + np.outer(out, c)
            return np.concatenate([q[:k] if k else q, between[:: 1 if b > a else -1], q[k:] if k else q[:0]])
    return q
