"""Two hybrid cruisers of one family, drawn by the same code with different numbers (hybrids_plan.py):

  42 ft   Watts Left, a retired electrician's: sea-glass green, one deck, ten solar panels, and the last bill he ever got from the power company, in a frame
  56 ft   Silent Treatment, a marriage counsellor's: slate blue, a flybridge under a hard top of panels, tissues within reach of both sofas

This file has hull, decks, cockpit and foredeck. hybrids_house.py: house, roof, glass. hybrids_saloon.py: galley, sofa, helm. hybrids_below.py: stair, cabin, bath.
hybrids_engine.py: engine room. hybrids_ports.py: the cabin's windows. hybrids_fly.py: the upper deck of the larger one.

One walks from the platform through either gate in the transom into the cockpit, and on one level into the saloon, along the starboard side deck, and in at the door by the helm.
"""
import numpy as np

from parts import hulls, hulls_more, marine, marine_more, openings
from shop import letters
from shop.order import model
from shop.solids import box, plate, rod

from . import hybrids_below as below
from . import hybrids_engine as engine
from . import hybrids_fly as fly
from . import hybrids_house as house
from . import hybrids_ports as ports
from . import hybrids_saloon as saloon
from . import yachts_form as form
from . import yachts_things as things
from .hybrids_plan import FIFTY, FORTY, INK, SKIN, STEEL, WHITE, strip, upright


@model("cayo_hybrid_42_01", ground=None, dirt=.12)
def hybrid_42(m, n):
    cruiser(m, FORTY)


@model("cayo_hybrid_56_01", ground=None, dirt=.12)
def hybrid_56(m, n):
    cruiser(m, FIFTY)


def cruiser(m, p):
    h = launch(m, p)
    sides(m, h, p), stern(m, h, p), sole(m, h, p), side_decks(m, h, p), foredeck(m, h, p), cockpit(m, h, p), rails(m, h, p)
    house.outside(m, h, p), house.roof(m, p), house.pillars(m, h, p)
    saloon.saloon(m, p), below.cabins(m, h, p)
    if p.fly:
        fly.upper(m, p)
    else:
        house.mast(m, *p.mast, .85)
    if m.live:
        engine.room(m, h, p)
    m.rig(engines=dict(count=2, kind="hybrid", hatch="hatch_engine"), water=dict(low=p.deep, draught=p.draught), drive=p.drive, boarding=(0, p.stern - .7, p.step))


# hull ---------------------------------------------------------------------------------------------------------

def launch(m, p):
    """Her skin with the transom open above the platform, strake and rail as far as her quarters, a little weather. Her decks are laid by the functions below."""
    top = p.step + .02
    h = form.Boat("yacht", p.long, p.wide, p.shift, tones=dict(paint=p.paint, bottom=p.bottom, stripe=p.stripe, sheer=None, trims=WHITE, cap=WHITE), age=.12, free=p.free, up=p.up, aft=0., low=-.6,
                  draught=p.draught, rocker=0., lift=.15, dead=p.dead, soft=.2, mid=.47, fine=3., fine_low=2.7, blunt=.56, stern=.95, stern_low=.95, bottom=.9, climb=.3, tuck=0., rake=.55, spoon=.9, tip=0., flare=.45,
                  belly=-.2, nose=.05, wall=(.1, .1), thick=SKIN, camber=0., cols=44, boot=(.1, .19, .1), band=.1, cap=(.13, .035), rub=(.03, .05, .1), corner=.05,
                  gone=([(p.stern - .5, top), (p.stern + .09, top), (p.stern + .09, 4.), (p.stern - .5, 4.)],))
    h.gone = (*h.gone, ports.outline(ports.view(h, p)))
    hulls._skin(m, h)
    out, high, drop = h.rub
    form.line(m, h, drop, out, high, WHITE, stern=False), ports.knuckle(m, h, p), form.spray(m, h, .3, .05, p.paint, .8)
    a, c = .065, .012
    way = hulls.loop(h, 0., SKIN / 2)[:-1]
    way[0, 1] = way[-1, 1] = p.stern + .09
    marine.trim(m, "gelcoat", [(-a, 0), (a, 0), (a, .035 - c), (a - c, .035), (c - a, .035), (-a, .035 - c)], way, tint=WHITE)
    hulls._weather(m, h)
    for s in (-1, 1):
        with m.at(s * p.engine[0], 0, .1):
            hulls_more.sterngear(m, h, .22 if p.fly else .18, 5, .07)
    return h


