"""A helm to sit at and steer from, for the boats the player owns: dashboard, wheel, throttles, joystick, screens, switches, start buttons.
What else belongs to one is in helms_more.py (autopilot, radio, compass, seat), and what is drawn on it in helm_pages.py.

station() puts all of it together and is what a boat asks for. Its frame: x is starboard, whoever steers looks to +y, z = 0 is the floor, and the front edge of the
dashboard runs along y = 0. Everything that can be used is a part of its own (m.part). plain=None, which is usual, draws it with every care in the boat the player
owns (m.live) and simply in the boat at rest; True or False settles it.

Above 0 a wheel turns to starboard, a lever goes ahead, a switch is on.
"""
from collections import namedtuple

import numpy as np

import shop.stuffs
from shop.mesh import net_normals
from shop.outline import circle, fill, oblong, rounded
from shop.solids import beam, box, lathe, plate, tube

from . import helm_pages as pages
from .helm_pages import of
from .marine import pod, slab

shop.stuffs.add("atlas_page", None, gain=1., rough=.25, dirt=0., glow="tint", lights=False)          # the face of a screen: its picture runs from 0 to 1 over it
shop.stuffs.add("satin", None, gain=1., rough=.42, dirt=.35)          # smooth moulded housings without a grain
shop.stuffs.add("hide", "plastic", .3, rough=1.5, bump=.8)          # fine leather, and what is made to look like it

Look = namedtuple("Look", "skin roll deck panel stitch metal seat piping foot", defaults=("#202326", "#8d877c", "#2b2f32", "#0b0d0f", "#c9c2b2", "silver", "#d8d3c6", "#5c5850", "#dcd9d0"))
MODERN = Look()

EDGE, BACK, TOP = (.012, .777), (.212, .835), (.352, 1.117)          # the dashboard from the side, as (y, z): where its deck begins and ends, and the top of the panel with the screens
DECK, PANEL = (float(np.degrees(np.arctan2(b[1] - a[1], b[0] - a[0]))) for a, b in ((EDGE, BACK), (BACK, TOP)))
SIZES = {16: (.354, .2), 12: (.266, .15), 9: (.2, .113), 7: (.155, .09)}          # inches, and the picture's width and height in metres
SWITCHES = ("nav_lights", "deck_lights", "cabin_lights", "blower", "bilge", "horn", "windlass", "wipers")
CALLED = dict(nav_lights="Navigation lights", deck_lights="Deck lights", cabin_lights="Cabin lights", blower="Engine room blower", bilge="Bilge pump", horn="Horn", windlass="Windlass",
              wipers="Wipers", autopilot="Autopilot")
SHORT = dict(nav_lights="NAV", deck_lights="DECK", cabin_lights="CABIN", blower="BLOW", bilge="BILGE", horn="HORN", windlass="ANCH", wipers="WIPE")
SIDES = {1: ("",), 2: ("port", "starboard")}


def simple(m, plain):
    """Whether to draw a thing plainly, if nobody said."""
    return not m.live if plain is None else plain


def _named(what, side):
    return f"{what}_{side}" if side else what


def on_deck(m, x, v=.1, up=0.):
    """A frame on the dashboard's deck, v metres from its front edge: x to starboard, y forward, z out of it."""
    c, s = np.cos(np.radians(DECK)), np.sin(np.radians(DECK))
    return m.at(x, EDGE[0] + v * c - up * s, EDGE[1] + v * s + up * c, tip=DECK)


def on_panel(m, x, v=.16, up=0.):
    """A frame on the raked panel behind it, v metres up from its foot: x to starboard, y up, z towards the eye."""
    c, s = np.cos(np.radians(PANEL)), np.sin(np.radians(PANEL))
    return m.at(x, BACK[0] + v * c - up * s, BACK[1] + v * s + up * c, tip=PANEL)


# the dashboard ------------------------------------------------------------------------------------------------

