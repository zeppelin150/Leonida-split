"""The keeper's house below the Cayo Hueso light: one white storey under a grey hip roof that comes down over a veranda on three sides, two front doors
because the keeper and his assistant were not speaking, and green lattice between the brick piers. The garden is in lm_houses3_grounds.py."""
from parts import birds, cloth, fittings, furniture_light, gardens, household, household_more, porch, porch_more, roofs, tin, walls
from parts.doors import Door
from parts.lamps import onion_lantern
from shop.order import model
from shop.solids import beam, box, lathe, panel, tube, sweep

from .lm_houses3 import BLIND, TRIM, WHITE, Shut, brass, face, lettered, piers, sash
from .lm_houses3_grounds import grounds
from .lm_houses3_lens import lens

MID = -.9                                                        # the house stands towards the tower's side of its garden
OUT, FRONT, BACK, EDGE = 4.1, 1.35, -4.9, 3.35                   # its walls: half its length, front and back; the veranda's front edge
REACH, FLOOR, EAVE = 6., .95, 3.42                               # half the veranda's length, its floor, the height of its beam
STEPS = (-1.4, -3.5)                                             # the two posts the steps go up between
POSTS = (5.9, 3.45, 1., *STEPS, -5.9)
SIDE = (.75, -2.0, -4.8)
GREEN, FLOORS, SLATE = "#21402f", "#8f9491", "#b4b6b6"


@model("cayo_keeper_s_house", dirt=.3, soil=.45)
def keeper_s_house(m, n):
    """Whoever lived here got up every four hours to wind the clockwork, and it shows in the chairs."""
    with m.at(MID):
        body(m)
        cover(m)
        underneath(m)
        veranda(m)
        front_steps(m)
        doorway(m)
        side_lamp(m)
        watch(m)
    grounds(m, MID, EDGE, REACH, FLOOR, EAVE)


def body(m):
    """Clapboard, two doors, and sashes of six over six between green blinds."""
    look = dict(foot=FLOOR + .1, high=EAVE, rise=.115)
    one = lambda **how: sash(.9, 1.62, shade=GREEN, **how)
    door = lambda **how: Door(.84, 2.02, "panel", TRIM, trim=TRIM, transom=.3, age=.4, **how)
    low = FLOOR + .62
    face(m, (OUT, FRONT), (-OUT, FRONT), [(1.45, low, one(room="lamp")), (3.62, FLOOR, door(room="home")), (4.72, FLOOR, door(room="dark")), (6.72, low, one(room="sheer"))], **look)
    face(m, (-OUT, FRONT), (-OUT, BACK), [(1.5, low, one(plain=True)), (3.1, FLOOR, door(room="dark", plain=True)), (4.8, low, one(plain=True))], **look)
    face(m, (OUT, BACK), (OUT, FRONT), [(1.5, low, one(plain=True)), (3.3, low, Shut(.9, 1.62, shade=GREEN)), (4.9, low, one(plain=True))], **look)
    back = [(1.3, low + .35, sash(.8, 1.25, shade=GREEN, plain=True)), (3.3, FLOOR, Door(.86, 2.02, "glass", GREEN, trim=TRIM, age=.6, room="kitchen", plain=True)),
            (4.8, low + .55, sash(.62, .9, shutters=None, room="blind", plain=True)), (6.7, low + .35, sash(.8, 1.25, shade=GREEN, plain=True))]
    face(m, (-OUT, BACK), (OUT, BACK), back, foot=.72, high=EAVE, rise=.115, age=.4)
    with m.along((-OUT, BACK), (OUT, BACK)):
        porch.lattice(m, 0, .12, 2 * OUT, .62, GREEN, .03, .17, .045, frame=False)
        panel(m, "dark", [(0, -.6), (2 * OUT, -.6), (2 * OUT, .7), (0, .7)], y=.12, tint="black")
        fittings.meter(m, 5.75, 0, FLOOR + .75, EAVE - .1, plain=True)
        fittings.bulkhead(m, 3.95, 0, FLOOR + 2., cage=False, plain=True)


# the roof ------------------------------------------------------------------------------------------------------