def sides(m, h, p):
    """What one sees on her sides: windows, her name small on the quarter, slots the engine room breathes through."""
    _windows(m, h, p)
    y, ink = p.stern + (1.15 if p.fly else .95), "#e9e6dc" if p.fly else INK
    for left in (False, True):
        way = -1 if left else 1
        with h.sheet(m, left=left) as s:
            letters.flat(s, "paint", [(ink, letters.moved(letters.lay(p.name, "plain", .1, space=.18), way * (y + .25), p.sole - (.24 if p.fly else .06)))], -.006)
            for k in range(6):
                box(s, "smoked", (way * (y - .3 + .13 * k) - .045, -.006, p.sole + .08), (way * (y - .3 + .13 * k) + .045, .0, p.sole + .2), 0, hide="f", tint=form.GLASS)


def _windows(m, h, p):
    """A black wedge of glass under the rail, portholes, and slanted panes on the larger one. What lies before the owner's cabin is a real window."""
    at = lambda share: p.loa / 2 - share * p.loa
    dark = ports.wedge(h, p) if p.fly else ports.part(h, p, ports.wedge(h, p)[0][0][0], ports.view(h, p)[0][0][0] - .026)
    ports.pane(m, h, p)
    with form.lamps_on(m, .75):
        form.glaze(m, h, [ports.outline(dark)], corner=.05 if p.fly else .012, room="sheer", tone=.5)
        if p.fly:
            form.glaze(m, h, [[(at(.60), .62), (at(.50), .62), (at(.48), 1.2), (at(.61), 1.12)]], corner=.06, room="suite", tone=.5)
    for share in (.30, .36, .39, .67) if p.fly else (.22, .39):
        for left in (False, True):
            with h.on(m, at(share), 1.18 if p.fly and share < .6 else .78, left):
                form.port(m, 0, 0, .135, "silver", "chrome", room="lamp")


# the stern ----------------------------------------------------------------------------------------------------

def inner(h, y, z):
    """Half her width between the bulwarks."""
    return h.out(y, z) - SKIN


def stern(m, h, p):
    """The platform, the block between the two gates with a window in it and her name under that, the steps in both gates, and the gates."""
    b, y, low, rail = p.gate, p.stern, p.step + .02, h.rail(p.stern)[1]
    openings.platform(m, "platform", p.width, p.length, 0, y - .02, p.step, .75)
    deep = .2
    plate_ = [(-b, p.step - .05), (b, p.step - .05), (b, rail + .03), (-b, rail + .03)]
    pane = [(-b + .22, p.sole + .1), (b - .22, p.sole + .1), (b - .28, rail - .05), (.28 - b, rail - .05)]
    with m.at(0, y, 0):
        plate(m, "gelcoat", plate_, deep, holes=[pane], tint=WHITE)
        q = np.array([(x, .09, z) for x, z in pane])
        m.quads("glass", [q], tint=openings.OUTER[0], fade=.7), m.quads("glass", [(q + (0, .012, 0))[::-1]], tint=openings.INNER[0], fade=openings.INNER[1])
        marine.trim(m, "rubber", [(-.012, -.006), (.012, -.006), (.012, .006), (-.012, .006)], [(x, .085, z) for x, z in pane], closed=True, up=(0, -1, 0), sharp=30, tint=INK)
        fit = (2 * b - .35, .2)
        letters.flat(m, "smooth", [(p.accent if not p.fly else INK, letters.moved(letters.lay(p.name, "slab", fit=fit), 0, low + .37)),
                                   (INK, letters.moved(letters.lay(p.port, "plain", .075, space=.25), 0, low + .15))], -.004)
        box(m, "gelcoat", (-.3, -.05, p.sole - .03), (.3, .01, p.sole + .03), .01, tint=WHITE), m.quads("lamp", [[(-.25, -.045, p.sole - .032), (-.25, -.005, p.sole - .032), (.25, -.005, p.sole - .032), (.25, -.045, p.sole - .032)]], tint="#fff1d6")
    m.rig(lights=[dict(what="deck", at=(0, y - .1, p.sole), tint="#fff1d6")])
    for s in (-1, 1):
        _lane(m, h, p, s, low, rail), _gate(m, h, p, s)


