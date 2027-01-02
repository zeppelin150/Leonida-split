"""The engine of a boat the player looks after: a modern diesel on its beds with a shaft, a pod or an electric motor behind it. What else stands in the room is in engine_room.py.

The frame: y = 0 is the middle of the block, its belts look to +y, the drive leaves it to -y, z = 0 is the floor it stands on. What the player looks for can be told apart by
its colour: the oil cap and the dipstick are yellow, the oil filter is white, the fuel filters are blue, the sea water pump with the impeller is bronze, the coolant is green.

Nobody sees an engine in the boat at rest, whose hatch is shut, so there nothing is drawn unless plain=True asks for a simple one. Every function tells the rig where the things
to look after are, and returns them too: a list of dict(what, at, label), places in the frame at hand.
"""
import numpy as np

from shop.mesh import unit
from shop.outline import around, circle, rounded
from shop.solids import box, lathe, plate, rod, tube

from . import helm_pages as pages
from .marine import bent, pod, slab

YELLOW, ORANGE, BRONZE, STEEL, CAST, BLACK = "#e0b020", "#d9641c", "#b08c5c", "#b4b8b8", "#8b9092", "#1d2022"


def service(m, spots, side=""):
    """Tells the rig where things are to be looked after: (what, place, label). side goes before the label: Port engine, oil cap."""
    out = [dict(what=what, at=at, label=f"{side.capitalize()} engine, {label}" if side else label.capitalize()) | (dict(side=side) if side else {}) for what, at, label in spots]
    m.rig(service=out)
    return out


def hose(m, points, r=.025, tint=BLACK, clips=True, stuff="satin", seg=12, bend=.12):
    """A hose through points with a steel clip at either end. 300 to 500 triangles."""
    way = bent(points, bend, 4)
    tube(m, stuff, way, r, seg, tint=tint)
    for a, b in ((way[0], way[1]), (way[-1], way[-2])) if clips else ():
        v = unit(b - a)
        rod(m, "chrome", a + v * .012, a + v * .026, r * 1.07, seg, tint=STEEL)


def _ahead(m, x, y, z):
    """A frame whose z runs forward, for what turns on the engine's own axis."""
    return m.at(x, y, z, tip=-90)


def bolts(m, r, count, h=0., size=.008, x=0., y=0., tint=STEEL):
    """A ring of bolt heads on a face, z out of it."""
    for k in range(count):
        a = 2 * np.pi * (k + .5) / count
        lathe(m, "chrome", [(size, h), (size, h + size * .8), (0, h + size * .8)], x + r * np.cos(a), y + r * np.sin(a), seg=6, tint=tint)


def diesel(m, x=0., y=0., z=0., drive="shaft", side="", size=1., tint="#dfe0dc", cover="#25292c", name="HALDEN 6", slope=7., turn=0., beds=True, plain=None):
    """A six cylinder diesel, .9 m wide, 1.05 high and 1.25 long, to which the drive adds up to a metre aft: drive is shaft, pod, hybrid (an electric motor before the gearbox, and a
    shaft) or none. size scales it: .8 suits a boat of 42 feet. side: port or starboard, for the labels. slope: how steeply the shaft runs down. 17,000 to 22,000 triangles, 700 plain."""
    spots = [("oil", (0, .36, .89), "oil cap"), ("dipstick", (-.235, .3, .8), "dipstick"), ("oil_filter", (-.285, .1, .48), "oil filter"), ("fuel_filter", (-.285, -.19, .48), "fuel filters"),
             ("impeller", (.2, .66, .37), "impeller"), ("belt", (-.1, .62, .56), "belt"), ("coolant", (0, -.36, .98), "coolant"), ("air_filter", (.33, .18, .8), "air filter")]
    with m.at(x, y, z, turn=turn, size=size):
        if plain or m.live:
            if beds:
                for s in (-1, 1):
                    box(m, "gelcoat", (s * .34 - .045, -.95, 0), (s * .34 + .045, .75, .2), .012, hide="b", tint="#cfd0cb")
            (_simple if plain else _whole)(m, tint, cover, name)
            dict(shaft=_shaft, pod=_pod, hybrid=_hybrid, none=lambda *_: None)[drive](m, tint, slope, plain)
        out = service(m, spots, side)
        if drive == "hybrid":
            out += service(m, [("motor", (0, -.8, .7), "electric motor")], side)
    return out


