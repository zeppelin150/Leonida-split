"""The coastguard's cutter Centinela, 417: twenty years of salt, and repainted every spring by people who would rather be elsewhere. White plates, one broad
slanted stripe of orange red with a thin blue one behind it, the islands' own arms and no one else's.

Her lines and heights are those of the 210-foot Reliance class, from the drawings of the Historic American Engineering Record (HAER DC-71, sheets 7 to 9): 64.2 m
long and 10.4 wide, her main deck 2.66 over the sea and open to both sides under the flight deck, that one at 5.07, the next at 7.58, the bridge deck at 10.0, the
pilothouse's roof at 12.35 and the radars at 20. A place y is (96.65 - frame) x .3048 on those drawings.

Her hull, paint and decks are here; her houses, bridge, funnel and mast in yachts_cutter_top.py, the gun, the boats and the doors in yachts_cutter_things.py.
"""
import numpy as np

from parts import birds, cloth, furniture_light, household, hulls, hulls_more, marine, marine_more, steel, trades, wear, yard_more
from shop import letters
from shop.outline import fill
from shop.solids import box, lathe, rod
from shop.stuffs import add

from . import yachts_cutter_things as own
from . import yachts_cutter_top as top
from . import yachts_form as form
from . import yachts_things as things

add("cutterside", "shipside", 10.)                           # frames every 62 cm, as hers stand
add("nonskid", "antifoul", 3., dirt=.7)                      # paint with sand in it, rolled on

WHITE, RED, BLUE, DECK, INK, BUFF = "#e9eae6", "#d8452a", "#1f4f8c", "#6f7a7c", "#22303c", own.BUFF
MAIN, ONE = top.MAIN, top.ONE
AFT, STEP, BULWARK = -24.15, (11.0, 11.55), .7              # the flight deck's after edge; where the bulwark of the bow rises, and how high


def _port(a, b, low, high, lean_a=.5, lean_b=.5, r=.38):
    """An opening in her side from a to b at its foot, its ends leaning forward, with round corners."""
    return marine.soft_corners(np.array([(a, low), (b, low), (b + lean_b, high), (a + lean_a, high)]), r, 4)


MOORING = [_port(-29.5, -26.1, MAIN + .1, 3.72), _port(-24.9, -22.0, MAIN + .1, 3.72)]
PASSAGE = [_port(-19.5, -11.9, 3.72, 4.66), _port(-10.1, -2.6, 3.72, 4.66), _port(-1., 6.2, MAIN + .1, 4.84, 1.6, 1.9, .6)]
OPEN = [*MOORING, *PASSAGE, np.array([(-40., 4.), (AFT, 4.), (AFT, 9.), (-40., 9.)]), np.array([(AFT - .01, 4.), (-22., 4.), (-20.8, ONE - .24), (AFT - .01, ONE - .24)])]


class Cutter(form.Boat):
    """Her shape: a rail level with the flight deck, and before the bridge a bulwark on it."""

    @staticmethod
    def step(y):
        return hulls._ease((np.asarray(y, float) - STEP[0]) / (STEP[1] - STEP[0]))

    def _lines(self, s):
        keel, bilge, rail = super()._lines(s)
        return keel, bilge, rail + np.stack([0 * s, BULWARK * self.step(self.ends[0] + self.long * s)], -1)

    def deck(self, y, x=0.):
        return MAIN if y < AFT else self.rail(y)[1] - .04 - BULWARK * float(self.step(y))


