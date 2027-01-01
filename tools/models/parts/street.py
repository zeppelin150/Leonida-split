"""Along pavements and by back doors: wheeled bins, paper boxes, boards with names, cabinets of the telephone company, queue ropes; on the wall itself cash machines,
intercoms, brass plates, cameras, cases for posters, valves for the fire brigade, a builder's rubbish chute.

Things on a wall are in its own frame (m.along): x along, z up, the wall at y, outside is -y. Things on the ground stand at x, y, z with their front to +y.
What is written on them comes from whoever uses them. Screens and digits are of the stuff led: they shine, and cost the model none of its lamps.
"""
import math

import numpy as np

from pictures.signs import place
from shop.letters import flat, lay, moved
from shop.solids import beam, box, lathe, plate, rod, tube

from .fittings import bend, bolts, hang, hoop
from .lamps import glow
from .modern import bars
from .signs_more import notice
from .wear import band, stain

OUT, CLEAR = (0., -1., 0.), (.6, .7, .7)


def _words(m, text, x, z, wide, high, y, ink="white", font="heavy", stuff="paint", fine=.05):
    """Small print on a face at y, as large as fits. 17 triangles a letter."""
    if text:
        flat(m, stuff, [(ink, moved(lay(text, font, fit=(wide, high), fine=fine), x, z))], y)


# on the ground ------------------------------------------------------------------------------------------------

CORNERS = np.array([(1, .92, 1), (.82, 1, 1), (-.82, 1, 1), (-1, .92, 1), (-1, -.92, 1), (-.82, -1, 1), (.82, -1, 1), (1, -.92, 1)])


def wheelie_bin(m, x=0., y=0., z=0., turn=0., tint="#3b5a46", lid=None, ajar=4., number=None):
    """A bin on two wheels, a metre high: back doors, yards, the kerb on the right morning. ajar lifts its lid off what is in it, number is painted on its front.
    220 triangles."""
    shape, lid = ((.2, .22, .04, 0), (.27, .32, .9, .02), (.3, .35, .91, .02), (.3, .35, .97, .02), (.275, .325, .97, .02), (.265, .315, .92, .02)), lid or tint
    rows = [CORNERS * (w, d, v) + (0, at, 0) for w, d, v, at in shape]
    with m.at(x, y, z, turn):
        m.quads("plastic", [(a[k - 1], a[k], b[k], b[k - 1]) for a, b in zip(rows, rows[1:]) for k in range(8)], tint=tint)
        m.put("plastic", rows[-1], [(0, k, k + 1) for k in range(1, 7)], tint="#3c3a36")                             # what it is full of, in the shade
        with m.at(0, -.33, .965, tip=ajar):
            box(m, "plastic", (-.31, 0, 0), (.31, .72, .045), bevel=.015, cut=3., tint=lid), box(m, "plastic", (-.17, .7, .004), (.17, .76, .03), bevel=0, tint=lid)
        rod(m, "plastic", (-.25, -.37, .95), (.25, -.37, .95), .016, 5, tint=lid)
        for s in (-1, 1):
            rod(m, "rubber", (s * .24, -.24, .1), (s * .3, -.24, .1), .1, 9, tint="black")
        if number:
            with m.at(0, .299, .6, turn=180, tip=7.9):
                _words(m, number, 0, 0, .3, .14, -.004, "chalk")