def cover(m, rise=2.28):
    """Grey shingles up to a low louvred box that let the heat out of the rooms, with the one chimney standing in it."""
    deep, mid = EDGE - BACK, (EDGE + BACK) / 2
    style = roofs.Style("shingle", SLATE, trim=TRIM, gutter="white", open_=False, age=.55)
    with m.at(0, mid, 0):
        slopes = tin.hipped(m, 2 * REACH - .1, deep, EAVE, rise, style, .3, (3.1, 1.3))
        # a lath under the lowest course: between its butts one could look under the roof
        sweep(m, "seam", [(-.04, -.002), (-.02, -.002), (-.02, .04), (-.04, .04)], [p[0] for p in slopes[-4:]], closed=True, cut=3., tint="#77797a")
        top, w, d = EAVE + rise, 2.9, 1.14
        box(m, "gloss", (-w / 2, -d / 2, top - .2), (w / 2, d / 2, top + .2), bevel=.004, hide="b", tint=TRIM)
        for long, turn, out in ((w, 0, d / 2), (w, 180, d / 2), (d, 90, w / 2), (d, -90, w / 2)):
            with m.at(0, 0, 0, turn=turn), m.at(0, -out, top + .2):
                m.quads("dark", [[(-long / 2 + .06, .06, 0), (long / 2 - .06, .06, 0), (long / 2 - .06, .06, .46), (-long / 2 + .06, .06, .46)]], tint="black")
                for k in range(6):
                    beam(m, "gloss", (-long / 2 + .04, .02, .045 + k * .066), (long / 2 - .04, .02, .045 + k * .066), .085, .012, up=(0, -.6, .8), bevel=0, cut=3., tint=TRIM, vary=.04)
                for s in (-1, 1):
                    beam(m, "gloss", (s * (long / 2 - .03), 0, 0), (s * (long / 2 - .03), 0, .46), .09, .05, up=(0, -1, 0), bevel=.004, tint=TRIM)
        roofs.hip(m, w, d, top + .6, .34, roofs.Style("shingle", SLATE, trim=TRIM, open_=False, age=.5, plain=True), .22)
        stack(m, .25, 0, top + .56)
    for s in (-1, 1):          # the ends of the roof over the back wall, where no veranda carries them
        x0, x1 = sorted((s * OUT, s * (REACH - .05)))
        with m.along((x0, BACK), (x1, BACK)):
            strip = [(0, EAVE - .22), (x1 - x0, EAVE - .22), (x1 - x0, EAVE + .02), (0, EAVE + .02)]
            walls.siding(m, strip, tint=WHITE, rise=.115, age=.3)
            end, p, q = (x1 - x0, -.021, .001) if s > 0 else (0, .001, -.021)                    # its outer end closed, or one looks in behind the boards
            m.both("paint", [[(end, p, z), (end, q, z)] for z in (EAVE - .22, EAVE + .02)], rim=False, tint=WHITE)          # seen from inside too, past the laps
            beam(m, "gloss", (0, .05, EAVE - .13), (x1 - x0, .05, EAVE - .13), .1, .2, hide="st", bevel=0, tint=TRIM)


def stack(m, x, y, z, w=.74, d=.62, h=1.35):
    """The chimney: red brick that steps out twice at its head, as on every government house of the year."""
    for out, a, b in ((.06, -.1, .22), (0, .22, h - .36), (.04, h - .36, h - .28), (.08, h - .28, h - .1), (.03, h - .1, h)):
        box(m, "brick", (x - w / 2 - out, y - d / 2 - out, z + a), (x + w / 2 + out, y + d / 2 + out, z + b), bevel=.006, tint="#d9a594")
    box(m, "dark", (x - w / 2 + .12, y - d / 2 + .12, z + h - .02), (x + w / 2 - .12, y + d / 2 - .12, z + h + .004), bevel=0, hide="b", tint="black")
    for s in (-1, 1):
        box(m, "brick", (x + s * .27 - .06, y - d / 2, z + h), (x + s * .27 + .06, y + d / 2, z + h + .16), bevel=.004, hide="b", tint="#cf9a88")
    box(m, "stone", (x - w / 2 - .02, y - d / 2 - .04, z + h + .16), (x + w / 2 + .02, y + d / 2 + .04, z + h + .22), bevel=.01, tint="#a9a49a")


# the veranda -----------------------------------------------------------------------------------------------------

def sides():
    """The three stretches of the veranda's edge, left to right from outside, and where the posts stand along each."""
    return (((REACH, EDGE), (-REACH, EDGE), [REACH - x for x in POSTS]), ((-REACH, EDGE), (-REACH, BACK), [.1] + [EDGE - y for y in SIDE]),
            ((REACH, BACK), (REACH, EDGE), [y - BACK for y in SIDE[::-1]] + [EDGE - .1 - BACK]))


def once(a, b, at):
    """The places along a side, but without the front corner for the two short sides: it belongs to the long one."""
    return at if a[1] == b[1] else at[1:] if a[1] == EDGE else at[:-1]


