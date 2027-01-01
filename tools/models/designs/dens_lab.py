"""Inside the stash house: a front room where the men sleep, eat and count, and behind a curtain of plastic strips one long lab. It shows that work is done here,
by whom and how little they like it. It doesn't show how: nothing has a name on it, and the pipes go nowhere in particular.

A man walks from the door through the curtain to the middle of the lab, so x = 0 stays free, and so do the three places where the workers stand.
"""
import math

import numpy as np

from parts import cloth, furniture, furniture_light, lamps, props, rooms, signs_more, wear
from parts.household import coolbox, extinguisher, pail, pallet, plastic_crate
from shop.solids import beam, box, floor, lathe, panel, rod, tube

from . import dens_vault

LOW, HIGH, HALF, BACK, FRONT, PARTING = .6, 3.58, 5.75, -8.25, 5.65, 2.2
STEEL, PLASTIC = "#b9c0c2", "#dfe9e8"


def lab(m):
    shell(m), curtain(m), front_room(m)
    with m.at(0, 0, LOW):
        benches(m), vats(m), press(m), packing(m), around(m), underfoot(m), racks(m), racks(m, 3.0, -7.35)
    overhead(m)


# the rooms ----------------------------------------------------------------------------------------------------

def shell(m):
    """Old boards in front, painted ply and sheets of plastic in the lab, a floor of sheet vinyl taped over the old one."""
    floor(m, "varnish", [(-HALF, PARTING), (HALF, PARTING), (HALF, FRONT + .25), (-HALF, FRONT + .25)], LOW, cut=1.5, tint="#a88a68")
    floor(m, "smooth", [(-HALF, BACK), (HALF, BACK), (HALF, PARTING), (-HALF, PARTING)], LOW, cut=1.2, tint="#a9a895")
    floor(m, "paint", [(-HALF, BACK), (HALF, BACK), (HALF, FRONT), (-HALF, FRONT)], HIGH, cut=1.5, flip=True, tint="#c9c4b2")
    for a, b, tint in (((-HALF, BACK), (-HALF, PARTING), "#c4c9bd"), ((HALF, PARTING), (HALF, BACK), "#c4c9bd"), ((HALF, BACK), (-HALF, BACK), "#c4c9bd"), ((-HALF, PARTING), (-HALF, FRONT), "#b9a06c"), ((HALF, FRONT), (HALF, PARTING), "#b9a06c")):
        with m.along(a, b):
            long = math.dist(a, b)
            panel(m, "smooth", [(0, LOW), (long, LOW), (long, HIGH), (0, HIGH)], tint=tint, cut=1.1)
            box(m, "gloss", (0, -.02, LOW), (long, 0, LOW + .14), bevel=.004, cut=2., hide="lrf", tint="#8d8776")
    with m.along((-HALF, FRONT), (HALF, FRONT)):          # the street wall seen from inside, with its windows covered
        panel(m, "smooth", [(0, LOW), (11.5, LOW), (11.5, HIGH), (0, HIGH)], [(HALF - .6, LOW, HALF + .6, 2.8)], tint="#b9a06c", cut=1.1)
        for x in (1.72, 2.8, 8.7, 9.78):
            covered(m, x, 2.05)
    for a, b, spots in (((-HALF, BACK), (-HALF, PARTING), (4.1,)), ((HALF, PARTING), (HALF, BACK), (1.2, 7.1)), ((HALF, BACK), (-HALF, BACK), (7.8,))):
        with m.along(a, b):
            for x in spots:
                covered(m, x, 2.05)
    for y, turn in ((PARTING, 0), (PARTING + .12, 180)):          # the wall between, of bare studs and board
        with m.at(0, y, 0, turn=turn):
            panel(m, "smooth" if turn else "ply", [(-HALF, LOW), (HALF, LOW), (HALF, HIGH), (-HALF, HIGH)], [(-1, LOW, 1, 2.9)], tint="#b9a06c" if turn else "#c4ab84", cut=1.2)
    for x0, x1, z0, z1 in ((-1.05, -1, LOW, 2.95), (1, 1.05, LOW, 2.95), (-1, 1, 2.9, 2.95)):
        box(m, "bare", (x0, PARTING - .01, z0), (x1, PARTING + .13, z1), bevel=.003)