def _simple(m, tint, cover, name):
    box(m, "satin", (-.22, -.5, .2), (.22, .5, .74), .02, tint=tint), box(m, "satin", (-.16, -.46, .74), (.16, .46, .86), .02, hide="b", tint=cover)
    with _ahead(m, 0, -.62, .42):
        lathe(m, "satin", [(0, 0), (.24, 0), (.24, .12), (0, .12)], seg=10, tint=tint)


def _whole(m, tint, cover, name):
    _block(m, tint)
    _top(m, cover, name)
    _port(m)
    _starboard(m)
    _front(m, tint)
    _wires(m)


def _block(m, tint):
    pod(m, "satin", [(.17, .13, .36, 0, 7), (.2, .155, .4, 0, 7), (.33, .175, .46, 0, 8)], 28, tint=BLACK)
    slab(m, "satin", rounded(.42, 1., .02, 2), .36, .035, .006, tint=tint), box(m, "satin", (-.19, -.49, .35), (.19, .49, .63), .012, tint=tint), slab(m, "satin", rounded(.4, .98, .02, 2), .655, .03, .006, tint=tint)
    box(m, "satin", (-.17, -.47, .65), (.17, .47, .76), .012, tint=CAST)
    for s in (-1, 1):
        for k in range(6):
            v = -.4 + .16 * k
            box(m, "satin", (s * .2 - .012, v - .075, .37), (s * .2 + .012, v - .057, .63), .004, tint=tint)
            with m.at(s * .189, v, .5, lean=90 * s):
                lathe(m, "chrome", [(.027, 0), (.027, .007), (.022, .007), (.02, .003), (0, .003)], seg=12, tint=CAST)
    for s in (-1, 1):
        for v in (-.36, .38):
            box(m, "satin", (s * .27 - .09, v - .05, .3), (s * .27 + .11, v + .05, .325), .005, tint=BLACK), lathe(m, "rubber", [(.05, .2), (.05, .225), (.036, .245), (.036, .27), (.045, .29), (.045, .3), (0, .3)], s * .33, v, seg=14, tint="#26282a")
            lathe(m, "chrome", [(.018, .325), (.018, .34), (.01, .342), (.01, .375), (0, .375)], s * .33, v, seg=6, tint=STEEL)


def _top(m, cover, name):
    """The cover with its ribs, the yellow cap for the oil, and the tank for the coolant behind."""
    slab(m, "satin", rounded(.33, .92, .05, 4), .865, .11, .028, tint=cover)
    for k in range(5):
        slab(m, "satin", rounded(.25, .018, .006, 2, 0, -.19 + .09 * k), .872, .012, .004, under=False, tint=cover)
    with m.at(0, .262, 0, turn=180):
        pages.words(m, name, 0, 0, .038, .8665, STEEL, "satin")
    for a in (-.14, .14):
        for v in (-.38, -.02, .34):
            lathe(m, "chrome", [(.011, .84), (.011, .872), (.007, .874), (0, .87)], a, v, seg=8, tint=STEEL)
    lathe(m, "satin", [(.045, .855), (.045, .875), (.04, .878)], 0, .36, seg=20, tint=BLACK)
    lathe(m, "satin", [(.036, .87), (.037, .895), (.032, .9), (0, .9)], 0, .36, seg=20, tint=YELLOW), box(m, "satin", (-.033, .353, .898), (.033, .367, .914), .004, hide="b", tint=YELLOW)
    with m.at(0, -.34, .865):
        slab(m, "satin", rounded(.2, .16, .03, 4), .02, .025, .004, tint=BLACK), slab(m, "satin", rounded(.19, .15, .035, 4), .075, .055, .004, under=False, tint="#4d9a58")
        slab(m, "satin", rounded(.19, .15, .035, 4), .11, .035, .014, under=False, tint="#d9dccf"), lathe(m, "satin", [(.032, .105), (.034, .13), (.03, .136), (0, .136)], 0, 0, seg=10, tint=BLACK)


