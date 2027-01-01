"""What shops sell. First the goods that rooms.row, rooms.shelves and shopfront.display(goods=...) know by name: bread, buns, cake for a bakery; magazine and pencils
beside rooms' book for a bookshop or a stationer; record; shoes for a cobbler; sunhat, necklace, watch, vase, radio for the rest. Then what stands about in such
shops and before their doors: steps of cloth in the window, sacks that show what is in them, bins of records, racks of papers, clothes on a rail, a glass counter, a freezer.

Goods stand on a shelf with their left end at x and their front to -y, and say how much room they took. What stands on a floor is at x, y, z with its front to +y.
Crates, baskets and heaps of fruit are in market, bottles and jars in rooms, a bar's in barroom.
"""
import copy
import math

import numpy as np

from shop.letters import flat, lay, moved, onto
from shop.mesh import Model
from shop.outline import circle
from shop.solids import beam, box, lathe, plate, rod, tube
from shop.stuffs import STUFFS

from . import cloth, household  # noqa: F401 (household brings the stuff foam)
from .fittings import loop
from .rooms import row
from .signs_more import notice, place
from .walls import aside

CRUST = ("#c08a4a", "#a9713a", "#d0a05c", "#96602c")
COVERS = ("coral", "navy", "mustard", "teal", "cream", "oxblood", "sky", "black", "orange", "seafoam")
LEATHER = ("#6b3f22", "#2a2220", "#8a5a34", "oxblood", "#c9a06a", "white", "navy")
CLOTHS = ("coral", "aqua", "butter", "white", "sky", "orange", "navy", "seafoam", "conch")


# goods on a shelf ---------------------------------------------------------------------------------------------

def bread(m, x, y, z, high=.28, seg=0):
    """A loaf, long, oval or round. 50 triangles."""
    w, r = m.pick(((.38, .045), (.26, .07), (.24, .075), (.2, .09)))
    with m.at(x + w / 2, y, z + r * .78, lean=90, turn=m.rnd(-14, 14)):
        lathe(m, "foam", [(0, -w / 2), (r * .72, -w * .42), (r, -w * .18), (r, w * .18), (r * .72, w * .42), (0, w / 2)], seg=6, limit=90, tint=m.pick(CRUST), vary=.08)
    return w + m.rnd(.01, .04)


def buns(m, x, y, z, high=.28, seg=0):
    """A tray of soft rolls in two rows. 150 triangles."""
    w, d = .4, .24
    box(m, "steel", (x, y - d / 2 - .01, z), (x + w, y + d / 2, z + .018), bevel=0, hide="b", tint="silver")
    u, v = np.meshgrid(np.arange(13), np.arange(7))
    at = lambda k: k // 3 + np.array([0, .2, .8])[k % 3]                                                     # they swell, and press against one another
    p = np.stack([x + .01 + (w - .02) * at(u) / 4, y - d / 2 + (d - .01) * at(v) / 2, z + .014 + .05 * (u % 3 > 0) * (v % 3 > 0)], -1)
    m.grid("foam", p, tint=m.pick(CRUST), vary=.12)
    return w + m.rnd(.02, .05)


def cake(m, x, y, z, high=.28, seg=0):
    """A cake on a foot, iced. 110 triangles."""
    r, (side, ice) = .13, m.pick((("umber", "white"), ("#d9a860", "conch"), ("cream", "#5a3220"), ("#7a4526", "cream"), ("#d9a860", "white")))
    lathe(m, "smooth", [(r * .55, 0), (.018, .03), (.018, .1), (r, .114), (0, .118)], x + r, y, z, 8, limit=50, tint="white")
    lathe(m, "foam", [(r * .84, .113), (r * .84, .185)], x + r, y, z, 8, tint=side), lathe(m, "smooth", [(r * .83, .168), (r * .88, .172), (r * .84, .2), (0, .208)], x + r, y, z, 8, limit=60, tint=ice)
    return 2 * r + m.rnd(.02, .06)


def record(m, x, y, z, high=.31, seg=0):
    """A record in its sleeve leaning back, a picture of three shapes on it. 20 triangles."""
    w, (ground, one, two) = min(high, .31), m.pick(((0, 2, 4), (1, 8, 9), (3, 4, 0), (5, 6, 2), (7, 8, 4), (4, 1, 0), (9, 5, 7)))
    with m.at(x + w / 2, y - .04, z, tip=-13):
        box(m, "smooth", (-w / 2, 0, 0), (w / 2, .005, w), bevel=0, hide="b", tint=COVERS[ground])
        if m.chance(.5):
            disc = circle(w * m.rnd(.22, .36), 8, m.rnd(-.03, .03), w * .46)
            m.put("smooth", [(a, -.002, b) for a, b in disc], [(0, k, k + 1) for k in range(1, 7)], np.repeat([(0, -1., 0)], 8, 0), tint=COVERS[one])
        else:
            m.quads("smooth", [[(-w / 2, -.002, w * a), (w / 2, -.002, w * b), (w / 2, -.002, w * (b + .2)), (-w / 2, -.002, w * (a + .2))] for a, b in ((.08, .3), (.36, .5))], tint=COVERS[one])
        far = w * m.rnd(-.1, .42)
        m.quads("smooth", [[(-w * .42, -.0035, w * .86), (far, -.0035, w * .86), (far, -.0035, w * .94), (-w * .42, -.0035, w * .94)]], tint=COVERS[two])
    return w + m.rnd(.015, .04)


