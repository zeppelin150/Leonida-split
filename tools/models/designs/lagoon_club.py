"""What the three beach clubs of Islas del Sol share: the terrace with its edge and steps, the kitchen's walls, the working side of a bar, light stools, tables
and chairs, drinks, towels, and what stands behind every kitchen. Heights and places are those of beach_club in kit_sol_resort.py, for people walk, stand and
lie here: six places to lie along the front with an umbrella behind each, a bar a little behind the middle, the kitchen block at the back.

Front (+y) is the beach. The terrace's floor is at .4 and its sides go down a metre into the sand.
"""
import math

import numpy as np

from parts import cloth, fittings, props, rooftop, shopfront, walls
from parts.doors import Door
from parts.wear import band, patches
from parts.windows import Window
from shop.colour import shade
from shop.colour import tint as light
from shop.solids import beam, box, floor, lathe, panel, rod, sweep, tube

FLOOR, W, D = .4, 14., 10.                                     # the floor; half the terrace each way
BLOCK, TOP = (-11.76, -8.4, 11.76, -2.4), 3.4                  # the kitchen: left, back, right, front; its walls' height
BAR, POSTS, FEET = (-6.16, .4, 6.16, 2.), (-7.84, 0., 7.84), 5.6          # the bar, and where posts hold up the roof
SPOTS, SHADE, LIE = [-11.76 + 4.704 * i for i in range(6)], 6.8, 8.2      # the six places to lie: across, where the umbrella stands, and the lounger's middle
LONG = BLOCK[2] - BLOCK[0]                                     # how long the kitchen is


# the terrace ---------------------------------------------------------------------------------------------------------

def base(m, stuff="concrete", tint=None, lip=("stone", "white"), wide=.34, cut=1.6, age=.4):
    """The terrace's sides, and a coping round its edge that stands a finger over the floor. age: how far rain, sand and feet have got at the sides."""
    ring = [(W, D), (-W, D), (-W, -D), (W, -D)]
    for a, b in zip(ring, ring[1:] + ring[:1]):
        long = math.dist(a, b)
        with m.along(a, b):
            panel(m, stuff, walls.slab(long, FLOOR + .92, -1.), cut=cut, tint=tint)
            patches(m, "spall", .2, long - .2, .02, FLOOR - .12, age * .55, -.001, cut=.4)
            band(m, "splash", 0, long, -.02, .3, .35 + .5 * age, -.005), band(m, "streaks", 0, long, FLOOR - .1, .28, .3 + .4 * age, -.007)
    nose = [(.0, -.1), (.035, -.1), (.035, .0), (.02, .014), (-wide, .014), (-wide, -.01)]
    sweep(m, lip[0], nose, [(x, y, FLOOR) for x, y in ring], closed=True, ring_closed=False, cut=2., tint=lip[1])


def slabs(m, x0, y0, x1, y1, size=(1.2, .8), stuff="stone", tint="#f2e9d8", vary=.06, gap=.009, under="grey"):
    """Paving in courses along x, every second one moved by half a stone, no two quite the same colour, with dark joints. 2 triangles a stone."""
    floor(m, "dark", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], FLOOR - .005, cut=4, tint=under)
    rows, faces = max(1, round((y1 - y0) / size[1])), []
    for k in range(rows):
        a, b = y0 + (y1 - y0) * k / rows + gap, y0 + (y1 - y0) * (k + 1) / rows
        for x in np.arange(x0 - size[0] * .5 * (k % 2), x1 - .02, size[0]):
            p, q = max(x, x0) + gap, min(x + size[0], x1)
            if q - p > .05:
                faces.append([(p, a, FLOOR), (q, a, FLOOR), (q, b, FLOOR), (p, b, FLOOR)])
    faces = np.array(faces)
    tone = light(tint) * (1 + m.dice.uniform(-vary, vary * .4, (len(faces), 1)))
    shift = m.dice.uniform(0, 5, (len(faces), 1, 2))
    m.quads(stuff, faces, faces[..., :2] + shift, tint=np.repeat(tone, 4, 0).clip(0, 1))


