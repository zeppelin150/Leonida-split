"""What the two churches of Cayo Hueso, the wreckers' warehouse and the armory share: walls laid in courses of cast stone, stained glass, robed figures, crosses, candles.

The buildings are in lm_churches_reef*.py, lm_churches_saul*.py, lm_churches_wreck*.py and lm_churches_arm*.py. What makes each of them itself:
  Our Lady of the Reef  cream blocks in tall and low courses, twin silver spires, a grotto of reef rock in the garden
  St. Saul's            smooth white render, heads like folded paper over every opening, towers in tiers, red doors, graves round the corner
  Wreckers' Lookout     boards gone silver, a curly false front, stairs climbing through an open timber tower, a yard full of salvage
  The Armory            lapped boards in yellow, a bowed cornice between two eight-sided lanterns with witches' hats, a balcony over the door
"""
import math
from contextlib import contextmanager

import numpy as np

from parts import wear
from parts.arched import Arched, follow
from parts.doors import spandrels
from parts.rooms import cell, lot
from parts.walls import _remember as remember
from parts.wear import free
from parts.windows import slats
from shop.colour import tint as light
from shop.mesh import net_normals, unit
from shop.outline import clip, grow, span
from shop.solids import beam, box, lathe, panel

# walls laid in courses -------------------------------------------------------------------------------------------


def coursed(m, outline, holes=(), tint="cream", courses=(.43, .19), long=1.05, out=.026, soft=.018, stuff="stone", vary=.045, start=0):
    """Blocks in tall and low courses by turns, each with its own edges, so that the joints are real grooves. 10 triangles a block. outline is convex, holes are
    the openings; where one ends in the middle of a course, its blocks are cut there. start says whether the first course is a tall one (0) or a low one (1)."""
    shape, low, k, found = np.asarray(outline, float), float(np.min(np.asarray(outline)[:, 1])), start, []
    top = shape[:, 1].max()
    while low < top - .02:
        high = low + courses[k % len(courses)]
        high = top if top - high < .07 else high
        found += _course(m, shape, holes, low, high, long, (k % 4) * .37)
        low, k = high, k + 1
    _blocks(m, found, stuff, tint, out, soft, vary)


def _cuts(holes, low, high):
    """The openings that reach into a course, and the heights between which their sides run straight up."""
    near = [h for h in holes if h[1] < high - 1e-3 and h[3] > low + 1e-3]
    return near, sorted({low, high, *(v for h in near for v in (h[1], h[3]) if low + .015 < v < high - .015)})


def _course(m, shape, holes, low, high, long, shift):
    """One course: pieces of block, as outlines in x and z."""
    near, stops = _cuts(holes, low, high)
    x0, x1 = shape[:, 0].min(), shape[:, 0].max()
    first = math.floor((x0 - shift * long) / long)
    joints = [(first + k + shift + m.rnd(-.07, .07)) * long for k in range(int((x1 - x0) / long) + 3)]
    out = []
    for p, q in zip(stops, stops[1:]):
        line = span(shape, (p + q) / 2) or (0, 0)
        for a, b in free(*line, _at(near, (p + q) / 2)):
            ends = [a - (a == line[0]), *_within(joints, max(a + .12, x0 + .16), min(b - .12, x1 - .16)), b + (b == line[1])]
            out += [clip(np.array([(c, p), (d, p), (d, q), (c, q)]), shape) for c, d in zip(ends, ends[1:])]
    return [q for q in out if _worth(q)]


def _at(holes, z):
    return [(h[0], h[2]) for h in holes if h[1] < z < h[3]]


def _within(joints, a, b):
    return [x for x in joints if a < x < b]


def _worth(q):
    return len(q) > 2 and np.ptp(q[:, 0]) > .012 and np.ptp(q[:, 1]) > .012