def magazine(m, x, y, z, high=.28, seg=0):
    """A magazine leaning back: its title, a picture. 8 triangles."""
    w, h = .2, min(high, .275)
    with m.at(x + w / 2, y - .03, z, tip=-15, lean=m.rnd(-2, 2)):
        _cover(m, w, h), m.quads("smooth", [[(w / 2, 0, 0), (-w / 2, 0, 0), (-w / 2, 0, h), (w / 2, 0, h)]], tint="bone")
    return w + m.rnd(.01, .03)


def _cover(m, w, h, y=0.):
    """The front page of something: paper, a band with the title, a picture."""
    paper, title, picture = m.pick(("cream", "white", "red", "yellow", "aqua", "pink", "cream")), m.pick(("black", "navy", "oxblood", "bottle")), m.pick(COVERS)
    right, low = m.rnd(.02, .42) * w, m.rnd(.06, .3) * h
    for out, rect, tint in ((0, (-w / 2, 0, w / 2, h), paper), (.002, (-w * .43, h * .76, w * .43, h * .94), title), (.002, (-w * .43, low, right, h * .68), picture)):
        m.quads("smooth", [[(rect[a], y - out, rect[b]) for a, b in ((0, 1), (2, 1), (2, 3), (0, 3))]], tint=tint)


def shoes(m, x, y, z, high=.28, seg=0):
    """A pair of shoes, one before the other. 180 triangles."""
    tint, heel, sole = m.pick(LEATHER), m.pick((.012, .012, .03, .055)), m.pick(("#1d1b1a", "#1d1b1a", "#b98a54"))
    for k in (0, 1):
        with m.at(x + .145 + .02 * k, y - .055 + .11 * k, z, turn=m.rnd(-7, 7)):
            shoe(m, tint, heel, sole)
    return .31 + m.rnd(.01, .06)


def shoe(m, tint="#6b3f22", heel=.012, sole="#1d1b1a", long=.27):
    """One shoe about the frame's origin, its toe to +x. 100 triangles."""
    at, tall, wide = np.array([-.5, -.5, -.46, -.2, .08, .3, .5, .5]) * long, np.array([.001, .05, .068, .062, .052, .036, .014, .001]), np.array([.001, .018, .034, .034, .042, .046, .02, .001])
    foot, a = .01 + heel * np.array([1, 1, 1, .6, .1, 0, 0, 0]), np.linspace(math.pi, 0, 5)
    m.grid("gloss", np.stack([np.broadcast_to(at[:, None], (8, 5)), wide[:, None] * np.cos(a), foot[:, None] + tall[:, None] * np.sin(a) ** .7], -1)[::-1], tint=tint)
    m.quads("canvas", [[(at[2] + .006, -.02, foot[2] + .069), (at[3], -.02, foot[3] + .063), (at[3], .02, foot[3] + .063), (at[2] + .006, .02, foot[2] + .069)]], tint="#2a211c")
    left, right = (np.stack([at[1:-1], s * (wide[1:-1] + .004), foot[1:-1] - .01], -1) for s in (1, -1))
    rim = np.concatenate([right, left[::-1], right[:1]])
    m.grid("rubber", [rim, rim + (0, 0, .012)], tint=sole), m.grid("rubber", [left, right], tint=sole), m.grid("rubber", [right + (0, 0, .0115), left + (0, 0, .0115)], tint=sole)
    if heel > .02:
        box(m, "rubber", (at[0], -.028, 0), (at[0] + .06, .028, foot[0] - .006), bevel=0, hide="tb", tint=sole)


