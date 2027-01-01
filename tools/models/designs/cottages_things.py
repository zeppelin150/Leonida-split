"""What the people of the cottages own that no shared part has: a sewing machine, a bicycle, shells on a rail, a fridge gone to rust. Each is drawn about
its own foot with its front to +y or, if it hangs on a wall, in the wall's frame: x along, z up, outside is -y."""
import math

import numpy as np

from parts import cloth, gardens, plants, wear
from parts.fittings import bend, bolts, hang, hoop
from shop import letters
from shop.solids import beam, box, lathe, rod, tube

PINE = "#d6b885"          # timber straight from the yard; the stuff called ply is the dark kind


# on porches ---------------------------------------------------------------------------------------------------

def sewing_machine(m, x=0., y=0., z=0., turn=0., work="magenta"):
    """An old treadle machine on its iron table, a hem under the needle. 600 triangles."""
    look = dict(tint="black")
    with m.at(x, y, z, turn=turn):
        box(m, "varnish", (-.46, -.22, .7), (.46, .22, .735), bevel=.006, tint="tan")
        for s in (-1, 1):
            for a, b in (((s * .36, -.18, .02), (s * .33, .16, .7)), ((s * .36, .18, .02), (s * .33, -.16, .7)), ((s * .36, -.21, .016), (s * .36, .21, .016))):
                beam(m, "iron", a, b, .018, .032, bevel=0, **look)
        rod(m, "iron", (-.36, 0, .3), (.36, 0, .3), .01, 5, **look), box(m, "iron", (-.19, -.11, .07), (.19, .15, .09), bevel=.004, **look)
        hoop(m, (.3, 0, .33), (1, 0, 0), .15, .011, "iron", 14, "black")
        for lo, hi in (((-.25, -.085, .735), (.21, .085, .765)), ((.1, -.035, .765), (.18, .035, .99)), ((-.21, -.03, .93), (.12, .03, 1.)), ((-.215, -.034, .835), (-.14, .034, .99))):
            box(m, "gloss", lo, hi, bevel=.012, **look)
        beam(m, "gloss", (-.13, .0305, .965), (.09, .0305, .965), .014, .001, up=(0, 1, 0), bevel=0, tint="gold")
        rod(m, "chrome", (-.178, 0, .766), (-.178, 0, .84), .006, 5), rod(m, "gloss", (.18, 0, .935), (.215, 0, .935), .062, 12, **look)
        lathe(m, "plastic", [(.022, 1.), (.02, 1.06), (.022, 1.065), (0, 1.065)], .03, 0, 0, 7, tint=work)
        u, v = np.meshgrid(np.linspace(-.6, .32, 8), np.linspace(.26, -.1, 5))
        cloth.sheet(m, np.stack([u * .8 - .1, v + .02 * np.sin(u * 9), .775 + .018 * np.sin(u * 13 + v * 9) - np.maximum(0, -u - .34) * 1.1], -1), "plain", work)


def bolts_of_cloth(m, x, y, z, turn=0., tints=("teal", "yellow", "magenta", "cream", "coral")):
    """Rolls of cloth standing in a corner. 30 triangles each."""
    with m.at(x, y, z, turn=turn):
        for k, tint in enumerate(tints):
            foot = np.array([.1 * math.cos(k * 2.4), .1 * math.sin(k * 2.4), 0]) * (k > 0)
            rod(m, "paint", foot, foot * .6 + (m.rnd(-.03, .03), -.06, m.rnd(.75, 1.05)), m.rnd(.045, .065), 9, tint=tint, vary=.05)