def covered(m, x, z, w=1.05, h=1.75):
    """A window from inside: foil or a flattened box, and tape round it."""
    foil = m.chance(.55)
    rows = [[(x + w * (u - .5), -.008 - m.rnd(0, .018) * foil, z + h * (v - .5)) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 11)]
    m.grid("chrome" if foil else "ply", rows, tint="#c9cdcc" if foil else "#b08a5c")
    for a, b in (((x - w / 2, z - h / 2), (x + w / 2, z - h / 2)), ((x - w / 2, z + h / 2), (x + w / 2, z + h / 2)), ((x - w / 2, z - h / 2), (x - w / 2, z + h / 2)), ((x + w / 2, z - h / 2), (x + w / 2, z + h / 2))):
        beam(m, "plastic", (a[0], -.03, a[1]), (b[0], -.03, b[1]), .055, .003, up=(0, -1, 0), bevel=0, tint="#8e9496")


def curtain(m):
    """Strips of soft plastic as in a cold store, tied back on one side by the last man who carried something through."""
    rod(m, "zinc", (-1, PARTING + .06, 2.86), (1, PARTING + .06, 2.86), .018, 6)
    for k in range(9):
        x = -.93 + .115 * k if k < 5 else .5 + .13 * (k - 5)
        rows = [[(x + s * .085 + m.rnd(-.004, .004), PARTING + .06 + .02 * math.sin(k * 2 + t * 4) + .012 * (k % 2), 2.86 - 2.2 * t) for s in (-1, 0, 1)] for t in np.linspace(0, 1, 7)]
        m.grid("milky", rows[::-1], tint=PLASTIC, fade=.5)


def hung_sheet(m, a, b, z0=LOW + .05, z1=HIGH - .05, folds=14):
    """Builder's plastic from the ceiling to the floor between a and b."""
    (x0, y0), (x1, y1) = a, b
    n = np.array([y1 - y0, x0 - x1]) / math.dist(a, b)
    t = np.linspace(0, 1, 2 * folds + 1)
    wave = .035 * np.sin(t * folds * math.pi) + .02 * np.sin(t * 9)
    rows = [[(x0 + (x1 - x0) * u + n[0] * w * f, y0 + (y1 - y0) * u + n[1] * w * f, z) for u, w in zip(t, wave)] for z, f in ((z0, 1.3), ((z0 + z1) / 2, 1.), (z1, .5))]
    m.grid("milky", rows, tint=PLASTIC, fade=.42)


# the front room -----------------------------------------------------------------------------------------------

def front_room(m):
    """A sofa, a mattress, one table where the money is counted, and the television that has been on since spring."""
    with m.at(0, 0, LOW):
        rooms.sofa(m, -4.9, 4.2, 1.9, "#6a6f58", 90), furniture_light.table(m, -3.7, 4.2, 0, .9, .55, .42, 90, "#6b4a30")
        for dx, dy in ((-.1, .1), (.1, -.15), (.05, .25)):
            lathe(m, "chrome", [(.03, .42), (.033, .43), (.033, .53), (.026, .542), (0, .54)], -3.7 + dx, 4.2 + dy, seg=8, tint=m.pick(("#b33a2c", "#2f5f8a", "#c9a23a")))
        box(m, "smooth", (-3.95, 4.3, .42), (-3.65, 4.6, .46), bevel=.004, tint="#d8cdb4")
        mattress(m, -4.6, 2.85), cash_table(m, 3.6, 4.0)
        box(m, "plastic", (5.2, 4.9, .55), (5.28, 5.6 - .2, 1.2), bevel=.01, tint="charcoal")
        props.prop(m, "fan", 2.0, 5.1, 0, 200, light=True), coolbox(m, 2.2, 2.75, 0, 8, "#a33a30")
        for k in range(4):
            props.prop(m, "carton", 4.9 + .1 * (k % 2), 2.75 + .1 * k % .2, .36 * k, m.rnd(-9, 9), light=True)
        coats(m), squalor(m)
    lamps.tube_light(m, 1.8, 4., HIGH - .02, 1.2, 90)


