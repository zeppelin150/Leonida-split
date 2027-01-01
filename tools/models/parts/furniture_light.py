"""Light furniture for porches, terraces, cafés, beaches and kitchens, 50 to 270 triangles a piece: for houses that stand on the islands many times over, and for whole
rows of tables. The careful pieces are in furniture.py.

Everything stands on z = 0 with its middle at the origin and faces +y. stuff="varnish", tint=None is wood without paint.
"""
import math

import numpy as np

from shop.colour import tint as light
from shop.mesh import unit
from shop.solids import beam, box, lathe, rod, sweep, tube

from . import cloth
from .dice import shaped
from .fittings import hang
from .household import ENAMEL
from .mouldings import blocks


def _sticks(m, sticks, stuff, tint, both=False, end="none", **look):
    """Plain sticks (from, to, w, t), and with both the same again on the other side of x = 0. w is measured along x, or upwards in a stick that runs along x.
    Their ends stay open unless end is flat."""
    for a, b, w, t in sticks:
        flat = abs(a[1] - b[1]) > max(abs(a[0] - b[0]), abs(a[2] - b[2]))
        for s in (1, -1) if both else (1,):
            beam(m, stuff, np.multiply(a, (s, 1, 1)), np.multiply(b, (s, 1, 1)), w, t, up=(0, 0, 1) if flat else (0, 1, 0), bevel=0, cut=9., end=end, tint=tint, **look)


# chairs -------------------------------------------------------------------------------------------------------

def _slats(m, tint, stuff, pad):
    """A wooden chair with three slats in its back."""
    box(m, stuff, (-.205, -.19, .43), (.205, .215, .458), bevel=0, tint=pad or tint)
    _sticks(m, [((.18, .18, 0), (.18, .18, .43), .034, .034), ((.18, -.2, 0), (.18, -.17, .44), .034, .034), ((.18, -.19, .17), (.18, .18, .17), .02, .02)], stuff, tint, True)
    _sticks(m, [((.18, -.17, .43), (.175, -.25, .95), .034, .03)], stuff, tint, True, "flat")
    for z, high in ((.6, .06), (.74, .06), (.88, .1)):
        back = -.168 - .08 * (z - .43) / .52
        beam(m, stuff, (-.17, back, z), (.17, back, z), .014, high, up=(0, -.15, 1), bevel=0, end="none", tint=tint, vary=.04)
    beam(m, stuff, (-.18, .18, .24), (.18, .18, .24), .02, .02, bevel=0, end="none", tint=tint)


def _garden(m, tint, stuff, pad):
    """A square armchair."""
    blocks(m, stuff, [(-.26, -.22, 0), (.21, -.22, 0), (-.26, .18, 0), (.21, .18, 0)], [(-.21, -.18, .9), (.26, -.18, .9), (-.21, .22, .635), (.26, .22, .635)], "klrft", tint)
    blocks(m, stuff, [(-.27, -.225, .41), (-.275, -.2, .63), (.195, -.2, .63)], [(.27, .24, .45), (-.195, .25, .655), (.275, .25, .655)], "klrftb", tint)
    blocks(m, stuff, [(-.21, -.215, .8), (-.21, -.215, .6)], [(.21, -.19, .895), (.21, -.19, .68)], "kftb", tint)
    if pad:
        cloth.cushion(m, 0, .02, .45, .42, .4, .07, tint=pad, soft=.22, pinch=.01, plain=True)


def _folding(m, tint, stuff, pad):
    """A folding chair of bent tube and sheet steel."""
    _sticks(m, [((.2, .21, 0), (.2, -.23, .84), .024, .024), ((.178, -.27, 0), (.178, .16, .43), .02, .02)], ENAMEL, tint, True, "flat")
    _sticks(m, [((-.2, .16, .1), (.2, .16, .1), .016, .016), ((-.178, -.111, .16), (.178, -.111, .16), .016, .016)], ENAMEL, tint)
    box(m, ENAMEL, (-.19, -.19, .425), (.19, .2, .445), bevel=0, tint=pad or tint), beam(m, ENAMEL, (0, -.128, .63), (0, -.224, .815), .39, .012, up=(0, 1, .5), bevel=0, tint=pad or tint)


