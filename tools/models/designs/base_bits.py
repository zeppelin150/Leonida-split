"""What turns up all over Merryweather's base: sand blown against walls, stencilled words, hazard stripes, hose reels, notice boards, steel posts with a yellow
foot. Everything that hangs on a wall is drawn in the wall's own frame, outside at -y."""
import math

import numpy as np

from parts import roofs, signs_more
from parts.steel_more import mark
from parts.wear import patches, stain
from shop.letters import flat, lay, moved, onto, raised
from shop.outline import oblong, rounded
from shop.solids import beam, box, floor, lathe, plate, post, rod, tube

BUFF, DULL, GREY, PALE = "#cdbf9d", "#767c66", "#a4a69f", "#d8d3c4"          # the firm's four paints, as eight summers have left them
STEEL, WARN, FIRE = "#6d726c", "#d8a52c", "#a93a2b"
DUST = "#d9cbab"          # the sand of the key, a little lighter than the ground round it


def drift(m, x0, x1, high=.16, deep=.55, y=0., z=0., seed=None):
    """Sand that the wind has banked against a wall between x0 and x1, highest somewhere in the middle and running out to nothing at its ends and its foot."""
    n = max(4, round((x1 - x0) / .45))
    s, wave = np.linspace(0, 1, n + 1), m.dice.uniform(0, 6, 3)
    swell = np.sin(s * math.pi) ** .6 * (.72 + .2 * np.sin(s * (x1 - x0) * 1.7 + wave[0]) + .12 * np.sin(s * (x1 - x0) * 4.1 + wave[1]))
    rows = [(1., -.03), (.66, .12), (.34, .46), (.12, .84), (0., 1.)]          # how far out, and how high there
    net = np.array([[(x0 + (x1 - x0) * a, y - deep * out * (.25 + .75 * h), z + (high * h * up if up > 0 else up)) for a, h in zip(s, swell)] for out, up in rows])
    m.grid("sand", net, tint=DUST)


def stencil(m, text, x, z, high, ink="#3c4036", font="stencil", left=.9, **how):
    """Words sprayed through a card straight onto the wall."""
    signs_more.painted(m, text, x, z, high, font, ink, left=left, **how)


def lettered(m, text, x, z, fit, ink="#33372f", font="army", y=-.004, stuff="gloss"):
    """A few words on a door, a box or a post: as large as will go into fit, not worn."""
    flat(m, stuff, [(ink, moved(lay(text, font, fit=fit, fine=.05), x, z))], y)


def on_ribs(m, layers, x, z, w, h, left=.9, pitch=.25):
    """Paint sprayed on ribbed sheets (the kind rib of steel_more.sheeting): it follows every rib, or the letters would vanish behind them. w by h is how much wall
    the layers cover, left how much of the paint still sticks."""
    at = np.arange(math.floor((x - w / 2) / pitch), math.ceil((x + w / 2) / pitch) + 1)[:, None] * pitch + np.array((0, .145, .165, .23))
    flat(m, "wallpaint", layers, cuts=[[(a, z - h), (a, z + h)] for a in at.ravel() if abs(a - x) < w / 2], over=onto(m, .004), fade=left)


def hazard(m, x0, x1, z, high=.14, y=0.):
    """Yellow and black bars from x0 to x1, in pieces as long as the picture is."""
    n = max(1, round((x1 - x0) / (high * 4)))
    wide = (x1 - x0) / n
    for k in range(n):
        mark(m, "hazard", x0 + wide * (k + .5), z, wide, high, y - .003)


def hose_cabinet(m, x, z, w=.72, h=.78):
    """A red cabinet without its glass, a flat hose wound on a drum in it, the brass nozzle hanging ready. 420 triangles."""
    look = dict(tint=FIRE)
    with m.at(x, 0, z):
        box(m, "steel", (-w / 2, -.03, 0), (w / 2, 0, h), 0, hide="f", tint="#6e271f")
        for lo, hi in (((-w / 2, -.24, 0), (w / 2, -.03, .04)), ((-w / 2, -.25, h - .04), (w / 2, -.03, h)), ((-w / 2, -.24, .04), (-w / 2 + .035, -.03, h - .04)),
                       ((w / 2 - .035, -.24, .04), (w / 2, -.03, h - .04))):
            box(m, "steel", lo, hi, .006, hide="f", **look)
        with m.at(-.06, -.05, h / 2 + .02, tip=90):
            lathe(m, "canvas", [(.06, .02), (.25, .02), (.265, .05), (.265, .12), (.25, .15), (.06, .15)], seg=16, limit=40, tint="#cfc6ae", vary=.05)
            lathe(m, "steel", [(.07, .13), (.07, .158), (0, .158)], seg=10, tint="#8c2f24")
            for r in (.11, .16, .21):
                lathe(m, "iron", [(r + .024, .1502), (r + .012, .153), (r, .1502)], seg=14, limit=80, tint="#7d7561")
        rod(m, "brass", (w / 2 - .12, -.12, .16), (w / 2 - .12, -.12, .42), .022, 8, taper=.55, tint="gold")
        tube(m, "canvas", [(-.04, -.12, .12), (.1, -.12, .075), (w / 2 - .12, -.12, .1), (w / 2 - .12, -.12, .17)], .02, 6, tint="#cfc6ae")
        lettered(m, "HOSE", 0, h + .1, (.4, .1), FIRE)
        stain(m, "rustrun", 0, 0, .3, .6, .4)


