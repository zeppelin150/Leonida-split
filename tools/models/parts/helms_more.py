"""The rest of a helm: autopilot, radio, compass and seat, and station(), which puts a whole one together. helms.py has the dashboard and what one steers with."""
import numpy as np

from shop.outline import circle, rounded
from shop.solids import box, lathe, rod, tube

from . import helm_pages as pages, helms
from .helms import MODERN, of, on_deck, on_panel, simple
from .marine import bent, pod, slab
from .walls import aside


def _key(m, x, y, w, h, text, high=.0045, tint="#2b2f32"):
    """A rubber key with a word on it."""
    slab(m, "rubber", rounded(w, h, min(w, h) * .3, 2, x, y), .0095, .003, .001, under=False, tint=tint)
    if text:
        pages.words(m, text, x, y, high, .0099, pages.LIT)


def _knob(m, x, y, r, seg, metal="silver"):
    lathe(m, "chrome", [(r * 1.15, .006), (r * 1.1, .009), (r, .01), (r * .95, .02), (r * .8, .022), (0, .0215)], x, y, seg=seg, tint=metal)


def autopilot(m, station=1, x=-.62, v=.1, look=MODERN, plain=None, on=on_deck):
    """The head of the autopilot: a small display with the course, keys round it and a knob. on: on_deck or on_panel. 900 triangles, 40 plain. Part: switch_<station>_autopilot, its key AUTO."""
    plain = simple(m, plain)
    with on(m, x, v):
        slab(m, "satin", rounded(.118, .1, .01, of(plain, 1, 4)), .008, .009, .002, under=False, tint="#111315")
        with m.at(0, 0, .0085):
            pages.area(m, rounded(.07, .042, .003, 2, -.018, .022), tint="#0d2028")
            if not plain:
                pages.words(m, "012", -.018, .018, .02, .0012, pages.LIT), pages.words(m, "STANDBY", -.018, .0375, .0042, .0012, pages.AMBER)
        if plain:
            return
        for k, text in enumerate(("-10", "-1", "+1", "+10")):
            _key(m, -.043 + .0225 * k, -.014, .019, .012, text)
        _key(m, -.0235, -.034, .042, .014, "STANDBY"), _knob(m, .039, .022, .0125, 24, look.metal)
        with m.part(f"switch_{station}_autopilot", at=(.028, -.034, 0), role="switch", kind="press", axis=(0, 0, -1), to=(0, .0015), label="Autopilot", what="autopilot", station=station,
                    light=f"switch_{station}_autopilot_light"):
            _key(m, 0, 0, .042, .014, "AUTO", tint="#1d4a63")
            with m.part(f"switch_{station}_autopilot_light", at=(.016, 0, .01), role="light", kind="show", station=station):
                pages.area(m, circle(.0016, 8), tint=pages.GREEN)


def radio(m, x=-.6, v=.1, look=MODERN, plain=None):
    """A marine radio with its display and knobs, and to port of it the handset in its clip, on a coiled cord. .26 m wide. 3,900 triangles, 90 plain."""
    plain = simple(m, plain)
    with on_deck(m, x, v):
        slab(m, "satin", rounded(.165, .08, .009, of(plain, 1, 4), .045, .01), .009, .01, .0025, under=False, tint="#15181a")
        pages.area(m, rounded(.07, .042, .003, 2, .035, .021), .0095, tint="#3a2a10")
        with m.at(-.07):
            pod(m, "satin", [(.006, .022, .04, 0, 4), (.014, .0265, .047, 0, 4), (.026, .0255, .046, 0, 4), (.033, .019, .038, 0, 4)], of(plain, 8, 24), tint="#1a1d1f")
        if plain:
            return
        pages.words(m, "16", .022, .018, .022, .0105, pages.AMBER), pages.words(m, "25W", .055, .027, .006, .0105, pages.AMBER), pages.words(m, "INTL", .055, .013, .005, .0105, pages.AMBER)
        _knob(m, .098, .03, .0115, 24, "charcoal"), _knob(m, .098, -.007, .0115, 24, "charcoal")
        for k, text in enumerate(("16", "SCAN", "WX", "MENU")):
            _key(m, .008 + .0195 * k, -.014, .017, .011, text, .0038, tint="#8f2a20" if k == 0 else "#2b2f32")
    _handset(m, x - .07, v)