def squalor(m):
    """Three men and no mother: boxes of food, clothes on the floor, a calendar that stopped in March, a set of weights, a rug that somebody's aunt gave them."""
    furniture.rug(m, -2.7, 4.3, 0, 2.3, 1.6, 90, "kilim")
    for k in range(7):
        with m.at(-3.0 + m.rnd(-.9, 1.5), 3.3 + m.rnd(-.3, 1.8), .012, turn=m.rnd(0, 360)):
            box(m, "smooth", (-.16, -.16, 0), (.16, .16, .04), bevel=.004, tint=m.pick(("#d8cdb4", "#c9b48c", "#e6e2d6")))
    for x, y, tint in ((-1.9, 3.1, "#6b3f3a"), (-3.0, 5.3, "#3f4f66"), (-2.3, 5.0, "#8a8878")):
        rows = [[(x + .3 * u, y + .22 * v, .03 + .09 * max(0, math.sin(u * 4 + v * 3) * math.cos(v * 5)) * (1 - u * u)) for u in np.linspace(-1, 1, 9)] for v in np.linspace(-1, 1, 8)]
        m.grid("canvas", rows, tint=tint)
    with m.along((HALF, FRONT), (HALF, PARTING)):
        signs_more.notice(m, "poster_marlin", .9, 1.75, .5), signs_more.notice(m, "poster_music", 2.4, 1.6, .5)
    with m.along((-HALF, PARTING), (-HALF, FRONT)):
        signs_more.notice(m, "poster_domino", 2.2, 1.75, .55)
    for x in (4.6, 5.0):
        with m.facing((x, 3., .17), (0, 1, 0), (0, 0, 1)):
            lathe(m, "iron", [(0, -.03), (.17, -.03), (.17, .03), (0, .03)], seg=14, tint="#2f3133")
    rod(m, "chrome", (4.4, 3.0, .17), (5.2, 3.0, .17), .014, 6)


def mattress(m, x, y):
    """On the floor, with a blanket kicked to its foot."""
    cloth.cushion(m, x, y, .0, 1.95, .95, .2, tint="#cfc8b8", plain=True)
    cloth.cushion(m, x - .72, y, .17, .4, .62, .13, tint="#a9b6bd", plain=True)
    rows = [[(x + .25 + .7 * u, y - .46 + .92 * v, .215 + .035 * math.sin(u * 9 + v * 4) + .03 * math.cos(v * 11)) for u in np.linspace(0, 1, 9)] for v in np.linspace(0, 1, 8)]
    m.both("canvas", rows, tint="#4f5c6a")


