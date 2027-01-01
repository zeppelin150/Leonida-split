"""What floats about after a flight came down short: a life raft and an escape slide of Air Manana's, and a fisherman's paddle board that something has had a bite of."""
import math

import numpy as np

from parts import beach, household, household_more, marine_more
from shop.colour import tint as light
from shop.finish import noise
from shop.letters import flat, lay, moved, onto
from shop.mesh import unit
from shop.solids import beam, box, rod, tube

ORANGE, YELLOW, GREY, LINE = "#e0702a", "#e2b32c", "#4a4f54", "#e9e4d6"


def puffed(m, path, r, stuff="plastic", tint=YELLOW, seams=.9, seg=10, closed=True, soft_=1., up=(0, 0, 1.), bands=(), band=GREY):
    """A tube of rubber cloth blown up: pinched a little at its seams, creased where it bends, flat under its own weight. path are points, a closed ring if closed;
    bands the numbers of those where a strip is glued round it."""
    path = np.asarray(path, float)
    way = unit(np.roll(path, -1, 0) - np.roll(path, 1, 0)) if closed else unit(np.gradient(path, axis=0))
    side = unit(np.cross(way, up))
    top = np.cross(side, way)
    along = np.append(0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1)))
    pinch = 1 - .06 * np.exp(-((along / seams + .5) % 1 - .5) ** 2 / .002)
    a = np.linspace(0, math.tau, seg + 1)
    off = side[:, None] * np.cos(a)[None, :, None] + top[:, None] * np.sin(a)[None, :, None]
    fold = 1 - soft_ * .07 * (noise((path[:, None] + off * r).reshape(-1, 3), .2, 3).reshape(len(path), -1) - .35)
    fold[:, -1] = fold[:, 0]
    net = path[:, None] + off * (r * pinch[:, None] * fold)[..., None]
    if closed:
        net = np.concatenate([net, net[:1]])
    shade = .78 + .4 * noise(net.reshape(-1, 3), .5, 7)[:, None]
    m.grid(stuff, net[:, ::-1], tint=np.clip(np.array(light(tint)) * shade, 0, 1)[np.arange(shade.size).reshape(net.shape[:2])[:, ::-1].ravel()])
    for k in bands:
        ring = off[k] * (r * pinch[k] * fold[k] + .005)[:, None]
        m.grid(stuff, np.array([path[k] - way[k] * .035 + ring, path[k] + way[k] * .035 + ring])[:, ::-1], tint=band)
    return net


def polygon(r, n, z, per=5, ease=.16):
    """A ring of straight lengths with eased corners, as rafts are glued."""
    a = np.linspace(0, math.tau, n * per + 1)[:-1]
    k = math.pi / n
    far = math.cos(k) / np.cos((a + k) % (2 * k) - k)
    return np.column_stack([r * (far * (1 - ease) + ease) * np.cos(a), r * (far * (1 - ease) + ease) * np.sin(a), np.full(len(a), z)])


def raft(m):
    """Ten-sided, two tubes high, a roof over half of it, and ten days' worth of everything for one."""
    for z, tint, band in ((.005, GREY, "#33383c"), (.275, ORANGE, "#b8431f")):
        puffed(m, polygon(1.82, 10, z), .152, tint=tint, seams=1.1, soft_=2., bands=range(0, 50, 5), band=band)
    u, v = np.meshgrid(np.linspace(0, math.tau, 31), np.linspace(1., 0, 6), indexing="ij")
    lumps = lambda x, y: .07 + .035 * np.sin(x * 4 + y) * np.sin(y * 3.4 - x)
    p = np.stack([1.78 * v * np.cos(u), 1.78 * v * np.sin(u), lumps(1.78 * v * np.cos(u), 1.78 * v * np.sin(u))], -1)
    m.both("plastic", p[:, ::-1], thick=.02, tint="#565c60", under="#3c4043")
    canopy(m), rigging(m), kit(m)
    for turn, words in ((-90, "AIR MANANA"), (54, "LIFE RAFT|46 PERSONS"), (162, "46 PERSONS")):
        with m.at(0, 0, 0, turn=turn + 90), m.at(0, -1.745, 0):
            rows = lay(words.replace("MANANA", "MA\u00d1ANA"), "stencil", fit=(.92, .145), fine=.05)
            flat(m, "plastic", [("#26221e", moved(rows, 0, .325))], cuts=[[(x, 0), (x, 1)] for x in np.arange(-.5, .5, .09)] + [[(-1, z), (1, z)] for z in (.24, .28, .32, .36, .4)], over=onto(m, .004, 0, .2))


