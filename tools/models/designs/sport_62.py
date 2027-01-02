"""Dolce Debito: a 62 ft Italian flybridge yacht for the player to own, drive and look after. Her hull, stern, decks and rails are here; her numbers in sport_62_plan.py, the saloon in
sport_62_house.py, cabin and engine room in sport_62_below.py and sport_62_engines.py, the flybridge in sport_62_fly.py, furniture in sport_62_things.py."""
import numpy as np

from parts import cloth, hulls, marine, marine_more, openings
from shop import letters
from shop.order import model
from shop.solids import box, lathe, plate, rod

from . import sport_62_below as below
from . import sport_62_engines as engines
from . import sport_62_fly as fly
from . import sport_62_house as house
from . import sport_62_things as things
from . import yachts_form as form
from . import yachts_things as gear
from .sport_62_plan import BAND, BILGE, BLACK, BOW, DECK, GATE, HATCH, NAVY, PAINT, ROOM, SAND, STEP, TAIL

CURVE = [(-8.4, .58), (-8.4, .95), (-8.33, 1.3), (-8.1, 1.7), (-7.75, 2.06), (-7.3, 2.4), (-6.95, 2.52)]          # the after edge of her sides, from the platform up
CUT = [(y + .36 * (1 - np.clip((z - .95) / 1.57, 0, 1) ** 2.5), z) for y, z in CURVE]          # there her skin ends and the bevel of her quarters begins
GONE = [[(-9., .58), CUT[0], (CUT[0][0], 3.), (-9., 3.)], *[[a, b, (b[0], 3.), (a[0], 3.)] for a, b in zip(CUT[1:], CUT[2:])]]
VIEW = (-1.85, .15)                              # where her hull window is a real one, before the owner's cabin
GONE.append([(VIEW[0], .56), (VIEW[1], .56), (VIEW[1], 1.4), (VIEW[0], 1.34)])
END = CURVE[-1][0]                               # from here on her bulwark stands at its full height
LINES = dict(well=(DECK, STEP), free=2.5, up=.27, draught=1., low=.001, rake=.42, spoon=1., tip=0., tuck=.05, lift=.95, rocker=.1, mid=.4, fine=2.2, fine_low=2.3, blunt=.56, stern=.95,
             stern_low=.94, bottom=.94, dead=(15, 44), climb=.24, flare=.25, belly=-.25, nose=.055, wall=(.6, .42), thick=.1, camber=.03, cols=48, rub=0, cap=0, boot=(.1, .17, .1), band=0)
DIP = [(8.38, 1.58), (7.8, 1.2), (4.6, 1.04), (2., .95), (1.1, .56), (-1.95, .56), (-3., .84), (-5.4, .88), (-6.46, 1.16)]          # the lower edge of her hull window; the upper one is straight


def crest(y):
    return 1.2 + .45 * (np.asarray(y) + 6.46) / 14.84


@model("cayo_sport_62_{:02d}", (1,), ground=None, dirt=.06)
def yacht(m, n):
    h = hull(m)
    windows(m, h), stern(m, h), sole(m, h), cockpit(m), foredeck(m, h), rails(m, h), pods(m)
    house.outside(m), house.saloon(m)
    below.cabins(m, h)
    engines.room(m)
    fly.upper(m)
    m.rig(engines=dict(count=2, kind="diesel", hatch="hatch_engine"), water=dict(low=BILGE), drive=dict(kind="planing", cruise_knots=23, top_knots=28, mass_t=38.6), boarding=(0, -9.3, .6))


# hull ---------------------------------------------------------------------------------------------------------

