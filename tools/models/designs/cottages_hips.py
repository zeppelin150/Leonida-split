"""The cottages under hipped roofs. Pieces they share with the others are in cottages_frame.py, and their walls in cottages.py."""
import numpy as np

from parts import cloth, fittings, gardens, plants, porch, props, rooftop, roofs
from parts.doors import Door
from parts.windows import Window
from shop.order import model
from shop.mesh import unit
from shop.solids import beam, box, lathe, rod

from .cottages import FLOOR, FRONT, LOW, cooler, flight, under, wall
from .cottages_frame import boards, ceiling, gallery, stoop, strew
from .cottages_green import growing, spill
from .cottages_roofs import Worn, drain, gablet, hipcap, hipped, hollow, scales
from .cottages_things import bolts_of_cloth, gas, meter, painted_board, potting_bench, rail_of_clothes, sewing_machine, splash, tap, wheelbarrow
from .cottages_yards import cistern, tarpaulin

AZURE = "#4a90bd"


@model("sol_clapboard_cottage_{:02d}", (2,), dirt=1.)
def seamstress(m, n):
    """A hip roof over house and porch together, with a louvred gablet at each end, and a back porch cut into the corner behind. She sews for the whole street."""
    half, top, edge, back, nook = 3.3, 2.95, 4.3, -4.2, (-1.2, -2.7)          # nook: the corner the back porch takes, where its walls stand
    look, tin = dict(tint="pink", high=top + .06, kind="wide", weeds=.2), Worn("seam", "#6f98ad", streaks=1., rust=.25, under="haint")
    blue = dict(shutters="louvre", shade=AZURE, pitch=.082)
    under(m, [(half, FRONT), (-half, FRONT), (-half, nook[1]), nook, (nook[0], back), (half, back)], rooms=((-half, nook[1], half, FRONT), (nook[0], back, half, nook[1])))
    wall(m, (half, FRONT), (-half, FRONT), [(1., .72, Window(.78, 1.35, **blue)), (2.82, .72, Window(.78, 1.35, **blue)), (4.2, 0, Door(.92, 2.06, "panel", AZURE, transom=.3)),
                                            (5.66, .72, Window(.78, 1.35, **blue))], age=.3, **look)
    wall(m, (-half, FRONT), (-half, nook[1]), [(1.4, .8, Window(.8, 1.25)), (4.2, .8, Window(.8, 1.25, extra=cooler))], age=.4, **look)
    wall(m, (-half, nook[1]), nook, [(1.45, 0, Door(.82, 2., "glass", AZURE))], **look)
    wall(m, nook, (nook[0], back), [(.75, 1.1, Window(.55, .65, "jalousie"))], ends=(0, 1), **look)
    wall(m, (nook[0], back), (half, back), [(1.2, .95, Window(1., 1., "slider")), (3.3, .8, Window(.8, 1.25))], **look)
    wall(m, (half, back), (half, FRONT), [(1.6, .8, Window(.8, 1.25)), (5.1, .8, Window(.8, 1.25))], age=.85, **look)
    with m.at(0, (edge + .06 + back) / 2, turn=90):
        slopes = gablet(m, edge + .06 - back, 2 * half, top, 1.72, tin, cut=1.3)
        rooftop.spread(m, slopes[0], "seam", ["vent", "patch", "mess"]), rooftop.spread(m, slopes[1], "seam", ["vent", "mess"])
    sewing_porch(m, half, edge, top)
    back_porch(m, half, back, nook, top)


