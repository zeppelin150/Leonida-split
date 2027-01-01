"""The coastguard's cutter Centinela, 417: twenty years of salt, and repainted every spring by people who would rather be elsewhere. White plates, one broad
slanted stripe of orange red with a thin blue one behind it, the islands' own arms and no one else's. Her hull, paint and decks are here; her houses, bridge,
funnel and mast in yachts_cutter_top.py, the gun, the boats and the doors in yachts_cutter_things.py.
"""
import numpy as np

from parts import birds, cloth, furniture_light, household, hulls, hulls_more, marine, marine_more, trades, wear, yard_more
from shop import letters
from shop.solids import box, lathe

from . import yachts_cutter_things as own
from . import yachts_cutter_top as top
from . import yachts_form as form
from . import yachts_things as things

WHITE, RED, BLUE, DECK, INK = "#e9eae6", "#d8452a", "#1f4f8c", "#6f7a7c", "#22303c"


def cutter(m):
    h = form.launch(m, "cutter", 51.4, 9.5, .2, WHITE, "#7b2e25", "#20262b", trims=WHITE, age=.7, camber=.04, deck_tint=DECK, cols=76, wood="#cfd3d0")
    paint(m, h), weather(m, h)
    bow(m, h), flight(m, h), trodden(m, h), cargo(m, h), stern(m, h)
    top.houses(m), staging(m, h)
    rails(m, h)


def paint(m, h):
    """Stripes, lettering, her number, the arms on the stripe."""
    hulls_more.slash(m, h, 6.1, 3.5, RED, .5, .55), hulls_more.slash(m, h, 4.7, .8, BLUE, .5, .55)
    for left in (False, True):
        way = -1 if left else 1
        with h.sheet(m, left=left) as s:
            letters.flat(s, "paint", [(INK, letters.moved(letters.lay("COAST GUARD", "block", .95, space=.1), way * -6.3, 1.62))], -.007)
            letters.flat(s, "paint", [(INK, letters.moved(letters.lay("417", "block", 1.05, space=.08), way * 14.6, 2.35))], -.007)
            own.arms(s, way * (8.55), 2.15, .58, -.01)
    with h.sheet(m, stern=True) as s:
        letters.flat(s, "paint", [(INK, letters.moved(letters.lay("CENTINELA", "block", .5, space=.14), 0, 2.15)), (INK, letters.moved(letters.lay("ISLAS DEL SOL", "block", .26, space=.14), 0, 1.6))], -.007)
    hulls_more.draughts(m, h, INK), hulls_more.sterngear(m, h)


def weather(m, h):
    """Rust where water leaves her: under the scuppers, the hawse, the seams of her plates, and the grey patches where somebody has been at it with primer."""
    hulls_more.hawse(m, h, 21.3, rust=.95)
    for left in (False, True):
        way = -1 if left else 1
        with h.sheet(m, left=left) as s:
            for k in range(11):
                y = -23. + 4.1 * k + s.rnd(-.8, .8)
                wear.stain(s, s.pick(("rustrun", "rustwide", "drip", "rustrun")), way * y, 3.1 + .012 * max(0, y) ** 1.4, s.rnd(.2, .6), s.rnd(.9, 2.2), s.rnd(.35, .8))
            for a, b in ((-20., -14.), (-.5, 3.5), (12., 18.)):
                wear.patches(s, "chips", *sorted((way * a, way * b)), .75, 2.6, .3, big=.6)
            for y, z, w, t in ((-15.5, 1.1, 1.6, .7), (2.0, 2.0, 1.1, .9), (18.4, 1.7, .9, 1.2)):
                q = form.wound([(way * y - w / 2, z), (way * y + w / 2, z + .05), (way * y + w / 2 - .06, z + t), (way * y - w / 2 + .04, z + t - .04)])
                letters.flat(s, "paint", [("#c9cec9", [[q]])], -.0115)


