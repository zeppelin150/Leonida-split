"""The house of No Refunds and the saloon in it, on the morning after: a long sofa, a bar nobody has cleared, a floor of lights before a screen that still shows the words of the
last song, a galley, the helm behind the windscreen, and a stair down with a rope across it.

One walks in through the glass door aft, between x = -.55 and .55, and up the middle to the two seats at the helm.
"""
import numpy as np

from parts import barroom, cloth_moulds, household_more, marine, resort, rooms as glimpses
from shop import letters
from shop.outline import rounded
from shop.solids import box, lathe, plate, tube
from shop.stuffs import add

from . import owned_rooms as own, owned_things as made
from . import yachts_form as form
from . import yachts_inside as inside
from . import yachts_things as things
from .yachts_fast_plan import AFT, BLACK, CEIL, DECK, HOUSE, PAD, WHITE

F = DECK + .012                                  # her own floor lies on the sole
LOW, HIGH = 2.86, 3.9                            # the band of glass
OAK, WALNUT, CREAM, PINK, AQUA = "#f2dfc2", "#8f6a4e", "#f3efe6", "#ff3f9e", "#2fd0d8"
WALL = -1.3                                      # the partition that carries the screen
ROOM = inside.House(HOUSE, sides=[[(-7.95, LOW), (3.72, LOW), (1.4, HIGH), (-7.35, HIGH)]], front=[[(-1.41, LOW), (1.41, LOW), (1.35, HIGH), (-1.35, HIGH)]])
OUTER = ((.016, .02, .025), .7)                  # her glass from outside lets a little more through than that of the other yachts, or her long windows stay black at night
add("headliner", "plaster", 2.5, rough=.9, bump=.05)          # smooth panels overhead


def footprint(gap, y, aft=.05):
    """The floor of the house from so far inside her after wall to y."""
    q = ROOM.inner(DECK, gap, y)
    return np.column_stack([q[:, 0], np.maximum(q[:, 1], AFT + aft)])


def side(z, y, gap=0.):
    """How far from her middle the lining is at height z and at y."""
    q = ROOM.inner(z, gap)
    k = len(q) // 2 + 1
    return np.interp(y, q[:k, 1], q[:k, 0])


def ledge(m, stuff, s, x, y0, y1, z, **look):
    """A level strip from x out to the curved wall, on her starboard side (s = 1) or to port: behind a worktop, over a cabinet."""
    y = np.linspace(y0, y1, 7)
    inside.level(m, stuff, [(s * x, y0), *np.column_stack([s * side(z, y, -.03), y]), (s * x, y1)], z, **look)


def cheek(m, y, x0, x1, z0, z1, aft=True, tint=CREAM):
    """A bulkhead across her at y that reaches into the curved walls where x0 or x1 is None."""
    z = np.linspace(z0, z1, 4)
    wall = side_of(z, y)
    a, b = (np.full(4, x0) if x0 is not None else -wall), (np.full(4, x1) if x1 is not None else wall)
    net = np.stack([np.column_stack([v, np.full(4, y), z]) for v in (a, b)], 1)
    m.grid("gelcoat", net if aft else net[:, ::-1], tint=tint)


def side_of(z, y):
    """side() a little way into the wall, for several heights."""
    return np.array([side(v, y, -.03) for v in z])


# the house ----------------------------------------------------------------------------------------------------

def outside(m, party=True):
    """One sweep of dark glass from the cockpit round her front, real openings with the room behind them, and the glass wall aft with its door slid open."""
    ROOM.skin(m, WHITE, low=[(AFT, DECK - .005), (3.3, DECK - .005), (3.5, 2.24), (9., 2.24)])
    ROOM.lining(m, CREAM, low=[(AFT, DECK), (3.3, DECK), (3.3, 2.8), (9., 2.8)])
    ROOM.reveals(m, CREAM)
    ROOM.panes(m, OUTER, joints=[((y, LOW), (y + .12, HIGH)) for y in (-5.7, -3.3, -.9)] + [((1.5, LOW), (.9, HIGH))], front=[((s * .5, LOW), (s * .48, HIGH)) for s in (-1, 1)])
    inside.end_wall(m, ROOM, AFT, (-1.66, DECK - .002, 1.66, 3.88), DECK - .005, 4.05, WHITE)
    with m.at(0, AFT + .01, 0):
        inside.slider(m, -1.66, 1.66, F - .002, 3.88, (-.55, .55))
    form.streaks(m, HOUSE, [(-3.25, 2.84, .12, .35), (1.6, 2.84, .12, .35)], .35)
    blinds(m) if party else None
    for s in (-1, 1):
        form.handrail(m, [(s * (HOUSE.half(y, 2.72) + .06), y, 2.72) for y in np.linspace(-7.6, 1.5, 7)], .014, off=(-s * .06, 0, 0))
    for a in (-.98, .05, .98):                                  # a wiper parked on each front window
        s = ROOM.front([a - .05, a + .35 * (1 if a < 1 else -1), a - .2, a + .62 * (1 if a < 1 else -1)], [LOW - .03, LOW + .3, LOW + .31, LOW + .29])
        p = ROOM.spot(s, np.array([LOW - .03, LOW + .3, LOW + .31, LOW + .29]), np.array([-.03, -.03, -.012, -.012]))[0]
        marine.pipe(m, p[:2], .01, tint=BLACK), marine.pipe(m, p[2:], .008, tint=BLACK)