def hull(m):
    """Her skin and the inner side of her bulwark, as far aft as her quarters stand upright."""
    h = form.Boat("yacht", BOW - TAIL, 5.16, (BOW + TAIL) / 2, tones=dict(paint=PAINT, bottom="#23262a", stripe=BLACK, sheer=None, trims=PAINT), age=.06, gone=GONE, **LINES)
    hulls._skin(m, h), tide(m, h)
    y = h.ribs[-1, :, 1]
    y = np.unique(np.r_[END, STEP, y[(y > END) & (y < h.net[-1, h.net[-1, :, 0] > h.thick, 1][-1])]])
    hulls._well(m, h, "teak", y[y <= STEP], None, PAINT, False)
    fore = y[y >= STEP]
    z = np.interp(fore, h.ribs[-1, :, 1], h.ribs[-1, :, 2]) - np.interp(fore, h.ends, h.wall)
    hulls._floor(m, h, "teak", fore, z, h.camber, None), hulls._inside(m, h, fore, z, PAINT, stern=False)
    edge = hulls.loop(h, 0., h.thick / 2)
    edge = edge[(edge[:, 1] > END)]
    marine.trim(m, "gelcoat", [(-.075, -.004), (.075, -.004), (.08, .012), (.06, .03), (-.06, .03), (-.075, .016)], edge, tint=PAINT)
    marine.trim(m, "chrome", [(-.012, -.011), (.012, -.011), (.02, 0), (.012, .011), (-.012, .011)], hulls.loop(h, .07)[3:-8], tint="silver")
    crease(m, h)
    return h


def tide(m, h):
    """The line of scum where the water stands; runs from the rail would hang in the air where her quarters are cut away, and she is new."""
    for left in (False, True):
        with h.sheet(m, left) as s:
            hulls._strip(s, "atlas_tide", *hulls._ends(h, left), -.12 * h.by, h.tide * h.by, (.4, .97), 2 * h.by, .35 + .6 * h.age)


def crease(m, h):
    """What is pressed into her sides: a soft fold high up, strongest towards her bow, and over and under the hull window two hard ones that meet in a point at either end."""
    y = np.linspace(-7.6, 8.2, 34)
    k = np.sin(np.linspace(0, np.pi, 34)) ** .6
    pressed(m, h, y, 1.84 + .3 * (y + 7.6) / 15.8, k, [(-.004, .12), (.046, .014), (.049, -.004), (.044, -.016), (-.004, -.13)])
    y = np.unique(np.r_[np.linspace(-7.5, -5.4, 9), np.linspace(-5.4, 7.2, 30), np.linspace(7.2, 8.95, 9), [v for v, _ in DIP]])
    k = np.sin(np.clip((y + 7.5) / 2.2, 0, 1) * np.pi / 2) ** 1.5 * np.clip((8.95 - y) / 1.5, 0, 1) ** .7
    under, over = foot(y), np.maximum(crest(y), foot(y))
    pressed(m, h, y, over, k, [(-.004, .4), (.024, .22), (.05, .062), (.049, .048), (.003, .012)])
    fall = np.maximum(.25 - under, -.6)                         # the lower one is a shelf that catches the light, and runs out over the boot stripe
    pressed(m, h, y, under, k, [(.003, -.012), (.082, -.085), (.09, -.1), (.086, -.118), (.05, (fall - .118) / 2), (-.004, fall)])


def pressed(m, h, y, z, k, rows):
    """A fold along her side: rows of (how far out of her skin, how far over the line z), from the top down; k is how much of it there is at each y."""
    net = np.stack([np.column_stack([h.out(y, z + up) + np.where(out > 0, out * k, out) - .003 * (k == 0), y, z + up]) for out, up in rows[::-1]])
    for port in (False, True):
        with m.at(mirror=port):
            m.grid("gelcoat", net, tint=PAINT)


def foot(y):
    """The lower edge of her hull window."""
    return np.interp(y, *np.transpose(DIP[::-1]))


def cut(a, b):
    """A piece of the band between two places along her, its corners from the lower edge round."""
    y = np.sort(np.r_[np.linspace(a, b, 5), [v for v, _ in DIP if b < v < a]])
    return [*zip(y, foot(y)), *[(v, float(crest(v))) for v in (y[-1], y[0]) if crest(v) - foot(v) > .09]]


