"""The assault course of Merryweather's base, the high half: the net over its frame, the gallows with five ropes, the pipes. Runners come from +y."""
import numpy as np

from parts import fittings
from shop.letters import flat, lay
from shop.order import model
from shop.solids import beam, box, lathe, post, rod, tube

from . import base_bits as bits
from .base_bits import FIRE, PALE, WARN
from .base_course import DAMP, OLD, RUBBED, SAND, TIMBER, bolt, station, trodden


def plate_on(m, x, y, z, w, h, way):
    """A steel plate with four bolts where two timbers meet; way is the side it lies on: (0, 1, 0) or (1, 0, 0) and their like."""
    out, along = np.array(way, float), np.array((abs(way[1]), abs(way[0]), 0.))
    mid = np.array((x, y, z), float)
    low, far = mid - along * w / 2 - (0, 0, h / 2), mid + along * w / 2 + out * .008 + (0, 0, h / 2)
    box(m, "steel", np.minimum(low, far), np.maximum(low, far), 0, tint="#7d766b")
    for a in (-1, 1):
        for b in (-1, 1):
            bolt(m, *(mid + out * .008 + along * a * w * .32 + (0, 0, b * h * .32)), way, .02)


def banded(m, x, y, high, w):
    """A great post: its foot tarred against the wet, a yellow band at a man's height, the top capped with tin."""
    post(m, "bare", x, y, -.4, high, w, tint=m.pick((TIMBER, OLD)), bevel=.018, end="t")
    box(m, "gloss", (x - w / 2 - .003, y - w / 2 - .003, -.05), (x + w / 2 + .003, y + w / 2 + .003, .32), 0, hide="b", tint="#4a443b")
    box(m, "gloss", (x - w / 2 - .003, y - w / 2 - .003, 1.55), (x + w / 2 + .003, y + w / 2 + .003, 1.75), 0, tint=WARN)


# six: the net -------------------------------------------------------------------------------------------------

WIDE, TOP, FOOT = 2.8, 6., 2.5          # the net's half width, the height of the beam, how far out it is pegged


def on_net(u, v, s):
    """A place on one side of the net: u from -1 to 1 across it, v from 0 at the ground to 1 on the beam. It hangs in a little between its edges."""
    sag = .22 * np.sin(np.pi * v) * (1 - .55 * np.abs(u) ** 2)
    y = s * (FOOT * (1 - v) + .17 * v - sag)
    return np.stack(np.broadcast_arrays(u * WIDE * (1 - .03 * np.sin(np.pi * v)), y, v * TOP + .03 - .05 * sag), -1)


@model("cayo_mw_course_net_01", dirt=.5)
def net(m, n):
    """Six metres up, a leg over a beam that is black with sweat, six metres down. The bell on top is for those who get there."""
    trodden(m, 0, 0, 6.2, 5.9, [(x, s * 2.2, .6) for s in (-1, 1) for x in (-1.5, 0, 1.4)], .06)
    for x in (-2.85, 0, 2.85):
        banded(m, x, 0, 5.85, .3)
        for s in (-1, 1):
            plate_on(m, x, s * .15, 5.86, .24, .42, (0, s, 0))
    box(m, "bare", (-3., -.15, 5.85), (3., .15, 6.15), .03, 1.5, tint=TIMBER), box(m, "bare", (-2.55, -.1, 6.1), (2.55, .1, 6.156), .02, 1.5, tint=RUBBED)
    for a, b in ((-2.85, 0), (0, 2.85)):
        for lo, hi in ((.25, 2.9), (2.9, 5.6)):
            beam(m, "bare", (a + .1, -.03, lo), (b - .1, -.03, hi), .07, .14, (0, 1, 0), .008, 1.5, tint=OLD)
        beam(m, "bare", (a, 0, 2.95), (b, 0, 2.95), .12, .16, (0, 1, 0), .01, 1.5, tint=OLD)
    for s in (-1, 1):
        mesh(m, s)
    bell(m), station(m, 6, "NET", ("MAX 4 MEN OR 1 COOK", "RING BELL. COME DOWN."), 3.3, 2.5)


def mesh(m, s):
    """Thirteen ropes up, twelve across, a thick one all round; one square has been knotted anew in blue fishing line."""
    for i in range(13):
        u, edge = -1 + 2 * i / 12, i in (0, 12)
        tube(m, "rope", on_net(u, np.linspace(0, 1, 6), s), .026 if edge else .017, 4, end="none", tint="#a8977a" if edge else m.pick(("#cbb88f", "#c0ad86", "#d6c49c")))
        rod(m, "iron", (*on_net(u, 0., s)[:2], -.2), (*(on_net(u, 0., s)[:2] + (0, s * .03)), .09), .014, 5, tint="#8b857a")
        tube(m, "rope", [(u * WIDE, s * .165, TOP + .02), (u * WIDE, s * .165, TOP + .17), (u * WIDE, 0, TOP + .17)], .02, 4, end="none", tint="#b7a47e")
    for j in range(1, 13):
        tube(m, "rope", on_net(np.linspace(-1, 1, 6), np.full(6, j / 13), s), .017, 4, end="none", tint=m.pick(("#cbb88f", "#c0ad86", "#d6c49c")))
    u0, v0 = -1 + 2 * 8 / 12, (5 if s > 0 else 3) / 13
    for a, b in (((0, 0), (1, 1)), ((1, 0), (0, 1)), ((.5, 0), (.5, 1))):
        ends = [on_net(u0 + p / 6, v0 + q / 13, s) for p, q in (a, b)]
        rod(m, "plastic", *ends, .008, 4, end="none", tint="#3f6f9a")


