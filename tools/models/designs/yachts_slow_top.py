"""The boat deck of Doña Paciencia: a yellow funnel, a mast with a sail that only steadies her, the dinghy, two bicycles and a garden. The wheelhouse that stands on it is in
yachts_slow_bridge.py."""
import numpy as np

from parts import fittings, gardens, household, marine, marine_more, resort, wheels
from shop import letters
from shop.outline import rounded
from shop.solids import box, lathe, rod, tube

from . import yachts_form as form
from . import yachts_slow_bridge as bridge
from .yachts_slow_plan import CREAM, FLY, GREEN, LOFT, OXIDE, WOOD, YELLOW

SAIL, MAST = "#a5472f", (0., -4.15)


def outline():
    q = form.nose(2.58, 2.5, -9.7, 5.75, 3.3, 4, 12, 2.7)
    k = len(q) // 2
    return np.concatenate([q[:k], q[k:-1], [(-2.58, -7.5), (-1.48, -7.5), (-1.48, -9.7)]])


def upper(m):
    form.deck(m, outline(), FLY, FLY - LOFT, CREAM, .14)
    marine.trim(m, "gloss", [(0, -.045), (.03, -.045), (.03, .035), (0, .035)], np.insert(outline(), 2, FLY - .055, 1), closed=True, sharp=30, tint=WOOD)
    rails(m), bridge.wheelhouse(m), funnel(m), rig(m), boat(m), garden(m)


def rails(m):
    """Canvas laced between the stanchions forward, as against spray, a plain rail aft."""
    q = form.nose(2.48, 2.41, -7.5, 5.6, 3.2, 7, 16, 2.7)
    y = q[:, 1]
    path = np.insert(q, 2, FLY, 1)
    fore = np.nonzero(y > -1.2)[0]
    marine.railing(m, path, .86, 0, 1.2, .018)
    net = np.stack([path[fore] + (0, 0, h) for h in (.1, .45, .8)]) * (.994, .999, 1)
    for k in range(len(fore) - 1):                                # a strip for every few hands of rail, sewn and sewn again
        m.both("canvas", net[:, k:k + 2], tint=CREAM if k not in (3, 4, 24) else "#d8c48f", under="#cfc19c", vary=.03)
    for h in (.1, .8):
        tube(m, "rope", path[fore] * (.994, .999, 1) + (0, 0, h), .011, 4)
    for part in (slice(0, fore[0] + 1), slice(fore[-1], len(q))):
        for h in (.3, .58):
            tube(m, "chrome", path[part] + (0, 0, h), .006, 4, tint="silver")
    marine.railing(m, [(-1.42, -7.5, FLY), (-1.42, -9.6, FLY), (2.48, -9.6, FLY), (2.48, -7.5, FLY)], .86, 2, 1.2, .018)
    with m.along((2.49, -3.1), (2.49, -2.2), FLY + .46):
        marine.lifebuoy(m, .45, 0, -.02, .33)
    with m.along((-2.49, -2.2), (-2.49, -3.1), FLY + .46):
        marine.lifebuoy(m, .45, 0, -.02, .33)


def funnel(m):
    """A tall yellow funnel that leans aft, a green band with her two stars, soot on its rim; the galley's pipe beside it."""
    with m.at(0, -2.55, FLY):
        ring = lambda z, grow=0.: (z, .42 + grow, .68 + grow, -.17 * z, 2.3, 0.)
        marine.pod(m, "gloss", [ring(0, .05), ring(.055, .05), ring(.06, .04), ring(.06, -.01)], 22, lids=False, tint=CREAM)
        marine.pod(m, "gloss", [ring(.06), ring(1.1)], 22, lids=False, tint=YELLOW)
        marine.pod(m, "gloss", [ring(1.1, -.005), ring(1.1, .008), ring(1.11, .008), ring(1.54, .008), ring(1.55, .008), ring(1.55, -.005)], 22, lids=False, tint=GREEN)
        marine.pod(m, "gloss", [ring(1.55), ring(1.9)], 22, lids=False, tint=YELLOW)
        marine.pod(m, "gloss", [ring(1.9, -.005), ring(1.9, .02), ring(1.91, .02), ring(2.25, .02), ring(2.26, -.05), ring(2.0, -.06)], 22, lids=False, tint="#2a2725")
        marine.slab(m, "gloss", rounded(.74, 1.2, .3, 3, 0, -.34), 2.04, .02, .005, under=False, tint="#1c1a19")
        for s in (-1, 1):
            rod(m, "rust", (s * .14, -.35, 2.0), (s * .14, -.42, 2.42), .07, 9)
            with m.along((s * .442, -.9), (s * .442, .4), 1.18) if s > 0 else m.along((s * .442, .4), (s * .442, -.9), 1.18):
                letters.flat(m, "gloss", [(YELLOW, letters.moved(letters.lay("P", "carved", .28), .69 if s > 0 else .61, .15))], -.012)
    tube(m, "zinc", [(.85, -1.72, FLY), (.85, -1.72, FLY + 2.25), (.85, -1.85, FLY + 2.4)], .05, 8, tint="silver")


