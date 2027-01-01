"""What the villas of Islas del Sol have in common: the numbers they all keep to, their walls, windows, shutters, roofs and lamps in few triangles, and how the many
stuffs of the small parts are brought down to a dozen."""
import math

import numpy as np

from parts import roofs, tops, walls
from parts.doors import Arch
from parts.modern import bars
from parts.mouldings import blocks
from parts.rooms import cell, pane
from parts.walls import reveals
from parts.wear import band
from parts.windows import Window, surround
from shop import letters
from shop.colour import shade, tint as light
from shop.outline import arc, lines
from shop.solids import beam, box, floor, lathe, panel, sweep, tube

from .villas_rooms import window

FLOOR, UPPER, EAVE, FOOT = .3, 3.7, 7.3, -3.                     # the ground floor, the floor above it, the top of the walls, the foot of the terrace wall
HALF, EDGE, FACE, BACK, SEA = 10., 12., 9.4, -3., -12.          # half the lot, its edge by the street, the house's front and back, the edge by the sea
LOT = ((HALF, EDGE), (-HALF, EDGE), (-HALF, SEA), (HALF, SEA))


def sides(ring):
    """The sides of a ring of corners that runs counter-clockwise from above: each as a wall wants it, outside to the right."""
    return list(zip(ring, [*ring[1:], ring[0]]))


def block(x0, y0, x1, y1):
    """The four corners of a building, its front right one first."""
    return (x1, y1), (x0, y1), (x0, y0), (x1, y0)


# few stuffs -------------------------------------------------------------------------------------------------------------

FEWER = dict(chrome=("steel", None), zinc=("steel", "silver"), duct=("steel", "silver"), iron=("steel", None), brass=("gloss", None), rubber=("plastic", "charcoal"),
             tiles=("pooltiles", None), soil=("stucco", "#6a5440"), concrete=("stone", None), paint=("gloss", None), rope=("canvas", "tan"), smooth=("stucco", None),
             bare=("varnish", "bone"), dark=("varnish", None), dock=("varnish", "bone"), glass=(None, None), atlas_relief=("stone", None), seam=("steel", None),
             plastic=("gloss", None))


def gather(m, *keep, **more):
    """Hands the odd stuffs of the small parts over to the few a villa is made of, each with its paint: the chrome of a ladder to painted steel, a knob's brass
    to gloss. Few stuffs draw quickly. keep names some to leave alone; more sends others away, or the same ones elsewhere. A third word, a number, draws the new picture
    so many times finer: stone at a third of its size makes the scales of a palm."""
    for old, (new, paint, *finer) in {**FEWER, **more}.items():
        if old in m.piles and old not in keep:
            p, n, uv, c, t = m.piles.pop(old).whole()
            if new:
                m.put(new, p, t, n, uv * (finer or [1.])[0], tint=c[:, :3] * (light(paint) if paint else 1.), fade=c[:, 3])


# walls ------------------------------------------------------------------------------------------------------------------

def wall(m, a, b, things=(), z0=FLOOR, z1=EAVE, tint="white", stuff="stucco", age=.3, cut=1.1, gone=(), top=(), spall=False):
    """One side of a house from a to b, with what is set in it: (metres from a, height of its foot, the opening). gone are plain holes. top is the line of its
    upper edge where that isn't level, as (x, z) from right to left. spall lets render drop off it."""
    long = math.dist(a, b)
    shape, holes = [(0, z0), (long, z0), *(top or [(long, z1), (0, z1)])], [u.hole(x, z) for x, z, u in things] + list(gone)
    with m.along(a, b):
        if spall:
            walls.render(m, shape, holes, tint, stuff, age, cut)
        else:
            skin(m, shape, holes, tint, stuff, age, cut, min(z for _, z in shape[2:]))
        set_in(m, things)


def skin(m, shape, holes, tint, stuff, age, cut, head):
    """A sound wall: its face, dirt splashed up its foot and streaks down from its eave, which is at head."""
    panel(m, stuff, shape, holes, 0, cut, tint=tint)
    x0, x1, z0 = min(x for x, _ in shape), max(x for x, _ in shape), min(z for _, z in shape)
    band(m, "splash", x0, x1, z0, .6, .45 + .4 * age, holes=holes), band(m, "streaks", x0, x1, head, min(1.5, (head - z0) * .6), .2 + .5 * age, holes=holes)