def bell(m):
    """A ship's bell on a bracket in the middle of the beam, low enough to slap."""
    tube(m, "iron", [(1.9, -.02, 6.12), (1.9, -.02, 6.46), (2.12, -.02, 6.46)], .018, 5, tint="#857c70")
    with m.at(2.1, -.02, 6.24):
        lathe(m, "brass", [(.095, 0), (.078, .05), (.062, .13), (.045, .17), (0, .185)], seg=10, limit=50, tint="#c9a24e"), lathe(m, "brass", [(0, .15), (.05, .11), (.085, .005)], seg=10, limit=50, tint="#7d6634")
        rod(m, "iron", (0, 0, .18), (0, 0, .22), .01, 5)
        rod(m, "rope", (0, 0, .1), (0, 0, -.1), .01, 4, tint="#cbb88f")


# seven: the ropes ---------------------------------------------------------------------------------------------

@model("cayo_mw_course_ropes_01", dirt=.5)
def ropes(m, n):
    """Five ropes under a beam as long as a lorry. Tape at four metres says who has passed; nobody has touched the fifth since it frayed."""
    trodden(m, 0, 0, 8.2, 2.7, [(-4 + 8 * (i + 1) / 6, 0, .5) for i in range(5)], .07)
    for s in (-1, 1):
        for y in (-.9, .9):
            banded(m, s * 3.85, y, 5.9, .26)
        box(m, "bare", (s * 3.85 - .1, -1., 5.7), (s * 3.85 + .1, 1., 5.9), .012, 1.5, tint=OLD)
        for z0, z1 in ((.4, 2.9), (2.9, 5.4)):
            beam(m, "bare", (s * 3.85, -.9, z0), (s * 3.85, .9, z1), .07, .14, (s, 0, 0), .008, 1.5, tint=OLD)
        for z in (2.9, 4.72):
            beam(m, "bare", (s * 3.85, -.9, z), (s * 3.85, .9, z), .1, .15, (s, 0, 0), .008, 1.5, tint=TIMBER)
        beam(m, "bare", (s * 3.85, 0, 4.7), (s * 2.75, 0, 5.92), .13, .14, (0, 1, 0), .01, 1.5, tint=OLD)
        for y in (-.9, .9):
            plate_on(m, s * 3.98, y, 5.72, .2, .36, (s, 0, 0))
    box(m, "bare", (-4., -.13, 5.9), (4., .13, 6.16), .025, 1.5, tint=TIMBER)
    for i in range(5):
        one_rope(m, -4 + 8 * (i + 1) / 6, i)
    for s in (-1, 1):
        beam(m, "bare", (-3.3, s * 1.2, .02), (3.3, s * 1.2, .02), .14, .16, (0, 0, 1), .01, 1.5, tint=OLD)
    with m.at(0, .13, 6.03, turn=180):
        bits.lettered(m, "GRAVITY IS STAFF", 0, 0, (2.6, .15), PALE, "army", -.0015)
    station(m, 7, "ROPES", ("HANDS, THEN FEET", "THEN EXCUSES"), 3.35, 1.25)


def one_rope(m, x, i):
    """One rope from its shackle to a hand above the sand: grey and hairy below, where palms have been, tape at four metres."""
    lean = m.rnd(-.06, .06)
    line = [(x, 0, 5.72), (x + lean * .3, 0, 4.), (x + lean, .02, 2.), (x + lean * 1.2, .03, .3)]
    box(m, "steel", (x - .05, -.15, 5.86), (x + .05, .15, 5.9), .004, tint="#7d766b"), fittings.loop(m, "iron", [(x + .05 * np.cos(a), 0, 5.8 + .07 * np.sin(a)) for a in np.linspace(0, 2 * np.pi, 9)[:-1]], .012, 5, tint="#857c70")
    fittings.rope(m, line, .032, 8, tint="#cfbd93" if i != 4 else "#b7a98c")
    lathe(m, "rope", [(.03, 0), (.055, .03), (.055, .12), (.03, .16)], x, 0, 5.6, 8, tint="#b7a47e")
    rod(m, "gloss", (x + lean * .3, 0, 3.94), (x + lean * .3, 0, 4.06), .036, 8, tint=(FIRE, WARN, FIRE, WARN, PALE)[i])
    if i in (1, 3):          # knots for the company's office staff
        for z in np.arange(.75, 5., .62):
            t = np.interp(z, [.3, 2., 4., 5.72], [lean * 1.2, lean, lean * .3, 0])
            lathe(m, "rope", [(.025, -.055), (.058, -.025), (.058, .025), (.025, .055)], x + t, .01, z, 7, limit=60, tint="#c4b18a")
    if i == 4:
        for k in range(5):
            a = k * 1.26
            tube(m, "rope", [(x + lean * 1.2, .03, .34), (x + lean * 1.2 + .05 * np.cos(a), .03 + .05 * np.sin(a), .26), (x + lean * 1.2 + .09 * np.cos(a), .03 + .09 * np.sin(a), .17)], .009, 3, tint="#b7a98c")
    else:
        rod(m, "gloss", (x + lean * 1.2, .03, .3), (x + lean * 1.19, .03, .38), .037, 8, tint="#3a3c37")