def sewing_porch(m, half, edge, top):
    """Five bays with notched rails. The machine stands where the light is best, and what is finished hangs out for people to see."""
    line = [(half - .12, FRONT), (half - .12, edge), (1.66, edge), (-.24, edge), (-1.56, edge), (-half + .12, edge), (-half + .12, FRONT)]
    boards(m, -half, half, edge + .14, gap=(-1.5, -.3, 3.7), age=.5), porch.steps(m, 1.18, .68, -.9, 3.7, FLOOR - .68, stuff="cement", solid=True)
    gallery(m, line, top - .18, steps=(3,), ends=(0, 6), post="turned", wide=.11, rail="notched", bracket="curve", size=.34, bright="white", pier=(.3, "block", "pink"), skirt="slats")
    ceiling(m, -half, FRONT, half, edge, top - .01)
    sewing_machine(m, 1.9, 3.62, FLOOR, turn=180)
    strew(m, ("chair_blue", 1.95, 4.02, 180), ("cat", -.3, 3.45, 60))
    bolts_of_cloth(m, 2.95, 3.35, FLOOR)
    rail_of_clothes(m, (half - .2, edge - .16, 2.72), (1.75, edge - .16, 2.72), (("dress", "aloha", "yellow"), ("dress", "roses", None), ("dress", "plain", "coral")))
    fittings.door_mat(m, -.9, 3.45, FLOOR)
    for x, y, plant in ((.02, 3.75, "geranium"), (-1.85, 3.6, "fern")):
        with m.at(x, y, FLOOR):
            gardens.potted(m, plant, plain=True)
    with m.along((half, FRONT), (-half, FRONT)):
        fittings.bulkhead(m, 4.82, 0, FLOOR + 2.2, cage=False, age=.5)
    with m.along((half, edge), (-half, edge)):
        fittings.house_number(m, 4.2, -.056, top - .09, "27", .085, kind="tile"), gardens.weeds(m, 2 * half, .3, plain=True)
    with m.along((-1.56, edge), (-half + .12, edge)):
        painted_board(m, "MODISTA", 1.25, .36, .93, FLOOR + .56, -.03, tint="cream", ink="#a3175c", font="script", lean=-2)


def back_porch(m, half, back, nook, top):
    """The kitchen door under the corner of the roof, its post, and what belongs to a kitchen."""
    x, y = nook
    ceiling(m, -half, back, x, y, top - .01)
    stoop(m, -1.85, y, wide=1.2, deep=.8)
    spots = [(-half + .1, y), (-half + .1, back + .1), (x, back + .1)]
    gallery(m, spots, top - .18, free=(0, 1), ends=(0, 2), post="square", stand=.1, bracket=None, skirt=None, pier=(.28, "coral", None))
    cloth.washing(m, (-half + .1, y - .1, 2.5), (-half + .1, back + .15, 2.5), .05, ("towel", "shirt", "shorts"))
    props.broom(m, -2.6, y - .2, FLOOR - .5, tip=9)
    with m.along((-half, FRONT), (-half, y)):
        meter(m, 2.8, 1.5, top=2.75)
    with m.along((x, back), (half, back)):
        drain(m, -2.35, half - x + .3, top - .083, half - x - .3, foot=.12), splash(m, half - x - .3), tap(m, .35, hose=None), gas(m, 2.3, tall=False, tint="#b9c2c4")
    growing(m, ("hibiscus", half + .44, -.85, 1.5, 1.45, .85), ("ixora", -half - .32, .5, 1.2, .7, .6), ("fern", half - .75, back - .3, .7, .5), ("wild", half + .3, -3.6, .9, .8, .6))


