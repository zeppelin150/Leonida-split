"""What one remembers of each ship: on Concha Soledad a stack that a storm threw over and the beach balls that came out of it, and how her crew spends its Sundays."""
import numpy as np

from parts import beach, furniture_light, games, hulls, marine, marine_more, wear
from parts.yard import container
from shop import letters
from shop.mesh import Model
from shop.solids import box

from . import freighters_bits as bits
from .freighters_stow import HIGH, LONG, WIDE

LEANS = ((6., 4), (11., 4), (15.5, 3))                    # the fallen rows from inside to the rail: how far over, how many boxes
PAINTS = (("#9c4230", 1), ("#c8703a", 3), ("#3f7a60", 2), ("#dfdbce", 5), ("#2d6389", 0))


def fallen(m, bay):
    """Three rows to starboard that lean on one another like books, the last of them out over the sea. One has burst open at the top."""
    for k, (lean, tiers) in enumerate(LEANS):
        with m.at(bay.x(bay.n - len(LEANS) + k) + WIDE / 2, bay.y0 + LONG / 2, bay.z, lean=lean):
            for t in range(tiers):
                paint, firm = PAINTS[(k * 2 + t * 3) % 5]
                last = (k, t) == (2, tiers - 1)
                with m.at(-WIDE / 2 + m.rnd(-.12, .12) * t + .2 * last, m.rnd(-.2, .2) * t, t * (HIGH + .01), turn=-6. if last else m.rnd(-1.2, 1.2) * (t > 0)):
                    container(m, 0, 0, 0, 90, 40, firm, paint, age=.8, dents=1., plain=k < 2 and t < 2 - k, open=(35, 95) if last else 0.)
    x, z = bay.half, bay.z
    for s, y in ((-1, bay.y0 - .3), (1, bay.y1 + .3)):             # lashing rods that broke, hanging where they hung
        bits.sticks(m, "steel", [(x - 1.2 * k, y, z + 2.3) for k in range(4)], [(x - 1.2 * k + m.rnd(-.5, .9), y + s * .1, z - m.rnd(.2, 1.6)) for k in range(4)], .024, "#8d8a82")


def torn_rail(m, h, y0, y1, side=1):
    """A piece of the ship's rail bent outboard by what fell on it."""
    ys = np.linspace(y0, y1, 9)
    out = np.sin(np.linspace(0, np.pi, 9)) * 1.1
    foot = np.array([(side * (h.rail(y)[0] - .16), y, h.rail(y)[1] + .05) for y in ys])
    head = foot + np.stack([side * out, 0 * out, 1.05 - out * .55], -1)
    bits.sticks(m, "steel", foot, head, .026, "white")
    for k in (1., .62, .3):
        line = foot + (head - foot) * k
        bits.sticks(m, "steel", line[:-1], line[1:], .026, "white")


def _ball(paints):
    kit = Model("ball", 3)
    beach.beach_ball(kit, r=.36, paints=paints)
    return kit


def balls(m, spots):
    """Beach balls in heaps. spots: (x, y, z, how many, how far they have rolled along x, and along y)."""
    kits = [_ball(p) for p in (("red", "white") * 3, ("yellow", "white", "royal", "white", "yellow", "royal"), ("aqua", "white", "conch", "white", "aqua", "conch"))]
    for x, y, z, count, wide, deep in spots:
        taken = []
        for _ in range(count):
            for _ in range(20):
                p = np.array([x + m.rnd(-1, 1) * wide, y + m.rnd(-1, 1) * deep])
                if all(np.hypot(*(p - q)) > .72 for q in taken):
                    taken.append(p)
                    break
        for p in taken:
            m.place(m.pick(kits), [(*p, z, m.rnd(0, 360))], shift=False)


def sunday(m, x, y, z, beds):
    """The crew's roof: a pool welded out of an old hatch cover, and beds in the lee of the funnel. beds: (x, y, turn)."""
    a, b = (x - 2.6, y - 1.6), (x + 2.6, y + 1.6)
    for lo, hi in (((a[0], a[1]), (b[0], a[1] + .1)), ((a[0], b[1] - .1), (b[0], b[1])), ((a[0], a[1] + .1), (a[0] + .1, b[1] - .1)), ((b[0] - .1, a[1] + .1), (b[0], b[1] - .1))):
        box(m, "steel", (*lo, z), (*hi, z + 1.15), 0, 9., tint="#2f7f7a")
    m.quads("water", [[(a[0], a[1], z + .95), (b[0], a[1], z + .95), (b[0], b[1], z + .95), (a[0], b[1], z + .95)]], tint="#7fc9cf", fade=.85)
    m.quads("steel", [[(a[0], a[1], z + .3), (b[0], a[1], z + .3), (b[0], b[1], z + .3), (a[0], b[1], z + .3)]], tint="#8fd0d2")
    bits.rungs(m, (b[0] + .25, y, z), (b[0] + .05, y, z + 1.4), .45, .3, "silver", (0, 1, 0))
    for (bx, by, turn), paint in zip(beds, ("red", "yellow", "aqua", "white")):
        furniture_light.sunbed(m, bx, by, z, turn=turn, pad=paint)