def blinds(m):
    """Roller blinds that were let down against the morning and stopped where they liked. After dark they catch the light, and the windows read from the dock."""
    for s, y0, y1, low, slip in ((-1, -7.15, -5.72, 3.5, .05), (-1, -5.52, -3.1, 3.16, .0), (-1, -3.06, -.72, 2.9, .0), (1, -3.06, -.72, 3.3, -.12)):
        y, t = np.linspace(y0, y1, 7), np.linspace(0, 1, 7)
        foot = low + slip * t
        rows = [foot + (HIGH + .05 - foot) * k for k in (0, .5, 1)]
        net, back = (np.stack([ROOM.spot(s * ROOM.side(y, z), z, deep)[0] for z in rows]) for deep in (.11, .1))
        m.grid("led", back[:, ::s], tint="#6b5234", vary=0)          # the lamps shine through the cloth
        m.grid("canvas", net, tint="#efe4cf"), tube(m, "gloss", net[0], .012, 5, tint="white")


# the room -----------------------------------------------------------------------------------------------------

def saloon(m, party=True):
    hole = stair(m)
    inside.level(m, "teak", footprint(-.05, 3.3, 0.), F, holes=[hole], tint=OAK)
    inside.ceiling(m, ROOM.inner(CEIL, -.03), CEIL, [(.9, -7.0, 1), (-1.3, -6.1, 1), (.2, -4.0, 1), (1.3, -2.6, 1), (-1.2, -.8, 0), (.55, 1.5, 1)], [(.16, "led", PINK)],
                   lines=[(x, a, b) for x in (-.55, .55) for a, b in ((-7.6, -5.4), (-5., -2.8), (-2.4, 0.))], stuff="headliner")
    for y in (-5.2, -2.6, .2):                                   # seams of the ceiling's panels, dark wood
        w = side(CEIL, y, -.01)
        box(m, "gloss", (-w, y - .03, CEIL - .012), (w, y + .03, CEIL + .002), 0, hide="t", tint=WALNUT)
    lounge(m, party), bar(m, party), stage(m), bridge(m, party), pantry(m, party)
    if party:
        balloons(m), leftovers(m)


def lounge(m, party):
    """Three metres and a half of sofa along the starboard side and a low table."""
    form.settee(m, (1.04, -4.35), (1.04, -7.75), F, .78, CREAM, base=BLACK, back=.44, pillows=((.35, PAD), (.8, BLACK), (2.1, PINK), (3.05, PAD)))
    if not party:
        return
    m.quads("neon", [[(1.102, -7.7, F + .28), (1.102, -4.4, F + .28), (1.102, -4.4, F + .288), (1.102, -7.7, F + .288)][::-1]], tint=PINK)
    with m.at(.5, -6.05, F):
        box(m, "gloss", (-.2, -.55, 0), (.2, .55, .34), .01, hide="b", tint=BLACK)
        marine.slab(m, "gloss", rounded(.56, 1.5, .1, 3), .385, .045, .012, tint="white")
        barroom.drinks(m, [(.12, .55), (-.14, .1)], .386), things.cans(m, [(-.1, .4), (.14, .3), (.05, -.05), (-.16, -.3)], .386)
        resort.wine_cooler(m, .02, -.5, .386, glasses=2), household_more.phone(m, .15, .08, .386, 30, "black", "#8fd0ff", cracked=True)
        box(m, "smooth", (-.22, .58, .386), (.06, .72, .392), 0, hide="b", tint=PINK)


