"""Things in a boat that open: a deck hatch on gas struts, a sliding glass door, a door on hinges, a bathing platform that goes down.

Each is a part that moves (m.part). In the boat the player owns they are shut until the player opens them. In the boat at rest doors stand open, so that one can walk in.
Anything else that opens is drawn in an m.part of the design's own.
"""
import numpy as np

from shop.outline import rounded
from shop.solids import beam, box, lathe, rod, tube

from .engine_room import quiet
from .glasswalls import bars
from .marine import bent, slab

DARK, STEEL = "#1d2023", "#b9bdbd"
OUTER, INNER = ((.012, .016, .02), .82), ((.62, .74, .76), .08)          # glass from outside and from inside: its tint and how much it hides
STEPS = 11          # how many places of a strut's way the file gives


def pane(m, x0, z0, x1, z1, y=0., outer=OUTER, inner=INNER, gap=.012):
    """Glass in a wall's frame, dark from outside (-y) and clear from inside."""
    q = np.array([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], float)
    m.quads("glass", [q], tint=outer[0], fade=outer[1]), m.quads("glass", [(q + (0, gap, 0))[::-1]], tint=inner[0], fade=inner[1])


# hatches ------------------------------------------------------------------------------------------------------

def hatch(m, name="hatch_engine", w=1.2, l=1.4, x=0., y=0., z=0., turn=0., to=82., label="Engine hatch", deck="teak", tint="#e4e2da", struts=True, deep=.12):
    """A hatch flush in a deck whose surface is at z: its hinges along x at y, its lid w wide and l long towards +y of its own frame. The caller leaves a hole as large, from
    (x - w/2, y) to (x + w/2, y + l), in a deck deep thick, and room for the struts .4 m under it. 1,300 triangles. Parts: <name>, <name>_strut_1 and _2, each with its _rod."""
    plain = not m.live
    with m.at(x, y, z, turn=turn):
        for a, b, c, d in ((-w / 2, 0, -w / 2 + .03, l), (w / 2 - .03, 0, w / 2, l), (-w / 2 + .03, l - .03, w / 2 - .03, l), (-w / 2 + .03, 0, w / 2 - .03, .03)):
            box(m, "satin", (a, b, -deep), (c, d, -.062), .003, tint=tint), box(m, "rubber", (a + .006, b + .006, -.062), (c - .006, d - .006, -.055), 0, hide="b")
        u = w / 2 - .002
        q = [(-u, .002), (u, .002), (u, l - .002), (-u, l - .002)]
        for (a, b), (c, d) in zip(q, q[1:] + q[:1]):
            m.quads("satin", [[(c, d, -.062), (a, b, -.062), (a, b, -.001), (c, d, -.001)]], tint=tint)
        with m.part(name, role="hatch", kind="turn", axis=(1, 0, 0), to=(0, to), label=label):
            _lid(m, w - .012, l, deck, tint, plain)
        for k, s in enumerate((-1, 1), 1) if struts and not plain else ():
            _strut(m, f"{name}_strut_{k}", name, s * (w / 2 - .055), l, to)


def _lid(m, w, l, deck, tint, plain):
    """A moulded tray with the deck laid in it, a flush ring to lift it by, foam under it."""
    with m.at(0, l / 2):
        out = rounded(w, l - .012, .012, 2)
        slab(m, "satin", out, 0., .05, .003, tint=tint)
        slab(m, deck, rounded(w - .05, l - .062, .008, 2), .0015, .002, 0., under=False)
    if plain:
        return
    with m.at(0, l - .16, .0015):
        lathe(m, "chrome", [(.045, 0), (.045, .002), (.038, .0025), (.037, -.0005), (0, -.0005)], seg=24, tint=STEEL)
        a = np.linspace(0, 2 * np.pi, 17)
        tube(m, "chrome", np.column_stack([.026 * np.cos(a), .026 * np.sin(a), 0 * a + .003]), .0035, 6, end="none", tint="silver"), box(m, "chrome", (-.01, -.031, 0), (.01, -.022, .006), .001, tint=STEEL)
    with m.at(0, l / 2, -.0505, tip=90):
        quiet(m, -w / 2 + .08, w / 2 - .08, -l / 2 + .08, l / 2 - .08, 0, .5)
    for s in (-1, 1):
        box(m, "chrome", (s * w * .32 - .05, .004, -.06), (s * w * .32 + .05, .03, -.048), .002, tint=STEEL)