def cutter(m):
    h = Cutter("cutter", 64.2, 10.4, 0., tones=dict(paint=WHITE, bottom="#7b2e25", stripe="#20262b", sheer=None, trims=WHITE), age=.6, skin="cutterside",
               free=5.11, up=1.03, aft=0., low=.5, draught=3.2, rocker=2.4, run=.36, lift=.3, rake=3.1, spoon=1.7, tip=-.3, mid=.55, fine=2.4, blunt=.7, stern=.8, stern_low=.7, tuck=.75,
               wall=(.04, .75), thick=.1, camber=.04, flare=.95, belly=-.06, nose=.09, corner=.5, cols=92, boot=(.06, .8, 0), band=0, gone=OPEN, lined=(MAIN, 9.))
    hulls._skin(m, h)
    edges(m, h), decks(m, h), passages(m, h), _bulwark(m, h)
    paint(m, h), weather(m, h)
    bow(m, h), flight(m, h), trodden(m, h), cargo(m, h), stern(m, h)
    top.houses(m, h), staging(m, h)
    rails(m, h)


def _side(h, y0, y1, z, out=0., n=40):
    """A line along her starboard side at a height, out from the plates."""
    y = np.linspace(y0, y1, n)
    return h.press(y, np.full(n, float(z)), np.full(n, out))[0]


def edges(m, h):
    """What stiffens the edges of her plates: round every opening, along the flight deck, on the bulwarks, and the long strake at the main deck."""
    for left in (False, True):
        way = -1 if left else 1
        with h.sheet(m, left=left) as s:
            for outline in (*MOORING, *PASSAGE):
                path = np.insert(outline * (way, 1), 1, 0., 1)[::way]
                marine.trim(s, "steel", [(-.03, -.1), (.035, -.1), (.035, .03), (-.03, .03)], path, closed=True, up=(0, -1, 0), sharp=60, tint=WHITE)
        flip = np.array([way, 1, 1])
        y = np.r_[np.linspace(AFT, STEP[0], 24), np.linspace(*STEP, 5)[1:], np.linspace(STEP[1], h.ends[1] - .25, 44)[1:]]
        top_ = np.array([(h.rail(v)[0] - .05, v, h.rail(v)[1]) for v in y])
        for path in (top_, _side(h, h.ends[0] + .45, AFT, 4., -.05)):
            marine.trim(m, "steel", [(-.05, 0), (.05, 0), (.05, .05), (-.05, .05)], (path * flip)[::way], tint=WHITE)
        y, z = np.array([-22.05, -20.85, -20.85 - 1e-3, AFT]), np.array([4., ONE - .25, ONE - .245, ONE - .24])       # where the side ends over the stern
        marine.trim(m, "steel", [(-.05, -.02), (.05, -.02), (.05, .03), (-.05, .03)], (h.press(y, z, np.full(4, -.05))[0] * flip)[::way], tint=WHITE)
        marine.trim(m, "steel", [(-.02, -.1), (.07, -.08), (.11, -.02), (.11, .02), (.07, .08), (-.02, .1)], (_side(h, -28.3, 13.4, 2.58, n=60) * flip)[::way], tint=WHITE)
    k = np.linspace(-1, 1, 13)
    x = float(h.out(h.ends[0] + .6, 4.)) - .45
    arc = h.press(k * x, np.full(13, 4.), np.full(13, -.05), stern=True)[0]
    marine.trim(m, "steel", [(-.05, 0), (.05, 0), (.05, .05), (-.05, .05)], arc, tint=WHITE)


def _bulwark(m, h):
    """The inside of the plates that stand up round her fore deck, with a bracket every metre and a half."""
    y = np.r_[np.linspace(*STEP, 4), np.linspace(STEP[1], h.ends[1] - .28, 34)[1:]]
    low, high = np.array([h.deck(v) for v in y]), np.array([h.rail(v)[1] for v in y])
    net = np.stack([np.stack([np.maximum(h.out(y, z) - .09, .01), y, z], -1) for z in (low - .02, (low + high) / 2, high + .01)])
    for port in (False, True):
        with m.at(mirror=port):
            m.grid("cutterside", net[:, ::-1], uv=net[:, ::-1, 1:], tint=WHITE)
            for v in np.arange(STEP[1] + .6, h.ends[1] - 3., 1.5):
                z, top_ = h.deck(v), h.rail(v)[1]
                a, b, c = (float(h.out(v, z + .02)) - .07, v, z), (float(h.out(v, z + .02)) - .5, v, z), (float(h.out(v, top_ - .03)) - .07, v, top_ - .03)
                m.both("steel", np.array([[a, b], [c, np.array(c) - (.08, 0, 0)]]), tint=WHITE)