def canopy(m):
    """Orange cloth from an air-filled arch down to the ring, sagging between, one flap rolled up and tied."""
    a = np.linspace(0, math.pi, 17)
    arch = np.column_stack([1.8 * np.cos(a), -.02 + .0 * a, .36 + 1.02 * np.sin(a) ** .85])
    puffed(m, arch, .075, tint=GREY, closed=False, seams=.7, seg=8, up=(0, 1., 0))
    u = np.linspace(0, math.pi, 25)
    top = np.column_stack([1.78 * np.cos(u), .04 + 0 * u, .4 + 1.03 * np.sin(u) ** .85])
    low = polygon(1.86, 10, .4, per=30)[:151][np.linspace(0, 150, 25).astype(int)]
    net = []
    for v in np.linspace(0, 1, 9):
        sag = .2 * math.sin(math.pi * v) * np.sin(u) - .035 * math.sin(math.pi * v) * np.abs(np.sin(u * 4.5)) ** .5
        row = low * (1 - v) + top * v + np.column_stack([0 * u, .25 * sag + .3 * math.sin(math.pi * v) * np.sin(u), sag])
        net.append(row)
    net = np.array(net)
    shade = .8 + .4 * noise(net.reshape(-1, 3), .6, 3)[:, None] - .12 * (np.abs(np.sin(np.tile(u, 9) * 4.5)) < .3)[:, None]
    m.both("canvas", net, thick=.012, tint=np.clip(np.array(light(ORANGE)) * shade, 0, 1), under="#a85a2c")
    roll = [(1.5 * math.cos(s), -.1, .5 + .86 * math.sin(s) ** .85) for s in np.linspace(.35, 1.45, 9)]
    tube(m, "canvas", roll, [.03, .045, .05, .047, .052, .046, .05, .045, .03], 8, tint=ORANGE)
    for k in (2, 5, 7):
        x, y, z = roll[k]
        tube(m, "canvas", [(x + .056 * math.cos(s), y + .012, z + .056 * math.sin(s)) for s in np.linspace(0, math.tau, 9)], .008, 4, end="none", tint=LINE)
    for s in (.5, 1.1, 2.05, 2.65):          # bright tape on the roof
        b = [np.array([np.interp(s + d, u, net[k, :, j]) for j in range(3)]) + (0, .004, .005) for d in (-.035, .035) for k in (4, 5, 6)]
        m.both("plastic", np.array([b[:3], b[3:]])[::-1], thick=.0003, tint="#dfe3e0")


def rigging(m):
    """Lines looped round both sides through patches, a ladder of webbing, the cord that set it off."""
    for r, z, drop in ((1.97, .2, .07), (1.665, .3, .07)):
        for k in range(10):
            a, b = k * math.tau / 10, (k + 1) * math.tau / 10
            p, q = (np.array((r * math.cos(s), r * math.sin(s), z)) for s in (a, b))
            line = [p + (q - p) * t + (0, 0, -drop * 4 * t * (1 - t)) + (p + q) / 2 * .03 * (r > 1.8) * math.sin(math.pi * t) for t in np.linspace(0, 1, 6)]
            tube(m, "rope", line, .0085, 4, end="none", tint=LINE)
            with m.at(*p, turn=math.degrees(a) + (90 if r > 1.8 else -90)):
                box(m, "rubber", (-.06, -.012, -.05), (.06, .02, .05), bevel=.012, tint=GREY)
    for k in range(3):
        z, y = .22 - k * .17, -1.99 - .01 * k
        beam(m, "canvas", (-.24, y, z), (.24, y, z), .012, .045, tint=LINE, bevel=0)
    for x in (-.22, .22):
        beam(m, "canvas", (x, -1.98, .36), (x, -2.01, -.14), .045, .012, up=(0, 1, 0), tint="#c9c2ae", bevel=0)
    tube(m, "rope", [(.9, -1.75, .3), (1., -2.0, .12), (1.3, -2.04, .004), (1.55, -2.1, -.005), (1.8, -2.05, -.09)], .01, 5, tint=LINE)