def balloons(m):
    """Some that have not come down yet."""
    for k, (x, y, paint) in enumerate(((1.35, -8.02, PINK), (1.56, -7.7, "#f2c14b"), (1.2, -7.6, AQUA), (-1.45, -8.05, "#f2c14b"), (-1.15, -7.85, PINK))):
        z = CEIL - .155 - .012 * k
        lathe(m, "gloss", [(.006, -.17), (.06, -.13), (.118, -.03), (.125, .04), (.1, .1), (.05, .137), (0, .145)], x, y, z, 12, limit=80, tint=paint)
        tube(m, "rope", [(x, y, z - .17), (x + .03, y + .02, z - .4), (x - .02, y, z - .62)], .003, 3, end="none", tint="white")


def bar(m, party):
    """A bar against the port side with what last night left on it; the row of bottles stands in the window."""
    ledge(m, "travertine", -1, 1.82, -7.5, -4.85, F + .998, tint="#8f8a84"), cheek(m, -7.498, None, -1.82, F, F + .998), cheek(m, -4.852, None, -1.82, F, F + .998, aft=False)
    with m.along((-1.84, -7.5), (-1.84, -4.85), F):
        made.cupboards(m, 0, 2.65, .5, high=1.0, tint=BLACK, knobs="chrome", panels=False, width=.66, drawers=(1,))
        hole = (1.95, -.46, 2.35, -.14)
        made.top(m, 0, 2.65, .6, 1.0, "travertine", "#8f8a84", hole=hole), made.sink(m, hole, 1.035, tint=inside.STEEL, stuff="steel", tap="chrome", tall=.24)
        if not party:
            return
        m.quads("neon", [[(.02, -.56, .985), (2.63, -.56, .985), (2.63, -.553, .985), (.02, -.553, .985)][::-1]], tint=AQUA)
        glimpses.row(m, .06, 1.2, -.1, 1.035, ("bottle",), .3, 7)
        barroom.slush(m, 1.55, -.24, 1.035, 180)
        barroom.cups(m, .5, -.38, 1.035, 4, .5), things.cans(m, [(.2, -.42), (1.0, -.3), (1.12, -.45), (.9, -.47)], 1.035), barroom.drinks(m, [(.72, -.36)], 1.035)
        with m.at(2.5, -.3, 1.035):                              # tips: a jar with an IOU in it
            lathe(m, "glass", [(0, .004), (.055, .004), (.06, .03), (.06, .13), (.05, .15)], seg=10, tint="white", fade=.35), box(m, "smooth", (-.03, -.004, .01), (.03, .004, .11), 0, tint="#cfd8b4")
    for y, turn in ((-7.0, 10), (-6.3, -25), (-5.5, 70)):
        stool(m, -1.0, y, F, turn)


def stool(m, x, y, z, turn=0.):
    """A bar stool on one leg."""
    with m.at(x, y, z, turn):
        lathe(m, "chrome", [(0, 0), (.19, 0), (.19, .012), (.04, .03), (.025, .06), (.025, .68), (0, .68)], seg=14, limit=50, tint="silver")
        lathe(m, "canvas", [(.0, .66), (.15, .67), (.18, .7), (.18, .74), (.15, .765), (0, .77)], seg=14, limit=60, tint=PAD)
        tube(m, "chrome", [(.14 * np.cos(a), .14 * np.sin(a), .27) for a in np.linspace(0, 2 * np.pi, 11)], .008, 5, end="none", tint="silver")


def stage(m):
    """A floor of coloured lights, a microphone, and the partition with the screen: the song ran out before the charter did."""
    paints = (PINK, AQUA, "#f2b23a", "#7a4be0")
    for i in range(4):
        for j in range(5):
            x, y, dead = -1.8 + .42 * i, -4.3 + .42 * j, (i * 3 + j * 5) % 7 == 2
            box(m, "gloss" if dead else "led", (x, y, F), (x + .4, y + .4, F + .008), 0, hide="b", tint="#2b2f35" if dead else paints[(i + 2 * j) % 4], vary=0)
    half = lambda z: HOUSE.half(WALL, z) - .05
    z = (F - .01, 2.9, CEIL + .01)
    with m.at(0, WALL, 0):
        plate(m, "gloss", [(-half(z[0]), z[0]), (-.62, z[0]), (-.62, z[2]), (-half(z[2]), z[2]), (-half(z[1]), z[1])], .07, tint=WALNUT)
        own.tv(m, -1.18, -.002, F + .98, 1.0)
        with m.at(-1.18, -.046, F + 1.27, size=.85):
            for text, z_, high, paint in (("THE TIDE TOOK MY KEYS", .12, .085, "#ffe14d"), ("THE TIDE TOOK MY CAR", 0, .085, "white"), ("BUT IT WON'T TAKE MY DEPOSIT", -.12, .07, "white"), ("PRESS PLAY FOR ONE MORE HOUR  $400", -.25, .045, PINK)):
                letters.flat(m, "led", [(paint, letters.moved(letters.lay(text, "plain", high, fine=.06), 0, z_))], 0)
        box(m, "gloss", (-1.73, -.34, F), (-.64, -.004, F + .46), .008, hide="bf", tint=BLACK)
        barroom.amp(m, -.9, -.18, F + .46, 180, .42, .36, .24)
    barroom.speaker(m, -1.44, WALL - .18, F + .46, 180, .4, .5, .28)
    barroom.mic(m, -1.1, -2.9, F + .008, 0)
    with m.at(-1.18, WALL + .0715, F + 1.5, turn=180):
        letters.flat(m, "smooth", [("white", letters.lay("CHECK OUT WAS|AT ELEVEN", "motel", .11, fine=.05))], -.002)
    with m.at(-.66, WALL - .003, F + 1.5):                       # the switch for the lights, taped over
        box(m, "plastic", (-.04, -.012, -.06), (.03, 0, .06), .003, tint="white"), box(m, "smooth", (-.06, -.014, -.015), (.05, -.012, .015), 0, tint="#c9ccc9")