# eight: the pipes ---------------------------------------------------------------------------------------------

@model("cayo_mw_course_pipes_01", dirt=.6)
def pipes(m, n):
    """Three drains that the county never missed, sunk in sand. Elbows have polished their floors; the middle one has an echo and a wit."""
    trodden(m, 0, 0, 5.4, 5.9, [(x, s * 2.75, .5) for s in (-1, 1) for x in (-1.667, 0, 1.667)], .1)
    for k, x in enumerate((-1.667, 0, 1.667)):
        pipe(m, x, k)
    for x in (-.833, .833):          # sand rammed in between, and a sleeper that keeps each from rolling
        ys = np.linspace(-2.3, 2.3, 9)
        fill = np.array([[(x + dx * (1 - .1 * np.cos(y * 2)), y, z + .05 * np.sin(y * 2.3 + x)) for y in ys] for dx, z in ((.36, .03), (.19, .25), (0, .31), (-.19, .25), (-.36, .03))])
        fill[:, [0, -1], 2] = -.05
        m.grid("sand", fill, uv=fill[..., :2], tint=SAND)
        for s in (-1, 1):
            box(m, "bare", (x - .19, s * 2.38 - .09, -.1), (x + .19, s * 2.38 + .09, .11), .012, 1.5, tint=m.pick((OLD, TIMBER)))
    station(m, 8, "PIPES", ("IF STUCK, WAIT", "FOR SMALLER MAN"), 2.72, 2.95)


def pipe(m, x, k):
    """One length of concrete drain along y: a thicker socket at one end, a wall nine centimetres thick, damp sand on its floor."""
    r, wall, tint = .7, .09, ("#aeaa9e", "#a19c90", "#b7b2a4")[k]
    with m.at(x, 0, .55, tip=90 if k == 1 else -90):          # every second one lies the other way round
        lathe(m, "concrete", [(r - wall, -2.5), (r, -2.49), (r, 1.95), (r + .07, 2.05), (r + .07, 2.49), (r - wall, 2.5)], seg=28, limit=40, tint=tint)
        lathe(m, "concrete", [(r - wall, 2.5), (r - wall, 0), (r - wall, -2.5)], seg=28, limit=60, tint="#8e897d")
        lathe(m, "gloss", [(r + .0725, 2.34), (r + .0725, 2.492), (r - wall, 2.503)], seg=28, limit=40, tint=WARN), lathe(m, "gloss", [(r - wall, -2.503), (r + .0025, -2.492), (r + .0025, -2.34)], seg=28, limit=40, tint=WARN)
    ys = np.linspace(-2.49, 2.49, 7)
    bed = np.array([[(x + a * .46, y, -.06 + .07 * a * a + .02 * np.sin(y * 3 + k)) for y in ys] for a in (1, .5, 0, -.5, -1)])
    m.grid("sand", bed, uv=bed[..., :2], tint=DAMP)
    for words, font, ink, high, way, y, up in SPRAYED[k]:
        sprayed(m, x, r + .004, lay(words, font, fit=(1.7, high)), ink, way, y, np.radians(up))


SPRAYED = ((("8A", "stencil", "#3c4036", .22, -1, 1.1, 38), ("SHORTER THAN IT LOOKS", "marker", "#3f5a78", .13, -1, -.9, 24)), (("8B", "stencil", "#3c4036", .22, 1, 1.6, 78),),
           (("8C", "stencil", "#3c4036", .22, 1, 1.3, 38), ("HELLO? (HELLO?)", "marker", "#7a3a30", .15, 1, -.75, 30)))          # what stands on each pipe, and how high round it


def sprayed(m, x, r, letters, ink, way, y, up):
    """Words on the side of a pipe along y (way: 1 is its +x side), bent round it. up: the angle at which their middle stands."""
    def round_it(q):
        a = up + q[:, 1] / r
        out = np.stack([way * np.cos(a), 0 * a, np.sin(a)], -1)
        return out * r + np.stack([0 * a + x, y + way * q[:, 0], 0 * a + .55], -1), out
    flat(m, "gloss", [(ink, letters)], cuts=[[(-1.2, v), (1.2, v)] for v in np.arange(-.12, .13, .06)], over=round_it)