def kit(m):
    """A bag of stores opened in a hurry, water in packets, a paddle, a torch gone flat, one shoe."""
    with m.at(-.75, .95, .1, turn=25):
        box(m, "canvas", (-.3, -.2, 0), (.3, .2, .2), bevel=.06, tint="#d8542c")
        box(m, "canvas", (-.24, -.215, .13), (.24, .1, .212), bevel=.03, tint="#b8431f")
        for x in (-.15, .15):
            box(m, "canvas", (x - .02, -.215, 0), (x + .02, .212, .216), bevel=.005, tint=GREY)
    for k in range(7):
        with m.at(-.1 + m.rnd(-.35, .45), .75 + m.rnd(-.35, .4), .115, turn=m.rnd(0, 360), tip=m.rnd(-8, 8)):
            box(m, "plastic", (-.06, -.045, 0), (.06, .045, .022), bevel=.01, tint=m.pick(("#cfe2ea", "#cfe2ea", "#e8e4d8")))
    beach.paddle(m, (.55, -.75, .13), (1.05, .65, .16), tint="silver", blade="orange", both=False)
    household_more.flashlight(m, .1, .1, .13, 70, tint="yellow")
    with m.at(.45, .95, .11, turn=-50):
        box(m, "plastic", (-.045, -.13, 0), (.045, .13, .03), bevel=.012, tint="#2c2826")
        box(m, "plastic", (-.04, -.13, .03), (.04, -.02, .085), bevel=.02, tint="#3a2c26")
        box(m, "plastic", (-.04, .05, .03), (.04, .12, .05), bevel=.012, tint="#3a2c26")


# the slide -----------------------------------------------------------------------------------------------------------------------------

def slide(m):
    """Nine metres of it, afloat face up as people left it, one side going soft."""
    bend = lambda y: .05 * np.sin(y * .7 + .4)
    _rails(m, bend), _floor(m, bend), straps(m, bend)
    with m.at(.88, 0, 0, turn=90):
        cuts = [[(x, 0), (x, 1)] for x in np.arange(-3.9, 4, .12)] + [[(-5, z), (5, z)] for z in (.16, .2, .24, .28, .32)]
        for words, size, x, ink in (("AIR MA\u00d1ANA", (1.7, .2), 2., "#26221e"), ("JUMP. DO NOT SIT. DO NOT FILM.", (2.6, .13), -1.7, "#a8281c")):
            flat(m, "plastic", [(ink, moved(lay(words, "stencil", fit=size, fine=.06), x, .235))], cuts=cuts, over=onto(m, .004, .1, .5))


def _rails(m, bend):
    """The long tubes, closed at both ends, and the cross tubes between them."""
    ys = np.linspace(-4.28, 4.28, 40)
    for s, r in ((1, .2), (-1, .2)):
        limp = (.45 * np.exp(-((ys + 1.9) / 1.1) ** 2)) if s < 0 else 0 * ys          # where it leaks
        path = np.column_stack([s * .88 + bend(ys) - .1 * limp, ys, .195 - .1 * limp + .015 * np.sin(ys * 2.1 + s)])
        net = puffed(m, path, r, tint=YELLOW, closed=False, seams=1.2, soft_=2.4, seg=10, bands=range(5, 39, 7), band="#b8821a")
        for end, flip in ((net[0], 1), (net[-1], -1)):
            mid = end.mean(0) + (0, -.07 * flip, 0)
            m.grid("plastic", np.array([end, end * .5 + mid * .5 + (0, -.03 * flip, 0), np.repeat(mid[None], len(end), 0)])[::1 if flip > 0 else -1], tint=YELLOW)
    for y, r in ((-4.2, .15), (-2.1, .1), (0., .1), (2.1, .1), (4.2, .17)):
        puffed(m, np.column_stack([np.linspace(-.8, .8, 9) + bend(y), np.full(9, y), np.full(9, .13)]), r, tint=YELLOW if abs(y) > 4 else GREY, closed=False, seams=.8, seg=8)