def sunhat(m, x, y, z, high=.28, seg=0):
    """A straw hat on a stand, its crown to the street. 80 triangles."""
    r, up = m.rnd(.14, .165), high * m.rnd(.45, 1.)
    beam(m, "gloss", (x + r, y, z), (x + r, y, z + up), .02, .02, bevel=0, end="none", tint="white")
    m.quads("gloss", [[(x + r + a, y + b, z + up) for a, b in ((-.01, -.01), (.01, -.01), (.01, .01), (-.01, .01))]], tint="white")
    with m.at(x + r, y, z + up, tip=m.rnd(24, 44), lean=m.rnd(-9, 9)):
        lathe(m, "canvas", [(r, 0), (r * .57, .014), (r * .5, .09), (0, .102)], seg=10, limit=50, tint=m.pick(("#ecd9a4", "#f3ead2", "#dcc08a", "#e9dcc0")), vary=.05)
        lathe(m, "canvas", [(r * .59, .016), (r * .565, .044)], seg=10, tint=m.pick(("navy", "coral", "teal", "oxblood", "white")))
    return 2 * r + m.rnd(.02, .09)


def necklace(m, x, y, z, high=.28, seg=0):
    """Neck and shoulders of velvet with a chain round them and a stone on it. 70 triangles."""
    mid, turns, tint = x + .13, np.radians((-84, -50, 0, 50, 84)), m.pick(("cream", "bone", "#a8606a", "#3a3340"))
    net = np.array([[(mid + w * math.sin(a), y + .03 - b * math.cos(a), z + high * h) for a in turns]
                    for w, h, b in ((.075, 0, .05), (.118, .16, .07), (.12, .42, .064), (.066, .58, .05), (.04, .7, .04), (.038, .97, .036))])
    m.grid("canvas", net, tint=tint), m.put("canvas", net[-1], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], tint=tint)
    low = (mid, y - .042, z + high * .26)
    for s in (-1, 1):
        with aside(m):
            beam(m, "brass", (mid + s * .046, y - .008, z + high * .68), low, .01, .006, up=(0, -1, 0), bevel=0, tint="gold")
        m.slide(), m.dice.normal(0, 1, 4)          # the throws of one that is open at its ends, as they were at first: what a model draws after it stays as it was
    box(m, "brass", (mid - .018, low[1] - .012, low[2] - .034), (mid + .018, low[1] + .012, low[2] + .004), bevel=0, hide="f", tint=m.pick(("gold", "gold", "#7fb8c9", "#b8463a")))
    return .28 + m.rnd(.02, .1)


def watch(m, x, y, z, high=.28, seg=0):
    """A watch in its open case. 28 triangles."""
    w = m.rnd(.11, .15)
    box(m, "smooth", (x, y - .06, z), (x + w, y + .05, z + .045), bevel=0, hide="b", tint=m.pick(("navy", "oxblood", "bottle", "umber")))
    lid = [(x, y + .03, z + .045), (x + w, y + .03, z + .045), (x + w, y + .055, z + .15), (x, y + .055, z + .15)]
    m.quads("smooth", [lid], tint="cream"), m.quads("smooth", [lid[::-1]], tint="umber")
    for r, out, stuff, paint in ((.038, .0012, "brass", "gold"), (.029, .0024, "smooth", "white")):             # flat on the lid, which leans back
        m.put(stuff, [(p, y + .03 - out + (q - z - .045) * .238, q) for p, q in circle(r, 9, x + w / 2, z + .098)], [(0, k, k + 1) for k in range(1, 8)], np.repeat([(0, -.973, .231)], 9, 0), tint=paint)
    return w + m.rnd(.02, .09)


def pencils(m, x, y, z, high=.28, seg=0):
    """A pot of pencils. 75 triangles."""
    lathe(m, "smooth", [(.036, 0), (.04, .1), (.034, .1), (0, .07)], x + .04, y, z, 7, limit=50, tint=m.pick(COVERS))
    for k in range(5):
        a = k * 2.5 + m.rnd(0, 1)
        rod(m, "smooth", (x + .04, y, z + .07), (x + .04 + .05 * math.cos(a), y + .05 * math.sin(a), z + m.rnd(.16, .2)), .0045, 3, tint=m.pick(("red", "yellow", "navy", "green", "orange")))
    return .08 + m.rnd(.02, .06)


def vase(m, x, y, z, high=.28, seg=0):
    """A vase with a coloured band. 60 triangles."""
    r, h, (tint, band) = m.rnd(.045, .07), high * m.rnd(.55, 1.), m.pick((("white", "royal"), ("teal", "cream"), ("cream", "oxblood"), ("#8a4b2a", "#e6c58f"), ("aqua", "coral")))
    shape = [(.6, 0), (1., .35), (.95, .55), (.4, .84), (.55, 1.)]
    for part, paint in ((shape[:2], tint), (shape[1:3], band), (shape[2:], tint)):
        lathe(m, "smooth", [(r * a, h * b) for a, b in part], x + r, y, z, 7, limit=80, tint=paint)
    lathe(m, "smooth", [(r * .55, h), (0, h * .9)], x + r, y, z, 7, tint="#2a2522")
    return 2 * r + m.rnd(.02, .08)