def windows(m, h):
    """One black band with a dip in it. Before the owner's cabin it is glass one sees out of."""
    for a, b in ((8.38, 6.3), (6.3, 4.2), (4.2, 2.), (2., VIEW[1]), (VIEW[0], -3.3), (-3.3, -4.9), (-4.9, -6.46)):
        form.glaze(m, h, [cut(a - .008, b + .008)], corner=.012, room="sheer" if a > 4 or a < 0 else None, tone=.26, wide=.012, rim=BLACK)
    pane(m, h)


def pane(m, h):
    """The one that is clear from inside, and the black rim round it where the cabin's lining begins."""
    y, u = np.linspace(VIEW[0] - .01, VIEW[1] + .01, 13), np.linspace(0, 1, 5)[:, None]
    z = .55 * (1 - u) + (crest(y) + .008) * u
    for port in (False, True):
        with m.at(mirror=port):
            for off, tint, way in ((.004, ((.014, .017, .022), .8), 1), (.02, ((.62, .74, .76), .06), -1)):
                p = np.stack([h.out(y + 0 * z, z) - off, y + 0 * z, z], -1)
                m.grid("glass", p[:, ::way], tint=tint[0], fade=tint[1])
            rim = lambda a, b, low, top, n=9: np.stack([np.column_stack([h.out(np.linspace(a, b, n), v) - .012, np.linspace(a, b, n), v + 0 * np.linspace(a, b, n)]) for v in (low, top)])
            a, b = VIEW
            for net in (rim(a, b, .555, .583), rim(a, b, 1.335, crest(np.linspace(a, b, 9)) + .006), rim(a - .03, a + .012, .56, 1.34, 2), rim(b - .012, b + .03, .56, 1.38, 2)):
                m.grid("smoked", net, tint=form.GLASS)
            for v in (a - .017, b + .017):                      # the joints to its neighbours
                up = np.linspace(.555, crest(v), 3)
                m.both("smoked", np.stack([np.column_stack([h.out(v + s * .014, up) + .0125, 0 * up + v + s * .014, up]) for s in (-1, 1)], 1), tint=BLACK)


# stern --------------------------------------------------------------------------------------------------------

def stern(m, h):
    """Her sides sweep down to the platform, their after edge cut off at a slant; between them two stairs and a block with the garage door, and the sofa's back on it."""
    y, z = np.array(CURVE).T
    up = np.r_[z[0], np.linspace(z[1], z[-1], 15)]
    aft, inner = np.interp(up, z, y), GATE[1] + .02
    fore = np.interp(up, z, [v for v, _ in CUT])
    skin, out = (np.array([h.out(a, b) for a, b in zip(v, up)]) for v in (fore, aft))
    out = inner + .03 + (out - inner - .03) * (1 - (fore - aft) / .36)
    lip, in_ = np.column_stack([out, aft, up]), np.column_stack([np.full(len(up), inner), aft, up])
    soft = np.minimum(.04, (out - inner) * .3)[:, None] * (1, 0, 0) + (0, -.018, .02)
    low = [(inner - .01, -8.475, .58), (h.out(-8.475, .58), -8.475, .58), (skin[0], fore[0], .58), (out[0], aft[0], .58)]
    for s in (-1, 1):
        with m.at(mirror=s < 0):
            m.grid("gelcoat", np.stack([in_, in_ + soft, lip + soft * (-1, 1, 1), lip], 1), tint=PAINT)
            m.grid("gelcoat", np.stack([lip, np.column_stack([skin + .001, fore + .004, up])], 1), tint=PAINT), m.quads("gelcoat", [low], tint=PAINT)
            box(m, "gelcoat", (inner - .03, -8.503, .57), (out[0] + .012, aft[0] + .04, .795), .008, hide="b", tint=PAINT)          # the foot of it, which closes the lowest step
            m.grid("gelcoat", np.stack([in_, in_ * (1, 0, 1) + (0, END, 0)], 1)[::-1], tint=PAINT)
            m.quads("gelcoat", [[(inner, END, DECK), (inner, END, 2.52), (h.out(END, 2.52) - .05, END, 2.52), (h.out(END, DECK) - .05, END, DECK)]], tint=PAINT)
            m.quads("gelcoat", [[(inner, -8.42, .575), (inner, -8.2, .575), (0, -8.2, .575), (0, -8.42, .575)]], tint=PAINT)
            things.flight(m, sum(GATE) / 2 - .03, -8.49, -7.11, .6, DECK, GATE[1] - GATE[0] + .1, 7, PAINT)
            m.quads("gelcoat", [[(GATE[0] - .034, -7.42, .6), (GATE[0] - .034, -7.1, .6), (GATE[0] - .034, -7.1, DECK), (GATE[0] - .034, -7.42, DECK)]], tint=PAINT)
            rail = np.array([(-8.34, 1.32), (-8.36, 1.55), (-7.9, 2.18), (-7.35, 2.62), (-7.1, 2.62), (-7.04, 2.5)])
            marine.pipe(m, np.column_stack([np.interp(rail[:, 1], (1.3, 2.6), (inner + .018, inner + .1)), rail]), .016)
    block(m)
    openings.platform(m, "platform", 4.74, 1.62, 0, -8.48, .6, .8, tint=PAINT, thick=.24)
    box(m, "teak", (-2.3, -8.7, .575), (2.3, -8.43, .608), 0)          # the fixed board at the foot of the stairs, over the edge of what goes down
    m.quads("led", [[(s * 1.1 - .45, -8.487, .47), (s * 1.1 + .45, -8.487, .47), (s * 1.1 + .45, -8.487, .5), (s * 1.1 - .45, -8.487, .5)] for s in (-1, 1)], tint="#7fd4ff")
    m.rig(lights=[dict(what="underwater", at=(s * 1.5, -8.6, -.4), tint="#49b8ff") for s in (-1, 1)])