def _floor(m, bend):
    """The grey cloth one slides on, creased, with a pale line down each side."""
    u, v = np.meshgrid(np.linspace(-.76, .76, 13), np.linspace(-4.2, 4.2, 35))
    sag = .215 + .03 * np.cos(v * 3) - .05 * np.cos(u / .76 * 1.5) + .014 * np.sin(u * 9 + 4 * np.sin(v * 1.3)) * np.sin(v * 5)
    shade = .8 + .4 * noise(np.stack([u, v, u * 0], -1).reshape(-1, 3), .7, 5)[:, None]
    m.both("plastic", np.stack([u + bend(v), v, sag], -1), thick=.015, tint=np.array(light("#6a7174")) * shade, under="#5d6366")
    for x in (-.25, .25):
        line = [(x + bend(y), y, .215 + .03 * math.cos(y * 3) - .05 * math.cos(x / .76 * 1.5) + .012) for y in np.linspace(-4.05, 4.05, 28)]
        m.grid("plastic", np.array([[np.array(p) + (d, 0, .006) for d in (-.035, .035)] for p in line]), tint=LINE)


def straps(m, bend):
    """Handles along both tubes, the girt with its bar that held it to the door, a pouch and the gas bottle under the head, and a line that trails."""
    for s in (-1, 1):
        for y in np.arange(-3.6, 3.9, 1.2):
            x = s * .88 + bend(y)
            tube(m, "canvas", [(x + s * .05, y - .17, .39), (x + s * .06, y - .1, .425), (x + s * .06, y + .1, .425), (x + s * .05, y + .17, .39)], .014, 5, tint=GREY)
            for d in (-.18, .18):
                box(m, "rubber", (x + s * .05 - .05, y + d - .05, .37), (x + s * .05 + .05, y + d + .05, .402), bevel=.012, tint="#b8902a")
    u, v = np.meshgrid(np.linspace(-.62, .62, 9), np.linspace(0, 1, 6))
    girt = np.stack([u, 4.25 + .22 * v, .3 - .28 * v ** 2 + .03 * np.sin(u * 7 + v * 4)], -1)
    m.both("canvas", girt, thick=.01, tint="#d9d4c4")
    rod(m, "steel", (-.75, 4.47, .02), (.75, 4.46, .03), .02, 8, tint="silver")
    for x in (-.45, .45):
        beam(m, "canvas", (x, 4.1, .345), (x, 4.44, .06), .06, .01, tint="#c8392b", bevel=0)
    rod(m, "steel", (-.4, 3.78, .1), (.35, 3.78, .1), .075, 12, tint="#3f7a4a")
    tube(m, "rope", [(-.9, -4.3, .2), (-1., -4.45, .02), (-.6, -4.49, .0), (-.2, -4.4, .01), (.25, -4.47, -.01)], .01, 5, tint=LINE)


# the board --------------------------------------------------------------------------------------------------------------------------------

LONG, HALF = 3., .375
BITE = np.array((.42, -.3))


def outline(n=46, whole=False):
    """Round the board against the clock from its tail: points (x, y), and which of them are in the bite."""
    s = np.linspace(-1, 1, n)
    y = LONG / 2 * np.sin(s * math.pi / 2)
    u = y / (LONG / 2)
    x = HALF * (1 - np.abs(u) ** np.where(u < 0, 3.6, 2.5)).clip(0) ** .6
    right = np.column_stack([x, y])
    if whole:
        loop = np.concatenate([right, (right * (-1, 1))[::-1][1:-1]])
        return loop, np.zeros(len(loop), bool)
    way = right - BITE
    gone = np.hypot(way[:, 0] / .3, way[:, 1] / .5) < 1
    first, last = np.flatnonzero(gone)[[0, -1]]
    a = np.linspace(-1, 1, 37) * math.radians(104) + math.pi
    jaw = BITE + np.column_stack([.3 * np.cos(a), .5 * np.sin(a)]) * (1 - .17 * np.abs(np.sin(np.linspace(0, 9 * math.pi, 37))) ** .7)[:, None]
    jaw = jaw[::-1][jaw[::-1][:, 0] < HALF - .004]          # nine teeth, from the tail's side to the nose
    jaw = jaw if jaw[0, 1] < jaw[-1, 1] else jaw[::-1]
    loop = np.concatenate([right[:first], jaw, right[last + 1:], (right * (-1, 1))[::-1][1:-1]])
    flag = np.concatenate([np.zeros(first, bool), np.ones(len(jaw), bool), np.zeros(len(loop) - first - len(jaw), bool)])
    return loop, flag