def _floor(m, h, stuff, y0, y1, z, tint, n=40, up=True):
    """A deck from side to side between two places, seen from above or from below."""
    y = np.linspace(y0, y1, n)
    high = np.array([z(v) for v in y]) if callable(z) else np.full(n, float(z))
    half = np.maximum(h.out(y, np.minimum(high, [h.rail(v)[1] - .05 for v in y])) - .05, .01)
    p = np.stack(np.broadcast_arrays(half[:, None] * np.linspace(-1, 1, 7), y[:, None], high[:, None]), -1)
    m.grid(stuff, p if up else p[:, ::-1], uv=p[..., (1, 0)] if up else p[:, ::-1][..., (1, 0)], tint=tint)


def decks(m, h):
    """The flight deck with the fore deck, its edge over the stern, and the main deck under it."""
    _floor(m, h, "nonskid", AFT, h.ends[1] - .3, h.deck, DECK, 70)
    _floor(m, h, "steel", AFT, 8.9, ONE - .22, WHITE, 24, up=False)
    half = float(h.out(AFT, ONE - .1))
    box(m, "steel", (-half + .02, AFT - .05, ONE - .24), (half - .02, AFT + .02, ONE + .03), .01, tint=WHITE)
    for y in np.arange(-22.5, 8., 2.4):                                                  # the beams that carry it, over the passages
        for s in (-1, 1):
            a, b = float(h.out(y, 4.7)) - .12, 3.36
            box(m, "steel", (min(s * a, s * b), y - .05, ONE - .42), (max(s * a, s * b), y + .05, ONE - .21), .008, hide="t", tint=WHITE)
    _floor(m, h, "nonskid", -20., 8.9, MAIN, DECK, 36)
    side = _side(h, h.ends[0] + .75, -20., MAIN, -.02, 18)[:, :2]                          # aft the same deck follows the round of her transom
    k = np.linspace(1, -1, 15) * (float(h.out(h.ends[0] + .75, MAIN)) - .3)
    arc = h.press(k, np.full(15, MAIN), np.full(15, -.02), stern=True)[0][:, :2]
    q, t = fill(np.concatenate([side, side[::-1] * (-1, 1), arc[::-1]]))
    m.put("nonskid", np.insert(q, 2, MAIN, 1), t, np.tile((0., 0, 1), (len(q), 1)), q[:, ::-1], tint=DECK)


def passages(m, h):
    """The house on the main deck between two open passages, its doors and windows, a rail where the side is open to the deck, lamps, pipes."""
    half, y0, y1 = 3.34, -19.5, 8.9
    marine.house(m, [(-half, y0), (half, y0), (half, y1), (-half, y1)], MAIN - .02, ONE - MAIN - .18, 0, {0: [], 1: [], 2: [], 3: []}, WHITE, "cutterside", edge=.03)
    for s in (-1, 1):
        far = float(h.out(y1, 3.5))
        m.quads("steel", [[(s * half, y1 - .05, MAIN), (s * far, y1 - .05, MAIN), (s * (far + .1), y1 - .05, ONE - .2), (s * half, y1 - .05, ONE - .2)][::s]], tint=WHITE)
        with _wall(m, s, half, y0, y1) as at:
            for y in (-17.6, -13., -4.5, -2.3, 1.8, 5.1):
                top.pane(m, at(y), 1.18)
            for y in (-14.9, -9.2, .05, 6.4):
                own.door(m, at(y), .1, GREEN if y == 6.4 else WHITE)
            for y in (-16.2, -7., 3.4):
                own.hosebox(m, at(y), .5)
            marine.pipe(m, [(.2, -.07, 2.02), (y1 - y0 - .2, -.07, 2.02)], .04, "steel", tint=WHITE), marine.pipe(m, [(.2, -.06, 1.9), (y1 - y0 - .2, -.06, 1.9)], .022, "steel", tint=RED)
            for y in (-18.3, -11., -6., 3.):
                top.lamp(m, at(y), 2.05)
        y = np.linspace(-.6, 6.6, 8)
        path = np.stack([s * (h.out(y, MAIN + .6) - .22), y, np.full(8, MAIN)], -1)
        marine.railing(m, path[::s], 1.02, 2, 1.2, .02, tint=WHITE, stuff="steel")
    with m.along((-half, y0), (half, y0), MAIN):
        own.door(m, 1.3, .1), own.door(m, 5.4, .1), top.pane(m, 3.3, 1.18), marine.lifebuoy(m, 2.3, 1.1, 0, .36), top.lamp(m, 3.3, 2.05)


