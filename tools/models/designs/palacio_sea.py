"""What the sea has left on the resort: sea horses, scallops, dolphins, waves, the golden sun, and domes with gilded ribs. Sculpture of cast stone, gilt here and there, made
to be read from the beach and still to hold where one stands under it."""
import math

import numpy as np

from parts.bodies import flow
from parts.mouldings import blocks
from shop.colour import tint as light
from shop.mesh import unit
from shop.outline import area
from shop.solids import lathe

from .palacio_kit import GOLD, TURQUOISE, WHITE


def loft(m, stuff, line, wide, tall, tint=WHITE, seg=10, n=None, rings=0., ridges=0., close=True, tones=None):
    """A body along a line in space: rings wide across (along y) and tall the other way. rings: how deep every other one is drawn in, ridges: how far its edges stand out, as
    the armour of a sea horse has both."""
    n = n or len(line) * 2
    p, a, b = flow(line, n), np.maximum(flow(np.asarray(wide, float), n), .004), np.maximum(flow(np.asarray(tall, float), n), .004)
    way = unit(np.gradient(p, axis=0))
    side = np.array([0., 1., 0])
    up = unit(np.cross(way, side))
    t = np.linspace(0, 2 * np.pi, seg + 1)
    dent = (1 - rings * (np.arange(n) % 2))[:, None] * (1 + ridges * np.cos(4 * t)[None])
    net = p[:, None] + (a[:, None] * np.cos(t) * dent)[..., None] * side + (b[:, None] * np.sin(t) * dent)[..., None] * up[:, None]
    look = dict(tint=tint) if tones is None else dict(tint=np.repeat(tones(np.linspace(0, 1, n)), seg + 1, 0))
    m.grid(stuff, net, **look)
    if close:
        for k, turn in ((0, 1), (-1, -1)):
            ring = net[k][::turn][:-1]
            m.put(stuff, [p[k], *ring], [(0, (j + 1) % seg + 1, j + 1) for j in range(seg)], np.repeat([way[k] * -turn], seg + 1, 0), tint=tint)


def blade(m, stuff, outline, thick, tint, y=0., bulge=0.):
    """A flat fin in x and z, seen from both sides, thickest in its middle."""
    q = np.asarray(outline, float)
    q = q if area(q) > 0 else q[::-1]
    mid = q.mean(0)
    for s in (-1, 1):
        ring = np.column_stack([q[:, 0], np.full(len(q), y + s * thick / 2), q[:, 1]])
        p = np.array([(mid[0], y + s * (thick / 2 + bulge), mid[1]), *ring])
        t = [(0, j + 1, (j + 1) % len(q) + 1) for j in range(len(q))]
        t = np.array(t)[:, ::-1] if s > 0 else np.array(t)
        m.put(stuff, p, t, np.repeat([(0, float(s), 0)], len(p), 0), tint=tint)
    a, b = q, np.roll(q, -1, 0)
    up = lambda v, s: np.column_stack([v[:, 0], np.full(len(v), y + s * thick / 2), v[:, 1]])
    m.quads(stuff, np.stack([up(a, -1), up(a, 1), up(b, 1), up(b, -1)], 1), tint=tint)


TAIL = [(.11 + r * math.cos(a), .125 + r * math.sin(a)) for a, r in zip(np.radians(np.linspace(560, 180, 13)), np.linspace(.022, .115, 13))]
SPINE = [*TAIL, (-.005, .24), (.03, .36), (.085, .48), (.095, .59), (.05, .70), (.005, .79), (-.01, .86), (.02, .925)]
GIRTH = [*np.linspace(.012, .036, 13), .046, .066, .088, .092, .072, .054, .052, .036]