def board(m, whole=False):
    """A paddle board with a crate, two rods and a sounder. Something took the right side of it amidships; he patched what was left with tape and went out again.
    Or the same one that morning, whole."""
    loop, bitten = outline(whole=whole)
    loop, bitten = np.concatenate([loop, loop[:1]]), np.append(bitten, bitten[0])
    rise = lambda y: .03 * np.clip(np.abs(y) / 1.5, 0, 1) ** 3
    rows = [(0, .0, 0.), (.6, .0, 0.), (.9, .004, .0), (.985, .028, .012), (1., .05, .05), (.985, .074, .088), (.93, .088, .09), (.6, .092, .092), (0, .093, .093)]

    def net(k0, k1):
        out = []
        for k in range(k0, k1):
            share, z, rough = rows[k]
            near = np.where(bitten, 1 if .9 < share else share, share)
            x = loop[:, 0] * near - bitten * (.9 < share) * (.022 * math.sin(k * 2.1) + .01)
            out.append(np.column_stack([x, loop[:, 1] * (1 - .01 * (1 - share)), np.where(bitten, rough, z) + rise(loop[:, 1])]))
        return np.array(out)
    def paint(p):
        x, y = p[:, 0], p[:, 1]
        rgb = np.where((y > .95 + .18 * np.cos(x * 7))[:, None], light("#1f8f96"), light("#ece6d6"))
        return np.where((y < -1.22)[:, None], light("#1f8f96"), rgb) * (.82 + .3 * noise(p, .4, 2))[:, None]
    low, high = net(0, 4), net(5, 9)
    m.grid("gelcoat", low, tint="#cfd6cf"), m.grid("gelcoat", high, tint=paint(high.reshape(-1, 3)))
    wall = net(3, 6)
    edge = np.where(np.tile(bitten, 3)[:, None], light("#e8dcae"), light("#1f8f96")) * (.75 + .45 * noise(wall.reshape(-1, 3), .05, 4))[:, None]
    m.grid("gelcoat", wall, tint=edge)
    x = np.linspace(-.33, .33, 13)
    for low_, high_, tint in ((.8, .84, "#e0702a"), (.87, 1.0, "#e2b32c")):
        edge = lambda y: np.column_stack([x * (.985 - .16 * (y - .8)), y + .18 * np.cos(x * 7), .0955 + rise(y + .18 * np.cos(x * 7)) - .012 * np.abs(x / .33) ** 6])
        m.grid("gelcoat", np.array([edge(low_), edge(high_)]), tint=tint)
    pad(m, whole), rigged(m, rise)
    if not whole:
        mended(m, rise)


def pad(m, whole):
    """Grooved foam to stand on, the fish he means to keep measured along it."""
    right = ((.015, .27, -.62, .62), (.015, .27, -1.18, -.66)) if whole else ((.015, .27, .2, .62), (.015, .1, -.62, .2), (.015, .1, -1.18, -.66))
    for x0, x1, y0, y1 in ((-.27, -.015, -.62, .62), (-.27, -.015, -1.18, -.66), *right):
        box(m, "rubber", (x0, y0, .09), (x1, y1, .1), bevel=.004, tint="#5f7f86")
        for y in np.arange(y0 + .06, y1 - .03, .075):
            box(m, "rubber", (x0 + .015, y, .1), (x1 - .015, y + .022, .1025), bevel=0, hide="b", tint="#4c686e")
    with m.at(-.2, .1, .1028, tip=-90):
        cuts = [(-.0, z) for z in np.arange(-.4, .41, .05)]
        for k, (x, z) in enumerate(cuts):
            box(m, "plastic", (x, -.0015, z - .003), (x + (.05 if k % 4 == 0 else .025), 0, z + .003), bevel=0, tint="#f2ead2")