def paper_box(m, x=0., y=0., z=0., turn=0., tint="magenta", title="NEWS", price="TWO COINS", ink="white", piece="newspaper", post=True):
    """A box that sells newspapers: a steel cabinet with today's behind glass in its door, a coin head unless price is None and the paper is free, on a post with a cast
    foot. piece is what lies in the window, of the signs picture. 390 triangles."""
    with m.at(x, y, z, turn=turn + 180):
        foot, top, w, d = .46 if post else .04, 1.08, .24, .2
        if post:
            lathe(m, "iron", [(.21, 0), (.21, .03), (.16, .06), (.07, .09), (.055, .47)], seg=10, tint=tint)
        box(m, "steel", (-w, -d, foot), (w, d, top), bevel=.02, tint=tint, vary=.03)
        line = [(-w - .006, top - .02), (w + .006, top - .02), (w + .006, top + .03), (w * .55, top + .16), (-w * .55, top + .16), (-w - .006, top + .03)]
        plate(m, "steel", line, 2 * d + .012, y=-d - .006, tint=tint)
        box(m, "steel", (.03 - w, -d - .014, foot + .05), (w - .03, -d, top - .09), bevel=.006, hide="f", tint=tint)
        notice(m, piece, 0, top - .26, .31, hold="stuck", lean=0., y=-d - .012)
        m.quads("glass", [[(-.17, -d - .019, top - .47), (.17, -d - .019, top - .47), (.17, -d - .019, top - .12), (-.17, -d - .019, top - .12)]], tint=CLEAR, fade=.2)
        _words(m, title, -.05 * bool(price), top + .065, .3, .07, -d - .01, ink, stuff="steel"), _words(m, price or "FREE", 0, top - .52, .26, .045, -d - .018, ink, stuff="steel")
        beam(m, "chrome", (-.11, -d - .035, top - .1), (.11, -d - .035, top - .1), .02, .03, up=OUT, bevel=0, tint="silver")
        if price:
            box(m, "chrome", (.125, -d - .03, top - .05), (.215, -d + .05, top + .13), bevel=.01, tint="silver")
        for _ in range(2):
            stain(m, "rustrun", m.rnd(-w, w) * .8, foot + m.rnd(.1, .3), .07, .2, .7, -d - .0155)


def name_board(m, names=("1  OFFICE", "2  CHANDLER", "3  CANTINA", "4  TO LET"), title="HARBOUR", x=0., y=0., z=0., turn=0., w=1.5, h=1.65, tint="#e6e2d6", post="bottle", ink="navy", back=None):
    """A board of slats between two posts, with a rounded head, a name on every slat: markets, harbours, hotels, churchyards. The title is in
    the paint of the posts; back is one line for its other side. 450 triangles and 17 a letter."""
    with m.at(x, y, z, turn + 180):
        for s in (-1, 1):
            box(m, "gloss", (s * (w / 2 + .05) - .05, -.05, -.2), (s * (w / 2 + .05) + .05, .05, .42 + h), bevel=.01, tint=post)
            lathe(m, "gloss", [(.04, 0), (.075, 0), (.075, .03), (.04, .05), (.055, .1), (0, .15)], s * (w / 2 + .05), 0, .42 + h, 8, tint=post)
        each = (h - .42) / len(names)
        for k, text in enumerate(names):
            low = .42 + (len(names) - 1 - k) * each
            box(m, "paint", (-w / 2, -.02, low + .012), (w / 2, .02, low + each - .006), bevel=.004, hide="lr", tint=tint, vary=.03)
            if text:
                _words(m, text, 0, low + each / 2, w - .24, each * .5, -.0235, ink, "block")
        shape = [(-w / 2, h), (w / 2, h), *[(w / 2 * math.cos(k * math.pi / 10), h + .17 + .24 * math.sin(k * math.pi / 10)) for k in range(11)]]
        plate(m, "paint", shape, .04, y=-.02, tint=tint, back=True), _words(m, title, 0, h + .2, w - .3, .14, -.0235, post, "slab", fine=.03)
        if back:
            with m.at(turn=180):
                _words(m, back, 0, .42 + each * len(names) / 2, w - .3, each * .7, -.0235, post, "slab", fine=.03)


