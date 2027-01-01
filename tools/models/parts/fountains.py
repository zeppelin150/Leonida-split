"""Turned stone for gardens, gate posts and rooftops: urns and finials, and fountains with their falling water."""
import numpy as np

from shop.mesh import net_normals, unit
from shop.outline import arch
from shop.solids import lathe, plate, sweep, tube

from .mouldings import blocks, carved, ribbon, seep, stone_tone, trace
from .orders import pedestal

URNS = dict(
    open=[(.2, .06), (.2, .11, "bead"), (.09, .2, "hollow"), (.09, .24), (.13, .27), (.4, .47, "round"), (.36, .52), (.34, .72), (.52, .93, "hollow"), (.56, .95), (.56, .995), (.5, 1.), (.44, .9)],
    lidded=[(.2, .06), (.2, .11, "bead"), (.09, .2, "hollow"), (.09, .24), (.13, .27), (.4, .47, "round"), (.36, .52), (.36, .66), (.42, .68), (.42, .72), (.16, .86, "ogee"), (.07, .88), (.04, .9), (.04, 1., "bead"), (0, 1.)])


def urn(m, x=0., y=0., z=0., h=.9, style="open", foot=0., handles=False, plain=False, band_="vine", stuff="stone", tint="stone"):
    """A stone urn h high with a ribbed belly and a carved band. style: open (fill it with plants) or lidded. foot stands it on a pedestal that high. 1,080 triangles, 230 plain."""
    if foot:
        pedestal(m, x, y, z, z + foot, h * .56, out=.04, base=.14, cap=.11, panel=not plain, stuff=stuff, tint=tint)
    look, seg = dict(tint=tuple(stone_tone(m, tint))), 8 if plain else 16
    with m.at(x, y, z + foot, turn=m.rnd(0, 20)):
        e = h * .22
        blocks(m, stuff, (-e, -e, 0), (e, e, .06 * h), "klfrt", vary=0, **look)
        lathe(m, stuff, trace(URNS[style], h, h, 1 if plain else 2), seg=seg, limit=50, **look)
        if style == "open":
            lathe(m, stuff, [(.45 * h, .9 * h), (0, .92 * h)], seg=seg, tint="umber")
        if not plain:
            _carved_urn(m, h, (.35, .70) if style == "open" else (.366, .655), band_, (-1, 1) if handles else (), look, stuff)


def _carved_urn(m, h, over, band_, sides, look, stuff):
    """Ribs round the belly, a carved band above them that ends at over, and handles on these sides."""
    _ribs(m, trace([(.15, .275), (.41, .47, "round")], h, h, 3), 14, look, stuff)
    a = np.linspace(0, 2 * np.pi, 17)
    ribbon(m, band_, *[np.stack([r * h * np.cos(a), r * h * np.sin(a), 0 * a + t * h], -1) for r, t in ((.362, .53), over)], **look)
    for s in sides:
        t = np.linspace(-1.9, 2.3, 9)          # both ends in the stone
        tube(m, stuff, np.stack([s * h * (.40 + .15 * np.cos(t)), 0 * t, h * (.62 + .16 * np.sin(t))], -1), .022 * h, 6, end="none", **look)


def _ribs(m, line, count, look, stuff):
    """Fat ribs rising round a belly, dying out at top and bottom, and the ledge above them, or one would look in behind them from above."""
    a = np.linspace(0, 2 * np.pi, count * 4 + 1)
    swell = np.abs(np.cos(a * count / 2)) ** .7
    r = line[:, :1] + np.sin(np.linspace(.25, np.pi - .1, len(line)))[:, None] * (.10 * swell - .02)[None] * line[:, 0].max()
    net = np.stack([r * np.cos(a), r * np.sin(a), np.broadcast_to(line[:, 1:], r.shape)], -1)
    n = net_normals(np.concatenate([net[:, -2:-1], net, net[:, 1:2]], 1))[:, 1:-1]
    m.grid(stuff, net, n, **look)
    top = net[-1]
    m.grid(stuff, [top, top * (.89, .89, 1) + (0, 0, .09 * line[-1, 0])], np.broadcast_to(unit(np.stack([.4 * np.cos(a), .4 * np.sin(a), 0 * a + 1], -1)), (2, *top.shape)), **look)


def finial(m, x=0., y=0., z=0., w=.5, kind="ball", stuff="stone", tint="stone", plain=False):
    """What stands on a pier w wide. kind: ball, urn, pine (a pineapple), pyramid, obelisk. 310 triangles for a ball, 520 for a pineapple, 970 for an urn, 16 for a pyramid."""
    look = dict(tint=tuple(stone_tone(m, tint)))
    if kind == "urn":
        return urn(m, x, y, z, w * 1.7, plain=plain, stuff=stuff, tint=tint)
    with m.at(x, y, z):
        if kind in SPIKES:
            return _spike(m, *(v * w for v in SPIKES[kind]), stuff, look)
        lathe(m, stuff, trace([(.36, 0), (.36, .07), (.13, .17, "hollow"), (.13, .2)], w, w), seg=8 if plain else 14, limit=50, **look)
        if kind == "pine":
            _pine(m, w, stuff, look)
        else:
            lathe(m, stuff, trace([(0, .17), (0, .85, "bead")], w, w, 2 if plain else 4), seg=8 if plain else 14, limit=50, **look)


