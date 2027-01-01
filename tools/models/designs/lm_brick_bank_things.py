"""Two things at the Second National Bank that want a shape of their own: the bronze pig by its door, and the car that has stood under a sheet in its yard for too long."""
import math

import numpy as np

from parts.orders import pedestal
from parts.wear import stain
from shop import letters
from shop.colour import tint as light
from shop.mesh import net_normals, unit
from shop.solids import beam, box, lathe, rod, tube

BRONZE, GREEN, RUBBED = light("#6b4f33"), light("#5f6a50"), light("#e2b04e")
# The pig from tail to snout: how far along, the height of its middle, half its width, and how far it goes up and down from there.
BODY = ((-.546, .5, .001, .001, .001), (-.54, .5, .07, .08, .08), (-.51, .495, .145, .16, .15), (-.44, .48, .215, .225, .205), (-.33, .465, .262, .268, .25), (-.19, .455, .272, .272, .275),
        (-.03, .445, .283, .264, .295), (.11, .45, .276, .27, .28), (.22, .465, .256, .28, .245), (.305, .485, .234, .274, .205), (.345, .498, .222, .258, .19), (.37, .505, .208, .242, .178),
        (.395, .513, .214, .243, .178), (.425, .522, .201, .227, .168), (.45, .53, .206, .226, .168), (.51, .54, .19, .2, .16), (.57, .542, .165, .158, .148), (.62, .537, .128, .113, .125),
        (.66, .533, .1, .083, .102), (.71, .532, .086, .07, .086), (.755, .533, .08, .069, .08), (.775, .534, .101, .09, .096), (.8, .534, .105, .094, .1), (.815, .534, .095, .085, .091),
        (.819, .534, .001, .001, .001))
# Its legs from the body down: height, how far along from the foot, half as long, half as wide.
FORE = ((.42, -.01, .125, .09), (.3, .0, .104, .08), (.21, .004, .075, .064), (.165, .006, .07, .062), (.1, .0, .052, .052), (.06, .002, .062, .058), (.04, .008, .064, .06), (0, .012, .076, .067))
HIND = ((.6, .05, .05, .02), (.53, .05, .15, .08), (.39, .03, .165, .102), (.29, .005, .125, .088), (.21, -.025, .084, .068), (.15, -.024, .064, .056), (.095, -.01, .054, .051), (.055, -.002, .062, .057), (0, .006, .076, .066))


# the pig ---------------------------------------------------------------------------------------------------------------------

def pig(m):
    """Bronze on a marble block. It is rubbed for luck on the way in, so that its snout shines; its head is turned to whoever comes."""
    pedestal(m, 0, 0, 0, .56, 1.05, .62, out=.05, base=.12, cap=.08, panel=False, stuff="marble", tint="#cfc6b4")
    with m.at(0, -.318, .3):
        box(m, "brass", (-.36, -.012, -.11), (.36, .01, .11), bevel=.006, hide="f", tint="#a98550")
        letters.flat(m, "paint", [("black", letters.lay("THE SECOND PIG|THE FIRST WAS BROKEN INTO", "slab", fit=(.64, .15)))], -.0165)
    for s in (-.2, .17):
        stain(m, "drip", s, .53, .2, .36, .7, y=-.312, tint="#7f9a82")                 # green runs down from the bronze
    with m.at(-.04, 0, .56, size=1.1):
        a = np.linspace(0, 2 * np.pi, 23)
        loft(m, [[bent((x, w * math.cos(k), z + (up if math.sin(k) > 0 else low) * math.sin(k))) for k in a] for x, z, w, up, low in BODY])
        for s in (-1, 1):
            leg(m, FORE, .2 + .03 * s, .15 * s), leg(m, HIND, -.34 - .025 * s, .165 * s), ear(m, s), face(m, s)
        t = np.linspace(0, 1, 18)
        tube(m, "brass", [(-.515 - .07 * k - .034 * math.sin(k * 11), .042 * math.sin(k * 11 + 1.3), .58 + .046 * math.cos(k * 11) + .03 * k) for k in t], .0135, 6, tint="#8d6a3c")
        box(m, "brass", (-.12, -.024, .7), (.06, .024, .718), bevel=.004, hide="b", tint="#c99c48")
        box(m, "dark", (-.1, -.007, .71), (.04, .007, .7186), bevel=0, hide="b", tint=(.04, .03, .02))


def bent(p, turn=17., nod=6.):
    """A point of the straight pig moved to where its neck puts it: the head looks round and a little up."""
    x, y, z = p
    k = min(max((x - .28) / .3, 0.), 1.) ** 1.5
    a, b, x, z = math.radians(-turn * k), math.radians(nod * k), x - .28, z - .5
    x, z = x * math.cos(b) - z * math.sin(b), x * math.sin(b) + z * math.cos(b)
    return .28 + x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a), z + .5