def bow(m, h):
    """Anchor gear, a breakwater, bitts and leads, hatches, and the gun under its sheet, which has not been off since the last admiral came."""
    marine_more.winch(m, 0, 19.2, h.deck(19.2), 1.7, .3, 2, "#8d9896")
    for s in (-1, 1):
        marine_more.chain(m, [(s * .5, 19.5, h.deck(19.5) + .42), (s * .8, 20.6, h.deck(20.6) + .14), (s * 1.15, 21.2, h.deck(21.2, 1.1) + .03)], .085, "#6b5a4c")
        lathe(m, "steel", [(.3, -.05), (.3, .06), (.2, .08), (.17, .0)], s * 1.15, 21.3, h.deck(21.3, 1.1), 12, tint="#8d9896")
        marine_more.bitts(m, s * 1.95, 16.6, h.deck(16.6, 1.95), .5, .1, turn=90), marine_more.fairlead(m, s * (h.rail(17.6)[0] - .1), 17.6, h.rail(17.6)[1] + .05, .36, 90)
        with m.along((0, 15.2), (s * 2.35, 14.3), h.deck(14.6) - .05) if s > 0 else m.along((-2.35, 14.3), (0, 15.2), h.deck(14.6) - .05):
            box(m, "steel", (0, -.03, 0), (2.516, .03, .62), .01, tint=WHITE)
            for k in (.45, 1.25, 2.05):
                box(m, "steel", (k, .02, 0), (k + .03, .3, .4), .005, tint=WHITE)
    own.gun(m, 0, 12.3, h.deck(12.3), 3.)
    marine.hatch(m, 1.5, 17.6, h.deck(17.6, 1.5), .8, .8, .2, DECK, stuff="steel"), marine.hatch(m, -1.6, 10.6, h.deck(10.6, 1.6), .9, .9, .2, DECK, stuff="steel")
    marine_more.coil(m, -1.45, 17.7, h.deck(17.7, 1.45) + .01, .36, 5, 3, .03)
    own.mushroom(m, 2.5, 10.4, h.deck(10.4, 2.5)), own.mushroom(m, -2.9, 12.6, h.deck(12.6, 2.9))
    birds.pelican(m, h.rail(15.9)[0] - h.thick / 2, 15.9, h.rail(15.9)[1] + .03, 60), birds.pelican(m, -1.95, 16.35, h.deck(16.35, 1.95) + .5, 130)
    marine.pipe(m, [(0, 25.1, h.rail(25)[1]), (0, 25.1, h.rail(25)[1] + 2.)], .03, tint="white")


def staging(m, h):
    """A plank on two ropes below her number: whoever was painting went for lunch, in March."""
    half, top = h.rail(12.)
    x, z = h.out(12., 1.5) + .3, 1.35
    box(m, "bare", (x - .14, 11.0, z), (x + .14, 13.6, z + .05), .008, tint="#c9b48c", vary=.05)
    for y in (11.3, 13.3):
        box(m, "bare", (x - .3, y - .04, z - .06), (x + .25, y + .04, z), .006, tint="#c9b48c")
        for a in (-.12, .12):
            marine.line(m, (x + a, y, z), (half + .12, y, top + .07), .011)
        marine_more.coil(m, half - .55, y, h.deck(y, half - .5) + .01, .2, 3, 2, .013)
    with m.at(x, 12.1, z + .05):
        household.pail(m, 0, 0, full="white"), household.pail(m, .02, .9, full=RED)
    with h.sheet(m) as s:
        for k, (a, b, c) in enumerate(((11.3, 1.55, .9), (11.5, 2.0, 1.1), (12.3, 1.7, .6))):
            letters.flat(s, "gloss", [("#f6f6f2", [[form.wound([(a, b), (a + c, b + .02), (a + c - .1, b + .3), (a + .07, b + .26)])]])], -.009 - .001 * k)


def flight(m, h):
    """The flight deck: its ring, lines and letter, lamps that only glow, the ring bolts, nets folded out along both sides."""
    place = lambda x, y, z=.006: (x, y, h.deck(y, x) + z)
    t, mid = np.linspace(0, 2 * np.pi, 41), -17.3
    for far, near, tint in ((3.9, 3.66, "#e8e6dc"), (1.9, 1.78, "#d9a72a")):
        m.grid("paint", np.array([[place(r * np.cos(a), mid + r * np.sin(a)) for a in t] for r in (far, near)]), tint=tint)
    bar = lambda x0, y0, x1, y1, tint="#e8e6dc": m.quads("paint", [[place(x0, y0), place(x1, y0), place(x1, y1), place(x0, y1)]], tint=tint)
    for q in ((-.85, -1.15, -.5, 1.15), (.5, -1.15, .85, 1.15), (-.5, -.17, .5, .17)):
        bar(q[0], mid + q[1], q[2], mid + q[3])
    bar(-.06, -25.0, .06, mid - 3.9), bar(-.06, mid + 3.9, .06, -10.2)
    for s in (-1, 1):
        bar(s * 3.95 - .05, -24.6, s * 3.95 + .05, -10.2)
        for y in np.linspace(-24., -10.8, 9):
            x = s * 3.72
            lathe(m, "steel", [(.1, 0), (.08, .05), (.05, .05)], *place(x, y), 8, tint="#d9a72a"), lathe(m, "led", [(.05, .05), (.03, .08), (0, .09)], *place(x, y), 7, tint="#62d6a0")
        for y in np.arange(-24.3, -10.5, 2.3):
            own.net(m, h, s, y, 2.2)