def street_cabinet(m, x=0., y=0., z=0., turn=0., w=.84, d=.5, h=1.35, tint="#a9ada8", tags=2, age=.6):
    """A steel cabinet on its slab, of the telephone or the power company, its two doors to +y, with so many of the tags that people spray on them. 220 triangles."""
    a, b = w / 2, d / 2
    with m.at(x, y, z, turn + 180):
        box(m, "concrete", (-a - .08, -b - .08, -.1), (a + .08, b + .08, .07), bevel=.012, hide="b")
        box(m, "steel", (-a, -b, .07), (a, b, h), bevel=.012, hide="bt", tint=tint), box(m, "steel", (-a - .03, -b - .03, h - .02), (a + .03, b + .03, h + .05), bevel=.015, tint=tint)
        bars(m, "rubber", [(-.005, .12, .005, h - .06)], -b - .003, -b, "tb", tint="charcoal"), rod(m, "chrome", (.06, -b - .03, .75), (.06, -b - .03, .87), .008, 5, tint="silver")
        bars(m, "steel", [(s - .11, v, s + .11, v + .015) for s in (-a / 2, a / 2) for v in np.arange(4) * .045 + .2], -b - .008, -b, "b", tint="#8f938e")
        for piece, side, u, v, size in (("tag_a", 180, -.06, .8, .6), ("tag_c", 0, .1, .8, .5), ("tag_d", 180, .12, .5, .45))[:tags]:
            with m.at(turn=side):
                notice(m, piece, u, v, min(size, w * .8), "stuck", y=-b - .004)
        for side in (0, 180) if age else ():
            with m.at(turn=side):
                band(m, "splash", -a, a, .07, .35, age, y=-b - .0015)


def queue_rope(m, points=((-.8, 0, 0), (.8, 0, 0)), sag=.28, tint="#7a2230", metal="gold"):
    """Brass posts at points and a red rope between them that keeps nobody out: clubs, cinemas, banks. 90 triangles a post, 60 a rope."""
    for p in points:
        lathe(m, "brass", [(.16, 0), (.16, .02), (.04, .05), (.022, .09), (.022, .92), (.04, .95), (.036, 1.), (0, 1.03)], *p, 7, tint=metal)
    for a, b in zip(points, points[1:]):
        tube(m, "rope", hang(np.add(a, (0, 0, .9)), np.add(b, (0, 0, .9)), sag, 7), .022, 4, tint=tint, end="none")


# on a wall ----------------------------------------------------------------------------------------------------

def cash_machine(m, x=0., y=0., z=0., tint="teal", word="CAJERO 24 H", ink="white", screen="#9fd6ff", hood=True, lights=False):
    """A cash machine in a wall, about the middle of its foot on the ground: a steel face with screen, keys and slots under a sign. hood has a lamp under it, which only
    glows unless lights=True. 450 triangles and 17 a letter."""
    dark, slot = dict(hide="lrtb", tint="black"), lambda *q: (-q[0], q[1], q[0], q[2])
    with m.at(x, y, z):
        box(m, "chrome", (-.5, -.06, .55), (.5, .0, 2.06), bevel=.012, cut=3., hide="f", tint="silver")
        box(m, "gloss", (-.53, -.14, 2.05), (.53, .0, 2.42), bevel=.02, cut=3., tint=tint), _words(m, word, 0, 2.235, .9, .13, -.143, ink)
        if hood:
            stuff, paint = glow(lights, "white")
            m.quads(stuff, [[(-.4, -.07, 2.045), (.4, -.07, 2.045), (.4, -.12, 2.045), (-.4, -.12, 2.045)]], tint=paint)
        box(m, "plastic", (-.4, -.1, 1.02), (.4, -.05, 1.9), bevel=.01, cut=3., hide="f", tint="charcoal")
        bars(m, "led", [(-.27, 1.5, .12, 1.8)], -.103, -.1, "lrtb", tint=screen), bars(m, "paint", [(-.22, v, u, v + .018) for v, u in ((1.72, .05), (1.67, -.03), (1.59, .02))], -.106, -.1, "lrtb", tint="#1f4a66")
        bars(m, "plastic", [(c - .02, v, c + .02, v + .03) for c in (-.31, .16) for v in (1.53, 1.6, 1.67, 1.74)], -.112, -.1, "", tint="silver")
        bars(m, "plastic", [(.22, 1.66, .35, 1.69), (.22, 1.52, .35, 1.56)], -.106, -.1, **dark), bars(m, "led", [(.21, 1.63, .36, 1.645)], -.108, -.1, "lrtb", tint="#7dff9a")
        with m.at(0, -.1, 1.26, tip=-52):
            box(m, "chrome", (-.3, -.02, -.12), (.3, .1, .12), bevel=.006, hide="f", tint="silver")
            bars(m, "plastic", [(c - .022, v - .018, c + .022, v + .018) for c in (-.1, -.04, .02, .09) for v in (-.07, -.025, .02, .065)], -.028, -.02, "b", tint="chalk")
        bars(m, "plastic", [slot(.27, 1.08, 1.14)], -.108, -.1, "", tint="black"), box(m, "chrome", (-.34, -.26, .98), (.34, -.06, 1.01), bevel=.006, tint="silver")
        bars(m, "paint", [slot(.07, .7, .705)], -.0615, -.06, **dark)


