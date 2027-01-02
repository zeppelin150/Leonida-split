"""Dona Caridad, the islands' own little box ship: her house right up in the bow, two cranes of her own, and on her hatches whatever people wait for: cars, a bus, water tanks, mattresses.

She is as large as the Tropic Express, which sails from Florida to the Bahamas: 107 m by 20.6, and five bays of 40 foot boxes lengthwise. Another bay would take a ship of 120 m."""
import numpy as np

from parts import cars, cloth, rooftop, site
from shop import letters
from shop.solids import box, lathe

from . import freighters_bits as bits
from . import freighters_deck as deck
from . import freighters_house as house
from . import freighters_hull as hulls
from . import freighters_stow as stow

FIRMS = (2, 2, 3, 6, 7, 7, 1, 5)


def ship(m, c):
    h = hulls.hull(m, c)
    sides(m, h, c)
    cargo(m, h, c)
    front(m, h, c)
    after(m, h, c)


def sides(m, h, c):
    hulls.owner(m, h, "ISLEÑA DE CARGA", -18.5, 1.9, 2.9, "#efe6cc", space=.16)
    hulls.marks(m, h, c)
    for y, z, long, high, left, tint in ((11, 2.9, 8, 1.6, False, "#a8503f"), (-34.5, 3., 6, 1.4, True, "#8c3d33"), (10, 2.6, 5, 1.3, True, "#b0604c"), (-40, 2.5, 5, 1.7, False, "#8a5a4a")):
        hulls.patch(m, h, y, z, long, high, tint, left)
    hulls.drains(m, h, 9, -47, 39)
    hulls.scraped(m, h, -41, 14, 2.7, 1.3, 12, "#4f403d")
    fenders(m, h)
    hulls.side_rail(m, h, -53., 41)
    hulls.stern_rail(m, h)
    hulls.shell(m, h, 41., 1.15, .3, 2., c.paint, "#c4b88f", "white")
    hulls.stays(m, h, 41., 1.1, .3, "#c4b88f")


def fenders(m, h):
    """Lorry tyres on chains along both sides, for the quays of the small islands that have nothing of the kind. No two hang at the same height, and none before the names."""
    for s in (-1, 1):
        for y in (-50.5, -43, -39.5, -32, -3.2, 3, 14, 19, 33.5, 37.5):
            y, z = y + m.rnd(-.9, .9), m.rnd(1.7, 2.9)
            if m.chance(.12):
                continue
            x, top = h.out(y, z) + .17, h.rail(y)
            with m.at(s * x, y, z, lean=90, turn=0):
                rooftop.tyre(m, 0, 0, -.17, .62, .34, m.rnd(0, 30), plain=True)
            bits.sticks(m, "rust", [(s * (x - .02), y, z + .5)], [(s * (top[0] + .03), y, top[1])], .03, "#8f6a55", 4)


def cargo(m, h, c):
    first = [stow.Bay(h, y, t, 7, s) for y, t, s in ((-40., 0, ()), (-26.35, 3, [(0, .3, 1)]))]
    mid = [stow.Bay(h, y, t, 7, s) for y, t, s in ((-10.55, 4, [(.7, 1, 1)]), (3.1, 2, ()))]
    last = [stow.Bay(h, 18.9, 4, 7, [(0, .15, 1), (.55, .7, 1)])]
    for bays, holds in ((first, ("BODEGA 4", "BODEGA 3")), (mid, ("BODEGA 3", "BODEGA 2")), (last, ("BODEGA 1", "BODEGA 1"))):
        stow.run_of(m, h, bays, c, holds)
        stow.boxes(m, bays, FIRMS, .5, .3, cold=((1, 0, 1),) if bays is first else ())
        stow.rods(m, bays)
    for k, (y, way, reach) in enumerate(((-12.35, 180, 25), (17.1, 180, 25))):
        deck.crane(m, -7.4, y, h.deck(y, 7.4), 12.7, reach, way, "#d9a53a", str(k + 1))
    used_cars(m, first[0], first[1])
    top(m, mid[1])
    deck.pipes(m, h, -40, 31, first[0].half - 2.2, tint="#9c5a3e")


CARS = (("saloon", "#7f9aa3"), ("wagon", "#8a4b38"), ("pickup", "#c9b98e"), ("saloon", "#dcd8cb"), ("van", "#c8c3b4"), ("coupe", "#9c4230"), ("saloon", "#3f7c6b"), ("pickup", "#4f6f8f"), ("wagon", "#b9a04a"),
        ("coupe", "#2f3a45"), ("saloon", "#a98a86"))


