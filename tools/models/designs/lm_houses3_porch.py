"""The open porch along the front of the Little Off-White House: posts, pale ceiling, tall blinds, and a card table where a good deal was decided."""
import math

import numpy as np

from parts import fittings, furniture_light, gardens, masonry, porch, porch_more
from parts.doors import Door
from parts.lamps import onion_lantern
from parts.windows import Window
from shop.outline import circle
from shop.solids import beam, box, floor, lathe, panel

from .lm_houses3 import TRIM, brass, face

OFF, WICKER = "#eceade", "#b08d5e"


def porch_below(m, across, along, z, top, door):
    """across: its two ends; along: the wall behind it and its edge; z its floor, top its ceiling; door: where the steps come up."""
    (x0, x1), (y0, y1) = across, along
    porch_more.decking(m, (x0, y0, x1, y1), z, wide=.13, tint="#8e938f", stuff="paint", rim=.05, bare=(0, 1, 3))
    porch_more.ceiling(m, (x0, y0, x1, y1 - .2), top, gap=.5, tint="haint")
    inner_wall(m, x0, x1, y0, z, top, door)
    line = y1 - .14
    posts = [x0 + .14, x0 + 3.05, x0 + 5.95, door - 1.45, door + 1.45, x1 - 2.6, x1 - .14]
    for x in posts:
        porch.column(m, x, line, z, top - .02, "boxed", .24, tint=TRIM)
    beam(m, "gloss", (x0, line, top + .0), (x1, line, top + .0), .2, .2, tint=TRIM)
    box(m, "gloss", (x0, y1 - .03, top - .15), (x1, y1 - .012, top + .1), bevel=0, hide="lr", tint=TRIM)          # behind the upper wall's foot, which one sees over the beam
    for p, q in zip(posts, posts[1:]):
        if not p < door < q:
            porch.rail(m, (p + .12, line, z), (q - .12, line, z), high=.85, tint=TRIM)
    below(m, x0, x1, y1, z, posts, door)
    masonry.bricksteps(m, 2.7, 3, door, y1 + .02, .0, 0, z / 3, .32, .14)
    furnish(m, x0, x1, y0, line, z, top, door)


def inner_wall(m, x0, x1, y, z, top, door):
    """Tall glazed doors behind pairs of blinds, and the front door with lights round it."""
    tall = lambda room, **how: Window(1.05, 2.25, panes=(2, 3), shutters="louvre", shade=TRIM, trim=TRIM, age=.2, room=room, **how)
    spots = [(1.5, "lamp"), (4.35, "sheer"), (10.3, "drapes"), (13.2, "lamp"), (16.6, "sheer")]
    units = [(x, z + .12, tall(room, plain=k % 2 == 1)) for k, (x, room) in enumerate(spots)]
    units.append((x1 - door, z, Door(1.5, 2.15, "panel", "#3a5573", double=True, transom=.38, trim=TRIM, age=.2, room="lamp")))
    face(m, (x1, y), (x0, y), units, foot=z + .1, high=top, tint=OFF, rise=.152, age=.1, corners=(0, 0))
    with m.along((x1, y), (x0, y)):
        for s in (-1, 1):
            fittings.coach_lantern(m, x1 - door + s * 1.12, 0, z + 1.85, .36)
        brass(m, x1 - door + 1.14, z + 1.32, .3, .24, [("QUARTERS", "roman", .075, .24, .032), ("A and B", "roman", .03, .2, .03), ("BUILT 1890", "roman", -.015, .2, .024), ("KNOCK LIKE A CIVILIAN", "typed", -.07, .25, .018)], -.014)
        fittings.door_mat(m, x1 - door, -.5, z + .002, 1.1, .6, tint="#8d7a58")


def below(m, x0, x1, y, z, posts, door):
    """Whitewashed piers under the posts, with slats between them where the cats go in."""
    with m.along((x1, y), (x0, y)):
        beam(m, "gloss", (0, .02, z - .125), (x1 - x0, .02, z - .125), .04, .19, bevel=.006, tint=TRIM)
        panel(m, "dark", [(0, -.6), (x1 - x0, -.6), (x1 - x0, z - .1), (0, z - .1)], y=.3, tint="black")
        for x in posts:
            porch.pier(m, x1 - x, .2, -.6, z - .2, .36, "whitebrick", OFF, cap=False)
        for p, q in zip(posts, posts[1:]):
            if not p < door < q:
                porch.skirt(m, (x1 - q + .18, .1), (x1 - p - .18, .1), .04, z - .2, "slats", TRIM, age=.2)


