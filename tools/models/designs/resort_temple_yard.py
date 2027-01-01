"""The lagoon round the temple and its edge: lifeguards' chairs, islands of rock with palms, rings and air beds, and two stone serpents that spit."""

import numpy as np

from parts import beach, furniture, gardens, household_more, plants_more, pools, props, resort, rocks, signs
from parts.wear import stain
from shop.mesh import Model
from shop.solids import box, floor, lathe, panel, rod

from .resort_temple_slides import FANGS, head_shape, plates
from .resort_temple_water import spurt
from .resort_temple_plan import GROUND, HALF, HIGH, OCHRE, PALE, POOL, RED, RIM, STONE, TEAL, TIERS, WATER


def yard(m):
    lagoon(m), islands(m), edge(m), spouts(m), afloat(m), light(m)


def lagoon(m):
    e, p, c = HALF, POOL, 3.
    soft = [(p, -p + c), (p, p - c), (p - c, p), (-p + c, p), (-p, p - c), (-p, -p + c), (-p + c, -p), (p - c, -p)]
    pools.raised_pool(m, np.array(soft, float), high=RIM, level=RIM - WATER, rim=.36, coping="stone", tint="#e9dcc0", band="teal", inside="pooltiles", wet="#4fc7c4", deep=("#bff0e6", "#3aa5b5"), wall="stucco",
                      paint="#e6d3ad", ground="paving", gap=2.4, share=lambda q: np.clip((np.abs(q).max(1) - 14.) / 7., 0, 1), plain=True)
    floor(m, "paving", [(-e, -e), (e, -e), (e, e), (-e, e)], GROUND, cut=2., tint="#dccdaa")
    for a, b in (((e, -e), (e, e)), ((e, e), (-e, e)), ((-e, e), (-e, -e)), ((-e, -e), (e, -e))):
        with m.along(a, b):
            panel(m, "stone", [(0, -1.2), (2 * e, -1.2), (2 * e, GROUND), (0, GROUND)], cut=3., tint="#cfc0a0")


def heap(p):
    return rocks.ball(p, (0, 0, -.15), (2.1, 1.7, 1.)) + .32 * rocks.clouds(p, 1.3, 2)


def islands(m):
    """Three islands of real rock, which makes the temple look no better."""
    kit = Model("island", 5)
    rocks.sculpt(kit, heap, (-2.6, -2.3, -.1), (2.6, 2.3, 1.5), .13, 900, rocks.coast(), reach=.8, fine=1.5)
    for k, (x, y, t, h) in enumerate(((-17.4, 17.2, 20, 6.4), (17.6, 17., 200, 5.6), (17.5, -17.2, 95, 7.), (-17.3, -17.4, 310, 5.9))):
        m.place(kit, [(x, y, .2, t, 1.)])
        with m.at(x, y, .9):
            plants_more.palm(m, h, lean=(.9, .3), turn=t + 40), plants_more.palm(m, h * .72, lean=(-1.1, -.5), turn=t + 190, plain=True)
            gardens.tuft(m, "arrow", [(m.rnd(-1.2, 1.2), m.rnd(-1., 1.), -.1) for _ in range(9)], .55), gardens.tuft(m, "fern" if k % 2 else "tuft", [(m.rnd(-1.5, 1.5), m.rnd(-1.2, 1.2), -.25) for _ in range(8)], .5)