def underneath(m):
    """Whitewashed piers, and lattice in dark green frames where the hens get in anyway."""
    z1 = FLOOR - .23
    for a, b, at in sides():
        with m.along(a, b):
            long = abs(a[0] - b[0]) + abs(a[1] - b[1])
            piers(m, [(min(max(x, .19), long - .19), .2) for x in once(a, b, at)], -.6, z1, .34)          # the last ones stay inside the boards at the back
            lo, hi = (.4 if p[1] == EDGE else .1 for p in (a, b))
            hi = long - hi
            for p, q in zip(at, at[1:]):
                trellis(m, p + .17, q - .17, z1)
            panel(m, "dark", [(lo, -.6), (hi, -.6), (hi, z1), (lo, z1)], y=.4, tint="black")
            beam(m, "gloss", (-.02, .03, FLOOR - .135), (long + .02, .03, FLOOR - .135), .04, .2, hide="", bevel=.006, tint=TRIM)
    for x0, x1 in ((-REACH, -OUT), (OUT, REACH)):          # at the back the corners are closed with boards
        with m.along((x0, BACK), (x1, BACK)):
            porch.skirt(m, (0, 0), (x1 - x0, 0), -.3, FLOOR - .05, "boards", TRIM, age=.2)
            p, q = (.25, x1 - x0) if x0 < 0 else (0, x1 - x0 - .25)          # not through the pier at the corner
            panel(m, "dark", [(p, -.6), (q, -.6), (q, FLOOR - .03), (p, FLOOR - .03)], y=.1, tint="black")


def trellis(m, x0, x1, z1):
    """Crossed laths in a frame, between two piers."""
    porch.lattice(m, x0 + .05, .15, x1 - .05, z1 - .06, GREEN, .16, .135, .042)
    for u, v in (((x0, .12), (x1, .12)), ((x0, z1 - .04), (x1, z1 - .04)), ((x0 + .03, .1), (x0 + .03, z1)), ((x1 - .03, .1), (x1 - .03, z1))):
        beam(m, "gloss", (u[0], .13, u[1]), (v[0], .13, v[1]), .075, .03, up=(0, -1, 0), bevel=.003, tint=GREEN)


def veranda(m):
    """Grey boards, square posts, pale ceiling. The rail goes round as far as the kitchen."""
    for lo, hi, bare in (((-REACH, FRONT), (REACH, EDGE), (0,)), ((-REACH, BACK), (-OUT, FRONT), (1, 2)), ((OUT, BACK), (REACH, FRONT), (2, 3))):
        porch_more.decking(m, (*lo, *hi), FLOOR, wide=.13, tint=FLOORS, stuff="paint", soft=0., rim=.05, bare=bare)
    for lo, hi in (((-REACH + .05, FRONT), (REACH - .05, EDGE - .05)), ((-REACH + .05, BACK), (-OUT, FRONT)), ((OUT, BACK), (REACH - .05, FRONT))):
        porch_more.ceiling(m, (*lo, *hi), EAVE - .03, gap=.45, tint="#d9ddd6")
    for a, b, at in sides():
        with m.along(a, b):
            long = abs(a[0] - b[0]) + abs(a[1] - b[1])
            beam(m, "gloss", (.04, .1, EAVE - .1), (long - .04, .1, EAVE - .1), .13, .2, tint=TRIM)
            posts_and_rail(m, a, b, at)
    for s in (-1, 1):
        porch.rail(m, (s * (OUT + .02), BACK + .1, FLOOR), (s * (REACH - .17), BACK + .1, FLOOR), high=.92, tint=TRIM)


def posts_and_rail(m, a, b, at):
    """Along one side: a post at each place of at, but the corner's only once, and the rail between them, open where the steps come up."""
    front = a[1] == b[1]
    for x in once(a, b, at):
        porch.column(m, x, .1, FLOOR, EAVE - .2, "square", .14, tint=TRIM)
    for p, q in zip(at, at[1:]):
        if not (front and abs(p - (REACH - STEPS[0])) < .01):
            porch.rail(m, (p + .07, .1, FLOOR), (q - .07, .1, FLOOR), high=.92, tint=TRIM)


def front_steps(m):
    """Open steps as wide as a bay, worn in the middle, a number on the post."""
    x = sum(STEPS) / 2
    porch.steps(m, abs(STEPS[0] - STEPS[1]) - .16, FLOOR - .03, x, EDGE, .05, stuff="paint", tint=FLOORS, going=.27, riser=.16, rails="picket", rail_tint=TRIM, closed=False)
    with m.at(STEPS[0], EDGE - .03, FLOOR + 1.45, turn=180):
        brass(m, 0, 0, .1, .1, [("2", "roman", 0, .06, .06)])


# what stands on it --------------------------------------------------------------------------------------------------