def _deck(m, tint, stuff, pad):
    """A striped sling on a folding frame, for the beach."""
    with m.at(z=.023):                                              # its feet are cut square to the sticks
        _sling(m, tint, stuff, pad)


def _sling(m, tint, stuff, pad):
    _sticks(m, [((.29, .44, 0), (.29, -.56, .95), .024, .05), ((.262, -.52, 0), (.262, .52, .42), .024, .05)], stuff, tint, True, "flat")
    for y, z, half in ((-.541, .932, .29), (.505, .414, .262), (.387, .05, .29), (-.446, .03, .262)):
        beam(m, stuff, (-half, y, z), (half, y, z), .03, .03, bevel=0, end="none", tint=tint)
    u, v = np.meshgrid(np.linspace(-.245, .245, 8), np.linspace(0, 1, 7))
    sling = np.stack([u, -.54 + 1.05 * v, .95 - .52 * v - .3 * np.sin(math.pi * v ** .8)], -1)
    cloth.sheet(m, sling[:, ::-1], "plain", pad or "coral", "white", "down", fold=.08)


def _adirondack(m, tint, stuff, pad):
    """A low chair of boards with a fanned back and wide arms."""
    _sticks(m, [((.235, .38, .31), (.235, -.56, .05), .022, .11)], stuff, tint, True, "flat")
    _sticks(m, [((.262, .33, 0), (.262, .33, .535), .028, .085), ((.262, -.3, .1), (.262, -.38, .535), .028, .07)], stuff, tint, True)
    for y, z, tip in ((.42, .315, -40), (.33, .365, -8), (.21, .36, 9), (.09, .33, 14), (-.03, .295, 16)):
        beam(m, stuff, (-.265, y, z), (.265, y, z), .113, .02, up=(0, -math.sin(math.radians(tip)), math.cos(math.radians(tip))), bevel=0, tint=tint, vary=.05)
    for k in range(-2, 3):
        high = .82 - .035 * k * k
        beam(m, stuff, (k * .088, -.1, .2), (k * .125, -.1 - high * .42, .2 + high * .92), .1, .02, up=(0, .92, .42), bevel=0, cut=9., tint=tint, vary=.05)
    _sticks(m, [((.285, .41, .542), (.285, -.42, .542), .13, .02)], stuff, tint, True, "flat")
    beam(m, stuff, (-.3, -.372, .52), (.3, -.372, .52), .06, .026, bevel=0, tint=tint), beam(m, stuff, (-.235, -.15, .165), (.235, -.15, .165), .03, .07, bevel=0, end="none", tint=tint)
    if pad:
        cloth.cushion(m, 0, -.235, .55, .4, .3, .1, tint=pad, tip=66, plain=True)


def _shell(m, tint, stuff, pad, r=.38, high=.4):
    """A shell of moulded plastic on four thin legs, as the sixties had them."""
    for a, b in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        beam(m, "steel", (a * .3, b * .28, 0), (a * .14, b * .12, high + (.0105 if b > 0 else .032)), .018, .018, bevel=0, end="none", tint="charcoal")          # they end inside the seat
    a, t = np.meshgrid(np.radians(np.linspace(0, 360, 13)), np.linspace(0, 1, 5), indexing="ij")
    rise = high + .1 * t ** 2 + .42 * t ** 3 * np.clip(.35 - np.sin(a), 0, 1.35) / 1.35
    p = np.stack([r * t ** .8 * np.cos(a), r * .95 * t ** .8 * np.sin(a) * (1 + .1 * (np.sin(a) < 0)), rise], -1)
    deep = np.cross(np.gradient(p, axis=0), np.gradient(p, axis=1))                         # towards its hollow side, where its other face lies
    deep[0] = deep[-1] = deep[0] + deep[-1]
    inner = p + deep / np.maximum(np.linalg.norm(deep, axis=-1, keepdims=True), 1e-9) * (.008 * (t > 0) + .012 * ((t > 0) & (t < .6)) + .01 * (t == 1))[..., None]
    dim = (light(pad or tint) * (.5 + .5 * t[..., None] ** .8)).transpose(1, 0, 2)                                   # less light falls into the seat
    m.grid("plastic", p, tint=tint), m.grid("plastic", inner.transpose(1, 0, 2), tint=dim.reshape(-1, 3))
    m.quads("plastic", [[p[k, -1], inner[k, -1], inner[k + 1, -1], p[k + 1, -1]] for k in range(12)], tint=light(tint) * 1.25)