GREEN = "#c9d3cb"


class _wall:
    """A wall of a house that is the same on both sides, in its own frame; gives back where a place y of the ship lies along it."""

    def __init__(self, m, s, half, y0, y1, z=MAIN):
        self.s, self.y0, self.y1 = s, y0, y1
        self.frame = m.along((half, y0), (half, y1), z) if s > 0 else m.along((-half, y1), (-half, y0), z)

    def __enter__(self):
        self.frame.__enter__()
        return lambda y: y - self.y0 if self.s > 0 else self.y1 - y

    def __exit__(self, *how):
        return self.frame.__exit__(*how)


def paint(m, h):
    """Stripes, lettering, her number, the arms on the stripe."""
    hulls_more.slash(m, h, 19.4, 2.1, RED, .52, .1), hulls_more.slash(m, h, 18.75, .42, BLUE, .52, .1)
    for left in (False, True):
        way = -1 if left else 1
        with h.sheet(m, left=left) as s:
            letters.flat(s, "paint", [(INK, letters.moved(letters.lay("COAST GUARD", "block", 1., space=.16), way * 13.6, 3.5))], -.007)
            letters.flat(s, "paint", [(INK, letters.moved(letters.lay("417", "block", .8, space=.08), way * 25.2, 3.9))], -.007)
            letters.flat(s, "paint", [(INK, letters.moved(letters.lay("417", "block", .55, space=.08), way * -27.2, 1.5))], -.007)
            own.arms(s, way * 22.15, 4.15, .46, -.01)
    with h.sheet(m, stern=True) as s:
        letters.flat(s, "paint", [(INK, letters.moved(letters.lay("CENTINELA", "block", .5, space=.14), 0, 2.15)), (INK, letters.moved(letters.lay("ISLAS DEL SOL", "block", .26, space=.14), 0, 1.6))], -.007)
    hulls_more.draughts(m, h, INK), hulls_more.sterngear(m, h)


def weather(m, h):
    """Rust where water leaves her: under the scuppers, the hawse, the seams of her plates, and the grey patches where somebody has been at it with primer."""
    hulls_more.hawse(m, h, 27.1, 4.3, .8, rust=.8)
    for left in (False, True):
        way = -1 if left else 1
        with h.sheet(m, left=left) as s:
            for y in (-30., -25.6, -20.4, -10.9, -1.6, 9.3, 12., 15.9, 18.1, 24.):                     # from the scuppers of the main deck, and from the deck's edge forward
                foot = 2.45 if y < 9 else 4.9
                wear.stain(s, s.pick(("rustrun", "rustrun", "drip")), way * y, foot, s.rnd(.07, .16), s.rnd(.6, 1.5), s.rnd(.4, .8))
            for y in np.arange(-29., 29., 3.1):
                wear.stain(s, s.pick(("moss", "mud")), way * y, .88, 3.2, .22, .35, flat=False)
            for y in (-21., -6.3, 8.):
                wear.stain(s, "drip", way * y, 3.7, .3, .7, .35)
            for y, z, w, t in ((-15.5, 1.1, 1.3, .6), (3.0, 1.3, .9, .7), (16.4, 1.7, .8, 1.)):
                q = form.wound([(way * y - w / 2, z), (way * y + w / 2, z + .05), (way * y + w / 2 - .06, z + t), (way * y - w / 2 + .04, z + t - .04)])
                letters.flat(s, "paint", [("#cfd3ce", [[q]])], -.0115)


