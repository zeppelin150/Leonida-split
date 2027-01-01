"""What bodies roll on and what is bolted to them: wheels with tread, axles, frames, lamps, bumpers, mirrors, seats, steering wheels."""
import math

import numpy as np

from parts.fittings import hoop
from parts.wear import stain
from shop.letters import flat, lay, moved
from shop.outline import oblong, rounded
from shop.solids import beam, box, lathe, rod, sweep, tube


def wheel(m, x, y, z=.41, s=1, r=.41, wide=.23, rim="#8f8d86", holes=8, lugs=True, hub="#5d5a52", mud="#6f6250", bare=False, seg=18):
    """A wheel with its axle along x, its outer side towards s. bare leaves only the rim, for one that burned. 900 triangles, 300 bare."""
    a, h = r * .6, wide / 2
    with m.at(x, y, z, lean=90 * s), m.at(turn=m.rnd(0, 90)):
        if bare:
            lathe(m, "steel", [(a, -h + .01), (a * 1.04, -h), (a * .9, -h + .03), (a * .88, h - .05), (a * .96, h - .02), (a * 1.05, h), (a, h + .004), (a * .94, h - .014)], seg=seg, limit=50, tint=rim)
        lathe(m, "steel", [(a * 1.04, h - .006), (a * .96, h - .012), (a * .9, h - .045), (a * .78, h - .075), (a * .62, h - .05), (a * .42, h - .045), (a * .36, h - .02), (a * .3, h - .012), (0, h - .01)],
              seg=seg, limit=32, tint=rim)
        lathe(m, "steel", [(a * .24, h - .012), (a * .23, h + .018), (a * .16, h + .026), (0, h + .026)], seg=9, limit=40, tint=hub)
        lathe(m, "iron", [(0, -h + .05), (a * .84, -h + .05), (a * .9, -h + .01), (a * 1.04, -h + .001)], seg=seg, limit=40, tint="#3b352f")
        for k in range(holes):
            with m.at(turn=360 / holes * k), m.at(a * .7, 0, h - .0605, lean=-9):
                m.put("iron", [(0, 0, 0)] + [(.021 * math.cos(t), .034 * math.sin(t), .0016) for t in np.linspace(0, math.tau, 8)[:-1]], [(0, j, j % 7 + 1) for j in range(1, 8)],
                      np.repeat([[0, 0, 1.]], 8, 0), tint="black")
        for k in range(5):
            t = math.tau * k / 5
            rod(m, "steel", (a * .32 * math.cos(t), a * .32 * math.sin(t), h - .02), (a * .32 * math.cos(t), a * .32 * math.sin(t), h + .004), .01, 5, tint="#4b4640")
        if not bare:
            _tyre(m, r, a, h, mud, lugs, seg + 4)


def _tyre(m, r, a, h, mud, lugs, seg):
    """The rubber round a wheel: a carcass, lugs, a dusting of mud."""
    low = r - .012 * lugs
    wall = [(a, .96), (a * 1.08, 1.04), ((a + r) / 2, 1.1), (r * .94, 1.02), (low, .84)]
    lathe(m, "rubber", [(p, -h * q) for p, q in wall] + [(low + .004, 0)] + [(p, h * q) for p, q in wall[::-1]], seg=seg, limit=42, tint="#8b857c")
    lathe(m, "rubber", [(a * 1.3, h * 1.088), (a * 1.27, h * 1.102), (a * 1.24, h * 1.078)], seg=seg, limit=20, tint=mud)          # the maker's ring, where mud stays
    if lugs:
        _lugs(m, low - .002, r, h)