def doorway(m):
    """Lamps, mats, the plate, a card on either door and the slate with the week's log."""
    with m.along((OUT, FRONT), (-OUT, FRONT)):
        fittings.coach_lantern(m, 4.17, 0, FLOOR + 2.06, .28)
        brass(m, 4.17, FLOOR + 1.42, .17, .2, [("KEEPER", "roman", .05, .13, .024), ("left", "script", .015, .07, .024), ("ASSISTANT", "roman", -.03, .14, .022), ("right", "script", -.065, .08, .024)], -.014)
        for x, lines in ((3.62, [("UP THERE", "plain", "#26352f", 0, .0, .2, .05)]), (4.72, [("NOT SPEAKING", "plain", "#8d3a30", 0, .022, .2, .035), ("please knock left", "hand", "#26352f", 0, -.03, .2, .035)])):
            fittings.door_mat(m, x, -.4, FLOOR + .002, tint="#8d7a58")
            with m.at(x, .055, FLOOR + 1.52, lean=m.dice.normal(0, 2)):
                lettered(m, [(-.13, -.06), (.13, -.06), (.13, .06), (-.13, .06)], lines, "#efe9d8", thick=.004, age=0)
        with m.at(2.62, -.01, FLOOR + 1.5):
            lettered(m, [(-.21, -.31), (.21, -.31), (.21, .31), (-.21, .31)], [("LOG", "slab", TRIM, 0, .22, .3, .08)] +
                     [(t, "hand", "#dfe3dc", 0, .12 - k * .075, .34, .05) for k, t in enumerate(("Mon lit it", "Tue lit it", "Wed hen in lens", "Thu lit it", "Fri lit it"))], "#2c3433", rim="#b98a5a", thick=.02, age=0)


def side_lamp(m):
    """One more by the door at the side, for whoever came down from the tower at four in the morning."""
    onion_lantern(m, -(OUT + REACH) / 2, FRONT - 3.1, EAVE - .03, .2, .45)
    with m.along((-OUT, FRONT), (-OUT, BACK)):
        fittings.door_mat(m, 3.1, -.4, FLOOR + .002, tint="#8d7a58")


def watch(m):
    """Two chairs turned to the tower, a glass on three legs, and the old lens that is taken down to be polished and never quite finished."""
    furniture_light.rocker(m, 4.95, FRONT + .8, FLOOR, 62, tint=GREEN)
    furniture_light.rocker(m, 4.85, FRONT - .55, FLOOR, 80, tint=TRIM, rock=4.)
    furniture_light.round_table(m, 5.25, FRONT + .1, FLOOR, .27, .62, tint=TRIM, things=2)
    furniture_light.bench(m, .25, FRONT + .42, FLOOR, 1.25, 0, tint=GREEN)
    furniture_light.table(m, 2.55, EDGE - .62, FLOOR, .95, .6, .7, tint="#a9a08c", stuff="paint")
    with m.at(2.55, EDGE - .62, FLOOR + .7):
        lens(m, .22, .56, 12, 6, lit=False, rings=(3, 5))
        lathe(m, "tin", [(0, 0), (.045, 0), (.045, .09), (.02, .12), (.012, .13), (.012, .17), (0, .17)], .36, .05, 0, 10, limit=40, tint="#b98a3c")
        box(m, "paint", (-.42, -.2, 0), (-.22, .0, .018), bevel=.006, hide="b", tint="#cf8f84")
        box(m, "paint", (-.38, -.16, .016), (-.25, -.04, .034), bevel=.006, hide="b", tint="#d9a79d")
    for k, (x, y, h) in enumerate(((3.55, 1.62, .42), (3.88, 1.66, .34), (3.72, 1.95, .28))):          # oil cans, in the order they were emptied
        with m.at(x, y, FLOOR, turn=k * 50):
            lathe(m, "tin", [(0, 0), (.12, 0), (.12, h * .7), (.05, h * .88), (.03, h * .9), (.03, h), (0, h)], seg=12, limit=40, tint=("#8f8a7a", "#a5573f", "#6d7f78")[k])
            tube(m, "iron", [(.1, 0, h * .6), (.15, 0, h * .8), (.1, 0, h), (.03, 0, h * .98)], .007, 5, tint="black")
    with m.at(POSTS[1], EDGE - .03, 0, turn=180):
        cloth.flag(m, 0, 0, FLOOR + 1.05, "dive", .8, 1.7)
    household_more.telescope(m, 5.35, EDGE - .6, FLOOR, -78, aim=24.)
    gardens.hanging_basket(m, -4.7, EDGE - .45, EAVE - .03, "fern", .34, .5, plain=True)
    birds.hen(m, -1.0, 2.3, FLOOR, 130, "sitting", "white")
    household.broom(m, -OUT + .25, FRONT + .1, FLOOR, 0, 9, "red")
