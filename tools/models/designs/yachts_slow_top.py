"""The upper half of Doña Paciencia: a wheelhouse of varnished wood whose windows lean forward, a yellow funnel, a mast with a sail that only steadies
her, and behind them the boat deck, which has become a garden."""
import numpy as np

from parts import fittings, furniture_light, gardens, household, marine, marine_more, resort, rooftop, wheels
from shop import letters
from shop.outline import rounded
from shop.solids import box, lathe, rod, tube

from . import yachts_form as form

FLY = 4.55
GREEN, CREAM, OXIDE, WOOD, YELLOW = "#1f4b3f", "#eadfc2", "#7a2f26", form.WOOD, "#e0a92e"
SAIL, MAST = "#a5472f", (0., -4.15)
CABIN = np.array([(-1.6, -1.5), (1.6, -1.5), (1.6, 2.2), (.95, 3.1), (-.95, 3.1), (-1.6, 2.2)])


def outline():
    q = form.nose(2.58, 2.42, -9.7, 5.5, 2.4, 4, 9, 2.7)
    k = len(q) // 2
    return np.concatenate([q[:k], q[k:-1], [(-2.58, -7.5), (-1.48, -7.5), (-1.48, -9.7)]])


def upper(m):
    form.deck(m, outline(), FLY, .17, CREAM, .14)
    marine.trim(m, "gloss", [(0, -.05), (.03, -.05), (.03, .03), (0, .03)], np.insert(outline(), 2, FLY - .06, 1), closed=True, sharp=30, tint=WOOD)
    rails(m), wheelhouse(m), funnel(m), rig(m), boat(m), garden(m)


def rails(m):
    """Canvas laced between the stanchions forward, as against spray, a plain rail aft."""
    q = form.nose(2.48, 2.32, -7.5, 5.35, 2.3, 7, 16, 2.7)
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


def wheelhouse(m):
    """Varnished all over, glass one sees through, a wheel and a chart table in it; on its roof sun panels, a searchlight and a horn."""
    row = (.86, 1.66)
    walls = {0: [(.5, 1.66, .38, .62, 1), (.5, 1.66, .7, .92, 1)], 1: [(*row, .05, .95, 3)], 2: [(*row, .08, .92, 1)], 3: [(*row, .04, .96, 3)], 4: [(*row, .08, .92, 1)], 5: [(*row, .05, .95, 3)]}
    head = marine.house(m, CABIN, FLY, 1.9, {2: -.14, 3: -.2, 4: -.14}, walls, WOOD, "gloss", "glass", CREAM, .06, .03, .06)
    for a, b in ((1, 2), (2, 3), (3, 4), (4, 5), (5, 0), (0, 1)):
        p, q = (np.array([*(CABIN[k] + (head[k] - CABIN[k]) * .4), FLY + .76]) for k in (a, b))
        p = p + (1.1, 0, 0) if (a, b) == (0, 1) else p           # not across the door
        form.beam(m, "gloss", p, q, .05, .07, tint=CREAM, vary=0)
    with m.along((-1.6, -1.5), (1.6, -1.5), FLY):
        box(m, "gloss", (.2, -.05, .04), (1.04, .0, 1.8), .01, hide="f", tint="#8f5a30")
        form.window(m, .36, .95, .88, 1.65, "dark", (.2, .8), .6, CREAM, -.055, .05)
        lathe(m, "brass", [(.0, 0), (.03, .01), (.03, .05), (0, .07)], .94, -.1, .9, 8)
    marine.roof(m, head, FLY + 1.9, .28, .22, .09, .07, CREAM, WOOD, "gloss", .7)
    marine.helm(m, .0, 2.35, FLY, 1.2, WOOD, 2)
    box(m, "gloss", (-1.5, -.6, FLY), (-.9, 1.4, FLY + .8), .02, hide="b", tint=WOOD), box(m, "canvas", (-1.45, -.3, FLY + .8), (-.95, .9, FLY + .812), 0, tint="#e7dcb8")
    furniture_light.stool(m, .1, 1.5, FLY, .7, tint=GREEN, back=True)
    top = FLY + 2.02
    for x in (-.72, .72):
        with m.at(x, .2, top + .03, turn=90 if x < 0 else -90):
            rooftop.solar(m, 1, 1, tilt=8)
    lathe(m, "brass", [(.05, 0), (.03, .03), (.03, .14)], 0, 2.5, top, 8)
    with m.at(0, 2.4, top + .24, tip=-86):
        lathe(m, "brass", [(0, 0), (.09, .03), (.13, .22), (.11, .22), (0, .17)], seg=12, limit=50)
    marine.radar(m, 0, 1.55, top + .02, .9, 50), marine.whip(m, -1.3, -1.0, top - .03, 2.2, -5)
    for s, kind in ((1, "green"), (-1, "red")):
        with m.along((s * 1.72, 1.2), (s * 1.72, 2.)) if s > 0 else m.along((s * 1.72, 2.), (s * 1.72, 1.2)):
            box(m, "gloss", (.1, -.05, 1.62 + FLY), (.7, .0, 1.86 + FLY), .006, tint="#2c5a46" if s > 0 else "#9c3026")
        form.light(m, s * 1.79, 1.6, FLY + 1.66, kind)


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
    lathe(m, "gloss", [(.15, 0), (.15, .1), (.11, .14), (.1, 4.2), (.06, 8.5), (.09, 8.52), (.09, 8.58), (0, 8.66)], x, y, FLY, 12, tint=WOOD)
    form.light(m, x, y + .14, FLY + 5.2, "white"), form.beam(m, "gloss", (-.8, y, FLY + 6.2), (.8, y, FLY + 6.2), .06, .07, tint=WOOD, vary=0)
    a, b = np.array([x, y - .1, FLY + 1.45]), np.array([x, -9.3, FLY + 1.95])
    rod(m, "gloss", a, b, .05, 8, taper=.75, tint=WOOD)
    k, v = np.meshgrid(np.linspace(0, 1, 9), np.linspace(0, 1, 9))
    foot, head = a + (b - a) * k[..., None] * .93 + (0, 0, .1), np.array([x, y - .14, FLY + 7.9])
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
        for f, high in ((.55, 6.2), (0., 8.4), (-.55, 6.2)):
            marine.line(m, (x if high > 7 else s * .78, y, FLY + high), (s * 2.46, y + f, FLY + .05), .008, stuff="steel", tint="silver")
        marine.line(m, (s * .78, y, FLY + 6.2), (x, y, FLY + 8.4), .008, stuff="steel", tint="silver")
    marine.line(m, (x, y, FLY + 8.4), (0, 3.3, FLY + 2.05), .007, stuff="steel", tint="silver")
    marine.line(m, (x, y, FLY + 8.45), b, .007, stuff="steel", tint="silver")
    marine.line(m, b - (0, .1, .05), (.9, -9.55, FLY + .85), .01), marine.pulley(m, *(b - (0, .15, 0)), .07)
    marine.mast(m, 0, -.9, FLY + 1.98, 1.2, .025, .6, lamp=False)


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
    household.pail(m, 1.6, -5.4, FLY), household.crate(m, -.95, -5.3, FLY, 12)
    marine_more.raft(m, -1.95, -3.2, FLY + .02, .25, .95, turn=90)