def _blocks(m, found, stuff, tint, out, soft, vary):
    faces, tones, uvs = [], [], []
    flat = lambda q, y: np.insert(np.asarray(q, float), 1, y, 1)
    for q in found:
        small = min(soft, .28 * min(np.ptp(q[:, 0]), np.ptp(q[:, 1])))
        face, far = flat(grow(q, -small), -out - m.rnd(-.003, .003)), flat(q, 0.)
        n, slide = len(q), m.dice.uniform(0, 5, 2)
        new = [face[[0, k, k + 1, min(k + 2, n - 1)]] for k in range(1, n - 1, 2)] + [np.array([far[k], far[(k + 1) % n], face[(k + 1) % n], face[k]]) for k in range(n)]
        faces += new
        uvs += [f[:, ::2] + slide for f in new]
        tones += [light(tint) * max(.5, 1 + m.dice.normal(0, vary)) * (1 + m.dice.normal(0, vary * .35, 3))] * len(new)
    if faces:
        m.quads(stuff, faces, np.array(uvs), tint=np.repeat(np.array(tones), 4, 0))


# glass -------------------------------------------------------------------------------------------------------------

AMBER = (("#8a5a1e", "#a87a2c", "#6e4a22", "#b58f45", "#7c6a34"), "#22503f")
JEWEL = (("#7a1f22", "#1f3f86", "#a8792a", "#2a6a52", "#5b2f66", "#b6a06a"), "#7a1f22")
SEA = (("#2b5f86", "#3a8a8c", "#9fb7a8", "#234a78", "#6aa39a"), "#a8792a")


def leadlight(m, x0, z0, x1, z1, frame, colours=AMBER, y=0., size=.2, glow=1.):
    """Coloured panes in lead: a border of one colour round lozenges of others, the first of them in the middle, lit from behind after dark like any window. 2 triangles a pane. frame is the whole
    window, whose panes light up together. Instead of the field a picture may be given: a dictionary of paints, and its rows of letters in place of the border."""
    field, edge = colours
    nx, nz = (len(edge[0]), len(edge)) if isinstance(field, dict) else (max(1, round((x1 - x0) / size)), max(1, round((z1 - z0) / size / 1.35)))
    xs, zs, lead = np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1), .007
    u0, v0, u1, v1 = cell(m, "shade")
    v0 = v0 + (v1 - v0) * .42                                        # the cloth of the roller blind, without the room under it
    q, uv, tone, n = [], [], [], []
    for i in range(nx):
        for j in range(nz):
            a, b, c, d = xs[i] + lead, zs[j] + lead, xs[i + 1] - lead, zs[j + 1] - lead
            q.append([(a, y, b), (c, y, b), (c, y, d), (a, y, d)])
            at = np.array([(x0, z0), (x1, z1)])
            share = [((x - at[0, 0]) / (at[1, 0] - at[0, 0]), (z - at[0, 1]) / (at[1, 1] - at[0, 1])) for x, z in ((a, b), (c, b), (c, d), (a, d))]
            uv += [(u0 + (u1 - u0) * (.1 + .8 * s), v0 + (v1 - v0) * (.08 + .8 * t)) for s, t in share]
            tone.append(light(_pane(m, field, edge, i, j, nx, nz)) * m.rnd(.8, 1.25) * glow)
            n.append(unit(np.array([m.dice.normal(0, .035), -1, m.dice.normal(0, .035)])))
    m.quads("atlas_rooms", q, uv, np.repeat(np.array(n)[:, None], 4, 1), tint=np.repeat(np.array(tone), 4, 0), fade=lot(m, frame))
    m.quads("iron", [[(x0 - .03, y + .006, z0 - .03), (x1 + .03, y + .006, z0 - .03), (x1 + .03, y + .006, z1 + .03), (x0 - .03, y + .006, z1 + .03)]], tint="#22211f")