def _tin(m, x, y, z, r, h, tint, band=None):
    """A filter that is screwed on from below, its foot at z."""
    lathe(m, "satin", [(0, 0), (r * .75, 0), (r, r * .25), (r, h - .012), (r * 1.06, h - .01), (r * 1.06, h), (0, h)], x, y, z, 20, limit=50, tint=tint)
    for k in range(10):          # the flats for the wrench
        a = 2 * np.pi * k / 10
        box(m, "satin", (x + r * np.cos(a) - .004, y + r * np.sin(a) - .004, z + .012), (x + r * np.cos(a) + .004, y + r * np.sin(a) + .004, z + .035), 0, tint=tint)
    lathe(m, "satin", [(r * 1.012, h * .42), (r * 1.012, h * .75)], x, y, z, 20, tint=band or BLACK)


def _port(m):
    """The cold side: cooler, filters, dipstick, the engine's computer."""
    box(m, "satin", (-.26, -.42, .66), (-.165, .42, .75), .015, tint=CAST)
    with _ahead(m, -.33, -.36, .79):
        lathe(m, "satin", [(0, -.035), (.05, -.03), (.066, -.01), (.066, 0), (.074, 0), (.074, .018), (.06, .018), (.06, .7), (.074, .7), (.074, .718), (.066, .718), (.066, .73), (.05, .75), (0, .755)], seg=24, tint="#c9cdcc")
        bolts(m, .067, 8, .718, .006), rod(m, "chrome", (0, 0, .76), (0, 0, .752), .012, 6, tint=BRONZE)
    box(m, "satin", (-.31, -.27, .59), (-.2, .15, .645), .01, tint=CAST)
    _tin(m, -.285, .1, .42, .046, .175, "#e6e6e0", "#2a5fa8")
    for v in (-.13, -.245):
        _tin(m, -.285, v, .44, .04, .15, "#2f66ab", "#e6e6e0"), lathe(m, "milky", [(.022, -.03), (.03, 0)], -.285, v, .44, 14, tint="#d7c98e", fade=.6)
    tube(m, "chrome", bent([(-.2, .3, .3), (-.23, .3, .4), (-.235, .3, .77)], .08), .008, 8, tint=STEEL)
    with m.at(-.235, .3, .8, lean=90):
        q = np.insert(circle(.021, 17), 2, 0, 1)
        tube(m, "satin", q[[*range(17), 0]], .0055, 8, end="none", tint=YELLOW)
    lathe(m, "satin", [(.012, .762), (.012, .782), (.006, .785)], -.235, .3, seg=10, tint=YELLOW)
    box(m, "satin", (-.235, -.47, .4), (-.2, -.3, .6), .006, tint=BLACK)
    for k in range(6):
        box(m, "satin", (-.25, -.46 + .025 * k, .41), (-.235, -.45 + .025 * k, .59), 0, tint=BLACK)