def flight(m, x0, x1, stuff="stone", tint="white", y=D, out=1, deep=.34):
    """Two steps down to the sand at the front (out=1) or the back (-1) of the terrace."""
    for k, top in enumerate((FLOOR * 2 / 3, FLOOR / 3)):
        a, b = sorted((y + out * deep * k, y + out * deep * (k + 1)))
        box(m, stuff, (x0, a, -.5), (x1, b, top), bevel=.012, hide="b" + ("k" if out > 0 else "f"), cut=1.5, tint=tint)


def wall(m, a, b, things=(), high=TOP - FLOOR, tint="white", stuff="stucco", age=.3, crown=(), cut=1.):
    """One wall of the kitchen from a to b, left to right as seen from outside, with windows and doors at (along, up from the floor, unit). crown: the points
    of its upper edge from right to left, when that isn't level."""
    long, holes = math.dist(a, b), [u.hole(x, FLOOR + up) for x, up, u in things]
    low, top = FLOOR - .04, crown or [(long, FLOOR + high), (0, FLOOR + high)]
    with m.along(a, b):
        walls.render(m, np.array([(0, low), (long, low), *top], float), holes, tint=tint, stuff=stuff, age=age, cut=cut)
        for x, up, u in things:
            with m.at(x, -.003, FLOOR + up - (.003 if getattr(u, "step", True) else .005)):          # the floor under a door without a step stays below the paving
                u.draw(m)
                if getattr(u, "what", None) is shopfront.hatch:
                    lined(m, u)


def lined(m, hatch, spare=.3):
    """The inner side of the wall round a hatch, for whoever climbs on the counter: the room that the shared hatch has behind it lacks a front."""
    a, b = hatch.w / 2, hatch.w / 2 + spare
    panel(m, "smooth", [(-b, -.42), (b, -.42), (b, hatch.h + .22), (-b, hatch.h + .22)], [(-a, 0, a, hatch.h)], .101, 9, flip=True, tint=shade(hatch.how.get("inside", "cream"), .62))


def side(name):
    """Where a wall of the kitchen begins and ends, left to right from outside."""
    x0, y0, x1, y1 = BLOCK
    return dict(front=((x1, y1), (x0, y1)), left=((x0, y1), (x0, y0)), back=((x0, y0), (x1, y0)), right=((x1, y0), (x1, y1)))[name]


def glass_screen(m, a, b, n=4, high=1.15, tint="white"):
    """Panes between posts along the edge of the terrace, which keep the wind off. 50 triangles a pane."""
    a, b = np.array([*a, FLOOR]), np.array([*b, FLOOR])
    stops = [a + (b - a) * t for t in np.linspace(0, 1, n + 1)]
    for p in stops:
        beam(m, "gloss", p, p + (0, 0, high + .05), .06, .06, up=(0, 1, 0), bevel=.005, tint=tint)
    way = (b - a) / math.dist(a, b) * .03
    for p, q in zip(stops, stops[1:]):
        p, q = p + way, q - way
        m.quads("glass", [[p + (0, 0, .08), q + (0, 0, .08), q + (0, 0, high), p + (0, 0, high)], [q + (0, 0, .08), p + (0, 0, .08), p + (0, 0, high), q + (0, 0, high)]], tint=(.62, .78, .8), fade=.22)
        for z in (.07, high):
            beam(m, "gloss", p + (0, 0, z), q + (0, 0, z), .035, .03, bevel=0, tint=tint)


# the bar -------------------------------------------------------------------------------------------------------------

def taps(m, x, y, z, paints=("royal", "white", "yellow")):
    """A tower with taps for beer, the customers on its +y side. 260 triangles."""
    with m.at(x, y, z):
        lathe(m, "chrome", [(0, 0), (.07, 0), (.07, .012), (.036, .03), (.036, .3)], seg=12, limit=50, tint="silver")
        half = .09 * len(paints)
        rod(m, "chrome", (-half, 0, .33), (half, 0, .33), .042, 12, tint="silver")
        for k, paint in enumerate(paints):
            c = (k - (len(paints) - 1) / 2) * .17
            tube(m, "chrome", [(c, -.03, .33), (c, -.1, .33), (c, -.115, .25)], .012, 6, tint="silver")
            lathe(m, "gloss", [(.0, .0), (.01, .0), (.022, .13), (.016, .16), (0, .165)], c, -.09, .345, 7, limit=60, tint=paint)