RULES = ("HOUSE RULES", "1  NO SHOES", "2  NO GLITTER", "3  NO RED WINE", "4  NO GLITTER", "5  THE DUCK IS NOT A LIFEBOAT", "6  YOU BREAK IT, YOU BOUGHT A YACHT", "7  WE MEAN IT ABOUT THE GLITTER")


def pantry(m, party):
    """A galley as short as the cooking that is done in it, a strip of its worktop out to the curved side behind it. The rules hang on the side of the tall cupboard, behind plastic."""
    back = 1.64
    cheek(m, -1.352, back - .01, None, F, F + 1.85, aft=False), ledge(m, "gloss", 1, back - .005, -3.95, -1.95, F + .933, tint="#3a3d40"), cheek(m, -3.95, back - .01, None, F, F + .933)
    cheek(m, -1.354, back - .01, None, F, F + 1.85)          # its other face, and the back of the tall cupboard: one sees both through her long window
    m.quads("gelcoat", [[(back + .002, -1.95, F + .9), (back + .002, -1.35, F + .9), (back + .002, -1.35, F + 1.85), (back + .002, -1.95, F + 1.85)]], tint=CREAM)
    with m.along((back, -1.35), (back, -3.95), F):
        inside.galley(m, 2.0, .6, .56, .9, 1.85, CREAM, front="gelcoat")
        if not party:
            return
        with m.at(.603, -.29, 1.42, turn=90):
            box(m, "smooth", (-.24, -.004, -.3), (.24, 0, .3), 0, hide="f", tint="white")
            for k, line in enumerate(RULES):
                letters.flat(m, "smooth", [(PAD if k == 0 else BLACK, letters.moved(letters.lay(line, "plain", .044 if k == 0 else .025, fine=.06), 0, .235 - .062 * k - .02 * (k > 0)))], -.0055)
        box(m, "plastic", (.75, -.4, .935), (1.15, -.06, 1.17), .012, hide="b", tint="#2a2d30"), m.quads("led", [[(1.07, -.402, 1.1), (1.13, -.402, 1.1), (1.13, -.402, 1.125), (1.07, -.402, 1.125)]], tint="#5fe08a")
        for k in range(3):                                       # the supper came in boxes
            with m.at(2.38, -.3, .935 + .042 * k, turn=(4, -7, 12)[k]):
                box(m, "smooth", (-.17, -.17, 0), (.17, .17, .04), 0, hide="b", tint="#c9a878", vary=.05)
        glimpses.cups(m, 1.3, -.12, .935, .1, 8), resort.fruit_bowl(m, .95, -.22, 1.17, "lemon", 4, .11)


def stair(m):
    """The way to the cabins, with a rope across it: they are let by the hour too. Returns the hole in the floor."""
    hole = inside.down(m, -1.22, -.35, F, .8, 5, .2, .25, CREAM, door=WALNUT, head=.985, sign="NOT INCLUDED")
    box(m, "gelcoat", (-.82, -.35, F - .01), (-.77, 1.3, F + .9), .01, hide="b", tint=CREAM), box(m, "gloss", (-.835, -.37, F + .9), (-.755, 1.3, F + .93), .008, tint=WALNUT)
    inside.barrier(m, (-.64, -1.12), (-.795, -.37), F, .86, PAD, (True, False), "EXTRA  $$$", .1)
    return hole