def _handset(m, x, v):
    """What one talks into: a grille, the key at its side, the clip under it and the cord back to the radio."""
    with on_deck(m, x, v):
        box(m, "chrome", (-.014, -.02, 0), (.014, .03, .008), .002, hide="b", tint="silver")
        for k in range(5):
            slab(m, "rubber", rounded(.024 - .003 * abs(k - 2), .0022, .001, 1, 0, .012 + .0055 * k), .0342, .002, .0004, under=False, tint="#050606")
        box(m, "rubber", (-.0295, -.012, .013), (-.0255, .022, .026), .0015, tint="#33383b")
        way = bent([(0, -.046, .017), (.004, -.083, .012), (.05, -.095, .012), (.063, -.07, .01), (.064, -.03, .005)], .03, 5)
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(way, axis=0), axis=1))])
        t = np.linspace(0, run[-1], 24 * 8 + 1)
        mid = np.column_stack([np.interp(t, run, way[:, k]) for k in range(3)])
        ahead = np.gradient(mid, axis=0)
        ahead /= np.linalg.norm(ahead, axis=1)[:, None]
        side = np.cross(ahead, (0, 0, 1.))
        turn, r = np.arange(len(t)) * 2 * np.pi / 8, .0052 * np.clip(np.minimum(t, run[-1] - t) / .008, 0, 1)
        tube(m, "rubber", mid + side * (r * np.cos(turn))[:, None] + np.cross(side, ahead) * (r * np.sin(turn))[:, None], .0016, 4, end="none", tint="#0c0d0e")


def compass(m, station=1, x=0., y=.43, z=1.166, look=MODERN, plain=None):
    """A compass under its dome, on the brow before the wheel. 1,500 triangles, 120 plain. Part: compass_<station>, the card: turn it by her heading, 90 for east. The red line behind it shows where the bow is."""
    plain = simple(m, plain)
    seg = of(plain, 10, 32)
    with m.at(x, y, z):
        lathe(m, "satin", [(.058, -.02), (.058, .006), (.054, .014), (.049, .02), (.046, .021), (.046, .014), (0, .012)], seg=seg, tint=look.skin)
        lathe(m, "chrome", [(.0495, .0195), (.0505, .022), (.0475, .0235), (.046, .021)], seg=seg, tint=look.metal)
        with m.part(f"compass_{station}", at=(0, 0, .03), role="compass", kind="turn", axis=(0, 0, 1), to=(-360, 360), label="Compass", station=station):
            lathe(m, "smooth", [(.041, -.012), (.0415, -.001), (.039, .0005), (0, .003)], seg=seg, tint="#101315")
            if not plain:
                _card(m)
        if not plain:
            box(m, "smooth", (-.0008, .0425, .022), (.0008, .0445, .034), 0, tint="#d8452c")
            a = np.linspace(0, np.pi / 2, 9)
            lathe(m, "glass", [(.0458 * np.cos(u), .0225 + .0458 * np.sin(u) * .82) for u in a], seg=seg, limit=60, tint="#9fb6bd", fade=.16)


def _card(m):
    """The compass's card: marks every ten degrees on its slope and its rim, the letters on top."""
    for k in range(36):
        with m.at(turn=10 * k):
            pages.stroke(m, [(0, .034 if k % 3 else .031), (0, .0385)], .0009 if k % 3 else .0014, .0012, stuff="smooth", tint="white")
    for k, text in enumerate("NWSE"):
        with m.at(turn=90 * k):
            pages.words(m, text, 0, .0235, .0085, .0024, "#e8553c" if text == "N" else "white", "smooth")


# the seat -----------------------------------------------------------------------------------------------------

def _stops(half, lines, near, plain):
    """Where a cushion's net is cut: closer towards its edges and beside each seam."""
    if plain:
        return half * np.sin(np.linspace(-np.pi / 2, np.pi / 2, 7))
    fine = half * np.sin(np.linspace(-np.pi / 2, np.pi / 2, 13))
    seams = [v + d for v in lines for d in (-near, -near * .4, 0, near * .4, near)]
    keep = [v for v in fine if all(abs(v - s) > near * 1.3 for s in lines)]
    return np.array(sorted([*keep, *seams]))