def _pane(m, field, edge, i, j, nx, nz):
    if isinstance(field, dict):
        return field[edge[nz - 1 - j][i]]
    if nx > 2 and (i in (0, nx - 1) or j in (0, nz - 1)):
        return edge
    ring = abs(i - (nx - 1) / 2) + abs((j - .5 * (nx % 2 == 0)) % nx - nx / 2)                # lozenges one over the other, as a glazier lays them out
    return m.pick(field) if m.chance(.07) else field[int(ring) % len(field)]                  # here and there a pane has been replaced


class Stained(Arched):
    """An arched window whose glass is coloured: as for Arched, and colours says which."""

    def __init__(self, *size, colours=AMBER, pane=.2, glow=1., **rest):
        super().__init__(*size, **rest)
        self.colours, self.pane, self.glow = colours, pane, glow

    def glass(self, m, x0, z0, x1, z1, y):
        leadlight(m, x0, z0, x1, z1, (-self.w / 2, 0, self.w / 2, self.h), self.colours, y, self.pane, self.glow)


def folded(w, rise, by=0.):
    """A head like folded paper: two short steep sides and two long flat ones up to a point. From the right to the left."""
    a = w / 2 + by
    return np.array([(a, 0), (a * .62, rise * .62 + by * .8), (0, rise + by), (-a * .62, rise * .62 + by * .8), (-a, 0)])


class Folded(Stained):
    """A window, a way through (kind="open") or louvres (kind="slats") under a folded head."""

    def __init__(self, w=1., h=2.4, rise=None, pitch=.12, **rest):
        super().__init__(w, h, rise=w * .42 if rise is None else rise, pitch=pitch, **rest)
        self.steps = 4

    def line(self, grow=0.):
        return folded(self.w, self.rise, grow) + (0, self.spring)

    def draw(self, m):
        if self.kind != "slats":
            return super().draw(m)
        half, y = self.w / 2, self.deep
        spandrels(m, self, back=False)
        follow(m, self, [(0, y), (0, 0)], self.tint, self.stuff)
        m.quads("dark", [[(-half, y, 0), (half, y, 0), (half, y, self.h), (-half, y, self.h)]], tint="charcoal")
        slats(m, -half, half, .05, self.h - .02, self.shade, self.pitch, y - .075, .05, stuff="paint")
        for x, w in ((-half + .03, .06), (0, .05), (half - .03, .06))[::1 if self.w > .6 else 2]:
            box(m, "gloss", (x - w / 2, y - min(.108, y * .86), 0), (x + w / 2, y, self.h), bevel=0, hide="bft", tint=self.shade)
        box(m, "stucco", (-half - .07, -.07, -.09), (half + .07, y, 0), bevel=0, hide="f", tint=self.tint)


def arcade(m, a, b, z, things, high, tint, stuff="stucco", thick=.42, low=-1., foot="#b9ae8c", dirt=.6):
    """A wall one walks through, drawn from both sides, from a to b with its floor at z: things are (along, opening), each with its own corners and sides."""
    long = float(np.hypot(b[0] - a[0], b[1] - a[1]))
    with m.along(a, b, z):
        holes, grime = [u.hole(x, 0) for x, u in things], [h for x, u in things for h in wear.arch(x, 0, u.w, u.h, u.h - u.spring)]
        outline = [(0, 0), (long, 0), (long, high), (0, high)]
        panel(m, stuff, outline, holes, tint=tint)
        remember(m, stuff, np.array([(0, 0), (long, high)], float))
        for x, u in things:
            with m.at(x):
                u.draw(m)
        panel(m, stuff, outline, holes, thick, flip=True, tint=tint)
        wear.band(m, "splash", 0, long, 0, .7, dirt, holes=grime), wear.band(m, "streaks", 0, long, high, 1.1, dirt * .8, holes=grime)
        panel(m, stuff, [(0, low), (long, low), (long, 0), (0, 0)], tint=foot)


# figures -----------------------------------------------------------------------------------------------------------