def set_in(m, things):
    for x, z, u in things:
        with m.at(x, 0, z):
            u.draw(m)


def boarded(m, a, b, things=(), z0=FLOOR, z1=EAVE, tint="white", rise=.19, age=.25):
    """The same with lapped boards."""
    with m.along(a, b):
        walls.siding(m, walls.slab(math.dist(a, b), z1 - z0, z0), [u.hole(x, z) for x, z, u in things], tint, rise, age=age, cut=3.2, vary=.03)
        set_in(m, things)


def ledge(m, ring, z, h=.14, out=.07, tint="white", stuff="stone", closed=True, cut=3.):
    """A plain band round a house, its foot at z, with a top that sheds water. 8 triangles for every few metres."""
    sweep(m, stuff, [(-.02, 0), (out * .7, 0), (out, h * .35), (out, h * .8), (-.02, h)], [(x, y, z) for x, y in ring], closed=closed, cut=cut, limit=50, ring_closed=False, tint=tint, vary=.03)


def corner_stones(m, ring, z0, z1, long=.55, short=.36, high=.36, out=.045, tint="white", stuff="stone"):
    """Dressed stones up the corners of a house, every other one turned. One block for both sides of a corner, so that none lies in another. 12 triangles a stone."""
    (mx, my), low, top, count = np.mean(ring, 0), [], [], round((z1 - z0) / high)
    for cx, cy in ring:
        u, v = math.copysign(1, cx - mx), math.copysign(1, cy - my)          # the way out from this corner
        for k in range(count):
            a, b = (long, short) if k % 2 else (short, long)
            (p, q), (r, s) = sorted((cx + out * u, cx - a * u)), sorted((cy + out * v, cy - b * v))
            low.append((p, r, z0 + k * (z1 - z0) / count + .006)), top.append((q, s, z0 + (k + 1) * (z1 - z0) / count - .006))
    blocks(m, stuff, low, top, "klrftb", tint)


def capped(m, line, thick=.24, high=.09, out=.05, tint="white", stuff="stone", drop=.22):
    """The coping along the top of a wall that stands up past its roof, in the wall's frame: line is (x, z) from left to right. Behind, it goes down by drop to
    where the roof comes up to it. 16 triangles for each stretch."""
    sweep(m, stuff, [(-.004, -.03), (out, -.03), (out, high), (out - thick, high), (out - thick, -drop)], [(x, 0, z) for x, z in line], ring_closed=False, caps="all", cut=3., limit=50, tint=tint)


# windows ----------------------------------------------------------------------------------------------------------------

def row(xs, z, unit):
    """The same window or door at several places along a wall, as wall wants them. z may be several heights."""
    return [(x, h, unit) for x in xs for h in (z if isinstance(z, tuple) else (z,))]


class Glazed(Window):
    """A villa's window or glass door in a quarter of the shared one's triangles: one sheet of glass, and frames with their bars standing in front of it.

    leaves stand side by side (sash=True: two over each other), each divided into panes across and up. kick is the solid part at a door's foot. case: band, none.
    shut is a pair of shutters' paint. 200 triangles with a band round it, 180 more with shutters.
    """

    def __init__(self, w=1.2, h=2., leaves=2, panes=(2, 3), kick=0., shut=None, pitch=.1, frame=.06, two=False, **rest):
        super().__init__(w, h, **{**dict(case="band", wide=.12, deep=.14), **rest})
        self.leaves, self.panes, self.kick, self.shut, self.frame, self.two, self.pitch = leaves, panes, kick, shut, frame, two, pitch

    def draw(self, m):
        w, h = self.w / 2, self.h
        reveals(m, [(-w, 0, w, h)], self.deep + .03, "stucco", self.trim)
        window(m, self.room, self.w, h, self.deep + .025, (FLOOR, UPPER))
        if self.case == "band":
            surround(m, self) if not self.kick else architrave(m, w, h, self.wide, self.trim)
        frames(m, -w, 0, w, h, self.deep, self.sash, self.leaves, self.panes, self.kick, self.frame, self.two)
        if self.shut:
            folded(m, self)
        if self.extra:
            self.extra(m, self)


def architrave(m, w, h, wide, tint, out=.035):
    """A raised band up both sides of a door and over it. 40 triangles."""
    bars(m, "stucco", [(-w - wide, 0, -w, h), (w, 0, w + wide, h)], -out, 0, "tb", tint=tint)
    bars(m, "stucco", [(-w - wide, h, w + wide, h + wide)], -out, 0, tint=tint)