def rail_of_clothes(m, a, b, what, sag=.04):
    """Chosen pieces on hangers along a cord from a to b, each as (kind, pattern, paint): what is ready to be fetched. 100 to 200 triangles a piece."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    tube(m, "rope", hang(a, b, sag, 8), .005, 4, end="none")
    for k, (kind, pattern, tint) in enumerate(what):
        t = (k + .5) / len(what) + m.rnd(-.02, .02)
        with m.at(*(a + (b - a) * t - (0, 0, 4 * sag * t * (1 - t) + .1)), turn=way + m.rnd(-25, 25)):
            for s in (-1, 1):
                rod(m, "varnish", (0, 0, .03), (s * .17, 0, -.01), .008, 4, end="none", tint="tan")
            rod(m, "iron", (0, 0, .03), (0, 0, .1), .003, 3, end="none", tint="silver")
            cloth.garment(m, kind, pattern, tint)


def swing(m, x, y, top, seat=.95, turn=0.):
    """A board on two ropes, for the smaller ones. 80 triangles."""
    with m.at(x, y, 0, turn=turn):
        for s in (-1, 1):
            tube(m, "rope", [(s * .2, 0, top), (s * .2, .01, (top + seat) / 2), (s * .2, .03, seat - .03)], .011, 5, end="none", tint="sand")
        box(m, "paint", (-.25, -.07, seat - .01), (.25, .13, seat + .016), bevel=.004, tint="red")


def oars(m, x=0., z=3.4, long=1.8, tilt=24., tint="white", tip="red"):
    """A pair of oars crossed on a wall, in its frame, blades up and their ends dipped in a second paint. 240 triangles."""
    for k, turn in enumerate((-tilt, 180 + tilt)):
        with m.at(x, -.05 - .045 * k, z, lean=turn):
            rod(m, "paint", (-long / 2, 0, 0), (long / 2 - .4, 0, 0), .021, 6, tint=PINE)
            box(m, "paint", (long / 2 - .55, -.011, -.06), (long / 2 - .12, .011, .06), bevel=.006, tint=tint), box(m, "paint", (long / 2 - .13, -.0115, -.065), (long / 2, .0115, .065), bevel=.006, tint=tip)
    for s in (-.16, .16):
        box(m, "bare", (x + s - .02, -.05, z - .1), (x + s + .02, 0, z - .03), bevel=0, tint="grey")


# by the wall --------------------------------------------------------------------------------------------------

def _wheel(m, x):
    hoop(m, (x, 0, .33), (0, 1, 0), .315, .02, "rubber", 18, "black"), hoop(m, (x, 0, .33), (0, 1, 0), .29, .008, "chrome", 14, "silver")
    for a in np.arange(6) * math.pi / 6:
        d = np.array([math.cos(a), 0, math.sin(a)]) * .29
        rod(m, "chrome", np.array([x, 0, .33]) - d, np.array([x, 0, .33]) + d, .0035, 3, end="none", tint="silver")
    rod(m, "chrome", (x, -.05, .33), (x, .05, .33), .022, 6, tint="silver")
    a = np.linspace(.1 * math.pi, .95 * math.pi, 8)[:, None]
    rim = np.concatenate([x + .375 * np.cos(a), 0 * a, .33 + .375 * np.sin(a)], 1)
    for side in (1, -1):          # the mudguard, from above and from below
        m.grid("gloss", np.stack([rim - (0, .03 * side, 0), rim + (0, .03 * side, 0)], 1), None, tint="silver")


def bicycle(m, x=0., y=0., z=0., turn=0., lean=9., tint="red", basket=True):
    """A heavy old bicycle, 1.8 long along x, leaning over to its +y side. 990 triangles."""
    low, seat, neck = (-.08, 0, .28), (-.2, 0, .77), (.34, 0, .83)
    with m.at(x, y, z, turn=turn), m.at(tip=-lean):
        _wheel(m, -.54), _wheel(m, .54)
        for a, b, r in ((low, seat, .016), (seat, neck, .015), (low, (.37, 0, .68), .018), (neck, (.38, 0, .63), .02), (seat, (-.22, 0, .9), .012), ((.335, 0, .8), (.31, 0, 1.), .012)):
            rod(m, "gloss", a, b, r, 6, end="none", tint=tint if r > .013 else "silver")
        for s in (-1, 1):
            for a, b in (((-.08, s * .02, .28), (-.54, s * .05, .33)), ((-.2, s * .012, .74), (-.54, s * .05, .33)), ((.38, s * .03, .65), (.54, s * .05, .33))):
                rod(m, "gloss", a, b, .009, 5, end="none", tint=tint)
            tube(m, "chrome", bend([(.31, 0, 1.), (.33, s * .2, 1.03), (.16, s * .27, .98)], .08), .011, 5, end="none", tint="silver")
            rod(m, "rubber", (.25, s * .25, 1.007), (.13, s * .272, .972), .016, 6, tint="black")
            box(m, "rubber", (-.13 + s * .11, s * .1 - .04, .27 + s * .11), (-.03 + s * .11, s * .1 + .04, .29 + s * .11), bevel=0, tint="black")
        rod(m, "iron", (-.08, .03, .28), (-.08, .036, .28), .09, 12, tint="charcoal")
        box(m, "rubber", (-.36, -.075, .9), (-.1, .075, .945), bevel=.02, tint="umber")
        if basket:
            _basket(m)


def _basket(m):
    """A wicker basket hung on the handlebars."""
    low, top = (np.array([(.43, -.11, .78), (.6, -.11, .78), (.6, .11, .78), (.43, .11, .78)]), np.array([(.4, -.16, 1.), (.68, -.16, 1.), (.68, .16, 1.), (.4, .16, 1.)]))
    thin, mid = np.array([.99, .99, 1]), np.array([.51, 0, 0])
    for k in range(4):
        q = np.array([low[k], low[(k + 1) % 4], top[(k + 1) % 4], top[k]])
        m.quads("wicker", [q, ((q - mid) * thin + mid)[::-1]])
    m.quads("wicker", [low, low[::-1] + (0, 0, -.002)])
    for k in range(4):
        rod(m, "bare", top[k], top[(k + 1) % 4], .012, 4, end="none", tint="tan")


def fridge(m, x=0., y=0., z=0., turn=0., tint="cream"):
    """A round-shouldered fridge, older than its owner, gone to rust at the foot. 250 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, "steel", (-.33, -.3, .05), (.33, .24, 1.46), bevel=.06, tint=tint), box(m, "dark", (-.28, -.26, 0), (.28, .2, .06), bevel=0, tint="black")
        for lo, hi in ((.09, 1.04), (1.06, 1.43)):
            box(m, "steel", (-.322, .245, lo), (.322, .31, hi), bevel=.03, tint=tint)
        for lo, hi in ((.74, .96), (1.12, 1.3)):
            rod(m, "chrome", (.25, .34, lo), (.25, .34, hi), .014, 6, tint="silver")
        box(m, "chrome", (-.25, .309, 1.3), (-.06, .314, 1.34), bevel=0, tint="silver")
        with m.along((.33, .311), (-.33, .311)):
            wear.patches(m, "rustspots", .02, .64, .08, .55, .34, low=.7), wear.patches(m, "rustspots", .02, .64, 1.1, 1.42, .1)
        for a, b in (((.331, -.3), (.331, .24)), ((-.331, .24), (-.331, -.3))):
            with m.along(a, b):
                wear.patches(m, "rustspots", .05, .49, .1, .7, .4, low=.7)