@model("sol_clapboard_cottage_{:02d}", (7,), dirt=.9)
def oldest(m, n):
    """The oldest house in the street, standing on piers of coral rock with a stone chimney behind. Its veranda goes round two sides, and the lady who was
    born in it has filled that with pots. Wooden shakes on top, tin over the veranda, and in front two windows down to the floor."""
    x0, x1, back, top, green = -3.5, 1.9, -2.5, 3.3, "#3c7a5c"
    look, shut, tall = dict(tint="#f4e4b8", high=top + .06, kind="wide"), dict(shutters="bahama", shade=green, pitch=.076), dict(shutters="louvre", shade=green, pitch=.115)
    lime, shakes = Worn("seam", "#e3ded0", streaks=1., rust=.2, under="haint"), roofs.Style("shake", tint="#f1ebe0", under="haint", age=.6, how=dict(step=.24, wide=(.18, .42)))
    under(m, [(x1, FRONT), (x0, FRONT), (x0, back), (x1, back)], rooms=((x0, back, x1, FRONT),), wide=.46)
    wall(m, (x1, FRONT), (x0, FRONT), [(1.1, .12, Window(.7, 2., "casement", panes=(1, 3), **tall)), (2.8, 0, Door(.95, 2.1, "louvre", green, transom=.3)),
                                       (4.44, .12, Window(.7, 2., "casement", panes=(1, 3), **tall))], weeds=0, age=.25, **look)
    wall(m, (x0, FRONT), (x0, back), [(1.5, .8, Window(.85, 1.3, **shut)), (4.1, .8, Window(.85, 1.3, **shut))], age=.8, **look)
    wall(m, (x0, back), (x1, back), [(1.1, .8, Window(.85, 1.3)), (4.2, 1., Window(.9, .95, "casement"))], age=.55, **look)
    wall(m, (x1, back), (x1, FRONT), [(1., 0, Door(.85, 2.05, "glass", green)), (3.3, .6, Window(.9, 1.5, **tall))], weeds=0, age=.25, **look)
    with m.at((x0 + x1) / 2, (FRONT + back) / 2, turn=90):
        slopes = hipped(m, FRONT - back, x1 - x0, top, 1.5, shakes, over=.3)
        rooftop.spread(m, slopes[0], "shake", ["vent"]), rooftop.spread(m, slopes[2], "shake", ["mess"])
    veranda_round(m, x0, x1, back, lime, green)
    her_pots(m, x0, x1)
    chimney(m, -1.15, back, top + 1.25)
    with m.along((x0, back), (x1, back)):
        drain(m, -.3, 5.65, top + .1 - .3 * .55, .25, over=.3, foot=.95), tap(m, 3.3, hose=None), gas(m, 4.95)
    cistern(m, x0 + .62, back - .62)
    with m.along((x0, FRONT), (x0, back)):
        meter(m, 2.8, 1.55, top=3.)
    with m.along((x1, back), (x1, FRONT)):          # the lamp on the long side, by her kitchen door
        fittings.coach_lantern(m, 1.74, 0, FLOOR + 1.95, .28, tint="black", plain=True)


def veranda_round(m, x0, x1, back, style, green, out=1.55, high=3.06, low=2.66):
    """A veranda along the front and down one side under a lower roof, mitred at its corner. Its steps to the yard are at the far end."""
    edge, side, line = FRONT + 1.3, x1 + 1.3, 1.18
    boards(m, x0, x1, edge, gap=(-1.5, -.3, 3.66), age=.6), porch.deck(m, x1, back, side, edge, FLOOR, age=.5)
    flight(m, 1.18, -.9, 3.66), flight(m, 1.14, x1 + .68, back, 180)
    f, s = FRONT + line, x1 + line
    spots = [(s, back + .1), (s, .3), (s, f), (.72, f), (-.3, f), (-1.5, f), (x0 + .1, f), (x0 + .1, FRONT)]
    gallery(m, spots, 2.5, steps=(4,), ends=(7,), post="chamfer", wide=.12, rail="vase", bracket="curve", size=.36, bright=green, pier=(.38, "coral", None), skirt="trellis")
    beam(m, "gloss", (x1, back + .1, 2.59), (s, back + .1, 2.59), .11, .18, tint="white")
    end = (x0 - .22, FRONT, high), (x0 - .22, FRONT + out, low)
    for p in ([(x1 + out, FRONT + out, low), end[1], end[0], (x1, FRONT, high)], [(x1 + out, back - .2, low), (x1 + out, FRONT + out, low), (x1, FRONT, high), (x1, back - .2, high)]):
        style.lay(m, p), roofs.fascia(m, p[0], p[1], .16, tint="white", **style.edge), roofs.tails(m, p[0], p[1], (high - low) / out, .3, tint=style.under, hips=99)
    hipcap(m, (x1 + out, FRONT + out, low), (x1, FRONT, high), roofs.normal([(0, 1, 0), (-1, 1, 0), (-1, 0, (high - low) / out)]), roofs.normal([(1, 0, 0), (1, 1, 0), (0, 1, (high - low) / out)]), style.tint)
    roofs.barge(m, end[1], end[0], style, -1, .14)
    with m.at(0, back - .2, turn=-90):          # the same board at the far end, where up the slope is towards the house
        roofs.barge(m, (0, x1 + out, low), (0, x1, high), style, 1, .14)