def _skin(m, stuff, line, x0, x1, tint, cut=.5):
    """A strip from x0 to x1 over a line in (y, z) that runs from its foot up, seen from -y."""
    x = np.linspace(x0, x1, max(2, int((x1 - x0) / cut) + 2))
    p = np.array([[(u, *q) for u in x] for q in line], float)
    m.grid(stuff, p, net_normals(p), tint=tint)


def _seam(m, line, x0, x1, tint, plain):
    """Two rows of stitches over the leather, along x, at (y, z) with the way out of it."""
    if plain:
        return
    x = np.arange(x0 + .01, x1 - .01, .0095)
    for y, z, a, b in line:
        across, long = np.array([0, b, -a]) * .0006, np.array([.0062, 0, 0])
        p = np.column_stack([x, 0 * x + y + a * .0011, 0 * x + z + b * .0011])
        m.quads("hide", np.stack([p - across, p + long - across, p + long + across, p + across], 1), tint=tint)


def dash(m, x0=-.8, x1=.8, hood=(-.75, .75), deep=.8, look=MODERN, foot=True, ends=True, rest=True, plain=None):
    """A modern dashboard from x0 to x1, its front edge along y = 0: a padded roll, a deck for what one holds, and on it the hood, from hood[0] to hood[1], with the raked panel for
    the screens under a stitched brow. deep: how far forward it goes. foot: the wall under it. ends: its two sides. rest: a bar for the feet. 1,900 triangles, 300 plain."""
    plain = simple(m, plain)
    a = np.radians(np.linspace(-100, 62, of(plain, 4, 10)))
    roll = [(.03, .668), *np.column_stack([.012 - .05 * np.maximum(np.cos(a), 0) ** .6, .724 + .053 * np.sin(a)])[1:], EDGE]
    _skin(m, "hide", roll, x0, x1, look.roll)
    _seam(m, [(-.0365, .742, -.95, .3), (-.0365, .712, -.97, -.2)], x0, x1, look.stitch, plain)
    _skin(m, "satin", [EDGE, BACK], x0, x1, look.deck)
    _skin(m, "hide", [BACK, (.24, .846), (deep, .872)], x0, x1, look.skin)
    if foot:
        _wall(m, x0, x1, look)
    side = np.array([(.21, 0), (deep, 0), (deep, .872), (.24, .846), BACK, EDGE, *roll[-2::-1], (.15, .6), (.15, .1), (.21, .1)] if foot else [(deep, .668), (deep, .872), (.24, .846), BACK, EDGE, *roll[-2::-1]])
    for x, s in ((x0, -1), (x1, 1)) if ends else ():
        p, t = fill(side)
        m.put("gelcoat", np.column_stack([np.full(len(p), x), p]), t[:, ::s], np.tile((s, 0., 0), (len(p), 1)), tint=look.skin)
    low = 0 if foot else .668
    m.quads("gelcoat", [[(x1, deep, low), (x0, deep, low), (x0, deep, .872), (x1, deep, .872)]], tint=look.skin)
    if hood:
        _hood(m, *hood, deep, look, plain)
    if rest:
        half = min(.42, (x1 - x0) / 2 - .1)
        tube(m, "chrome", [(-half, .16, .2), (-half, .03, .2), (half, .03, .2), (half, .16, .2)], .014, of(plain, 5, 10), end="none", tint=look.metal)


def _wall(m, x0, x1, look):
    """The wall under a dashboard, set back for the knees and again for the toes."""
    _skin(m, "gelcoat", [(.15, .1), (.15, .6), (.03, .668)], x0, x1, look.skin), _skin(m, "plastic", [(.21, 0), (.21, .1)], x0, x1, "black")
    m.quads("plastic", [[(x0, .21, .1), (x0, .15, .1), (x1, .15, .1), (x1, .21, .1)][::-1]], tint="black")