def block(m):
    """The garage door with her name on it, and over it the back of the cockpit's sofa."""
    q = [(-8.44, .58), (-8.41, .86), (-8.07, 2.12), (-7.96, 2.36), (-7.8, 2.47), (-7.5, 2.5), (-7.38, 2.44), (-7.3, 2.2), (-7.27, DECK)]
    y, z = np.array(q).T
    w = GATE[0] - .03 - .05 * np.clip((z - 1.6) / .9, 0, 1)
    k = np.array([-1, -.985, -.95, 0, .95, .985, 1.])
    soft = np.array([.05, .015, 0, 0, 0, .015, .05])
    m.grid("gelcoat", np.stack([w[:, None] * k, y[:, None] + soft * np.linspace(1, -1, len(q))[:, None], z[:, None] - soft * (z[:, None] > 2.3) * .6], -1), tint=PAINT)
    for s in (-1, 1):
        mid = np.column_stack([s * w, y + np.linspace(.05, -.05, len(q)), z - .03 * (z > 2.3)])
        foot = mid * (1, 1, 0) + (0, 0, .58)
        m.grid("gelcoat", np.stack([foot, mid])[:, ::s], tint=PAINT)
    with m.facing((0, -8.41, .86), (1, 0, 0), (0, 1.26, -.34)):          # flat on the door: z runs up it
        for a, b, c, d in ((-1.26, .0, 1.26, .012), (-1.26, 1.25, 1.26, 1.262), (-1.26, .0, -1.248, 1.25), (1.248, .0, 1.26, 1.25)):
            m.quads("rubber", [[(a, -.004, b), (c, -.004, b), (c, -.004, d), (a, -.004, d)]], tint="#40393a")
        box(m, "gloss", (-.8, -.012, .09), (.8, .02, .2), .01, tint=BLACK), box(m, "chrome", (-.55, -.02, 1.11), (.55, .0, 1.135), .004, tint="silver")
        letters.flat(m, "satin", [(BAND, letters.moved(letters.lay("DOLCE DEBITO", "motel", fit=(1.75, .3)), 0, .78))], -.008)
        letters.flat(m, "paint", [(BLACK, letters.moved(letters.lay("MARINA DEL SOL", "plain", .085, space=.25), 0, .5))], -.008)
    box(m, "led", (-.9, -8.0, 2.395), (.9, -7.985, 2.41), 0, tint="#fff0d2")


# decks --------------------------------------------------------------------------------------------------------