def _starboard(m):
    """The hot side: the exhaust in its lagging, the turbo, the air filter, and the elbow where sea water cools the exhaust."""
    for k in range(6):
        v = -.4 + .16 * k
        rod(m, "foil", (.16, v, .7), (.27, v, .7), .027, 10, end="none")
    tube(m, "foil", [(.275, -.44, .7), (.275, 0, .705), (.275, .44, .7)], .047, 14)
    with _ahead(m, .3, -.34, .82):
        lathe(m, "foil", [(0, -.05), (.06, -.05), (.085, -.03), (.09, 0), (.075, .025), (.04, .03)], seg=20), lathe(m, "chrome", [(.045, .03), (.05, .05), (.045, .07)], seg=16, tint=CAST)
        lathe(m, "chrome", [(.04, .065), (.08, .075), (.092, .1), (.08, .13), (.05, .14), (.046, .2)], seg=24, tint=STEEL), lathe(m, "rubber", [(.049, .19), (.053, .195), (.053, .255), (.049, .26)], seg=18)
    rod(m, "foil", (.285, -.36, .7), (.3, -.36, .77), .035, 10, end="none")
    with _ahead(m, .3, -.08, .82):
        lathe(m, "chrome", [(.05, -.01), (.07, .005), (.07, .025), (0, .025)], seg=24, tint=STEEL)
        a = np.linspace(0, 2 * np.pi, 73)
        r = .064 + .005 * (np.arange(73) % 2)
        m.grid("canvas", np.array([np.column_stack([r * k * np.cos(a), r * k * np.sin(a), 0 * a + h]) for k, h in ((1, .025), (.72, .24))]), tint="#a8362a")
        lathe(m, "chrome", [(.053, .235), (.053, .255), (.045, .262), (0, .262)], seg=24, tint=STEEL)
    tube(m, "chrome", bent([(.36, -.24, .86), (.34, -.42, .92), (0, -.56, .9), (-.3, -.5, .88), (-.33, -.37, .84)], .12, 4), .032, 12, tint=STEEL)
    tube(m, "foil", bent([(.3, -.38, .82), (.32, -.56, .84), (.36, -.66, .7), (.38, -.74, .5)], .1, 4), .06, 14), lathe(m, "chrome", [(.07, 0), (.07, .02)], .378, -.735, .49, 16, tint=STEEL)
    hose(m, [(.38, -.735, .52), (.385, -.8, .36), (.385, -1.1, .22)], .068, seg=16)
    hose(m, [(.26, -.1, .44), (.33, -.35, .42), (.4, -.6, .5), (.38, -.68, .6)], .017)


def _front(m, tint):
    """Pulleys and their belt, the alternator, and low to starboard the bronze pump whose cover hides the impeller."""
    with m.at(0, .5, 0):
        plate(m, "satin", [(-.18, .27), (.18, .27), (.19, .6), (.1, .76), (-.1, .76), (-.19, .6)][::-1], .035, y=0, tint=CAST)
    wheels = [(0, .38, .078), (-.27, .66, .034), (.02, .72, .05), (.15, .58, .036)]
    for u, h, r in wheels:
        with _ahead(m, u, .53, h):
            lathe(m, "satin", [(.022, 0), (.022, .03), (r, .034), (r + .004, .036), (r, .04), (r, .066), (r + .004, .07), (r * .8, .07), (r * .7, .05), (.02, .05), (.018, .075), (0, .075)], seg=24, tint=BLACK if r > .035 else STEEL)
    line = around(np.concatenate([circle(r + .002, 32) + (u, h) for u, h, r in wheels]))
    for grown, way in ((0., 1), (.005, -1)):
        q = around(np.concatenate([circle(r + .002 + grown, 32) + (u, h) for u, h, r in wheels]))[::way]
        q = np.append(q, q[:1], 0)
        m.grid("rubber", np.array([np.column_stack([q[:, 0], np.full(len(q), v), q[:, 1]]) for v in (.571, .596)]), tint="#151617")
    q, p = np.append(line, line[:1], 0), around(np.concatenate([circle(r + .007, 32) + (u, h) for u, h, r in wheels]))
    _edge(m, q, np.append(p, p[:1], 0), .596), _edge(m, q, np.append(p, p[:1], 0), .571, -1)
    with _ahead(m, -.27, .36, .66):
        lathe(m, "chrome", [(0, 0), (.05, 0), (.064, .012), (.064, .05), (.06, .055), (.06, .1), (.064, .105), (.064, .135), (.045, .15), (.02, .152), (.02, .175)], seg=24, tint=STEEL)
        for k in range(12):
            with m.at(turn=30 * k):
                box(m, "satin", (.05, -.006, .146), (.061, .006, .149), 0, tint=BLACK)
    _sea_pump(m)