def drink(m, x, y, z, tint="coral", tall=.14, straw="white", slice_=None):
    """A glass with something cold in it. 90 triangles."""
    lathe(m, "glass", [(.027, 0), (.037, tall)], x, y, z, 8, limit=90, tint="clean", fade=.3)
    lathe(m, "plastic", [(0, .008), (.025, .008), (.033, tall * .78), (0, tall * .78)], x, y, z, 8, limit=60, tint=tint)
    if straw:
        rod(m, "plastic", (x, y, z + .03), (x + .03, y + .02, z + tall + .07), .0035, 4, end="flat", tint=straw)
    if slice_:
        with m.at(x + .034, y, z + tall, turn=90):
            lathe(m, "plastic", [(0, -.003), (.024, -.003), (.024, .003), (0, .003)], seg=7, limit=50, tint=slice_)


def drinks(m, spots, z, paints=("coral", "yellow", "aqua", "lime")):
    """Several of them, each another colour."""
    for k, (x, y) in enumerate(spots):
        drink(m, x, y, z, paints[k % len(paints)], m.rnd(.1, .17), m.pick(("white", "red", "yellow")), m.pick((None, "orange", "lime")))


def fruit(m, x, y, z, tint="yellow", n=7, bowl="white", r=.16):
    """A bowl of lemons, oranges or limes. 240 triangles."""
    lathe(m, "plastic", [(.0, .0), (.06, 0), (.07, .015), (r, .1), (r - .012, .097), (.05, .03), (0, .03)], x, y, z, 12, limit=50, tint=bowl)
    for k in range(n):
        a, far, up = k * 2.4, 0 if k == n - 1 else r * .5, .135 if k == n - 1 else .085
        lathe(m, "plastic", [(0, -.04), (.028, -.026), (.036, 0), (.028, .026), (0, .04)], x + far * math.cos(a), y + far * math.sin(a), z + up, 6, limit=90, tint=tint, vary=.08)


def stool(m, x, y, high=.76, tint="royal", leg="white", ring=True):
    """A bar stool: a round pad on one leg. 190 triangles."""
    with m.at(x, y, FLOOR):
        lathe(m, "gloss", [(0, 0), (.19, 0), (.19, .012), (.03, .035), (.024, high - .07)], seg=10, limit=50, tint=leg)
        lathe(m, "canvas", [(0, high - .07), (.16, high - .065), (.175, high - .035), (.16, high - .005), (.1, high + .004), (0, high + .006)], seg=12, limit=60, tint=tint)
        if ring:
            fittings.hoop(m, (0, 0, .24), (0, 0, 1), .14, .01, "chrome", 10, "silver")


def table(m, x, y, r=.36, high=.73, tint="white", foot="white", stuff="gloss"):
    """A round table on one leg. 170 triangles."""
    lathe(m, stuff, [(0, high - .03), (r - .01, high - .03), (r, high - .02), (r, high - .004), (r - .006, high), (0, high)], x, y, FLOOR, 16, limit=50, tint=tint)
    lathe(m, "gloss", [(0, 0), (.21, 0), (.21, .014), (.035, .04), (.028, high - .03)], x, y, FLOOR, 10, limit=50, tint=foot)


def chair(m, x, y, turn=0., tint="royal", frame="white", stuff="gloss"):
    """A folding chair of canvas, its front to +y. 190 triangles."""
    with m.at(x, y, FLOOR, turn):
        look = dict(bevel=0, tint=frame)
        for s in (-1, 1):
            for side_ in (-1, 1):
                beam(m, stuff, (side_ * .25, s * .2, 0), (-side_ * .25, s * .2, .43), .035, .02, up=(0, 1, 0), **look)
            beam(m, stuff, (s * .26, -.21, .4), (s * .26, -.24, .86), .035, .022, up=(0, 1, 0), **look)
            beam(m, stuff, (s * .26, .2, .4), (s * .26, .2, .63), .035, .022, up=(0, 1, 0), **look)
            beam(m, stuff, (s * .26, -.25, .64), (s * .26, .26, .64), .05, .022, **look)
        u, v = np.meshgrid(np.linspace(-.25, .25, 4), np.linspace(.22, -.22, 3))
        cloth.sheet(m, np.stack([u, v, .435 - .05 * np.cos(u * math.pi / .5)], -1), "plain", tint)
        u, v = np.meshgrid(np.linspace(-.27, .27, 4), np.linspace(.86, .62, 3))
        cloth.sheet(m, np.stack([u, -.235 + .0 * u - .045 * np.cos(u * math.pi / .54), v], -1), "plain", tint)