def _strut(m, name, lid, x, l, to):
    """A gas strut. Its tube turns about a foot under the deck and its rod slides out of it. Neither goes evenly with the lid, so each has its steps: where it is at
    0, 1/10, 2/10 ... of the lid's way."""
    foot, head = np.array([.1 * l, -.34]), np.array([.42 * l, -.056])
    a = np.radians(np.linspace(0, to, STEPS))
    way = np.column_stack([head[0] * np.cos(a) - head[1] * np.sin(a), head[0] * np.sin(a) + head[1] * np.cos(a)]) - foot
    long, lean = np.linalg.norm(way, axis=1), np.degrees(np.unwrap(np.arctan2(way[:, 1], way[:, 0])))
    body, turns = long[0] - .07, (lean - lean[0]).round(2)
    wall = x + np.sign(x) * .035
    box(m, "chrome", (wall - .008, foot[0] - .03, foot[1] - .03), (wall + .008, foot[0] + .03, -.1), .002, tint=STEEL), rod(m, "chrome", (x, *foot), (wall, *foot), .007, 8, tint=STEEL)
    box(m, "chrome", (x - .012, foot[0] - .03, foot[1] - .02), (x + .02, foot[0] + .02, foot[1] + .02), .002, tint=STEEL)
    more = dict(role="strut", follows=lid)
    with m.part(name, at=(x, *foot), tip=lean[0], kind="turn", axis=(1, 0, 0), to=(min(turns), max(turns)), steps=turns.tolist(), **more):
        rod(m, "satin", (0, 0, 0), (0, body, 0), .013, 12, tint="black"), lathe(m, "chrome", [(0, -.012), (.014, -.012), (.014, .012), (0, .012)], seg=12, tint=STEEL)
        with m.part(f"{name}_rod", kind="slide", axis=(0, 1, 0), to=(0, max(long) - long[0]), steps=(long - long[0]).round(4).tolist(), **more):
            rod(m, "chrome", (0, .03, 0), (0, long[0], 0), .006, 10, tint="silver"), lathe(m, "chrome", [(0, -.012), (.013, -.012), (.013, .012), (0, .012)], 0, long[0], seg=12, tint=STEEL)


# doors --------------------------------------------------------------------------------------------------------

def _handle(m, x, z, y0, y1):
    """A bar to pull on both sides of a leaf."""
    for y, s in ((y0, -1), (y1, 1)):
        tube(m, "chrome", bent([(x, y, z - .15), (x, y + s * .04, z - .15), (x, y + s * .04, z + .15), (x, y, z + .15)], .025), .009, 8, tint="silver")


def _fixed(m, x0, x1, z0, z1, a, b, w, deep, tint, outer, inner):
    """What stands still of a glass wall: its frame, the flat sill from a to b, the panes beside that."""
    sides = sorted({x0, a, b, x1})
    bars(m, "satin", [(x0, z1 - w, x1, z1), (x0, z0, a, z0 + w), (b, z0, x1, z0 + w)] + [(min(max(x - w / 2, x0), x1 - w), z0, max(min(x + w / 2, x1), x0 + w), z1 - w) for x in sides],
         0, deep, back=True, tint=tint)
    box(m, "chrome", (a, -.01, z0 - .02), (b, deep + .06, z0 + .008), .002, hide="b", tint=STEEL)
    for u, v in zip(sides, sides[1:]):
        if (u, v) != (a, b):
            pane(m, u + w / 2, z0 + w, v - w / 2, z1 - w, deep * .35, outer, inner)