def seahorse(m, x=0., y=0., z=0., high=6., turn=0., tint=WHITE, gilt=GOLD, stuff="smooth", seg=10, fine=1.):
    """A sea horse that rears up on its coiled tail and looks to +x. 900 triangles."""
    with m.at(x, y, z, turn=turn, size=high):
        loft(m, stuff, [(a, 0, b) for a, b in SPINE], np.array(GIRTH) * .82, GIRTH, tint, seg, round(50 * fine), .17, .12)
        loft(m, stuff, [(-.035, 0, .895), (.03, 0, .915), (.10, 0, .885), (.165, 0, .845), (.235, 0, .80), (.262, 0, .782)], [.028, .052, .040, .019, .017, .026], [.03, .056, .044, .022, .019, .030], tint, seg, round(12 * fine))
        for k in range(5):                                       # the crown
            a = math.radians(70 + k * 27)
            blade(m, "brass", [(.01 + .045 * math.cos(a - .2), .905 + .045 * math.sin(a - .2)), (.01 + .098 * math.cos(a - .09), .905 + .094 * math.sin(a - .09)), (.01 + .098 * math.cos(a + .09), .905 + .094 * math.sin(a + .09)), (.01 + .045 * math.cos(a + .2), .905 + .045 * math.sin(a + .2))], .02, gilt)
        fan = [(.005, .44), *[(-.045 - .085 * math.sin(t) - .012 * (k % 2), .45 + .20 * t / math.pi) for k, t in enumerate(np.linspace(.15, math.pi - .15, 9))], (.045, .665)]
        blade(m, "brass", fan[::-1], .016, gilt, bulge=.006)     # the fin on its back
        for s in (-1, 1):
            m.put("brass", [(.075, s * .050, .915), (.095, s * .054, .897), (.115, s * .047, .912), (.095, s * .050, .930), (.095, s * .064, .913)][::1],
                  [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)] if s < 0 else [(1, 0, 4), (2, 1, 4), (3, 2, 4), (0, 3, 4)], tint="#3a2f22")
            fin = [(.045, .84), (.015, .862), (-.03, .85), (-.04, .815), (-.005, .80)]
            blade(m, stuff, fin, .012, tint, s * .055)


def scallop(m, x=0., z=0., r=1., y=0., out=.28, ribs=11, tint=WHITE, edge=None, stuff="smooth", rows=5, lean=0., back=False):
    """A scallop standing on its hinge before a wall, its ribs running out to a wavy rim: x, z is the hinge. 330 triangles with eleven ribs."""
    a = np.linspace(-1.28, 1.28, ribs * 2 + 1)
    crest = (np.arange(len(a)) % 2).astype(float)
    s = np.linspace(.10, 1., rows + 1)[:, None]
    far = r * s * (.90 + .10 * np.cos(a * .9)) * (1 + .055 * crest * s)
    swell = out * r * np.sin(np.pi * np.clip(s * .86 + .10, 0, 1)) + .075 * r * s * crest
    net = np.stack([np.sin(a) * far, -swell, np.cos(a) * far], -1)
    with m.at(x, y, z, tip=lean):
        tone = light(tint) * (.80 + .22 * crest)[None, :, None] * np.ones((rows + 1, 1, 3))
        if edge:
            tone[-1] = light(edge)
        m.grid(stuff, net, tint=tone.reshape(-1, 3))
        behind = net * (1, .6, 1) + (0, .05 * r, 0) if back is True else net * (1, 0, 1)
        m.grid(stuff, np.stack([net[-1], behind[-1]]), tint=edge or tint)
        if back == "flat":
            q = behind[-1]
            m.put(stuff, [behind[0].mean(0) * (1, 0, 0), *q], [(0, j + 1, j + 2) for j in range(len(q) - 1)], np.repeat([(0, 1., 0)], len(q) + 1, 0), tint=tint)
        elif back:
            m.grid(stuff, behind[:, ::-1], tint=tint)
        if back:
            for front, rear in ((net[::-1, 0], behind[::-1, 0]), (net[:, -1], behind[:, -1]), (net[0], behind[0]))[:2 + (back is True)]:          # a flat one's foot lies behind the hinge
                m.both(stuff, np.stack([front, rear]), tint=tint)
        blade(m, stuff, [(-.34 * r, -.02 * r), (0, -.05 * r), (.34 * r, -.02 * r), (.30 * r, .15 * r), (0, .17 * r), (-.30 * r, .15 * r)], .05 * r, tint, -.035 * r, .07 * r)          # its hinge