def seated(m, x, y, n=3, r=.36, turn=0., tints=("royal",), frame="white", top="white", cups=2):
    """A table with chairs round it and what is being drunk."""
    table(m, x, y, r, tint=top, foot=frame)
    for k in range(n):
        a = math.radians(turn + 360 * k / n)
        chair(m, x + (r + .36) * math.cos(a), y + (r + .36) * math.sin(a), math.degrees(a) + 90 + m.rnd(-14, 14), tints[k % len(tints)], frame)
    drinks(m, [(x + r * .55 * math.cos(k * 2.3 + turn), y + r * .55 * math.sin(k * 2.3 + turn)) for k in range(cups)], FLOOR + .73)


def rolls(m, x0, z, cols, rows, paints=("white", "royal"), r=.075, y=-.3, long=.3):
    """Towels rolled up and laid in rows, their ends to whoever looks at the wall. 30 triangles each."""
    a = np.linspace(0, 2 * math.pi, 9)
    for i in range(rows):
        for k in range(cols - i % 2):
            c, h, tint = x0 + r + (k + .5 * (i % 2)) * 2 * r, z + r + i * r * 1.78, paints[(i + k) % len(paints)]
            ring = np.column_stack([c + r * .97 * np.cos(a), np.full(9, y), h + r * .97 * np.sin(a)])
            m.grid("canvas", [ring + (0, long, 0), ring], tint=tint)
            m.put("canvas", np.concatenate([[(c, y + .012, h)], ring[:-1]]), [(0, j + 1, (j + 1) % 8 + 1) for j in range(8)], np.repeat([(0, -1., 0)], 9, 0), tint=tint, vary=.06)


BOTTLES = (          # the glass, its label, its cap or foil; how wide it is, and where its shoulder begins and its neck, as shares of its height
    ("#7a4216", "#eadfc2", "#1c1a18", .041, .56, .69), ("#c3d3cf", "#2c5c98", "#d5d8d9", .038, .6, .73), ("#1b3021", "#ece3cb", "#74202a", .037, .52, .75),
    ("#b07a24", "#f1ece0", "#2a2320", .043, .5, .6), ("#26150d", "#b18b3a", "#151312", .042, .58, .7), ("#9c231f", "#efe8d6", "#e6e0d2", .036, .61, .73),
    ("#cbd7d2", "#dfd9ca", "#8c2a27", .037, .63, .74), ("#2f5c2c", "#ecdfac", "#ab8839", .039, .48, .7), ("#99571c", "#1f1d1c", "#c9a24c", .044, .46, .6))


def spirits(m, x0, x1, y, z, high=.3, gap=.1, round_=False):
    """Bottles side by side with their backs to a wall, up to three of one kind next to each other, each with its label and its cap. What nobody sees isn't
    there. 39 triangles each, 78 if one can walk round them."""
    look, kind, left = dict(seg=6) if round_ else dict(seg=3, first=180, sweep=180), None, 0
    for x in np.arange(x0 + gap / 2, x1, gap):
        if not left:
            kind, left = m.pick(BOTTLES), m.pick((1, 2, 2, 3))
        left -= 1
        if not m.chance(.08):
            glass, label, cap, r, body, neck = kind
            h, low, n = high * m.rnd(.86, 1.), body * .2, r * .34
            parts = (((r, 0), (r, low)), glass), (((r, low), (r, body - .06)), label), (((r, body - .06), (r, body), (n, neck), (n, .86)), glass), (((n * 1.15, .86), (n * 1.15, 1), (0, 1)), cap)
            for line, paint in parts:
                lathe(m, "plastic", np.array(line) * (1, h), x, y, z, limit=70, tint=paint, vary=.05, **look)