def _lane(m, h, p, s, low, rail):
    """Her quarter, and the steps between it and the block."""
    b, y = p.gate, p.stern
    ys = np.linspace(y + .085, p.lane + .3, 6)
    with m.at(mirror=s < 0):
        z = np.linspace(low - .04, rail, 5)
        m.grid("gelcoat", np.stack([np.column_stack([inner(h, np.full(5, y + .09), z), np.full(5, y + .088), z]), np.column_stack([h.out(np.full(5, y + .09), z) + .004, np.full(5, y + .088), z])], 1), tint=WHITE)
        rows = [np.column_stack([inner(h, ys, v), ys, np.full(6, v)]) for v in np.linspace(low - .04, p.sole + .02, 4)]
        m.grid("gelcoat", np.stack(rows)[:, ::-1], tint=WHITE)
        if p.inside:
            upright(m, "gelcoat", [(b, y), (b, p.lane + .01)], low - .04, p.sole - .002, tint=WHITE)
        rise = (p.sole - p.step) / (p.treads + 1)
        for k in range(p.treads):
            y0, y1, v = p.lane - (k + 1) * p.going, p.lane - k * p.going, p.sole - (k + 1) * rise
            edge = float(inner(h, (y0 + y1) / 2, v)) + .004
            box(m, "gelcoat", (b + .004, y0, low), (edge, y1 + .012, v - .012), .012, hide="bf", tint=WHITE), box(m, "teak", (b + .03, y0 + .012, v - .012), (edge - .025, y1 + .01, v), .003, hide="b")
        z = np.linspace(low, p.sole, 5)                           # the last riser follows her side, which is narrower below
        m.grid("gelcoat", np.stack([np.column_stack([x, np.full(5, p.lane), z]) for x in (np.full(5, b), inner(h, np.full(5, p.lane), z) + .03)], 1), tint=WHITE)


def _gate(m, h, p, s):
    """A low gate of steel and glass. It hangs on the bulwark and swings in to lie along it. Part: gate_port, gate_starboard."""
    wide, high = float(inner(h, p.stern + .12, p.sole + .3)) - p.gate - .05, h.rail(p.stern)[1] - p.sole
    side, ajar = ("port", "starboard")[s > 0], not m.live
    with m.part(f"gate_{side}", at=(s * (p.gate + wide + .02), p.stern + .13, p.sole + .06), turn=-s * 88 if ajar else 0, role="door", kind="turn", axis=(0, 0, -s), to=(0, 88) if not ajar else (-88, 0), label="Transom gate"):
        marine.pipe(m, [(0, 0, 0), (0, 0, high), (-s * wide, 0, high), (-s * wide, 0, 0), (0, 0, 0)], .014, bend=.05)
        q = np.array([(-s * .03, 0, .03), (-s * (wide - .03), 0, .03), (-s * (wide - .03), 0, high - .03), (-s * .03, 0, high - .03)])[::s]
        m.both("glass", np.array([[q[0], q[1]], [q[3], q[2]]]), tint="#5d747a", fade=.45)


# decks --------------------------------------------------------------------------------------------------------

