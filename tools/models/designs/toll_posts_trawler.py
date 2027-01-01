"""The third: the wheelhouse of the Mariposa, lifted off when she was broken up and set down on lorry tyres by the road. Its keeper was her cook. He
has a saint in the corner, lamps off a lorry's battery, and her mast still over his head."""
import numpy as np

from parts import cloth, fittings, household, props
from shop.letters import flat, lay, moved
from shop.outline import oblong, rounded
from shop.solids import beam, box, plate, rod, tube

from . import fights_fire as fires
from . import fights_heap as heap
from . import fights_post as base
from . import fights_round as rounds

X0, X1, BACK, FRONT = -4.26, -1.34, -2.0, .84
FLOOR, EAVES = .22, 2.3
WHITE, BLUE, RED = "#e2ddd0", "#3f78a0", "#b5443a"


def post(m):
    """All of it: the hut, what is in it, the yard, the pole."""
    for x in (X0 + .4, -2.8, X1 - .4):
        for y in (BACK + .4, FRONT - .45):
            rounds.tyres(m, 1, x, y, 0, .36, .2)
    house(m), front(m), roof(m), inside(m), yard(m)
    base.pole(m, ("#3f78a0", "#e4ddc9", ), 78, "cans", "PARE", "lantern")


def house(m):
    """Upright boards between a skirting and a rail, blue to the height of a man's belt, with rounded corners of sheet iron."""
    box(m, "dock", (X0, BACK, FLOOR - .05), (X1, FRONT, FLOOR), .004)
    for a, b, holes in (((X0, FRONT), (X0, BACK), ((.55, 1.2, 1.25, 1.95), (1.6, 1.2, 2.3, 1.95))), ((X0, BACK), (X1, BACK), ((.5, 1.25, 1.05, 1.8),)), ((X1, BACK), (X1, FRONT), ((1.72, FLOOR, 2.44, 2.1), (.55, 1.2, 1.25, 1.95)))):
        with m.along(a, b):
            long = abs(a[0] - b[0]) + abs(a[1] - b[1])
            side(m, long, holes)
    for x in (X0, X1):
        for y in (BACK, FRONT):
            rod(m, "paint", (x, y, FLOOR - .05), (x, y, EAVES + .05), .065, 10, tint=WHITE)


def side(m, long, holes):
    """One side in its own frame: panels round the openings, a belt of blue, a white rail, frames with round corners. A hole that starts at the floor is a door."""
    doors, panes = [h for h in holes if h[1] <= FLOOR + .01], [h for h in holes if h[1] > FLOOR + .01]
    shape, runs = (doorway(long, doors[0]), [(0, doors[0][0]), (doors[0][2], long)]) if doors else (_cut(0, FLOOR, long, EAVES), [(0, long)])
    plate(m, "paint", shape, .05, holes=[_cut(*h) for h in panes], y=-.05, tint=WHITE, back=True)
    for a, b in runs:
        belt(m, a, b), heap.patches(m, "chips", a + .02, b - .02, 1.0, EAVES - .02, .25, y=-.0515, cut=.25, low=.7, holes=np.add(holes, (-.06, -.06, .06, .06)).tolist())
    for hole in panes:
        window(m, *hole)


def _cut(x0, z0, x1, z1):
    """The outline of an opening."""
    return oblong(x1 - x0, z1 - z0, (x0 + x1) / 2, (z0 + z1) / 2)


def belt(m, a, b):
    """Blue boards up to a man's belt, from a to b, under a varnished rail."""
    box(m, "paint", (a, -.06, FLOOR), (b, -.05, .95), 0, tint=BLUE), beam(m, "varnish", (a, -.065, .97), (b, -.065, .97), .03, .06, (0, 1, 0), .004)
    heap.patches(m, "chips", a + .02, b - .02, FLOOR + .02, .93, .4, y=-.0615, cut=.3, low=.5)
    n = round((b - a) / .14)
    for x in a + (b - a) * np.arange(1, n) / n:
        m.quads("dark", [[(x - .003, -.0612, FLOOR), (x + .003, -.0612, FLOOR), (x + .003, -.0612, .95), (x - .003, -.0612, .95)]], tint="black")


def doorway(long, hole):
    """The outline of a side that a door is cut into from below."""
    x0, _, x1, z1 = hole
    return np.array([(0, FLOOR), (x0, FLOOR), (x0, z1), (x1, z1), (x1, FLOOR), (long, FLOOR), (long, EAVES), (0, EAVES)])


