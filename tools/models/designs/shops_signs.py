"""Names and advertisements for the merchants' streets, in fewer corners than parts.signs has: they are read from across the road or from under an arcade.

In a wall's frame: x along, z up, the wall at y = 0, faces looking out to -y.
"""
import numpy as np

from parts.wear import band, stain
from pictures.signs import drawing
from shop import letters as writing
from shop.colour import shade
from shop.letters import lay, moved, size_of
from shop.outline import circle, lines, oblong
from shop.solids import beam, box, lathe, plate, rod, tube


def words(text, font="block", high=.4, x=0., z=0., fine=.016, **how):
    """Letters with their middle at x, z, their curves no finer than a passer-by can see: fine is how far they may stray, in capitals."""
    return moved(lay(text, font, high, fine=fine, **how), x, z)


def fitted(text, font, w, h, x=0., z=0., fine=None):
    """Letters made as large as a field w by h allows, their middle at x, z."""
    return moved(lay(text, font, fit=(w, h), fine=fine or (.035 if h < .4 else .02)), x, z)


def art(picture, x, z, size, swap=None):
    """One of the workshop's drawings as layers of paint, x, z its middle."""
    return [(p, moved(q, x, z - size / 2, size=size)) for p, q in drawing(picture, swap)]


def flower(x, z, r, petals="white", heart="yellow", leaf="bottle"):
    """Jasmine as a sign painter does it, as layers of paint."""
    turns = np.radians(np.arange(90, 450, 72))
    leaves = [[_petal(x, z, r * 1.5, r * .3, a + .63)] for a in turns[::2]]
    return [(leaf, leaves), (petals, [[_petal(x, z, r, r * .36, a)] for a in turns]), (heart, [[circle(r * .17, 9, x, z)]])]


def _petal(x, z, long, wide, a):
    """Small ones have fewer corners: on a sampler or a hanging board nobody can count them."""
    half = ((.45, .88), (.86, .8)) if long < .3 else ((.35, .75), (.7, 1.), (.93, .6))
    line = np.array([(0, 0), *((long * p, -wide * q) for p, q in half), (long, 0), *((long * p, wide * q) for p, q in half[::-1])])
    c, s = np.cos(a), np.sin(a)
    return np.stack([x + line[:, 0] * c - line[:, 1] * s, z + line[:, 0] * s + line[:, 1] * c], -1)


def field(m, w, h, x=0., z=0., slip=.01):
    """A block of colour with the edges that a brush gives it."""
    a = oblong(w, h, x, z)
    p = np.concatenate([np.linspace(p, q, max(3, round(np.hypot(*(q - p)) / .5)))[:-1] for p, q in zip(a, np.roll(a, -1, 0))])
    return [[p + m.dice.normal(0, slip, p.shape)]]


def ray(x, z, r0, r1, a, w=.1):
    """A stroke that points away from x, z at a degrees clockwise from up."""
    c, s = np.cos(np.radians(a)), np.sin(np.radians(a))
    return np.array([(p * c + q * s + x, -p * s + q * c + z) for p, q in ((-w / 2, r0), (w / 2, r0), (w / 2 * .6, r1), (-w / 2 * .6, r1))])


def net(shapes, gap):
    """Lines that cut flat shapes into pieces, so that paint can wear off in one place and hold in the next."""
    every = np.concatenate([q for q in shapes])
    (x0, z0), (x1, z1) = every.min(0), every.max(0)
    return [[(x, z0 - .01), (x, z1 + .01)] for x in lines(x0, x1, gap)[1:-1]] + [[(x0 - .01, z), (x1 + .01, z)] for z in lines(z0, z1, gap)[1:-1]]


def onwall(m, layers, left=.86, gap=.9, y=0., swing=.1, base=None):
    """Paint laid on a rendered wall long ago: left is how much of it still holds. layers are (paint, letters), the last on top. The first ones, base in number,
    are a coat of their own under the others: what is written on it then doesn't cut it into pieces, and it shows where a letter has come off. Letters hold
    better than the field they stand on: they were gone over each time somebody complained, and a name that nobody can read is none."""
    base = (len(layers) > 1) if base is None else base
    for k, (coat, hold, sway) in enumerate(((layers[:base], left, swing), (layers[base:], 1.012 - .5 * (1 - left), swing * .3))):
        if coat:
            a = m.dice.uniform(0, 6, 3)
            thin = lambda q, a=a, hold=hold, sway=sway: np.clip(hold + sway * (np.sin(q[:, 0] * 1.9 + a[0]) * np.sin(q[:, 1] * 2.6 + a[1]) + .5 * np.sin(q[:, 0] * 6 + q[:, 1] * 5 + a[2])), 0, 1)
            writing.flat(m, "wallpaint", coat, y - .0055 - .004 * k, net([q for _, word in coat for loops in word for q in loops], gap), fade=thin, vary=.02)