def sliding_door(m, name="door_saloon", x0=-1.2, x1=1.2, z0=0., z1=2.02, way=(-.5, .5), label="Saloon door", tint=DARK, deep=.08, ajar=None, outer=OUTER, inner=INNER):
    """A glass wall in a wall's frame, from x0 to x1 and z0 to z1, with a door that slides over the opening way, its leaf running inside (+y) along the fixed pane beside it. The
    sill is flat. ajar: whether the leaf stands open as drawn; None opens it in the boat at rest. 700 triangles. Part: <name>, from shut to open."""
    a, b = way
    w, long, right = .05, b - a, x1 - b >= a - x0
    go = long if right else -long
    if max(x1 - b, a - x0) < long - .05:
        raise ValueError(f"{name}: the door is {long:.2f} m wide, and there is no pane as wide for it to slide behind")
    ajar = not m.live if ajar is None else ajar
    _fixed(m, x0, x1, z0, z1, a, b, w, deep, tint, outer, inner)
    box(m, "satin", (min(a, a + go) - .03, deep + .002, z1 - .04), (max(b, b + go) + .03, deep + .07, z1 + .01), .004, tint=tint)          # the rail it hangs on
    shut = (a - .02, deep + .012, z0 + .012)
    with m.part(name, at=shut if not ajar else (shut[0] + go, *shut[1:]), role="door", kind="slide", axis=(1 if right else -1, 0, 0), to=(0, long) if not ajar else (-long, 0), label=label):
        x, h, f = long + .04, z1 - z0 - .05, .055
        bars(m, "satin", [(0, 0, x, f), (0, h - f, x, h), (0, f, f, h - f), (x - f, f, x, h - f)], 0, .036, back=True, tint=tint)
        pane(m, f, f, x - f, h - f, .012, outer, inner)
        _handle(m, f / 2 if right else x - f / 2, .98, 0, .036)


def door(m, name="door_cabin", w=.62, h=1.9, x=0., z=0., y=0., to=95., label="Cabin door", tint="#a9865a", stuff="gloss", glass=False, ajar=None, frame="#dcd9d0"):
    """A door on hinges in a wall's frame: the leaf from x to x + w, hinges at x, opening towards -y. ajar as in sliding_door. 500 triangles. Part: <name>."""
    ajar = not m.live if ajar is None else ajar
    bars(m, "satin", [(x - .04, z, x, z + h + .04), (x + w, z, x + w + .04, z + h + .04), (x, z + h, x + w, z + h + .04)], y - .012, y + .06, back=True, tint=frame)
    with m.part(name, at=(x + .003, y - .002, z + .008), turn=-to if ajar else 0, role="door", kind="turn", axis=(0, 0, -1), to=(0, to) if not ajar else (-to, 0), label=label):
        u, v = w - .006, h - .014
        if glass:
            bars(m, "satin", [(0, 0, u, .06), (0, v - .06, u, v), (0, .06, .06, v - .06), (u - .06, .06, u, v - .06)], 0, .035, back=True, tint=DARK), pane(m, .06, .06, u - .06, v - .06, .012)
        else:
            box(m, stuff, (0, 0, 0), (u, .035, v), .003, tint=tint)
        for y_, s in ((0, -1), (.035, 1)):
            rod(m, "chrome", (u - .06, y_, .98), (u - .06, y_ + s * .045, .98), .01, 8, tint="silver"), rod(m, "chrome", (u - .052, y_ + s * .045, .98), (u - .17, y_ + s * .045, .98), .009, 8, tint="silver")


def platform(m, name="platform", w=3.2, l=1.3, x=0., y=0., z=.35, drop=.7, label="Bathing platform", tint="#e4e2da", thick=.12):
    """A bathing platform behind a boat, its forward edge at y and its top at z, which goes down drop metres on two arms. 500 triangles. Part: <name>."""
    with m.part(name, at=(x, y, z), role="platform", kind="slide", axis=(0, 0, -1), to=(0, drop), label=label):
        with m.at(0, -l / 2):
            out = rounded(w, l, .18, 5)
            slab(m, "gelcoat", out, 0., thick, .02, tint=tint), slab(m, "teak", out * ((w - .12) / w, (l - .12) / l), .002, .003, 0., under=False)
        for s in (-1, 1):
            beam(m, "satin", (s * w * .3, -l * .5, -thick - .03), (s * w * .3, .02, -thick - .03), .07, .06, tint=STEEL)
            tube(m, "chrome", bent([(s * (w / 2 - .12), -l + .3, 0), (s * (w / 2 - .12), -l + .3, .1), (s * (w / 2 - .12), -l + .5, .1), (s * (w / 2 - .12), -l + .5, 0)], .03), .012, 7, tint="silver")
