"""The other doors that the game hangs itself, beside the flat's in neighbours_slab.py: the steel one of the stash house and the thin one of the pickpockets'
trailer. All three hang at x = 0, are shut along +x and have their outer side to +y."""
import numpy as np

from parts import wear
from parts.signs import lettered
from shop.colour import shade
from shop.order import model
from shop.solids import beam, box, lathe, rod, tube

LEAF, FOOT, HEAD = 1.08, .02, 2.12
PLATE, IRON = "#6f8078", "#56645d"
CREAM, BROWN, ALU = "#d6ccb0", "#7c5a3c", "#b9bdbc"


def sides(m, thick, outer, inner):
    """Both sides of a leaf, each in the frame of a wall: edge is the x of its lock, and way, 1 or -1, leads from there to the hinges."""
    for x, turn, side, edge, way in ((LEAF, 180, outer, 0., 1), (0, 0, inner, LEAF, -1)):
        with m.at(x, 0, 0, turn=turn), m.at(0, -thick):
            side(m, edge, way)


def round_thing(m, stuff, x, z, outline, seg=9, **look):
    """Something turned that sticks out of the leaf: a lock, a bolt's head, a knob."""
    with m.facing((x, 0, z), (1, 0, 0), (0, 0, 1)):
        lathe(m, stuff, outline, seg=seg, **look)


# the stash house ----------------------------------------------------------------------------------------------

BEATEN = ((.52, .98, .17, .016), (.68, .74, .12, .01), (.38, 1.3, .1, .008), (.6, .42, .09, .009))          # where a ram has been: x and z from outside, how wide, how deep


@model("cayo_flat_door_02", dirt=1.1)
def steel_door(m, n):
    """What the stash house has for a front door: plate in a frame of flat iron, rammed once and only dented, a slot to look out of, and more locks than a
    house needs that owns nothing."""
    box(m, "steel", (0, -.02, FOOT), (LEAF, .02, HEAD), bevel=.002, cut=9., hide="fk", tint=IRON)
    sides(m, .02, steel_outside, steel_inside)


def dented(m, way):
    """The plate: pressed in where it was hit, and out on the other side."""
    x, z = np.meshgrid(np.linspace(0, LEAF, 13), np.linspace(FOOT, HEAD, 21))
    deep = sum(d * np.exp(-((x - (a if way > 0 else LEAF - a)) ** 2 + (z - b) ** 2) / r ** 2) for a, b, r, d in BEATEN)
    m.grid("steel", np.stack([x, way * deep, z], -1), tint=PLATE)


def iron(m):
    """Flat iron round the plate and twice across it, with the heads of its bolts."""
    for a, b in ((FOOT, FOOT + .07), (HEAD - .07, HEAD), (.22, .28), (1.72, 1.78)):
        box(m, "steel", (0, -.01, a), (LEAF, 0, b), bevel=.002, hide="f", tint=IRON)
    for a, b in ((0, .06), (LEAF - .06, LEAF)):
        box(m, "steel", (a, -.009, FOOT + .07), (b, 0, HEAD - .07), bevel=.002, hide="ftb", tint=IRON)
    for z in (.25, 1.75, FOOT + .035, HEAD - .035):
        for x in (.03, .37, .71, LEAF - .03):
            with m.at(0, -.01):
                round_thing(m, "steel", x, z, [(.014, 0), (.012, .007), (0, .009)], 6, tint=shade(IRON, .9))


def slot(m, shut):
    """The slot one looks through, with the plate that closes it half pushed aside."""
    x0, x1, z0, z1 = LEAF / 2 - .14, LEAF / 2 + .14, 1.5, 1.57
    m.quads("dark", [[(x0, -.0005, z0), (x1, -.0005, z0), (x1, -.0005, z1), (x0, -.0005, z1)]], tint="#1c1a18")
    for a, b in ((z0 - .022, z0), (z1, z1 + .022)):
        box(m, "steel", (x0 - .03, -.012, a), (x1 + .03, 0, b), bevel=.002, hide="f", tint=IRON)
    box(m, "steel", (x0 - .025 + shut * .12, -.007, z0 - .004), (x1 - .12 + shut * .14, -.001, z1 + .004), bevel=.001, hide="f", tint=shade(PLATE, 1.1))