def rig(m):
    """A pole mast half as high as she is long, three wires to either rail, a boom that also lifts the dinghy, and the red sail set to keep her from rolling."""
    x, y = MAST
    lathe(m, "gloss", [(.15, 0), (.15, .1), (.11, .14), (.1, 4.2), (.06, 8.73), (.09, 8.75), (.09, 8.81), (0, 8.89)], x, y, FLY, 12, tint=WOOD)
    form.light(m, x, y + .14, FLY + 5.2, "white"), form.beam(m, "gloss", (-.8, y, FLY + 6.2), (.8, y, FLY + 6.2), .06, .07, tint=WOOD, vary=0)
    a, b = np.array([x, y - .1, FLY + 1.45]), np.array([x, -9.3, FLY + 1.95])
    rod(m, "gloss", a, b, .05, 8, taper=.75, tint=WOOD)
    k, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9))
    foot, head = a + (b - a) * k[..., None] * .93 + (0, 0, .1), np.array([x, y - .14, FLY + 8.1])
    p = foot * (1 - v[..., None]) + head * v[..., None]
    p[..., 0] += .34 * np.sin(k * np.pi) ** .8 * np.sin(np.clip(v * 1.1, 0, 1) * np.pi) ** .7 * (1 - v * .3)
    for row in range(8):                                          # cloths sewn together, one of them newer
        m.both("canvas", p[row:row + 2], tint=SAIL if row != 3 else "#bf6a45", vary=.04)
    edge = np.concatenate([p[:, -1], p[-1:, 0]])
    tube(m, "rope", edge, .012, 4)
    for z in np.linspace(.1, .9, 8):
        q = p[int(z * 8), 0]
        fittings.loop(m, "gloss", [(x + .11 * np.cos(t), y + .11 * np.sin(t), q[2]) for t in np.linspace(0, 2 * np.pi, 9)], .01, 4, tint=WOOD)
    for s in (-1, 1):
        for f, high in ((.55, 6.2), (0., 8.63), (-.55, 6.2)):
            marine.line(m, (x if high > 7 else s * .78, y, FLY + high), (s * 2.46, y + f, FLY + .05), .008, stuff="steel", tint="silver")
        marine.line(m, (s * .78, y, FLY + 6.2), (x, y, FLY + 8.63), .008, stuff="steel", tint="silver")
    marine.line(m, (x, y, FLY + 8.63), (0, 3.3, FLY + 2.2), .007, stuff="steel", tint="silver")
    marine.line(m, (x, y, FLY + 8.68), b, .007, stuff="steel", tint="silver")
    marine.line(m, b - (0, .1, .05), (.9, -9.55, FLY + .85), .01), marine.pulley(m, *(b - (0, .15, 0)), .07)


def boat(m):
    """The dinghy in her chocks on the starboard side, the pair's bicycles lashed to the rail opposite."""
    for v in (-8.1, -6.5):
        box(m, "gloss", (.85, v - .05, FLY), (1.95, v + .05, FLY + .16), .01, hide="b", tint=WOOD)
    marine_more.dinghy(m, 1.4, -7.3, FLY + .1, 0, 2.9, 1.3, YELLOW, OXIDE, CREAM, name="SIN PRISA", ink="white", age=.35)
    marine.line(m, (1.95, -6.5, FLY + .1), (1.95, -6.7, FLY + .72), .009)
    with m.at(-2.2, -5.6, FLY, lean=-9):
        wheels.bicycle(m, 0, 0, 0, 90, tint="#2f7f9a", stand=False, lean=0, plain=True, basket="wicker")
    with m.at(-2.0, -5.3, FLY, lean=-11):
        wheels.bicycle(m, 0, 0, 0, 90, tint=OXIDE, stand=False, lean=0, plain=True)


def garden(m):
    """Boxes of herbs and tomatoes between the rail and the sail, a chair to look at them from, the watering can."""
    for k, y in enumerate((-4.9, -3.7, -2.5)):
        box(m, "bare", (1.95, y - .52, FLY + .02), (2.38, y + .52, FLY + .34), .01, hide="b", tint="#cdbb9b", vary=.08)
        box(m, "soil", (1.99, y - .48, FLY + .3), (2.34, y + .48, FLY + .31), 0, hide="blrfk")
        with m.at(2.16, y, FLY + .3):
            spots = [(m.rnd(-.08, .08), v, 0) for v in np.linspace(-.38, .38, 4 + 2 * (k == 1))]
            gardens.tuft(m, ("dock", "geranium", "weed")[k], spots, (.5, .34, .62)[k], 5)
    resort.wicker_chair(m, 1.1, -3.3, FLY, 205, "#cfae78", OXIDE, CREAM)
    household.pail(m, 1.6, -5.4, FLY), household.crate(m, .75, -4.85, FLY, 12)
    marine_more.raft(m, -1.95, -3.2, FLY + .02, .25, .95, turn=90)
