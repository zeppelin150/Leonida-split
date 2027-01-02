"""The saloon of No Refunds after the fire: black from floor to ceiling, grey with ash where it has come to lie, the sofa down to its base, the ceiling on the floor. The house and what was built
into it are drawn by yachts_fast_house.py; here is what the heat makes of them, and what has fallen down."""
import numpy as np

from shop.solids import beam, box, lathe, tube

from . import yachts_fast_house as house
from .yachts_fast_plan import AFT, CEIL, DECK

F = house.F
COAL, BROWN, ASH = (.03, .028, .0265), (.075, .05, .034), (.36, .345, .325)          # in linear light; any blacker and one sees nothing but the sky shining on it


def within(p, n):
    """Whether a piece stands in the saloon or lines it. Of the two sheets that run all round her the lining is the one that faces in."""
    lo, hi = p.min(0), p.max(0)
    if lo[1] < AFT - .005 or hi[1] > 5.9 or np.abs(p[:, 0]).max() > 2. or lo[2] < DECK - 1.2 or hi[2] > CEIL + .11:
        return False
    return hi[2] > DECK + .005 and (n[:, 0] * np.sign(p[:, 0])).mean() < .3


def gone(stuff, p):
    """Cushions, blinds and glass are gone; the dashboard's cover is too broad to burn through."""
    return stuff in ("glass", "smoked") or stuff == "canvas" and np.ptp(p, 0).max() < 2.6 and p[:, 1].min() < 3.


def coal(p, n, uneven):
    """What everything in there looks like: coal in patches, browner low down where it smouldered, pale where the fire stood so long that it burnt the soot off again, ash on what faces up."""
    low = np.clip(1. - (p[:, 2] - DECK) / 1.1, 0, 1) * np.clip(uneven(p, .9, 5.), 0, 1)
    ash = np.clip(n[:, 2], 0, 1) ** 4 * np.clip(.18 + .75 * uneven(p * (1, 1, 0), .75, 2.) + .35 * uneven(p * (1, 1, 0), .21, 6.), 0, .85)
    c = np.array(COAL) + (np.array(BROWN) - COAL) * low[:, None]
    c *= np.clip(.8 + 1.1 * uneven(p, .62, 8.) + .5 * uneven(p, .23, 3.), .16, 3.)[:, None]
    return np.column_stack([c + (np.array(ASH) - c) * ash[:, None], np.ones(len(p))])


# what has fallen down ------------------------------------------------------------------------------------------

def wreckage(m):
    sofa(m), panels(m), heaps(m), bottles(m)
    for x, y, turn, tip in ((-.5, -6.75, 35, 88), (-.72, -5.25, 160, 86)):          # one stool still stands
        with m.at(x, y, F + .175, turn, tip=tip):
            house.stool(m, 0, 0, 0)
    house.stool(m, -1.0, -6.1, F, 20)


def sofa(m):
    """Its base, the ribs of its back, springs standing out of what was foam."""
    for y in np.arange(-7.6, -4.4, .52):
        lean = m.rnd(-9, 9)
        with m.at(1.74, y, F + .28, lean=lean):
            box(m, "gloss", (-.03, -.025, 0), (.03, .025, m.rnd(.2, .48)), 0, hide="b")
    beam(m, "gloss", (1.72, -7.65, F + .64), (1.7, -5.7, F + .55), .05, .04, bevel=0)
    for y in np.arange(-7.45, -4.5, .33):
        for x in (1.28, 1.52):
            if m.chance(.75):
                _spring(m, x + m.rnd(-.04, .04), y, F + .3, m.rnd(.08, .15))
    for x, y, r, high in ((1.5, -7.3, .24, .09), (1.38, -6.5, .2, .06), (1.58, -5.5, .26, .11), (1.35, -4.7, .17, .07)):
        heap(m, x, y, F + .295, r, high)


def _spring(m, x, y, z, high):
    t = np.linspace(0, 5 * np.pi, 18)
    tube(m, "iron", np.column_stack([x + .035 * np.cos(t), y + .035 * np.sin(t), z + high * t / t[-1]]), .0035, 3, end="none")