def _edge(m, inner, outer, y, way=1):
    """The narrow side of the belt."""
    k = np.linspace(0, 1, 97)
    a, b = (np.column_stack([np.interp(k, np.linspace(0, 1, len(q)), q[:, 0]), np.full(97, y), np.interp(k, np.linspace(0, 1, len(q)), q[:, 1])]) for q in (inner, outer))
    m.quads("rubber", np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1)[:, ::way], tint="#1b1c1d")


def _sea_pump(m):
    with _ahead(m, .2, .5, .37):
        lathe(m, "chrome", [(0, 0), (.045, 0), (.045, .05), (.062, .055), (.062, .125), (.066, .125), (.066, .135), (.06, .137), (0, .137)], seg=24, tint=BRONZE)
        bolts(m, .054, 6, .136, .007, tint=BRONZE)
        pages.area(m, rounded(.05, .018, .003, 2), .1385, "satin", YELLOW), pages.words(m, "IMPELLER", 0, 0, .0075, .1392, BLACK, "satin")
    for s, way in ((1, [(.25, .59, .39), (.33, .59, .36), (.34, .62, .12), (.34, .75, .03)]), (-1, [(.17, .6, .31), (.13, .62, .24), (-.1, .6, .22), (-.3, .5, .3), (-.38, .4, .55), (-.345, .33, .72)])):
        hose(m, way, .022, "#1f2224" if s > 0 else "#2a3134")


def _wires(m):
    """The loom that runs along her port side to every sensor."""
    tube(m, "rubber", bent([(-.22, -.35, .61), (-.215, -.2, .645), (-.215, .3, .645), (-.15, .44, .7), (-.06, .42, .8)], .06), .011, 7, tint=BLACK)
    for k in range(6):
        v = -.4 + .16 * k
        tube(m, "rubber", [(-.17, v, .78), (-.185, v + .01, .8), (-.2, v + .02, .77), (-.215, v + .03, .66)], .005, 5, tint=BLACK), box(m, "satin", (-.178, v - .012, .77), (-.155, v + .012, .795), .003, tint=ORANGE)


# what goes out of it ------------------------------------------------------------------------------------------

def _bell(m, y, tint, seg=32):
    with _ahead(m, 0, y, .42):
        lathe(m, "satin", [(.1, -.12), (.245, -.12), (.255, -.02), (.265, -.02), (.265, 0), (.2, 0)], seg=seg, tint=tint)
        if seg > 20:
            bolts(m, .256, 14, -.001, .007)


def _gearbox(m, y, tint, slope, plain):
    """A gearbox, its coupling, and the shaft that runs down through its seal."""
    seg = 10 if plain else 28
    with _ahead(m, 0, y, .42):
        lathe(m, "satin", [(0, -.3), (.12, -.3), (.15, -.26), (.15, -.1), (.19, -.06), (.2, 0)], seg=seg, tint=tint)
    box(m, "satin", (-.12, y - .3, .17), (.12, y - .04, .42), .03, tint=tint)
    with m.at(0, y - .3, .3, tip=slope):
        with _ahead(m, 0, 0, 0):
            lathe(m, "chrome", [(0, -1.02), (.027, -1.02), (.027, -.1), (.045, -.1), (.045, -.07), (.085, -.07), (.085, -.045), (.08, -.043), (.08, -.04), (.085, -.038), (.085, -.01), (.05, -.01), (.05, 0)], seg=seg, tint=STEEL)
            if not plain:
                bolts(m, .067, 6, -.01, .009), bolts(m, .067, 6, -.079, .009)
                lathe(m, "rubber", [(.03, -.72), (.05, -.72), (.05, -.68), *[(.042 + .012 * (k % 2), -.67 + .012 * k) for k in range(9)], (.05, -.56), (.05, -.52), (.03, -.52)], seg=24)
                lathe(m, "chrome", [(.03, -.52), (.062, -.52), (.062, -.49), (.045, -.48), (.045, -.45), (.027, -.45)], seg=24, tint=BRONZE)
    if not plain:
        with _ahead(m, -.19, y - .28, .34):
            lathe(m, "chrome", [(0, 0), (.035, .005), (.035, .2), (0, .205)], seg=16, tint=BRONZE)
        box(m, "satin", (.02, y - .2, .56), (.1, y - .08, .62), .008, tint=BLACK), hose(m, [(.06, y - .19, .61), (.06, y - .3, .64), (.14, y - .34, .5), (.13, y - .22, .36)], .01, seg=8)
        lathe(m, "satin", [(.016, .55), (.018, .585), (.014, .59), (0, .59)], -.05, y - .16, seg=12, tint=YELLOW)