def bronze(p, n):
    """Brown, green where the rain stays, and bright where hands have been: on the snout, the ears and the back."""
    shine = np.clip((p[:, 0] - .55) / .2, 0, 1) + .55 * np.clip((p[:, 2] - .66) / .1, 0, 1) * (n[:, 2] > .2)
    damp = np.clip(-n[:, 2] * .7 + .15 * np.sin(p[:, 0] * 23 + p[:, 2] * 17), 0, .6)
    shine = np.clip(shine, 0, 1)[:, None]
    return (BRONZE * (1 - damp[:, None]) + GREEN * damp[:, None]) * (1 - shine) + RUBBED * shine


def loft(m, rings):
    """A skin over rings that run from tail to snout."""
    net = np.array(rings, float)
    n = net_normals(net)
    n[:, 0] = n[:, -1] = unit(n[:, 0] + n[:, -1])                       # the seam is where a ring closes
    m.grid("brass", net, n, None, tint=bronze(net.reshape(-1, 3), n.reshape(-1, 3)))


def leg(m, shape, x, y, seg=12):
    """A leg with its ham, a hoof cloven in front."""
    a = np.linspace(0, 2 * np.pi, seg + 1)
    loft(m, [[(x + off + long * math.cos(k), y * (1 - .12 * z) + wide * math.sin(k), z) for k in a] for z, off, long, wide in shape[::-1]])
    m.quads("dark", [[(x + .0895, y - .004, 0), (x + .0895, y + .004, 0), (x + .074, y + .003, .042), (x + .074, y - .003, .042)]], tint=(.05, .04, .03))


def ear(m, s):
    """A broad ear that falls forward, thick in the middle and sharp round its edge."""
    u, v = np.linspace(-1, 1, 6), np.linspace(0, 1, 7)
    mid = [(.44 + .05 * k + .1 * k * k, s * (.13 + .07 * k), .705 + .13 * k - .1 * k ** 2.4) for k in v]
    wide = .092 * np.sqrt(np.clip(1 - v ** 2.4, 0, 1)) * (1 + .35 * v)
    back = np.array([[bent((x - .72 * w * q * s, y + .69 * w * q, z + .025 * q * q)) for q in u] for (x, y, z), w in zip(mid, wide)])
    front = back + net_normals(back) * (.016 * (1 - u ** 2) * (1 - v[:, None] ** 4) + .0006)[..., None]
    for net in (back.swapaxes(0, 1), front):                 # turned over so that both are cut along the same diagonals
        n = net_normals(net)
        m.grid("brass", net, n, None, tint=bronze(net.reshape(-1, 3), np.abs(n.reshape(-1, 3))))
    root, away = np.stack([back[0], front[0]]), (back[0] - back[1]).mean(0)          # its root, which doesn't quite touch the head behind
    net = root if np.cross(root[0, 3] - root[0, 2], root[1, 2] - root[0, 2]) @ away > 0 else root[::-1]
    n = np.broadcast_to(away / np.linalg.norm(away), net.shape)
    m.grid("brass", net, n, None, tint=bronze(net.reshape(-1, 3), np.abs(n.reshape(-1, 3))))


def face(m, s):
    """One side of it: an eye under a heavy lid, a nostril, and half of a smile."""
    with m.at(*bent((.552, s * .122, .642))):
        lathe(m, "dark", [(0, -.021), (.016, -.014), (.022, 0), (.016, .014), (0, .021)], seg=9, limit=80, tint=(.05, .04, .03))
    lid = [bent((.515 + .035 * k, s * (.139 - .004 * (k - 1) ** 2), .662 + .014 * (1 - (k - 1) ** 2))) for k in np.linspace(0, 2.2, 6)]
    tube(m, "brass", lid, .009, 5, tint="#8d6a3c")
    smile = [(.715, .076, .487), (.67, .097, .472), (.625, .124, .468), (.585, .146, .482), (.565, .156, .503)]
    tube(m, "dark", [bent((x, s * y, z)) for x, y, z in smile], .0055, 5, tint=(.08, .05, .03))
    a, b = (np.array(bent((x, s * .036, .54))) for x in (.8, .8195))
    rod(m, "dark", a, b, .019, 8, tint=(.07, .05, .03))


# the car ---------------------------------------------------------------------------------------------------------------------

