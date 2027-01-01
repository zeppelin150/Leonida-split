"""Coloured plaster for the front of The Stranded: a soldier, a lady and a desert island in round frames, and two painted masks, one that laughs and one that weeps.
All of them are flat drawings laid over a swelling ground, so that the paint keeps its sharp edges and the light still finds a nose and a cheek."""
import numpy as np

from shop import letters as writing
from shop.letters import circle, moved, shapes
from shop.mesh import unit
from shop.solids import lathe

WHITE, GOLD = "#f1eee5", "#dba92a"


def dome(x, z, at, size, high):
    """Half an egg lying on a field."""
    return high * np.sqrt(np.clip(1 - ((x - at[0]) / size[0]) ** 2 - ((z - at[1]) / size[1]) ** 2, 0, 1))


def bump(x, z, at, size, high):
    """A soft swelling, or a hollow where high is below 0."""
    return high * np.exp(-((x - at[0]) / size[0]) ** 2 - ((z - at[1]) / size[1]) ** 2)


def soldier(x, z):
    """How far he stands out: a helmet with a plume, a cheek, a nose, a cloak."""
    head = dome(x, z, (.02, .1), (.56, .66), .3) + bump(x, z, (-.4, .04), (.12, .16), .05) + bump(x, z, (.1, .36), (.34, .16), .05)
    return np.maximum.reduce([head, dome(x, z, (.3, .42), (.5, .52), .24), dome(x, z, (0, -1.02), (1.2, .74), .26)])


def lady(x, z):
    """Her hair is up, and a nose and a cheek of the same make."""
    head = dome(x, z, (0, .16), (.5, .62), .3) + bump(x, z, (-.4, .06), (.1, .14), .05)
    return np.maximum.reduce([head, dome(x, z, (.58, .32), (.24, .24), .2), dome(x, z, (.05, -.3), (.3, .6), .14), dome(x, z, (0, -1.1), (1.2, .74), .24)])


SOLDIER = ("#b3342c 33 81 45 93 65 92 81 78 86 55 80 45 76 60 69 76 55 85 42 83; #c98d6a 67 47 67 27 45 20 44 35; #a8452f/a 97 33 81 35 65 29 57 24 40 22 22 29 5 28;"
           "#d9a27c 55 66 55 66 35 66 32 60 33 57 25 49 25 49 32 46.5 30 44 33 42 31 40 33 32 47.5 30 61 40 62.5 55; #4b2d1f 60 54 62 40 51 27 35 21 29 29 32 38 40 40 45 45 53 49;"
           "#4b2d1f 33 45.5 29 42 36 41 43 38 40 44; #c9962f 26 63 26 63 32 65 35 75 47.5 84 62.5 81 72 70 73 55 79 42 79 42 68 44 62 56 55 62 40 62.5;"
           "#8f6420 26 63 26 63 40 65 56 64.5 64 58 69 46 68 44 62 56 55 62 40 62.5; #b9852a 52 63 61 60 58 44 50 40 47 50; #2a1c17 35 58 40.5 59 38 55.6; #3a241a 33 62 42 62.6 42 61 34 60.4; #dba92a/o 27 25 5 9")
LADY = ("#7a3620/o 79 66 11 14; #7a3620 35 75 45 86 62 85 74 73 75 55 68 42 60 45 56 60 45 68 35 67; #dcaa88 65 50 64 30 76 22 56 9 34 20 47 30 48 40; #2f7f86/a 95 27 80 27 65 17 47 13 31 18 20 24 4 29;"
        "#e6b795 55 71 55 71 36 72 33 63 33 59 26.5 51.5 26.5 51.5 32.5 49 31 46.5 33.5 44.5 32 42.5 35 35.5 47 35 58 45 60 60; #8a4226 35 73 50 79 64 68 64 46 58 47 55 61 44 69;"
        "#dba92a 34 71 34.6 74 53 81 71 71 76 57 73 56 68 68 52 77; #b3342c 31 47 36.5 46.2 32.6 43.2; #2a1c17 36 59 41.5 60 39 56.8; #5a2c1c 34 64 42 65 42 66.4 35 66; #dba92a/o 57 43 2 7;"
        "#f4efe2/o 45 24.5 2.2 7; #f4efe2/o 51 22.5 2.2 7; #f4efe2/o 57 22 2.2 7; #f4efe2/o 63 23 2.2 7")
ISLE = ("#d8ecf2/o 50 50 50 30; #f3c94f/o 70 70 9 14; #2f86ad/a 99 40 75 42 50 40 25 42 1 40; #e8f3f2/! 12 30 40 30 44 32 16 32; #e8f3f2/! 54 22 84 22 88 24 58 24; #e5c47c 18 34 32 41 48 45 64 43 78 35 64 30 34 29;"
        "#7b4c2b 45 41 51 42 51 56 56 70 52.5 71.5 47 58; #2c7a45 54 72 42 82 28 80 18 66 30 72 43 73; #2c7a45 54 72 64 82 78 78 86 64 75 71 64 72; #3a9152 54 72 46 90 32 92 42 84; #3a9152 54 72 60 90 74 92 66 84;"
        "#2c7a45 54 72 40 70 32 54 42 62; #2c7a45 54 72 68 68 74 52 65 61; #6b3f24/o 53 70 3 8")