def letters(m, text, high=.4, x=0., z=0., font="block", tint="oxblood", side=None, deep=.05, off=.025, run=.5, stuff="gloss", **how):
    """Solid letters, the middle of the line at x, z, set off the wall by off on pins that nobody sees, with a run of rust below some. 60 triangles a letter in
    the plainer fonts: nobody comes nearer than the width of the street, so their edges are square."""
    every = words(text, font, high, x, z, **how)
    writing.raised(m, stuff, every, deep, -off, tint, side or shade(tint, .55), soft=0, loose=.4)
    for word in every:
        q = np.concatenate(word)
        if m.chance(run):
            stain(m, "rustrun", (q[:, 0].min() + q[:, 0].max()) / 2, q[:, 1].min() + .02, .1, high * m.rnd(.6, 1.3), .5)


def nameboard(m, text, w, h, x=0., z=0., font="block", ink="cream", tint="bottle", trim="gold", second=None, y=-.03, high=.5, age=.5, thick=.03, free=False):
    """A painted board across a shop's wall, its foot at z: words, a smaller line in script, a moulding round it. free: it hangs clear and is seen from behind.
    300 triangles and 15 a letter."""
    mid, line = z + h * (.6 if second else .5), [(ink, words(text, font, h * high, x, 0, fit=None))]
    wide = size_of(line[0][1])[0]
    if wide > w * .9:
        line = [(ink, moved(line[0][1], x * (1 - w * .9 / wide), 0, size=w * .9 / wide))]
    line = [(p, moved(q, 0, mid)) for p, q in line]
    if second:
        line.append((trim, moved(lay(second, "script", fit=(w * .8, h * .24), fine=.02), x, z + h * .2)))
    box(m, "paint", (x - w / 2, y, z), (x + w / 2, y + thick, z + h), bevel=.005, hide="" if free else "f", cut=.8, tint=tint)
    writing.flat(m, "gloss", line, y - .004)
    for a, b in (((x - w / 2, z), (x + w / 2, z)), ((x - w / 2, z + h), (x + w / 2, z + h)), ((x - w / 2, z), (x - w / 2, z + h)), ((x + w / 2, z), (x + w / 2, z + h))):
        beam(m, "gloss", (a[0], y, a[1]), (b[0], y, b[1]), .045, .045, up=(0, -1, 0), bevel=.01, hide="" if free else "b", tint=trim)
    band(m, "streaks", x - w / 2, x + w / 2, z + h - .02, h * .9, age, y)


