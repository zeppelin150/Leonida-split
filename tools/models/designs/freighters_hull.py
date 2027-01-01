"""The hulls of the container ships: plates, bulwark at the bow, and everything that is painted, welded and rusted on her sides."""
from contextlib import contextmanager

import numpy as np

from parts import hulls, hulls_more, marine, wear
from parts.drawings import drawing
from shop import letters
from shop.mesh import unit
from shop.outline import circle, oblong
from shop.solids import lathe
from shop.stuffs import add

from . import freighters_bits as bits

add("shipside", "plates", 6., rough=1.25, bump=.5)            # the welded plates of a cutter, calmer: at full strength every dent mirrors the sky like a coin on a side so long


def hull(m, c):
    """Her hull in the paints of c, with no bulwark but a low kerb, so that the deck lies where the stand-in has it."""
    h = hulls.hull(m, "ship", long=c.long, wide=c.wide, paint=c.paint, bottom=c.bottom, stripe=c.boot, trims=c.kerb, sheer=getattr(c, "sheer", None), age=c.age, free=c.deck + .15, wall=(.15, .15), camber=.1, aft=0.,
                      deck_stuff="steel", deck_tint=c.decks, scuppers=0, skin="shipside", **c.shape)
    bulb(m, h, *c.bulb)
    rudder(m, h)
    h.calm = c.calm
    calm(m, c.calm)
    snug(h)
    waterline(m, h, c.age)
    return h


def snug(h):
    """Makes everything laid on her side lie on the plates as they are drawn, which are flat, and not on her true lines, which are up to 4 cm in front of them or behind."""
    p = h.skin_at(h.s, np.r_[np.linspace(0, 1, 4)[:-1], np.linspace(1, 2, 7)[:-1], np.linspace(2, 3, 7)])
    k = np.arange(p.shape[0] * p.shape[1]).reshape(p.shape[:2])
    a, b, c, d = k[:-1, :-1].ravel(), k[:-1, 1:].ravel(), k[1:, 1:].ravel(), k[1:, :-1].ravel()
    tri, true = p.reshape(-1, 3)[np.concatenate([np.stack([a, b, c], -1), np.stack([a, c, d], -1)])], h.press

    def press(along, up, depth, left=False, hang=False, stern=False):
        q, n = true(along, up, depth, left, hang, stern)
        if not stern:
            foot, side = q - n * (depth + h.slack)[:, None], -1 if left else 1
            q[:, 0] += side * _behind(tri, foot[:, 1:], foot[:, 0] * side)
        return q, n
    h.press, h.slack = press, .012