def steel_outside(m, edge, way):
    dented(m, 1), iron(m), slot(m, 1)
    for z in (.84, 1.06, 1.27):
        round_thing(m, "brass", .1, z, [(.031, 0), (.029, .012), (.015, .014), (0, .014)], tint="#d9a441"), box(m, "dark", (.097, -.0155, z - .011), (.103, -.014, z + .011), bevel=0, hide="f", tint="#1c1a18")
    tube(m, "steel", [(.2, 0, .9), (.2, -.055, .92), (.2, -.062, 1.06), (.2, -.055, 1.2), (.2, 0, 1.22)], .011, 7, tint="#9aa19c")
    hasp(m, .13, 1.41, "#c9a04a"), hasp(m, .13, .62, "#8d9193")
    for x, z in ((.43, 1.12), (.58, 1.19), (.77, 1.02)):          # somebody tried it with nine millimetres
        round_thing(m, "steel", x, z, [(.017, -.012), (.011, .0035), (.0055, .0005), (0, -.001)], 8, tint="#c4c8c4")
    with m.at(LEAF / 2 + .03, -.004, 1.9):
        lettered(m, (("NO SOLICITORS", "block", "#f2ecd9", 0, .032, .42, .07), ("LAWYERS WELCOME", "hand", "#f2ecd9", 0, -.05, .36, .05)), .5, .2, tint="#8c2f28", thick=.004)
    wear.patches(m, "rustspots", .07, LEAF - .07, FOOT + .08, .6, .55, y=-.001, low=.6), wear.band(m, "splash", .06, LEAF - .06, FOOT + .07, .45, .8, y=-.002)
    wear.band(m, "streaks", .07, LEAF - .07, 1.715, .5, .6, y=-.001, tint="#7a4a30")


def hasp(m, x, z, lock):
    """A hasp over its eye with a padlock in it."""
    box(m, "zinc", (x - .09, -.006, z - .022), (x + .1, 0, z + .022), bevel=.001, hide="f"), box(m, "brass", (x - .068, -.036, z - .1), (x - .012, -.014, z - .045), bevel=.005, tint=lock)
    tube(m, "chrome", [(x - .056, -.025, z - .05), (x - .056, -.025, z - .012), (x - .04, -.025, z + .006), (x - .024, -.025, z - .012), (x - .024, -.025, z - .05)], .0045, 6)


def steel_inside(m, edge, way):
    """Two bolts as thick as a thumb, a lock in its box, a chain, and a brace against the next ram."""
    dented(m, -1), iron(m), slot(m, 0)
    beam(m, "steel", (.05, -.02, .3), (LEAF - .05, -.02, 1.44), .05, .02, up=(0, -1, 0), bevel=.002, tint=IRON)
    for z in (1.9, .5):
        rod(m, "steel", (LEAF - .42, -.03, z), (LEAF - .004, -.03, z), .016, 9, tint="#a9aeaa"), rod(m, "steel", (LEAF - .33, -.03, z), (LEAF - .33, -.085, z), .01, 7, tint="#a9aeaa")
        for x in (LEAF - .38, LEAF - .22, LEAF - .07):
            box(m, "steel", (x - .018, -.05, z - .03), (x + .018, 0, z + .03), bevel=.003, hide="f", tint=IRON)
    box(m, "steel", (LEAF - .2, -.045, .96), (LEAF - .004, 0, 1.16), bevel=.006, hide="f", tint="#4b5651")
    with m.at(0, -.045):
        round_thing(m, "brass", LEAF - .09, 1.06, [(.024, 0), (.022, .012), (.012, .016), (.012, .03), (.02, .034), (.02, .042), (0, .044)], tint="#d9a441")
    tube(m, "chrome", [(LEAF - .03, -.012, 1.62), (LEAF - .09, -.02, 1.53), (LEAF - .17, -.02, 1.52), (LEAF - .25, -.012, 1.6)], .0055, 5)
    wear.patches(m, "rustspots", .07, LEAF - .07, FOOT + .08, .45, .4, y=-.001, low=.6)