CHAIRS = dict(slats=_slats, garden=_garden, folding=_folding, deck=_deck, adirondack=_adirondack, shell=_shell)


def chair(m, x=0., y=0., z=0., turn=0., tint="white", kind="slats", pad=None, stuff="gloss"):
    """A light chair facing +y. kind: slats (kitchen or café, 120 triangles), garden (square arms, 90), folding (steel, 90), deck (a striped sling, 160), adirondack (220),
    shell (moulded plastic, 250). pad paints its seat or sling; garden and adirondack get a cushion for it, 64 more. The legs are open below: a chair that lies
    on its side needs a small face on each."""
    with m.at(x, y, z, turn=turn):
        CHAIRS[kind](m, tint, stuff, pad)


def folded_chairs(m, x=0., z=0., tints=("silver", "silver", "sky")):
    """Folding chairs put away against a wall, one on the other, in the wall's own frame: 70 triangles each."""
    for k, tint in enumerate(tints):
        with m.at(x + m.rnd(-.04, .04), -.28 - .06 * k, z, turn=180 + m.rnd(-2, 2), tip=14):
            _sticks(m, [((.2, 0, 0), (.2, 0, .93), .024, .024), ((.172, .026, .02), (.172, .026, .62), .02, .02)], ENAMEL, tint, True, "flat")
            box(m, ENAMEL, (-.2, -.008, .67), (.2, .008, .9), bevel=0, tint=tint), box(m, ENAMEL, (-.165, .014, .2), (.165, .03, .58), bevel=0, tint=tint)


def rocker(m, x=0., y=0., z=0., turn=0., tint="white", pad=None, rock=-5., stuff="gloss"):
    """A porch rocker with a tall slatted back. 300 triangles, with a cushion in the paint pad 360. rock tips it back by so many degrees."""
    a = math.radians(rock)
    with m.at(x, y, z + 1.05 * (1 - math.cos(a)) + .03 * math.sin(a), turn=turn, tip=rock):           # its runners are part of a circle and roll on the floor
        for s in (-.25, .25):
            sweep(m, stuff, [(-.016, -.022), (.016, -.022), (.016, .022), (-.016, .022)], [(s, c, .022 + (c + .03) ** 2 / 2.1) for c in np.linspace(-.56, .4, 7)], tint=tint)
        _sticks(m, [((.25, .24, .05), (.262, .26, .64), .036, .036), ((.25, -.22, .04), (.25, -.25, .44), .036, .036), ((.25, .23, .25), (.25, -.23, .25), .02, .02)], stuff, tint, True)
        _sticks(m, [((.25, -.25, .43), (.25, -.48, 1.1), .036, .036), ((.275, .31, .65), (.27, -.36, .66), .075, .02)], stuff, tint, True, "flat")
        _sticks(m, [((-.25, .2425, .22), (.25, .2425, .22), .02, .02), ((-.25, -.27, .5), (.25, -.27, .5), .05, .02)], stuff, tint)
        beam(m, stuff, (0, .27, .43), (0, -.25, .405), .53, .024, bevel=0, tint=tint), beam(m, stuff, (-.27, -.46, 1.04), (.27, -.46, 1.04), .13, .022, up=(0, -.34, .94), bevel=0, tint=tint)
        for k in np.linspace(-.18, .18, 5):
            beam(m, stuff, (k, -.27, .5), (k, -.447, 1.), .055, .012, up=(0, 1, .3), bevel=0, tint=tint, vary=.05)
        if pad:
            cloth.cushion(m, 0, .01, .43, .47, .46, .06, tint=pad, soft=.2, pinch=.02, plain=True)