def bulbs(m, points, sag=.2, gap=.55, tint="#ffdca4"):
    """Bulbs on a black cable from point to point. Unlike the shared ones they only glow: the walkthrough lights no more than forty lamps, and a club has enough
    of its own. 60 triangles a metre."""
    for a, b in zip(points, points[1:]):
        long = math.dist(a, b)
        line = np.asarray(fittings.hang(a, b, sag * (long / 4) ** 1.5, max(6, int(long * 2))))
        tube(m, "rubber", line, .006, 3, end="none", tint="black")
        for t in (np.arange(max(1, round(long / gap))) + .5) / max(1, round(long / gap)) * (len(line) - 1):
            x, y, z = line[int(t)] + (line[int(t) + 1] - line[int(t)]) * (t % 1)
            lathe(m, "rubber", [(.012, -.02), (.012, .01)], x, y, z, 5, tint="black"), lathe(m, "led", [(0, -.085), (.024, -.062), (.026, -.04), (.011, -.018)], x, y, z, 6, limit=80, tint=tint)


def case(m, x0, x1, z0, z1, rows=3, tint="white", back="sky", deep=.26, glow=True, stuff="gloss", behind_="gloss"):
    """Shelves of bottles on the wall behind a bar, with a strip of light under each board. 1,900 triangles for a metre and a half of three rows."""
    step = (z1 - z0) / rows
    m.quads(behind_, [[(x0, -.012, z0), (x1, -.012, z0), (x1, -.012, z1), (x0, -.012, z1)]], tint=back)
    for x in (x0, x1):
        box(m, stuff, (x - .02, -deep, z0 - .02), (x + .02, 0, z1 + .02), bevel=0, hide="f", tint=tint)
    for k in range(rows + 1):
        z = z0 + k * step
        box(m, stuff, (x0, -deep, z - .014), (x1, 0, z + .014), bevel=0, hide="f", tint=tint)
        if k and glow:
            box(m, "lamp", (x0 + .06, -.05, z - .03), (x1 - .06, -.03, z - .014), bevel=0, hide="tf")
        if k < rows:
            spirits(m, x0 + .05, x1 - .05, -deep + .1, z + .014, min(step - .08, .33))


def cabinets(m, x0, x1, tint="white", top=("steel", "silver"), n=4, high=.9, deep=.6, handle="silver"):
    """Low cupboards along the wall behind the bar, under one long worktop. 40 triangles a door."""
    box(m, "gloss", (x0, -deep + .03, FLOOR), (x1, 0, FLOOR + high - .04), bevel=0, hide="fbt", tint=tint)
    box(m, top[0], (x0 - .02, -deep, FLOOR + high - .04), (x1 + .02, 0, FLOOR + high), bevel=.006, hide="f", tint=top[1])
    step = (x1 - x0) / n
    for k in range(n):
        a = x0 + k * step
        box(m, "gloss", (a + .012, -deep + .012, FLOOR + .1), (a + step - .012, -deep + .03, FLOOR + high - .07), bevel=.004, hide="f", tint=tint)
        rod(m, "chrome", (a + step * .35, -deep - .008, FLOOR + high - .13), (a + step * .65, -deep - .008, FLOOR + high - .13), .007, 5, tint=handle)


# behind the kitchen --------------------------------------------------------------------------------------------------

def behind(m, tint="white", door="royal", trim="white", at=7.2, slits=((3.6, 1.3),), gas=(5., "silver"), meter=14.8, pipes=(), coolers=(), stuff="stucco", age=.5, more=()):
    """The back wall with what guests don't look at, each club's in an order of its own. All in metres along the wall: the staff's door at at with its lamp, high
    windows (middle, width), a cage of gas bottles (middle, paint), the meter, pipes up from it and on to pipes along under the roof, cooling units; more has
    other doors and windows, as in wall."""
    slit = lambda w: Window(w, .55, "jalousie", (1, 1), trim=trim, hood=None, room="kitchen" if w > 1 else "dark", age=age)
    wall(m, *side("back"), [(at, 0, Door(1.0, 2.1, "flush", door, trim=trim, hood="cap", room="kitchen", knob="lever")), *[(x, 1.75, slit(w)) for x, w in slits], *more], tint=tint, stuff=stuff, age=age)
    with m.along(*side("back")):
        fittings.bulkhead(m, at + .85, -.02, FLOOR + 2.2, .11, "silver", True)
        for x in coolers:
            rooftop.split(m, x, FLOOR + 1.55, tint="chalk", drop=.9)
        fittings.gas_bottles(m, gas[0], -.34, FLOOR, 3, .95, True, gas[1])
        fittings.meter(m, meter, 0, FLOOR + 1.5)
        rooftop.runs(m, ((meter, 0, FLOOR + 1.9), (meter, 0, TOP - .15), (pipes, 0, TOP - .15)), 2)