def bow(m, h):
    """Anchor gear, bitts and leads, hatches, the jack staff, and the gun under its sheet, which has not been off since the last admiral came."""
    for s in (-1, 1):
        y, z = 22.6, h.deck(22.6)
        lathe(m, "steel", [(.42, 0), (.42, .08), (.2, .12), (.17, .5), (.3, .55), (.3, .66), (.12, .7), (0, .7)], s * 1.35, y, z, 16, tint=BUFF)
        marine_more.chain(m, [(s * 1.35, y + .35, z + .2), (s * 1.28, 24.6, h.deck(24.6) + .1), (s * 1.2, 25.9, h.deck(25.9) + .03)], .085, "#6b5a4c")
        lathe(m, "steel", [(.3, -.05), (.3, .06), (.2, .08), (.17, .0)], s * 1.2, 26., h.deck(26.), 12, tint="#8d9896")
        box(m, "steel", (s * 1.28 - .22, 24.2, h.deck(24.2)), (s * 1.28 + .22, 24.9, h.deck(24.6) + .22), .02, tint=BUFF)
        for v in (17.6, 20.2):
            marine_more.bitts(m, s * (h.rail(v)[0] - .75), v, h.deck(v), .55, .11, BUFF, 90)
        for v in (13.2, 18.4, 24.4):
            marine_more.fairlead(m, s * (h.rail(v)[0] - .05), v, h.rail(v)[1] + .03, .4, 90)
        own.mushroom(m, s * 2.1, 25.1, h.deck(25.1)), own.mushroom(m, s * 2.5, 21.2, h.deck(21.2))
        box(m, "steel", (s * 1.9 - .4, 16.5, h.deck(17.)), (s * 1.9 + .4, 17.1, h.deck(17.) + .95), .03, hide="b", tint=WHITE)
    with m.at(0, 19.6, h.deck(19.6), size=.78):
        own.gun(m, 0, 0, 0, 3.)
    marine.hatch(m, 0, 27.6, h.deck(27.6), .8, .8, .2, DECK, stuff="steel"), marine_more.bitts(m, 0, 29.3, h.deck(29.3), .5, .1, turn=90)
    marine_more.coil(m, -2.2, 23.6, h.deck(23.6) + .01, .36, 5, 3, .03)
    birds.pelican(m, h.rail(21.9)[0] - h.thick / 2, 21.9, h.rail(21.9)[1] + .05, 60), birds.pelican(m, -h.rail(17.6)[0] + .75, 17.35, h.deck(17.6) + .55, 130)
    y, z = h.ends[1] - .45, h.rail(31.)[1]
    marine.pipe(m, [(0, y, z - .3), (0, y - .15, z + 3.4)], .035, tint="white"), form.light(m, 0, y - .13, z + 3.4)
    for s in (-1, 1):
        rod(m, "steel", (s * .55, y - 1.1, z), (0, y - .1, z + 2.), .018, 6, tint=WHITE)