def _hood(m, a, b, deep, look, plain):
    """The raised part with the screens: the panel, the brow over it, and a fin at either end."""
    brow = [(.352, 1.117), (.318, 1.136), (.303, 1.146), (.299, 1.157), (.305, 1.168), (.322, 1.175)]
    top = [(.322, 1.175), (.42, 1.168), (.58, 1.1), (deep - .05, .872)]
    _skin(m, "smoked" if not plain else "plastic", [BACK, TOP], a, b, look.panel)
    _skin(m, "hide", brow[::2] + brow[-1:] if plain else brow, a, b, look.skin), _skin(m, "hide", top, a, b, look.skin)
    _seam(m, [(.334, 1.1745, .07, 1), (.346, 1.1738, .07, 1)], a, b, look.stitch, plain)
    fin = np.array([(.19, .82), (.206, .842), (.31, 1.128), (.292, 1.14), (.29, 1.165), (.306, 1.184), (.34, 1.188), (.43, 1.178), (.59, 1.108), (deep - .03, .86)])
    for x in (a - .024, b):
        with m.at(x + .024, 0, 0, turn=90):
            plate(m, "hide", fin if not plain else fin[[0, 2, 4, 6, 8, 9]], .024, tint=look.skin, limit=30)


# what one holds -----------------------------------------------------------------------------------------------

def _hoop(m, r, a, b, seg, sides, tint, swell=.14):
    """The rim of a wheel, oval in section and thicker where the hands go, and where its inner side faces the eye: for the stitching."""
    u, v = np.linspace(0, 2 * np.pi, seg + 1), np.linspace(0, 2 * np.pi, sides + 1)
    grip = 1 + swell * sum(np.exp(-((np.degrees(u) - at + 180) % 360 - 180) ** 2 / 260) for at in (22, 158))
    flat = 1 - .035 * np.exp(-((np.degrees(u) - 270) / 34) ** 2)          # a little flatter at its foot, where the knees are
    out = r * flat + np.outer(np.cos(v), a * grip)
    p = np.stack([out * np.cos(u), out * np.sin(u), np.outer(np.sin(v), b * grip)], -1)
    n = np.stack([np.outer(np.cos(v), np.cos(u)), np.outer(np.cos(v), np.sin(u)), np.outer(np.sin(v), np.ones(seg + 1))], -1)
    m.grid("hide", p, n, np.stack(np.broadcast_arrays(u * r, (v * a)[:, None]), -1), tint=tint)
    return lambda t, turn: (np.column_stack([np.cos(t), np.sin(t), 0 * t]) * (np.interp(t, u, r * flat + np.cos(turn) * a * grip))[:, None] + np.column_stack([0 * t, 0 * t, np.sin(turn) * b * np.interp(t, u, grip)]))


def wheel(m, station=1, x=0., y=-.12, z=.875, r=.19, tilt=62., look=MODERN, plain=None):
    """A steering wheel, its middle at x, y, z, leaning towards whoever holds it: a leather rim with the seam along its inside, three slotted spokes of brushed metal, a padded
    hub. 3,500 triangles, 330 plain. Part: wheel_<station>."""
    plain = simple(m, plain)
    with m.at(x, y, z, tip=tilt):
        lathe(m, "satin", [(.05, -.2), (.043, -.12), (.034, -.075), (.03, -.045)], seg=of(plain, 8, 20), tint=look.skin)
    with m.part(f"wheel_{station}", at=(x, y, z), tip=tilt, role="wheel", kind="turn", axis=(0, 0, -1), to=(-540, 540), label="Wheel", station=station):
        on = _hoop(m, r, .0165, .0145, of(plain, 22, 72), of(plain, 5, 12), look.skin)
        for way, reach in ((0, r), (180, r), (270, r * .965)):
            _spoke(m, way, reach - .012, look, plain)
        lathe(m, "chrome", [(.03, -.05), (.05, -.034), (.052, -.016), (.0475, -.012), (.045, -.0135)], seg=of(plain, 10, 32), tint=look.metal)
        lathe(m, "hide", [(.047, -.02), (.0455, -.002), (.036, .005), (.022, .007), (0, .0075)], seg=of(plain, 10, 32), limit=50, tint=look.skin)
        if not plain:
            _dressed(m, on, look)