def panels(m):
    """Panels of the ceiling: flat on the floor, across the bar, down on the sofa, one still holding on at one end; and the battens they hung from."""
    for x, y, z, turn, tip, lean, wide, long in ((.25, -7.15, F + .03, 24, 0, 1.5, .8, 1.15), (-.35, -4.15, F + .035, -38, 1.5, 0, .9, 1.3), (.2, -2.3, F + .03, 12, 0, -1.5, .7, 1.2), (.1, .9, F + .03, 70, 0, 1, .6, .9),
                                                 (1.1, -6.3, F + .36, 8, 0, 31, 1.0, 1.25), (-1.5, -6.9, F + 1.1, -14, 6, 4, .7, 1.1), (1.25, -4.55, CEIL - .31, 5, 38, 0, .85, 1.1), (-1.3, -3.2, F + .62, 9, 0, -56, .9, 1.3)):
        with m.at(x, y, z, turn, tip, lean):
            box(m, "gloss", (-wide / 2, -long / 2, -.01), (wide / 2, long / 2, .012), 0)
            for v in (-.28, .3):
                box(m, "gloss", (-wide / 2, v * long - .02, .012), (wide / 2, v * long + .02, .035), 0, hide="b")
    for y in np.arange(-7.8, 1.2, .9):
        w = house.side(CEIL, y) - .02
        box(m, "gloss", (-w, y - .025, CEIL - .045), (w, y + .025, CEIL - .002), 0, hide="tlr")
    for x, y, long in ((-.6, -6.6, .5), (.7, -5.1, .75), (.3, -3.3, .4), (-.4, -1.9, .6), (.9, -.4, .55)):
        tube(m, "rubber", [(x, y, CEIL), (x + .04, y + .05, CEIL - long * .55), (x - .03, y + .02, CEIL - long)], .009, 4)


def heap(m, x, y, z, r, high):
    """A low heap of ash and crumbs."""
    with m.at(x, y, z, turn=m.rnd(0, 360)):
        lathe(m, "smooth", [(r, 0), (r * .78, high * .45), (r * .4, high * .85), (0, high)], seg=11, limit=80)
        for k in range(5):
            a, d = m.rnd(0, 6.3), r * m.rnd(.3, 1.1)
            with m.at(d * np.cos(a), d * np.sin(a), .015, turn=m.rnd(0, 180), tip=m.rnd(-20, 20)):
                box(m, "gloss", (-.05, -.02, -.01), (.05, .02, .025), 0, hide="b")


def heaps(m):
    for x, y, r, high in ((.55, -7.85, .3, .06), (-.15, -5.6, .42, .08), (.75, -5.75, .36, .1), (-1.25, -2.5, .45, .12), (.55, -3.5, .33, .07), (.85, -1.6, .3, .07), (-.2, -.5, .34, .05), (1.1, .6, .4, .1)):
        heap(m, x, y, F - .002, r, high)
    with m.at(.52, -6.0, F + .2, turn=12, lean=-24):          # the table on two legs
        box(m, "gloss", (-.27, -.72, 0), (.27, .72, .035), 0)
    with m.at(.3, -6.1, F + .1, lean=8):
        box(m, "gloss", (-.05, -.5, -.1), (.05, .5, .12), 0, hide="b")


BOTTLE = [(0, 0), (.036, 0), (.037, .17), (.014, .225), (.014, .29), (0, .292)]


def bottles(m):
    """Three that still stand on the bar, and the rest of them."""
    for x, y in ((-1.72, -7.2), (-1.7, -6.1), (-1.74, -5.9)):
        lathe(m, "chrome", BOTTLE, x, y, F + 1.035, 8)
    for x, y, z, turn in ((-1.6, -6.35, F + 1.072, 75), (-1.45, -5.6, F + 1.072, 130), (-1.1, -6.55, F + .037, 20), (-.35, -7.5, F + .037, 100), (-.2, -6.2, F + .037, 200), (.1, -4.9, F + .037, 310), (-.95, -4.6, F + .037, 60)):
        with m.at(x, y, z, turn, tip=90):
            lathe(m, "chrome", BOTTLE, seg=8)
    with m.at(-1.1, -3.5, F + .03, turn=40, tip=89):          # the microphone's stand
        lathe(m, "chrome", [(0, 0), (.012, 0), (.012, 1.4), (0, 1.41)], seg=6)
    with m.at(.15, -6.95, F + .09, turn=70, tip=97):          # a cooler for champagne
        lathe(m, "chrome", [(0, 0), (.07, 0), (.1, .22), (.092, .22), (.062, .01), (0, .01)], seg=12)