def papers(m, x, z, w=1.15, h=.85, n=9):
    """A notice board: ply in a painted frame with orders, rotas and a lost-and-found on it, most of them at an angle. 12 triangles a sheet."""
    with m.at(x, 0, z):
        box(m, "ply", (-w / 2, -.03, -h / 2), (w / 2, 0, h / 2), 0, hide="f", tint="#d9b98d")
        for a, b in (((-w / 2, h / 2), (w / 2, h / 2)), ((-w / 2, -h / 2), (w / 2, -h / 2)), ((-w / 2, -h / 2), (-w / 2, h / 2)), ((w / 2, -h / 2), (w / 2, h / 2))):
            beam(m, "gloss", (a[0], -.022, a[1]), (b[0], -.022, b[1]), .045, .045, (0, -1, 0), .004, tint=DULL)
        cols = 4
        for k in range(n):
            u, v = (k % cols + .5) / cols * (w - .14) - (w - .14) / 2, h * .27 - k // cols * h * .3
            a, b = m.pick(((.17, .22), (.15, .21), (.21, .15), (.17, .22)))
            with m.at(u + m.rnd(-.03, .03), -.0345 - k % 3 * .0016, v + m.rnd(-.025, .025), lean=m.rnd(-7, 7)):
                _sheet(m, a, b)


def _sheet(m, w, h):
    """One sheet of paper: a heading and lines nobody reads from here, held by a pin, its lower corners lifting."""
    tone = m.pick(("#e9e4d6", "#e9e4d6", "#e6dfc6", "#d9c884", "#c9d2cf"))
    m.grid("paint", [[(-w / 2, -.012, -h / 2), (0, -.002, -h / 2), (w / 2, -.009, -h / 2)], [(-w / 2, 0, 0), (0, 0, 0), (w / 2, 0, 0)], [(-w / 2, 0, h / 2), (0, 0, h / 2), (w / 2, 0, h / 2)]], tint=tone)
    rows = [(m.pick(("#a93a2b", "#33372f", "#33372f")), oblong(w * .7, .018, 0, h * .36))]
    rows += [("#6f6f68", oblong(w * m.rnd(.5, .78), .006, 0, h * (.2 - .13 * k))) for k in range(3)]
    flat(m, "gloss", [(paint, [[q]]) for paint, q in rows], -.0012)


def steel_post(m, x, y, z0, z1, w=.1, tint=DULL, foot=True, band=True):
    """A square steel post on a bolted plate, its foot dipped in yellow where people turn the corner with a stretcher."""
    post(m, "steel", x, y, z0, z1, w, tint=tint, end="none", bevel=.006)
    if foot:
        box(m, "steel", (x - w * .95, y - w * .95, z0), (x + w * .95, y + w * .95, z0 + .014), 0, hide="b", tint=STEEL)
        for s in (-1, 1):
            rod(m, "steel", (x + s * w * .74, y + w * .74, z0 + .014), (x + s * w * .74, y + w * .74, z0 + .045), .012, 6, tint="silver")
    if band:
        e = w / 2 + .0015
        box(m, "steel", (x - e, y - e, z0 + .1), (x + e, y + e, z0 + .75), .005, hide="tb", tint=WARN)


def placard(m, lines, x, z, w, h, tint=PALE, rim=None, y=0., back=False):
    """A plate of painted steel on four bolts. lines: (words, font, paint, x, z, wide, high) from its middle. back: one can walk round it."""
    with m.at(x, y, z):
        plate(m, "steel", rounded(w, h, .02, 2), .006, y=-.012, back=back, tint=tint)
        layers = [(rim, [[rounded(w - .03, h - .03, .015, 2)], ]), (tint, [[rounded(w - .055, h - .055, .01, 2)]])] if rim else []
        flat(m, "gloss", layers + [(ink, moved(lay(words, font, fit=(wide, high), fine=.05), a, b)) for words, font, ink, a, b, wide, high in lines], -.0135)
        for s in (-1, 1):
            for t in (-1, 1):
                rod(m, "steel", (s * (w / 2 - .03), -.012, t * (h / 2 - .03)), (s * (w / 2 - .03), -.018, t * (h / 2 - .03)), .009, 6, tint="silver")
        stain(m, "rustrun", m.pick((-1, 1)) * (w / 2 - .04), -h / 2, .1, .35, .35)