def her_pots(m, x0, x1):
    """Pots on the steps, pots along the rail, a basket, the rocker and the cat; and the bougainvillea that will have the roof off one day."""
    for x, y, z, plant in ((-.15, 3.8, FLOOR, "geranium"), (-1.72, 3.75, FLOOR, "fern"), (.45, 3.95, FLOOR, "geranium"), (1.55, 3.35, FLOOR, "snake"), (-3.1, 3.4, FLOOR, "areca"), (2.8, .7, FLOOR, "croton")):
        with m.at(x, y, z):
            gardens.potted(m, plant, plain=True)
    for x, y, z in ((-.44, 4.08, .156), (-1.36, 3.8, .328)):          # two small ones on the steps
        with m.at(x, y, z):
            gardens.potted(m, "geranium", wide=.2, high=.18, plain=True)
    gardens.hanging_basket(m, .2, 4.05, 2.52, plain=True)
    strew(m, ("rocker", -2.35, 3.6, 12), ("cat", -.35, 3.35, 200), ("chair_blue", 2.3, .1, 100))
    fittings.door_mat(m, -.9, 3.45, FLOOR)
    with m.along((x1, FRONT), (x0, FRONT)):
        fittings.house_number(m, 2.06, -.022, FLOOR + 1.75, "1", .15, kind="tile"), fittings.coach_lantern(m, 3.51, 0, FLOOR + 1.95, .28, tint="black")
    grown_over(m, x1 + 1.62, FRONT + 1.5)
    growing(m, ("jasmine", x0 - .36, .3, 1.6, 1.05, .7), ("fern", 1.3, 4.58, .6, .5), ("fern", -2.5, 4.6, .75, .5))


def grown_over(m, x, y, eave=2.72):
    """The bougainvillea: three old stems wound round each other out of one foot at the corner x, y, and from the eave up nothing but flowers, along the
    front and back over the roof."""
    t = np.linspace(0, 1, 9)[:, None]
    for k, to in enumerate(((-.06, -.04, eave), (.02, -.34, eave + .1), (-.56, -.02, eave + .05))):
        a = 2.1 * k + 5 * t
        wound = np.hstack([np.cos(a), np.sin(a), 0 * a]) * (.05 + .07 * np.sin(np.pi * t)) * (1 - t ** 3)
        plants.stalk(m, "bark", (x, y, -.1) + (np.array(to) + (0, 0, .1)) * t ** (1 + (to[0] < -.5)) * (1, 1, 0) + (0, 0, eave + .1) * t + wound, .05, .45, 5, .8)
    spill(m, [(x + .04, y + .02, 1.9), (x - .04, y - .02, 2.5), (x - .55, y - .12, 2.8), (x - 1.5, y - .3, 2.9), (x - 2.5, y - .42, 2.92)], .8, [.3, .45, .5, .4, .2], n=92)


def chimney(m, x, y, top):
    """A stack of coral rock built against the back wall, where the cooking was done before there was gas."""
    for z0, z1, wide, deep in ((LOW, 1.5, 1.25, .72), (1.5, top + .45, .72, .56)):
        box(m, "coral", (x - wide / 2, y - deep, z0), (x + wide / 2, y + .02, z1), bevel=0)
    for s in (-1, 1):          # its shoulders
        m.quads("coral", [[(x + s * .625, y - .72, 1.5), (x + s * .36, y - .56, 1.95), (x + s * .36, y, 1.95), (x + s * .625, y, 1.5)][::-s]])
    m.quads("coral", [[(x - .625, y - .72, 1.5), (x + .625, y - .72, 1.5), (x + .36, y - .56, 1.95), (x - .36, y - .56, 1.95)]])
    box(m, "cement", (x - .44, y - .64, top + .45), (x + .44, y + .1, top + .55), bevel=.015)
    for s in (-.26, .26):
        box(m, "coral", (x + s - .08, y - .5, top + .55), (x + s + .08, y - .06, top + .75), bevel=0)
    box(m, "cement", (x - .42, y - .62, top + .75), (x + .42, y + .08, top + .82), bevel=.015)