def fridge_door(m, text, x=0., z=1.6, w=.62, h=1.1, tint="#a9d8c9", ink="navy", lean=0.):
    """The door of a fridge hung up for a sign with its handle still on, in a wall's frame. 300 triangles with three words on it."""
    with m.at(x, 0, z, lean=lean):
        box(m, "steel", (-w / 2, -.085, -h / 2), (w / 2, -.02, h / 2), bevel=.026, tint=tint)
        rod(m, "chrome", (w / 2 - .065, -.115, -.1), (w / 2 - .065, -.115, .16), .013, 6, tint="silver")
        for k in (-.08, .14):
            rod(m, "chrome", (w / 2 - .065, -.08, k), (w / 2 - .065, -.112, k), .009, 5, end="none", tint="silver")
        letters.flat(m, "paint", [(ink, letters.moved(letters.lay(text, "marker", fit=(w * .74, h * .62)), -.03, .02))], y=-.0885)
        with m.at(0, -.0855, 0):
            wear.patches(m, "rustspots", -w / 2 + .03, w / 2 - .03, -h / 2 + .03, -h / 2 + .3, .35, low=.6)


def fridge_tub(m, x, y, turn=0., tint="#e9e4d6"):
    """A fridge that is past mending, laid on its back with the door off to catch the rain. 90 triangles."""
    with m.at(x, y, turn=turn):
        for lo, hi in (((-.72, -.31, .03), (.72, -.25, .56)), ((-.72, .25, .03), (.72, .31, .56)), ((-.72, -.25, .03), (-.66, .25, .56)), ((.66, -.25, .03), (.72, .25, .56))):
            box(m, "steel", lo, hi, bevel=.008, hide="b", tint=tint)
        m.quads("dark", [[(-.66, -.25, .41), (.66, -.25, .41), (.66, .25, .41), (-.66, .25, .41)]], tint="bottle")
        for s in (-.5, .5):
            box(m, "cinder", (s - .1, -.24, -.04), (s + .1, .24, .03), bevel=0)
        with m.along((-.72, -.312), (.72, -.312)):
            wear.patches(m, "rustspots", .03, 1.4, .05, .5, .45, low=.7)