def hoop(m, x, y, z):
    """A board and its ring on the after wall of the engine casing, and the lines painted under it."""
    with m.along((x - 2, y), (x + 2, y), z):
        games.hoop_board(m, 2, 3.05)
        wear.stain(m, "blot", 2, 2.2, 1.2, 1., .5, .05)          # the wall stands .06 behind the board, which clears a ledge
        _tally(m, -2.5, 2.4)
    a = np.radians(np.linspace(180, 360, 13))
    bow = np.stack([x + 1.5 * np.cos(a), y - 3.1 + 1.5 * np.sin(a), np.full(13, z + .03)], -1)
    for line in ([(x - 1.5, y - .1, z + .03), (x - 1.5, y - 3.1, z + .03), (x + 1.5, y - 3.1, z + .03), (x + 1.5, y - .1, z + .03)], bow):
        _stripe(m, np.array(line, float))


def _stripe(m, q, half=.04):
    """A painted line on deck along points that run so that its left hand is its upper side."""
    way = np.gradient(q, axis=0)
    out = np.stack([-way[:, 1], way[:, 0], 0 * way[:, 0]], -1) / np.linalg.norm(way, axis=1)[:, None] * half
    m.grid("paint", np.stack([q - out, q + out]), np.broadcast_to((0., 0, 1), (2, len(q), 3)), tint="white")


def _tally(m, x, z):
    """Who has won how often since the last dry dock: deck hands against engine room, five strokes to a bundle."""
    for k, (words, count) in enumerate((("CUBIERTA", 23), ("MAQUINAS", 18))):
        up = z - k * .95
        letters.flat(m, "paint", [("#2f5b94", letters.moved(letters.lay(words, "block", .26, fine=.03), x, up))], .048)
        for j in range(count):
            a, b = x - .85 + (j // 5) * .36 + (j % 5) * .06, up - .5
            q = [(a, b), (a + .025, b), (a + .025, b + .26), (a, b + .26)] if j % 5 < 4 else [(a - .26, b + .03), (a - .24, b), (a + .0, b + .23), (a - .02, b + .26)]
            m.quads("paint", [[(u, .047 - .001 * (j % 5 == 4), v) for u, v in q]], tint="#2f5b94")


def yacht(m, x, y, z):
    """Somebody's motor yacht, 23 metres of her, going home as deck cargo: in a steel cradle, lashed down with webbing, her windows taped."""
    with m.at(x, y, z + 1.75):
        h = hulls.hull(m, "yacht", long=23.4, wide=5.3, paint="#f1efe8", bottom="#26374f", stripe="#c99a3a", age=.1)
        d = h.deck(0)
        low = np.array([(-1.9, -6.5), (1.9, -6.5), (1.95, 1.5), (1.2, 5.4), (-1.2, 5.4), (-1.95, 1.5)])
        marine.house(m, low, d, 1.75, {0: 0, 2: .1, 4: .1, 1: .05, 5: .05, 3: 1.5}, {1: [(.55, 1.35, .04, .97, 4)], 5: [(.55, 1.35, .03, .96, 4)], 2: [(.55, 1.35, .05, .9, 2)], 4: [(.55, 1.35, .1, .95, 2)],
                                                                                 3: [(.3, 1.5, .05, .95, 2)], 0: [(.1, 1.5, .15, .85, 2)]}, tint="#f1efe8")
        top = low * (1, .78) + (0, -1.3)
        marine.slab(m, "gelcoat", top * (1.12, 1.05), d + 1.86, .14, .04, tint="#f1efe8")
        up = top * (.82, .66) + (0, -.4)
        marine.house(m, up, d + 1.86, 1.25, {0: 0, 3: .8}, {1: [(.35, .95, .05, .95, 3)], 5: [(.35, .95, .05, .95, 3)], 3: [(.3, 1.1, .05, .95, 1)]}, tint="#f1efe8")
        marine.slab(m, "gelcoat", up * (1.15, 1.1), d + 3.2, .1, .03, tint="#f1efe8")
        with m.at(0, -2.2, d + 3.2):
            marine_more.arch(m, 2.6, 1., rake=.6)
        marine.railing(m, [(s * (h.rail(v)[0] - .15), v, h.rail(v)[1]) for s, vs in ((1, (2, 5, 8, 10.4)), (-1, (10.4, 8, 5, 2))) for v in vs], .7, 1, 1.6)
    for v in (-8, -3, 2, 7):                                     # the cradle, and the straps over her deck
        half = h.out(v, .9) + .15
        for s in (-1, 1):
            bits.sheets(m, "steel", [[(x + s * .5, y + v, z), (x + s * 2.7, y + v, z), (x + s * half, y + v, z + 2.5), (x + s * (half - .25), y + v, z + 1.9)]], .14, tint="#c9662f")
        edge, zr = h.rail(v)
        rows = [(x - 3.4, y + v + .2, z + .05), (x - edge - .05, y + v + .2, z + 1.8 + zr), (x + edge + .05, y + v + .2, z + 1.8 + zr), (x + 3.4, y + v + .2, z + .05)]
        for a, b in ((rows[0], rows[1]), (rows[3], rows[2])):
            bits.sticks(m, "canvas", [a], [b], .05, "#c9a13a", 4)