def frames(m, x0, z0, x1, z1, y, tint, leaves=2, panes=(2, 3), kick=0., wide=.06, two=False):
    """The woodwork before one sheet of glass, its face at y: leaves side by side, or with two one sash over another."""
    look, thin, count, into = dict(tint=tint, vary=.03), .012, 1 if two else leaves, .006          # into the wall all round, off the backs of the reveal
    posts, rails, upright, level, step = [], [], [], [], (x1 - x0) / count
    for k in range(count):
        a, b = x0 + k * step, x0 + (k + 1) * step
        foot, head = z0 + max(kick, wide), z1 - wide
        posts += [(a, z0, a + wide, z1), (b - wide, z0, b, z1)]
        rails += [(a + wide, z0 - into, b - wide, foot), (a + wide, head, b - wide, z1 + into)] + [(a + wide, (z0 + z1) / 2 - .03, b - wide, (z0 + z1) / 2 + .03)] * two
        upright += [(x - thin, foot, x + thin, head) for x in np.linspace(a + wide, b - wide, panes[0] + 1)[1:-1]]
        level += [(a + wide, z - thin, b - wide, z + thin) for z in np.linspace(foot, head, panes[1] + 1)[1:-1]]
    posts[0], posts[-1] = (x0 - into, *posts[0][1:]), (*posts[-1][:2], x1 + into, z1)
    bars(m, "gloss", posts, y - .03, y + .025, "tb", **look), bars(m, "gloss", rails, y - .026, y + .025, "lr", **look)
    bars(m, "gloss", upright, y - .008, y + .025, "tb", **look), bars(m, "gloss", level, y - .006, y + .025, "lr", **look)


def folded(m, u):
    """A pair of shutters folded back against the wall; now and then one has come a little way open again."""
    gap = u.wide + .015 if u.case == "band" else .02
    for s in (-1, 1):
        with m.at(s * (u.w / 2 + gap), -.004, .0, mirror=s < 0):
            leaf(m, u.w / 2 if u.w < 1.5 else .62, u.h, u.shut, u.pitch)


def leaf(m, w, h, tint, pitch=.1, s=.06, t=.045, back=False):
    """One louvred leaf against a wall, its foot at 0 and its left edge at x = 0. 90 triangles, a third of the shared one. back closes it behind, for one that hangs open."""
    zs = [(0, .1), (h * .46, h * .46 + .07), (h - .08, h)] if h > 1.1 else [(0, .08), (h - .07, h)]
    blocks(m, "gloss", [(0, -t, .004), (w - s, -t, .004)], [(s, 0, h), (w, 0, h)], "klrtb" + "f" * back, tint)
    blocks(m, "gloss", [(s, -t + .004, a) for a, _ in zs], [(w - s, 0, b) for _, b in zs], "ktb" + "f" * back, tint)
    q = []
    for (_, a), (b, _) in zip(zs, zs[1:]):
        z = np.linspace(a, b, max(2, round((b - a) / pitch)) + 1)
        q += [[(s, .008 - t, p), (w - s, .008 - t, p), (w - s, -.008, r), (s, -.008, r)] for p, r in zip(z, z[1:])]
        q += [[(s, -.008, p), (w - s, -.008, p), (w - s, .008 - t, p), (s, .008 - t, p)] for p in z[1:-1]]
    m.quads("gloss", q, np.array(q)[..., (0, 2)] + m.dice.uniform(0, 5, (len(q), 1, 2)), tint=tint, vary=.05)
    if back:
        m.quads("gloss", [[(w, -.006, 0), (0, -.006, 0), (0, -.006, h), (w, -.006, h)]], tint=shade(tint, .8))