def stool(m, x=0., y=0., z=0., high=.74, turn=None, tint="white", legs=None, back=False, stuff="gloss"):
    """A bar stool with a round seat and a ring to put one's feet on. 120 triangles, 180 with a low back, which then is at -y."""
    with m.at(x, y, z, turn=(0 if back else m.rnd(0, 90)) if turn is None else turn):
        lathe(m, stuff, [(0, high - .05), (.11, high - .05), (.17, high - .035), (.17, high - .006), (0, high)], seg=9, limit=50, tint=tint)
        foot = np.array([(math.cos(a), math.sin(a), 0) for a in np.radians((45, 135, 225, 315))])
        for f in foot:
            beam(m, stuff, f * .22, f * .1 + (0, 0, high - .03), .032, .032, up=(f[0], f[1], 0), bevel=0, cut=9., end="none", tint=legs or tint)
        sweep(m, stuff, [(-.011, -.011), (.011, -.011), (.011, .011), (-.011, .011)], foot * .185 + (0, 0, .25), closed=True, tint=legs or tint)
        if back:
            _sticks(m, [((.12, -.1, high - .03), (.15, -.19, high + .25), .028, .024)], stuff, legs or tint, True, "flat")
            a = np.radians(np.linspace(205, 335, 5))
            sweep(m, stuff, [(-.011, -.045), (.011, -.045), (.011, .045), (-.011, .045)], np.stack([.19 * np.cos(a), -.06 + .16 * np.sin(a), 0 * a + high + .25], -1), tint=tint)


# to sit side by side on ---------------------------------------------------------------------------------------

def bench(m, x=0., y=0., z=0., w=1.5, turn=0., tint="bottle", back=True, legs=None, stuff="gloss"):
    """A bench of boards on two frames. 180 triangles, without its back 90."""
    at, legs, far = w / 2 - .16, legs or tint, -.2 if back else -.13
    with m.at(x, y, z, turn=turn):
        for k in range(3):
            beam(m, stuff, (-w / 2, .17 - .15 * k, .44), (w / 2, .17 - .15 * k, .44), .138, .028, bevel=0, cut=9., tint=tint, vary=.06)
        _sticks(m, [((at, .22, .4), (at, -.2, .4), .045, .05)], stuff, legs, True, "flat")
        _sticks(m, [((at, .17, 0), (at, .17, .43), .045, .06), ((at, far, 0), (at, far + .01, .43), .045, .06)], stuff, legs, True)
        if back:
            _bench_back(m, w, at, stuff, tint, legs)


def _bench_back(m, w, at, stuff, tint, legs):
    _sticks(m, [((at, -.19, .42), (at, -.3, .9), .045, .05), ((at, .24, .64), (at, -.25, .66), .07, .03)], stuff, legs, True, "flat")
    _sticks(m, [((at, .17, .46), (at, .17, .63), .045, .05)], stuff, legs, True)
    for z in (.62, .8):
        y = -.19 - .11 * (z - .42) / .48 + .036
        beam(m, stuff, (-w / 2, y, z), (w / 2, y, z), .13, .024, up=(0, 1, .22), bevel=0, cut=9., tint=tint, vary=.06)