def condenser(m, x=0., z=0., out=.34, w=.5, h=1.05):
    """The black coil off the back of a fridge, leant on a wall, in its frame. 150 triangles."""
    with m.at(x, -out, z, tip=math.degrees(math.atan2(-out + .02, h))):
        rows = np.linspace(.06, h - .06, 9)
        tube(m, "iron", [((-1) ** (k + j) * (w / 2 - .05), 0, r) for k, r in enumerate(rows) for j in (1, 0)], .008, 4, end="none", tint="black")
        for s in (-.5, 0, .5):
            beam(m, "iron", (s * (w - .1), .012, 0), (s * (w - .1), .012, h), .03, .006, up=(0, 1, 0), bevel=0, tint="charcoal")


def tried(m, x, z, tints, size=.27, y=-.0235):
    """Where he tries the spray gun: a square of every colour on his own wall, in its frame."""
    for k, tint in enumerate(tints):
        a = np.array([(-.5, -.45), (.48, -.5), (.52, .46), (-.1, .5), (-.52, .42)]) * size * m.rnd(.85, 1.1) + m.dice.normal(0, .012, (5, 2))
        m.put("paint", [(x + (size + .05) * k + u, y, z + v) for u, v in a], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], uv=a, tint=tint)


def washer(m, x=0., y=0., z=0., turn=0.):
    """A washing machine that lives outdoors. 310 triangles."""
    with m.at(x, y, z, turn=turn):
        box(m, "steel", (-.31, -.3, .03), (.31, .3, .88), bevel=.014, tint="white"), box(m, "steel", (-.31, -.3, .88), (.31, -.18, 1.03), bevel=.012, tint="silver")
        box(m, "plastic", (-.27, -.15, .88), (.27, .27, .9), bevel=.004, tint="chalk")
        for k in (-.16, .02, .18):
            rod(m, "plastic", (k, -.18, .96), (k, -.155, .96), .03, 8, tint="charcoal")
        with m.along((.31, .302), (-.31, .302)):
            wear.patches(m, "rustspots", .02, .6, .05, .6, .35, low=.6)
        tube(m, "rubber", bend([(-.2, -.3, .2), (-.3, -.4, .3), (-.42, -.38, .05), (-.7, -.2, .02)], .1), .018, 5, end="none", tint="grey")


