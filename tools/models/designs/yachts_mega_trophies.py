"""What paid for Force Majeure: a piece of each famous case under glass, the cheques in their frames, and a storm in oil for whom it may concern.

Every case is drawn about 0, 0 on the floor, its label to -y.
"""
import numpy as np

from parts import marine
from shop import letters
from shop.outline import rounded
from shop.solids import box, lathe, tube

from . import owned_rooms as own
from .yachts_mega_plan import GOLD, NAVY, RED, WALNUT

HIGH, INK = .92, "#1f1d1c"
CHEQUES = (("THE SPILL", "$340,000,000.00"), ("THE TOASTER", "$22,500,000.00"), ("THE LIFT", "$7,800,000.00"), ("THE CRANE", "$61,000,000.00"), ("THE SHRIMP", "$1,250,000.00"), ("THE WET FLOOR", "$4,100,000.00"))


def _case(m, title, line):
    """A pedestal of walnut with a box of glass on it and a strip of light round its foot."""
    w, top = .2, HIGH
    box(m, "gloss", (-w, -w, 0), (w, w, top), .006, hide="b", tint=WALNUT), box(m, "brass", (-w - .01, -w - .01, top), (w + .01, w + .01, top + .02), .003, hide="b", tint=GOLD)
    box(m, "canvas", (-w + .03, -w + .03, top + .02), (w - .03, w - .03, top + .03), 0, hide="b", tint=NAVY)
    for (a, b), (c, d) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))):
        q = [(a * w, b * w, top + .02), (c * w, d * w, top + .02), (c * w, d * w, top + .4), (a * w, b * w, top + .4)]
        m.quads("glass", [q, q[::-1]], tint=(.7, .8, .8), fade=.07)
        g = .9
        m.quads("led", [[(a * w * g, b * w * g, top + .031), (c * w * g, d * w * g, top + .031), (c * w * .82, d * w * .82, top + .031), (a * w * .82, b * w * .82, top + .031)]], tint="#ffe6c0")
    q = [(-w, -w, top + .4), (w, -w, top + .4), (w, w, top + .4), (-w, w, top + .4)]
    m.quads("glass", [q, q[::-1]], tint=(.7, .8, .8), fade=.07)
    box(m, "brass", (-.16, -w - .006, .6), (.16, -w, .8), .002, hide="f", tint=GOLD)
    letters.flat(m, "smooth", [(INK, letters.moved(letters.lay(title, "roman", fit=(.28, .038), fine=.07), 0, .755)), (INK, letters.moved(letters.lay(line, "plain", fit=(.28, .075), fine=.07), 0, .67))], -w - .0075)
    return m.at(0, 0, top + .03)


def spill(m):
    """A jar of the sea as it was that summer."""
    with _case(m, "THE SPILL", "ONE JAR OF THE GULF|340 MILLION"):
        lathe(m, "gloss", [(.085, 0), (.09, .02), (.09, .17), (0, .172)], seg=16, limit=50, tint="#0d0c0b"), lathe(m, "glass", [(.0, .002), (.095, .002), (.095, .24), (.07, .26), (.07, .28)], seg=16, limit=50, tint=(.7, .8, .8), fade=.12)
        lathe(m, "brass", [(.076, .27), (.076, .3), (0, .302)], seg=16, limit=50, tint=GOLD)


def toaster(m):
    """It said three minutes."""
    with _case(m, "THE TOASTER", "1,100 PLAINTIFFS|22.5 MILLION"):
        box(m, "chrome", (-.14, -.08, .01), (.14, .08, .18), .03, tint="#3a3632")
        for y in (-.035, .035):
            box(m, "paint", (-.1, y - .011, .1), (.1, y + .011, .25), .008, tint="#1a1512"), box(m, "dark", (-.11, y - .018, .18), (.11, y + .018, .182), 0, hide="b")
        box(m, "plastic", (.14, -.02, .12), (.165, .02, .135), .004, tint="black"), tube(m, "rubber", [(-.14, .03, .03), (-.165, .06, .02), (-.1, .13, .01), (.02, .14, .01)], .005, 5, tint="black")