def _lugs(m, low, top, h, count=26):
    """Blocks of tread in two staggered rows, each with slanted sides."""
    a = np.repeat(np.arange(count) * math.tau / count, 2) + np.tile([0, math.pi / count], count)
    side = np.tile([-1., 1.], count)
    half, out = math.tau / count * .31, []
    for da, across, r in [(-half, .05, low), (half, .05, low), (half, .83, low), (-half, .83, low), (-half * .8, .1, top), (half * .8, .1, top), (half * .8, .8, top - .004), (-half * .8, .8, top - .004)]:
        t = a + da + .25 * half * across * side
        out.append(np.stack([r * np.cos(t), r * np.sin(t), side * across * h], -1))
    p = np.stack(out, 1)
    faces = np.array([(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    q = p[:, faces]
    q[side < 0] = q[side < 0][:, :, ::-1]
    m.quads("rubber", q.reshape(-1, 4, 3), tint="#a39c90")


def frame(m, back, front, axles=(1.674, -1.674), z=.5, wide=.42, r=.41, tint="#2f2a26", exhaust=1, tank=True, tyres=None, track=.84, solid=(True, False)):
    """A ladder frame with its axles, springs, shaft, tank and exhaust: what one sees from the gutter. solid: whether the front and the rear axle show a
    thick ball in the middle. 900 triangles."""
    look = dict(tint=tint, bevel=0)
    for s in (1, -1):
        beam(m, "iron", (s * wide, back, z), (s * wide, front, z), .06, .13, **look)
        for y in axles:
            leaf = [(s * (wide + .1), y + d, z - .03 - .12 * (1 - (d / .6) ** 2)) for d in (-.6, -.3, 0, .3, .6)]
            sweep(m, "rust", [(-.03, -.022), (.03, -.022), (.03, .022), (-.03, .022)], leaf, tint="#7b685c")
            rod(m, "iron", (s * (wide + .08), y - .1, r), (s * (wide - .05), y - .26, z + .1), .025, 6, tint="#4a4a44")
    for y in np.linspace(back + .1, front - .1, 6):
        beam(m, "iron", (-wide, y, z), (wide, y, z), .08, .08, **look)
    for y, ball in zip(axles, solid):
        rod(m, "iron", (-track + .12, y, r), (track - .12, y, r), .042, 8, tint="#3a322c")
        if ball:
            lathe(m, "iron", [(0, -.14), (.09, -.12), (.135, 0), (.09, .12), (0, .14)], .12, y, r, seg=9, tint="#3a322c")
    rod(m, "iron", (0, axles[0] - .5, z - .03), (.1, axles[1] + .1, r), .035, 7, tint="#40372f")
    box(m, "iron", (-.24, axles[0] - .4, .3), (.24, axles[0] + .35, .7), .03, tint="#2a2623")
    if tank:
        box(m, "iron", (-.36, axles[1] + .55, .3), (-.02, axles[1] + 1.25, .5), .03, tint="#3b352f")
    x = exhaust * .3
    tube(m, "rust", [(x * .8, axles[0] - .2, .4), (x, .5, .36), (x, -.4, .36)], .026, 6, tint="#a08878")
    with m.at(x, -.4, .36, tip=90):
        lathe(m, "rust", [(.026, 0), (.075, .02), (.08, .05), (.08, .5), (.075, .53), (.026, .55)], seg=9, tint="#a89684")
    tube(m, "rust", [(x, -.95, .36), (x * 1.5, axles[1] + .5, .44), (x * 2, axles[1] + .1, .56), (x * 2.1, axles[1] - .3, .46), (x * 2.1, back - .04, .4)], .024, 6, tint="#8d7464")


# the face ---------------------------------------------------------------------------------------------------------

def lamp_square(m, x, y, z, w=.19, h=.14, s=1, broken=False, bezel="#26231f"):
    """A sealed square lamp in its frame, looking to +y."""
    with m.at(x, y, z, turn=180):
        sweep(m, "steel", [(-.012, 0), (.012, 0), (.012, .03), (-.004, .03)], [(a, 0, b) for a, b in rounded(w, h, .02, 2)], up=(0, -1, 0), closed=True, tint=bezel)
        box(m, "chrome", (-w / 2, .02, -h / 2), (w / 2, .03, h / 2), 0, hide="lrtbf", tint="#6b6f6c")
        if not broken:
            bulge = lambda u, v: .028 * (1 - u ** 4) * (1 - v ** 4)
            u, v = np.meshgrid(np.linspace(-1, 1, 5), np.linspace(-1, 1, 4))
            m.grid("plastic", np.stack([u * w / 2, .008 - bulge(u, v), v * h / 2], -1), tint="#cfd6d2")
            for k in range(1, 5):
                beam(m, "plastic", (w * (k / 5 - .5), -.0195, -h * .36), (w * (k / 5 - .5), -.0195, h * .36), .004, .006, (0, 1, 0), 0, tint="#9fa8a5")


def lamp_round(m, x, y, z, r=.09, broken=False, ring="#8f8c84"):
    """A round lamp in a pressed ring, looking to +y."""
    with m.at(x, y, z, tip=-90):
        lathe(m, "chrome", [(r * .8, -.01), (r * 1.22, -.01), (r * 1.2, .012), (r * 1.04, .024), (r * .98, .012)], seg=18, limit=50, tint=ring)
        if broken:
            _dead(m, r)
        else:
            lathe(m, "chrome", [(r, .01), (r * .6, -.03), (0, -.045)], seg=12, limit=60, tint="#55585a")
            lathe(m, "plastic", [(r, .012), (r * .7, .026), (r * .35, .032), (0, .034)], seg=18, limit=60, tint="#d3dad5")
            for k in (-2, -1, 0, 1, 2):
                c = math.sqrt(1 - (k * .36) ** 2) * r * .9
                beam(m, "plastic", (k * .36 * r, -c, .0335 - .006 * abs(k)), (k * .36 * r, c, .0335 - .006 * abs(k)), .004, .004, (0, 0, 1), 0, 9., tint="#a2aba7")


def _dead(m, r):
    """What is left in the ring of a lamp that was shot out: a black hole with a socket, two wires, splinters round the edge."""
    lathe(m, "iron", [(r, .0125), (r * .8, .0085), (0, .007)], seg=18, limit=70, tint="#171412")
    lathe(m, "chrome", [(r * .22, .008), (r * .2, .018), (r * .12, .02), (0, .016)], r * .1, -r * .15, 0, seg=9, tint="#6e6a5c")
    for k, paint in enumerate(("#8f2a22", "#3b3a38")):
        tube(m, "rubber", [(r * (.1 + .1 * k), -r * .15, .017), (r * (.3 - .5 * k), r * .1, .03), (r * (.35 - .8 * k), r * (.5 + .2 * k), .026 + .012 * k)], .0035, 4, tint=paint)
    for a, far in ((.5, .72), (.95, .5), (2.9, .8), (4.3, .62), (4.72, .85)):
        p = np.array([(math.cos(a + d) * q * r, math.sin(a + d) * q * r, .0145 + .003 * (q < .9)) for d, q in ((-.24, .99), (.2, .99), (.16 * (-1) ** int(far * 10), far))])
        m.put("plastic", p, [(0, 1, 2)], np.repeat([[0, 0, 1.]], 3, 0), tint="#d3dad5")


def block_lamp(m, lo, hi, tint="red", cells=(), bevel=.008):
    """A tail lamp or a blinker: a block of ribbed plastic in one or more colours from lo to hi, cells being (share of its height, paint) from below."""
    at, (z0, z1) = 0., (lo[2], hi[2])
    for share, paint in cells or ((1., tint),):
        box(m, "plastic", (lo[0], lo[1], z0 + (z1 - z0) * at), (hi[0], hi[1], z0 + (z1 - z0) * (at + share) - .002), bevel, tint=paint)
        at += share


def bumper(m, y, z, half, s=1, high=.16, deep=.09, wrap=.22, stuff="chrome", tint="#8a8880", bend=.05, knock=0., rusty=.5):
    """A pressed bumper across a nose (s=1) or a tail (-1), its ends wrapped round the corners. knock pushes one end in."""
    h = high / 2
    line = [(-half, y - s * wrap, z), (-half, y - s * .05, z), (-half + .05, y, z), (0, y + s * bend, z), (half - .05, y - knock * .4, z), (half, y - s * .05 - knock, z), (half - knock, y - s * wrap, z)]
    form = [(0, -h), (.016, -h * 1.02), (.03, -h * .6), (.034, 0), (.03, h * .6), (.016, h * 1.02), (0, h), (-.012, h * .9), (-.004, 0), (-.012, -h * .9)]
    sweep(m, stuff, form, line if s < 0 else line[::-1], limit=50, tint=tint)
    for x in (-.4, .4):
        beam(m, "iron", (x, y - s * .35, z), (x, y + s * .01, z), .06, .08, None, 0, tint="#2f2a26")
    with m.at(0, y + s * (bend + .036), 0, turn=180 if s > 0 else 0):
        for x in (-half * .8, -half * .4, half * .55, half * .86):
            stain(m, "rustwide", x, z + h * .8, .22, high * .8, rusty, y=abs(x) / half * bend + .004)


def plate(m, x, y, z, s=1, number="ROSA 4417", lean=0., tip=0.):
    """A number plate of Islas del Sol: white, sea green along its foot, its number stamped in dark blue. 250 triangles."""
    with m.at(x, y, z, turn=180 if s > 0 else 0), m.at(tip=tip, lean=lean):
        box(m, "steel", (-.155, 0, -.06), (.155, .004, .06), .002, tint="#dedbd0")
        words = moved(lay(number, "plain", fit=(.27, .06)), 0, .006)
        flat(m, "steel", [("#3d8f86", [[oblong(.3, .016, 0, -.046)]]), ("#22344f", words), ("#3d8f86", moved(lay("ISLAS DEL SOL", "small", .012), 0, .047))], -.0012)


def mirror(m, x, y, z, s=1, w=.13, h=.17, tint="#23211f", lean=0.):
    """A door mirror on two bent arms."""
    with m.at(x, y, z, turn=0, lean=lean):
        for k in (.02, h * .8):
            tube(m, "steel", [(-s * .02, 0, k), (s * .08, .03, k + .01), (s * .13, .03, k + .01)], .007, 5, tint="#35312d")
        with m.at(s * .17, .03, h / 2, turn=s * 12):
            box(m, "steel", (-w / 2, -.02, -h / 2), (w / 2, .025, h / 2), .014, tint=tint)
            box(m, "chrome", (-w / 2 + .01, -.0215, -h / 2 + .01), (w / 2 - .01, -.014, h / 2 - .01), 0, hide="f", tint="#8d9a9e")


def handle(m, x, y, z, s=1, stuff="chrome", tint="#8f8d88"):
    """A door handle in its dish, and the lock beside it."""
    box(m, "iron", (min(x, x + s * .002), y - .075, z - .025), (max(x, x + s * .002), y + .075, z + .025), 0, tint="#1c1a18")
    beam(m, stuff, (x + s * .016, y - .065, z + .008), (x + s * .016, y + .065, z + .008), .016, .026, None, .004, tint=tint)
    with m.at(x, y - .105, z, lean=90 * s):
        lathe(m, stuff, [(.013, 0), (.011, .006), (0, .006)], seg=8, tint=tint)


# the inside ---------------------------------------------------------------------------------------------------------

def seat(m, x, y, z, w=1.2, tint="#4b3a2e", high=.52, torn=True, stuff="plastic"):
    """A bench of old vinyl, sewn in pipes, its foam coming out. 600 triangles."""
    n = max(3, round(w / .16))
    for k in range(n):
        a, b = x - w / 2 + w * k / n, x - w / 2 + w * (k + 1) / n
        box(m, stuff, (a, y - .26, z), (b, y + .25, z + .15), .03, tint=tint, vary=.06)
        with m.at(0, y - .24, z + .1, tip=-11):
            box(m, stuff, (a, -.13, 0), (b, 0, high), .03, tint=tint, vary=.06)
    if torn:
        for _ in range(2):
            with m.at(x + m.rnd(-w * .3, w * .3), y - .232, z + m.rnd(.3, .45), turn=m.rnd(-4, 4), tip=-11), m.at(lean=m.rnd(-60, 60)):
                box(m, "canvas", (-.05, 0, -.02), (.06, .012, .025), .006, tint="#c9a95c")


def steering(m, x, y, z, r=.19, tilt=62., tint="#1e1c1a"):
    """A steering wheel on its column, three spokes."""
    with m.at(x, y, z, tip=tilt):
        hoop(m, (0, 0, 0), (0, 0, 1), r, .012, "plastic", 14, tint)
        for a in (90, 210, 330):
            t = math.radians(a)
            beam(m, "plastic", (0, 0, -.02), (r * math.cos(t), r * math.sin(t), 0), .03, .012, (0, 0, 1), 0, tint=tint)
        lathe(m, "plastic", [(0, -.03), (.05, -.03), (.055, -.005), (.03, .012), (0, .014)], seg=9, tint=tint)
        rod(m, "iron", (0, 0, -.45), (0, 0, -.02), .025, 7, tint="#2b2826")


def dashboard(m, half, y, z, tint="#2c2a27", x=-.34):
    """A dashboard from side to side, hooded over its dials, with a box open at the other end."""
    form = [(0, -.22), (.1, -.2), (.13, -.02), (.06, .03), (-.18, .035), (-.18, -.22)]
    sweep(m, "plastic", form, [(-half, y, z), (half, y, z)][::-1], limit=30, caps="all", tint=tint)
    with m.at(x, y - .134, z - .1, tip=-8):
        box(m, "plastic", (-.16, -.004, -.06), (.16, .01, .06), .006, tint="#161514")
        for k in (-.08, .06):
            with m.at(k, -.006, 0, tip=90):
                lathe(m, "chrome", [(.046, 0), (.042, .006), (.038, .002)], seg=12, tint="#8b8880")
                lathe(m, "plastic", [(.038, .001), (0, .001)], seg=12, tint="#d8d3c2")
    box(m, "iron", (half - .5, y - .137, z - .17), (half - .16, y - .125, z - .05), .004, tint="#121110")