def drawn(orders):
    """Drawings for a round field, as shop.letters.shapes reads them, in units of its radius. a: a line from the right rim to the left one, closed along the foot of the rim."""
    out = []
    for order in orders.split(";"):
        for paint, letters in shapes(order.replace("/a", "")):
            q = (letters[0][0] - (0, .5)) * 2
            if "/a" in order:
                q = np.array(order.split()[1:], float).reshape(-1, 2) / 50 - 1
                a, b = np.arctan2(q[-1][1], q[-1][0]) + 2 * np.pi, np.arctan2(q[0][1], q[0][0]) + 2 * np.pi
                q = np.concatenate([q, [(np.cos(t), np.sin(t)) for t in np.linspace(a, b, 14)]])
            out.append((paint, [[q]]))
    return out


def medal(m, x, z, r, orders, height=None, y=0., field="#b7d3de", ring=.15):
    """A round picture in coloured plaster inside a white ring with a gilt edge. height tells how far its parts stand out. 700 to 900 triangles."""
    s = r * (1 - ring)
    high = lambda q: q[:, 0] * 0 if height is None else s * height(q[:, 0] / s, q[:, 1] / s)
    put = lambda q: np.stack([q[:, 0], -.012 - high(q), q[:, 1]], -1)
    step = np.array([(.006, 0), (0, .006)])
    way = lambda q: unit(np.cross(*(put(q + d) - put(q - d) for d in step)))
    nets = [] if height is None else [line for v in np.linspace(-.8, .8, 9) * s for line in ([(v, -1), (v, 1)], [(-1, v), (1, v)])]
    with m.at(x, y, z):
        with m.at(tip=90):
            lathe(m, "smooth", [(r, 0), (r, .05), (r * (1 - ring * .4), .085), (r * (1 - ring * .87), .05), (s, .01)], seg=28, tint=WHITE)
            lathe(m, "gloss", [(r * (1 - ring * .58), .08), (r * (1 - ring * .72), .073), (r * (1 - ring * .8), .058)], seg=28, tint=GOLD)
        writing.flat(m, "smooth", [(field, [[circle(s, 28)]])] + [(p, moved(q, size=s)) for p, q in drawn(orders)], cuts=nets, over=lambda q: (put(q), way(q)))


# masks --------------------------------------------------------------------------------------------------------------

LAUGH = ("gold 50 0 30 4 24 14 8 14 10 30 0 42 8 54 0 70 14 78 14 92 32 92 40 100 50 94 60 100 68 92 86 92 86 78 100 70 92 54 100 42 90 30 92 14 76 14 70 4;"
         "cream 50 8 28 16 17 40 19 66 34 86 50 89 66 86 81 66 83 40 72 16; coral/o 27 45 7 12; coral/o 73 45 7 12;"
         "black/x 24 58 24 58 33 69 45 59 45 59 34 63; brown/x 20 73 20 73 32 83 46 74 46 74 32 78; tan 45 62 45 62 41 44 50 40 59 44 55 62 55 62 50 66;"
         "oxblood 26 38 26 38 50 31 74 38 74 38 67 19 50 13 33 19; white 30 36.4 30 36.4 50 30.4 70 36.4 70 36.4 66 29 50 24 34 29")
WEEP = ("sky 50 0 30 4 24 14 8 14 10 30 0 42 8 54 0 70 14 78 14 92 32 92 40 100 50 94 60 100 68 92 86 92 86 78 100 70 92 54 100 42 90 30 92 14 76 14 70 4;"
        "cream 50 6 30 16 18 40 19 66 34 86 50 89 66 86 81 66 82 40 70 16; black/x 23 57 23 57 33 64 45 63 45 63 35 55; brown/x 20 68 20 68 34 76 44 84 46 80 36 72;"
        "tan 45 62 45 62 42 46 50 42 58 46 55 62 55 62 50 66; oxblood 30 16 30 16 36 31 50 37 64 31 70 16 70 16 60 21 50 23 40 21; royal/o 31 46 3.4 8; royal/o 69 46 3.4 8; royal/o 30 38 2.6 8")


def mask(m, x, z, w=.5, h=.54, weeps=False, y=0.):
    """A face out of a play. 400 triangles."""
    paint = [(p, [[(q - (0, .5)) * (w, h) for q in word] for word in letters]) for p, letters in shapes(WEEP if weeps else LAUGH)]
    high = lambda a, b: .2 * np.sqrt(np.clip(1.02 - (2 * a / w) ** 2 - (2 * b / h) ** 2, 0, 1)) ** .8 * w + bump(a / w, b / h, (0, .02), (.05, .16), .07 * w)
    put = lambda q: np.stack([q[:, 0], -.01 - high(q[:, 0], q[:, 1]), q[:, 1]], -1)
    step = np.array([(.006, 0), (0, .006)])
    way = lambda q: unit(np.cross(*(put(q + d) - put(q - d) for d in step)))
    nets = [[(v * w, -1), (v * w, 1)] for v in (-.34, -.18, -.06, 0, .06, .18, .34)] + [[(-1, v * h), (1, v * h)] for v in (-.36, -.18, 0, .18, .36)]
    with m.at(x, y, z):
        writing.flat(m, "gloss", paint, cuts=nets, over=lambda q: (put(q), way(q)))