def used_cars(m, bay, boxed):
    """Cars from the auctions on the mainland, parked so close that nobody could open a door, and three more on top of the boxes."""
    for k, (kind, paint) in enumerate(CARS[:10]):
        row, col = divmod(k, 5)
        cars.car(m, -4.9 + col * 2.45, bay.y0 + 3.2 + row * 5.6, bay.z - .05, m.rnd(-2, 2) + 180 * (k % 3 == 1), paint, kind, rust=m.rnd(.1, .7), plain=True)
        if k % 2:
            bits.sticks(m, "canvas", [(-4.9 + col * 2.45 + s * .9, bay.y0 + .9 + row * 5.6, bay.z) for s in (-1, 1)], [(-4.9 + col * 2.45 + s * .5, bay.y0 + 1.3 + row * 5.6, bay.z + .55) for s in (-1, 1)], .03, "#c9a13a")
    for k, (row, paint, kind) in enumerate(((3, "#a53a30", "pickup"), (4, "#dcd8cb", "van"), (5, "#6aa0a8", "saloon"))):
        z = boxed.z + boxed.high[row] * stow.HIGH
        cars.car(m, boxed.x(row), boxed.y0 + 3.4 + k * .6, z, m.rnd(-3, 3), paint, kind, rust=.4, plain=True, stands="flat" if k == 2 else "wheels")