def meter(m, x=0., z=1.55, top=3.1, tint="silver"):
    """An electric meter under its glass, the pipe up to the cable from the street and the rusty weep below it, in a wall's frame. 400 triangles, less than
    half of the one in parts.fittings."""
    for lo, hi in (((-.13, -.1, z - .2), (.13, 0, z + .19)), ((-.1, -.085, z - .58), (.1, 0, z - .28))):
        box(m, "steel", (x + lo[0], *lo[1:]), (x + hi[0], *hi[1:]), bevel=.006, hide="f", tint=tint)
    with m.at(x, -.1, z + .04, tip=90):
        lathe(m, "chrome", [(.096, 0), (.096, .022), (.08, .028)], seg=10, tint="silver"), lathe(m, "gloss", [(.08, .026), (.07, .052), (0, .06)], seg=10, limit=70, tint="#3d4a4c")
    for a, b in ((z + .19, top), (z - .28, z - .2), (.02, z - .58)):
        rod(m, "steel", (x, -.045, a), (x, -.045, b), .021, 6, end="none", tint=tint)
    tube(m, "steel", bend([(x, -.045, top - .01), (x, -.06, top + .09), (x, -.17, top + .05)], .05, 2), .034, 6, tint=tint)
    for s in (-1, 1):
        tube(m, "rubber", [(x + s * .012, -.16, top + .05), (x + s * .03, -.24, top - .05), (x, -.33, top + .05)], .006, 3, end="none", tint="black")
    wear.stain(m, "rustrun", x + .02, z - .57, .2, .5, .7, y=-.022)


def gas(m, x=0., out=.24, n=1, tall=True, tint="white"):
    """Gas for the stove, standing by a wall in its frame, and the hose from the last bottle to the wall. 210 triangles a bottle."""
    r, high = (.185, 1.1) if tall else (.15, .44)
    for k in range(n):
        at = x + k * r * 2.2
        lathe(m, "steel", [(r * .86, 0), (r, .06), (r, high - .11), (r * .8, high - .03), (r * .3, high), (0, high)], at, -out, 0, 11, limit=45, tint=tint, vary=.06)
        lathe(m, "steel", [(r * .62, high - .03), (r * .62, high + .09), (r * .58, high + .09), (r * .58, high - .03)], at, -out, 0, 10, tint=tint)
        rod(m, "brass", (at, -out, high - .02), (at, -out, high + .05), .016, 6, tint="gold")
    tube(m, "rubber", bend([(at, -out, high + .04), (at + .05, -out + .06, high + .14), (at + .12, -.02, high + .05)], .07, 2), .009, 4, end="none", tint="orange")


def tap(m, x=0., z=.55, hose="green"):
    """A tap on its pipe with two turns of hose thrown over it, in a wall's frame: less than half the work of the one in parts.fittings. 410 triangles.
    Without a hose a bucket stands under it, and the wall behind is green: 180 triangles."""
    tube(m, "zinc", [(x, -.03, 0), (x, -.03, z), (x, -.1, z)], .012, 5, end="none")
    lathe(m, "brass", [(.014, -.05), (.02, 0), (.011, .03), (.026, .05), (.026, .06), (0, .06)], x, -.11, z, 7, tint="gold")
    if not hose:
        return wear.stain(m, "moss", x, z * .9, .5, z * .8, .8, y=-.022), pail(m, x, -.2)
    a = np.linspace(-.5 * math.pi, 3.4 * math.pi, 26)
    wob = .15 * (1 + .12 * np.sin(a * 1.7 + m.rnd(0, 6)))
    loop = np.stack([x + wob * np.cos(a), -.07 - .012 * a, z - .11 + wob * 1.25 * np.sin(a)], -1)
    tail = bend([loop[-1], loop[-1] + (.02, -.03, -.3), (x + .1, -.24, .02), (x + .45, -.32, .015), (x + .8, -.16, .015)], .12, 4)
    tube(m, "plastic", np.concatenate([loop, tail[1:]]), .0115, 4, end="none", tint=hose)