def bridge(m, party):
    """The lower helm with its two seats, a dashboard as deep as the windscreen is flat with a bulkhead under it from wall to wall, a cabinet over the stair with the lost property on it."""
    dash = ROOM.inner(2.845, -.055)
    k = np.flatnonzero(dash[:, 1] > 3.24)
    x = np.interp(3.24, dash[:len(dash) // 2, 1], dash[:len(dash) // 2, 0])
    inside.level(m, "canvas", np.concatenate([[(x, 3.24)], dash[k], [(-x, 3.24)]]), 2.845, tint="#2b2d30")
    cheek(m, 3.24, None, None, F - .01, 2.843, tint=BLACK)
    inside.helm(m, .345, 2.95, F, 2.23, .86, .5, 3, BLACK, CREAM)
    top = F + .985
    ledge(m, "gelcoat", -1, .76, 1.3, 3.25, top, tint=CREAM), cheek(m, 1.3, None, -.77, F, top)
    m.quads("gelcoat", [[(-.77, 1.3, F), (-.77, 3.25, F), (-.77, 3.25, top), (-.77, 1.3, top)]], tint=CREAM)
    for a, b in ((1.36, 2.1), (2.14, 2.88)):
        box(m, "gloss", (-.78, a, F + .08), (-.755, b, F + .93), .006, hide="l", tint=WALNUT)
    for x, turn in ((.345, 0), (1.08, -8)):
        things.captain(m, x, 1.82, F, CREAM, BLACK, turn)
    if party:
        jacket(m, .345, 1.47, F + 1.19), lost(m, top)


def lost(m, top):
    """What lies on the cabinet and round the compass."""
    with m.at(-1.28, 1.72, top, turn=8):
        for lo, hi in (((-.26, -.19, 0), (.26, -.17, .2)), ((-.26, .17, 0), (.26, .19, .2)), ((-.26, -.17, 0), (-.24, .17, .2)), ((.24, -.17, 0), (.26, .17, .2)), ((-.24, -.17, 0), (.24, .17, .01))):
            box(m, "smooth", lo, hi, 0, tint="#c9a878")
        letters.flat(m, "smooth", [(BLACK, letters.moved(letters.lay("LOST AND FOUND", "marker", fit=(.44, .07), fine=.05), 0, .1))], -.1915)
        for k, (x, y, paint) in enumerate(((-.14, .05, PINK), (.08, -.05, "#f2c14b"), (.15, .09, AQUA), (-.02, .08, "white"))):
            things.ball(m, (x, y, .17 + .02 * (k % 2)), (.1, .08, .06), paint, 8, "canvas")
    with m.at(-1.08, 2.42, top, turn=-6, size=.8):                        # the paper chart nobody opens, and the log of complaints
        box(m, "smooth", (-.4, -.26, 0), (.3, .26, .004), 0, hide="b", tint="#dfe6da"), box(m, "smooth", (-.3, -.1, .0045), (.05, .16, .006), 0, hide="b", tint="#d8c489")
        box(m, "gloss", (.1, -.2, .005), (.28, .04, .03), .003, hide="b", tint="#7a2f2a")
    for k, paint in enumerate((PINK, "#f2c14b")):                # plastic leis on the compass
        t = np.linspace(0, 2 * np.pi, 15)
        tube(m, "rope", np.column_stack([.345 + .14 * np.cos(t), 3.34 + .1 * np.sin(t) + .03 * k, 2.865 + .018 * k + 0 * t]), .016, 5, end="none", tint=paint)


def jacket(m, x, y, z):
    """Somebody's jacket hung over the back of a seat, sequins all over; it goes home in a different boat."""
    p, quads, *_ = cloth_moulds.sewn("shirt", 1)
    with m.at(x, y, z):
        m.quads("foil", np.asarray(p)[quads] * (.8, 1.2, .8), tint="#e0408f"), m.quads("foil", (np.asarray(p)[quads] * (.79, 1.18, .79))[:, ::-1], tint="#8a2560")


def leftovers(m):
    """What lies on the floor in the morning: glitter, mostly."""
    barroom.confetti(m, -1.2, -7.6, .9, -4.6, F, 60, size=.03), barroom.confetti(m, -.6, -4.6, 1.2, -.6, F, 50, size=.025, tints=("pink", "aqua", "yellow", "white"))
    things.cans(m, [(.8, -7.3), (.85, -5.1), (.87, -5.28)], F), household_more.sandals(m, -.95, -7.95, F, 40)