def fan(m, u, y, tint, spokes=5):
    """The woodwork in the round head of an arch u: a rim along its curve, a hub over the spring and bars spread between them."""
    w, rise = u.w / 2, u.h - u.spring
    at = lambda share, a: (w * share * math.cos(a), y, u.spring + rise * share * math.sin(a))
    rim = [(x * .97, y - .01, u.spring + (z - u.spring) * .97) for x, z in u.line()]
    sweep(m, "gloss", [(-.03, -.02), (.03, -.02), (.03, .025), (-.03, .025)], rim, up=(0, -1, 0), cut=9., limit=60, tint=tint)
    if spokes:
        for a in np.radians(np.linspace(0, 180, spokes + 2)[1:-1]):
            beam(m, "gloss", at(.25, a), at(.97, a), .022, .03, up=(0, -1, 0), bevel=0, end="none", hide="b", tint=tint)
        sweep(m, "gloss", [(-.014, -.01), (.014, -.01), (.014, .02), (-.014, .02)], [at(.25, a) for a in np.radians(np.linspace(0, 180, 9))], up=(0, -1, 0), cut=9., limit=60, tint=tint)


def fanlight(tint="white", leaves=2, panes=(2, 3), kick=0., room="home", spokes=5):
    """Glass with its woodwork to fill an arch: give it as an Arch's fillin. The bars over the spring spread like a fan."""
    def draw(m, u):
        w = u.w / 2
        pane(m, cell(m, room), -w, 0, w, u.h, (-w, 0, w, u.h), u.deep - .005, m.rnd(.75, 1.))
        m.quads("stucco", [[(-w, 0, .004), (w, 0, .004), (w, u.deep, .004), (-w, u.deep, .004)]], tint="stone")
        frames(m, -w, 0, w, u.spring, u.deep - .04, tint, leaves, panes, kick)
        fan(m, u, u.deep - .04, tint, spokes)
    return draw


def front_door(tint="navy", wood="white", spokes=5, rows=((.12, .5), (.62, 1.5), (1.62, 2.02))):
    """Two panelled leaves under a fan of glass, to fill an arch with: the way in. 420 triangles."""
    def draw(m, u):
        w, y, top = u.w / 2, u.deep - .05, u.spring - .05
        pane(m, cell(m, "glow"), -w, top, w, u.h, (-w, top - .6, w, u.h), u.deep - .005, .95)
        fan(m, u, y, wood, spokes)
        bars(m, "gloss", [(-w, top, w, top + .09)], y - .05, y + .05, "lr", tint=wood)
        m.quads("gloss", [[(-w, y + .025, 0), (w, y + .025, 0), (w, y + .025, top), (-w, y + .025, top)]], tint=shade(tint, .35))
        for a, b in ((-w, 0), (0, w)):
            panelled(m, a, b, top, y, tint, rows)
        for s in (-.09, .09):
            lathe_knob(m, s, y - .03, 1.02)
        box(m, "stone", (-w - .06, -.1, -.03), (w + .06, u.deep, .03), bevel=.008, hide="b", tint="chalk")
    return draw


def panelled(m, x0, x1, h, y, tint, rows):
    """One leaf of a door: a skin, and raised panels one over the other. 50 triangles."""
    bars(m, "gloss", [(x0 + .008, .03, x1 - .008, h)], y, y + .03, tint=tint, vary=.02)
    for z0, z1 in rows:
        a, b, c, d = x0 + .11, z0, x1 - .11, min(z1, h - .1)
        bars(m, "gloss", [(a - .03, b - .03, c + .03, d + .03)], y - .02, y, tint=shade(tint, .72)), bars(m, "gloss", [(a, b, c, d)], y - .034, y - .018, tint=shade(tint, 1.06))


def lathe_knob(m, x, y, z, tint="gold"):
    with m.at(x, y, z, tip=90):
        lathe(m, "gloss", [(.034, 0), (.03, .012), (.013, .016), (.013, .04), (.03, .052), (.03, .066), (0, .075)], seg=8, limit=60, tint=tint)


def column(m, x, y, z0, z1, r=.2, tint="white", stuff="stone", seg=14, cap=True):
    """A round column with a swelling shaft between a moulded foot and a plain cap. 340 triangles."""
    top = z1 - (.42 * r if cap else 0)
    box(m, stuff, (x - 1.45 * r, y - 1.45 * r, z0), (x + 1.45 * r, y + 1.45 * r, z0 + .45 * r), bevel=.01, hide="b", tint=tint)
    if cap:
        box(m, stuff, (x - 1.42 * r, y - 1.42 * r, top), (x + 1.42 * r, y + 1.42 * r, z1), bevel=.01, tint=tint)
    foot, head = z0 + .45 * r, top
    line = [(1.3 * r, foot), (1.42 * r, foot + .14 * r), (1.42 * r, foot + .3 * r), (1.22 * r, foot + .46 * r), (1.02 * r, foot + .62 * r)]
    line += [(r, z0 + (z1 - z0) * .34), (.95 * r, z0 + (z1 - z0) * .66), (.85 * r, head - 1.1 * r), (.97 * r, head - 1.06 * r), (.97 * r, head - .9 * r), (.85 * r, head - .86 * r), (.86 * r, head - .42 * r), (1.3 * r, head)]
    lathe(m, stuff, line, x, y, 0, seg, limit=50, tint=tint)