def radio(m, x, y, z, high=.28, seg=0):
    """An old radio: cloth over its loudspeaker, a dial, two knobs. 80 triangles."""
    w, h = m.rnd(.24, .34), m.rnd(.15, .2)
    box(m, "smooth", (x, y - .07, z), (x + w, y + .06, z + h), bevel=.012, cut=9, hide="b", tint=m.pick(("cream", "#7a4526", "coral", "teal", "#2b2a2c")))
    m.quads("canvas", [[(x + .02, y - .0715, z + .025), (x + w * .56, y - .0715, z + .025), (x + w * .56, y - .0715, z + h - .025), (x + .02, y - .0715, z + h - .025)]], tint="#c9b184")
    m.quads("smooth", [[(x + w * .62, y - .0715, z + h * .55), (x + w - .02, y - .0715, z + h * .55), (x + w - .02, y - .0715, z + h - .025), (x + w * .62, y - .0715, z + h - .025)]], tint="white")
    for u in (.68, .88):
        with m.at(x + w * u, y - .07, z + h * .3, tip=90):
            lathe(m, "smooth", [(.018, 0), (.016, .014), (0, .016)], seg=6, limit=50, tint="bone")
    return w + m.rnd(.02, .07)


GOODS = dict(bread=bread, buns=buns, cake=cake, record=record, magazine=magazine, shoes=shoes, sunhat=sunhat, necklace=necklace, watch=watch, pencils=pencils, vase=vase, radio=radio)
ROOM = dict(bread=.38, buns=.41, cake=.27, record=.31, magazine=.2, shoes=.31, sunhat=.33, necklace=.27, watch=.15, pencils=.1, vase=.14, radio=.34)     # the last one in a row needs so much


def stood(m, thing, x, x1, y, z, high, seg):
    """One thing in a row that ends at x1. What would hang over the end is made narrower; where less than six tenths of it has room it is left out, but its dice are
    thrown all the same, or everything drawn after it would change."""
    if x < x1 - .5:
        return thing(m, x, y, z, high, seg)
    trial, old = Model("trial"), (m.turned, m.moved)
    trial.dice = copy.deepcopy(m.dice)
    thing(trial, x, y, z, high, seg)
    share = (x1 - x) / max(trial.bounds()[1][0] - x, 1e-6)
    if share < .6:
        trial.dice = m.dice
        return thing(trial, x, y, z, high, seg)
    if share < 1:
        m.turned, m.moved = m.turned @ np.diag([share, 1., 1.]), m.turned @ np.array([x - x * share, 0, 0]) + m.moved
    try:
        return thing(m, x, y, z, high, seg)
    finally:
        m.turned, m.moved = old


def tiers(m, x0=-1., x1=1., z=0., rows=((("necklace",), .28, .2), (("watch",), .2, .1)), y=.2, tint="oxblood", drape=None):
    """Steps covered in cloth behind the glass of a shop window, in a wall's frame, goods along each: rows are (kinds as in rooms.row, how high, how often one is
    missing), the lowest first. Each is .15 deep, .12 higher than the last. drape hangs a curtain of that colour behind them. The goods and 10 triangles a step."""
    for k, (kinds, high, gaps) in enumerate(rows):
        near, top = y + .15 * k, z + .12 * (k + 1)
        box(m, "canvas", (x0, near, z + .12 * k), (x1, y + .15 * len(rows), top), bevel=0, hide="bf", cut=2., tint=tint)
        row(m, x0 + .07, x1 - .05, near + .08, top, kinds, high, gaps=gaps)
    if drape:
        xs, back = np.linspace(x0, x1, max(9, round((x1 - x0) / .11))), y + .15 * len(rows) + .03
        m.grid("canvas", np.array([[(u, back - .02 * (k % 2), v) for k, u in enumerate(xs)] for v in (z, z + .9)]), tint=drape)
        rod(m, "brass", (x0, back - .02, z + .905), (x1, back - .02, z + .905), .012, 5, tint="gold")


# on the floor of a shop, or before its door -----------------------------------------------------------------------

def sacks(m, x=0., y=0., z=0., turn=0., fill=("#6b4527", "#f1ead8", "#b0762a"), gap=.48, tint="#b39a6b"):
    """Open sacks side by side along x, their tops rolled down to show what is in them: coffee, flour, beans, rice, each a paint in fill. 150 triangles each."""
    with m.at(x, y, z, turn):
        for k, paint in enumerate(fill):
            r, h = m.rnd(.2, .23), m.rnd(.4, .52)
            with m.at((k - (len(fill) - 1) / 2) * gap, m.rnd(-.04, .04), 0, turn=m.rnd(0, 90)):
                lathe(m, "canvas", [(a * r, b * h) for a, b in ((.84, 0), (1.08, .2), (1.08, .6), (.98, .84), (1.16, .88), (1.2, .96), (1.06, 1.), (.9, .9))], seg=9, limit=60, tint=tint, vary=.06)
                lathe(m, "sand", [(r * .97, h * .92), (r * .6, h * 1.05), (0, h * 1.16)], seg=9, limit=80, tint=paint)


