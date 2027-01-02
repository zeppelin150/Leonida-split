"""The house of a hybrid cruiser from outside: upright sides with one long band of dark glass, a raked windscreen in three panes, the glass wall and the galley's flap window aft, the door
at the helm, the white pillars that lean forward, and the roof with its field of solar panels.

Apart from roof and pillars everything is drawn in the house's own frame, off metres to port of the boat's.
"""
import numpy as np

from parts import marine, openings
from parts.glasswalls import bars
from shop.outline import fill, grow
from shop.solids import beam, box, plate, rod, tube

from . import yachts_form as form
from . import yachts_inside as inside
from .hybrids_plan import CREAM, INK, STEEL, WAY, WHITE

DARK = "#1d2023"
OUTER = ((.014, .018, .022), .74)                # a little clearer than usual: the rooms behind should be guessed at by day and read by night
CELL, LINE = "#090b0f", "#767c84"                # a solar panel and the fine lines on it


def outside(m, h, p):
    with m.at(p.off):
        _walls(m, p, h.rail(p.climb[1])[1] - .14), _after(m, p), _side_door(m, p), _wipers(m, p)


def _walls(m, p, deck):
    """Skin and lining with their openings, glass in all but the one for the side door. deck: how low the skin reaches where the foredeck lies before it."""
    room = inside.House(p.house)
    a, b, fore, d0, d1 = p.sill, p.head, p.foot - .41, p.door[0] - WAY, p.door[1]
    band = lambda y: [(y, a), (fore, a), (fore - .43, b), (y, b)]
    wide = .89 * p.half
    front = [(-wide, a + .02), (wide, a + .02), (wide * .95, b), (-wide * .95, b)]
    glass = [room.ring(band(p.aft + .14), -1), room.ring(band(d1 + .2), 1), room.ring(front)]
    if d0 - p.aft > .5:
        glass.append(room.ring([(p.aft + .14, a), (d0 - .14, a), (d0 - .14, b), (p.aft + .14, b)], 1))
    way = room.ring([(d0, p.sole - .002), (d1, p.sole - .002), (d1, p.ceil - .04), (d0, p.ceil - .04)], 1)
    room.holes = [*glass, way]
    b0 = p.climb[1]
    room.skin(m, WHITE, low=[(p.aft, p.sole - .03), (b0, p.sole - .03), (b0 + .02, deck), (9., deck)])
    room.lining(m, CREAM, low=[(p.aft, p.sole), (p.land, p.sole), (p.land + .02, a - .12), (9., a - .12)])
    room.holes = [way]
    room.reveals(m, CREAM)
    room.holes = glass
    room.reveals(m, DARK)
    room.panes(m, OUTER, front=[((s * wide, a + .02), (s * wide * .95, b)) for s in p.posts])
    _corners(m, room, (a, b), fore, wide)
    for s, y0, y1 in ((-1, p.aft + .14, fore), (1, p.aft + .14, d0 - .14), (1, d1 + .2, fore)):
        for y in np.linspace(y0, y1, max(1, round((y1 - y0) / 1.25)) + 1)[1:-1]:
            z = np.linspace(a, b, 4)
            room._joint(m, room.side(np.full(4, y), z) * s, z, .05, DARK, .012)


def _corners(m, room, high, fore, wide):
    """The posts beside the windscreen are dark on their inner side, so that they don't dazzle whoever steers."""
    z = np.linspace(high[0] - .03, high[1], 6)
    k = (z - high[0]) / (high[1] - high[0])
    a, b = room.front(wide * (1 - .05 * k), z), room.side(fore - .43 * k, z)
    net = np.stack([room.spot(a + (b - a) * t, z, room.thick + .008)[0] for t in (0, 1)], 1)
    for port in (False, True):
        with m.at(mirror=port):
            m.grid("satin", net, tint=DARK)


