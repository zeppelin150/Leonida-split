"""What the pupils of the Instituto have left in its court: a tune painted along the outside of its walls, a bar a year, and the scenery of last winter's play,
leaning on the wall until somebody needs the canvas. Drawn in the frame of the wall it is on.
"""
import numpy as np

from parts.walls import slab
from shop import letters as writing
from shop.letters import shapes
from shop.mesh import unit
from shop.solids import beam, plate

INK, GAP = "#2c4a60", .135                                           # the lines' paint, and how far they are apart
PAINTS = "#a83d2e", "#2f7396", "#3f7f49", "#d79b27", "#7c3f66"
# how high each note stands over the lowest line, in half gaps; two together are tied by a beam
TUNE = (2,), (4, 5), (6,), (4,), (7, 6), (5,), (3,), (2, 3), (4,), (1,), (3, 5), (7,), (8, 7), (6,), (4, 2), (3,)
CLEF = (.1, 1.3), (-.3, 1.25), (-.38, 1.7), (.02, 2.02), (.5, 1.82), (.68, 1.2), (.36, .58), (-.3, .42), (-.95, .82), (-1.1, 1.6), (-.72, 2.5), (-.1, 3.3), (.3, 4.2), (.34, 5.), (.1, 5.35), (-.14, 4.9), (-.12, 4.), (.12, 2.2), (.3, .3), (.26, -.75), (-.06, -1.16), (-.45, -1.), (-.44, -.66)


def sway(u):
    """The height of the lowest line: nobody had a ruler."""
    return 1.18 + .09 * np.sin(u * .62) + .03 * np.sin(u * 1.9 + 1)


def stroke(line, wide):
    """A brush's way along flat points, so wide at each of them, as one outline."""
    line = np.asarray(line, float)
    way = unit(np.gradient(line, axis=0))
    side = np.stack([-way[:, 1], way[:, 0]], -1) * np.broadcast_to(wide, len(line))[:, None] / 2
    return np.concatenate([line + side, (line - side)[::-1]])