def splash(m, x, out=.3):
    """The stone under a downpipe that keeps the rain from digging a hole, green with moss, in a wall's frame. 40 triangles."""
    box(m, "cement", (x - .17, -out - .3, -.1), (x + .17, -out + .16, .05), bevel=.012, hide="b"), wear.stain(m, "moss", x, .55, .6, .55, .8, y=-.022)


def pail(m, x, y, z=0., tint="silver"):
    """A zinc bucket with its handle down. 70 triangles."""
    lathe(m, "duct", [(0, .03), (.1, .03), (.135, .26), (.145, .262), (.145, .25), (.105, 0)][::-1], x, y, z, 9, limit=50, tint=tint)


def painted_board(m, text, w, h, x=0., z=1.5, y=0., tint="cream", ink="royal", font="hand", lean=0.):
    """A board that somebody lettered at the kitchen table, in a wall's frame. 40 triangles a letter."""
    with m.at(x, y, z, lean=lean):
        box(m, "paint", (-w / 2, -.02, -h / 2), (w / 2, 0, h / 2), bevel=.004, tint=tint)
        letters.flat(m, "paint", [(ink, letters.lay(text, font, fit=(w * .88, h * .68)))], y=-.0235)


def measured(m, x, children):
    """How tall the children were, each time somebody stood them against the wall: a line and a name at a height, as (name, height, paint). 200 triangles for two."""
    for k, (name, high, ink) in enumerate(children):
        side = .17 * (-1) ** k
        box(m, "paint", (x - .07, -.026, high), (x + .07, -.0235, high + .012), bevel=0, hide="b", tint=ink)
        letters.flat(m, "paint", [(ink, letters.moved(letters.lay(name, "hand", high=.085), x + side * 1.5, high + .01))], y=-.0245)


def plywood(m, w, h, x=0., z=0., y=-.03, text=None, ink="red", lean=0.):
    """A sheet screwed over a window before the storm, and what was sprayed on it. x, z is the middle of its foot."""
    with m.at(x, y, z, lean=lean):
        box(m, "paint", (-w / 2, -.018, 0), (w / 2, 0, h), bevel=.002, tint=PINE)
        bolts(m, [(s * (w / 2 - .05), -.018, t) for s in (-1, 1) for t in (.06, h / 2, h - .06)], r=.008, plain=True)
        wear.stain(m, "drip", 0, h, w * .9, h * .8, .5, y=-.019)
        if text:
            letters.flat(m, "paint", [(ink, letters.moved(letters.lay(text, "marker", fit=(w * .82, h * .55)), 0, h * .54))], y=-.0235)


def cat_flap(m, x=0., z=0.):
    """A hole at the foot of a wall with a flap of tin over it, pushed a little way in. 26 triangles."""
    m.quads("dark", [[(x - .11, -.026, z), (x + .11, -.026, z), (x + .11, -.026, z + .25), (x - .11, -.026, z + .25)]], tint="black")
    with m.at(x, -.05, z + .26, tip=-16):
        box(m, "duct", (-.13, -.003, -.24), (.13, 0, .02), bevel=0, tint="silver")
    beam(m, "duct", (x - .15, -.035, z + .28), (x + .15, -.035, z + .28), .035, .03, bevel=0, tint="silver")


def hoop_board(m, x=0., z=2.95):
    """A board on the side of the house with the rim of something for a hoop, in a wall's frame: where the children throw. 250 triangles."""
    box(m, "paint", (x - .45, -.075, z - .32), (x + .45, -.055, z + .32), bevel=.002, tint="chalk")
    for lo, hi in (((-.16, -.08), (.16, -.05)), ((-.16, .16), (.16, .19)), ((-.19, -.08), (-.16, .19)), ((.16, -.08), (.19, .19))):
        box(m, "paint", (x + lo[0], -.078, z + lo[1]), (x + hi[0], -.076, z + hi[1]), bevel=0, hide="b", tint="orange")
    for s in (-.3, .3):
        box(m, "bare", (x + s - .04, -.055, z - .4), (x + s + .04, 0, z + .36), bevel=0)
    hoop(m, (x, -.3, z - .2), (0, 0, 1), .215, .01, "gloss", 14, "orange")
    beam(m, "iron", (x, -.085, z - .2), (x, -.07, z - .2), .16, .09, bevel=0, tint="black")
    a = np.arange(8) * math.pi / 4
    for k in a:
        rod(m, "rope", (x + .21 * math.cos(k), -.3 + .21 * math.sin(k), z - .21), (x + .11 * math.cos(k + .4), -.3 + .11 * math.sin(k + .4), z - .58), .005, 3, end="none", tint="white")