def _after(m, p):
    """The wall across her after end: the saloon's sliding door to starboard, to port the flap over the galley's counter and a shelf under it to eat at."""
    y, (g0, g1), x1 = p.aft, p.galley, p.wall
    x0 = x1 - 2 * WAY - .05
    z0, z1, zg = p.sole - .002, p.ceil - .04, p.sole + .98
    with m.at(0, y, 0):
        w = p.half - .003
        plate(m, "gelcoat", [(-w, z0 - .03), (w, z0 - .03), (w, p.ceil + .03), (-w, p.ceil + .03)], .09, [[(x0, z0), (x1, z0), (x1, z1), (x0, z1)], [(g0, zg), (g1, zg), (g1, z1), (g0, z1)]], tint=WHITE)
        openings.sliding_door(m, "door_saloon", x0, x1, z0, z1, (x0 + .05, x0 + .05 + WAY), "Saloon door", outer=OUTER)
        _flap(m, g0, g1, zg, z1)
        box(m, "gelcoat", (g0 - .06, -.3, zg - .05), (g1 + .04, .01, zg - .012), .012, tint=WHITE), box(m, "teak", (g0 - .04, -.28, zg - .02), (g1 + .02, .0, zg - .008), .003, hide="b")
        for x in (g0 + .12, g1 - .12):
            beam(m, "chrome", (x, -.24, zg - .05), (x, 0, zg - .24), .03, .012, bevel=.002, tint=STEEL)


def _flap(m, x0, x1, z0, z1):
    """The window over the counter, hung at its head; it swings out under the roof. Part: window_galley."""
    w, h, ajar = x1 - x0 - .01, z1 - z0 - .01, not m.live
    with m.part("window_galley", at=(x0 + .005, .03, z1 - .005), tip=-78 if ajar else 0, role="door", kind="turn", axis=(-1, 0, 0), to=(0, 78) if not ajar else (-78, 0), label="Galley window"):
        bars(m, "satin", [(0, -.045, w, 0), (0, -h, w, .045 - h), (0, .045 - h, .045, -.045), (w - .045, .045 - h, w, -.045)], 0, .035, back=True, tint=DARK)
        openings.pane(m, .045, .045 - h, w - .045, -.045, .012, OUTER)
        for y, s in ((0, -1), (.035, 1)):
            tube(m, "chrome", [(w / 2 - .09, y, .024 - h), (w / 2 - .09, y + s * .03, .024 - h), (w / 2 + .09, y + s * .03, .024 - h), (w / 2 + .09, y, .024 - h)], .007, 6, tint="silver")


def _side_door(m, p):
    """The sliding door to the side deck, right behind whoever steers, and the pane it slides along."""
    y0, y1 = p.door
    with m.along((p.half, y0 - WAY), (p.half, y1), 0):
        openings.sliding_door(m, "door_helm", 0, y1 - y0 + WAY, p.sole - .002, p.ceil - .04, (WAY, WAY + y1 - y0), "Helm door", outer=OUTER)
    rod(m, "chrome", (p.half + .05, y1 + .1, p.sole + 1.), (p.half + .05, y1 + .1, p.sole + 1.55), .012, 8, tint="silver")
    for z in (1.0, 1.55):
        rod(m, "chrome", (p.half - .01, y1 + .1, p.sole + z), (p.half + .05, y1 + .1, p.sole + z), .01, 6, tint="silver")


def _wipers(m, p):
    for x in p.wipers:
        a, b = np.array([x * p.half, p.house_front(x * p.half, p.sill - .01) + .02, p.sill - .01]), np.array([(x + .3) * p.half, p.house_front((x + .3) * p.half, p.sill + .16) + .035, p.sill + .16])
        rod(m, "satin", a, b, .007, 6, tint=INK)
        q = (b - a) * .35
        beam(m, "rubber", a + q, b + (b - a) * .1, .012, .02, bevel=0, tint=INK)


# roof ---------------------------------------------------------------------------------------------------------