def bread_basket(m, x=0., y=0., z=0., turn=0., n=6, tint="#d9b07a"):
    """A tall basket of long loaves. 70 triangles and 35 a loaf."""
    with m.at(x, y, z, turn):
        lathe(m, "wicker", [(.16, 0), (.21, .4), (.23, .42)], seg=10, limit=60, tint=tint), lathe(m, "wicker", [(.23, .42), (.19, .4), (.15, .1)], seg=10, limit=60, tint=tint)
        for k in range(n):
            a, far = 2 * math.pi * k / max(n - 1, 1), .09 * (k < n - 1)
            foot, head = np.array([far * math.cos(a), far * math.sin(a), .1]), np.array([(far * 1.6) * math.cos(a), (far * 1.5) * math.sin(a), m.rnd(.66, .84)])
            tube(m, "foam", [foot, foot + (head - foot) * .9, head], np.array([.045, .043, .018]), 6, tint=m.pick(CRUST), vary=.08)


def _wood(what, paint):
    """What a piece is made of and its paint. Somebody who names a paint first means painted wood."""
    return (what, paint) if what in STUFFS else ("gloss", what)


def record_bins(m, x=0., y=0., z=0., turn=0., n=3, high=.72, tint="varnish", paint=None, full=.8):
    """A table with n boxes of records on it that one flicks through, .36 wide each, more of them underneath. 140 triangles a box.
    tint is its timber, any stuff, which paint colours; a paint alone will do as well."""
    half, (tint, paint) = n * .18, _wood(tint, paint)
    with m.at(x, y, z, turn + 180):
        for s in (-1, 1):
            box(m, tint, (s * half - .015, -.24, 0), (s * half + .015, .24, high + .12), bevel=.004, cut=9, hide="b", tint=paint)
        for foot, near, back in ((high, -.24, .24), (.12, -.2, .24)):
            box(m, tint, (.015 - half, near, foot - .03), (half - .015, back, foot), bevel=0, hide="lr", tint=paint)
            for k in range(n):
                _sleeves(m, (k - (n - 1) / 2) * .36, near + .04, foot, full)
        for k in range(n + 1):
            u, soft = .36 * k - half, 0 < k < n
            box(m, tint, (u - .008, -.24, high), (u + .008, .24, high + .12), bevel=0, hide="b", tint=paint) if soft else None
        box(m, tint, (.015 - half, -.255, high - .03), (half - .015, -.24, high + .12), bevel=.004, cut=9, hide="", tint=paint)


def _sleeves(m, x, y, z, full):
    """Records standing one behind the other: the first shows its picture, the rest their edges."""
    at = np.arange(0, .34 * full, .035)
    record(m, x - .155, y + .05, z + .01)
    for k, v in enumerate(at):
        h = .3 + m.rnd(-.012, .012)
        m.quads("smooth", [[(x - .15, y + .035 + v + .066, z + h - .004), (x + .15, y + .035 + v + .066, z + h - .004), (x + .15, y + .066 + v + .066, z + h), (x - .15, y + .066 + v + .066, z + h)]], tint=m.pick(COVERS))
    far = y + .13 + at[-1]
    box(m, "smooth", (x - .15, y + .1, z), (x + .15, far, z + .285), bevel=0, hide="b", tint="bone")


def news_rack(m, x=0., y=0., z=0., turn=0., w=1.2, high=1.45, rows=3, tint="varnish", paint=None):
    """Papers and magazines on sloping shelves, its back to a wall. 20 triangles a shelf and 6 a paper. tint and paint as for record_bins."""
    (tint, paint), lean = _wood(tint, paint), min(.1, .2 / max(rows - 1, 1))
    with m.at(x, y, z, turn + 180):
        for s in (-1, 1):
            box(m, tint, (s * w / 2 - .02, -.22, 0), (s * w / 2 + .02, .2, high), bevel=.004, cut=9, hide="b", tint=paint)
        box(m, tint, (.02 - w / 2, .18, .1), (w / 2 - .02, .196, high - .004), bevel=0, hide="lr", tint=paint)
        for r in range(rows):
            foot, near = .22 + (high - .3) * r / rows, -.174 + lean * r
            box(m, tint, (-w / 2 + .02, near - .03, foot - .025), (w / 2 - .02, .18, foot), bevel=0, hide="flr", tint=paint)
            box(m, tint, (-w / 2 + .02, near - .045, foot - .025), (w / 2 - .02, near - .03, foot + .05), bevel=0, hide="lr", tint=paint)
            n = max(2, round((w - .04) / .235))
            for k in range(n):
                with m.at(-w / 2 + .02 + (w - .04) * (k + .5) / n, near - .02, foot + .004, tip=-18, lean=m.rnd(-2, 2)):
                    _cover(m, .2, min(.29, (high - .3) / rows - .03))