def pricelist(m, x, z, w, h, head, rows, tint="#22302b", ink="chalk", bright="butter", font="hand"):
    """What things cost, chalked on a board whose middle is at x, z: rows of (thing, price). 12 triangles a letter."""
    box(m, "varnish", (x - w / 2, -.022, z - h / 2), (x + w / 2, 0, z + h / 2), bevel=.004, hide="f")
    m.quads("smooth", [[(x + s * (w / 2 - .03), -.026, z + v * (h / 2 - .03)) for s, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], tint=tint)
    step, layers = (h - .28) / len(rows), [(bright, fitted(head, font, w * .74, .11, x, z + h / 2 - .115, .1))]
    for k, (thing, price) in enumerate(rows):
        for text, s, paint in ((thing, -1, ink), (price, 1, bright)):
            line = lay(text, font, min(.052, step * .5), fine=.16)
            layers.append((paint, moved(line, x + s * (w / 2 - .075 - size_of(line)[0] / 2), z + h / 2 - .25 - step * k)))
    writing.flat(m, "smooth", layers, -.029)


def swinging(m, text, w=.9, h=.5, second=None, font="block", ink="cream", tint="oxblood", trim="gold", picture=None, drop=.14, oval=False, age=.5):
    """A board painted on both sides that hangs on two chains from whatever is at z = 0 and faces -y. Turn it a quarter to have it read along a walk. 400 triangles."""
    mid, t = -drop - h / 2, np.linspace(0, 2 * np.pi, 20, endpoint=False)
    shape = np.stack([w / 2 * np.cos(t), mid + h / 2 * np.sin(t)], -1) if oval else oblong(w, h, 0, mid)
    face = [(trim, [[_shrunk(shape, mid, w, h, .025), _shrunk(shape, mid, w, h, .04)[::-1]]]), *_said(w, h, mid, text, second, picture, font, ink, trim, .62 if oval else .84)]
    with m.at(turn=m.rnd(-5, 5), lean=m.rnd(-2, 2)):
        plate(m, "paint", shape, .03, y=-.015, tint=tint)
        for way in (0, 180):
            with m.at(turn=way):
                writing.flat(m, "gloss", face, -.019)
                band(m, "streaks", -w * .3, w * .3, mid + h * (.35 if oval else .48), h * .8, age, -.02)
        for s in (-1, 1):
            rod(m, "iron", (s * w * .36, 0, .01), (s * w * .36, 0, mid + h * (.36 if oval else .5)), .007, 5, end="none", tint="black")


STAVES = [(0, .03), (.17, .03), (.172, 0), (.192, 0), (.232, .17), (.243, .31), (.232, .45), (.192, .62), (.172, .62), (.17, .59), (0, .59)]          # half a cask


def cask(m, x, z, text, out=.34):
    """What a rum shop hangs over the street: a cask on two chains under a scrolled iron arm, x, z its middle, its head to the street. 520 triangles."""
    arm = z + .47
    beam(m, "iron", (x, 0, arm), (x, -out - .78, arm), .034, .034, bevel=0, tint="charcoal")
    box(m, "iron", (x - .05, -.025, arm - .12), (x + .05, .005, arm + .62), bevel=.006, hide="f", tint="charcoal")
    t = np.linspace(0, 1, 9)
    curl = [(x, -out - .66 + .1 * a * np.sin(b), arm + .12 - .1 * a * np.cos(b)) for a, b in zip(np.linspace(1, .45, 9), np.linspace(0, 5.2, 9))]
    tube(m, "iron", [(x, -.01 - (out + .55) * k, arm + .52 - .5 * np.sin(k * np.pi / 2)) for k in t][:-1] + curl, .013, 5, tint="charcoal")
    for y in (-out - .12, -out - .5):
        rod(m, "iron", (x, y, arm), (x, y, z + .225), .008, 5, end="none", tint="charcoal")
    with m.at(x, -out, z, tip=90):
        lathe(m, "bare", STAVES, seg=14, limit=50, upright=True, tint="#94653c")
        for a, b, r0, r1 in ((.012, .05, .199, .208), (.13, .165, .226, .236), (.455, .49, .236, .226), (.57, .608, .208, .199)):
            lathe(m, "iron", [(r0 - .01, a), (r0, a), (r1, b), (r1 - .01, b)], seg=14, limit=20, tint="charcoal")
    writing.flat(m, "gloss", [("cream", fitted(text, "slab", .27, .12, x, z, .03))], -out - .594)


def _said(w, h, mid, text, second, picture, font, ink, trim, wide):
    """What stands on a hanging board: a picture with words below it, two lines, or one."""
    high, up = (.2, -.34) if picture else (.34, .08) if second else (.5, 0)
    face = art(picture, 0, mid + h * (.1 if second or text else 0), h * .62) if picture else []
    if text:
        face.append((ink, _fitted(words(text, font, h * high, 0, mid + h * up, .03), w * wide)))
    if second and not picture:
        face.append((trim, moved(lay(second, "block", fit=(w * .6, h * .14), fine=.055), 0, mid - h * .27)))
    return face


def _shrunk(shape, mid, w, h, by):
    return (shape - (0, mid)) * (1 - 2 * by / w, 1 - 2 * by / h) + (0, mid)


def _fitted(line, wide):
    """Letters made small enough to go in."""
    (x0, z0), (x1, z1) = (f([f(q, 0) for word in line for q in word], 0) for f in (np.min, np.max))
    k = min(1., wide / (x1 - x0))
    return moved(moved(line, 0, -(z0 + z1) / 2), 0, (z0 + z1) / 2, size=k)