def dolphin(m, x=0., y=0., z=0., turn=0., tip=0., long=2.6, tint="#7fb5b4", belly="#dfe8df", stuff="smooth"):
    """A leaping dolphin, its nose to +x and its back bent like a bow. 330 triangles."""
    with m.at(x, y, z, turn=turn, lean=tip, size=long):
        line = [(-.5, 0, -.06), (-.34, 0, .045), (-.15, 0, .115), (.06, 0, .12), (.24, 0, .06), (.36, 0, -.01), (.47, 0, -.075)]
        loft(m, stuff, line, [.012, .05, .092, .102, .082, .052, .013], [.014, .05, .10, .112, .084, .050, .012], tint, 8, 15)
        blade(m, stuff, [(-.08, .20), (.08, .215), (-.05, .36), (-.10, .345)], .022, tint)
        for s in (-1, 1):
            for q in ([(-.43, 0, -.04), (-.53, 0, -.085), (-.64, s * .16, -.13), (-.50, s * .10, -.05)], [(.17, s * .07, .03), (.06, s * .07, .03), (-.02, s * .20, -.06), (.06, s * .17, -.03)]):
                _flipper(m, stuff, q[::s], tint)


def _flipper(m, stuff, q, tint, thick=.016):
    """A fin that lies flat: its upper and its lower side and the edge between them, q its four corners counter-clockwise from above."""
    q = np.array(q, float)
    up = unit(np.cross(q[1] - q[0], q[2] - q[0]))
    q, up = (q, up) if up[2] > 0 else (q[::-1], -up)
    top, low = q + up * thick / 2, q - up * thick / 2
    m.put(stuff, top, [(0, 1, 2), (0, 2, 3)], np.repeat(up[None], 4, 0), tint=tint), m.put(stuff, low, [(0, 2, 1), (0, 3, 2)], np.repeat(-up[None], 4, 0), tint=tint)
    a, b = np.roll(top, -1, 0), np.roll(low, -1, 0)
    m.quads(stuff, np.stack([low, b, a, top], 1), tint=tint)


def sun(m, x=0., y=0., z=0., r=5.2, rays=16, reach=10., tint=GOLD, glow="#f2b544"):
    """The golden sun, the same from the front and from behind: a swelling disc that shines, a rope round it, straight rays and wavy ones by turns."""
    with m.at(x, y, z):
        for s in (1, -1):
            with m.at(turn=0 if s > 0 else 180):
                with m.facing((0, 0, 0), (1, 0, 0), (0, 0, 1)):  # z looks to -y: a lathe lies on its side
                    lathe(m, "led", [(r * .72, .55), (r * .5, .95), (r * .25, 1.15), (0, 1.22)], seg=32, tint=glow)
                    lathe(m, "brass", [(r, 0), (r * 1.0, .45), (r * .93, .72), (r * .86, .5), (r * .80, .5), (r * .76, .74), (r * .72, .55)], seg=32, limit=60, tint=tint)
        for k in range(rays):
            _ray(m, k * 2 * math.pi / rays, r * .97, reach if k % 2 == 0 else r + (reach - r) * .8, k % 2, tint)