# in the yard --------------------------------------------------------------------------------------------------

def starter(m, x, y, z, high=.35, bars=.85, w=.24):
    """The stump of a column for the floor that is still to come, its rusty bars sticking up. 120 triangles."""
    box(m, "cement", (x - w / 2, y - w / 2, z), (x + w / 2, y + w / 2, z + high), bevel=.012, hide="b")
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        p = np.array([x + a * (w / 2 - .05), y + b * (w / 2 - .05), z + high - .02])
        tube(m, "rust", [p, p + (0, 0, bars * .5), p + (m.rnd(-.07, .07), m.rnd(-.07, .07), bars * m.rnd(.8, 1.1))], .009, 4)


def wheelbarrow(m, x, y, z=0., turn=0., tint="green", plants=("geranium", "croton")):
    """A barrow standing on its wheel and its legs, the wheel to +y, with what is to be planted next in it. 430 triangles."""
    low, top = (np.array([(sx * wide, sy, h) for sx, sy in ((-1, back), (1, back), (1, front), (-1, front))]) for wide, back, front, h in ((.17, -.28, .22, .32), (.31, -.42, .45, .58)))
    with m.at(x, y, z, turn=turn):
        for k in range(4):
            q = [low[k], low[(k + 1) % 4], top[(k + 1) % 4], top[k]]
            m.quads("steel", [q], tint=tint), m.quads("rust", [[p * (.985, .985, 1) for p in q[::-1]]])
            rod(m, "steel", top[k], top[(k + 1) % 4], .012, 4, tint=tint)
        m.quads("steel", [low[::-1]], tint=tint), m.quads("soil", [low + (top - low) * .385])
        for s in (-1, 1):
            rod(m, "varnish", (s * .07, .66, .2), (s * .3, -.85, .6), .018, 6, tint="tan"), rod(m, "iron", (s * .2, -.3, .36), (s * .22, -.36, 0), .012, 5, end="none", tint="black")
        hoop(m, (0, .62, .19), (1, 0, 0), .17, .026, "rubber", 14, "black"), rod(m, "iron", (-.09, .62, .19), (.09, .62, .19), .012, 5, tint="black")
        for d in (0, math.pi / 2):
            rod(m, "iron", (0, .62 - .16 * math.cos(d), .19 - .16 * math.sin(d)), (0, .62 + .16 * math.cos(d), .19 + .16 * math.sin(d)), .01, 4, end="none", tint="black")
        for k, kind in enumerate(plants):
            with m.at(.03 - .08 * k, -.18 + .34 * k, .4):
                gardens.potted(m, kind, wide=.22, high=.2, plain=True)


def potting_bench(m, x, y, z=0., turn=0., long=1.7, pots=("geranium", "aloe", "croton", "fern")):
    """Where the cuttings are brought on: old boards on trestles at the height of a hand, pots on top and empty ones below. 1,150 triangles."""
    with m.at(x, y, z, turn=turn):
        for s in (-1, 1):
            for d in (-.2, .2):
                beam(m, "bare", (s * (long / 2 - .12), d, -.1), (s * (long / 2 - .12), d, .84), .07, .07, bevel=0, end="none", tint="grey")
        for high, wide in ((.86, .5), (.3, .46)):
            for k in range(4):
                beam(m, "dock", (-long / 2, (k - 1.5) * wide / 4, high), (long / 2, (k - 1.5) * wide / 4, high), wide / 4 - .006, .03, bevel=0, vary=.08)
        for k, kind in enumerate(pots):
            with m.at((k + .5) / len(pots) * long - long / 2, m.rnd(-.1, .06), .876):
                gardens.potted(m, kind, wide=.26, high=.22, plain=True)
        for k in range(5):
            with m.at(-long / 2 + .28 + k * .27, m.rnd(-.06, .06), .316, tip=90 * (k == 3)):
                gardens.pot(m, "clay", wide=.22, high=.2, plain=True)


