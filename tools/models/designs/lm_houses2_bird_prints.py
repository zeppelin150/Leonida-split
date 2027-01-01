"""The birdman's prints: six birds cut in wood and coloured by hand, hung out behind his house to dry, and the thin boards he draws round, on nails by the bench.

Two of the drawings are shared (the parrot and the pelican); the other four are his own. They are written like those in pictures/signs.py: points from 0 to
100 in a square, on smooth lines or, with !, straight ones."""
import math

from parts import fittings, signs
from shop import letters
from shop.outline import oblong
from shop.solids import beam, rod, tube

OWN = {
    "heron": "sage 4 4 20 9 48 11 76 9 96 4 76 1 24 1; umber/! 50 36 53 36 50 7 47.5 7; umber/! 60 36 63 36 65 7 62.5 7; "
             "slate 38 46 42 58 54 62 68 54 88 30 88 30 74 32 60 32 46 36; #5f7387 50 56 62 57 76 46 92 24 92 24 74 32 58 40; "
             "slate 36 48 29 58 29 67 36 75 38 83 34 88 34 88 42 93 47 86 45 76 37 66 37 59 46 50; white 29 88 35 94 43 92 42 86 35 85; "
             "black 36 93 46 94 58 86 64 78 64 78 52 86 42 88; mustard/! 31 90.5 2 86 31 86; white/! 36 72 38 76 42 72 36 62 33 60; black/o 34.5 90 1.3 6",
    "spoonbill": "aqua 2 7 30 10 66 10 98 6 98 6 70 2 28 2; oxblood/! 45 38 48 38 47 7 44.5 7; oxblood/! 56 38 59 38 61 7 58.5 7; "
                 "pink 30 46 36 58 50 62 66 54 86 36 86 36 68 34 48 32 34 36; red 46 53 58 54 72 46 84 35 84 35 64 40 50 44; "
                 "white 30 46 24 56 27 68 22 78 24 87 32 91 39 86 38 78 35 68 33 58 42 52; "
                 "grey 23 86 15 74 9 64 2 58 2 50 10 47 17 53 16 61 22 70 30 79; #6f7468/! 6 53 8 54 24 78 21 78; black/o 28.5 85 1.5 6",
    "frigate": "sky 6 46 24 40 50 38 76 40 94 46 94 46 76 32 50 29 24 32; black/x 50 46 40 58 30 76 20 84 2 66 2 66 16 69 26 62 36 46 46 36; "
               "black 44 64 48 74 52 74 56 64 55 40 62 12 62 12 50 32 38 12 38 12 45 40; red 44 64 46 74 54 74 56 64 50 57; black/o 50 77 5.4 10; "
               "silver/! 47.5 80 52.5 80 51.5 95 54 99 49 97; white/o 48 79 1 6; white/o 52 79 1 6",
    "bunting": "brown 2 18 34 25 70 27 98 34 98 30 70 22 34 19 2 13; sage 74 27 84 15 98 14 98 14 90 25; green 20 22 10 34 2 36 2 36 6 26; umber/! 42 34 44.5 34 43 23 40.5 23; umber/! 52 34 54.5 34 54 24 51.5 24; "
               "umber/! 68 44 76 40 99 12 92 10; red 26 46 28 60 40 66 56 62 68 48 62 36 48 30 34 34; lime 44 68 54 70 66 60 78 42 68 42 54 50; "
               "umber 48 58 60 58 76 44 92 24 92 24 72 36 54 46; royal 20 64 22 78 34 85 48 80 54 68 46 60 32 56; grey/! 21.5 74 8 68 21 65; red/o 33 74 4 9; black/o 33 74 2.5 8",
}
SHEETS = ("heron", "parrot", "spoonbill", "frigate", "pelican", "bunting")
SHARED = {"parrot": .36, "pelican": .38}
PAPER = ("#efe8d6", "#f2ede0", "#e9dfc6")


def drawing(name):
    return letters.shapes(OWN[name]) if name in OWN else signs.drawing(name)


def prints(m, a, b, sag=.1, w=.5, h=.66):
    """Sheets pegged up to dry between a and b with their faces to the lane, for that is where his customers come from. 250 triangles each."""
    way = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    line = fittings.hang(a, b, sag, 4 * len(SHEETS))
    tube(m, "plastic", line, .0035, 4, end="none", tint="white")
    for k, name in enumerate(SHEETS):
        with m.at(*line[4 * k + 2], turn=way + m.rnd(-9, 9), tip=m.rnd(-7, 7), lean=m.rnd(-2, 2)):
            m.quads("canvas", [[(-w / 2, 0, -h), (w / 2, 0, -h), (w / 2, 0, 0), (-w / 2, 0, 0)]], tint=m.pick(PAPER))
            size = SHARED.get(name, .42)
            sheet = [("#8c7c5e", letters.moved([[oblong(w - .07, h - .11)]], 0, -h / 2)), ("#f0ead9", letters.moved([[oblong(w - .08, h - .12)]], 0, -h / 2))]
            letters.flat(m, "gloss", sheet + [(paint, letters.moved(q, 0, -h / 2 - size / 2, size=size)) for paint, q in drawing(name)], -.004)
            for x in (.03 - w / 2, w / 2 - .03):
                beam(m, "plastic", (x, 0, -.045), (x, 0, .03), .011, .02, up=(0, 1, 0), bevel=0, tint=m.pick(("sand", "sky", "red", "white")))


def patterns(m, x, z, names=("heron", "frigate", "spoonbill"), size=.56, step=.6):
    """In a wall's own frame, from x on: the birds he draws round, sawn out of thin board, each on a nail through its back. 90 triangles each."""
    for k, name in enumerate(names):
        at, up = x + k * step, z + (.1, 0, .14)[k % 3]
        loops = [q for paint, word in drawing(name) if paint not in ("sage", "aqua", "sky") for q in letters.moved(word, 0, -size / 2, size=size)[0]]
        with m.at(at, 0, up, lean=m.rnd(-4, 4)):
            letters.flat(m, "ply", [(m.pick(("#d9c19a", "#c9ae86", "#e2cfae")), [[q] for q in loops])], -.03)
            rod(m, "iron", (0, -.045, size * .02), (0, 0, size * .03), .004, 5, tint="charcoal")