def _ray(m, a, r0, r1, wavy, tint):
    """One ray: a ridge in its middle and edges that run to a point."""
    t = np.linspace(0, 1, 9 if wavy else 3)
    half = .155 * r0 * (1 - t) ** (.8 if wavy else 1)
    sway = .13 * r0 * np.sin(t * 2 * math.pi) * (1 - .25 * t) * wavy
    way, side = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)])
    mid = way * (r0 + (r1 - r0) * t)[:, None] + side * sway[:, None]
    for s in (-1, 1):
        ridge = mid + np.array([0, s, 0]) * (.42 * (1 - t) + .04)[:, None]
        net = np.stack([mid - side * half[:, None], ridge, mid + side * half[:, None]], 1)
        for two in (net[:, :2], net[:, 1:]):
            m.grid("brass", two[:, ::-1] if s < 0 else two, tint=tint)


def dome(m, x, y, z, r, rise=None, tint=TURQUOISE, ribs=12, seg=24, tip=2.2, drum=.55, gold=GOLD, rows=7):
    """A round roof of turquoise tile with gilded ribs, a white cornice at its foot, which reaches in over the top of a wall, and a gold spike. 800 triangles."""
    rise = rise or r * 1.12
    a = np.linspace(0, math.pi / 2, rows)
    line = np.column_stack([r * np.cos(a) ** .92, rise * np.sin(a)])
    line[-1, 0] = .0
    with m.at(x, y, z):
        lathe(m, "smooth", [(r * .88, -.06), (r * 1.14, .05), (r * 1.14, .22), (r * 1.07, .30), (r * 1.07, drum * .8), (r * 1.12, drum * .84), (r * 1.12, drum), (r * .96, drum + .05)], seg=seg, limit=30, tint=WHITE)
        lathe(m, "led", [(r * 1.1204, drum * .87), (r * 1.1204, drum * .97)], seg=seg, tint="#ffe6bd")       # a line of light along its foot after dark
        t = np.linspace(0, 2 * math.pi, seg + 1)
        net = np.stack([line[:, :1] * np.cos(t), line[:, :1] * np.sin(t), np.broadcast_to(line[:, 1:], (rows, seg + 1)) + drum], -1)
        n = unit(np.stack([np.cos(t) * np.cos(a)[:, None] / r, np.sin(t) * np.cos(a)[:, None] / r, np.broadcast_to(np.sin(a)[:, None] / rise, (rows, seg + 1))], -1))
        bands = light(tint) * (1 + .10 * (np.arange(rows) % 2))[:, None, None] * (1 + .05 * np.cos(t * ribs))[None, :, None]
        m.grid("seam", net, n, tint=(bands * np.ones((rows, seg + 1, 3))).reshape(-1, 3))
        for k in range(ribs):
            with m.at(turn=k * 360 / ribs):
                rib = np.column_stack([line[:, 0], np.zeros(rows), line[:, 1] + drum])
                out = np.column_stack([np.cos(a), np.zeros(rows), np.sin(a)]) * .018 * r + rib
                w = np.array([0, .032 * r, 0]) * np.linspace(1, .5, rows)[:, None]
                m.grid("brass", np.stack([rib - w, out, rib + w], 1), tint=gold)
        g, b = min(r, 3.5), rise + .05 * r
        ball = [(.14 * g * math.cos(v), b + .26 * g + .14 * g * math.sin(v)) for v in np.radians((-62, -22, 22, 62))]
        lathe(m, "brass", [(r * .18, rise - .07 * r), (r * .18, rise + .02 * r), (r * .10, b), (.05 * g, b + .1 * g), *ball, (.035 * g, b + .44 * g), (.08 * g, b + .48 * g), (.03 * g, b + .53 * g), (0, rise + tip)],
              z=drum, seg=12, limit=50, tint=gold)


def capital(m, x, z, w, y=-.3, tint=GOLD):
    """A small gilded shell on a block: the head of a pier."""
    blocks(m, "smooth", [(x - w / 2, y - .08, z - .25)], [(x + w / 2, .04, z + .03)], "klrtbf", WHITE)
    scallop(m, x, z, w * .9, y * .6, .2, 7, tint, stuff="brass", rows=3, back="flat")
