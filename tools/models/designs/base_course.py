"""The assault course of Merryweather's base, the low half: tyres, hurdles, the wall, the beams and the mud. Runners come from +y. Sizes, steps and holds are the
stand-ins' (kit_base.py); what is new is what ten years of boots have done to them. The high half is in base_course_high.py."""
import numpy as np

from parts import fittings, props, yard_fences
from parts.rocks import clouds
from parts.wear import patches, stain
from shop.colour import tint as light
from shop.letters import flat, lay, moved
from shop.order import model
from shop.solids import beam, box, floor, lathe, post, rod, tube

from . import base_bits as bits
from . import fights_round as rounds
from .base_bits import FIRE, PALE, WARN

SAND, DAMP = "#dfd9ca", "#a39a88"
TIMBER, OLD, FRESH, RUBBED = "#ece3d4", "#d9cfbf", "#f2cc94", "#fff9ee"          # timber as it has weathered, new, and polished by hands and trousers


def trodden(m, x, y, wide, deep, pits=(), high=.05, wet=0., stuff="sand"):
    """Sand that has been run through for years: it lies on the ground like a flat heap, with a hollow wherever everybody lands. pits are (x, y, reach)."""
    nx, ny = max(7, round(wide / .45)), max(7, round(deep / .45))
    a, b = np.meshgrid(np.linspace(-1, 1, nx), np.linspace(-1, 1, ny))
    edge = np.clip((1 - np.maximum(np.abs(a), np.abs(b)) ** 3) * 3., 0, 1)
    px, py = a * wide / 2 * (1 - .05 * b ** 2) + x, b * deep / 2 * (1 - .05 * a ** 2) + y
    lumps = clouds(np.stack([px.ravel(), py.ravel(), np.zeros(px.size)], -1), 1.1, int(m.rnd(0, 9))).reshape(px.shape)
    low = sum(np.exp(-((px - u) ** 2 + (py - v) ** 2) / (r * r)) for u, v, r in pits) if len(pits) else np.zeros(px.shape)
    z = -.05 + (.05 + high * (1. + .5 * lumps)) * edge - high * .75 * np.minimum(low, 1)
    shade = light(SAND) * (1 + .1 * lumps[..., None]) * (1 - np.clip(.35 * low + wet, 0, .7)[..., None]) + light(DAMP) * (.3 * np.clip(low, 0, 1))[..., None]
    m.grid(stuff, np.stack([px, py, np.maximum(z, -.05 * (edge < .2) + .004 * (edge >= .2))], -1), uv=np.stack([px, py], -1), tint=shade.reshape(-1, 3))


def bolt(m, x, y, z, way=(0, -1, 0), r=.026):
    """The head of a coach bolt on its washer."""
    p, w = np.array((x, y, z), float), np.array(way, float)
    rod(m, "iron", p, p + w * .006, r * 1.5, 8, tint="#9a948a"), rod(m, "iron", p, p + w * .022, r, 6, tint="#857c70")


def station(m, number, name, joke, x, y, turn=180, down=0.):
    """The obstacle's number on a stake, and what the instructor would say if he could be bothered to stand here."""
    with m.at(x, y, -down, turn=turn, lean=m.rnd(-4, 4)):
        post(m, "bare", 0, .04, -.3, 1.12, .07, tint=OLD, bevel=.006, end="t")
        box(m, "gloss", (-.24, -.016, .62), (.24, .006, 1.08), .004, tint="#56604a")
        flat(m, "gloss", [(WARN, moved(lay(str(number), "stencil", fit=(.2, .22)), -.11, .945)), (PALE, moved(lay(name, "army", fit=(.2, .07)), .1, .945)), (PALE, moved(lay(joke[0], "plain", fit=(.43, .055)), 0, .77)), (PALE, moved(lay(joke[1], "plain", fit=(.43, .055)), 0, .69))], -.0175)
        box(m, "gloss", (-.238, .0, .622), (.238, .0085, 1.078), 0, hide="k", tint=WARN)
        with m.at(turn=180):
            flat(m, "gloss", [("#2c2e2a", moved(lay("WRONG WAY", "army", fit=(.4, .1)), 0, .97))], -.01)