def cushion(m, w=.56, long=.46, thick=.1, across=(), down=(), wing=.03, tint="#d8d3c6", stitch=None, plain=False):
    """A padded cushion about 0, 0 with its underside at z = 0: wings that rise at its sides, seams across it at y and down it at x. 700 to 1,600 triangles, 130 plain."""
    x, y = _stops(w / 2, down, .007, plain), _stops(long / 2, across, .007, plain)
    u, v = np.meshgrid(x, y)
    puff = (1 - np.abs(2 * u / w) ** 7) ** .4 * (1 - np.abs(2 * v / long) ** 7) ** .4
    side = np.clip((np.abs(u) / (w / 2) - .58) / .3, 0, 1)
    z = (thick + wing * side * side * (3 - 2 * side)) * puff
    for c, at, reach in [(v, a, np.abs(u) < w * .37) for a in across] + [(u, a, True) for a in down]:
        z = z - np.exp(-((c - at) / .0042) ** 2) * .007 * reach * (puff > .5) * (not plain)
    m.grid("hide", np.stack([u, v, z], -1), tint=tint)
    for at in down if stitch and not plain else ():
        for d in (-.009, .009):
            t = np.arange(-long * .42, long * .42, .011)
            h = [np.interp(t + e, y, z[:, np.abs(x - at - d).argmin()]) + .0009 for e in (0, .0075)]
            p, q = np.column_stack([0 * t + at + d, t, h[0]]), np.column_stack([0 * t + at + d, t + .0075, h[1]])
            m.quads("hide", np.stack([p - (.0007, 0, 0), p + (.0007, 0, 0), q + (.0007, 0, 0), q - (.0007, 0, 0)], 1), tint=stitch)


def seat(m, station=1, x=0., y=-.8, z=0., wide=.6, places=1, high=.58, look=MODERN, plain=None):
    """A helm seat on its pedestal: cushion, a front roll that folds up to lean on, a back with wings, arms. wide: of one place; two stand side by side on one base.
    y is the middle of the cushion, high its top. 7,500 triangles, 700 plain. Parts for each place: seat_<station>, which slides, and on it seat_<station>_roll.
    The second place is seat_<station>b. Somebody in it has their eyes .75 m over its top."""
    plain = simple(m, plain)
    with m.at(x, y, z):
        half = wide * places / 2
        pod(m, "gelcoat", [(0, half * .5, .2, 0, 5), (.03, half * .48, .19, 0, 5), (high * .5, half * .36, .145, 0, 5), (high - .18, half * .5, .17, 0, 5)], of(plain, 12, 36), tint=look.foot)
        slab(m, "chrome", rounded(half + .06, .46, .05, of(plain, 1, 5)), .012, .012, .004, under=False, tint=look.metal)
        box(m, "plastic", (-half * .82, -.2, high - .18), (half * .82, .2, high - .155), .004, tint="black")
        for k in range(places):
            _place(m, f"seat_{station}{'b' * k}", (k - (places - 1) / 2) * wide, wide - .025, high, station, look, plain)


def _place(m, name, x, w, high, station, look, plain):
    """One place: all of it rides on the slide."""
    seams = of(plain, (), (-.13, 0, .13))
    with m.part(name, at=(x, 0, high - .15), role="seat", kind="slide", axis=(0, 1, 0), to=(-.12, .1), label="Seat", station=station):
        slab(m, "satin", rounded(w - .03, .5, .05, of(plain, 1, 4), 0, -.01), .045, .04, .01, tint=look.skin)
        with m.at(0, -.085, .045):
            cushion(m, w, .36, .09, (), seams, .03, look.seat, look.piping, plain)
        with m.part(f"{name}_roll", at=(0, .098, .125), role="seat", kind="turn", axis=(1, 0, 0), to=(0, 150), label="Front of the seat", station=station):
            with m.at(0, .075, -.08):
                slab(m, "satin", rounded(w, .155, .004, 1), .001, .016, .002, tint=look.skin)
                cushion(m, w, .155, .092, (), (), .012, look.seat, None, plain)
        with m.at(0, -.235, .075, turn=180, tip=79):
            with m.at(0, .29, 0):
                cushion(m, w, .58, .085, (), seams, .05, look.seat, look.piping, plain)
                with m.at(0, 0, .001, lean=180):
                    slab(m, "gelcoat", rounded(w, .58, .006, 1), .035, .035, .003, under=False, tint=look.skin)
            with m.at(0, .655, .012):
                cushion(m, w * .58, .15, .06, (), (), .012, look.seat, None, plain)
                with m.at(0, 0, .001, lean=180):
                    slab(m, "gelcoat", rounded(w * .58, .15, .006, 1), .025, .025, .003, under=False, tint=look.skin)
            for s in (-1, 1):
                rod(m, "chrome", (s * .06, .53, -.006), (s * .06, .62, .0), .007, of(plain, 5, 10), tint=look.metal)
        for s in (-1, 1):
            tube(m, "chrome", [(s * (w / 2 + .012), -.27, .2), (s * (w / 2 + .012), -.2, .245), (s * (w / 2 + .012), .03, .262)], .011, of(plain, 5, 10), tint=look.metal)
            slab(m, "hide", rounded(.055, .25, .022, of(plain, 1, 4), s * (w / 2 + .012), -.085), .292, .03, .01, tint=look.skin)