def window(m, x0, z0, x1, z1):
    """A bronze-green frame on screws and a pane with salt on it."""
    x, z, w, h = (x0 + x1) / 2, (z0 + z1) / 2, x1 - x0, z1 - z0
    plate(m, "steel", rounded(w + .1, h + .1, .09, 3, x, z), .03, holes=[rounded(w - .02, h - .02, .07, 3, x, z)], y=-.072, tint="#6f8a7a", back=True)
    box(m, "glass", (x0, -.03, z0), (x1, -.022, z1), 0, tint="#52605a", fade=.4, hide="lrtb")
    heap.band(m, "streaks", x0 + .02, x1 - .02, z0 - .05, .3, .5, y=-.0535)


def front(m):
    """The side on the road: three windows raked forward were knocked out for a hatch, the sill is the counter, her name stands over it."""
    with m.along((X1, FRONT), (X0, FRONT)):
        long = X1 - X0
        plate(m, "paint", oblong(long, .98 - FLOOR, long / 2, (.98 + FLOOR) / 2), .05, y=-.05, tint=WHITE, back=True), box(m, "paint", (0, -.06, FLOOR), (long, -.05, .9), 0, tint=BLUE)
        heap.patches(m, "chips", .02, long - .02, FLOOR + .02, .88, .5, y=-.0615, cut=.3, low=.5)
        box(m, "varnish", (-.05, -.28, .96), (long + .05, .16, 1.0), .008)
        for x in (.0, .98, 1.94, long):
            beam(m, "paint", (x, -.02, 1.0), (x, -.02, EAVES), .07, .08, (0, 1, 0), .006, tint=WHITE)
        box(m, "paint", (-.03, -.12, 1.98), (long + .03, 0, EAVES + .02), .006, tint=WHITE)
        flat(m, "gloss", [(BLUE, moved(lay("MARIPOSA", "roman", fit=(2.3, .17)), long / 2, 2.15))], -.1215)
        with m.at(1.72, -.065, .3):
            base.prices(m, (("BICICLETA", 10), ("CARRO", 60), ("MÚSICOS", "UNA CANCIÓN")), "DIEZMO", 1.1, .56)
        for s in (0, long):
            with m.at(s, -.34, 1.62):
                beam(m, "iron", (0, .3, .1), (0, 0, .1), .02, .02, None, 0, tint="#3a3530")
                rod(m, "gloss", (0, 0, -.09), (0, 0, .08), .05, 10, tint="#b0302c" if s else "#3f8a5a"), rod(m, "chrome", (0, 0, .08), (0, 0, .11), .055, 10, taper=0.55, tint="#a78d55"), rod(m, "chrome", (0, 0, -.11), (0, 0, -.09), .055, 10, tint="#a78d55")
        props.prop(m, "jug", 2.5, .0, 1.0, light=True), props.prop(m, "ammo_box", .5, -.05, 1.0, 20)


def roof(m):
    """A cambered deck with a rounded edge, hand rails, the mast with its lamps and a line of flags, a life ring without her name."""
    u, v = np.meshgrid(np.linspace(-1, 1, 11), np.linspace(-1, 1, 9))
    top = lambda u, v: np.stack([(X0 + X1) / 2 + u * 1.68, (BACK + FRONT) / 2 + .14 + v * 1.74, EAVES + .1 + .1 * (1 - u * u) + .03 * (1 - v ** 4)], -1)
    m.grid("canvas", top(u, v), tint="#b9b6a6")
    low = top(u, v) * (1, 1, 0) + (0, 0, EAVES + .002)
    m.grid("paint", low[:, ::-1], tint=WHITE)
    rim = np.concatenate([top(u, v)[0], top(u, v)[1:, -1], top(u, v)[-1, -2::-1], top(u, v)[-2::-1, 0]]) - (0, 0, .025)
    edge = np.concatenate([q[:-1] for q in (low[0], low[:, -1], low[-1, ::-1], low[::-1, 0])] + [low[:1, 0]])
    m.grid("paint", np.stack([edge, rim]), tint=WHITE)                                   # the side of the deck between its underside and its rounded edge
    half = (rim[:1] + rim[1:2]) / 2                                                      # its ends meet half-way along a side, not at a corner
    tube(m, "paint", np.concatenate([half, rim[1:], half]), .045, 7, tint=RED, end="none")
    for s in (-1, 1):
        x = (X0 + X1) / 2 + s * 1.3
        tube(m, "chrome", [(x, BACK + .3, EAVES + .12), (x, BACK + .3, EAVES + .28), (x, FRONT - .3, EAVES + .28), (x, FRONT - .3, EAVES + .12)], .016, 6, tint="#a9a69a")
    x = -2.8
    rod(m, "paint", (x, -1.2, EAVES + .1), (x, -1.25, 3.62), .05, 8, taper=0.6, tint="#c9b27a"), rod(m, "paint", (x - .5, -1.22, 3.2), (x + .5, -1.22, 3.2), .02, 6, tint="#c9b27a")
    rod(m, "lamp", (x, -1.25, 3.62), (x, -1.25, 3.7), .04, 8)
    for s in (-1, 1):
        rod(m, "iron", (x, -1.22, 3.5), (x + s * 1.4, -1.5, EAVES + .1), .005, 4, end="none", tint="#3a3530")