def staging(m, h):
    """A plank on two ropes below her number: whoever was painting went for lunch, in March."""
    a, b = 23.9, 26.5
    x, z = float(h.out(b, 3.)) + .35, 2.9
    with m.along((x + (h.out(a, 3.) - h.out(b, 3.)), a), (x, b), z):
        box(m, "bare", (0, -.14, 0), (2.7, .14, .05), .008, tint="#c9b48c", vary=.05)
        for v in (.3, 2.4):
            box(m, "bare", (v - .04, -.25, -.06), (v + .04, .3, 0), .006, tint="#c9b48c")
        household.pail(m, 1.1, 0, .05, full="white"), household.pail(m, 2., .02, .05, full=RED)
    for v in (a + .3, b - .3):
        k = (v - a) / (b - a)
        foot = (x + (h.out(a, 3.) - h.out(b, 3.)) * (1 - k), v, z)
        for d in (-.12, .12):
            marine.line(m, (foot[0] + d, v, z), (h.rail(v)[0] + .1, v, h.rail(v)[1] + .07), .011)
        marine_more.coil(m, h.rail(v)[0] - .6, v, h.deck(v) + .01, .2, 3, 2, .013)


MID = -15.6                                                  # where a helicopter sets down


def _place(h, x, y, z=.006):
    return x, y, h.deck(max(y, AFT + .01)) + z


def flight(m, h):
    """The paint on the flight deck: its ring, lines and letter."""
    t = np.linspace(0, 2 * np.pi, 49)
    for far, near, tint in ((3.68, 3.44, "#e8e6dc"), (1.9, 1.78, "#d9a72a")):
        m.grid("paint", np.array([[_place(h, r * np.cos(a), MID + r * np.sin(a)) for a in t] for r in (far, near)]), tint=tint)
    bars = [(-.85, MID - 1.15, -.5, MID + 1.15), (.5, MID - 1.15, .85, MID + 1.15), (-.5, MID - .17, .5, MID + .17), (-.06, -23.6, .06, MID - 3.68), (-.06, MID + 3.68, .06, -8.2),
            (-4.15, -20.95, 4.15, -20.8), (-4.15, -8.35, 4.15, -8.2), (-4.16, -20.8, -4.04, -8.35), (4.04, -20.8, 4.16, -8.35)]
    for x0, y0, x1, y1 in bars:
        m.quads("paint", [[_place(h, x0, y0), _place(h, x1, y0), _place(h, x1, y1), _place(h, x0, y1)]], tint="#e8e6dc")
    landing_gear(m, h)


def landing_gear(m, h):
    """Lamps along the deck that only glow, nets folded out on both sides, and shackles to lash a helicopter to, or a goat."""
    for s in (-1, 1):
        for y in np.linspace(-20.8, -8.3, 8):
            lathe(m, "steel", [(.1, 0), (.08, .05), (.05, .05)], *_place(h, s * 3.9, y), 8, tint="#d9a72a"), lathe(m, "led", [(.05, .05), (.03, .08), (0, .09)], *_place(h, s * 3.9, y), 7, tint="#62d6a0")
        for y in np.arange(-23.2, -6.5, 2.35):
            own.net(m, h, s, y, 2.25)
        for y in np.arange(-22.4, -9., 2.02):
            for x in (.75, 2.6)[int(abs(y - MID) <= 1.4):]:
                lathe(m, "steel", [(.11, .0), (.1, .025), (.05, .025), (.04, .008), (0, .008)], *_place(h, s * x, y, .008), 10, tint="charcoal")


def trodden(m, h):
    """What twenty years of landings have left on the flight deck: black arcs of rubber, oil under where the engine stands, rust in the low corners."""
    z = ONE + .006
    for x, y, w, d, much in ((-1.25, -15.5, .28, 1.9, .8), (1.2, -15.2, .26, 1.6, .75), (-1.0, -17.2, .24, 1.3, .6), (1.35, -17.5, .25, 1.5, .7), (.2, -12.9, .9, .22, .6)):
        wear.stain(m, "soot", x, y, w, d, much, z, flat=True)
    for x, y, w in ((.2, -16.6, .9), (-2.6, -13.1, .7), (2.9, -18.9, .6), (-1.9, -9.8, .8)):
        wear.stain(m, "oil", x, y, w, w * .8, .7, z, flat=True)
    for x, y in ((-3.7, -21.8), (3.8, -13.5), (-3.9, -11.4), (3.5, -23.)):
        wear.stain(m, "rustwide", x, y, 1., .7, .5, z, flat=True)