STANDS = np.array([(0, .2, .165, 0), (.03, .195, .16, 0), (.3, .15, .125, .0), (.52, .138, .115, .0), (.64, .155, .125, -.005), (.72, .165, .122, -.004), (.785, .158, .105, 0), (.83, .112, .09, .004),
                   (.865, .08, .084, .004), (.91, .078, .09, .002), (.95, .07, .08, .006), (.975, .056, .064, .008), (.993, .03, .034, .01), (1, .002, .002, .01)])          # height, half width, half depth, how far back
KNEELS = np.array([(0, .17, .3, .1), (.05, .165, .29, .1), (.16, .15, .22, .06), (.27, .135, .135, -.01), (.38, .14, .115, -.02), (.48, .15, .11, -.02), (.54, .105, .09, -.02), (.57, .078, .082, -.022),
                   (.615, .078, .088, -.026), (.66, .066, .074, -.022), (.69, .038, .045, -.02), (.705, .002, .002, -.018)])


def robed(m, high=1.5, shape=STANDS, robe="white", mantle=None, skin=None, stuff="smooth", seg=30):
    """A figure in a long robe with a cloth over her head, hands together, facing -y. mantle is another paint for the cloth, open down the front. 750 triangles."""
    rows = np.stack([np.interp(np.linspace(0, 1, 20) ** .9 * shape[-1, 0], shape[:, 0], shape[:, k]) for k in range(4)], -1)
    a = np.linspace(np.pi / 2, 2.5 * np.pi, seg + 1)[None]                    # the seam is at her back
    z, wide, deep, back = (rows[:, k:k + 1] for k in range(4))
    neck = shape[-1, 0] * .84
    fold = np.clip((neck - z) / neck, 0, 1) ** .7
    wave = 1 + fold * (.085 * np.cos(a * 9 + 3 * z) + .035 * np.cos(a * 5 - 4 * z))
    p = np.stack([wide * np.cos(a) * wave, deep * np.sin(a) * wave + back, np.repeat(z, seg + 1, 1)], -1) * high
    off = np.abs(np.angle(np.exp(1j * (a + np.pi / 2))))
    front = (off < .5 + .25 * (1 - z / shape[-1, 0])) & (z < neck)
    tone = np.where(front[..., None], light(robe), light(mantle or robe)).reshape(-1, 3)
    n = net_normals(p)
    n[:, 0] = n[:, -1] = unit(n[:, 0] + n[:, -1])
    m.grid(stuff, p, n, tint=tone)
    face, chest = neck * 1.065, neck * .8
    at = float(np.interp(face, shape[:, 0], shape[:, 3] - shape[:, 2])), float(np.interp(chest, shape[:, 0], shape[:, 3] - shape[:, 2]))
    with m.at(0, (at[0] + .018) * high, face * high, size=high):
        lathe(m, stuff, [(0, -.06), (.03, -.05), (.046, -.015), (.046, .02), (.03, .048), (0, .055)], seg=10, limit=90, tint=skin or robe)
    for s in (-1, 1):
        with m.at(s * .014 * high, (at[1] - .012) * high, chest * high, tip=24, lean=-s * 6, size=high):
            lathe(m, stuff, [(.016, -.05), (.02, 0), (.014, .05), (0, .078)], seg=8, limit=90, tint=skin or robe)
    for s in (-1, 1):                                                 # the sleeves that hang from her wrists
        beam(m, stuff, (s * .13 * high, -.03 * high, (chest - .005) * high), (s * .02 * high, (at[1] - .01) * high, (chest - .03) * high), .07 * high, .1 * high, bevel=.02 * high, taper=.6, tint=mantle or robe)