def sole(m, h, p):
    """Teak over the cockpit, a hole in it for the engine hatch, and along the starboard side as far as the helm's door."""
    at, w, l = p.hatch
    m.quads("teak", [[(-p.gate, p.stern + .1, p.sole), (p.gate, p.stern + .1, p.sole), (p.gate, p.lane, p.sole), (-p.gate, p.lane, p.sole)]], [(-p.gate, p.stern), (p.gate, p.stern), (p.gate, p.lane), (-p.gate, p.lane)])
    for y0, y1, x in ((p.lane, at - w / 2, 0), (at - w / 2, at + w / 2, l / 2), (at + w / 2, p.aft + .1, 0)):          # few and large triangles, or the collision misses some
        y = np.array([y0, y1])
        for s in (1, -1):
            strip(m, "teak", y, x, inner(h, y, p.sole) + .01, p.sole, s)
    openings.hatch(m, "hatch_engine", w, l, l / 2, at, p.sole, turn=90, to=88)
    y = np.linspace(p.aft + .1, p.climb[0], 7)
    strip(m, "teak", y, p.right - .03, inner(h, y, p.sole) + .01, p.sole)
    drain = np.array([(-.02, 0), (.02, 0), (.02, .5), (-.02, .5)])
    for s in (-1, 1):
        x0, y0 = s * (float(inner(h, p.aft - .7, p.sole)) - .08), p.aft - .95
        m.quads("rubber", [[(x0 + a * s, y0 + v, p.sole + .003) for a, v in drain][::s]], tint=INK)


def deck_at(h, y):
    """The height of the foredeck, and of the ledge to port."""
    return np.array([h.rail(v)[1] for v in np.atleast_1d(y)]) - .1


def side_decks(m, h, p):
    """The inner side of the bulwarks, the steps up to the foredeck to starboard, the ledge to port and where it ends."""
    a, b = p.climb
    top = float(deck_at(h, b)[0])
    ys = np.linspace(p.stern + .1, b, 16)
    for s, until in ((1, b), (-1, p.aft)):
        y = ys[ys < until - .05].tolist() + [until]
        _bulwark(m, h, y, np.full(len(y), p.sole - .02), s)
    levels = p.sole + (top - p.sole) * np.arange(1, 3) / 3
    for k, z in enumerate(levels):
        y = np.linspace(a + (b - a) * k / 2, a + (b - a) * (k + 1) / 2, 4)
        strip(m, "teak", y, p.right - .05, inner(h, y, z) + .01, z)
    for k, z in enumerate([*levels, top]):
        y, low = a + (b - a) * k / 2, z - (top - p.sole) / 3
        m.quads("gelcoat", [[(p.right - .05, y, low), (float(inner(h, y, z)) + .01, y, low), (float(inner(h, y, z)) + .01, y, z), (p.right - .05, y, z)]], tint=WHITE)
    y = np.linspace(p.aft, b, 10)
    z, x = deck_at(h, y), p.half - p.off - .03
    strip(m, "gelcoat", y, x, inner(h, y, z) + .01, z, -1, tint=WHITE), _bulwark(m, h, y, z, -1)
    end = float(inner(h, p.aft, z[0])) + .01
    m.quads("gelcoat", [[(-end, p.aft, p.sole), (-x, p.aft, p.sole), (-x, p.aft, z[0]), (-end, p.aft, z[0])]], tint=WHITE)


def _bulwark(m, h, y, low, s):
    y, k = np.asarray(y, float), np.linspace(0, 1, 4)[:, None]
    z = low + (deck_at(h, y) + .115 - low) * k
    p = np.stack([s * inner(h, np.broadcast_to(y, z.shape), z), np.broadcast_to(y, z.shape), z], -1)
    m.grid("gelcoat", p[:, ::-s], tint=WHITE)