def sole(m, h):
    """Teak on cockpit and side decks with the house and the engine hatch left out of it."""
    y = np.r_[END + .01, np.linspace(-6.6, STEP, 18)]
    x = h.out(y, DECK) - h.thick + .006
    a, b = GATE
    aft = [(-b - .03, END + .01), (-b - .03, -7.11), (-a + .02, -7.11), (-a + .02, -7.28), (a - .02, -7.28), (a - .02, -7.11), (b + .03, -7.11), (b + .03, END + .01)]
    way = np.concatenate([np.column_stack([x, y]), np.column_stack([-x, y])[::-1], aft])
    hx, w, l, hy = HATCH
    hole = [(hx - w / 2, hy), (hx + w / 2, hy), (hx + w / 2, hy + l), (hx - w / 2, hy + l)]
    rim = ROOM.inner(DECK, -.03, STEP - .002)
    form.planks(m, way, DECK, holes=[rim, hole])
    openings.hatch(m, "hatch_engine", w, l, hx, hy, DECK, tint=SAND)


def cockpit(m):
    """A sofa across her stern with a small table, lamps in the teak overhead."""
    box(m, "gelcoat", (-1.345, -7.36, DECK), (1.345, -7.2, 2.2), 0, hide="b", tint=PAINT)          # closes the joint between the block and the sofa
    form.settee(m, (1.36, -6.66), (-1.36, -6.66), DECK, .66, SAND, PAINT, back=.34, pillows=((.35, NAVY), (.8, "white"), (2.5, NAVY)))
    things.pedestal(m, -.95, -6.28, DECK, .56, .74, .62, "gloss", form.WOOD)
    things.bowl_of(m, -.95, -6.2, DECK + .655, "lemon")
    rod(m, "chrome", (-2.3, -6.3, 2.35), (-2.3, -6.3, 2.3), .04, 8, tint="silver")


def foredeck(m, h):
    """A sofa before the windscreen and a sunbed with a step in it, the windlass, a hatch over the bow cabin."""
    z = h.deck(5., 0.)
    box(m, "gelcoat", (-1.26, 4.1, z - .1), (1.26, 4.5, z + .5), .06, hide="b", tint=PAINT)
    form.settee(m, (1.2, 5.16), (-1.2, 5.16), z, .74, SAND, PAINT, back=.36, pillows=((.3, NAVY), (.72, "white"), (2.05, NAVY)))
    bed = [(-1.24, 5.86), (1.24, 5.86), (1.12, 6.9), (.72, 7.72), (-.72, 7.72), (-1.12, 6.9)]
    marine.slab(m, "gelcoat", marine.soft_corners(np.array(bed), .16, 4), z + .36, .42, .05, tint=PAINT)
    for s in (-1, 1):
        part = np.array([(s * .02, 6.28), (s * 1.14, 5.94), (s * 1.03, 6.87), (s * .66, 7.6), (s * .02, 7.6)])[::s]
        part[0 if s > 0 else -1] = (s * .02, 6.34)
        marine_more.pad(m, part, z + .5, .13, SAND, .7, "#b9ab94")
        with m.at(s * .62, 5.98, z + .5, tip=16):
            box(m, "canvas", (-.46, 0, -.02), (.46, .34, .09), .04, hide="b", tint=SAND)
    box(m, "teak", (-.3, 5.9, z + .36), (.3, 6.26, z + .375), 0, hide="b")
    gear.towel(m, .55, 6.9, z + .515, 8, "white", NAVY, .6, 1.2)
    anchor(m, h)