def swing(m, x=0., y=0., z=0., top=2.6, w=1.25, turn=0., tint="white", pad=None, sway=3., stuff="gloss"):
    """A slatted porch swing on ropes from two hooks in the ceiling, top above the floor at z. 250 triangles; pad lays a long cushion on it, 64 more."""
    with m.at(x, y, z + top, turn=turn, tip=sway), m.at(z=-top + .42):
        for k in range(3):
            beam(m, stuff, (-w / 2, .2 - .16 * k, .03), (w / 2, .2 - .16 * k, .03), .148, .022, bevel=0, cut=9., tint=tint, vary=.05)
        at = w / 2 - .05
        _sticks(m, [((at, .28, 0), (at, -.24, 0), .04, .045), ((at, -.2, 0), (at, -.34, .5), .034, .04), ((at, .29, .26), (at, -.28, .28), .07, .022)], stuff, tint, True, "flat")
        _sticks(m, [((at, .22, .03), (at, .22, .25), .035, .035)], stuff, tint, True)
        for z_, high in ((.14, .05), (.45, .08)):
            beam(m, stuff, (-at, -.2 - .28 * z_, z_), (at, -.2 - .28 * z_, z_), .022, high, up=(0, -.27, .96), bevel=0, cut=9., end="none", tint=tint)
        for c in np.linspace(.1 - w / 2, w / 2 - .1, 8):
            beam(m, stuff, (c, -.24, .14), (c, -.326, .45), .05, .01, up=(0, 1, .28), bevel=0, end="none", tint=tint, vary=.05)
        for s in (-at - .03, at + .03):
            knot = (s, -.02, .95)
            for a, b in (((s, .25, .0), knot), ((s, -.27, .27), knot), (knot, (s, 0, top - .42))):
                tube(m, "rope", [a, b], .011, 4, end="none")
        if pad:
            cloth.cushion(m, 0, .04, .04, w - .12, .46, .08, tint=pad, soft=.18, pinch=.01, plain=True)


def sofa(m, x=0., y=0., z=0., long=2.1, turn=0., pad="white", frame="varnish", tint=None, pillows=(), deep=.85):
    """An outdoor sofa on a timber frame, its back at -y. 130 triangles a seat and 50; pillows in so many paints lie on it, 64 each."""
    half, seats = long / 2, max(1, round(long / .75))
    with m.at(x, y, z, turn=turn), m.at(y=-deep / 2):
        blocks(m, frame, [(-half, 0, .1), (-half, -.06, 0), (-half - .06, -.06, 0), (half, -.06, 0)], [(half, deep, .26), (half, 0, .7), (-half, deep, .5), (half + .06, deep, .5)], "klrftb", tint or "white")
        for k in range(seats):
            a = -half + (k + .5) * long / seats
            cloth.cushion(m, a, deep * .5 + .03, .26, long / seats - .02, deep - .1, .17, tint=pad, soft=.2, pinch=.01, plain=True)
            flat = lambda p: np.maximum(p, (-np.inf, .002, -np.inf))          # where it would come out behind the back board it is pressed flat
            shaped(m, flat, cloth.cushion, a, .1, .42, long / seats - .04, .46, .16, tint=pad, tip=76, soft=.25, pinch=.02, plain=True)
        for k, paint in enumerate(pillows):
            cloth.cushion(m, (k - (len(pillows) - 1) / 2) * long / len(pillows) * .8, .26, .46, .42, .42, .13, tint=paint, tip=62, turn=m.rnd(-14, 14), plain=True)


# to lie on ----------------------------------------------------------------------------------------------------

def sunbed(m, x=0., y=0., z=0., turn=0., pad="white", tint="white", up=32., pillow=None, towel=None, stuff="gloss"):
    """A broad sun bed with its foot to +y: a low frame, a mattress in three parts, its back propped up by so many degrees. 250 triangles, a pillow 64, a towel 18."""
    c, s, hinge = math.cos(math.radians(up)), math.sin(math.radians(up)), -.25
    with m.at(x, y, z, turn=turn):
        blocks(m, stuff, [(a, b, 0) for a in (-.34, .27) for b in (-.9, .84)], [(a + .07, b + .07, .17) for a in (-.34, .27) for b in (-.9, .84)], "klrf", tint)
        blocks(m, stuff, [(-.36, -.98, .17)], [(.36, .98, .25)], "klrftb", tint)
        for far in (.63, .05):
            cloth.cushion(m, 0, far, .25, .68, .6, .1, tint=pad, soft=.2, pinch=.01, plain=True)
        cloth.cushion(m, 0, hinge - .36 * c - .05 * s, .25 + .36 * s, .68, .76, .1, tint=pad, tip=-up, soft=.2, pinch=.01, plain=True)
        beam(m, stuff, (0, hinge - .025 * s, .25 - .025 * c), (0, hinge - .74 * c - .025 * s, .25 + .74 * s - .025 * c), .66, .025, bevel=0, cut=9., tint=tint)
        if pillow:
            cloth.cushion(m, 0, hinge - .58 * c - .12 * s, .36 + .56 * s, .46, .24, .12, tint=pillow, tip=-up, plain=True)
        if towel:
            q, r = np.meshgrid((-.37, -.33, .33, .37), (.9, .5, .1, -.2))
            cloth.sheet(m, np.stack([q, r, .372 - .09 * (np.abs(q) > .35)], -1), "plain", towel, "white", "ends")