def lift(m):
    """The button that did nothing, and the arrow that lied."""
    with _case(m, "THE LIFT", "EVERY BUTTON BUT ONE|7.8 MILLION"), m.at(0, .03, 0, tip=-14):
        box(m, "steel", (-.09, -.012, 0), (.09, .012, .31), .004, hide="b", tint="silver")
        for k in range(8):
            x, z, on = -.04 + .08 * (k % 2), .05 + .058 * (k // 2), k == 5
            with m.at(x, -.012, z, tip=90):
                lathe(m, "led" if on else "gloss", [(.021, 0), (.021, .008), (0, .01)], seg=12, limit=50, tint="#ff4a36" if on else "#ece6d6")
        m.quads("led", [[(-.02, -.0135, .27), (.02, -.0135, .27), (0, -.0135, .292), (0, -.0135, .292)]], tint="#ffb43c")


def crane(m):
    """A hook, as it was found four streets away."""
    with _case(m, "THE CRANE", "FOUND FOUR STREETS AWAY|61 MILLION"):
        a = np.radians(np.linspace(100, -190, 13))
        way = np.concatenate([[(.012, 0, .33), (.008, 0, .27)], np.column_stack([.075 * np.cos(a), .012 * np.sin(a * 2), .13 + .085 * np.sin(a)])])
        tube(m, "iron", way, np.linspace(.024, .013, len(way)), 9, tint="#c98b1e"), box(m, "iron", (-.05, -.03, .3), (.07, .03, .36), .01, tint="#8d8a84")
        box(m, "gloss", (-.11, -.06, 0), (.11, .06, .025), .006, hide="b", tint=INK)


def shrimp(m):
    """Exhibit F, on the original plate."""
    with _case(m, "THE SHRIMP", "STILL FRESH, HE SAID|1.25 MILLION"), m.at(0, .0, .04, tip=24):
        lathe(m, "gloss", [(.08, 0), (.14, .016), (.135, .02), (.07, .008), (0, .008)], seg=20, limit=50, tint="white")
        for x, y, turn in ((-.035, .01, 20), (.045, -.02, 160)):
            a = np.radians(np.linspace(-20, 250, 10))
            with m.at(x, y, .026, turn):
                tube(m, "gloss", np.column_stack([.032 * np.cos(a), .032 * np.sin(a), 0 * a]), np.array([.005, .009, .012, .014, .015, .014, .012, .01, .007, .004]), 7, tint="#e8917a")
                for s in (-1, 1):
                    m.both("gloss", [[(.03, -.011, 0), (.036, -.03, .01 * s)], [(.032, -.012, .002), (.05, -.034, .012 * s)]], tint="#c9563f")


def floor_(m):
    """The sign that was still in the cupboard, and the shoe."""
    with _case(m, "THE WET FLOOR", "THE SIGN WAS IN THE CUPBOARD|4.1 MILLION"):
        for tip in (-16, 16):
            with m.at(-.05, 0, .3, tip=tip):
                box(m, "plastic", (-.08, -.004, -.29), (.08, .004, 0), .003, tint="#f0c419")
                if tip < 0:
                    letters.flat(m, "smooth", [(INK, letters.moved(letters.lay("WET", "plain", .05, fine=.06), 0, -.07)), (RED, letters.moved(letters.lay("!", "heavy", .11, fine=.05), 0, -.18))], -.0055)
        with m.at(.11, .02, 0, turn=14):
            marine.slab(m, "rubber", rounded(.085, .24, .04, 3), .014, .014, .003, tint="#5a3a24"), marine.slab(m, "gloss", rounded(.08, .12, .038, 3, 0, .055), .06, .045, .02, tint="#2a2422")
            box(m, "gloss", (-.035, -.11, .0), (.035, -.03, .05), .012, tint="#2a2422")


# on the walls -------------------------------------------------------------------------------------------------

def _on(k):
    """The k-th layer of a picture, as owned_rooms.flat counts them: 2.5 mm apart."""
    return -.02 - .0005 * k


def cheque(case, sum_, number):
    """What draws one cheque inside its frame: a pale green slip, the sum large enough to read from the table."""
    def drawn(m, w, h):
        own.flat(m, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], "#c3d8c0", _on(1))
        own.flat(m, [(w * .1, -h * .1), (w * .46, -h * .1), (w * .46, h * .1), (w * .1, h * .1)], "#f4f2e6", _on(2))
        for z, a, b in ((.1, -.46, .05), (-.16, -.46, .2), (-.38, .1, .46)):
            own.flat(m, [(w * a, h * z), (w * b, h * z), (w * b, h * z + .003), (w * a, h * z + .003)], "#5a6a5e", _on(2))
        for text, font, high, x, z, paint in ((sum_, "plain", .05, .28, 0, INK), (case, "roman", .034, -.24, .36, RED), ("FORCE MAJEURE LLC", "hand", .042, -.21, .17, NAVY), (str(number), "plain", .024, .42, .4, INK)):
            letters.flat(m, "smooth", [(paint, letters.moved(letters.lay(text, font, fit=(w * .44 if len(text) > 4 else .05, high), fine=.08), w * x, h * z))], -.0185)
        tube(m, "smooth", [(w * (.14 + .03 * k), -.0165, h * (-.33 + .06 * np.sin(k * 2.1))) for k in range(11)], .0022, 3, end="none", tint=NAVY)
    return drawn


def storm(m, w, h):
    """A ship in trouble, painted for the one man who was glad of it."""
    own.flat(m, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], "#6d8290", _on(0))
    for k, (x, z, r, paint) in enumerate(((-.7, .42, .34, "#9aa9b0"), (-.2, .5, .42, "#566a76"), (.45, .44, .38, "#42525d"), (.86, .36, .3, "#8a9aa2"))):
        q = [(np.clip(x + r * np.cos(a), -w / 2, w / 2), np.clip(z + r * .5 * np.sin(a), -h / 2, h / 2)) for a in np.linspace(0, 2 * np.pi, 15)[:-1]]
        own.flat(m, q, paint, _on(1 + k))
    own.flat(m, [(.52, .38), (.44, .14), (.5, .15), (.42, -.12), (.57, .2), (.5, .19), (.58, .38)], "#f3ecc0", _on(5))
    own.band(m, w, -h / 2, -.1, "#3f7480", _on(6), .05, 2.5, .4)
    hull = np.array([(-.3, -.02), (-.2, -.2), (.13, -.27), (.16, -.2)])
    own.flat(m, hull, "#6d2a24", _on(7)), own.flat(m, [(-.14, -.08), (-.02, -.127), (.03, .0), (-.09, .047)], "#e9e2cf", _on(7)), own.flat(m, [(-.0, -.13), (.04, -.146), (.09, -.02), (.05, -.004)], GOLD, _on(7))
    own.band(m, w, -h / 2, -.22, "#67a0a4", _on(8), .045, 3.2, 1.9), own.band(m, w, -h / 2, -.38, "#2f5c68", _on(9), .05, 2.1, .2)