def _shaft(m, tint, slope, plain):
    _bell(m, -.5, tint, 12 if plain else 32), _gearbox(m, -.62, tint, slope, plain)


def _hybrid(m, tint, slope, plain):
    """The electric motor between engine and gearbox: a finned drum with three thick orange cables."""
    _bell(m, -.5, tint, 12 if plain else 32), _gearbox(m, -.98, tint, slope, plain)
    fins = [(.2, 0), (.235, -.005), (.235, -.03), *[(r, -.035 - .0125 * k) for k in range(23) for r in ((.215, .23) if k % 2 else (.23, .215))], (.235, -.325), (.235, -.35), (.2, -.36)]
    with _ahead(m, 0, -.62, .42):
        lathe(m, "satin", fins[::-1] if not plain else [(.2, -.36), (.235, -.36), (.235, 0), (.2, 0)], seg=12 if plain else 32, tint="#2f6f8f")
    if plain:
        return
    box(m, "satin", (-.1, -.92, .62), (.1, -.7, .7), .012, tint=BLACK)
    with m.at(0, -.81, .7):
        pages.area(m, rounded(.12, .07, .006, 2), .0008, "satin", YELLOW), pages.area(m, [(-.045, -.022), (.005, -.022), (-.02, .022)], .0016, "satin", BLACK), pages.words(m, "650 V", .03, 0, .016, .0016, BLACK, "satin")
    for k in range(3):
        v = -.76 - .055 * k
        rod(m, "chrome", (-.1, v, .66), (-.135, v, .66), .018, 10, tint=STEEL)
        tube(m, "satin", bent([(-.13, v, .66), (-.24, v, .66), (-.3, v - .02, .5), (-.3, v - .02, .24), (-.42, v - .02, .2)], .1, 4), .013, 9, tint=ORANGE)


def _pod(m, tint, slope, plain):
    """A short shaft under a guard, and behind it the top of the drive whose leg goes through the bottom."""
    seg = 12 if plain else 36
    _bell(m, -.5, tint, 12 if plain else 32)
    with _ahead(m, 0, -.62, .42):
        lathe(m, "satin", [(.075, -.3), (.075, -.07), (.1, -.05), (.2, 0)], seg=seg // 2, tint=BLACK)
    with m.at(0, -1.16, 0):
        lathe(m, "satin", [(.34, 0), (.34, .035), (.29, .045), (.28, .1), (.22, .12), (.21, .28)], seg=seg, tint=BLACK), pod(m, "satin", [(.26, .2, .21, 0, 4), (.34, .2, .24, .02, 5), (.5, .17, .23, .02, 5), (.56, .11, .15, .02, 4)], seg, tint=tint)
        if not plain:
            bolts(m, .315, 18, .035, .011), lathe(m, "chrome", [(.06, .55), (.06, .6), (.045, .62), (.045, .72), (0, .725)], 0, -.04, seg=18, tint=BLACK)
            hose(m, [(-.16, .1, .46), (-.3, .2, .44), (-.33, .5, .3)], .015), hose(m, [(.16, .05, .46), (.27, .15, .5), (.25, .6, .46)], .012, "#33505c")
            lathe(m, "satin", [(.016, .55), (.018, .585), (.014, .59), (0, .59)], .1, .08, seg=12, tint=YELLOW)