def postcards(m, x=0., z=1.2, w=.5, rows=3, y=0., pieces=("poster_regatta", "poster_marlin", "map", "poster_music", "poster_crab", "lost_parrot")):
    """A wire rack of cards on a wall, in its frame: small copies of pieces of the signs picture. 80 triangles."""
    for s in (-1, 1):
        rod(m, "steel", (x + s * w / 2, y - .02, z), (x + s * w / 2, y - .02, z + rows * .3), .006, 4, tint="white")
    for r in range(rows):
        beam(m, "steel", (x - w / 2, y - .05, z + r * .3 + .03), (x + w / 2, y - .05, z + r * .3 + .03), .012, .02, bevel=0, tint="white")
        for c in range(3):
            notice(m, pieces[(r * 3 + c * 2) % len(pieces)], x + (c - 1) * w / 3.1, z + r * .3 + .16, .13, hold="stuck", lean=m.rnd(-2, 2), y=y - .028 - .004 * c)


def clothes_rail(m, x=0., y=0., z=0., turn=0., long=1.4, kind="shirt", tints=CLOTHS, gap=.12):
    """A rail on two feet with clothes on hangers, kind shirt or dress. 90 triangles and 50 each."""
    with m.at(x, y, z, turn):
        for s in (-1, 1):
            rod(m, "chrome", (s * long / 2, -.25, .018), (s * long / 2, .25, .018), .016, 6, tint="silver"), rod(m, "chrome", (s * long / 2, 0, .02), (s * long / 2, 0, 1.5), .014, 6, end="none", tint="silver")
        rod(m, "chrome", (-long / 2 - .03, 0, 1.5), (long / 2 + .03, 0, 1.5), .014, 6, tint="silver")
        for u in np.arange(.1 - long / 2, long / 2 - .05, gap):
            with m.at(u, 0, 1.46, turn=90 + m.rnd(-9, 9)):
                _on_hanger(m, m.pick(tints), m.rnd(.66, .8) + .35 * (kind == "dress"), .19 + .08 * (kind == "dress"))


def _on_hanger(m, tint, long, hem):
    """A shirt as it hangs on a rail, one sees it from its side: a flat shape a hand thick, and the hook."""
    half = [(hem, -long), (.2, -.3), (.27, -.43), (.33, -.37), (.2, -.09), (.05, -.02)]
    plate(m, "canvas", half + [(-u, v) for u, v in half[::-1]], .045, y=-.0225, back=True, tint=tint, vary=.05)
    rod(m, "chrome", (0, 0, -.03), (0, 0, .05), .003, 3, end="none", tint="silver")


def cloth_bolts(m, x=0., y=0., z=0., turn=0., tints=CLOTHS, high=.95, stuff="varnish"):
    """Rolls of cloth on end in a box, one for each of tints. 25 triangles each and 40 the box."""
    long = len(tints) * .125 + .05
    with m.at(x, y, z, turn):
        box(m, stuff, (-long / 2, -.17, 0), (long / 2, .17, .3), bevel=.008, hide="bt")
        a, b = long / 2 - .008, .162
        m.quads(stuff, [[(-a, -b, .3), (a, -b, .3), (a, b, .3), (-a, b, .3)]], tint="#3a2a1e")
        for k, paint in enumerate(tints):
            with m.at(.09 + k * .125 - long / 2, m.rnd(-.07, .07), .04, lean=m.rnd(-4, 4), tip=m.rnd(-5, 5)):
                rod(m, "canvas", (0, 0, .15), (0, 0, high * m.rnd(.82, 1.08)), m.rnd(.045, .058), 7, tint=paint)


def freezer(m, x=0., y=0., z=0., turn=0., w=1.25, piece="ice_ad", tint="white", lid="#9fc4cf"):
    """A chest freezer with sliding lids of glass and a piece of the signs picture on its front, or none. 90 triangles."""
    with m.at(x, y, z, turn + 180):
        box(m, "gloss", (-w / 2, -.31, .05), (w / 2, .31, .83), bevel=.03, cut=9, tint=tint), box(m, "plastic", (.04 - w / 2, -.28, 0), (w / 2 - .04, .28, .05), bevel=0, hide="bt", tint="charcoal")
        for s, up in ((-1, .842), (1, .85)):
            box(m, "gloss", (min(s * w / 2 * .93, -s * .02), -.27, .82), (max(s * w / 2 * .93, -s * .02), .27, up), bevel=0, hide="b", tint=lid)
            box(m, "plastic", (s * .1 - .05, -.285, up - .01), (s * .1 + .05, -.262, up + .012), bevel=0, hide="b", tint="charcoal")
        if piece:
            _, wide, tall, _ = place(piece)
            notice(m, piece, 0, .45, min(w * .86, .66 * wide / tall), hold="stuck", y=-.311)