def sun_heater(m, x, y, z, turn=0., tint="white"):
    """Water heated on a roof: a dark panel on legs with a tank along its top, looking to +y. 130 triangles."""
    with m.at(x, y, z, turn):
        with m.at(0, 0, .5, tip=-28):
            box(m, "gloss", (-.62, -.95, -.05), (.62, .95, .02), bevel=0, tint="silver")
            m.quads("gloss", [[(-.57, -.9, .024), (.57, -.9, .024), (.57, .9, .024), (-.57, .9, .024)]], tint="#14181d")
            for c in np.linspace(-.48, .48, 7):
                m.quads("gloss", [[(c - .006, -.9, .028), (c + .006, -.9, .028), (c + .006, .9, .028), (c - .006, .9, .028)]], tint="#5a4a3c")
        for s in (-1, 1):
            beam(m, "gloss", (s * .5, -.8, 0), (s * .5, -.8, .9), .04, .04, bevel=0, tint="silver"), beam(m, "gloss", (s * .5, .8, 0), (s * .5, .8, .1), .04, .04, bevel=0, tint="silver")
        with m.at(-.72, -1.0, 1.12, lean=90):
            lathe(m, "gloss", [(0, 0), (.2, .02), (.24, .06), (.24, 1.38), (.2, 1.42), (0, 1.44)], seg=12, limit=60, tint=tint)


def bag(m, x, y, z, turn=0., tint="white", second="royal"):
    """A striped beach bag standing open, its handles fallen to one side. 110 triangles."""
    with m.at(x, y, z, turn):
        a = np.linspace(0, 2 * math.pi, 13)
        rows = [np.column_stack([w * np.cos(a), d * np.sin(a), np.full(13, h)]) for w, d, h in ((.17, .08, 0), (.2, .1, .1), (.21, .1, .2), (.22, .085, .3), (.225, .07, .34), (.2, .05, .3))]
        for k, (p, q) in enumerate(zip(rows, rows[1:])):
            m.grid("canvas", [p, q], tint=second if k % 2 else tint)
        for s in (-1, 1):
            tube(m, "canvas", [(-.1, s * .07, .33), (-.06, s * .15, .42), (.06, s * .15, .42), (.1, s * .07, .33)], .009, 4, end="none", tint="cream")


def sandals(m, x, y, z, turn=0., tint="coral"):
    """A pair of beach sandals kicked off. 70 triangles."""
    for s in (-1, 1):
        with m.at(x + s * .07, y + .03 * s, z, turn + s * 14):
            sole = [(-.03, -.12), (.03, -.12), (.042, .05), (.02, .13), (-.02, .13), (-.042, .05)]
            floor(m, "plastic", sole, .018, cut=9, tint=tint)
            m.grid("plastic", [[(a, b, h) for a, b in sole + sole[:1]] for h in (0, .018)], tint=tint)
            for c in (-.032, .032):
                beam(m, "plastic", (c, .0, .02), (0, .075, .045), .012, .006, bevel=0, tint="white")


def empties(m, x, y, n=3, turn=4):
    """Crates of empty bottles stacked up by the kitchen's door."""
    for k in range(n):
        props.prop(m, "crate_plastic", x + .03 * (k % 2), y, FLOOR + .004 + k * props.top("crate_plastic"), turn - 7 * k, light=True)


def blown(m, x, y, wide=1.8, deep=.8, high=.05):
    """Sand blown onto a floor: a low heap whose edge runs out under the boards, so that no line shows where it ends. 90 triangles."""
    a, r = np.linspace(0, 2 * math.pi, 16), np.array([1.1, .8, .5, .2])
    wave = 1 + .22 * np.sin(a * 2 + m.rnd(0, 6)) + .13 * np.sin(a * 5 + m.rnd(0, 6))
    far = [np.clip(y + deep / 2 * k * wave * np.sin(a), -9.97, 9.97) for k in r]                    # it stops at the edge of the terrace
    rows = np.array([np.column_stack([x + wide / 2 * k * wave * np.cos(a), q, np.full(16, FLOOR + high * (1 - k ** 1.5) - .004)]) for k, q in zip(r, far)])
    m.grid("sand", rows, uv=rows[..., :2] * .5, tint="#f7e8cc")