def hammock(m, a=(-2., 0, 1.5), b=(2., 0, 1.5), low=.5, wide=1.2, tint="red", second="cream"):
    """A striped hammock slung from a to b, its ends gathered by cords. low is how high its middle hangs over the frame's floor, not how far it sags. 160 triangles."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    line, side = hang(a, b, (a[2] + b[2]) / 2 - low, 60), unit(np.array([a[1] - b[1], b[0] - a[0], 0]))
    u, v = np.meshgrid(np.linspace(0, 1, 8), np.linspace(-1, 1, 7), indexing="ij")
    full = np.sin(u * math.pi)
    deep, turn = wide * (.46 + .54 * full ** .8) / 2.2, v * (.95 + .25 * full)
    p = line[np.round(14 + 32 * u).astype(int)] + side * (deep * np.sin(turn))[..., None]
    p[..., 2] += deep * (1 - np.cos(turn)) * (.75 + .25 * np.abs(2 * u - 1) ** 3)
    cloth.sheet(m, p, "plain", tint, second, "down", fold=.16)
    for row, end, ring in ((p[0], a, line[5]), (p[-1], b, line[-6])):
        for q in row[::2]:
            rod(m, "rope", ring, q, .005, 3, end="none")
        rod(m, "rope", ring, end, .011, 4)


# tables -------------------------------------------------------------------------------------------------------

def table(m, x=0., y=0., z=0., w=1.2, d=.8, high=.74, turn=0., tint="white", stuff="gloss", legs=None, leg=.06):
    """A table on four legs with a rail under its top. 90 triangles."""
    a, b = w / 2 - .05, d / 2 - .05
    with m.at(x, y, z, turn=turn):
        box(m, stuff, (-w / 2, -d / 2, high - .03), (w / 2, d / 2, high), bevel=.006, tint=tint)
        four = [(p, q) for p in (-a, a) for q in (-b, b)]
        blocks(m, stuff, [(p - leg * (p > 0), q - leg * (q > 0), 0) for p, q in four], [(p + leg * (p < 0), q + leg * (q < 0), high - .03) for p, q in four], "klrf", legs or tint or "white")
        blocks(m, stuff, [(-a + .01, -b + .01, high - .11)], [(a - .01, b - .01, high - .03)], "klrfb", legs or tint or "white")


def round_table(m, x=0., y=0., z=0., r=.34, high=.74, tint="white", top="gloss", foot="black", things=0):
    """A round café table on an iron foot. 130 triangles; things puts so many cups and glasses on it, 20 each. top may be "marble", "varnish" or "steel"."""
    with m.at(x, y, z):
        lathe(m, top, [(0, high - .028), (r, high - .028), (r, high - .006), (r - .008, high), (0, high)], seg=14, limit=40, tint=tint)
        lathe(m, "iron", [(.2, 0), (.19, .02), (.032, .05), (.026, high - .026)], seg=8, limit=50, tint=foot)
        for k in range(things):
            a = k * 2.4 + m.rnd(-.4, .4)
            at, tall = (r * .55 * math.cos(a), r * .55 * math.sin(a), high + .001), m.chance(.5)
            lathe(m, "smooth", [(.022, 0), (.036, .065), (0, .05)] if not tall else [(.026, 0), (.034, .13), (0, .12)], *at, 7, limit=60, tint="white" if not tall else m.pick(("orange", "lime", "butter", "coral")))