# the trailer --------------------------------------------------------------------------------------------------

PANE = (.33, 1.26, .75, 1.78)


@model("cayo_flat_door_03", dirt=1.2)
def trailer_door(m, n):
    """The pickpockets' front door: thin aluminium over foam, cream above and brown below like the trailer, a window papered with foil, a flap for the cat, and
    stickers over the places where it gave way."""
    box(m, "steel", (0, -.016, FOOT), (LEAF, .016, HEAD), bevel=.005, cut=1., tint=CREAM)
    sides(m, .016, thin_outside, thin_inside)


def window(m):
    """A small window in an aluminium frame: glass, and kitchen foil behind it against the heat and the neighbours."""
    x0, z0, x1, z1 = PANE
    x, z = np.meshgrid(np.linspace(x0, x1, 8), np.linspace(z0, z1, 10))
    m.grid("foil", np.stack([x, -.001 - .007 * m.dice.random(x.shape), z], -1), tint="#a3a8aa")
    m.quads("glass", [[(x0, -.0105, z0), (x1, -.0105, z0), (x1, -.0105, z1), (x0, -.0105, z1)]])
    for a, b, c, d in ((x0 - .035, z0 - .035, x1 + .035, z0), (x0 - .035, z1, x1 + .035, z1 + .035), (x0 - .035, z0, x0, z1), (x1, z0, x1 + .035, z1)):
        box(m, "zinc", (a, -.016, b), (c, 0, d), bevel=.004, hide="f")


def ribs(m, z0=.1, z1=1.12, each=.085):
    """Brown sheet with pressed ribs over the lower half."""
    z = np.arange(z0, z1, each)
    rows = np.sort(np.concatenate([z, z + each * .3, z + each * .5, z + each * .8]))
    y = np.tile([-.002, -.002, -.008, -.008], len(z))
    m.grid("steel", np.stack(np.broadcast_arrays(np.array([.03, LEAF / 2, LEAF - .03])[None], y[:, None], rows[:, None]), -1), tint=BROWN)
    box(m, "zinc", (.02, -.011, rows[-1]), (LEAF - .02, 0, rows[-1] + .03), bevel=.002, hide="f"), box(m, "zinc", (.02, -.011, z0 - .06), (LEAF - .02, 0, z0), bevel=.002, hide="f")


def sticker(m, x, z, turn, lines, w, h, tint):
    with m.at(x, -.0085, z, lean=turn):
        lettered(m, lines, w, h, tint=tint, thick=.0015, stuff="plastic")


def thin_outside(m, edge, way):
    window(m), ribs(m)
    with m.at(0, -.008):
        box(m, "chrome", (.045, -.008, 1.0), (.125, 0, 1.17), bevel=.004, hide="f"), box(m, "chrome", (.06, -.04, 1.06), (.2, -.022, 1.09), bevel=.006), rod(m, "chrome", (.085, 0, 1.075), (.085, -.03, 1.075), .012, 8)
    round_thing(m, "chrome", .085, 1.27, [(.027, 0), (.025, .01), (.012, .012), (0, .012)]), hasp(m, .13, 1.45, "#b08d3c")
    rod(m, "zinc", (LEAF - .004, -.004, FOOT + .02), (LEAF - .004, -.004, HEAD - .02), .007, 6)
    flap(m), tape(m)
    sticker(m, .6, 1.96, 3, (("HONK IF YOUR", "block", "#22211f", 0, .024, .3, .036), ("WALLET IS GONE", "block", "#a3322a", 0, -.022, .32, .04)), .38, .12, "#eadf9f")
    sticker(m, .2, 1.68, -7, (("I LOVE", "hand", "#f2ecd9", 0, .022, .13, .035), ("TOURISTS", "hand", "#f2ecd9", 0, -.024, .15, .035)), .19, .11, "#2f6f8f")
    wear.patches(m, "chips", .02, .32, .9, 1.55, .5, y=-.001, tint=ALU, cut=.14), wear.patches(m, "chips", .03, LEAF - .03, FOOT + .02, .1, .5, y=-.001, tint=ALU)
    wear.band(m, "splash", .03, LEAF - .03, FOOT, .5, .9, y=-.0085), wear.band(m, "streaks", PANE[0], PANE[2], PANE[1] - .035, .14, .7, y=-.001)