def salt(m, x0, x1, z, high=.5, much=.2, holes=(), tint="#b5b09c"):
    """Where sea air has lifted the paint low on block and concrete: in a few places, and grey block under it."""
    patches(m, "wallpaint", x0, x1, z, z + high, much, tint=tint, holes=holes, low=.8, big=1.)


def sleeve(x, z, size, ink, n=3):
    """The firm's mark as layers for letters.flat: chevrons one over the other, as on a sleeve."""
    w, t = size, size * .17
    return [(ink, [[np.array([(-w / 2, k * t * 1.7), (0, k * t * 1.7 + w * .34), (w / 2, k * t * 1.7), (w / 2, k * t * 1.7 + t), (0, k * t * 1.7 + w * .34 + t), (-w / 2, k * t * 1.7 + t)][::-1])
                       + (x, z)]]) for k in range(n)]


def chevrons(m, x, z, size, ink, n=3, y=-.004, stuff="paint"):
    """The mark on anything flat."""
    flat(m, stuff, sleeve(x, z, size, ink, n), y)


def unit_board(m, title, second, w=4.7, h=.86, tint="#4b523f", mark_=True):
    """The firm's sign: steel sheet in a welded frame, its name cut out of plate and bolted on, the chevrons in front of it. It hangs about its middle and can be
    seen from behind."""
    box(m, "steel", (-w / 2, -.02, -h / 2), (w / 2, .0, h / 2), 0, 2., tint=tint)
    for a, b in (((-w / 2, h / 2), (w / 2, h / 2)), ((-w / 2, -h / 2), (w / 2, -h / 2)), ((-w / 2, -h / 2), (-w / 2, h / 2)), ((w / 2, -h / 2), (w / 2, h / 2))):
        beam(m, "steel", (a[0], -.012, a[1]), (b[0], -.012, b[1]), .05, .05, (0, -1, 0), .006, 2.5, tint=STEEL)
    left = h * .95 * mark_
    words = lay(title, "army", fit=(w - .3 - left, h * .44), fine=.05)
    raised(m, "gloss", moved(words, left / 2, h * .13), .03, -.02, PALE, "#8b8a7c", 0)
    if mark_:
        chevrons(m, -w / 2 + .14 + h * .36, -h * .36, h * .62, WARN, y=-.0235, stuff="gloss")
    lettered(m, second, left / 2, -h * .28, (w - .5 - left, h * .15), WARN, "army", -.0235)
    for k in range(4):
        stain(m, "drip", (k + .5) / 4 * w - w / 2 + m.rnd(-.3, .3), h * .4, .3, h * .8, .35, -.021)


def pan(m, corners, first, n, low, high, tint, stuff="seam", lift=.006):
    """n sheets of a seamed roof in another paint, from low to high up the slope: new ones, or those that let in light. They lie in their places between the seams
    instead of on top of them. first counts from the left end of the eave."""
    with roofs.laid(m, corners) as net:
        long, joints = net[1, 0], max(1, round((net[1, 0] - .024) / .42))
        at = np.linspace(.012, long - .012, joints + 1)
        for k in range(first, first + n):
            a, b = at[k] + .013, at[k + 1] - .013
            floor(m, stuff, [(a, low), (b, low), (b, high), (a, high)], lift, cut=2.6, tint=tint)
            box(m, stuff, (a, low - .03, 0), (b, low, lift + .004), 0, hide="b", tint="#8d9189")
            for y in (low + .05, high - .05):
                rod(m, "iron", ((a + b) / 2, y, lift), ((a + b) / 2, y, lift + .008), .014, 5, tint="#8d9189")


def long_roof(m, style, r, d, wall, top, front, back):
    """A plain gable from -r to r along x over walls at -d and d: its front slope comes down to y = front, its back slope to y = -back. Gives back both planes."""
    pitch, planes = (top - wall) / d, []
    for s, far in ((1, front), (-1, back)):
        low = wall - (far - d) * pitch
        planes.append([(s * r, s * far, low), (-s * r, s * far, low), (-s * r, 0, top), (s * r, 0, top)])
        roofs.dress(m, style, planes[-1], pitch, far - d)
        for x in (r, -r):
            roofs.rim(m, (x, s * far, low), (x, 0, top), style, np.sign(x))
            roofs.knot(m, x, s, top, style.trim)
    roofs.cap(m, "seam", (-r - .02, 0, top), (r + .02, 0, top), roofs.normal(planes[0]), roofs.normal(planes[1]), style.tint)
    return planes