def _spoke(m, way, reach, look, plain):
    with m.at(turn=way):
        for s in (-1, 1):
            beam(m, "chrome", (.035, s * .016, -.021), (reach, s * .0115, -.002), .011, .005, bevel=of(plain, 0, .0015), cut=1, end="none", tint=look.metal)
        if not plain:
            box(m, "chrome", (.118, -.011, -.013), (.13, .011, -.0075), .001, tint=look.metal)


def _dressed(m, on, look):
    """The cross stitches inside the rim, metal rings where the grips end, a mark at the top of the rim and a star on the hub."""
    t = np.linspace(0, 2 * np.pi, 109)[:-1]
    a, b = on(t, np.radians(152)), on(t, np.radians(128))
    inward = np.column_stack([-np.cos(t), -np.sin(t), 0 * t]) * .0007 + (0, 0, .0006)
    near, far, step = a + inward, b + inward, np.roll(np.arange(108), -1)
    way = np.column_stack([-np.sin(t), np.cos(t), 0 * t]) * .0006
    for p, q in ((near, far[step]), (near[step], far)):
        m.quads("hide", np.stack([p - way, p + way, q + way, q - way], 1)[:, ::-1], tint=look.stitch)
    for at in (-4, 48, 132, 184):
        u = np.radians(at)
        ring = np.linspace(0, 2 * np.pi, 17)
        q = np.array([on(np.array([u % (2 * np.pi)]), v)[0] for v in ring])
        mid = q[:-1].mean(0)
        tube(m, "chrome", mid + (q - mid) * 1.035, .0016, 4, end="none", tint=look.metal)
    pages.stroke(m, on(np.radians(np.linspace(87, 93, 4)), np.pi / 2)[:, :2], .0065, .0158, tint=look.stitch, stuff="hide")
    for k in range(4):
        with m.at(0, 0, .0083, turn=90 * k):
            pages.area(m, [(0, .019), (-.0035, .0035), (0, 0), (.0035, .0035)], stuff="chrome", tint=look.metal)


def throttle(m, station=1, x=.36, v=.1, count=2, look=MODERN, plain=None):
    """Electronic throttles on the deck: a low binnacle, for each engine a lever on its drum, lights and two buttons. 2,600 triangles for two, 260 plain.
    Parts: throttle_<station>_port and _starboard, or throttle_<station> for one engine. Ahead is above 0."""
    plain, half = simple(m, plain), .036 * count
    with on_deck(m, x, v):
        slab(m, "satin", rounded(2 * half + .05, .18, .022, of(plain, 1, 5)), .024, .03, .007, under=False, tint=look.skin)
        slab(m, "chrome", rounded(2 * half + .056, .186, .025, of(plain, 1, 5)), .006, .008, .002, under=False, tint=look.metal)
        for a, b in ((-half - .012, -half + .004), (half - .004, half + .012)):
            with m.at(a, .012, .026, lean=90):
                lathe(m, "satin", [(.034, 0), (.036, .003), (.036, b - a - .003), (.034, b - a), (0, b - a)], seg=of(plain, 8, 28), tint=look.skin), _disc(m, .034, of(plain, 8, 28), look.skin)
        if not plain:
            _marks(m, half)
        for side, s in zip(SIDES[count], (-1, 1) if count == 2 else (0,)):
            _lever(m, f"throttle_{station}", side, s, station, look, plain)


def _marks(m, half):
    """What is written beside the levers, and the two buttons before them with their lights."""
    for text, y in (("F", .066), ("N", .012), ("R", -.042)):
        pages.words(m, text, half + .018, y, .006, .0245, pages.LIT)
    for s, what, tint in ((-1, "SYNC", pages.GREEN), (1, "DOCK", pages.DIM)):
        slab(m, "rubber", rounded(.026, .013, .004, 2, s * .024, -.064), .0265, .004, .001, under=False, tint="black"), pages.words(m, what, s * .024, -.064, .004, .0268, pages.DIM)
        pages.area(m, circle(.002, 8) + (s * .024, -.05), .0248, tint=tint)