def flap(m, x=.72, z=.13, w=.2, h=.23):
    """The cat's own door, that never quite shuts."""
    with m.at(x, -.008, z):
        for a, b, c, d in ((-w / 2 - .03, -.03, w / 2 + .03, 0), (-w / 2 - .03, h, w / 2 + .03, h + .03), (-w / 2 - .03, 0, -w / 2, h), (w / 2, 0, w / 2 + .03, h)):
            box(m, "plastic", (a, -.014, b), (c, 0, d), bevel=.003, hide="f", tint="#8b6f52")
        m.quads("dark", [[(-w / 2, -.001, 0), (w / 2, -.001, 0), (w / 2, -.001, h), (-w / 2, -.001, h)]], tint="#1c1a18")
        with m.at(0, -.006, h, tip=-9):
            box(m, "plastic", (-w / 2 + .004, -.003, -h + .004), (w / 2 - .004, .003, 0), bevel=.002, tint="#c9c2ae")


def tape(m):
    """Silver tape over the place where the last lock was kicked in."""
    for k, (x, z, lean, long) in enumerate(((.13, .93, 12, .2), (.15, .87, -6, .24), (.12, .81, 4, .19))):
        with m.at(x, -.0095 - .0004 * k, z, lean=lean):
            m.quads("steel", [[(-long / 2, 0, -.024), (long / 2, 0, -.024), (long / 2, 0, .024), (-long / 2, 0, .024)]], tint="#a9aeb0")


def thin_inside(m, edge, way):
    """False walnut, a hook with somebody's sun hat, and the question everybody answers on the way out."""
    box(m, "ply", (.03, -.006, FOOT + .03), (LEAF - .03, 0, HEAD - .03), bevel=.002, hide="f", tint="#a98a66")
    with m.at(0, -.006):
        window(m)
        box(m, "chrome", (LEAF - .125, -.008, 1.0), (LEAF - .045, 0, 1.17), bevel=.004, hide="f"), box(m, "chrome", (LEAF - .2, -.04, 1.06), (LEAF - .06, -.022, 1.09), bevel=.006), rod(m, "chrome", (LEAF - .085, 0, 1.075), (LEAF - .085, -.03, 1.075), .012, 8)
        rod(m, "steel", (LEAF - .26, -.014, 1.4), (LEAF - .01, -.014, 1.4), .007, 7, tint="#c4c8c4"), box(m, "steel", (LEAF - .24, -.024, 1.375), (LEAF - .05, 0, 1.425), bevel=.003, hide="f", tint="#9aa19c")
        with m.at(.54, 0, .78, lean=-2):
            lettered(m, (("KEYS?", "hand", "#22211f", -.03, .11, .2, .07), ("PHONE?", "hand", "#22211f", -.02, .02, .24, .07), ("WALLETS?", "hand", "#a3322a", 0, -.08, .3, .08)), .38, .34, tint="#eee7d2", thick=.002, stuff="canvas")
    wear.band(m, "splash", .03, LEAF - .03, FOOT, .4, .7, y=-.007)