def foredeck(m, h, p):
    """Teak on both sides of a raised sunbed, the sunbed, a hatch, cleats, windlass and a roller that sticks out with the anchor under it."""
    b, tip = p.climb[1], p.raised.net[0, -1, 1]
    full = h.net[-1, h.net[-1, :, 0] > SKIN + .02, 1].max()
    z_of = lambda y: deck_at(h, y)
    for s in (1, -1):
        y = np.concatenate([np.linspace(b, p.foot + .1, 9)[:-1], np.linspace(p.foot + .1, tip - .25, 9)[:-1], tip - .25 * np.linspace(1, 0, 8) ** 2, [tip + .07]])
        z = z_of(y)
        in_ = np.array([max((p.house.half(v, w) + s * p.off) * (p.house.half(v, w) > .02), p.raised.half(v, w) if v > p.sun[0] else 0) for v, w in zip(y, z)])
        strip(m, "teak", y, np.maximum(in_ - .03, 0), inner(h, y, z) + .01, z, s)
        y = np.linspace(tip, full, 9)
        strip(m, "teak", y, 0 * y, np.maximum(inner(h, y, z_of(y)) + .01, .01), z_of(y), s)
        y = np.linspace(b, full, 16)
        _bulwark(m, h, y, z_of(y), s)
    low, high = float(z_of(full)[0]) - .02, h.rail(full)[1]
    a, b = float(inner(h, full, low)) + .02, float(inner(h, full, high)) + .03
    m.quads("gelcoat", [[(-a, full, low), (a, full, low), (b, full, high + .01), (-b, full, high + .01)]], tint=WHITE)          # closes the corner behind her stem
    _sunbed(m, p), _bow(m, h, p)


def _sunbed(m, p):
    """Two cushions with their heads raised before the windscreen, and the glass hatch over the cabin forward of them."""
    top = p.trunk + .16
    p.raised.draw(m, WHITE, aft=True)
    rim = p.raised.rim(top)
    m.put("gelcoat", *_lid(rim, top), tint=WHITE)
    y0, half, fore, tip, _ = p.sun
    a, b = p.foot + .28, tip - .95
    for s in (-1, 1):
        q = [(s * .02, a), (s * (half - .2), a), (s * (fore - .22), b - .25), (s * (fore - .42), b), (s * .02, b)][::s]
        marine_more.pad(m, np.array(q), top + .09, .09, p.pad, .55, p.accent)
        with m.at(s * (half - .18) * .52, a + .12, top + .1, tip=14):
            box(m, "canvas", (-half * .34, -.14, -.02), (half * .34, .14, .08), .035, tint=p.accent)
    marine.hatch(m, 0, tip - .55, top, .5, .5, .05, WHITE, glass=True)
    for s in (-1, 1):
        marine.pipe(m, [(s * (half - .08), a + .1, top - .01), (s * (half - .08), a + .1, top + .07), (s * (half - .14), a + 1., top + .07), (s * (half - .14), a + 1., top - .01)], .012)


def _lid(rim, z):
    q, t = form.fill(form.wound(rim))
    return np.insert(q, 2, z, 1), t, np.tile((0., 0, 1), (len(q), 1)), q


def _bow(m, h, p):
    y = p.stem - .8
    z, top = float(deck_at(h, y)[0]), h.rail(p.stem)[1]
    with m.at(0, y, z):
        box(m, "chrome", (-.11, -.2, 0), (.11, .14, .025), .01, hide="b", tint=STEEL)
        with m.at(0, 0, .025):
            marine.pod(m, "chrome", [(0, .07, .07, 0, 2), (.06, .05, .05, 0, 2), (.1, .075, .075, 0, 2), (.16, .07, .07, 0, 2), (.17, .05, .05, 0, 2)], 14, tint="silver")
    end = p.loa / 2
    for s in (-1, 1):
        box(m, "chrome", (s * .075 - .006, p.stem - .45, top - .01), (s * .075 + .006, end - .04, top + .09), .004, tint=STEEL)
        marine.cleat(m, s * (float(inner(h, y, z)) - .12), y - .1, z, .26, 90), marine.cleat(m, s * (float(inner(h, p.foot + 1.6, 1.5)) - .1), p.foot + 1.6, float(deck_at(h, p.foot + 1.6)[0]), .22, 90)
    box(m, "chrome", (-.08, p.stem - .45, top + .035), (.08, end - .1, top + .047), .002, tint=STEEL), rod(m, "rubber", (-.07, end - .05, top + .04), (.07, end - .05, top + .04), .045, 12, tint=INK)
    marine_more.chain(m, [(0, y + .1, z + .14), (0, p.stem - .4, top + .07), (0, end - .35, top + .075)], .04, "silver")
    with m.at(0, end - .32, top + .06, tip=-6):          # a claw anchor drawn up into the roller
        box(m, "chrome", (-.018, -.5, 0), (.018, .22, .05), .006, tint=STEEL)
        for s in (-1, 1):
            m.both("chrome", np.array([[(0, .22, .04), (0, .02, -.2)], [(s * .17, .1, -.1), (s * .1, -.16, -.22)]]), tint=STEEL)