def jersey(m, number="10", x=0., y=0., z=2., turn=0., tint="teal", ink="white", high=.25, take=None):
    """A team shirt pegged by its shoulders to a line at x, y, z, across x, its number on both sides and in its folds, or none. 290 triangles."""
    net = [[(-.3, v), (.3, v)] for v in np.arange(-.44, -.2, .06)] + [[(u, -.5), (u, -.18)] for u in (-.15, -.09, -.03, 0, .03, .09, .15)]            # lines a fold apart
    with m.at(x, y, z, turn):
        for u in cloth.garment(m, "shirt", "tee", tint, int(m.dice.integers(3)) if take is None else take):
            box(m, "bare", (u - .007, -.014, -.075), (u + .007, .014, .03), bevel=0, tint="#d8b98a")
        for side in (0, 180):
            with m.at(turn=side):
                flat(m, "paint", [(ink, moved(lay(str(number), "block", high, fine=.06), 0, -.34))], cuts=net, over=onto(m, .0045, .2, .4)) if number else None


def necklaces(m, a=(-.5, 0., 1.5), b=(.5, 0., 1.5), n=5, tints=("#f6efe4", "coral", "#f2c4ba", "#2b2a30"), long=.38, stick="bare"):
    """Strings of beads, one with a shell in every other, on a stick from a to b. 80 triangles each. stick=None hangs them from whatever is there."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if stick:
        rod(m, stick, a, b, .011, 5)
    way = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
    for k, t in enumerate((np.arange(n) + .5) / n):
        v, drop = np.linspace(0, math.pi, 13), long * m.rnd(.78, 1.15)
        line = np.stack([.05 * np.cos(v) * (1 + .35 * np.sin(v)), .012 * np.cos(v), .012 - drop * np.sin(v) ** .8], -1)
        with m.at(*(a + (b - a) * t), turn=way):
            tube(m, "gloss", line, .006 + .008 * (np.arange(13) % 2), 3, end="none", tint=tints[k % len(tints)])
            if k % 2 == 0:
                lathe(m, "gloss", [(0, -.05), (.02, -.02), (.008, 0)], 0, 0, .01 - drop, 5, limit=90, tint="#f2a79c")


def bale(m, x=0., y=0., z=0., turn=0., w=.76, d=.5, t=.45, mark=None, up=False, tint="#b99a67"):
    """Something sewn into sacking with two ropes round it: leaf, coffee, sponges; up=True on end. 290 triangles, mark (the number of its lot) 10 a figure."""
    s, fat = (np.array(v)[:, None] for v in ((-1, -1, -.92, 0, .92, 1, 1), (0, .86, 1, 1.03, 1, .86, 0)))
    a = np.linspace(0, 2 * math.pi, 13)[None]
    across, high = (np.sign(np.round(v, 6)) * np.abs(v) ** .42 for v in (np.cos(a), np.sin(a)))
    net = np.stack([s * w / 2 * np.ones(13), fat * d / 2 * across, t / 2 + fat * t / 2 * high], -1)
    with m.at(x, y, z, turn), m.at(0, 0, w / 2 if up else 0, lean=90 if up else 0), m.at(0, 0, -t / 2 if up else 0):
        cloth.sheet(m, net[:, ::-1], "burlap", tint, stuff=cloth.SACK, fold=.1, vary=.1)
        for q in (-.24, .23):
            loop(m, "rope", np.stack([np.full(13, q * w), 1.045 * d / 2 * across[0], t / 2 + 1.045 * t / 2 * high[0]], -1), .011, 3)
        if mark:
            flat(m, "paint", [("#2c2a28", moved(lay(mark, "stencil", fit=(w * .42, t * .34), fine=.06), 0, t / 2))], -d / 2 * 1.03 - .004)


def barber_chair(m, x=0., y=0., z=0., turn=0., tint="oxblood", metal="chrome", trim="cream"):
    """A barber's chair from the time when they were cast: enamel arms, a footrest, a lever, a rest for the head, turned to +y. 650 triangles."""
    with m.at(x, y, z, turn):
        lathe(m, metal, [(.31, 0), (.31, .035), (.2, .07), (.085, .1), (.075, .36), (.13, .4)], seg=12, limit=40)
        box(m, "gloss", (-.27, -.26, .4), (.27, .27, .47), .015, 9., tint=trim), box(m, "smooth", (-.25, -.24, .47), (.25, .29, .58), .035, 9., tint=tint)
        for s in (-1, 1):
            box(m, "gloss", (s * .3 - .035, -.24, .44), (s * .3 + .035, .25, .7), .02, 9., tint=trim), box(m, "smooth", (s * .3 - .045, -.2, .7), (s * .3 + .045, .28, .745), .015, 9., "b", tint=tint)
        with m.at(0, -.24, .56, tip=-14):
            box(m, "smooth", (-.24, -.1, 0), (.24, .02, .62), .035, 9., tint=tint), box(m, "gloss", (-.2, -.125, .05), (.2, -.1, .58), .01, 9., "f", tint=trim)
            for s in (-1, 1):
                rod(m, metal, (s * .07, -.03, .6), (s * .07, -.03, .74), .009, 5, end="none")
            box(m, "smooth", (-.13, -.075, .72), (.13, .02, .85), .03, 9., tint=tint)
        for s in (-1, 1):
            tube(m, metal, [(s * .17, .2, .42), (s * .17, .42, .3), (s * .17, .56, .17)], .014, 5)
        box(m, metal, (-.22, .46, .15), (.22, .7, .175), .006, 9.), rod(m, metal, (.1, -.1, .32), (.34, -.22, .42), .011, 5), lathe(m, "gloss", [(0, 0), (.02, .015), (0, .045)], .345, -.222, .41, 6, limit=90, tint="black")