# what stands on it ----------------------------------------------------------------------------------------------------

def furnish(m, x0, x1, y0, line, z, top, door):
    card_table(m, x0 + 4.4, (y0 + line) / 2 + .05, z)
    for x in (x0 + 4.4, x1 - 2.9):
        fittings.ceiling_fan(m, x, (y0 + line) / 2, top)
    furniture_light.swing(m, x1 - 2.9, (y0 + line) / 2, z, top, 1.5, 0, tint="#dedccf", pad="#8ea7a4")
    for x, turn in ((x0 + 1.1, 20), (x0 + 1.95, -18)):
        furniture_light.rocker(m, x, y0 + .75, z, turn, tint="#dedccf")
    for s in (-1, 1):
        with m.at(door + s * 1.5, y0 + .5, z):
            gardens.potted(m, "fern", "glazed", .4, .42, tint="navy")
        with m.at(door + s * 1.62, line + .62, .0):
            gardens.potted(m, "geranium", "clay", .42, .4)
    onion_lantern(m, door, (y0 + line) / 2, top, .25, 1., tint="#7a5f2c")


def card_table(m, x, y, z):
    """Seven chairs, as built by the yard, were always the plan; there are five, and the sixth hand is under the saucer."""
    furniture_light.round_table(m, x, y, z, .66, .74, tint="#8a5a35", top="gloss", foot="umber")
    floor(m, "paint", circle(.56, 28) + (x, y), z + .7465, tint="#3c6a4c")
    for k, a in enumerate((20, 95, 165, 235, 310)):
        t = math.radians(a)
        d = (.98, .98, 1.12, .96, 1.02)[k]
        furniture_light.chair(m, x + d * math.cos(t), y + min(.98, d) * math.sin(t) * .84, z, a + 90 + (0, 0, 24, 0, -8)[k], tint="#8a5a35", kind="slats")
        hand(m, x + .44 * math.cos(t), y + .44 * math.sin(t), z + .748, a + 90, k)
    for k, (dx, dy, n, paint) in enumerate(((.05, .03, 9, "#b23a35"), (-.04, .08, 6, "#2d3c66"), (.0, -.05, 12, "#e9e5da"), (.1, -.03, 4, "#2d3c66"), (-.1, -.01, 3, "#b23a35"))):
        lathe(m, "gloss", [(.021, 0), (.021, .0035 * n), (0, .0035 * n)], x + dx, y + dy, z + .747, 10, limit=40, tint=paint)
    for dx, dy in ((.33, -.3), (-.38, .18), (.1, .46)):
        lathe(m, "glass", [(.032, .002), (.038, .09)], x + dx, y + dy, z + .747, 10, limit=40, tint="#dfe6e2", fade=.35)
        lathe(m, "gloss", [(.0295, .004), (.031, .034), (0, .034)], x + dx, y + dy, z + .747, 8, limit=40, tint="#a8682c")
    with m.at(x - .16, y - .27, z + .747, turn=30):
        box(m, "paint", (-.045, -.03, 0), (.045, .03, .03), bevel=.004, hide="b", tint="#2d3c66")


def hand(m, x, y, z, turn, k):
    """A few cards and a little heap of chips before each chair."""
    with m.at(x, y, z, turn=turn):
        q = []
        for j in range((5, 3, 5, 2, 5)[k]):
            a = math.radians(-22 + j * 11 + m.rnd(-4, 4))
            c, s, lift = math.cos(a), math.sin(a), .0008 * (j + 1)
            at = np.array([(u * c - v * s - .05 + j * .024, u * s + v * c, lift) for u, v in ((-.031, -.044), (.031, -.044), (.031, .044), (-.031, .044))])
            q.append(at)
        m.quads("paint", q, tint="#a33c38" if k % 2 else "#efeadc")
        for j, n in enumerate((m.dice.integers(2, 11), m.dice.integers(1, 8))):
            lathe(m, "gloss", [(.021, 0), (.021, .0035 * n), (0, .0035 * n)], .12 + j * .05, .01, 0, 10, limit=40, tint=("#b23a35", "#2d3c66", "#e9e5da")[(k + j) % 3])