def arched(w, h, tint="white", trim="white", wide=.14, deep=.2, stuff="stucco", wood="white", **how):
    """An arched window or door: the opening, a raised band round it, and the glass."""
    return Arch(w, h, None, stuff, tint, deep, (wide, .035, "stucco", trim) if wide else None, 12, fanlight(wood, **how))


# floors -----------------------------------------------------------------------------------------------------------------

def flags(m, x0, y0, x1, y1, z=FLOOR, size=(.9, .6), tint="stone", stuff="stone", joint=.012, bond=.5, second=None, vary=.07, bed="#7d7568"):
    """A floor of cut slabs with dark joints, each slab its own shade; second paints every other one. 2 triangles a slab."""
    floor(m, stuff, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z - .008, cut=3., tint=bed)
    rows, slabs, odd = lines(y0, y1, size[1]), [], []
    for r, (a, b) in enumerate(zip(rows, rows[1:])):
        count = max(1, round((x1 - x0) / size[0]))
        step, slip = (x1 - x0) / count, bond * (r % 2)
        for k in range(-1, count + 1):
            p, q = max(x0, x0 + (k + slip) * step), min(x1, x0 + (k + 1 + slip) * step)
            if q - p > .05:
                (odd if second and (k + r) % 2 else slabs).append([(p + joint / 2, a + joint / 2, z), (q - joint / 2, a + joint / 2, z), (q - joint / 2, b - joint / 2, z), (p + joint / 2, b - joint / 2, z)])
    for some, paint in ((slabs, tint), (odd, second)):
        if some:
            m.quads(stuff, some, np.array(some)[..., :2] + m.dice.uniform(0, 5, (len(some), 1, 2)), tint=paint, vary=vary)


# roofs ------------------------------------------------------------------------------------------------------------------

def hipped(m, style, x0, y0, x1, y1, z, rise, over=.5):
    """Four slopes over a rectangle whose walls end at z, drawn underneath only as far as one sees. Gives their corners and where the roof's middle is."""
    (w, d), mid, z = (x1 - x0, y1 - y0), ((x0 + x1) / 2, (y0 + y1) / 2), z - style.thick + .015     # its underside comes down on the walls
    if d >= w:
        d = max(d, w + .04)                                       # a ridge of no length would have no direction
        with m.at(mid[0], mid[1]):
            return _hip(m, w, d, z, rise, style, over)
    with m.at(mid[0], mid[1], turn=90):
        return _hip(m, d, w, z, rise, style, over)


def _hip(m, w, d, z, rise, style, over):
    planes = tops.hip(m, w, -d / 2, d / 2, z, rise, style, over)
    if style.finish == "paletile":
        for p in planes[0][2:]:                                  # a lump of mortar where the hips' tiles meet the ridge's
            lathe(m, "cement", [(0, -.1), (.14, 0), (.12, .12), (0, .19)], *p, 7, limit=70, tint="#9a8a74")
    return planes


def mottled(m, stuff, much=.2, wide=1.7, brown=(1., .93, .84)):
    """Patches of older and newer tiles all over what has been drawn of a stuff so far: a roof of one even colour looks like a toy's. much is how much darker the darkest get, wide how
    wide a patch is, brown what age does to the paint."""
    if stuff not in m.piles:
        return
    p, _, _, c, _ = m.piles[stuff].whole()
    way = m.dice.normal(0, 1, (7, 3))
    way *= 2 * math.pi / (wide * m.dice.uniform(1.2, 3.6, (7, 1)) * np.linalg.norm(way, axis=1, keepdims=True))
    old = np.clip(.5 + np.sin(p @ way.T + m.dice.uniform(0, 6.28, 7)).sum(1) / 5.2, 0, 1)[:, None]
    c[:, :3] *= (1 + .35 * much) * (1 - old) + (1 - much) * old * np.array(brown)