def tune(m, a, b, clef=False):
    """Five lines of music along a wall from a to b and notes in everybody's favourite colour. 45 triangles a metre."""
    u = np.linspace(a, b, max(2, round((b - a) / .75) + 1))
    lines = [(INK, [[stroke(np.stack([u, sway(u) + k * GAP], -1), .024)]]) for k in range(5)]
    at, k = a + (1.25 if clef else .3), m.dice.integers(len(TUNE))
    notes = []
    if clef:
        fat = .034 + .04 * np.sin(np.linspace(0, np.pi, len(CLEF))) ** 2
        notes.append((PAINTS[0], [[stroke(np.array(CLEF) * GAP * 1.1 + (a + .5, sway(a + .5) - .04), fat)]]))
    while at < b - .55:
        notes += group(at, TUNE[k % len(TUNE)], PAINTS[(k * 2 + k // 3) % len(PAINTS)])
        at, k = at + .42 + .36 * len(TUNE[k % len(TUNE)]), k + 1
    writing.flat(m, "wallpaint", lines, -.005, fade=.9), writing.flat(m, "wallpaint", notes, -.0058, fade=.96)


def group(u, steps, paint):
    """One note with its stem, or two and the beam over them."""
    a, out = np.linspace(0, 2 * np.pi, 10)[:-1], []
    spots = [(u + .36 * k, float(sway(u + .36 * k)) + step * GAP / 2) for k, step in enumerate(steps)]
    top = max(z for _, z in spots) + .42
    for x, z in spots:
        egg = np.stack([x + .088 * np.cos(a) - .018 * np.sin(a), z + .058 * np.sin(a) + .026 * np.cos(a)], -1)
        out += [(paint, [[egg]]), (paint, [[np.array([(x + .062, z), (x + .084, z), (x + .084, top), (x + .062, top)])]])]
    if len(spots) > 1:
        out.append((paint, [[np.array([(u + .062, top - .07), (u + .444, top - .07), (u + .444, top), (u + .062, top)])]]))
    return out


# scenery -------------------------------------------------------------------------------------------------------------------

NIGHT = ("#274a6b/! 0 0 100 0 100 100 0 100; #3b6a8c/! 0 30 100 30 100 52 0 46; #f2dd98/o 68 74 10 16; #274a6b/o 73 77 8.4 16; #f2dd98/* 22 84 5 3 1.2 -.1; #f2dd98/* 42 68 5 2.2 .9 -.1; #f2dd98/* 30 56 5 2.4 1 -.1; #f2dd98/* 90 90 5 2.6 1 -.1;"
         "#1d3245 0 30 0 30 0 46 16 42 30 50 44 40 58 36 72 32 72 30; #2f7c97/! 0 0 100 0 100 31 0 31; #9fc9cf/! 50 24 84 24 80 26.4 54 26.4; #9fc9cf/! 56 17 76 17 73 19 59 19; #9fc9cf/! 60 10 72 10 70 11.8 62 11.8; #8f5a36/! 0 0 100 0 100 3 0 3")


def leaning(m, x, out, w, h, tip, outline, paints, turn=0.):
    """A piece of scenery on a frame of laths, its foot so far out from the wall: outline is how it was sawn, 1 by 1 with its foot's middle at 0."""
    line = np.asarray(outline, float) * (w, h)
    with m.at(x, -out, .004, tip=-tip, turn=turn):
        plate(m, "ply", line, .03, y=0, tint="#c8a67c")
        writing.flat(m, "canvas", [(paint, [[q * (w, h) for q in letter] for letter in some]) for paint, some in paints], -.002)


def scenery(m, x):
    """A night by the sea, the sea that goes in front of it, and a palm with its stand, all in need of a little paint."""
    full = slab(1, 1) - (.5, 0)
    leaning(m, x, .5, 2.3, 2.2, 11, full, shapes(NIGHT))
    curl = np.array([(0, .5), (.3, .54), (.58, .68), (.76, .86), (.94, .96), (1.1, .88), (1.1, .74), (1.0, .7), (.93, .78), (.86, .68), (.88, .56)])
    crest = np.concatenate([(curl * (.26, 1) + (k * .25 - .5, 0)) for k in range(4)] + [[(.5, .5)]])
    sea = np.concatenate([[(.5, 0), (-.5, 0)], crest])
    leaning(m, x - .55, .72, 2., .74, 14, sea[::-1], [("#f0f3ea", [[sea[::-1]]]), ("#3f93ab", [[np.concatenate([[(.5, 0), (-.5, 0)], np.minimum(crest * (1, .86), (.5, 9))])[::-1]]])], 4)
    palm(m, x + 1.28, .62)


def palm(m, x, out):
    """A palm sawn out of ply: a bent trunk in rings, seven leaves, and a foot with a brace behind it."""
    t = np.linspace(0, 1, 7)
    trunk = np.stack([.16 * np.sin(t * 1.5), 1.72 * t], -1)
    top = trunk[-1]
    with m.at(x, -out, .004, tip=-9, turn=-6):
        plate(m, "ply", stroke(trunk, .17 - .07 * t), .03, tint="#a5713f")
        for k, (a, long) in enumerate(((205, .62), (168, .74), (128, .6), (92, .52), (52, .62), (14, .74), (-24, .6))):
            way, drop = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]), np.linspace(0, 1, 6)
            rib = top + way * long * drop[:, None] - np.array([0, .26]) * (drop ** 2)[:, None]
            plate(m, "ply", stroke(rib, .05 + .17 * np.sin(np.clip(drop * 1.05, 0, 1) * np.pi)), .012, y=-.004 - .0035 * k, tint=("#6db36a", "#4f9a55")[k % 2])
        beam(m, "ply", (.1, .04, 1.1), (.05, .5, .02), .04, .02, bevel=0)