def mended(m, rise):
    """Silver tape round the worst of it, layer on layer, one end lifting; a tooth left behind."""
    for a, b, lift in (((-.02, .06), (.3, .27), 0), ((.02, -.02), (.34, .24), .002), ((-.02, -.62), (.28, -.86), 0), ((.05, -.58), (.27, -.78), .002), ((-.06, -.34), (.09, -.36), 0)):
        a, b = np.array(a), np.array(b)
        way = unit(b - a)
        side = np.array((-way[1], way[0])) * .026
        on = lambda p: .1035 if (p[0] < .1 and -1.18 < p[1] < .62) or .2 < p[1] < .62 and p[0] < .27 else .0955
        line = [(a + (b - a) * t, on(a + (b - a) * t) + lift + .03 * max(0, t - .85)) for t in np.linspace(0, 1, 9)]
        m.both("plastic", np.array([[(*(p - side), z + .003 * m.rnd(0, 1)) for p, z in line], [(*(p + side), z + .003 * m.rnd(0, 1)) for p, z in line]]), tint="#a9aeb0")
    m.quads("plastic", [[(.135, -.46, .075), (.16, -.5, .07), (.165, -.46, .05), (.165, -.46, .05)], [(.135, -.46, .075), (.165, -.46, .05), (.16, -.425, .07), (.16, -.425, .07)], [(.135, -.46, .075), (.16, -.425, .07), (.16, -.5, .07), (.16, -.5, .07)]], tint="#f4efe0")


def rigged(m, rise):
    """Behind him a milk crate strapped down with a bungee, two rods in pipes, a net; ahead of him a sounder; an anchor, a paddle, a leash."""
    household.plastic_crate(m, -.02, -.95, .1, 90, tint="#c8392b", w=.36, d=.33, h=.24)
    for s in (-1, 1):
        tube(m, "rubber", [(s * .3, -1.13, .095), (s * .18, -1.02, .34), (-s * .16, -.88, .35), (-s * .3 if s > 0 else .2, -.76, .1)], .007, 5, tint="#26292b")
    for x, lean, tint, tip in ((-.13, -7, "#c23a2a", .0), (.1, 9, "#2f5f7a", .05)):
        rod(m, "plastic", (x, -1.12, .12), (x + .01 * lean, -1.25, .47), .022, 8, tint="#e8e4d8")
        a, b = np.array((x + .003 * lean, -1.16, .2)), np.array((x + .035 * lean, -1.47, 1.05 + tip))
        rod(m, "rubber", a, a + (b - a) * .42, .013, 7, tint="#2b2826"), rod(m, "plastic", a + (b - a) * .42, b, .006, 5, taper=.35, tint=tint)
        c = a + (b - a) * .46
        rod(m, "steel", c + (-.03, .03, 0), c + (.03, .03, 0), .024, 9, tint="#3a3f45"), rod(m, "chrome", c + (.03, .03, 0), c + (.075, .045, .02), .005, 4)
        tube(m, "plastic", [b, b + (0, .05, -.25), a + (b - a) * .47 + (0, .03, 0)], .0016, 3, end="none", tint="#dfe6e6")
    with m.at(-.2, .78, .092, turn=180, tip=14):
        rod(m, "plastic", (0, 0, 0), (0, 0, .13), .012, 7, tint="#26292b")
        box(m, "plastic", (-.065, -.02, .11), (.065, .02, .21), bevel=.012, tint="#26292b")
        box(m, "smoked", (-.053, -.0225, .122), (.053, -.019, .198), bevel=0, tint="#3a5a68")
    beach.paddle(m, (-.315, -.75, .115), (-.3, 1., .115), tint="#26292b", blade="#e0702a", both=False)
    tube(m, "rope", [(.0, 1.3, .12), (.06, 1.2, .1), (.02, 1.08, .1), (.1, 1.0, .1), (.14, .88, .1)], .006, 4, tint="#e9e4d6")
    with m.at(.14, .86, .115, turn=30, tip=90):
        for k in range(3):
            a = k * math.tau / 3
            tube(m, "steel", [(0, 0, .0), (.05 * math.cos(a), .05 * math.sin(a), -.06), (.075 * math.cos(a), .075 * math.sin(a), -.01)], .006, 4, tint="#8a8f92")
        rod(m, "steel", (0, 0, 0), (0, 0, -.14), .008, 6, tint="#8a8f92")