def edge(m):
    """On the border: two high chairs, towels, a bin, a shower that never stops, notices."""
    furniture.lifeguard_chair(m, 22.2, 9.6, GROUND, 90, 1.9, "white", RED, (RED, "white"))
    furniture.lifeguard_chair(m, -22.2, -8.4, GROUND, -90, 1.9, "white", RED, (OCHRE, "white"))
    resort.towel_rolls(m, 21., -22.35, GROUND)
    props.bins(m, -20.9, 22.35, GROUND, 180, light=True)
    beach.shower(m, -22.3, 20.2, GROUND, -90)
    with m.along((3.2, 22.35), (1.2, 22.35)):
        rod(m, "steel", (.3, .03, GROUND), (.3, .03, 1.9), .03, 6, tint="silver"), rod(m, "steel", (1.7, .03, GROUND), (1.7, .03, 1.9), .03, 6, tint="silver")
        with m.at(1., 0, 1.62):
            signs.lettered(m, (("NO DIVING - NO RUNNING", "block", "white", 0, .16, 1.7, .15), ("NO SACRIFICES", "heavy", "#ffd76a", 0, -.05, 1.6, .2), ("after 5 pm", "script", "white", 0, -.24, .8, .13)), 1.9, .72, tint="#1f5f7a", rim="white", thick=.03, back=True)
    rings(m, 22.52, -5.5), rings(m, -9.5, 22.52), rings(m, -6.2, -22.52)
    props.prop(m, "sign_wet", 4.6, 22.35, GROUND, 15, light=True), props.prop(m, "bucket", 5.3, 22.4, GROUND, 0, light=True)
    props.prop(m, "crate_plastic", 22.5, 11.3, GROUND, 20, light=True), props.prop(m, "lifejacket", 22.5, -4.4, GROUND, 80, light=True), props.prop(m, "chair_white", 2.9, -22.35, GROUND, 10, light=True)
    for k in range(14):
        x = m.rnd(-20, 20)
        household_more.sandals(m, *((x, 22.45) if k % 2 else (22.45, x)), GROUND + .002, m.rnd(0, 360), m.pick(("teal", "coral", "#e8b52e", "navy", "white")))
    for x, y, t, tint in ((7.1, 22.45, 88, "coral"), (-14.2, 22.45, 92, "#e8b52e"), (22.4, 3.1, 3, "aqua"), (-22.4, 9.4, 178, "#e77fa0")):
        towel(m, x, y, t, tint)
    for _ in range(26):
        x, y = m.rnd(-22.6, 22.6), m.pick((-22.5, 22.5))
        x, y = (x, y) if m.chance(.5) else (y, x)
        stain(m, m.pick(("blot", "moss", "mud")), x, y, m.rnd(.7, 1.2), m.rnd(.5, .8), .5, GROUND + .004, flat=True)


def rings(m, x, y):
    """Rings on a post, as one throws them, for whoever has paid for a wristband."""
    rod(m, "steel", (x, y, GROUND), (x, y, GROUND + 1.5), .045, 7, tint="white")
    box(m, "gloss", (x - .22, y - .22, GROUND), (x + .22, y + .22, GROUND + .05), bevel=.01, hide="b", tint=TEAL)
    for k in range(m.pick((3, 4, 5))):
        beach.swim_ring(m, x + m.rnd(-.07, .07), y + m.rnd(-.07, .07), GROUND + .15 + .2 * k, m.rnd(0, 360), .36, .1, (m.pick(("coral", "#e8b52e", "aqua", "#e77fa0")), "white"))


def towel(m, x, y, turn, tint):
    """A wet towel somebody will not find again."""
    with m.at(x, y, GROUND + .012, turn=turn):
        u, v = np.meshgrid(np.linspace(-.38, .38, 5), np.linspace(-.8, .8, 9), indexing="ij")
        m.grid("canvas", np.stack([u + .05 * np.sin(3 * v), v, .02 + .02 * np.sin(7 * u + 4 * v)], -1), tint=tint)
        m.grid("canvas", np.stack([u[:, 1:3] + .05 * np.sin(3 * v[:, 1:3]), v[:, 1:3], .027 + .02 * np.sin(7 * u[:, 1:3] + 4 * v[:, 1:3])], -1), tint="white")


def spouts(m):
    """Small heads on the lowest step that spit into the lagoon, two in front and two behind, beside the stairs."""
    kit = Model("spout", 9)
    rocks.sculpt(kit, small, (-.98, -.86, -.08), (.98, 1.18, 1.68), .045, 2400, stony, reach=.3, fine=3., both=("smooth", "smooth"), wide=.1)
    for a, b in FANGS:
        rod(kit, "smooth", np.multiply(a, LESS), np.multiply(b, LESS), .07, 6, taper=.15, tint="#d8cba8")
    kit.quads("dark", [[(.5, -.1, .12), (-.5, -.1, .12), (-.5, -.1, .95), (.5, -.1, .95)]], tint="#3a3027")           # the back of its throat, before the wall's signs
    r = TIERS[0]
    places = [(8.9, r + .25, 1.3, 0), (-7.4, r + .25, 1.3, 0), (r + .25, -8.5, 1.3, -90), (-r - .25, 7.8, 1.3, 90)]
    m.place(kit, places), m.place(kit, [(x, -16.9, .5, 180, 1.05) for x in (-1.75, 1.75)])
    for x, y, z, turn in places:
        with m.at(x, y, z, turn=turn):
            spurt(m, (0, .1, .3), 2.3, .3 + z - WATER)