def intercom(m, x=0., y=0., z=1.35, slot=True, metal="chrome", tint="silver"):
    """A plate beside a door with a grille to speak into, a lens and a button, and a slot for letters under it. 70 triangles, 20 of them for the slot."""
    bars(m, metal, [(x - .08, z - .15, x + .08, z + .15)], y - .018, y, tint=tint), bars(m, "paint", [(x - .045, z - .03 - k * .018, x + .045, z - .022 - k * .018) for k in range(5)], y - .0195, y, "lrtb", tint="black")
    for v, r, stuff, paint in ((.09, .022, "gloss", "#101214"), (.03, .014, "brass", "gold")):
        with m.facing((x, y - .018, z + v), (1, 0, 0), (0, 0, 1)):
            lathe(m, stuff, [(r, 0), (r * .8, .008), (0, .01)], seg=7, limit=70, tint=paint)
    if slot:
        bars(m, metal, [(x - .17, z - .48, x + .17, z - .38)], y - .014, y, tint=tint), bars(m, "paint", [(x - .135, z - .445, x + .135, z - .412)], y - .0155, y, "lrtb", tint="black")


def brass_plates(m, x=0., y=0., z=1.9, names=(), cols=2, rows=4, w=.36, h=.2, gap=.05, tint="gold", gone=(), ink="#5a482e"):
    """Small engraved plates in rows, the left top corner of the first at x, z: doctors, lawyers, companies that are never in. The first ones carry names, a | for a
    second line, the rest have lines of engraving as far as anybody looks. gone: those that have been unscrewed and left their shadow. 20 triangles each and 17 a letter."""
    for k in range(cols * rows):
        a, b = x + k % cols * (w + gap), z - (k // cols) * (h + gap) - h
        if k in gone:
            bars(m, "paint", [(a, b, a + w, b + h)], y - .002, y, "lrtb", tint="#6d5f4c"), bolts(m, [(a + .03, y, b + h - .03), (a + w - .03, y, b + .03)], r=.005, plain=True)
            continue
        bars(m, "brass", [(a, b, a + w, b + h)], y - .014, y, tint=tint, vary=.14)
        if k < len(names):
            _words(m, names[k], a + w / 2, b + h / 2, w * .84, h * (.5 if "|" in names[k] else .2), y - .0155, ink, "roman", fine=.04)
            continue
        lines = [(m.rnd(.28, .42), .66, .1), (m.rnd(.14, .24), .5, .035), (m.rnd(.2, .34), .36, .05), (m.rnd(.2, .34), .25, .05)][:m.pick((2, 3, 4, 4))]
        bars(m, "paint", [(a + w * (.5 - s), b + h * f, a + w * (.5 + s), b + h * (f + t)) for s, f, t in lines], y - .0155, y, "lrtb", tint=ink)


def camera(m, x=0., y=0., z=2.8, kind="dome", out=.16, turn=0., tint="white"):
    """A camera over a door or on a corner: a dark half globe on a bracket (dome), or a box that looks along the wall (box), turned to the left by turn. 130 triangles, the box 110."""
    with m.at(x, y, z):
        if kind == "dome":
            box(m, "plastic", (-.05, -out - .05, 0), (.05, 0, .07), bevel=.01, hide="f", tint=tint), lathe(m, "plastic", [(.066, -.05), (.075, -.05), (.08, -.02), (.05, 0)], 0, -out, 0, 10, tint=tint)
            return lathe(m, "gloss", [(0, -.116), (.04, -.105), (.062, -.08), (.068, -.05)], 0, -out, 0, 10, limit=80, tint="#15171a")
        bars(m, "steel", [(-.04, -.05, .04, .05)], -.012, 0, tint=tint), tube(m, "steel", bend([(0, 0, 0), (0, -out, 0), (0, -out, .05)], .04, 2), .011, 5, end="none", tint=tint)
        with m.at(0, -out, .09, turn=turn, tip=-12):
            box(m, "plastic", (-.045, -.16, -.045), (.045, .1, .045), bevel=.008, tint=tint), box(m, "plastic", (-.052, -.2, .047), (.052, .09, .056), bevel=0, tint=tint)
            return bars(m, "gloss", [(-.032, -.032, .032, .032)], -.163, -.16, "lrtb", tint="#101214")


def _tray(m, w, h, stuff, tint):
    """The back of a case with room behind its glass: four sides and a board, closed behind."""
    a, b = w / 2, w / 2 - .07
    for x0, x1, z0, z1, hide in ((-a, -b, 0, h, "k"), (b, a, 0, h, "k"), (-b, b, 0, .07, "klr"), (-b, b, h - .07, h, "klr")):
        box(m, stuff, (x0, -.055, z0), (x1, 0, z1), 0, hide=hide, tint=tint)                 # as far as the bevel of the frame
    box(m, stuff, (-b, -.008, .07), (b, 0, h - .07), 0, hide="lrtb", tint=tint)


def poster_case(m, piece="poster_music", x=0., y=0., z=.9, w=.62, h=.95, roof=True, stuff="varnish", tint=None, lit=True, art=None):
    """A glazed case on a wall, x, z the middle of its foot, for a menu, a bill or the times of mass: a piece of the signs picture behind glass, side by side
    as often as it finds room, and with roof a sloping board that keeps the rain off. 130 triangles. art(w, h) draws something else in it, a bill of your own or hats and towels,
    in the wall's frame about 0, 0: y = 0 is the board and the glass is at -.06."""
    look = dict(up=OUT, bevel=.006, tint=tint)
    with m.at(x, y, z):
        if art:
            _tray(m, w, h, stuff, tint)
            with m.at(0, -.01, h / 2):
                art(w - .15, h - .15)
        else:
            box(m, stuff, (-w / 2, -.05, 0), (w / 2, 0, h), bevel=0, tint=tint)
            _, wide, tall, _ = place(piece)
            each = min(w - .16, (h - .16) * wide / tall)                                                          # a wide case has room for several
            n = max(1, int((w - .12) / (each + .04)))
            for k in range(n):
                notice(m, piece, (k - (n - 1) / 2) * (w - .1) / n, h / 2, each, hold="stuck", lean=0., y=-.048)
        for s in (-1, 1):
            beam(m, stuff, (s * (w / 2 - .035), -.068, 0), (s * (w / 2 - .035), -.068, h), .07, .04, hide="b", **look)
        for v in (.035, h - .035):
            beam(m, stuff, (.07 - w / 2, -.066, v), (w / 2 - .07, -.066, v), .07, .036, end="none", hide="b", **look)
        m.quads("glass", [[(.07 - w / 2, -.07, .07), (w / 2 - .07, -.07, .07), (w / 2 - .07, -.07, h - .07), (.07 - w / 2, -.07, h - .07)]], tint=CLEAR, fade=.13)
        if roof:
            beam(m, stuff, (-w / 2 - .08, -.09, h + .045), (w / 2 + .08, -.09, h + .045), .24, .024, up=(0, -.3, 1), bevel=.005, tint=tint)
        if lit:
            bars(m, "led", [(-w * .3, h - .09, w * .3, h - .076)], -.066, -.05, "t", tint="#f2ead2")
        stain(m, "drip", 0, 0, w * .7, .35, .5)


def fire_valves(m, x=0., y=0., z=0., high=2.5, tint="#b3261e", word="BOMBEROS", small="toma de agua"):
    """Where the fire brigade couples its hoses: a red pipe up a wall and into it, a branch with two brass caps, a wheel nobody has turned, a plate. 540 triangles and 17 a letter."""
    pipe = lambda points, r, seg: tube(m, "gloss", bend(points, .1, 2), r, seg, end="none", tint=tint)
    with m.at(x, y, z):
        pipe([(0, -.16, -.1), (0, -.16, high), (0, 0, high)], .06, 8), pipe([(0, -.16, .95), (.62, -.16, .95), (.62, -.16, .3), (.62, 0, .3)], .05, 8)
        for a in (.2, .46):
            rod(m, "gloss", (a, -.16, .95), (a, -.34, .9), .045, 8, tint=tint), rod(m, "brass", (a, -.34, .9), (a, -.4, .883), .06, 8, tint="gold")
        for v in (.5, high - .4):
            lathe(m, "gloss", [(.06, -.03), (.1, -.03), (.1, .03), (.06, .03)], 0, -.16, v, 9, tint=tint)
        rod(m, "steel", (0, -.16, 1.55), (0, -.36, 1.55), .016, 5, tint="silver"), hoop(m, (0, -.36, 1.55), OUT, .14, .013, "gloss", 11, tint)
        for a in np.radians((30, 150, 270)):
            rod(m, "gloss", (0, -.36, 1.55), (.135 * math.cos(a), -.36, 1.55 + .135 * math.sin(a)), .009, 3, end="none", tint=tint)
        if word:
            box(m, "gloss", (.12, -.02, 1.35), (.78, 0, 1.75), bevel=.004, hide="f", tint=tint), _words(m, word, .45, 1.62, .56, .1, -.0225), _words(m, small, .45, 1.46, .5, .07, -.0225, font="plain")


def standpipe(m, x=0., y=0., z=.75, tint="#a8862f", word=None):
    """Two brass mouths with caps on chains, out of a round plate in the wall: the connection for the fire brigade's pump that every large old building has. 200 triangles."""
    with m.facing((x, y, z), (1, 0, 0), (0, 0, 1)):
        lathe(m, "brass", [(.17, 0), (.17, .012), (.14, .02), (.07, .03), (.065, .13), (0, .14)], seg=12, limit=45, tint=tint)
        for s in (-1, 1):
            rod(m, "brass", (s * .02, 0, .09), (s * .13, -.02, .2), .05, 8, end="none", tint=tint), rod(m, "brass", (s * .125, -.019, .195), (s * .17, -.027, .24), .062, 8, tint=tint)
    if word:
        _words(m, word, x, z + .22, .3, .05, y - .004, "oxblood")


def rubbish_chute(m, x=0., y=0., z0=.6, z1=7., out=.95, tint="#e2b022"):
    """A builder's rubbish chute down a wall from a window at z1: plastic buckets without a bottom, each hung in the one above, their chains, a bar over the sill and
    a board to slide things down on. 80 triangles a metre and 60 more."""
    n, sway, rail = max(2, round((z1 - z0) / .92)), m.rnd(.05, .09), z1 + .28
    with m.at(x, y):
        for k in range(n):
            with m.at(sway * math.sin(k * .9), -out + .05 * math.cos(k * .7), z1 - k * (z1 - z0) / n, tip=m.rnd(-2, 2), lean=m.rnd(-2, 2)):
                lathe(m, "plastic", [(.2, -1.08), (.28, -.05), (.305, -.04), (.305, 0), (0, -.08) if k else (.28, 0)], seg=9, tint=tint)
                if k in (0, n - 1):                                             # only here can one look inside, as far as the next one
                    lathe(m, "plastic", [(0, -.09)] * (k > 0) + [(.265, -.09) if k else (.28, 0), (.19, -1.075)] + [(0, -1.07)] * (k == 0), seg=9, tint="#8a6a1c")
        for s in (-.31, .31):
            rod(m, "iron", (s, -out, rail), (s, -out, z0 + .3), .009, 3, 99., tint="grey", end="none"), rod(m, "steel", (s, -out - .1, rail), (s, .3, rail), .024, 5, tint="orange")
        rod(m, "steel", (-.5, -out, rail), (.5, -out, rail), .024, 5, tint="orange")
        slide = [(-.42, .1, z1 + .2), (-.3, .1 - out, z1 - .04), (.3, .1 - out, z1 - .04), (.42, .1, z1 + .2)]
        under = [(a, b, c - .018) for a, b, c in slide]
        m.quads("ply", [slide, under[::-1]] + [(under[k - 1], under[k], slide[k], slide[k - 1]) for k in range(4)], tint="#b59a6c")


def cellar_doors(m, x=0., z=0., y=0., w=1.2, h=1.28, tint="#6f7a5e", frame="#cfc9bb", ramp=True, stuff="stone"):
    """A low pair of board doors on iron straps, in a frame of stone: a cellar, the store of a bar, the space under a raised house; ramp is a steel plate for the trolleys.
    In the wall's frame, from the middle of its foot at x, z; frame=None leaves the stone away. 330 triangles, the ramp 10 more."""
    with m.at(x, y, z):
        if frame:
            for s in (-1, 1):
                box(m, stuff, (s * (w / 2 + .1) - .1, -.17, -.1), (s * (w / 2 + .1) + .1, .02, h), .012, hide="bt", tint=frame)
            box(m, stuff, (-w / 2 - .26, -.19, h), (w / 2 + .26, .02, h + .2), .012, tint=frame)
        out, n = -.1 if frame else -.03, max(2, round(w / .4))
        m.quads("smooth", [[(-w / 2, out + .012, .02), (w / 2, out + .012, .02), (w / 2, out + .012, h), (-w / 2, out + .012, h)]], tint=(.03, .027, .025))             # what is dark between the boards
        for s in (-1, 1):
            stops = np.linspace(.006, w / 2 - .004, n + 1)
            boards = [sorted((s * a, s * (b - .005))) for a, b in zip(stops, stops[1:])]
            bars(m, "paint", [(a, .02, b, h - .01) for a, b in boards], out - .012, out + .01, "b", tint=tint, vary=.12)
            for v in (.26, h - .24):
                beam(m, "iron", (s * (w / 2 - .01), out - .018, v), (s * .1, out - .018, v), .05, .012, up=(0, -1, 0), bevel=0, taper=.5, tint="charcoal")
                rod(m, "iron", (s * (w / 2 - .005), out - .022, v - .05), (s * (w / 2 - .005), out - .022, v + .05), .014, 5, tint="charcoal")
        tube(m, "iron", [(.06, out - .01, h * .46), (.06, out - .05, h * .48), (.06, out - .05, h * .58), (.06, out - .01, h * .6)], .009, 5, end="none", tint="charcoal")
        if ramp:
            _ramp(m, w / 2 - .02, -.95, out - .03, .11)


def _ramp(m, a, far, near, up):
    """A plate of ribbed steel from the pavement up to a sill."""
    m.quads("tread", [[(-a, far, .012), (a, far, .012), (a, near, up), (-a, near, up)], [(-a, far, 0), (a, far, 0), (a, far, .012), (-a, far, .012)]], tint="#7c8082")
    m.quads("tread", [[(s * a, far, 0), (s * a, near, 0), (s * a, near, up), (s * a, far, .012)][::s] for s in (-1, 1)], tint="#7c8082")