def sheeted_car(m, long=4.6, wide=1.76):
    """A long car under a grey sheet, tied down once across and hanging in folds to just above its tyres. Along x, its front to +x. 2,600 triangles."""
    a = np.linspace(0, 2 * np.pi, 93)
    x, y = (half * np.sign(f(a)) * np.abs(f(a)) ** .42 for half, f in ((long / 2, np.cos), (wide / 2, np.sin)))
    top = np.interp(x, np.array([-.5, -.47, -.3, -.2, -.02, .1, .2, .44, .485, .5]) * long, [.6, .8, .93, 1.3, 1.37, 1.33, .99, .86, .72, .55])
    belt = np.minimum(top - .03, .86)
    edge = lambda s: 1 - np.abs(np.sin(s)) ** .6                        # a fold: soft in the hollow and sharp along its back
    free = np.clip(np.abs(x - .02 * long) / .3, .1, 1)                  # the strap holds the cloth flat
    crease = lambda p, q: free * (.03 * edge(x * p * 1.9 + y * q * 2.6 + .4) + .022 * edge(x * p * 2.7 - y * q * 3.1 + 2) - .02)
    fold = .8 * edge(a * 9.5 + 1.3 * np.sin(a * 3)) + .5 * edge(a * 15 + 2) - .45
    mirror = .1 * np.exp(-((x - .13 * long) / .07) ** 2)
    rows = [(.965, 0., top, 0), (.967, .22, top - .004, 0), (.97, .42, top - .016, 0), (.975, .66, top - .05, 0), (.985, .86, belt + (top - belt) * .42, .01), (.995, .97, belt, .02),
            (1., 1.0, belt * .86, .035), (1., 1.01, belt * .7, .05), (1.006, 1.03, belt * .42, .075), (1.012, 1.06, .17 + .05 * np.sin(a * 7) * np.sin(a * 2.3), .1)]
    net = np.array([np.stack([x * p + np.cos(a) * fold * f, (y + np.sign(y) * mirror * (k in (4, 5))) * q + np.sin(a) * fold * f, z + crease(p, q) * (k < 5)], -1)
                    for k, (p, q, z, f) in enumerate(rows)])[::-1]
    n = net_normals(net)
    n[:, 0] = n[:, -1] = unit(n[:, 0] + n[:, -1])
    dust = np.clip(n[..., 2], 0, 1)[..., None]                          # pollen lies on what is level, and the rain has washed it into the folds
    tone = light("#9aa2a4") * (1 - dust * .55) + light("#b3a77c") * dust * .55
    m.grid("canvas", net, n, None, tint=(tone * (1 - .2 * np.clip(net[..., 2:] * -1.2 + .9, 0, 1))).reshape(-1, 3))
    for s in (-1, 1):
        for at in (-.3 * long, .31 * long):
            with m.facing((at, s * (wide / 2 - .29), .31), (0, 0, 1), (s, 0, 0)):
                lathe(m, "rubber", [(.3, 0), (.31, .14), (.27, .17), (0, .17)], seg=14, tint="charcoal")
    box(m, "rubber", (.25 - long / 2, .31 - wide / 2, .05), (long / 2 - .25, wide / 2 - .31, .32), bevel=0, hide="tb", tint="black")          # the dark one sees under the hem
    strap = [(.02 * long, v * wide / 2 * 1.03, z + .014) for v, z in ((-1.07, .2), (-1.02, .62), (-.99, .86), (-.86, 1.1), (-.66, 1.325), (0, 1.375), (.66, 1.325), (.86, 1.1), (.99, .86), (1.02, .62), (1.07, .2))]
    for p, q in zip(strap, strap[1:]):
        beam(m, "canvas", p, q, .045, .006, up=(0, (p[1] + q[1]) / 2, .6), bevel=0, cut=9., end="none", tint="#a3352c")
    clamp(m, .31 * long, wide / 2 + .12)


def clamp(m, x, y):
    """The yellow thing that the town puts on a wheel, here longer ago than the sheet."""
    with m.at(x, y, .33, turn=180):
        with m.facing((0, 0, 0), (1, 0, 0), (0, 0, 1)):
            lathe(m, "gloss", [(0, 0), (.25, 0), (.25, .015), (.235, .03), (.1, .03), (.08, .05), (0, .05)], seg=16, limit=40, tint="#d9ae1e")
        for a in (-.34, .0):
            box(m, "gloss", (a, -.02, -.32), (a + .34, .12, -.25), bevel=.01, tint="#d9ae1e")
        box(m, "gloss", (-.05, -.038, -.3), (.05, .02, .02), bevel=.008, tint="#c79c18")
        box(m, "steel", (-.035, -.075, -.035), (.035, -.03, .035), bevel=.006, tint="silver")