def top(m, bay):
    """On the low stack between the cranes: the school bus, water tanks for somebody's roof, mattresses, a tarpaulin over who knows what."""
    z = bay.z + bay.high[0] * stow.HIGH
    bus(m, bay.x(5), bay.y0 + 6, z)
    for k in range(5):
        tank_(m, bay.x(3) - .6 + (k % 2) * 1.35, bay.y0 + 1.2 + (k // 2) * 1.5, z, m.pick(("#2f5b94", "#33363a", "#2f5b94")))
    for k in range(6):
        with m.at(bay.x(3) + m.rnd(-.1, .1), bay.y1 - 2.6 + m.rnd(-.1, .1), z + .012 + .19 * k, turn=90 + m.rnd(-6, 6)):
            site.mattress(m, wide=1.4, lying=True, plain=True)
    load_cover(m, bay.x(1), bay.y0 + 4.5, z)


def tank_(m, x, y, z, tint):
    """A ribbed plastic water tank of 700 litres, as stands on every roof of the islands."""
    r = .56
    ring = [(r, 0)] + [(r + .03 * (k % 2), .12 + k * .13) for k in range(8)]
    lathe(m, "plastic", [*ring, (r * .8, 1.25), (.22, 1.38), (.22, 1.45), (0, 1.46)], x, y, z, seg=12, tint=tint)


def load_cover(m, x, y, z):
    """Something bulky under an old tarpaulin, tied down."""
    k, n = np.array([-1.35, -1.1, -.97, -.93, -.45, 0, .45, .93, .97, 1.1, 1.35]), np.array([-1.16, -1.06, -.99, -.96, -.7, -.34, -.3, .1, .5, .54, .8, .96, .99, 1.06, 1.16])
    u, v = np.meshgrid(k, n)
    crates = np.interp(v, [-.34, -.3, .5, .54], [1.25, 1.9, 1.9, 1.45])              # three crates of different heights under it
    down = np.minimum(np.interp(np.abs(u), [.93, .97, 1.1, 1.35], [1, .9, .45, 0]), np.interp(np.abs(v), [.96, .99, 1.06, 1.16], [1, .9, .45, 0]))
    sag = .09 * np.cos(np.clip(u, -.9, .9) * np.pi) * (down == 1) + .04 * np.sin(v * 23) * (down < 1)
    p = np.stack([x + np.clip(u, -1, 1) * 1.02 + .14 * np.sin(v * 31) * np.clip(np.abs(u) - 1, 0, 1) * np.sign(u), y + np.clip(v, -1, 1) * 3.4, z + .02 + (crates - sag) * down], -1)
    m.grid("canvas", p, uv=p[..., :2] + p[..., 2:] * .7, tint="#4f6f5f")
    for e in (-2.6, -.9, .6, 2.4):
        top = float(np.interp(e / 3.4, [-.34, -.3, .5, .54], [1.25, 1.9, 1.9, 1.45])) + .05
        line = np.array([(x - 1.16, y + e, z + .05), (x - 1.0, y + e, z + top), (x + 1.0, y + e, z + top), (x + 1.16, y + e, z + .05)])
        bits.sticks(m, "rope", line[:-1], line[1:], .025, "#d8cba6")


def bus(m, x, y, z, paint="#d9a02c"):
    """A yellow school bus with a long bonnet, sold on after thirty years. The old words are painted over, the new ones belong to a convent school. 900 triangles."""
    with m.at(x, y, z):
        half, a, b = 1.17, -4.9, 2.9
        shell = [(-half, .75), (half, .75), (half, 2.45), (half * .82, 2.82), (-half * .82, 2.82), (-half, 2.45)]
        bits.block(m, bits.square(-half, a, half, b), .75, 1.72, paint, lid=False, stuff="gloss")
        roof = np.array([[(u, v, w - .0) for u, w in shell[2:]] for v in (a, b)])
        m.grid("gloss", roof[:, ::-1], tint="white")
        for v, flip in ((a, 1), (b, -1)):
            m.quads("gloss", [[(u, v, w) for u, w in shell[2:]][::flip]], tint=paint)
        m.quads("gloss", [[(-half, b, .76), (half, b, .76), (half, a, .76), (-half, a, .76)]], tint="charcoal")
        _bonnet(m, b, paint)
        box(m, "gloss", (-.9, b + 1.9, .62), (.9, b + 2.05, .95), .02, tint="black")
        box(m, "gloss", (-half, a - .12, .6), (half, a, .9), .02, tint="black")
        _panes(m, half, a, b)
        for v in (a + 1.9, b + 1.):
            for s in (-1, 1):
                with m.at(s * (half - .3), v, .5, lean=90):
                    lathe(m, "rubber", [(.3, -.16), (.5, -.14), (.5, .14), (.3, .16), (.3, -.16)], seg=14, tint="charcoal")
                    lathe(m, "gloss", [(0, -.1), (.18, -.1), (.31, -.13), (.31, .13), (.18, .1), (0, .1)], seg=12, tint="silver")


def _bonnet(m, b, paint):
    """The bus's nose: a bonnet that narrows and falls forward, mudguards, a black grille, two lamps, mirrors on arms."""
    back, front = [(-.86, b, .7), (.86, b, .7), (.86, b, 1.62), (.6, b, 1.74), (-.6, b, 1.74), (-.86, b, 1.62)], [(-.66, b + 1.9, .7), (.66, b + 1.9, .7), (.66, b + 1.9, 1.42), (.46, b + 1.88, 1.52), (-.46, b + 1.88, 1.52), (-.66, b + 1.9, 1.42)]
    m.quads("gloss", [[back[k - 1], front[k - 1], front[k], back[k]] for k in range(6)], tint=paint)
    m.quads("gloss", [[front[k] for k in (1, 0, 5, 2)], [front[k] for k in (2, 5, 4, 3)]], tint=paint)
    m.quads("gloss", [[(.42, b + 1.91, .82), (-.42, b + 1.91, .82), (-.42, b + 1.91, 1.34), (.42, b + 1.91, 1.34)]], tint="black")
    a = np.radians(np.linspace(0, 180, 9))
    for s in (-1, 1):
        arch = np.stack([np.stack([np.full(9, x), b + 1. - .68 * np.cos(a), .5 + .66 * np.sin(a)], -1) for x in sorted((s * .62, s * 1.16))])
        m.grid("gloss", arch[:, ::-1], tint=paint), m.grid("gloss", arch * 1., tint="charcoal")
        box(m, "gloss", (s * .56 - .1, b + 1.88, 1.02), (s * .56 + .1, b + 1.95, 1.22), .03, tint="cream")
        bits.sticks(m, "gloss", [(s * 1.1, b + .05, 2.3)], [(s * 1.4, b + .5, 2.3)], .025, "black")
        box(m, "gloss", (s * 1.4 - .1, b + .48, 1.95), (s * 1.4 + .1, b + .54, 2.35), .01, tint="black")


def _panes(m, half, a, b):
    """The bus's windows, its black lines and its words."""
    for p, q, long in (((half, a), (half, b), b - a), ((-half, b), (-half, a), b - a)):
        with m.along(p, q):
            for k in range(8):
                x0 = .25 + k * (long - .4) / 8
                m.quads("gloss", [[(x0, -.008, 1.62), (x0 + .8, -.008, 1.62), (x0 + .8, -.008, 2.3), (x0, -.008, 2.3)]], tint="#222d33")
            for z in (.98, 1.5):
                m.quads("gloss", [[(0, -.009, z), (long, -.009, z), (long, -.009, z + .05), (0, -.009, z + .05)]], tint="black")
            m.quads("paint", [[(1.6, -.009, 1.08), (6.2, -.009, 1.08), (6.2, -.009, 1.46), (1.6, -.009, 1.46)]], tint="#ead9b0")
            letters.flat(m, "paint", [("#1f4a94", letters.lay("COLEGIO SANTA TERE", "block", .3, fine=.05))], -.014, over=lambda q: (np.stack([q[:, 0] + 3.9, 0 * q[:, 0] - .014, q[:, 1] + 1.27], -1),
                                                                                                                                                   np.repeat([[0., -1, 0]], len(q), 0)))
    for p, q in (((half, b), (-half, b)), ((-half, a), (half, a))):
        with m.along(p, q):
            m.quads("gloss", [[(.2, -.01, 1.7), (2 * half - .2, -.01, 1.7), (2 * half - .2, -.01, 2.4), (.2, -.01, 2.4)]], tint="#222d33")


def front(m, h, c):
    """House, bridge and boat, close behind the bow, with the owner's trust in God in large letters under the bridge windows."""
    z, half, y0, y1 = h.deck(36), c.house_half, 34.8, 43.3
    house.storeys(m, c, y0, y1, half, z, 0, 2, lambda side, k: _lights(side, 2 * half, y1 - y0, k))
    top = z + 6.
    with m.along((half, y1), (-half, y1), top):
        letters.flat(m, "paint", [("#1f6b66", letters.moved(letters.lay("DIOS CUIDA LA CARGA", "slab", .82, fine=.04), half, -1.35))], -.014)
    with m.along((-half, y0), (half, y0), z):
        hulls.emblem(m, "mermaid", 2.5, 3.1, 4.5, -.014)
    house.zigzag(m, c, 2.9, y0, z, 2, 3.4)
    house.bridge(m, c, y1 - 5.5, y1 + .6, half + .4, top + .1, half + .4)
    for s in (-1, 1):
        house.sidelight(m, s, s * (half + .4), y1 - 2, top + .15)
        with m.along((half, y0), (half, y1), z) if s > 0 else m.along((-half, y1), (-half, y0), z):
            bits.door(m, 1.5 if s > 0 else 7., 0, c.house, lit=True, leaf=c.trim)
    house.lifeboat(m, half + 1.45, y0 + 4.7, z + 1.2, 1, 5.)          # low beside the house, or whoever steers would look into her hood
    house.ledge(m, -half - 1.7, y0 + .8, -half, y0 + 7.6, z + 3., c.decks_up, "lfk", c.house)
    house.rafts(m, -half - .9, y0 + 3, z + 3., -1, 3)
    roof = top + .1 + 2.9 + .22
    house.monkey(m, c, -half + .2, y1 - 5.2, half - .2, y1 + .4, roof)
    house.clutter(m, -half + .7, y0 + 1, half - .7, y0 + 3.6, top + .1, c.house)
    house.tower(m, c, 0, y1 - 3, roof, 7.6, ("#2f7f7a", "#e8c64a", "#2f7f7a"), 2.2)
    bow(m, h)


def _lights(side, wide, deep, k):
    if side == "front":
        return np.linspace(1.4, wide - 1.4, 5) if k == 0 else ()
    if side == "aft":
        return (1.3,)
    return np.linspace(1.3, deep - 1.3, 3 if k == 1 else 4)


def bow(m, h):
    """One windlass in the middle, its two chains, bollards, and a small mast."""
    z = h.deck(45)
    for s in (-1, 1):
        with m.at(s * 1.75, 46.6, z, size=.7):
            deck.windlass(m, 0, 0, 0, (.9, 3.6), "#2f7f7a")
        for y in (44.4, 48.6):
            x = h.rail(y)[0]
            deck.bitts(m, s * (x - 1.2), y, h.deck(y, x), 90, r=.17)
    deck.coil(m, 0, 44.3, z, .5)
    deck.foremast(m, 0, 49.9, h.deck(49.9), 8.5, "white", lamps=False)


def after(m, h, c):
    z = h.deck(-45)
    deck.funnel(m, c, -44.4, z, 7.15, 6, 11.4, lambda m, x, high: hulls.emblem(m, "pelican", 2.2, x, high * .46, -.02, disc="#efe6cc"), 3.6)
    deck.sterndeck(m, h, c, -50.9, "#2f7f7a")
    cloth.washing(m, (-4.7, -47.4, z + 9.2), (-4.7, -41.5, z + 9.2), .2, ("shirt", "sheet", "trousers", "towel", "shorts"), posts=False)
    bits.sticks(m, "steel", [(-4.7, y, z + 7.2) for y in (-47.5, -41.4)], [(-4.7, y, z + 9.3) for y in (-47.5, -41.4)], .05, "#8d8a82", 4)
    with m.at(4.4, -46.2, z + 7.23, turn=90):
        rooftop.packaged(m, 2., 1.2, 1.1, c.house, None)
    for y in (-41.8, -43.4):
        bits.mushroom(m, 4.6, y, z + 7.23, .3, 1., c.house)
    house.ensign(m, 0, -52.9, z, 3.8, ("#2f7f7a", "#e8c64a", "#2f7f7a"))