@model("sol_clapboard_cottage_{:02d}", (10,), dirt=.85)
def gardener(m, n):
    """A square house under a roof like a tent, with no more porch than a roof over the door and two benches. All the rest of the front is flower bed, and
    down the sunny side he grows cuttings under a net, which he sells."""
    x0, x1, back, top, door = -3.5, 2.6, -3., 2.95, "turquoise"
    mid, look, shut = (x0 + x1) / 2, dict(tint="#e8937c", high=top + .06), dict(shutters="bahama", shade="white", pitch=.07)
    sea = Worn("seam", "#9dbfb0", streaks=.8, rust=.3, under="white")
    under(m, [(x1, FRONT), (x0, FRONT), (x0, back), (x1, back)], rooms=((x0, back, x1, FRONT),))
    wall(m, (x1, FRONT), (x0, FRONT), [(1.05, .7, Window(1.15, 1.35, "casement", **shut)), (x1 + .9, 0, Door(.92, 2.06, "plank", door)), (5.35, .7, Window(.75, 1.35, **shut))], weeds=0, age=.4, **look)
    wall(m, (x0, FRONT), (x0, back), [(1.3, .8, Window(.8, 1.25, **shut)), (4.5, .8, Window(.8, 1.25, **shut))], age=.35, **look)
    wall(m, (x0, back), (x1, back), [(1.1, 1.1, Window(.6, .65, "jalousie")), (2.7, 0, Door(.82, 2., "glass", door)), (4.6, .9, Window(1.1, 1., "slider"))], **look)
    wall(m, (x1, back), (x1, FRONT), [(1.3, .8, Window(.8, 1.25, extra=cooler)), (4.3, .8, Window(.8, 1.25, **shut))], age=.8, **look)
    with m.at(mid, (FRONT + back) / 2):
        slopes = hipped(m, x1 - x0, FRONT - back, top, 1.95, sea, over=.45)
        rooftop.spread(m, slopes[2], "seam", ["vent", "patch"]), rooftop.spread(m, slopes[3], "seam", ["mess"])
        lathe(m, "seam", [(.11, top + 1.98), (.05, top + 2.1), (.07, top + 2.16), (.045, top + 2.23), (.01, top + 2.42), (0, top + 2.42)], seg=8, tint="white")
    portico(m, -.9, sea, k=1.95 / 3.05, eave=(FRONT + .45, top + .1 - .45 * 1.95 / 3.05))
    flowers(m, x0, x1)
    nursery(m, x1)
    yard_door(m, x0, x1, back, top)


def portico(m, x, style, k, eave, half=1.25, edge=4.4, z=2.58, rise=.86):
    """A small gabled roof over the door, run back into the big one, and under it a bench on either side to take your boots off on.
    k is the slope of the big roof and eave where it ends, as (y, z)."""
    l, steep = edge - .1, rise / half
    for a, b, y in ((x - half, x - .78, edge), (x + .78, x + half, edge), (x - .78, x + .78, 3.66)):
        porch.deck(m, a, FRONT, b, y, FLOOR, age=.5)
    flight(m, 1.54, x, 3.66)
    gallery(m, [(x + half, FRONT), (x + half, l), (x - half, l), (x - half, FRONT)], z - .16, steps=(1,), ends=(0, 3), post="boxed", wide=.14, rail="lattice", bracket="scroll", size=.3, bright="white",
            pier=(.32, "coral", None))
    ceiling(m, x - half, FRONT, x + half, l, z - .01)
    with m.at(x, (2.1 + edge) / 2, turn=90):
        roofs.gable(m, edge - 2.1, 2 * half, z, rise, style, over=.26, rake=.24)
    with m.along((x + half, l + .05), (x - half, l + .05)):
        scales(m, [(0, z + .02), (2 * half, z + .02), (2 * half, z + .07), (half, z + .07 + rise), (0, z + .07)], "#9fcfc4", wide=.15), fittings.house_number(m, half, -.006, z - .07, "19", .1, kind="tile")
    fittings.bulb(m, x, 3.8, z - .015, .034, .26, plain=True)
    peak, big = z + .1 + rise, np.array([0, k, 1.])
    for s in (-1, 1):          # the gutters where the small roof runs into the big one
        out = (peak - eave[1]) / steep
        foot, head = (x + s * out, *eave), (x, eave[0] - (peak - eave[1]) / k, peak)
        hollow(m, foot, head, ((unit(big), (s, 0, 0), .16), (unit([s * steep, 0, 1]), (0, 1, 0), .15)), style.tint)
        for y in (FRONT + .12, (FRONT + l) / 2):
            beam(m, "gloss", (x + s * (half - .4), y, FLOOR), (x + s * (half - .4), y, FLOOR + .43), .06, .06, bevel=0, end="none", tint="white")
        for j in range(3):
            beam(m, "gloss", (x + s * (half - .12 - .13 * j), FRONT + .03, FLOOR + .44), (x + s * (half - .12 - .13 * j), l - .05, FLOOR + .44), .12, .03, bevel=.004, tint="white", vary=.04)
    strew(m, ("boots", x + half - .24, 3.4, 60)), fittings.door_mat(m, x, 3.45, FLOOR)
    gardens.hanging_basket(m, x + half - .3, l - .3, z - .05, plant="periwinkle", plain=True)