def lid(m, outline, z, rings, tint=WHITE, holes=(), stuff="gelcoat"):
    """A moulded roof on an outline in (x, y): flat underneath at z, then the rings (how far in from the outline, how high over z) up to a flat top. holes go right through."""
    rows = [np.insert(grow(outline, -d), 2, z + h, 1) for d, h in rings]
    net = np.stack([np.concatenate([r, r[:1]]) for r in rows])
    m.grid(stuff, net, tint=tint)
    cuts = [form.wound(h) for h in holes]
    for r, way in ((rows[0], -1), (rows[-1], 1)):
        q, t = fill(r[:, :2], cuts)
        m.put(stuff, np.insert(q, 2, r[0, 2], 1), t[:, ::way], np.tile((0., 0, way), (len(q), 1)), q, tint=tint)
    for c in cuts:
        a, b = (np.insert(np.concatenate([c, c[:1]]), 2, v, 1) for v in (rows[0][0, 2], rows[-1][0, 2]))
        m.grid(stuff, np.stack([a, b])[:, ::-1], tint=tint)


def outline(p):
    """The roof seen from above, counter-clockwise from its starboard quarter. Aft it covers the boat's whole width; forward of the helm's door it keeps clear of the heads of those
    who go up to the foredeck."""
    half, aft, turn, tip = p.roof
    near, far = p.half + .05, p.half - p.off + .05
    a = np.linspace(0, np.pi, 19)[1:-1]
    bend, k = 1.25, 2 / 3.2
    front = np.column_stack([p.off + near * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** k, tip - bend + bend * np.sin(a) ** k])
    return np.array([(half - .3, aft), (half, aft + .3), (half, turn), (half - .06, turn + .12), (p.off + near + .05, turn + .78), (p.off + near, turn + 1.), *front,
                     (-far, turn + .6), (-half, turn), (-half, aft + .3), (.3 - half, aft)])


EDGE = ((.05, 0), (0, .025), (0, .085), (.03, .11), (.24, .15))


def roof(m, p):
    """The roof, or the floor of the flybridge; a soffit with lamps over the cockpit; the panels."""
    z, half, aft = p.ceil + .012, p.roof[0], p.roof[1]
    holes = [p.well] if p.fly else ()
    lid(m, outline(p), z, EDGE, holes=holes)
    lamps = [(x, y, k) for k, (x, y) in enumerate(((-.9, p.aft - .7), (-.55, p.aft - 1.6)))]
    form.soffit(m, -half + .35, aft + .35, (.55 if p.fly else half - .35), p.aft - .12, z + .004, [(x, y, k == 0) for x, y, k in lamps], 9, "#e7dcc6")
    m.rig(lights=[dict(what="deck", at=(-.9, p.aft - .7, z), tint="#fff1d6"), dict(what="nav", at=(half + .02, p.roof[2], z + .06), tint="#00a838"), dict(what="nav", at=(-half - .02, p.roof[2], z + .06), tint="#e00a06")])
    for s, tint in ((1, "#00a838"), (-1, "#e00a06")):
        x = s * (half + .012)
        box(m, "plastic", (min(x, x - s * .05), p.roof[2] - .09, z + .02), (max(x, x - s * .05), p.roof[2] + .09, z + .09), .006, tint=INK), box(m, "led", (x - .012, p.roof[2] - .05, z + .035), (x + .016, p.roof[2] + .08, z + .08), .006, tint=tint)
    _field(m, p, z + .15)


def _field(m, p, z):
    """42: eight large panels in two rows, two smaller ones forward with three hatches between them. 56: four before the flybridge."""
    half, aft, turn, tip = p.roof
    if p.fly:
        for x in (-.57, .57):
            panel(m, p.off + x, 1.02, z, 1.1, .98), panel(m, p.off + x, 2.02, z, 1.1, .9)
        return
    for k in range(4):
        for s in (-1, 1):
            panel(m, s * .79, aft + 1.03 + .955 * k, z, 1.52, .93)
    y = aft + 5.12
    for s in (-1, 1):
        panel(m, p.off + s * .73, y + .09, z, .9, 1.1)
    for k in range(3):
        box(m, "smoked", (p.off - .22, y - .42 + .36 * k, z - .01), (p.off + .22, y - .1 + .36 * k, z + .035), .012, hide="b", tint=form.GLASS)