def inside(m):
    """Her wheel is still there, and his stove; the saint stands in the corner towards the sea."""
    with m.at(-2.1, BACK + .35, FLOOR), m.at(0, 0, .95, tip=90):
        tube(m, "varnish", [(.3 * np.cos(a), .3 * np.sin(a), 0) for a in np.linspace(0, 2 * np.pi, 17)], .022, 6, end="none")
        for k in range(8):
            a = k * np.pi / 4
            rod(m, "varnish", (.05 * np.cos(a), .05 * np.sin(a), 0), (.42 * np.cos(a), .42 * np.sin(a), 0), .013, 6)
        rod(m, "chrome", (0, 0, -.1), (0, 0, .04), .06, 9, tint="#a78d55")
    box(m, "varnish", (-2.25, BACK + .06, FLOOR), (-1.95, BACK + .26, 1.1), .01), base.bunk(m, X0 + 1.1, BACK + .42, FLOOR, tint="#5c7f6a")
    with m.at(X0 + .34, .36, 1.02, turn=142):
        base.shrine(m, "SANTA CALMA", "#3f78a0")
    box(m, "ply", (X0 + .05, -.1, .98), (X0 + .5, .78, 1.02), 0)
    props.prop(m, "gas_small", X1 - .4, .35, FLOOR, light=True), props.prop(m, "stool_bar", -2.5, .1, FLOOR, 0, light=True, size=.85), fittings.bulb(m, -2.8, -.5, EAVES, .03, .25)


def yard(m):
    """A net hung to dry for a wall, chairs, the battery and its string of lamps from the mast to the pole, the steps of the hut."""
    rounds.wall(m, ((-.95, 1.06), (1.66, 1.06)), .82, worn=.25)
    for k in range(2):
        box(m, "dock", (X1 + .07 + .3 * k, -.34, 0), (X1 + .37 + .3 * k, .44, .22 - .1 * k), .006)
    rod(m, "bare", (1.78, -1.75, 0), (1.8, -1.78, 2.35), .035, 7, taper=0.8, tint="#8f7c62"), rod(m, "bare", (-.55, -1.9, 0), (-.55, -1.92, 2.3), .035, 7, taper=0.8, tint="#8f7c62")
    rod(m, "rope", (-.55, -1.92, 1.7), (1.8, -1.78, 1.72), .01, 5), cloth.netting(m, (-.45, -1.915, 1.7), (1.7, -1.786, 1.72), .95, .55, tint="#5f8f8a", floats=RED)
    at = (.2, -1.45)
    base.battery(m, *at, turn=12), base.wires(m, ((-.55, -1.92, 2.28), (1.8, -1.78, 2.33)), at), base.wires(m, ((-.55, -1.92, 2.28), (X1 - .1, FRONT - .1, 2.36)))
    props.prop(m, "crate_plastic", 1.02, -.68, 0, 12, size=1.15, tint="#2f5f9e", light=True), box(m, "ply", (.72, -.98, .29), (1.32, -.4, .315), 0), base.cards(m, 1.02, -.69, .3155, 10, .2)
    for x, y, turn in ((.45, -.5, -70), (1.62, -.72, 100)):
        props.prop(m, "chair_blue" if x < 1 else "chair_cafe", x, y, 0, turn, light=True)
    fires.fire(m, -.45, -.25, "stove", 2, 15, "#8a5a3c"), household.trap(m, 2.3, -.9, 0, 20, light=True), household.coil(m, 2.35, .35, 0, .22, 4)