def flowers(m, x0, x1):
    """The bed that takes the rest of the front, edged with coral stones, and what he was doing there when the coffee was ready."""
    for a, b, tall in ((x1 + .05, .48, ("croton", "hibiscus", "ixora")), (-2.28, x0 - .05, ("hibiscus", "croton"))):
        with m.along((a, FRONT + .02), (b, FRONT + .02)):
            gardens.bed(m, a - b, 1.05, "stones", tall, ("periwinkle", "ixora", "aloe"), high=.85, plain=True)
    with m.along((x1, 4.16), (x0, 4.16)):
        for z in (0, .5):
            beam(m, "bare", (1.1 - .3 + z * 1.2, -.02, -.1), (1.1 - .3 + z * 1.2, -.02, .8), .05, .04, bevel=0, tint="grey")
        painted_board(m, "SE VENDEN|MATAS", .95, .42, 1.1, .72, -.045, tint="white", ink="green", font="marker", lean=2)
    strew(m, ("spade", -2.42, 4.2, 20), ("wateringcan", .2, 4.4, 60), z=0)


def nursery(m, x):
    """Along the sunny side: a net on poles, a bench with cuttings, and the barrow."""
    tarpaulin(m, ((x + .02, 2.1, 2.42), (3.78, 2.1, 2.1), (3.78, -1.3, 2.05), (x + .02, -1.3, 2.42)), .06, "green", ties=((1, (3.9, 2.45, 0)), (2, (3.9, -1.65, 0))))
    for y in (2.08, -1.28):
        rod(m, "bare", (3.76, y, LOW), (3.76, y, 2.1), .03, 6, tint="grey")
    potting_bench(m, x + .36, .45, turn=90), wheelbarrow(m, x + .72, 2.75, turn=160)
    with m.at(x + .5, -.95):
        gardens.potted(m, "areca", plain=True)
    with m.along((x, -3.), (x, FRONT)):
        tap(m, 2.75, hose="green"), meter(m, .35, 1.55, top=2.75)


def yard_door(m, x0, x1, back, top):
    """Behind: the kitchen steps, rain saved in a drum because plants like it better, and a plank of seedlings in tins."""
    stoop(m, x0 + 2.7, back, wide=1.1, deep=.85, side=-1)
    with m.along((x0, back), (x1, back)):
        drain(m, -.45, x1 - x0 + .45, top + .1 - .45 * 1.95 / 3.05, 5.7, over=.45, butt="drum_plastic")
        gas(m, 4.5, n=2, tall=False)
        for s in (.45, 1.55):
            box(m, "cinder", (s - .1, -.4, 0), (s + .1, -.05, .38), bevel=0)
        beam(m, "dock", (.15, -.22, .4), (1.85, -.22, .4), .3, .04, bevel=.004)
        for k, kind in enumerate(("geranium", "croton", "aloe", "geranium", "fern")):
            with m.at(.33 + .33 * k, -.22, .42):
                gardens.potted(m, kind, "tin", wide=.19, high=.19, plain=True)
    with m.along((x0, FRONT), (x0, back)), m.at(2.25):
        plants.climber(m, 1.3, 2.3, "vine", .8, .12, lattice="white", plain=True)
    for k, (y, plant) in enumerate(((2.55, "ti"), (2.1, "fern"), (-.55, "croton"), (-2.5, "elephant"))):          # what he can't sell yet
        with m.at(x0 - .3 - .05 * (k % 2), y):
            gardens.potted(m, plant, ("tin", "clay")[k % 2], wide=.3, high=.28, plain=True)
    growing(m, ("areca", x0 + .05, back - .7, 1., 1.9))