def cargo(m, h):
    """Bales on a pallet, a drum of hawser, the rafts in their racks."""
    with m.at(3.1, -6.9, ONE + .05, turn=8):                       # what last night's launch threw overboard, counted twice
        household.pallet(m, 0, 0, 0, 90)
        for k in range(9):
            trades.bale(m, (k % 3 - 1) * .33, .04 * (k // 6) + (-.24 if (k // 3) % 2 else .24), .14 + .42 * (k // 6), 90, .5, .32, .4, mark=f"{31 + k}" if k > 5 else None, tint="#5d6a52" if k % 4 else "#b99a67")
    yard_more.reel(m, -3.2, -6.7, ONE + .05, .55, .6, cable="white", tint="grey", plain=True)
    for s in (-1, 1):
        for z in (.05, .72):
            marine_more.raft(m, s * 4.3, -4.2, ONE + z, .3, 1.45, turn=90)


def stern(m, h):
    """The mooring deck under the open sky: bitts, a capstan, the tow line on its drum, the ladder up, the ensign, and two chairs."""
    for s in (-1, 1):
        marine_more.bitts(m, s * 3.35, -28., MAIN, .55, .11, BUFF, 90), marine_more.bitts(m, s * 3.5, -23.4, MAIN, .55, .11, BUFF, 90)
    lathe(m, "steel", [(.5, 0), (.5, .1), (.32, .14), (.26, .6), (.4, .78), (.4, .86), (.16, .9), (0, .9)], 0, -28.9, MAIN, 18, tint=BUFF)
    marine_more.winch(m, 1.5, -21.3, MAIN, 1.5, .42, 1, "#8d9896")
    with m.at(-2.6, -25.9, MAIN):
        steel.stair(m, ONE - MAIN, 1.75, .7, tint="#8d9896", rail=WHITE)
    for x, turn, tint in ((-1.5, 160, "royal"), (-.5, 205, "#b9532a")):      # the off watch fishes off the stern
        furniture_light.chair(m, x, -30.6, MAIN + .01, turn, tint, "deck")
    marine_more.rods(m, -1.0, -31.6, MAIN, 2, .9, 2.4, 180), household.coolbox(m, -2.3, -30.6, MAIN, 20, "red")
    household.bottles(m, -1.0, -30.3, MAIN + .01, 3, .2, light=True)
    marine_more.coil(m, 2.4, -30.2, MAIN + .01, .36, 5, 3, .028)
    y = h.ends[0] - .45
    with m.at(0, y, 3.95, tip=22):
        cloth.flag(m, 0, 0, 0, "sun", 1.5, 3.1)
    marine.light(m, .5, y + .3, 4.03)


def rails(m, h):
    """Stanchions and three wires where there is neither net nor bulwark, a rail at the flight deck's after edge, lines, fenders along the quay side."""
    for s in (-1, 1):
        path = [(s * (h.rail(y)[0] - .12), y, h.deck(y)) for y in np.linspace(-3.2, 7.6, 7)]
        marine.railing(m, path[::s], 1.02, 2, 1.6, .02, tint=WHITE, stuff="steel")
    half = float(h.out(AFT + .1, ONE)) - .15
    for a, b in ((half, -2.15), (-3.05, -half)):
        marine.railing(m, [(a, AFT + .12, ONE), (b, AFT + .12, ONE)], 1.02, 2, 1.2, .02, tint=WHITE, stuff="steel")
    hulls_more.fenders(m, h, (-20.3, -10.6, 9.6), "sausage", 1.3, .27, long=1.5, tint="#1d1e20", band="#1d1e20")