# all of it ----------------------------------------------------------------------------------------------------

FIRST = .25          # how far from the middle of the wheel the first of them stands, where the rim no longer hides it
ROOM = dict(autopilot=.13, throttle=.145, joystick=.115, starters=.11, switches=.245, radio=.235)          # what each takes of the deck
STARBOARD, PORT = ("throttle", "joystick", "starters", "autopilot"), ("switches", "radio")


def _widths(without, engines, spare):
    """What stands on the deck to either side, from the wheel outwards: (name, how wide it is). spare: whether the autopilot has found a place beside the screens."""
    wide = ROOM | (dict(throttle=.11, starters=.065) if engines == 1 else {})
    gone = {*without, "autopilot"} if spare else without
    return [[(k, wide[k] + .014) for k in row if k not in gone] for row in (PORT, STARBOARD)]


def station(m, n=1, x=0., y=0., z=0., x0=-.8, x1=.8, deep=.8, name="Helm", engines=2, what=(("engine", 7), ("chart", 16), ("radar", 16), ("systems", 12)), middle=None, without=(),
            switch=helms.SWITCHES, places=1, wide=.6, beside=0., hood=None, foot=True, ends=True, look=MODERN, plain=None):
    """A whole helm, the number n of the boat: the dashboard from x0 to x1 with everything on it, the wheel at x = 0 of its own frame, the seat behind it. Its front edge stands at y,
    its floor at z. what: the screens, (page, inches) from port; under one of 7 inches goes the autopilot. without: any of autopilot, joystick, radio, switches, starters, compass,
    seat, for a small one. beside: how far to starboard of the wheel the middle of the seats stands. hood: from where to where the raised part goes; None fits it to the screens. 26,000 triangles, 3,700 plain.

    Tells the rig of the station, and returns dict(eye, look, stand, hood), places in its own frame: eye is that of somebody in the seat, stand where one stands behind the wheel.
    """
    sides = _widths(without, engines, any(i == 7 for _, i in what))
    port, starboard = (FIRST + sum(w for _, w in row) for row in sides)
    if min(-x0 - port, x1 - starboard) < -.012:
        raise ValueError(f"{name}: its things need {port:.2f} m to port of the wheel and {starboard:.2f} to starboard; leave some out with without=")
    wanted = {"autopilot", "compass", "seat"} - set(without)
    spots = dict(eye=(0, -.62, 1.33), look=(0, .3, .98), stand=(0, -.42 if "seat" in wanted else -.5, 0))
    with aside(m), m.at(x, y, z):
        a, b, spare = helms.screens(m, n, what, middle, look, plain)
        hood = hood or (a - .03, b + .03)
        helms.dash(m, x0, x1, hood, deep, look, foot, ends, foot, plain)
        helms.wheel(m, n, look=look, plain=plain)
        _deck(m, n, engines, sides, switch, look, plain)
        _others(m, n, wanted, spare, wide, places, beside, look, plain)
        m.rig(stations=[dict(name=name, **spots)])
    return spots | dict(hood=hood)


def _others(m, n, wanted, spare, wide, places, beside, look, plain):
    """What doesn't stand on the deck. spare: where there is room for the autopilot among the screens."""
    for k in sorted(wanted):
        if k == "compass":
            compass(m, n, look=look, plain=plain)
        elif k == "seat":
            seat(m, n, beside, -.86, 0, wide, places, look=look, plain=plain)
        elif spare is not None:
            autopilot(m, n, spare, .08, look, plain, on_panel)


def _deck(m, n, engines, sides, switch, look, plain):
    """Sets out what stands on the deck, from the wheel outwards to either side."""
    draw = dict(autopilot=lambda x: autopilot(m, n, x, .105, look, plain), throttle=lambda x: helms.throttle(m, n, x, .112, engines, look, plain),
                joystick=lambda x: helms.joystick(m, n, x, .125, look, plain), starters=lambda x: helms.starters(m, n, x, .11, engines, look, plain),
                switches=lambda x: helms.switches(m, n, x, .11, switch, look, plain), radio=lambda x: radio(m, x - .012, .11, look, plain))
    for row, s in zip(sides, (-1, 1)):
        at = FIRST
        for k, wide in row:
            draw[k](s * (at + wide / 2))
            at += wide