def _disc(m, r, seg, tint):
    """The flat side of a drum, looking down its axis."""
    q = np.insert(circle(r, seg), 2, 0, 1)
    m.put("satin", q, [(0, j + 1, j) for j in range(1, seg - 1)], np.tile((0, 0, -1.), (seg, 1)), tint=tint)


def _lever(m, name, side, s, station, look, plain):
    """One lever: a drum across, a flat arm of polished metal, and a soft grip that closes up with its neighbour's."""
    said = f"{side.capitalize()} throttle" if side else "Throttle"
    seg = of(plain, 8, 24)
    with m.part(_named(name, side), at=(s * .0165, .012, .026), role="throttle", kind="turn", axis=(-1, 0, 0), to=(-55, 65), label=said, station=station, side=side, ahead=12):
        with m.at(-.0145, 0, 0, lean=90):
            lathe(m, "chrome", [(0, 0), (.03, 0), (.033, .002), (.033, .027), (.03, .029), (0, .029)], seg=seg, tint=look.metal)
        beam(m, "chrome", (s * .003, 0, .026), (s * .012, .002, .118), .011, .024, up=(0, 1, 0), bevel=of(plain, 0, .003), cut=1, end="none", taper=.8, tint=look.metal)
        with m.at(s * .0095 - .0235, .002, .129, lean=90):
            lathe(m, "hide", [(0, -.0005), (.011, 0), (.0155, .004), (.0172, .014), (.0172, .034), (.0155, .043), (.011, .047), (0, .0475)], seg=seg, limit=50, tint=look.skin)
            if not plain:
                for h in (.0075, .0395):
                    tube(m, "chrome", np.insert(circle(.0169, 25), 2, h, 1)[[*range(25), 0]], .0009, 4, end="none", tint=look.metal)