def cash_table(m, x, y):
    """Bundles in rows, a machine that counts, rubber bands, a kitchen scale, a pistol nobody hides."""
    furniture_light.table(m, x, y, 0, 1.5, .85, .76, 0, "#7d5a3a")
    for k in range(15):
        dens_vault.bundle(m, x - .6 + .17 * (k % 5), y - .25 + .1 * (k // 5), .76, 90 + m.rnd(-5, 5), 1 + (k * 7) % 4)
    box(m, "plastic", (x + .32, y - .2, .76), (x + .62, y + .06, .98), bevel=.02, tint="#d3d4cf"), box(m, "led", (x + .38, y - .206, .9), (x + .52, y - .2, .95), bevel=0, tint="#9fe3b0")
    for s in (-.6, .25):
        furniture_light.chair(m, x + s, y + .75, 0, 180 + m.rnd(-20, 20), "#8d8776")
    box(m, "iron", (x + .1, y + .18, .762), (x + .28, y + .205, .79), bevel=.003, tint="#2c2d2e"), box(m, "iron", (x + .1, y + .1, .762), (x + .14, y + .19, .788), bevel=.003, tint="#2c2d2e")
    rooms.pendant(m, x, y, 1.75, .9, .2, "#3c5a4a")


def coats(m):
    """White suits and masks on nails beside the curtain."""
    for k, x in enumerate((-2.6, -2.1, 1.6)):
        with m.at(x, PARTING + .12, 0, turn=180):
            rows = [[(w * u, -.05 - .07 * (1 - u * u) - .02 * math.sin(5 * u + k), z) for u in np.linspace(-1, 1, 9)] for z, w in ((.55, .2), (.9, .21), (1.25, .2), (1.5, .24), (1.62, .1))]
            m.both("canvas", rows, tint="#e4e6e2")
            mask(m, .02 * k, -.15, 1.6)


def mask(m, x, y, z, tint="#3f4446"):
    """A rubber mask with two round filters."""
    with m.at(x, y, z, size=1.):
        lathe(m, "rubber", [(0, -.07), (.05, -.06), (.068, -.01), (.05, .05), (0, .07)], seg=10, tint=tint)
        for s in (-1, 1):
            rod(m, "plastic", (s * .035, -.03, -.03), (s * .085, -.075, -.045), .036, 10, tint=m.pick(("#b5506a", "#d0a23a")))


# the lab ------------------------------------------------------------------------------------------------------

def benches(m):
    """Steel tables end to end down the left side, and everything on them that can be rinsed."""
    for k in range(3):
        y0 = -7.6 + 2.5 * k
        box(m, "chrome", (-5.68, y0, .86), (-4.85, y0 + 2.42, .9), bevel=.006, cut=1.3, tint=STEEL), box(m, "steel", (-5.6, y0 + .06, .28), (-4.92, y0 + 2.36, .3), bevel=0, tint="#8d9496")
        for x in (-5.62, -4.91):
            for y in (y0 + .08, y0 + 2.34):
                rod(m, "steel", (x, y, 0), (x, y, .86), .02, 6, tint="#9aa2a4")
        for j in range(3):
            m.pick((trays, glassware, jars))(m, -5.25, y0 + .42 + .8 * j)
        for j in range(3):
            m.pick((tub, carboy, tub))(m, -5.25, y0 + .5 + .75 * j, .3)


def trays(m, x, y):
    """Three shallow trays, each with something white that has been raked."""
    for k in range(3):
        with m.at(x + .04 * k, y, .9 + .055 * k, turn=m.rnd(-4, 4)):
            box(m, "chrome", (-.28, -.2, 0), (.28, .2, .012), bevel=0, tint=STEEL)
            for lo, hi in (((-.28, -.2, 0), (-.27, .2, .045)), ((.27, -.2, 0), (.28, .2, .045)), ((-.27, -.2, 0), (.27, -.19, .045)), ((-.27, .19, 0), (.27, .2, .045))):
                box(m, "chrome", lo, hi, bevel=0, tint=STEEL)
    rows = [[(x + .08 + .25 * u, y + .17 * v, 1.028 + .01 * math.sin(u * 14) + .008 * math.sin(v * 9)) for u in np.linspace(-1, 1, 15)] for v in np.linspace(-1, 1, 7)]
    m.grid("smooth", rows, tint="#f2f1ea")


def glassware(m, x, y):
    """Flasks with something amber in them, and a rack."""
    for k in range(4):
        fx, fy, s = x + m.rnd(-.2, .2), y - .3 + .2 * k, m.rnd(.8, 1.25)
        with m.at(fx, fy, .902, size=s):
            lathe(m, "gloss", [(0, .004), (.06, .004), (.062, .02), (.045, .07), (0, .07)], seg=12, tint=m.pick(("#b98a3c", "#d8cfae", "#7f9a8c")))
            lathe(m, "glass", [(.068, 0), (.07, .02), (.02, .15), (.02, .21), (.026, .215)], seg=12, tint=(.8, .88, .86), fade=.35)


def jars(m, x, y):
    """Plain white tubs with lids, and a scoop left on one."""
    for k in range(6):
        jx, jy = x - .18 + .2 * (k % 3), y - .12 + .22 * (k // 3)
        lathe(m, "plastic", [(0, .9), (.07, .9), (.072, 1.07), (.078, 1.07), (.078, 1.1), (0, 1.1)], jx, jy, seg=12, tint=m.pick(("#e9e7de", "#dfe2df", "#d3dbe0")))
    rod(m, "chrome", (x - .05, y, 1.115), (x + .18, y + .1, 1.12), .008, 5, tint=STEEL)


def tub(m, x, y, z):
    pail(m, x, y, z, m.rnd(0, 360), m.pick(("#e4dfd0", "#3f6f8f", "#e4dfd0")))


def carboy(m, x, y, z):
    """A big bottle of milky plastic, half full."""
    lathe(m, "plastic", [(0, z), (.14, z), (.15, z + .02), (.15, z + .32), (.1, z + .4), (.035, z + .43), (.035, z + .48), (0, z + .48)], x, y, seg=14, tint="#cfd6d2")


def drum(m, x, y, z=0., tint="#2f5f93", high=.9, r=.28):
    """A plastic drum: two hoops, a lid with a rim, two bungs. 180 triangles."""
    lathe(m, "plastic", [(r - .02, 0), (r, .03), (r, high * .32), (r + .015, high * .34), (r, high * .36), (r, high * .64), (r + .015, high * .66), (r, high * .68), (r, high - .04), (r - .015, high), (r - .03, high), (r - .03, high - .025), (0, high - .025)], x, y, z, 16, limit=50, tint=tint)
    for s in (-1, 1):
        lathe(m, "plastic", [(.035, high - .025), (.035, high - .004), (0, high - .004)], x + s * r * .6, y, z, 8, tint="#d8d4c8")


def vats(m):
    """Along the right: a closed vat on legs with a motor on its lid, two open tanks, and hoses between all of it that lie where they fell."""
    x, y = 4.75, -3.
    lathe(m, "chrome", [(0, .42), (.3, .45), (.62, .62), (.66, .7), (.66, 1.75), (.69, 1.76), (.69, 1.8), (.6, 1.86), (.25, 1.95), (0, 1.96)], x, y, seg=26, limit=40, tint=STEEL)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        rod(m, "steel", (x + .5 * math.cos(a), y + .5 * math.sin(a), 0), (x + .5 * math.cos(a), y + .5 * math.sin(a), .6), .03, 7, tint="#8d9496")
    lathe(m, "steel", [(.14, 1.95), (.14, 2.3), (.1, 2.34), (0, 2.34)], x, y, seg=14, tint="#3f6f8f"), rod(m, "steel", (x - .28, y + .1, 1.9), (x - .28, y + .1, 2.1), .07, 10, tint=STEEL)
    for z in (.9, 1.3):
        lathe(m, "steel", [(.655, z - .02), (.675, z), (.655, z + .02)], x, y, seg=26, tint="#8d9496")
    dial(m, x - .67, y, 1.5)
    for k, (ty, tint) in enumerate(((-4.9, "#d9dcd6"), (-6.5, "#d9dcd6"), (-.9, "#39566b"))):
        lathe(m, "plastic", [(.58, 0), (.62, .03), (.66, 1.05), (.7, 1.06), (.7, 1.1), (.63, 1.1), (.6, .7), (0, .7)], 4.85, ty, seg=24, limit=40, tint=tint)
        lathe(m, "gloss", [(.605, .78), (0, .78)], 4.85, ty, seg=24, tint=("#c9c3a2", "#9a8c5a", "#5d6a5c")[k])
    for a, b, lift, tint in (((4.5, -2.9, 2.1), (4.7, -4.6, 1.15), .5, "#4a7a4c"), ((4.3, -3.4, .6), (4.4, -6.2, 1.12), -.45, "#b5452f"), ((4.6, -2.6, .7), (4.6, -1.2, 1.15), -.5, "#c9c5b4")):
        p, q = np.array(a), np.array(b)
        tube(m, "rubber", [p + (q - p) * t + (-.35 * math.sin(math.pi * t), 0, lift * math.sin(math.pi * t)) for t in np.linspace(0, 1, 12)], .025, 6, tint=tint)
    for k, (dx, dy) in enumerate(((3.55, -7.7), (4.2, -7.75), (4.85, -7.7), (5.4, -7.6), (3.9, -7.1), (5.3, .9), (4.7, 1.5), (5.35, 1.65))):
        drum(m, dx, dy, 0, "#2f5f93" if k % 3 else "#a8a598")
    drum(m, 4.9, -7.65, .9)


def dial(m, x, y, z):
    """A round gauge that looks at the room."""
    with m.facing((x, y, z), (0, -1, 0), (0, 0, 1)):
        lathe(m, "steel", [(.075, -.03), (.08, .03), (.07, .035), (.07, .028), (0, .028)], seg=14, tint="#3b3f41"), lathe(m, "smooth", [(.068, .03), (0, .03)], seg=14, tint="#f1efe6")
        rod(m, "plastic", (-.01, -.01, .034), (.035, .04, .034), .004, 4, end="none", tint="#b3261e")


def press(m, x=.95, y=-3.3):
    """A workshop press: two columns, a beam, a jack, and under it a square steel mould."""
    for s in (-1, 1):
        box(m, "steel", (x + s * .4 - .05, y - .06, 0), (x + s * .4 + .05, y + .06, 1.75), bevel=.008, tint="#a8462f"), box(m, "steel", (x + s * .4 - .07, y - .36, 0), (x + s * .4 + .07, y + .36, .07), bevel=.008, tint="#a8462f")
    for z in (.72, 1.62):
        for dy in (-.075, .075):
            box(m, "steel", (x - .46, y + dy - .015, z), (x + .46, y + dy + .015, z + .16), bevel=.005, tint="#a8462f")
    lathe(m, "steel", [(.075, 1.28), (.085, 1.3), (.085, 1.6), (0, 1.62)], x, y, seg=14, tint="#3f4446"), rod(m, "chrome", (x, y, 1.05), (x, y, 1.3), .04, 10, tint="#dfe4e5")
    box(m, "steel", (x - .16, y - .12, .88), (x + .16, y + .12, 1.06), bevel=.01, tint="#8d9496"), rod(m, "steel", (x + .09, y - .05, 1.4), (x + .42, y - .42, 1.62), .014, 6, tint="#3f4446")


def packing(m, x=.9, y=-5.3):
    """A table of ply on trestles, with parcels in brown tape, a roll of film, two scales and a bin of cut-offs."""
    box(m, "ply", (x - 1., y - .55, .82), (x + 1., y + .55, .85), bevel=.004)
    for s in (-.8, .8):
        for dy in (-.45, .45):
            beam(m, "bare", (x + s, y + dy, 0), (x + s * .93, y + dy * .6, .82), .07, .045, bevel=.004)
        beam(m, "bare", (x + s * .94, y - .5, .79), (x + s * .94, y + .5, .79), .045, .07, bevel=.004)
    for k in range(17):
        with m.at(x - .82 + .27 * (k % 4), y - .36 + .19 * ((k // 4) % 3), .85 + .075 * (k // 12), turn=m.rnd(-3, 3)):
            box(m, "gloss", (-.12, -.08, 0), (.12, .08, .07), bevel=.012, tint=m.pick(("#b98f5c", "#b98f5c", "#a37a4a", "#d8d4c8")), vary=.06)
    for k, dx in enumerate((.45, .78)):
        box(m, "plastic", (x + dx - .13, y - .1, .85), (x + dx + .13, y + .16, .9), bevel=.01, tint="#3a3d3f"), box(m, "chrome", (x + dx - .11, y - .02, .9), (x + dx + .11, y + .14, .915), bevel=.004, tint=STEEL)
        box(m, "led", (x + dx - .06, y - .104, .865), (x + dx + .06, y - .1, .89), bevel=0, tint="#8fd0a0" if k else "#e0694a")
    with m.at(x + .6, y + .4, .9, tip=90):
        lathe(m, "gloss", [(0, -.22), (.05, -.22), (.05, .22), (0, .22)], seg=12, tint="#d9e2e0")
    for k in range(3):
        plastic_crate(m, x - .7 + .62 * k, y - .05, .0, 4 * k, ("#3f6f8f", "#a33a30", "#3f6f8f")[k])


def around(m):
    """What stands about: pallets with sacks, fans, a fire extinguisher, boots, and a radio tied to a pipe."""
    pallet(m, -2.6, -7.5), pallet(m, -2.6, -7.5, .14)
    for k in range(7):
        cloth.sack(m, -3. + .55 * (k % 2) + m.rnd(-.03, .03), -7.72 + .4 * (k // 2 % 2), .28 + .15 * (k // 4 + k // 6), .62, .42, .17, m.rnd(-6, 6) + 90 * (k // 4), "#d8d4c6", "plain", plain=True)
    props.prop(m, "fan", -3.1, 1.5, 0, 150, light=True), props.prop(m, "handtruck", 2.4, 1.7, 0, 20), props.prop(m, "boots", -4.9, 1.5, 0, 70), props.prop(m, "stepladder", 2.1, -7.7, 0, 15, light=True)
    with m.at(-1.7, PARTING, 0):
        for k in range(3):
            mask(m, .28 * k, -.09, 1.62)
            rod(m, "iron", (.28 * k, 0, 1.72), (.28 * k, -.06, 1.72), .006, 4)
    with m.at(3.3, PARTING):
        extinguisher(m, 0, 0, 1.)


def underfoot(m):
    """What lies on the floor: cables in one fat bunch with tape over it, a hose, puddles, footprints of white, a gutter with a grating down the middle."""
    for k in range(4):
        t = np.linspace(0, 1, 18)
        pts = np.stack([-4.6 + 5.2 * t ** 1.3, -7.9 + 3.4 * np.sin(t * 2.2) ** 2 - 1. * t ** 2 + .035 * k * np.sin(t * 9 + k), .018 + .012 * (k % 2) * np.sin(t * 20) ** 2], -1)
        tube(m, "rubber", pts, .012, 4, end="none", tint=("#2b2b2b", "#c9742c", "#2b2b2b", "#3a5a7a")[k])
    a = np.linspace(0, 5.5 * math.pi, 46)
    tube(m, "rubber", [(3.0 + (.24 + .012 * t) * math.cos(t), .9 + (.24 + .012 * t) * math.sin(t), .03 + .006 * t) for t in a] + [(3.6, -.1, .02), (4.3, -.6, .02)], .02, 6, tint="#4a7a4c")
    box(m, "tread", (2.3, -7.9, .001), (2.6, 1.9, .012), bevel=0, cut=1.2, tint="#5d6264")
    for x, y, w, kind in ((3.2, -2.2, 1.6, "blot"), (-3.9, -5.4, 1.2, "blot"), (1.4, -4.4, 1.3, "blot"), (-.6, .8, 1.5, "blot"), (2.9, -5.6, 1.4, "blot")):
        wear.stain(m, kind, x, y, w, w * .8, .5, y=.002, flat=True)


def racks(m, x=-2.35, y=-.75):
    """A baker's rack on castors, full of trays, parked where it can be pushed under the lamps."""
    for sx in (-.3, .3):
        for sy in (-.25, .25):
            rod(m, "chrome", (x + sx, y + sy, .1), (x + sx, y + sy, 1.72), .014, 6, tint=STEEL), lathe(m, "rubber", [(0, 0), (.045, 0), (.05, .05), (.045, .1), (0, .1)], x + sx, y + sy, seg=8, tint="#2b2b2b")
    for k in range(9):
        z = .24 + .17 * k
        for sx in (-.3, .3):
            box(m, "chrome", (x + sx - .01, y - .25, z - .02), (x + sx + .01, y + .25, z), bevel=0, tint=STEEL)
        if k not in (3, 7):
            box(m, "chrome", (x - .28, y - .24, z), (x + .28, y + .24, z + .012), bevel=0, tint=STEEL), box(m, "smooth", (x - .25, y - .21, z + .012), (x + .25, y + .21, z + .03), bevel=.006, hide="b", tint="#ecebe2")
            box(m, "chrome", (x - .28, y - .25, z), (x + .28, y - .24, z + .045), bevel=0, tint=STEEL), box(m, "chrome", (x - .28, y + .24, z), (x + .28, y + .25, z + .045), bevel=0, tint=STEEL)


def overhead(m):
    """Heat lamps over the trays, cold tubes over the rest, the silver duct along the back wall and up, and sheets of plastic from the ceiling."""
    line = [(-4.9, -7.35, 3.2)] + [(-4.9 + .25 * k, -7.35, 3.2) for k in range(1, 38)] + [(4.6, -7.3, 3.28), (4.7, -7.2, HIGH + .02)]
    tube(m, "chrome", line, np.array([.2 if k % 2 else .188 for k in range(len(line))]), 12, tint="#d3d8d9")
    for x in (-3.5, -1., 1.5, 3.8):
        rod(m, "zinc", (x, -7.35, 3.38), (x, -7.35, HIGH), .006, 4, end="none")
    for k, y in enumerate((-6.9, -5.2, -3.6, -1.9)):
        rooms.pendant(m, -5.25, y, 1.85 + LOW, HIGH - 2.45 - .2, .16, "#9aa2a4", lights=k in (1, 3))
    for x, y in ((.9, -5.3), (2.4, -1.6)):
        lamps.tube_light(m, x, y, HIGH - .02, 1.5, 0 if y < -3 else 90)
    hung_sheet(m, (3.55, -1.9), (3.55, -7.)), hung_sheet(m, (-4.3, -.1), (-5.72, -.1))