def style(finish, tint, trim="white", under=None, age=.3, **how):
    return roofs.Style(finish, tint, trim, under or trim, False, age=age, how=how)


def gutter(m, a, b, z, tint="white", out=.0):
    """A half-round gutter along an eave from a to b, left to right as one sees it from outside. 20 triangles."""
    ring = [(out, 0), (out + .015, -.07), (out + .06, -.1), (out + .105, -.07), (out + .12, 0), (out + .1, 0), (out + .06, -.075), (out + .02, 0)]
    sweep(m, "steel", ring, [(*a, z), (*b, z)], cut=6., limit=70, tint=tint)


def downpipe(m, x, z0, z1, out=.0, tint="white", r=.042, reach=0.):
    """A rainwater pipe down a wall, in its frame, from an eave that stands out by reach and so lies a little lower than the wall's head. 70 triangles."""
    z1 -= reach * .6
    line = [(x, -reach - .05, z1), (x, -reach - .05, z1 - .12), (x, -out - .07, z1 - .12 - reach * .7)] if reach else [(x, -out - .07, z1)]
    tube(m, "steel", [*line, (x, -out - .07, z0 + .12), (x, -out - .2, z0 + .03)], r, 6, tint=tint)
    for z in np.linspace(z0 + .5, z1 - .8, 2):
        box(m, "steel", (x - .06, -out - .07, z - .015), (x + .06, 0, z + .015), bevel=0, hide="f", tint=tint)


# lamps ------------------------------------------------------------------------------------------------------------------

def lantern(m, x=0., y=0., z=2.3, size=1., tint="black", hung=0., arm=.16):
    """A square lantern on a bracket from a wall at y, or with hung on a rod that long. 100 triangles; the shared ones have 400."""
    h, r = .36 * size, .09 * size
    with m.at(x, y if hung else y - arm, z):
        lathe(m, "lamp", [(0, .05 * size), (r * .55, .05 * size), (r * .8, h * .78), (0, h * .8)], seg=6, limit=80, tint="#ffe2ae")
        for k in range(4):
            a = math.radians(90 * k + 45)
            beam(m, "steel", (r * 1.05 * math.cos(a), r * 1.05 * math.sin(a), 0), (r * 1.42 * math.cos(a), r * 1.42 * math.sin(a), h * .8), .014, .014, bevel=0, end="none", tint=tint)
        feet = [(r * 1.05 * c, r * 1.05 * s) for c, s in ((.7071, .7071), (-.7071, .7071), (-.7071, -.7071), (.7071, -.7071))]          # the ends of those four, seen from below
        m.quads("steel", [[(x - .007, y - .007, .0005), (x - .007, y + .007, .0005), (x + .007, y + .007, .0005), (x + .007, y - .007, .0005)] for x, y in feet], tint=tint)
        for low, high, a, b in ((-.03 * size, .012, r * .7, r * 1.15), (h * .78, h * .82, r * 1.55, r * 1.62)):
            lathe(m, "steel", [(0, low), (a, low), (b, high), (0, high)], seg=4, first=45, limit=30, tint=tint)
        lathe(m, "steel", [(0, h * .8), (r * 1.62, h * .8), (r * .5, h * 1.08), (r * .5, h * 1.16), (0, h * 1.26)], seg=4, first=45, limit=30, tint=tint)
        if hung:
            beam(m, "steel", (0, 0, h * 1.2), (0, 0, h + hung), .014, .014, bevel=0, end="none", tint=tint)
        else:
            beam(m, "steel", (0, arm, h * .62), (0, arm, h * 1.3), .07, .02, up=(0, -1, 0), bevel=0, tint=tint)
            tube(m, "steel", [(0, arm, h * .75), (0, arm * .5, h * 1.38), (0, 0, h * 1.38), (0, 0, h * 1.2)], .012, 5, end="none", tint=tint)


def bow(r, a, b, steps, x=0., y=0.):
    """Points on a circle from a to b degrees as pairs, for walls that bend."""
    return [tuple(p) for p in arc(r, a, b, steps, x, y)]


def words(m, text, x, z, high=.2, font="roman", tint="navy", y=-.006, fit=None, arch=0., space=0.):
    """A name in flat letters on a wall or a board, in the wall's frame, its middle at x, z. 40 triangles a letter."""
    with m.at(x, 0, z):
        letters.flat(m, "gloss", [(tint, letters.lay(text, font, high, fit, space, arch=arch))], y)