def trodden(m, h):
    """What twenty years of landings have left on the flight deck: black arcs of rubber, oil under where the engine stands, rust in the low corners."""
    for x, y, w, d, much in ((-1.25, -17.2, .28, 1.9, .8), (1.2, -16.9, .26, 1.6, .75), (-1.0, -18.9, .24, 1.3, .6), (1.35, -19.2, .25, 1.5, .7), (.2, -14.6, .9, .22, .6)):
        wear.stain(m, "soot", x, y, w, d, much, h.deck(y, x) + .008, flat=True)
    for x, y, w in ((.2, -18.3, .9), (-2.6, -14.8, .7), (2.9, -20.6, .6), (-1.9, -11.9, .8)):
        wear.stain(m, "oil", x, y, w, w * .8, .7, h.deck(y, x) + .008, flat=True)
    for x, y in ((-3.5, -22.8), (3.6, -15.2), (-3.7, -13.1), (3.3, -24.0)):
        wear.stain(m, "rustwide", x, y, 1.1, .8, .5, h.deck(y, x) + .006, flat=True)


def cargo(m, h):
    """Bales on a pallet, a drum of hawser, shackles let into the deck."""
    with m.at(3.35, -11.7, h.deck(-11.7, 3.3) + .01, turn=8):                 # what last night's launch threw overboard, counted twice
        household.pallet(m, 0, 0, 0, 90)
        for k in range(9):
            trades.bale(m, (k % 3 - 1) * .33, .04 * (k // 6) + (-.24 if (k // 3) % 2 else .24), .14 + .42 * (k // 6), 90, .5, .32, .4, mark=f"{31 + k}" if k > 5 else None, tint="#5d6a52" if k % 4 else "#b99a67")
    yard_more.reel(m, -3.3, -11.3, h.deck(-11.3, 3.3), .55, .6, cable="white", tint="grey", plain=True)
    for s in (-1, 1):                                            # shackles to lash a helicopter to, or a goat
        for y in np.arange(-23.4, -11.5, 2.02):
            for x in (.75, 2.6) if abs(y + 17.3) > 1.4 else (2.6,):
                lathe(m, "steel", [(.11, .0), (.1, .025), (.05, .025), (.04, .008), (0, .008)], s * x, y, h.deck(y, x) + .008, 10, tint="charcoal")


def stern(m, h):
    """Bitts, fairleads, the ensign, a coil of rope, and two chairs."""
    for s in (-1, 1):
        marine_more.bitts(m, s * 3.3, -24.9, h.deck(-24.9, 3.3), .5, .1), marine_more.fairlead(m, s * 2.4, -25.35, h.rail(-25.3)[1] + .04, .4)
    for x, turn, tint in ((-1.5, 160, "royal"), (-.5, 205, "#b9532a")):      # the off watch fishes off the flight deck
        furniture_light.chair(m, x, -24.1, h.deck(-24.1, 1.) + .01, turn, tint, "deck")
    marine_more.rods(m, -1.0, -25.2, h.deck(-25.2, 1.), 2, .9, 2.2, 180), household.coolbox(m, -2.3, -24.2, h.deck(-24.2, 2.3), 20, "red")
    household.bottles(m, -1.0, -23.9, h.deck(-23.9, 1.) + .01, 3, .2, light=True)
    marine_more.coil(m, 2.4, -24.6, h.deck(-24.6, 2.4) + .01, .36, 5, 3, .028)
    cloth.flag(m, 0, -25.35, h.rail(-25.3)[1], "sun", 1.25, 3.)
    marine.light(m, .5, -25.4, h.rail(-25.3)[1] + .05)


def rails(m, h):
    """Stanchions and three wires from the flight deck forward, lifebuoys on them, fenders along the quay side."""
    way = hulls.loop(h, -.05, .1)
    stem = int(np.argmax(way[:, 1]))
    start = int(np.argmax(way[:, 1] > -9.9))
    marine.railing(m, way[start:2 * stem - start + 1], 1.02, 2, 1.6, .02, tint=WHITE, stuff="steel")
    things.moor(m, h, (-11.2, 9.6), "#d8cba6")
    hulls_more.fenders(m, h, (-19., -10.6, 3.), "tyre", 1.3, .33, plain=False)
    marine.ladder(m, (h.rail(0)[0] + .06, .9, .6), (h.rail(0)[0] + .06, .9, 3.5), .45, tint="white", stuff="steel", side=(0, 1, 0))