def cross(m, high=1.4, thick=.05, arms=.6, at=.68, stuff="steel", tint="silver", flare=0.):
    """A plain cross standing on 0, its arms along x. flare widens its ends, as stone ones have them."""
    r = thick / 2
    box(m, stuff, (-r, -r, 0), (r, r, high), bevel=thick * .16, tint=tint)
    box(m, stuff, (-high * arms / 2, -r * .9, high * at - r), (high * arms / 2, r * .9, high * at + r), bevel=thick * .16, tint=tint)
    if flare:
        for x, z, w, h in ((0, high, 1, .6), (high * arms / 2, high * at, .6, 1), (-high * arms / 2, high * at, .6, 1)):
            box(m, stuff, (x - w * flare, -r * 1.25, z - h * flare), (x + w * flare, r * 1.25, z + h * flare), bevel=thick * .2, tint=tint)


WAX = ("#a32b28", "#a32b28", "#2f4f9c", "#d9d2bd", "#2d7a4c", "#d2a32e")


def votives(m, x0, x1, y, z, step=.085, lit=.55, high=.1, big=False):
    """Candles in coloured glasses along a shelf, some of them burning. 30 triangles each."""
    for k, x in enumerate(np.arange(x0, x1, step)):
        r, h = step * .36, high * (m.rnd(1.5, 2.1) if big else m.rnd(.85, 1.1))
        on = m.chance(lit)
        lathe(m, "plastic", [(0, 0), (r * .8, 0), (r, h), (r * .8, h), (r * .7, h * .75), (0, h * .75)], x=float(x), y=y + m.rnd(-.01, .01), z=z, seg=6, tint=WAX[(k * 5 + int(m.rnd(0, 3))) % len(WAX)])
        if on:
            lathe(m, "led", [(0, 0), (.008, .008), (0, .034)], x=float(x), y=y, z=z + h * .78, seg=4, tint="#ffd68a")


@contextmanager
def weathering(m, low, eave, stuff="bare", dry=(1.02, .84, .63), wet=(.8, .84, .66)):
    """What years did to all boards drawn inside: brown where the eaves keep the rain off, silver where it beats on them, green near the ground, and no border between."""
    first = len(m.piles[stuff].p) if stuff in m.piles else 0
    yield
    for p, c in zip(m.piles[stuff].p[first:], m.piles[stuff].c[first:]):
        x, y, z = p.T
        drift = .55 * np.sin(x * .9 + y * .8 + 1.3) + .4 * np.sin(x * 2.3 - y * 1.9 + z * 1.1) + .25 * np.sin(x * 5.1 + y * 4.3)
        brown, green = (np.clip(v, 0, 1)[:, None] for v in ((z - eave + 2.3) / 2.1 + .55 * drift, (low + 1.15 - z) / 1. + .5 * drift))
        c[:, :3] *= (1 + (np.array(dry) - 1) * brown) * (1 + (np.array(wet) - 1) * green * (1 - brown))


def mended(m, long, low, top, holes, count, tints=("#a98563", "#b79873", "#e6decf", "#8a7660", "#96a3a0", "#8d8375"), stuff="bare"):
    """Boards put in later, from other ships: paler, browner, one that still has its blue. They lie on the courses of walls.siding at .115, their lower edge a
    hair below the old ones', or the two would flicker."""
    taken = list(holes)
    for _ in range(count):
        k, w = int(m.rnd(1, (top - low) / .115 - 1)), m.rnd(.9, 3.2)
        x, z = m.rnd(.1, long - w - .1), low + k * .115
        if any(x < h[2] + .25 and x + w > h[0] - .25 and z < h[3] + .25 and z + .12 > h[1] - .25 for h in taken):
            continue
        taken.append((x - .2, z + .24, x + w + .2, z - .12))
        a, b = z - .004, z + .109
        ends = [[(v, 0, a), (v, -.043, a), (v, -.019, b), (v, 0, b)][::s] for v, s in ((x, 1), (x + w, -1))]
        m.quads(stuff, [[(x, -.043, a), (x + w, -.043, a), (x + w, -.019, b), (x, -.019, b)], [(x, 0, a), (x + w, 0, a), (x + w, -.043, a), (x, -.043, a)], *ends], tint=m.pick(tints), vary=.05)