# what stands on them ------------------------------------------------------------------------------------------

def cockpit(m, h, p):
    """A sofa across the stern, a small table, cleats on both quarters, a shower and the post of the shore cable, a lifebuoy."""
    b, y = (p.gate - .07, p.stern + .22)
    right = b if not p.fly else .55
    form.settee(m, (right, y + .52), (-b, y + .52), p.sole, .52, p.pad, WHITE, .36, .43, pillows=((.3, p.accent), (right + b - .35, p.second)))
    z = h.rail(p.stern + .4)[1] + .035
    for s in (-1, 1):
        marine.cleat(m, s * (h.out(p.stern + .5, z - .1) - .035), p.stern + .5, z, .24, 90)
    x = -float(inner(h, p.aft - .45, p.sole + .4))
    with m.along((x + .01, p.aft - .75), (x + .01, p.aft - .1), p.sole):
        box(m, "gelcoat", (.05, -.04, .2), (.55, .0, .42), .01, hide="f", tint=WHITE)
        for v, tint in ((.15, INK), (.3, "#2c6fb0"), (.45, INK)):          # shore power, water, and the shower's head
            box(m, "plastic", (v - .04, -.052, .27), (v + .04, -.038, .35), .01, hide="f", tint=tint)
    zt = p.sole + .62                                           # the table folds down from the port bulwark
    xt = x + .02
    marine.slab(m, "teak", np.array([(xt, p.aft - 1.65), (xt + .5, p.aft - 1.6), (xt + .5, p.aft - .95), (xt, p.aft - .9)]), zt, .03, .008)
    marine.pipe(m, [(xt + .4, p.aft - 1.28, zt - .03), (xt + .02, p.aft - 1.28, p.sole + .25)], .012)
    saloon.mug(m, xt + .3, p.aft - 1.2, zt, p.accent)


def rails(m, h, p):
    """A rail of steel round her bow from where the side deck climbs, and a flagstaff without a flag's nation: a pennant in her own colours."""
    way = hulls.loop(h, -.035, .05)
    stem = int(np.argmax(way[:, 1]))
    start = int(np.argmax(way[:, 1] > p.door[1] + .3))
    marine.railing(m, way[start:2 * stem - start + 1], .46 if not p.fly else .42, 1, 1.45, .013, out=-.02)
    y, x = p.stern + .3, -float(h.out(p.stern + .3, p.sole + .3)) + .035
    z = h.rail(y)[1] + .03
    rod(m, "chrome", (x, y, z), (x - .04, y - .22, z + 1.05), .012, 8, tint="silver")
    t = np.linspace(0, 1, 7)[:, None]
    a, b = np.array([x - .04, y - .215, z + 1.02]), np.array([x - .03, y - .16, z + .76])
    fly_ = (a + (b - a) * np.linspace(0, 1, 3)[:, None, None] * (1 - t * .9)) + t * (.05, -.5, -.18) + .03 * np.sin(t * 6) * (1, 0, 0)
    m.both("canvas", fly_, tint=p.accent)