LESS = .36


def small(p):
    """The big serpent a third as large, in stone, its throat closed behind."""
    return LESS * head_shape(p / LESS, 2.9)


def stony(s):
    """Stone that was painted once."""
    old, seam = np.clip(.5 + rocks.clouds(s.p, .4, 4), 0, 1)[:, None], (1 - plates(s.p / LESS))[:, None]
    c = np.array((.46, .35, .2)) * (1 - old * .6) + np.array((.1, .34, .3)) * old * .6
    eye = np.linalg.norm(np.column_stack([np.abs(s.p[:, 0]), s.p[:, 1:]]) / LESS - (1.5, .24, 2.98), axis=1) < .44
    c = np.where(eye[:, None], (.62, .2, .1), c * (1 - .45 * seam))
    return c * (1 - .7 * s.hollow[:, None]) + .05 * s.edge[:, None]


def afloat(m):
    for x, y, t, tints in ((11.4, 19.3, 20, ("coral", "white")), (-12.3, 18.2, 80, ("#e8b52e", "white")), (19.6, 3.2, 10, ("aqua", "white")), (-19.4, -3.6, 0, ("#e77fa0", "white"))):
        beach.swim_ring(m, x, y, WATER + .05, t, .5, .14, tints)
    beach.lilo(m, -18.9, 9.2, WATER + .02, 35, tints=("aqua", "white")), beach.lilo(m, 19.2, -9.4, WATER + .02, 120, tints=("coral", "#fbe3a0"))
    beach.beach_ball(m, -9.9, 19.9, WATER + .1)


def light(m):
    """Lamps under water round the foot of the temple, torches of glass on the second step, four floods."""
    r = TIERS[0] + .45
    pools.pool_lamps(m, [(21.7, 6, 90), (21.7, -6, 90), (-21.7, 6, -90), (-21.7, -6, -90), (-7, 21.7, 180), (7.8, 21.7, 180)], z=.2, r=.09, lights=False)
    for x, y, t in ((12., r + 1.4, 0), (-10.6, r + 1.4, 0), (r + 1.4, -2.8, -90), (-r - 1.4, -5.2, 90)):          # close to the wall, which is what they are for
        with m.at(x, y, 0, turn=t):
            uplight(m)
    for k in (1, 3):
        e, z = TIERS[k] - .55, HIGH * (k + 1)
        for x, y in ((e, e), (-e, e), (e, -e), (-e, -e)):
            torch(m, x, y, z, True)


def torch(m, x, y, z, real):
    """A bowl on a stepped foot with a flame of milk glass."""
    box(m, "ashlar", (x - .34, y - .34, z), (x + .34, y + .34, z + .4), bevel=.02, hide="b", tint=STONE), box(m, "smooth", (x - .24, y - .24, z + .4), (x + .24, y + .24, z + .75), bevel=.02, hide="b", tint=TEAL)
    lathe(m, "smooth", [(.16, .75), (.42, 1.), (.44, 1.1), (.32, 1.1), (0, .98)], x, y, z, 12, limit=60, tint=PALE)
    lathe(m, "lamp" if real else "led", [(.2, 1.02), (.27, 1.2), (.17, 1.5), (.0, 1.85)], x, y, z, 8, limit=80, tint="#ffae55")


def uplight(m):
    """A lamp as large as a football on a block in the water, a hood behind it that keeps it out of the bathers' eyes; its light is for the wall at -y."""
    box(m, "concrete", (-.34, -.26, .05), (.34, .3, WATER + .1), bevel=.02, hide="b", tint="#b9b2a2")
    lathe(m, "lamp", [(.24, 0), (.26, .1), (.19, .24), (0, .32)], 0, 0, WATER + .1, 10, limit=80, tint="#ffe3b0")
    a = np.radians(np.linspace(-20, 200, 9))                            # the hood, half a drum seen from both sides
    m.both("steel", np.array([[(.33 * np.cos(v), .05 + .33 * np.sin(v), z) for v in a] for z in (WATER + .1, WATER + .4)]), thick=.012, tint="#3f8f88")