def panel(m, x, y, z, w, l, cells=(10, 6)):
    """A solar panel, flat and nearly black, with the fine pale lines between its cells. Its frame goes down past the roof's round edge."""
    with m.at(x, y, z):
        box(m, "satin", (-w / 2, -l / 2, -.045), (w / 2, l / 2, .018), .004, tint="#2a2d31")
        a, b = w / 2 - .012, l / 2 - .012
        m.quads("smoked", [[(-a, -b, .0195), (a, -b, .0195), (a, b, .0195), (-a, b, .0195)]], tint=CELL)
        nx, ny = cells if w > l else cells[::-1]
        u, v = np.linspace(-a, a, nx + 1)[1:-1], np.linspace(-b, b, ny + 1)[1:-1]
        t = .0025
        m.quads("satin", [[(k - t, -b, .0215), (k + t, -b, .0215), (k + t, b, .0215), (k - t, b, .0215)] for k in u] + [[(-a, k - t, .0215), (a, k - t, .0215), (a, k + t, .0215), (-a, k + t, .0215)] for k in v], tint=LINE)


def pillars(m, h, p):
    """A broad white pillar on each side that leans forward from the bulwark to the roof, a dark pane in the corner behind it, and two thin struts under the roof's end."""
    y, z1 = p.aft, p.ceil + .03
    for s in (-1, 1):
        z0 = h.rail(y - .5)[1] + .02
        x0, x1 = h.out(y - .5, z0) - .05, p.roof[0] - .05
        with m.at(mirror=s < 0):
            lean = np.degrees(np.arctan2(x0 - x1, z1 - z0))
            with m.at(x0, 0, z0, lean=-lean):
                high = (z1 - z0) / np.cos(np.radians(lean))
                form.wing(m, 0, [(y - .95, 0), (y - .35, 0), (y + .3, high), (y - .42, high)], .075, WHITE, both=False)
            for k in (.06, .3):
                a, b = np.array([float(h.out(p.stern + .12 + k, h.rail(p.stern)[1])) - .05, p.stern + .14 + k, h.rail(p.stern + k)[1] + .03]), np.array([p.roof[0] - .2, p.roof[1] + .25 + k * .6, z1])
                rod(m, "chrome", a, b, .017, 10, tint="silver")


def mast(m, y, z, high=.95, x=0.):
    """What stands on her highest roof: a raked white foot with the radar on it, a dome, an aerial, the white light all round."""
    with m.at(x, y, z):
        beam(m, "gelcoat", (0, .12, 0), (0, -.12, high * .42), .13, .24, bevel=.02, tint=WHITE), box(m, "gelcoat", (-.5, -.2, high * .4), (.5, .04, high * .46), .02, tint=WHITE)
        marine.pod(m, "gelcoat", [(high * .46, .18, .18, 0, 2), (high * .5, .23, .23, 0, 2), (high * .66, .23, .23, 0, 2), (high * .7, .17, .17, 0, 2)], 24, tint=WHITE)
        marine.dome(m, .38, -.08, high * .46, .17, WHITE)
        rod(m, "chrome", (0, -.2, high * .44), (0, -.24, high * .93), .014, 8, tint="silver"), marine.light(m, 0, -.24, high * .9, "white")
        marine.whip(m, -.42, -.1, high * .46, .75 * high, 5, 0)
    m.rig(lights=[dict(what=k, at=(x, y - .24, z + high * .95), tint="#f4f0e2") for k in ("nav", "anchor")])