def lashed(m, x, y, z, n=4):
    """A log bound to the post behind it: the rope lies close round both, as the first sergeant wanted it."""
    a = np.linspace(.5, 1.5, 7) * np.pi
    ring = [(y + .108 * np.cos(t), z + .108 * np.sin(t)) for t in a] + [(y + .264, z - .1), (y + .264, z + .1)]
    for k in range(n):
        fittings.loop(m, "rope", [(x + (k - (n - 1) / 2) * .034, p, q) for p, q in ring], .015, 4, tint="#c9b48a")


def straps(m, x, y, z, r=.12, n=4):
    """Rope wound round a round bar."""
    for k in range(n):
        with m.at(x + (k - (n - 1) / 2) * .035, y, z, lean=90, tip=0):
            a = np.linspace(0, 2 * np.pi, 9)[:-1]
            fittings.loop(m, "rope", np.stack([r * np.cos(a), r * np.sin(a), 0 * a], -1), .015, 4, tint="#c9b48a")


# one: tyres ---------------------------------------------------------------------------------------------------

def tyre(m, x, y, z, r, wide, tint, wall=None, seg=18):
    """A lorry's tyre lying on its side: two beads, a shoulder, bars of tread, dust in all of it. wall is a paint once rolled over its upper side. 430 triangles."""
    h, hole = wide / 2, r * .56
    with m.at(x, y, z + h, turn=m.rnd(0, 360), tip=m.rnd(-2, 2), lean=m.rnd(-2, 2)):
        lathe(m, "iron", [(hole, -h * .8), (r * .9, -h), (r * .97, -h * .7), (r * .97, h * .7), (r * .9, h), (r * .72, h * .97)], seg=seg, limit=42, tint=tint)
        lathe(m, "gloss" if wall else "iron", [(r * .72, h * .97), (hole, h * .8)], seg=seg, limit=42, tint=wall or tint)
        lathe(m, "iron", [(hole, h * .8), (r * .8, h * .5), (r * .8, -h * .5), (hole, -h * .8)], seg=seg, limit=60, tint="#8a8173")
        for k in range(seg):
            a = 2 * np.pi * (k + .5) / seg
            with m.at(r * .985 * np.cos(a), r * .985 * np.sin(a), 0, turn=np.degrees(a)):
                box(m, "iron", (-.03, -.05, -h * .72), (.014, .05, h * .72), 0, hide="lb", tint=tint)