SPIKES = {"pyramid": (.45, .56), "obelisk": (2.4, .3)}          # how tall, and half as wide as its foot, for a pier one wide


def _spike(m, tall, e, stuff, look):
    blocks(m, stuff, (-e, -e, 0), (e, e, .06), "klfrtb", vary=0, **look)                           # wider than its pier: one sees it from below
    ring = [(-e * .86, -e * .86, .06), (e * .86, -e * .86, .06), (e * .86, e * .86, .06), (-e * .86, e * .86, .06), (0, 0, tall)]
    m.put(stuff, ring, [(k, (k + 1) % 4, 4) for k in range(4)], **look)


def _pine(m, w, stuff, look):
    """A pineapple: diamond bumps all over it and a tuft of leaves."""
    a, t = np.linspace(0, 2 * np.pi, 15), np.linspace(.02, .97, 10)
    bump = 1 + .11 * (-1.) ** (np.arange(10)[:, None] + np.arange(15)[None])
    r = .33 * w * np.sin(np.pi * t[:, None] ** .85) ** .55 * bump
    net = np.stack([r * np.cos(a), r * np.sin(a), np.broadcast_to(w * (.17 + .92 * t[:, None]), r.shape)], -1)
    i, j = np.meshgrid(np.arange(9), np.arange(14), indexing="ij")
    a, b, c, d = ((i * 15 + j + k).ravel() for k in (0, 1, 16, 15))
    high = ((i + j) % 2 == 0).reshape(-1, 1)          # each square is cut so that every bump keeps its own point
    m.put(stuff, net, np.concatenate([np.where(high, np.stack([a, b, d], 1), np.stack([a, b, c], 1)), np.where(high, np.stack([b, c, d], 1), np.stack([a, c, d], 1))]), **look)
    for k in range(13):          # twelve leaves in two rings, the lower one bending over, and one upright in the middle
        b, lean, tall = k * np.pi / 3 + (k > 5) * .5, (.3, .15, 0)[k // 6], (.3, .48, .6)[k // 6]
        foot, out = np.array([0, 0, w * 1.02]), np.array([np.cos(b), np.sin(b), 0]) * w
        tube(m, stuff, [foot + out * .03, foot + out * (.06 + lean * .55) + (0, 0, w * tall * .62), foot + out * (.06 + lean * 1.35) + (0, 0, w * tall)], np.array([.05, .075, .004]) * w, 3, end="none", **look)


# water --------------------------------------------------------------------------------------------------------------

def spill(m, r, z0, z1, count=9, wide=.55, reach=.2, tint="#dfeef0", sweep_=(0, 360)):
    """Thin sheets of water falling from a round rim r wide at z0 down to z1, narrower and streakier as they go, with froth where they land. 40 triangles each."""
    t, s = np.linspace(1, 0, 5)[:, None], np.linspace(-1, 1, 3)[None]
    for k in range(count):
        a = np.radians(sweep_[0] + (sweep_[1] - sweep_[0]) * (k + m.rnd(.3, .7)) / count)
        half = np.radians(sweep_[1] - sweep_[0]) / count / 2 * wide * m.rnd(.45, 1.7)
        far, turn = r + reach * (z0 - z1) ** .5 * t * m.rnd(.85, 1.1), a + s * half * (1 - .6 * t)
        net = np.stack(np.broadcast_arrays(far * np.cos(turn), far * np.sin(turn), z0 - (z0 - z1) * t ** 2), -1)
        fade = np.broadcast_to((.75 + .2 * t) * (1 - np.abs(s)), net.shape[:2]).ravel()
        uv = np.stack(np.broadcast_arrays(a * 9 + s * r * half * 7, net[..., 2] * .4), -1)          # the ripples drawn out long
        for way in (1, -1):
            m.grid("water", net[:, ::way], None, uv, tint=tint, fade=fade)
        _froth(m, far[0, 0] * np.cos(a), far[0, 0] * np.sin(a), z1, max(.1, r * half * 1.5))


def _froth(m, x, y, z, r):
    """White water where a jet lands, thinning out to nothing."""
    a = np.linspace(0, 2 * np.pi, 10)[:9]
    rim = np.stack([x + r * np.cos(a) * m.dice.uniform(.75, 1.2, 9), y + r * np.sin(a) * m.dice.uniform(.75, 1.2, 9), 0 * a + z + .008], -1)
    m.put("water", [(x, y, z + .016), *rim], [(0, k + 1, (k + 1) % 9 + 1) for k in range(9)], np.repeat([[0, 0, 1.]], 10, 0), tint="#ffffff", fade=np.array([1.] + [0.] * 9))


def fountain(m, x=0., y=0., z=0., r=2.2, h=3., tiers=2, wall=.6, water="#8fb9b8", carve="vine", seg=36, plain=False, stuff="stone", tint="stone"):
    """A round basin r wide with bowls one above another on a turned stem, water spilling from each. z is the ground, h the height over all. 4,600 triangles with two bowls, 2,700 plain."""
    seg = 16 if plain else seg
    with m.at(x, y, z):
        k = min(1., wall / .5)          # a low wall has its foot and its rim squeezed, or they would run into each other
        basin = [(r + .1, 0), (r + .1, .1 * k), (r, .2 * k, "ogee"), (r, .26 * k), (r, wall - .2 * k), (r, wall - .16 * k), (r + .12, wall - .05 * k, "wave"), (r + .12, wall - .01), (r + .1, wall),
                 (r - .2, wall), (r - .22, wall - .03), (r - .22, .06), (0, .06)]
        lathe(m, stuff, trace(basin), seg=seg, limit=50, tint=tint)
        if carve and not plain:
            a = np.linspace(0, 2 * np.pi, seg + 1)
            ribbon(m, carve, *[np.stack([(r + .004) * np.cos(a), (r + .004) * np.sin(a), 0 * a + q], -1) for q in (.225 * k, wall - .175 * k)], tint=tint)
        pool = wall - .1
        lathe(m, "water", [(r - .215, pool), (r * .5, pool), (0, pool)], seg=seg, tint=water)
        low, falls, levels = .06, pool, [wall + (h * .94 - wall) * f for f in ((.5, .86), (.36, .66, .92))[tiers > 2][:tiers]]
        for j, level in enumerate(levels):
            wide = r * (.44, .25, .14)[j]
            _bowl(m, wide, low, level, 8 if plain else 16, max(12, seg - 8 * j), water, stuff, tint)
            spill(m, wide * .985, level + wide * .02, falls, (11, 8, 6)[j])
            low, falls = level - .03, level
        finial(m, 0, 0, low, h * .1, "ball" if plain else "pine", stuff=stuff, tint=tint)
        spill(m, h * .02, h * .985, levels[-1], 5, .8, .24)


def _bowl(m, wide, low, level, slim, seg, water, stuff, tint):
    """A turned stem from low up, and the bowl it carries, full to the brim at level."""
    stem = [(1.3, 0), (1.3, .1), (.78, .18, "hollow"), (.95, .25), (1.1, .34), (1.1, .42), (.96, .55), (.74, .7), (.6, .81), (.58, .89), (1., 1., "hollow"), (.7, 1.05)]
    lathe(m, stuff, trace(stem, wide * .3, level - wide * .4 - low) + (0, low), seg=slim, limit=50, tint=tint)
    lathe(m, stuff, trace([(.26, 0), (.95, .82, "round"), (1, .84), (1, 1), (.93, 1), (.86, .82), (0, .6)], wide, wide * .42) + (0, level - wide * .4), seg=seg, limit=50, tint=tint)
    lathe(m, "water", [(wide * .9, level), (0, level)], seg=14, tint=water)


def wallfountain(m, x=0., z=0., w=1.2, h=2.3, tile="azulejo", mask="mask", water="#8fb9b8", stuff="stone", tint="stone"):
    """A carved head spouting into a half-round basin, under an arched back set with painted tiles (tile=None for stone), against a wall. 1,100 triangles."""
    with m.at(x, 0, z):
        back, r = arch(w, h - w / 2, h, 14), w * .5
        plate(m, tile or stuff, back, .06, y=-.06, back=False, tint=None if tile else tint)
        with m.at(0, -.05, 0):
            sweep(m, stuff, trace("frame", -.13, .06)[::-1] + (.002, 0), [(a, 0, b) for a, b in np.concatenate([back[2:], back[:1]])[::-1].tolist() + [back[1].tolist()]], up=(0, -1, 0), smooth=True, limit=50, ring_closed=False, tint=tint)
        with m.at(0, -.06, h * .62, tip=90):
            lathe(m, stuff, trace([(.25, 0), (.25, .03), (.22, .045), (.2, .045), (0, .1, "round")], w, w), seg=18, limit=50, tint=tint)
        carved(m, mask, 0, h * .62, w * .42, y=-.06 - .05 * w, bulge=.07 * w, tint=tint)
        bowl = [(.8, 0), (.8, .1), (.6, .2, "hollow"), (.6, .38), (.98, .62, "round"), (1.04, .64), (1.04, .74), (.9, .74), (.84, .68), (.84, .5), (0, .5)]
        lathe(m, stuff, trace(bowl, r, 1.), seg=14, limit=50, first=180, sweep=180, tint=tint)
        lathe(m, "water", [(r * .86, .68), (0, .68)], seg=14, first=180, sweep=180, tint=water)
        mouth, t = h * .62 - .084 * w, np.linspace(0, 1, 7)
        tube(m, "water", np.stack([0 * t, -.06 - .11 * w - .16 * t, mouth - (mouth - .68) * t ** 2], -1), np.linspace(.012, .02, 7), 6, end="none", tint="#dfeef0", fade=.75)
        _froth(m, 0, -.22 - .11 * w, .68, .13)
        seep(m, -w * .17, w * .17, h * .62 - w * .2, h * .62 - w * .2 - .7, .9, y=-.06)