# after the storm ----------------------------------------------------------------------------------------------

def lumber(m, x, y, z=0., turn=0., n=(4, 4, 3), long=2.6, blocks=True):
    """New boards in a stack, each row a little askew, off the ground on two blocks. 12 triangles a board."""
    foot = .14 * blocks
    with m.at(x, y, z, turn=turn):
        for s in (-.31, .31) if blocks else ():
            box(m, "cinder", (s * long - .1, -.3, 0), (s * long + .1, .3, foot), bevel=0)
        for row, count in enumerate(n):
            for k in range(count):
                at, slip, high = (k - (count - 1) / 2) * .15 + m.rnd(-.01, .01), m.rnd(-.12, .12), foot + .02 + .045 * row
                beam(m, "paint", (slip - long / 2, at, high), (slip + long / 2, at + m.rnd(-.02, .02), high), .138, .038, bevel=0, tint=PINE, vary=.08)


def sawhorses(m, x, y, z=0., turn=0.):
    """Two trestles with a plank across them and a saw left on it. 150 triangles."""
    with m.at(x, y, z, turn=turn):
        for s in (-.55, .55):
            beam(m, "paint", (s, -.38, .66), (s, .38, .66), .09, .09, bevel=0, tint=PINE)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                beam(m, "paint", (s + a * .2, b * .36, 0), (s + a * .021, b * .3, .66), .08, .035, bevel=0, end="none", tint=PINE)          # their heads end within the beam
        beam(m, "paint", (-1.05, .05, .73), (1.1, .0, .73), .19, .038, bevel=0, tint=PINE)
        m.quads("zinc", [[(-.3, -.12, .752), (.22, -.2, .752), (.22, -.1, .752), (-.3, -.06, .752)]]), box(m, "varnish", (-.42, -.15, .75), (-.28, -.03, .775), bevel=.005, tint="tan")


def wreckage(m, x, y, z=0., wide=1.5, tints=("sky", "white", "sky", None), n=13):
    """What came off the house in the storm, thrown in a heap to be burnt: old boards and two bent sheets of tin. 350 triangles."""
    for k in range(n):
        a, lift, paint = m.rnd(0, math.pi), .03 + .035 * k, m.pick(tints)
        way, mid = np.array([math.cos(a), math.sin(a), m.rnd(-.16, .16)]) * m.rnd(.45, .9) * wide / 1.5, np.array([x + m.rnd(-.3, .3) * wide, y + m.rnd(-.22, .22) * wide, z + lift + .1])
        beam(m, "paint" if paint else "bare", mid - way, mid + way, .13, .022, up=(m.rnd(-.3, .3), m.rnd(-.3, .3), 1), bevel=0, cut=3, tint=paint or "grey", vary=.1)
    for turn in (20, 75):
        u, v = np.meshgrid(np.linspace(-.5, .5, 13), np.linspace(-.35, .35, 3))
        net = np.stack([u * 1.1, v * 1.1, .05 * np.cos(u * 24) * .3 + .35 * np.abs(u) ** 1.6 + .04 * v], -1)
        with m.at(x + m.rnd(-.3, .3), y + m.rnd(-.2, .2), z + .42, turn=turn, tip=m.rnd(-16, 16)):
            m.grid("rust", net, None), m.grid("rust", net[::-1] - (0, 0, .001), None)