def _glass_floor(m, a, near, z, cloth):
    """A glass floor of a show case; one that is looked up at has a cloth under what stands on it."""
    m.quads("glass", [[(-a + .01, -near + .1, z), (a - .01, -near + .1, z), (a - .01, near - .03, z), (-a + .01, near - .03, z)]], tint=(.6, .7, .7), fade=.25)
    beam(m, "glass", (-a + .01, -near + .1, z - .003), (a - .01, -near + .1, z - .003), .003, .006, bevel=0, end="none", tint=(.5, .75, .7), fade=.8)
    if z > .95:
        box(m, "canvas", (-a + .03, -near + .13, z - .005), (a - .03, near - .05, z - .002), 0, tint=cloth)


def show_case(m, x=0., y=0., z=0., turn=0., w=1.4, d=.5, high=1.02, rows=((("necklace",), .2), (("watch",), .12)), tint=None, stuff="varnish", metal="brass", low=.4, cloth="cream", lit=True):
    """A glass counter with its front to +y, for a jeweller, a baker, a museum: wood up to low, glass above it in an edge of brass or chrome. 270 triangles and the goods. rows, from
    the bottom up: what stands on each floor (kinds as in rooms.row) and how high it is. cloth lies under the lowest row, and under any above .95 m; the back is a wooden flap for who sells."""
    a, near, edge = w / 2, d / 2, "gold" if metal == "brass" else "silver"
    with m.at(x, y, z, turn + 180):                                                         # from here on its front looks to -y, as goods do
        box(m, stuff, (-a + .04, -near + .05, 0), (a - .04, near - .02, .07), 0, hide="bt", tint="charcoal"), box(m, stuff, (-a, -near, .07), (a, near, low), .008, tint=tint)
        box(m, stuff, (-a, near - .02, low), (a, near, high - .012), 0, hide="b", tint=tint), box(m, "canvas", (-a + .015, -near + .015, low), (a - .015, near - .02, low + .006), 0, hide="bf", tint=cloth)
        glass = [[(-a, -near), (a, -near)], [(a, -near), (a, near - .02)], [(-a, near - .02), (-a, -near)]]
        m.quads("glass", [[(*p, low), (*q, low), (*q, high - .006), (*p, high - .006)] for p, q in glass] + [[(-a, -near, high), (a, -near, high), (a, near, high), (-a, near, high)]], tint=(.6, .7, .7), fade=.12)
        for s in (-1, 1):
            beam(m, metal, (s * (a - .006), -near + .006, low), (s * (a - .006), -near + .006, high), .016, .016, bevel=0, end="none", tint=edge), beam(m, metal, (s * (a - .006), -near + .014, high - .005), (s * (a - .006), near - .018, high - .005), .016, .016, bevel=0, end="none", tint=edge)
        for v, t in ((-near + .006, high - .005), (-near + .006, low + .006), (near - .01, high - .005)):
            beam(m, metal, (-a, v, t), (a, v, t), .016, .016, bevel=0, tint=edge)
        each = (high - low) / len(rows)
        for k, (kinds, tall) in enumerate(rows):
            shelf = low + .006 + each * k
            if k:
                _glass_floor(m, a, near, shelf, cloth)
            row(m, -a + .06, a - .05, .02 if k else -near * .35, shelf, kinds, tall, gaps=.12)
        if lit:
            box(m, "led", (-a + .05, -near + .016, high - .03), (a - .05, -near + .03, high - .014), 0, tint="#f2ead2")
