"""Chairs and a table for the clapboard houses. The light forms of the shared chairs lie on themselves and flicker; these don't, and take any paint."""
import math

from shop.solids import beam, box

from .houses_shell import FLOOR


def _leg(m, a, b, tint, thick=.034, end="none"):
    beam(m, "gloss", a, b, thick, thick, up=(0, 1, 0), bevel=0, end=end, tint=tint, vary=.04)


def kitchen_chair(m, x, y, turn=0., tint="white", z=FLOOR):
    """A wooden chair with three slats in its back, its front to +y: 130 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, "gloss", (-.205, -.19, .43), (.205, .215, .458), bevel=0, tint=tint)
        for s in (-.175, .175):
            _leg(m, (s, .18, 0), (s, .18, .43), tint), _leg(m, (s, -.2, 0), (s, -.17, .44), tint), _leg(m, (s, -.17, .44), (s * .97, -.25, .97), tint, end="flat")
            _leg(m, (s, -.19, .17), (s, .18, .17), tint, .02)
        for z, high in ((.6, .06), (.74, .06), (.89, .11)):
            back = -.17 - .08 * (z - .44) / .53
            beam(m, "gloss", (-.165, back, z), (.165, back, z), .014, high, up=(0, -.15, 1), bevel=0, end="none", tint=tint, vary=.04)
        beam(m, "gloss", (-.17, .18, .24), (.17, .18, .24), .02, .02, bevel=0, end="none", tint=tint)


def folded_chairs(m, x, tints, z=0.):
    """Folding chairs put away against a wall, one on the other, in the wall's own frame: 64 triangles each."""
    for k, tint in enumerate(tints):
        with m.at(x + m.rnd(-.04, .04), -.28 - .06 * k, z, turn=180 + m.rnd(-2, 2), tip=14):
            for s in (-.2, .2):
                beam(m, "steel", (s, 0, 0), (s, 0, .93), .024, .024, up=(0, 1, 0), bevel=0, end="none", tint=tint)
                beam(m, "steel", (s * .86, .026, .02), (s * .86, .026, .62), .02, .02, up=(0, 1, 0), bevel=0, end="none", tint=tint)
            heads = [(s * a, y, z, r) for s in (-.2, .2) for a, y, z, r in ((1, 0, .93, .012), (.86, .026, .62, .01))]          # one looks down on them
            m.quads("steel", [[(a - r, y - r, z), (a + r, y - r, z), (a + r, y + r, z), (a - r, y + r, z)] for a, y, z, r in heads], tint=tint)
            box(m, "steel", (-.2, -.008, .67), (.2, .008, .9), bevel=0, tint=tint), box(m, "steel", (-.165, .014, .2), (.165, .03, .58), bevel=0, tint=tint)


def domino_table(m, x, y, turn=0., tint="#5d8f86", z=FLOOR):
    """A square table and the game as it was left: a crooked line of dominoes, and four hands still standing at the edges."""
    with m.at(x, y, z, turn=turn):
        box(m, "gloss", (-.4, -.4, .7), (.4, .4, .724), bevel=0, tint=tint), box(m, "gloss", (-.35, -.35, .63), (.35, .35, .7), bevel=0, hide="tb", tint=tint)
        for s in (-.33, .33):
            _leg(m, (s, .33, 0), (s, .33, .63), tint, .045), _leg(m, (s, -.33, 0), (s, -.33, .63), tint, .045)
        for k in range(4):
            with m.at(0, 0, .724, turn=90 * k + m.rnd(-6, 6)):
                box(m, "plastic", (-.1, .3, 0), (-.1 + .034 * (3 + k % 3), .315, .052), bevel=0, hide="b", tint="#efe9da")
        at, way = [-.17, -.13], 0.
        for k in range(8):
            with m.at(at[0], at[1], .724, turn=way):
                box(m, "plastic", (-.029, -.015, 0), (.029, .015, .009), bevel=0, hide="b", tint="#f4efe2" if k % 3 else "#e5dcc6")
            way = 90. if k in (3, 4) else 180. * (k > 4)
            at = [at[0] + .062 * math.cos(math.radians(way)), at[1] + .062 * math.sin(math.radians(way))]