@model("cayo_mw_course_tyres_01", dirt=.5)
def tyres(m, n):
    """Twelve tyres in two rows, sunk a little, full of sand where feet go."""
    trodden(m, 0, 0, 4., 6.3, [(0, -2.9, .7), (0, 2.9, .7)], .045)
    for i in range(12):
        x, y = (-1 if i % 2 == 0 else 1) + m.rnd(-.05, .05), -3 + (i // 2 + .5) + m.rnd(-.03, .03)
        tyre(m, x, y, .012, .45, .228, m.pick(("#55514b", "#5f5b54", "#4b4843")), {0: WARN, 3: WARN, 4: WARN, 7: WARN, 8: WARN, 11: WARN}.get(i), seg=16)
        lathe(m, "sand", [(.37, .13), (.2, m.rnd(.13, .18)), (0, m.rnd(.11, .16))], x, y, .0, 8, limit=60, tint=DAMP if i in (2, 5, 6) else SAND)
    for s in (-1, 1):          # a cable through each row, pegged at its ends, since half of them went to the boathouse as fenders
        tube(m, "iron", [(s + .06, -3.05, .02), (s + .1, -2.95, .1), (s + .1, 2.95, .1), (s + .06, 3.05, .02)], .01, 4, tint="#8b857a")
        for y in (-3.05, 3.05):
            rod(m, "iron", (s + .06, y, -.2), (s + .06, y, .09), .016, 6, tint="#8b857a")
    station(m, 1, "TYRES", ("KNEES UP", "TWISTED ANKLES: TENT 2"), 1.85, 3.05, down=.14)


# two: hurdles -------------------------------------------------------------------------------------------------

@model("cayo_mw_course_hurdles_01", dirt=.5)
def hurdles(m, n):
    """Four logs, each higher than the one before, and a ditch in the sand on both sides of every one."""
    ys = [-4.5 + 9 * (i + .5) / 4 for i in range(4)]
    trodden(m, 0, 0, 6.1, 9.1, [(x, y + s * .55, .5) for y in ys for s in (-1, 1) for x in (-1.1, .2, 1.3)], .055)
    for i, y in enumerate(ys):
        top = 1.1 * (.6 + .13 * i)
        for s in (-1, 1):
            post(m, "bare", s * 2.9, y + .17, -.4, top + .1, .16, tint=m.pick((TIMBER, OLD)), bevel=.014, end="t")
            post(m, "gloss", s * 2.9, y + .17, top - .02, top + .104, .166, tint=WARN, bevel=.014, end="t")
            beam(m, "bare", (s * 2.9, y + .8, -.02), (s * 2.9, y + .25, top - .22), .1, .1, None, .006, tint=OLD)
            box(m, "bare", (s * 2.9 - .11, y - .1, -.3), (s * 2.9 + .11, y + .08, top - .19), .01, 1.5, hide="b", tint=OLD)
            lashed(m, s * 2.9, y, top - .092), bolt(m, s * 2.9, y - .1, top - .34)
        log(m, y, top - .092, fresh=i == 2, cracked=i == 1)
        with m.at(2.9, y - .1, top * .45):
            bits.lettered(m, f"{top * 100:.0f}", 0, 0, (.16, .1), PALE, "stencil", -.003)
    station(m, 2, "HURDLES", ("OVER, NOT AROUND", "WE CAN SEE YOU"), 3.3, 4.3)


def log(m, y, z, fresh=False, cracked=False):
    """One of the bars: a debarked trunk, paler where trousers slide over it. The second has cracked and wears a splint, the third is this year's."""
    rough, rubbed = (FRESH, "#f6e2b8") if fresh else (TIMBER, RUBBED)
    stops = [(-3., -1.75, rough, .092), (-1.75, 1.6, rubbed, .09), (1.6, 3., rough, .092)]
    for a, b, tint, r in stops:
        rod(m, "bare", (a, y, z), (b, y, z), r, 11, 1.5, tint=tint)
    for s in (-1, 1):
        rod(m, "gloss", (s * 2.42, y, z), (s * 2.55, y, z), .0945, 11, end="none", tint=WARN)
    if cracked:
        for dz in (-.06, .05):
            beam(m, "bare", (-.6, y - .1, z + dz), (.25, y - .1, z + dz), .07, .035, (0, -1, 0), .004, tint=FRESH)
        straps(m, -.45, y, z, .125, 3), straps(m, .1, y, z, .125, 3)


# three: the wall ----------------------------------------------------------------------------------------------

@model("cayo_mw_course_wall_01", dirt=.6)
def wall(m, n):
    """Two metres eighty of planks with a rope for those who need one. Boots have taken the paint off in two places and nowhere else."""
    trodden(m, 0, .12, 6.2, 2.25, [(-1.5, .75, .5), (1.5, .75, .5), (-.4, -.7, .6), (1.2, -.7, .5)], .05)
    for k in range(14):
        z, cut = -.02 + k * .2, m.rnd(-1.2, 1.2)
        for a, b in ((-3., cut), (cut, 3.)):
            box(m, "bare", (a + .003, -.05 + m.rnd(-.006, .006), z + .002), (b - .003, .115 + m.rnd(-.008, .008), z + .1985), .01, 1.5, tint=m.pick((TIMBER, OLD, "#c4b59b", FRESH if k == 6 and a < -2 else TIMBER)))
    box(m, "bare", (-3., -.12, 2.72), (3., .12, 2.8), .025, 1.5, tint=RUBBED)
    for x in (-2.7, 0, 2.7):
        post(m, "bare", x, -.14, -.4, 2.62, .18, tint=OLD, bevel=.012, end="t"), box(m, "bare", (x - .1, -.7, -.05), (x + .1, .7, .15), .012, 1.5, tint=OLD)
        beam(m, "bare", (x, -.66, .12), (x, -.18, 1.7), .1, .12, None, .008, tint=TIMBER)
        for z in (.3, 1.1, 1.9, 2.5):
            bolt(m, x, .123, z, (0, 1, 0))
        box(m, "steel", (x - .09, -.03, 2.63), (x + .09, .135, 2.81), .006, tint="#7d766b")
    flat(m, "gloss", [(PALE, moved(lay("AGAIN", "stencil", fit=(1.7, .55)), -1.35, 1.5))], -.0585)          # for whoever thinks that this was it
    painted_wall(m)
    for x in (-1.5, 1.5):
        climbing_rope(m, x)
    station(m, 3, "WALL", ("THE COMPANY BELIEVES", "IN YOU (UNINSURED)"), 3.3, .75)


def painted_wall(m):
    """A green dado that is worn through below the ropes, a white line at two metres, the number, and scuffs."""
    with m.at(0, .124, 0, turn=180):
        for a, b in ((-3., -2.05), (-.95, .9), (2.1, 3.)):
            for k in range(6):
                worn = 0 if a == -3. and k > 1 else m.rnd(0, .16)
                box(m, "gloss", (max(a + worn * (a > -3), -2.986), -.006, -.014 + k * .2), (min(b - worn * (b < 3), 2.986), .016, .174 + k * .2), 0, 1., hide="f", tint=m.pick(("#79816b", "#727a65", "#808872")))
            patches(m, "wallpaint", a, b, .0, 1.15, .3, -.0068, tint="#9d8f78", big=.8)
        box(m, "gloss", (-2.986, -.006, 1.98), (2.986, 0, 2.04), 0, 2., hide="f", tint=PALE)          # no further than the planks' round edges, or one sees it from behind
        flat(m, "gloss", [(PALE, moved(lay("3", "stencil", fit=(.6, .82)), 0, .66))], -.0085)
        bits.hazard(m, -2.99, 2.99, 2.64, .12, -.002)
        for x in (-1.5, 1.5):
            for _ in range(7):
                stain(m, "soot", x + m.rnd(-.4, .4), m.rnd(.9, 2.3), m.rnd(.1, .18), m.rnd(.22, .5), .8, -.011)


def climbing_rope(m, x):
    """A rope over the top through an iron eye, with knots for the feet and a whipped end."""
    y = .2
    tube(m, "iron", [(x - .05, .12, 2.58), (x - .05, .2, 2.58), (x + .05, .2, 2.58), (x + .05, .12, 2.58)], .012, 5, tint="#857c70")
    fittings.rope(m, [(x, y, 2.58), (x + .01, y + .01, 1.6), (x - .01, y + .02, .8), (x + .02, y + .03, .2)], .024, 7, tint="#d8c69c")
    for z in (2.52, 2.1, 1.65, 1.2, .75, .28):
        with m.at(x, y + .012, z):
            lathe(m, "rope", [(.02, -.05), (.046, -.022), (.046, .022), (.02, .05)], seg=7, limit=60, tint="#cbb78b")
    rod(m, "gloss", (x + .02, y + .03, .2), (x + .018, y + .03, .26), .028, 7, tint=FIRE)


# four: beams --------------------------------------------------------------------------------------------------

@model("cayo_mw_course_beams_01", dirt=.5)
def beams(m, n):
    """Three beams to walk, a hand's breadth wide to those who look down: one square, one a trunk, one that has been mended."""
    trodden(m, 0, 0, 6.1, 8.3, [(x + s * .5, y, .42) for x in (-2, 0, 2) for s in (-1, 1) for y in (-2.2, 1.4)], .05)
    for k, x in enumerate((-2, 0, 2)):
        for y in (-3.7, 0, 3.7):
            post(m, "bare", x, y, -.4, .6, .2, tint=OLD, bevel=.012, end="t")
            for s in (-1, 1):
                beam(m, "bare", (x + s * .5, y, .0), (x + s * .08, y, .5), .08, .1, None, .006, tint=OLD)
                box(m, "steel", (x + s * .124 - .005, y - .05, .5), (x + s * .124 + .005, y + .05, .78), 0, tint="#857c70"), bolt(m, x + s * .129, y, .7, (s, 0, 0), .02)
        if k == 1:
            rod(m, "bare", (x, -4, .7), (x, 4, .7), .118, 12, 1.5, tint=TIMBER), box(m, "bare", (x - .075, -3.6, .79), (x + .075, 3.6, .822), .012, 1.5, tint=RUBBED)
        else:
            squared(m, x, mended=k == 2)
        for s in (-1, 1):
            post(m, "gloss", x, s * 3.93, .597, .823, .247, .16, tint=WARN, bevel=.006)
            with m.at(x, s * 4.01, .71, turn=180 * (s > 0)):
                bits.lettered(m, "ABC"[k], 0, 0, (.14, .14), "#2c2e2a", "stencil", -.003)
    station(m, 4, "BEAMS", ("LOOK AHEAD", "NOT LIKE MANAGEMENT"), 3.05, 3.9)


def squared(m, x, mended):
    """A sawn beam, its edges rounded and its middle paler than its flanks; steel bands where it has split."""
    for a, b in ((-4., .9), (.9, 4.)):
        box(m, "bare", (x - .12, a, .6), (x + .12, b, .818), .018, 1.5, tint=FRESH if mended and a > 0 else TIMBER)
        box(m, "bare", (x - .088, a + .12, .8), (x + .088, b - .12, .8205), 0, 1.5, hide="b", tint=RUBBED)
    for y in (.72, 1.08) if mended else (-2., 2.1):
        box(m, "steel", (x - .126, y - .025, .594), (x + .126, y + .025, .826), 0, tint="#857c70")


# five: the mud ------------------------------------------------------------------------------------------------

@model("cayo_mw_course_crawl_01", dirt=.4)
def crawl(m, n):
    """Ten metres on the belly under wire, through a trench that is watered every morning. It has kept a boot, a cap and somebody's sleeve."""
    mud(m), lips(m)
    rows = [-5 + 10 * (i + .5) / 6 for i in range(6)]
    for y in rows:
        for x in (-3, -1.5, 0, 1.5, 3):
            stake(m, x + m.rnd(-.04, .04) * (abs(x) < 3), y, .6 if abs(x) == 3 else .52)
        yard_fences.barbed(m, [(x, y, .48) for x in (-3, -1.5, 0, 1.5, 3)], .015, thread=False)
    for x in (-3, -1.5, 0, 1.5, 3):
        yard_fences.barbed(m, [(x, y, .485) for y in rows], .02, thread=False)
    for a, b in zip(rows, rows[1:]):          # and crosswise, where somebody got through too easily
        k = m.pick((-3, -1.5, 0, 1.5))
        yard_fences.barbed(m, [(k, a, .47), (k + 1.5, b, .47)], .03, thread=False)
    lost(m, rows)
    station(m, 5, "CRAWL", ("HEAD DOWN", "THE WIRE IS REAL"), 3.25, 5.05)


def lost(m, rows):
    """What the trench has kept."""
    for x, y, tint in ((-.7, rows[1], "#5f6349"), (.95, rows[3], "#6f6148"), (-2.1, rows[4], "#5f6349")):          # a sleeve, a pocket, the seat of somebody's trousers
        foot = [(x + u, y + .012 + .02 * np.sin(u * 30), .48 - m.rnd(.1, .27)) for u in (-.13, -.05, .02, .08, .14)]
        net = [foot, [(p[0] * .96 + x * .04, y + .02 + m.rnd(-.01, .01), (p[2] + .49) / 2) for p in foot], [(p[0], y, .492) for p in foot]]
        m.both("canvas", net, tint=tint, thick=.002)
    with m.at(1.2, -2.3, .03, tip=70, turn=40):
        props.prop(m, "boots", 0, 0, 0, light=True)
    lathe(m, "canvas", [(.1, 0), (.1, .07), (.08, .1), (0, .11)], -.5, 3.1, .07, 10, limit=50, tint="#6c7257")


POOLS = ((-.72, -3.2, .8), (.74, -.6, .9), (-2.1, 1.6, .6), (.72, 3.3, .8), (2.15, -3.6, .6), (-.7, .9, .5))          # where water stands in a furrow: x, y, half its length


def mud(m):
    """Wet earth between banks of sand: furrows that elbows have ploughed, shining wherever water has just run off. The water lies level, and the mud draws its shore."""
    x, y = np.meshgrid(np.linspace(-2.8, 2.8, 31), np.linspace(-4.95, 4.95, 34))
    lumps = clouds(np.stack([x.ravel(), y.ravel(), np.zeros(x.size)], -1), .8, 4).reshape(x.shape)
    furrow = np.cos(x * 2 * np.pi / 1.45 + .5 * np.sin(y * .9))
    dug = sum(np.exp(-((x - u) / .3) ** 2 * 1.6 - ((y - v) / long) ** 2 * 1.6) for u, v, long in POOLS)
    z = .08 + .028 * furrow + .024 * lumps - .07 * np.minimum(dug, 1)
    z += (.026 - z) * np.clip((np.abs(y) - 4.3) / .3, 0, 1)          # level at both ends, where the sand closes over it
    wet = np.clip(.45 - furrow * .4 + dug * .5, 0, 1)[..., None]
    m.grid("cement", np.stack([x, y, z], -1), uv=np.stack([x, y], -1), tint=(light("#8b7760") * (1 - .55 * wet) * (1 + .2 * lumps[..., None])).reshape(-1, 3))
    for u, v, long in POOLS:
        floor(m, "gloss", [(u + .5 * np.cos(t), v + long * 1.35 * np.sin(t)) for t in np.linspace(0, 2 * np.pi, 11)[:-1]], .031, tint="#4d3f30")


def lips(m):
    """The earth that was dug out, thrown up on both sides under a skin of sand, and sandbags where it slides back in."""
    for s in (-1, 1):
        ys = np.linspace(-5, 5, 15)
        net = [[(s * (2.66 + .03 * np.sin(y * 3)), y, .01) for y in ys], [(s * (2.85 + .05 * np.sin(y * 2 + 1)), y, .15 + .04 * np.sin(y * 1.7 + s)) for y in ys], [(s * 3.15, y, .1) for y in ys], [(s * 3.4, y, -.04) for y in ys]]
        net = np.array(net)[:, ::-s]
        net[:, [0, -1], 2] = -.03          # the ends run out into the ground
        m.grid("sand", net, uv=net[..., 1::-1], tint=SAND)
        rounds.bags(m, [(s * 2.88, -4.6 + .5 * k, .1) for k in range(4)], 90, much=0)
        xs = np.linspace(-3.3, 3.3, 16)[::s]          # and a low lip at either end, over which the water does not run
        net = np.array([[(x, s * (out + .05 * np.sin(x * 2.3 + s)), up + .02 * np.sin(x * 3.1)) for x in xs] for out, up in ((4.6, -.03), (4.84, .135), (5., .1), (5.24, -.05))])
        net[:, [0, -1], 2] = -.05
        m.grid("sand", net, uv=net[..., :2], tint=SAND)


def stake(m, x, y, high):
    """An iron picket with three eyes, leaning as it was hammered."""
    lean = m.rnd(-.02, .02)
    rod(m, "iron", (x, y, -.3), (x + lean, y, high), .014, 5, tint="#7a5a45")
    tube(m, "iron", [(x + lean, y, .44), (x + lean + .035, y, .47), (x + lean, y, .5)], .006, 3, end="none", tint="#7a5a45")