def joystick(m, station=1, x=.5, v=.1, look=MODERN, plain=None):
    """A joystick for docking in its ring, with a knob that is twisted too, and two buttons. 1,300 triangles, 130 plain. Part: joystick_<station>, which leans about axis (ahead)
    and sideways (to starboard) and turns about twist (clockwise)."""
    plain = simple(m, plain)
    seg = of(plain, 8, 28)
    with on_deck(m, x, v):
        lathe(m, "chrome", [(.048, 0), (.048, .006), (.044, .01), (.037, .011)], seg=seg, tint=look.metal)
        if not plain:
            pages.stroke(m, circle(.0405, 36), .0016, .0114, True, tint=pages.BLUE)
            for s, what in ((-1, "HOLD"), (1, "DOCK")):
                slab(m, "rubber", rounded(.026, .013, .004, 2, s * .02, -.064), .004, .005, .001, under=False, tint="black"), pages.words(m, what, s * .02, -.064, .004, .0044, pages.DIM)
        with m.part(f"joystick_{station}", at=(0, 0, .008), role="joystick", kind="turn", axis=(-1, 0, 0), sideways=(0, 1, 0), twist=(0, 0, -1), to=(-18, 18), label="Joystick", station=station):
            lathe(m, "rubber", [(.037, .001), (.03, .012), (.03, .015), (.022, .021), (.022, .024), (.014, .031), (.0085, .034)], seg=seg, limit=30, tint="#26292b")
            lathe(m, "chrome", [(.008, .03), (.008, .058)], seg=seg // 2, tint=look.metal)
            pod(m, "hide", [(.052, .009, .009), (.058, .0165, .0165), (.074, .0205, .021), (.09, .0205, .0215), (.1, .0165, .0175), (.1045, .009, .01)], seg, tint=look.skin)
            if not plain:
                tube(m, "chrome", np.insert(circle(.0206, 29), 2, .081, 1)[[*range(29), 0]], .0011, 4, end="none", tint=look.metal)
                pages.stroke(m, [(-.0035, -.002), (0, .0025), (.0035, -.002)], .0012, .1048, tint=pages.LIT, stuff="smooth")


# what one presses ---------------------------------------------------------------------------------------------

def switches(m, station=1, x=-.34, v=.1, what=SWITCHES, look=MODERN, plain=None, rows=1):
    """A bank of rocker switches in rows, each with its sign, a word and a light that only shows while it is on. 260 triangles a switch, 30 plain.
    Parts: switch_<station>_<what>, and on each, switch_<station>_<what>_light."""
    plain, wide = simple(m, plain), -(-len(what) // rows)
    w, h = .0285 * wide + .014, .072 * rows
    with on_deck(m, x, v):
        slab(m, "satin", rounded(w, h, .007, of(plain, 1, 3)), .005, .006, .0015, under=False, tint="#111315")
        for k, name in enumerate(what):
            with m.at((k % wide - (wide - 1) / 2) * .0285, ((rows - 1) / 2 - k // wide) * .072 + .005):
                _rocker(m, name, station, plain)


def _rocker(m, name, station, plain):
    if not plain:
        slab(m, "satin", rounded(.0262, .05, .003, 2), .0072, .003, .001, under=False, tint="#2a2e31")
        pages.words(m, SHORT[name], 0, -.0335, .0043, .0056, "#a9b2b4")
    with m.part(f"switch_{station}_{name}", at=(0, 0, .006), role="switch", kind="turn", axis=(-1, 0, 0), to=(0, 16), label=CALLED[name], what=name, station=station, light=f"switch_{station}_{name}_light"):
        side = np.array([(-.0215, 0), (.0215, 0), (.0215, .0095), (0, .0052), (-.0215, .0022)])
        a, b = -.0108, .0108
        for (p, q), (u, w) in zip(side[2:], [*side[3:], side[0]]):
            m.quads("satin", [[(a, u, w), (b, u, w), (b, p, q), (a, p, q)]], tint="#16181a")
        m.quads("satin", [[(b, *side[1]), (a, *side[1]), (a, *side[2]), (b, *side[2])]], tint="#16181a")
        for s, u in ((-1, a), (1, b)):
            m.put("satin", np.insert(side, 0, u, 1), np.array([(0, 1, 2), (0, 2, 3), (0, 3, 4)])[:, ::s], tint="#16181a")
        if not plain:
            lean = np.degrees(np.arctan2(.0043, .0215))
            with m.at(0, .011, .0074, tip=lean):
                pages.sign(m, name, .0062, .0006)
            with m.at(0, -.0125, .004, tip=8):
                pages.area(m, rounded(.011, .0036, .0015, 2), .0003, stuff="satin", tint="#4a2012")
                with m.part(f"switch_{station}_{name}_light", at=(0, 0, .0006), role="light", kind="show", label="", station=station):
                    pages.area(m, rounded(.011, .0036, .0015, 2), tint=pages.AMBER)


def starters(m, station=1, x=.64, v=.1, count=2, look=MODERN, plain=None):
    """For each engine a button to start and one to stop it, each between two cheeks that keep an elbow off. 900 triangles for two engines, 100 plain.
    Parts: start_<station>_<side>, stop_<station>_<side>, and a light on each that shows while the engine runs: start_<station>_<side>_light."""
    plain = simple(m, plain)
    with on_deck(m, x, v):
        slab(m, "satin", rounded(.05 * count + .006, .13, .009, of(plain, 1, 3)), .005, .006, .0015, under=False, tint="#111315")
        for side, s in zip(SIDES[count], (-1, 1) if count == 2 else (0,)):
            with m.at(s * .024, 0, .005):
                if not plain:
                    pages.words(m, dict(port="PORT", starboard="STBD").get(side, "ENGINE"), 0, .0555, .0055, .0004, "#a9b2b4"), pages.words(m, "START", 0, .008, .0042, .0004, pages.GREEN), pages.words(m, "STOP", 0, -.0565, .0042, .0004, pages.RED)
                for what, y, tint in (("start", .031, "#1f8a48"), ("stop", -.033, "#b3261a")):
                    _button(m, what, station, side, y, tint, look, plain)


def _button(m, what, station, side, y, tint, look, plain):
    seg, half = of(plain, 8, 24), .0165
    with m.at(0, y):
        if not plain:
            for s in (-1, 1):
                slab(m, "chrome", rounded(.004, .034, .0015, 2, s * (half + .002), 0), .011, .0112, .0012, under=False, tint=look.metal)
        lathe(m, "chrome", [(.0145, 0), (.0145, .003), (.0122, .0038), (.0118, 0)], seg=seg, tint=look.metal)
        name = _named(f"{what}_{station}", side)
        with m.part(name, at=(0, 0, .005), role=what, kind="press", axis=(0, 0, -1), to=(0, .0035), label=f"{what.capitalize()} {side} engine".replace("  ", " "), station=station, side=side, light=f"{name}_light"):
            lathe(m, "satin", [(.0112, -.005), (.0112, .0015), (.0095, .003), (0, .0027)], seg=seg, limit=50, tint=tint)
            if what == "start" and not plain:
                with m.part(f"{name}_light", at=(0, 0, .0034), role="light", kind="show", station=station, side=side):
                    pages.stroke(m, circle(.0078, 18), .0016, 0, True, tint="#8ff0ae")


# what one looks at --------------------------------------------------------------------------------------------

def screen(m, name, w, h, page="chart", label="Screen", look=MODERN, plain=None, keys=True, **more):
    """A glass display flat in the frame at hand (x right, y up, z out), its picture w by h metres: a slab of black glass with a thin rim, and a face of its own.
    500 triangles and its page, 60 plain. Parts: <name>, and on it <name>_page, which shows something until the game draws on the face."""
    plain = simple(m, plain)
    low = .012 if keys else .005
    outer = rounded(w + .018, h + .012 + low, .009, of(plain, 1, 4), 0, (.006 - low) / 2)
    slab(m, "chrome", outer, .0035, .004, .001, under=False, tint="#3a3e41")
    slab(m, "smoked", outer * ((w + .0155) / (w + .018), (h + low + .0095) / (h + low + .012)), .008, .006, .0018, under=False, tint="#08090a")
    with m.part(name, at=(0, 0, .0092), role="screen", kind="screen", axis=(0, 0, 1), label=label, size=[w, h], page=page, **more):
        q = np.insert(oblong(w, h), 2, 0, 1)
        m.quads("atlas_page", [q], [(0, 0), (1, 0), (1, 1), (0, 1)], tint="#0a1a22")
        with m.part(f"{name}_page", at=(0, 0, .001), role="page", kind="show"):
            pages.page(m, page, w, h, plain)
    if keys and not plain:
        for k in range(5):
            pages.stroke(m, circle(.0017, 8, (k - 2) * .016, -h / 2 - .0068), .0005, .0083, True, tint=pages.DIM)


def screens(m, station=1, what=(("engine", 7), ("chart", 16), ("radar", 16), ("systems", 12)), middle=None, look=MODERN, plain=None):
    """A row of displays on the raked panel: (page, inches) from port to starboard. middle: where the middle of the row is; None puts the largest ones before the wheel.
    Returns from where to where the row reaches, and where a 7 inch one stands, which has room under it for the autopilot. Parts: screen_<station>_<1, 2, ...>."""
    gap, sizes = .012, [SIZES[i] for _, i in what]
    edge, inch = np.cumsum([0] + [w + .018 + gap for w, _ in sizes]), np.array([i for _, i in what])
    at = (edge[:-1] + edge[1:] - gap) / 2
    shift = at[inch == inch.max()].mean() if middle is None else (edge[-1] - gap) / 2 - middle
    for k, ((page, inches), (w, h), x) in enumerate(zip(what, sizes, at - shift), 1):
        with on_panel(m, x, .158 if inches > 7 else .232):
            screen(m, f"screen_{station}_{k}", w, h, page, f"{page.capitalize()} screen", look, plain, station=station)
    return -shift, edge[-1] - gap - shift, next(iter((at - shift)[inch == 7]), None)