def _behind(tri, at, x):
    """How much further out than x the drawn triangles stand at the places (y, z); 0 beyond their edges."""
    a, u, v = tri[:, 0], tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]
    area = u[:, 1] * v[:, 2] - u[:, 2] * v[:, 1]
    area = np.where(np.abs(area) < 1e-9, np.inf, area)
    got = []
    for some in np.array_split(at, len(at) // 2000 + 1):
        dy, dz = (some[:, None, k] - a[None, :, k + 1] for k in (0, 1))
        s, t = (dy * v[:, 2] - dz * v[:, 1]) / area, (dz * u[:, 1] - dy * u[:, 2]) / area
        inside = (s > -1e-4) & (t > -1e-4) & (s + t < 1.0001) & np.isfinite(area)
        got.append(np.where(inside, a[:, 0] + s * u[:, 0] + t * v[:, 0], -np.inf).max(1))
    far = np.concatenate(got)
    return np.where(np.isfinite(far), far, x) - x


@contextmanager
def finely(h, cut):
    """Inside this the shared lettering is cut small enough to follow the flare of her bow."""
    wide, h.wide = h.wide, cut / .14
    yield
    h.wide = wide


def rudder(m, h):
    """The head of her rudder, which shows under the counter when one comes up astern in a small boat."""
    y = h.net[0, 0, 1] + .035 * h.long
    top, long, half = float(np.interp(y, h.net[0, :, 1], h.net[0, :, 2])) + .15, .022 * h.long, .012 * h.wide
    lens = [(half, 0), (half * .8, long * .35), (0, long * .5), (-half * .8, long * .35), (-half, 0), (-half * .5, -long * .4), (0, -long * .6), (half * .5, -long * .4)]
    with m.at(0, y, 0):
        bits.block(m, lens, -2.6, top + 2.6, h.tones["bottom"], lid=False, stuff=h.skin)


def waterline(m, h, age):
    """Weed and slime along the water, higher in some places than in others, and the grey scum over it."""
    keel, stem = h.net[0], h.net[:, -1]
    a, b = float(keel[np.argmax(keel[:, 2] < -.9), 1]), float(np.interp(0, stem[:, 2], stem[:, 1])) - .9
    for left in (False, True):
        with h.sheet(m, left, cut=9.) as s:
            x = np.linspace(a, b, int((b - a) / 4))
            top = .35 + .75 * age * (.55 + .45 * np.sin(x * .11) * np.sin(x * .037 + 1)) + s.dice.uniform(-.06, .06, len(x))
            top = (top + .3) * np.clip(np.minimum(x - a, b - x) / 9, 0, 1) - .3                                   # it runs out towards both ends
            k = np.array([0, .5, 1])[:, None]
            p = np.stack(np.broadcast_arrays(-x[::-1] if left else x, -.003, -.35 + (top[::-1] + .35) * k), -1)
            s.grid("atlas_tide", p, np.broadcast_to((0., -1, 0), p.shape), np.stack(np.broadcast_arrays(x / 5.3, .03 + .94 * k), -1), fade=.75 + .25 * age)


def bulb(m, h, r, reach, up=.3):
    """The swelling at the foot of her stem, its back so high over the water and its tip so far in front of the waterline."""
    stem, a = h.net[:, -1], np.linspace(0, np.pi / 2, 7)
    tip, foot = np.interp(0, stem[:, 2], stem[:, 1]) + reach, h.net[0, -1, 1] - 3 * r
    with m.at(0, foot, up - r, tip=-90):
        lathe(m, h.skin, [(r * .5, 0), (r * .9, r * 2), *zip(r * np.cos(a), tip - foot - 1.5 * r + r * 1.5 * np.sin(a))], seg=18, limit=70, tint=h.tones["bottom"])


def calm(m, much):
    """Stretches the picture of her plates: made for a cutter's six metres, it would show its dents forty times along a ship like this."""
    pile = m.piles["shipside"]
    pile.uv = [uv * much for uv in pile.uv]


def edge(h, y, inset=.25):
    """A spot on her deck beside the rail: x, y, z."""
    x, z = h.rail(y)
    return x - inset, y, z + .1


def side_rail(m, h, y0, y1, tint="white", step=12., gaps=()):
    """Rails along both sides from y0 to y1, standing on the kerb. gaps leave out a piece from a to b, for a gangway."""
    for side in (-1, 1):
        cuts = [y0, *(v for a, b, s in gaps if s == side for v in (a, b)), y1]
        for a, b in zip(cuts[::2], cuts[1::2]):
            ys = np.linspace(a, b, max(1, round((b - a) / step)) + 1)
            bits.rail(m, [(side * (h.rail(y)[0] - .16), y, h.rail(y)[1] + .05) for y in ys], 1.05, 1.9, tint=tint)


def stern_rail(m, h, tint="white"):
    """The rail across her transom, which is bowed."""
    x = h.net[-1, 0, 0] - .25
    k = np.linspace(-1, 1, 5)
    bits.rail(m, [(x * v, h.net[-1, 0, 1] - h.tuck * (1 - v * v) + .25, h.net[-1, 0, 2] + .05) for v in k], tint=tint)


def bow_line(h, y0, steps=12):
    """Her rail round the bow, from y0 on one side over the stem to the other: points, and the way out of each."""
    top = hulls.loop(h)
    far = int(np.argmax(top[:, 1]))
    line = top[:far + 1]
    ys = np.linspace(y0, line[-1, 1] - .02, steps) ** 1.
    ys = y0 + (line[-1, 1] - y0) * (1 - (1 - np.linspace(0, 1, steps)) ** 1.5)
    half = np.stack([np.interp(ys, line[:, 1], line[:, k]) for k in range(3)], -1)
    half[:, 1] = ys
    q = np.concatenate([half, half[-2::-1] * (-1, 1, 1)])
    way = unit(np.gradient(q, axis=0) * (1, 1, 0))
    return q, np.stack([way[:, 1], -way[:, 0], 0 * way[:, 0]], -1)


def shell(m, h, y0, high, flare=.3, ramp=4., tint="white", inner=None, cap="white", thick=.16, rows=2, curl=0.):
    """A wall that stands up from her rail round the bow and carries on her flare: a bulwark, or a tall shield against the wind.

    ramp is how many metres it takes to reach its height at both ends, curl bends its head back inwards. Gives back its upper edge.
    """
    q, out = bow_line(h, y0)
    from_end = np.minimum(np.cumsum(np.linalg.norm(np.diff(q, axis=0, prepend=q[:1]), axis=1)), np.cumsum(np.linalg.norm(np.diff(q[::-1], axis=0, prepend=q[-1:]), axis=1))[::-1])
    tall = high * (.12 + .88 * np.clip(from_end / ramp, 0, 1))[:, None]
    share = np.linspace(0, 1, rows + 1)
    face = np.stack([q + out * (flare * k - curl * k * k) * tall + (0, 0, 1) * tall * k for k in share])
    back = face - out * thick
    run = np.cumsum(np.linalg.norm(np.diff(q, axis=0, prepend=q[:1]), axis=1))
    flat = np.stack(np.broadcast_arrays(run, share[:, None] * high), -1) * (.3 if high > 4 else h.calm)        # the plates' picture drawn out, as calm() does
    m.grid(h.skin, face, uv=flat, tint=tint)
    m.grid("steel" if high > 4 else h.skin, back[:, ::-1], tint=inner or tint)
    a, b = (-thick - .11, .17) if curl else (-thick - .008, .162)          # the line runs with its right hand inboard; a shield that leans inwards stands further out under its cap
    marine.trim(m, "steel", [(a, -.12), (b, -.12), (b, .08), (a, .08), (a, -.12)], face[-1][::-1] - out[::-1] * thick, tint=cap)
    for end in (0, -1):                                          # the two short edges where it begins
        strip = np.stack([face[:, end], back[:, end]], 1)
        m.grid("steel", strip if end else strip[:, ::-1], tint=cap)
    return face[-1], out


def cheek(m, h, y0, high, flare, curl, shapes, s, size, k0=.2):
    """A drawing bent over a shield that shell() made, s metres from where that begins on either side, its foot at the share k0 of the shield's height."""
    q, out = bow_line(h, y0)
    run = np.cumsum(np.linalg.norm(np.diff(q, axis=0, prepend=q[:1]), axis=1))
    for at in (s, run[-1] - s):
        def over(p, at=at):
            """From the drawing's own plane to the shield."""
            u, k = at + p[:, 0], k0 + p[:, 1] / high
            foot, n = (np.stack([np.interp(u, run, part[:, i]) for i in range(3)], -1) for part in (q, out))
            up = np.stack([0 * k, 0 * k, np.ones_like(k)], -1)
            return foot + n * ((flare * k - curl * k * k) * high + .05)[:, None] + up * (k * high)[:, None], unit(n - up * (flare - 2 * curl * k)[:, None])
        letters.flat(m, "paint", [(paint, [[p * size for p in word] for word in words]) for paint, words in shapes], over=over)


def stays(m, h, y0, high, flare, tint):
    """Brackets behind a bulwark, every second point of it."""
    q, out = bow_line(h, y0)
    for p, n in zip(q[2:-2], out[2:-2]):
        bits.sheets(m, "steel", [[p - n * .2, p - n * .95, p + n * (flare * high - .3) + (0, 0, high), p + n * (flare * high - .18) + (0, 0, high)]], .05, tint=tint)


# paint --------------------------------------------------------------------------------------------------------

def owner(m, h, words, y, high, z, ink="white", font="slab", ghost=None, space=.12):
    """The line's name in letters as high as a house on both sides. ghost is an older name that shows through the paint."""
    for left in (False, True):
        with h.sheet(m, left, cut=3.) as s:
            at = -y if left else y
            if ghost:
                letters.flat(s, "paint", [(ghost[1], letters.moved(letters.lay(ghost[0], font, high * .92, fine=.05), at + high * .55, z - high * .2))], -.0112)
            letters.flat(s, "paint", [(ink, letters.moved(letters.lay(words, font, high, space=space, fine=.04), at, z))], -.0145)


def patch(m, h, y, z, long, high, tint, left=False, grown=True):
    """A place on her side that was painted again: a clean rectangle, or a few that overlap."""
    with h.sheet(m, left, cut=1.5) as s:
        at = -y if left else y
        for k in range(3 if grown else 1):
            dx, dz = (m.rnd(-.3, .3) * long, m.rnd(-.3, .3) * high) if k else (0, 0)
            a, b = long / 2 * (1 if not k else m.rnd(.3, .6)), high / 2 * (1 if not k else m.rnd(.4, .7))
            q = np.array([(at + dx + i * a, -.003 - .003 * k, z + dz + j * b) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            s.quads(h.skin, [q], q[:, [0, 2]] * h.calm, tint=tint)


def rust(m, h, y, z, w, high, left=False, much=.8, kind=None):
    with h.sheet(m, left, cut=2. if y < .25 * h.long else .9) as s:
        wear.stain(s, kind or m.pick(("rustrun", "rustwide", "rustrun")), -y if left else y, z, w, high, much, -.0165)


def scupper(m, h, y, left, z, w=.5):
    """A drain at deck level with what has run out of it in twenty years."""
    with h.sheet(m, left, cut=2.) as s:
        x = -y if left else y
        s.quads("rubber", [[(x - w / 2, -.016, z), (x + w / 2, -.016, z), (x + w / 2, -.016, z + .2), (x - w / 2, -.016, z + .2)]], tint="black")
    rust(m, h, y, z, w * m.rnd(1.6, 3.4), m.rnd(.35, .95) * z, left, m.rnd(.5, .9))


def drains(m, h, count, y0, y1):
    for left in (False, True):
        for y in np.linspace(y0, y1, count) + m.dice.uniform(-2, 2, count):
            scupper(m, h, y, left, h.rail(y)[1] - .5)


def scraped(m, h, y0, y1, z, high, count, tint="#554a48"):
    """Where she has rubbed along quays: bundles of thin scratches that run out to points, down to the primer or the steel, and a little rust under some of them."""
    for left in (False, True):
        with h.sheet(m, left, cut=3.) as s:
            for _ in range(count):
                y, up, long = m.rnd(y0, y1), z + m.rnd(-.5, .5) * high, m.rnd(1.5, 7)
                x, paint = -y if left else y, m.pick((tint, tint, "#8a4f3e"))
                for k in range(int(m.dice.integers(2, 6))):
                    a, half, t = x + m.rnd(-.35, .35) * long, long * m.rnd(.15, .5), m.rnd(.012, .05)
                    v, rise, belly = up + k * m.rnd(.06, .16), m.rnd(-.06, .06), m.rnd(-.5, .5) * half
                    s.quads("steel", [[(p, -.0175 - .0013 * k, q) for p, q in ((a - half, v), (a + belly, v - t), (a + half, v + rise), (a - belly, v + t))]], tint=paint)
                for _ in range(int(m.dice.integers(0, 3))):
                    wear.stain(s, m.pick(("rustrun", "drip")), x + m.rnd(-.4, .4) * long, up, m.rnd(.2, .5), m.rnd(.6, 1.8), .55, -.0255)


def signs(m, h, y_thrust, z, ink="white", tugs=(-.29, .26)):
    """What a pilot and a tug master read on her bow and her sides: the thruster's wheel, the bulb, where to push."""
    r = .036 * h.wide
    for left in (False, True):
        with h.sheet(m, left, cut=2.) as s:
            at = lambda y: -y if left else y
            ring, x = circle(r, 20), circle(r * .76, 20)
            bars = [[oblong(r * 1.5, r * .17) @ np.array([[c, d], [-d, c]])] for c, d in ((.707, .707), (.707, -.707))]
            letters.flat(s, "paint", [(ink, letters.moved([[ring, x[::-1]]], at(y_thrust), z))], -.012)
            for k, bar in enumerate(bars):
                letters.flat(s, "paint", [(ink, letters.moved([bar], at(y_thrust), z))], -.013 - .001 * k)
            bulb = [(-1, .55), (-.55, .55), (-.55, -.1), (.5, -.1), (1., -.35), (.75, -.75), (-1, -.75)]
            letters.flat(s, "paint", [(ink, letters.moved([[np.array(bulb)[::-1] * (-1 if left else 1, 1) * r * 1.1]], at(y_thrust + 3.1 * r), z))], -.012)
            for y in np.multiply(tugs, h.long):
                head = np.array([(-.55, 0), (0, -.8), (.55, 0), (.2, 0), (.2, .7), (-.2, .7), (-.2, 0)]) * r * .9
                letters.flat(s, "paint", [(ink, [[head + (at(y), z + .6)]]), (ink, letters.moved(letters.lay("TUG", "slab", r * .7, fine=.06), at(y), z + 1.6 * r + .6))], -.012)


def emblem(m, name, size, x=0., z=0., y=-.01, disc=None, swap=None):
    """A funnel's or a house's badge in a wall's frame: one of the library's drawings on a disc."""
    if disc:
        letters.flat(m, "paint", [(disc, [[circle(size * .68, 24, x, z + size * .5)]])], y)
    letters.flat(m, "paint", [(paint, [[q * size + (x, z) for q in word] for word in word_s]) for paint, word_s in drawing(name, swap)], y - .008)


def marks(m, h, c):
    """Her name, port, draught marks, anchors and load line."""
    with finely(h, 1.9):
        hulls_more.name(m, h, c.name, c.port, ink=c.ink, high=c.name_high, at=c.name_at, drop=c.name_drop)
    hulls_more.draughts(m, h)
    with finely(h, 1.2):
        hulls_more.hawse(m, h, y=c.anchor_y, size=.095 * c.wide, rust=c.age)
    signs(m, h, .385 * c.long, c.sign_z, c.ink, getattr(c, "tugs", (-.29, .26)))