def anchor(m, h):
    """A windlass, its chain, and the polished anchor on a roller that reaches out over her stem."""
    y = 8.28
    z, end, top = h.deck(y), h.net[-1, -1, 1], h.net[-1, -1, 2]
    with m.at(0, y, z):
        box(m, "satin", (-.24, -.26, 0), (.24, .3, .05), .015, hide="b", tint=PAINT)
        lathe(m, "chrome", [(.13, .05), (.13, .14), (.09, .17), (.1, .25), (.125, .28), (.125, .32), (0, .33)], seg=18, limit=40, tint="silver"), box(m, "chrome", (.11, -.12, .05), (.22, .12, .19), .02, hide="b", tint="silver")
    marine_more.chain(m, [(0, y + .1, z + .12), (0, (y + end) / 2, z + .2), (0, end, top + .05), (0, end + .36, top + .05)], .05, "silver")
    v = np.linspace(8.72, end - .02, 6)                          # a plate closes the last of her bow, where both sides run together
    x = np.maximum(h.out(v, top - .03) - .02, .02)
    m.grid("gelcoat", np.stack([np.column_stack([s * x, v, 0 * v + top + .004]) for s in (-1, 1)], 1), tint=PAINT)
    w = h.out(v[0], z) - .04
    m.quads("gelcoat", [[(-w, v[0], z - .03), (w, v[0], z - .03), (x[0], v[0], top + .004), (-x[0], v[0], top + .004)]], tint=PAINT)
    for s in (-1, 1):
        with m.along((s * .085, 0), (s * .085, 1)):
            plate(m, "chrome", [(end - .6, top + .01), (end + .1, top - .12), (end + .44, top - .15), (end + .5, top - .04), (end + .3, top + .06), (end - .6, top + .06)], .014, tint="silver")
        marine.cleat(m, s * (h.out(7.6, h.deck(7.6)) - .24), 7.9, h.deck(7.9), .28, 90)
    with m.at(0, end + .4, top - .07, lean=90):
        lathe(m, "rubber", [(.05, -.075), (.03, 0), (.05, .075)], seg=12, tint=BLACK)
    with m.at(0, end + .12, top - .02, tip=70):
        marine_more.anchor(m, 0, 0, 0, .6, "ship", "silver")


def rails(m, h):
    """A thin rail round her bow, cleats, a hand's hold on the cockpit's coaming, her flag."""
    way = hulls.loop(h, -.025, .06)
    first, stem = int(np.argmax(way[:, 1] > -3.9)), int(np.argmax(way[:, 1]))
    marine.railing(m, way[first:2 * stem - first + 1], .38, 0, 1.55, .014, out=.03)
    for y in (-5.9, -1.6, 2.4):
        x, z = h.rail(y)
        for s in (-1, 1):
            marine.cleat(m, s * (x - h.thick / 2), y, z + .03, .28, 90)
    for s, kind in ((1, "green"), (-1, "red")):
        x, z = h.rail(7.)
        form.light(m, s * (x + .0), 7., z - .2, kind)
        m.rig(lights=[dict(what="nav", at=(s * (x + .05), 7., z - .15), tint="#e00a06" if s < 0 else "#00a838")])
    with m.at(-.9, -7.46, 4.74):
        rod(m, "chrome", (0, 0, 0), (0, -.35, .95), .012, 8, tint="silver")
    cloth.flag(m, -.9, -7.78, 5.66, "sun", .55)


def pods(m):
    """Under her bottom the two drives, each with a pair of propellers before it that pull."""
    for s in (-1, 1):
        with m.at(s * .98, -6.76, 0):
            marine.pod(m, "satin", [(-1.62, .05, .2, 0, 2), (-1.3, .06, .26, 0, 2), (-.55, .09, .32, 0, 2)], 14, tint=BAND)
            with m.at(0, 0, -1.42, tip=-90):
                lathe(m, "satin", [(0, -.42), (.09, -.3), (.13, 0), (.12, .36), (.09, .5), (0, .6)], seg=14, limit=50, tint=BAND)
                for k in range(8):
                    a, along = np.pi / 4 * k, .4 + .09 * (k % 2)
                    c, d = np.cos(a), np.sin(a)
                    side = np.array([-d, c, 0]) * .075
                    root, tip = np.array([c * .08, d * .08, along]), np.array([c * .29, d * .29, along + .02])
                    m.both("chrome", np.array([[root - side * .6, root + side * .6 + (0, 0, .03)], [(root + tip) / 2 - side * 1.3, (root + tip) / 2 + side * 1.3 + (0, 0, .05)], [tip - side * .5, tip + side * .5 + (0, 0, .03)]]), tint="#b08a4a")
