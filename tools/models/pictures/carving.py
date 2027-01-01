"""Carved stone: bands and emblems modelled as heights, then turned into bumps, hollows and colour. Needs Pillow and scipy.

Bands run the whole width of the picture and repeat sideways; emblems fill the lower part. parts/stone.py knows where each one is.
Everything is laid down in strokes of clay: a line of points with a width and a height that may change along it.
"""
import numpy as np

from .tools import neutral, one, packed, save, soften

OVER, TURN = 2, 2 * np.pi


def net(wide, high):
    """Points of a patch: y from 1 at its top row to 0, x in the same measure."""
    row, col = np.mgrid[0:high * OVER, 0:wide * OVER].astype(np.float32)
    return (col + .5) / (high * OVER), 1 - (row + .5) / (high * OVER)


def stroke(at, points, wide, high=1., lift=0., groove=0., full=.5):
    """A rounded ridge laid along points. wide and high may be lists, spread over its length. groove hollows its middle."""
    from scipy.spatial import cKDTree
    p = np.asarray(points, float)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]) + np.arange(len(p)) * 1e-9
    s = np.linspace(0, 1, max(2, int(run[-1] * 900)))
    line = np.stack([np.interp(s * run[-1], run, p[:, k]) for k in (0, 1)], -1)
    along = lambda v: np.interp(s, np.linspace(0, 1, np.size(v)), np.ravel(v))
    d, k = cKDTree(line).query(np.stack(at, -1).reshape(-1, 2), distance_upper_bound=float(np.max(wide)) * 1.01)
    k = np.minimum(k, len(s) - 1)
    part = np.minimum(d / np.maximum(along(wide)[k], 1e-4), 9.)
    h = np.clip(1 - part ** 2, 0, None) ** full * along(high)[k] * (1 - groove * np.exp(-(part / .34) ** 2))
    return np.where(part < 1, h + lift, 0).reshape(at[0].shape).astype(np.float32)


def bend(points, steps=40):
    """A smooth line through a few points."""
    from scipy.interpolate import CubicSpline
    p = np.asarray(points, float)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    return CubicSpline(run, p)(np.linspace(0, run[-1], steps))


def dome(at, x, y, rx, ry, high=1., full=.5):
    """A raised oval. full under one makes it blunt, over one makes it a point."""
    return high * np.clip(1 - ((at[0] - x) / rx) ** 2 - ((at[1] - y) / ry) ** 2, 0, None) ** full


def plate(at, points, high=1., edge=.03):
    """A flat piece with this outline, its rim rounded over edge."""
    from PIL import Image, ImageDraw
    from scipy.ndimage import distance_transform_edt
    h, w = at[0].shape
    img = Image.new("L", (w, h))
    ImageDraw.Draw(img).polygon([(float(x) * h, (1 - float(y)) * h) for x, y in points], fill=255)
    deep = distance_transform_edt(np.asarray(img) > 0).astype(np.float32) / h
    return high * np.clip(1 - (1 - np.clip(deep / edge, 0, 1)) ** 2, 0, 1) ** .5


def lay(*layers):
    """Shapes laid over one another: the higher one shows."""
    return np.maximum.reduce(layers)


def curl(x, y, r0, r1, first, turns, steps=60):
    """A spiral about x, y winding in from r0 to r1; first in degrees, turns may be negative."""
    t = np.linspace(0, 1, steps)
    a, r = np.radians(first) + TURN * turns * t, r0 * (r1 / r0) ** t
    return np.stack([x + r * np.cos(a), y + r * np.sin(a)], -1)


TEAR = (.02, .6, .95, 1., .85, .55, .05)


def leaflet(at, a, b, wide, high=1., bow=0., lift=0.):
    """A pointed leaf from a to b, bent sideways by bow, with a vein down it."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    t = np.linspace(0, 1, 12)[:, None]
    side = np.array([a[1] - b[1], b[0] - a[0]])
    return stroke(at, a + (b - a) * t + side * bow * np.sin(np.pi * t), np.array(TEAR) * wide, high, lift, .3)


def wrapped(draw, wide, high):
    """One repeat of a band: what runs off one side comes in at the other."""
    x, y = net(wide, high)
    return lay(*[draw((x + k * wide / high, y)) for k in (-1, 0, 1)])


# bands --------------------------------------------------------------------------------------------------------

def egg(at):
    """Egg and dart, for the round of a moulding."""
    shell = stroke(at, [(.5 + .37 * np.sin(a), .55 - .48 * np.cos(a)) for a in np.linspace(-2.5, 2.5, 30)], .055, .62)
    dart = stroke(at, [(0, .98), (0, .06)], (.05, .05, .06, .09, .02), .6)
    return lay(shell, dart, dome(at, .5, .6, .26, .46, 1.)) * (at[1] < .93) + .5 * (at[1] >= .95)


def bead(at):
    """Beads with two thin reels between each."""
    reels = [dome(at, x, .5, .055, .38, .75) for x in (.88, 1.0, 1.12)]
    return lay(dome(at, .5, .5, .33, .42, 1.), *reels)


def knot(at):
    """Two ribbons plaited round a row of roses."""
    x, y = at
    out = [dome(at, c, .5, .13, .13, .55) for c in (.25, .75)] + [stroke(at, curl(c, .5, .19, .19, 0, 1, 30), .035, .4) for c in (.25, .75)]
    for s in (1, -1):
        mid = .5 + s * .34 * np.sin(TURN * x)
        slope = np.sqrt(1 + (s * .34 * TURN * np.cos(TURN * x)) ** 2)
        far = np.abs(y - mid) / slope
        over = .55 + .22 * s * np.cos(TURN * x)
        out.append(np.where(far < .115, over + .22 * np.sqrt(np.clip(1 - ((far - .06) / .055) ** 2, 0, 1)), 0) * (np.abs(x) <= 1))
    return lay(*out)


def lobe(at, a, b, wide, high=.5, lift=.4, fingers=3, bow=0.):
    """One lobe of an acanthus leaf: a few round-ended fingers that start together and spread."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    way, out = b - a, []
    side = np.array([-way[1], way[0]])
    for k in np.linspace(-1, 1, fingers) if fingers > 1 else (0.,):
        end = a + way * (1 - .2 * abs(k)) + side * k * .42
        line = bend([a, a + way * .5 + side * (k * .16 + bow), end], 12)
        out.append(stroke(at, line, np.array((.45, .8, 1., 1., .75)) * wide, (high * .7, high * .9, high, high, high * .7), lift + .06 * (1 - abs(k)), .28))
    return lay(*out)


def leaf(at, w=64 / 96):
    """Upright leaves side by side, each with three lobes a side, and the tips of others between them."""
    mid = w / 2
    half = bend([(.10, .0), (.27, .15), (.19, .25), (.285, .42), (.195, .52), (.235, .69), (.14, .77), (.09, .9), (0, .97)], 60)
    body = .62 * plate(at, [(mid + x, y) for x, y in half] + [(mid - x, y) for x, y in half[::-1]], 1., .11)
    veins = [stroke(at, bend([(mid, y), (mid + s * reach * .6, y + .08), (mid + s * reach, y + .2)], 12), (.03, .026, .012), .76) for s in (-1, 1) for y, reach in ((.0, .22), (.24, .23), (.5, .17))]
    dart = [stroke(at, [(mid + s * mid, 0), (mid + s * mid, .93)], (.07, .05, .06, .03), .42, groove=.3) for s in (-1, 1)]
    return lay(body, *veins, *dart, stroke(at, [(mid, 0), (mid, .9)], (.045, .04, .03), .95, groove=.15), dome(at, mid, .92, .11, .065, 1.)) * (at[1] < .985)


def vine(at, w=256 / 160):
    """A running scroll: a stem that waves along, a curl in every hollow with a rose at its heart, and leaves between."""
    t = np.linspace(-.1, 1.1, 90)
    out = [stroke(at, np.stack([t * w, .5 + .33 * np.sin(TURN * t)], -1), .035, .75, groove=.25)]
    for s, c in ((1, .25), (-1, .75)):
        x, y = c * w, .5 - s * .075
        out.append(stroke(at, curl(x, y, .36, .12, 90 * s - 75 * s, -1.15 * s), (.035, .035, .03, .025), .7, groove=.25))
        out += [leaflet(at, (x, y), (x + .125 * np.cos(a), y + .125 * np.sin(a)), .042, .75) for a in np.arange(6) * TURN / 6 + .3]
        out.append(dome(at, x, y, .04, .04, 1.))
        for a, long, bow in ((150, .2, .1), (100, .17, -.1), (35, .2, .1), (-25, .18, -.1), (-80, .15, .1)):
            a = np.radians(a * s)
            p = np.array([x + .33 * np.cos(a), y + .33 * np.sin(a)])
            out.append(lobe(at, p, p + long * np.array([np.cos(a + .9 * s), np.sin(a + .9 * s)]), .034, .6, 0., 3, bow))
        p = np.array([(c + .25) * w, .5])
        out += [lobe(at, p, p + (.2 * np.cos(a), .25 * np.sin(a)), .04, .65, 0., 3) for a in (np.radians(75 * s), np.radians(-80 * s))]
    return lay(*out)


# emblems ------------------------------------------------------------------------------------------------------

def shell(at):
    """A scallop, ribs spreading from its hinge, with a scroll each side."""
    ribs = []
    for a in np.linspace(8, 172, 13):
        d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))])
        long = 1 / np.hypot(d[0] / .47, d[1] / .84)
        ribs.append(stroke(at, [(.5, .12) + d * long * t for t in (.05, .35, .65, .93)], np.array((.18, .5, .8, 1.)) * (.05 + .024 * d[1]), (.45, .62, .85, .7)))
    scrolls = [stroke(at, curl(.5 + s * .17, .1, .09, .02, 90 - 20 * s, 1.1 * s), (.032, .028, .02), .9) for s in (-1, 1)]
    return lay(*ribs, dome(at, .5, .13, .13, .1, .95), *scrolls)


def rose(at):
    """An open rose in a ring, for the middle of a slab or a ceiling."""
    out = [stroke(at, curl(.5, .5, .46, .46, 0, 1, 60), .03, .5)]
    for count, r, wide, high, first in ((8, .41, .13, .5, .39), (8, .30, .10, .72, 0), (5, .17, .07, .9, .2)):
        out += [leaflet(at, (.5, .5), (.5 + r * np.cos(a), .5 + r * np.sin(a)), wide, high) for a in first + np.arange(count) * TURN / count]
    return lay(*out, dome(at, .5, .5, .07, .07, 1.))


def volute(at):
    """The scroll of an Ionic capital: a raised edge winding in to a button. This one turns to the left as it goes in."""
    disc = .34 * plate(at, curl(.5, .5, .49, .49, 0, 1, 60), 1., .03)
    return lay(disc, stroke(at, curl(.5, .5, .455, .115, 90, 2.4, 160), (.05, .032, .024), .8, groove=.12), dome(at, .5, .5, .105, .105, 1.))


def swag(at, w=320 / 120):
    """A garland of leaves and fruit hung between two bows."""
    hang = lambda t: np.array([.3 + t * (w - .6), .80 - .5 * (1 - (2 * t - 1) ** 2)])
    out = []
    for k, t in enumerate(np.linspace(.03, .97, 19)):
        p, way = hang(t), hang(min(t + .02, 1)) - hang(t - .02)
        way, fat = way / np.hypot(*way) * np.sign(.5 - t + 1e-6), .10 + .11 * np.sin(np.pi * t)
        side = np.array([-way[1], way[0]])
        out += [leaflet(at, p - way * .05, p + way * .08 + side * s * fat, .055, .6, .15 * s) for s in (-1, 1)]
        out.append(dome(at, *(p + side * fat * .35 * (-1) ** k), .055, .055, .85 + .15 * (k % 2)))
    for s in (-1, 1):
        x = w / 2 + s * (w / 2 - .26)
        out += [lobe(at, (x, .84), (x + dx, .84 + dy), .05, .5, .2, 2) for dx, dy in ((-.2, .07), (.2, .07))]
        out += [stroke(at, bend([(x + s * .03, .8), (x + s * .1, .55), (x + s * .03, .33), (x + s * .1, .1)], 30), (.035, .045, .05, .06), .55, groove=.3), dome(at, x, .84, .07, .07, 1.)]
    return lay(*out)


def mask(at):
    """A lion's head with a ring of mane, mouth open for a spout."""
    x, y = np.abs(at[0] - .5) + .5, at[1]
    half, out = (x, y), []
    for count, r0, r1, wide, high, first in ((19, .24, .475, .062, .4, 0.), (17, .2, .41, .06, .52, .2), (15, .17, .35, .052, .62, .1)):
        for a in first + np.arange(count) * TURN / count:
            lock = [(.5 + r * np.cos(a + b), .53 + r * np.sin(a + b)) for r, b in ((r0, 0), ((r0 + r1) / 2, .16), (r1, .02))]
            out.append(stroke(at, bend(lock, 12), (wide * .8, wide, wide * .9, wide * .35), high, groove=.3))
    out += [dome(at, .5, .55, .25, .27, .8), dome(half, .5, .24, .11, .09, .86), dome(half, .735, .75, .085, .075, .72), dome(half, .565, .4, .105, .085, .97)]
    out += [stroke(half, [(.5, .8), (.5, .62), (.5, .49)], (.06, .055, .06, .075), (.84, .9, .97, 1.)), stroke(half, bend([(.53, .645), (.6, .705), (.72, .67)], 12), (.03, .045, .025), .97),
            stroke(half, [(.5, .475), (.56, .455)], (.045, .03), 1.06), dome(half, .675, .5, .09, .075, .84)]
    h = lay(*out)
    socket = ((x - .612) / .062) ** 2 + ((y - .617) / .038) ** 2
    h = np.where(socket < 1, np.minimum(h, .62 + .2 * np.sqrt(np.clip(1 - ((x - .612) / .035) ** 2 - ((y - .617) / .03) ** 2, 0, 1))), h)
    h = np.where((x - .5 < .012) & (y > .32) & (y < .44), h * .75, h)
    return np.where(((x - .5) / .085) ** 2 + ((y - .3) / .045) ** 2 < 1, .1, h)


def acanthus(at, w=200 / 280):
    """One leaf for a capital: pairs of lobes up a broad stalk, the tip rolled over."""
    mid = w / 2
    out = [stroke(at, [(mid, -.1), (mid, .9)], (.33, .33, .32, .28, .2), .42, full=.25)]
    for k, (y, reach, rise, wide) in enumerate(((-.06, .31, .2, .05), (.12, .33, .21, .054), (.31, .32, .22, .054), (.50, .27, .21, .05), (.68, .18, .19, .044))):
        out += [lobe(at, (mid + s * .03, y), (mid + s * reach, y + rise), wide, .33, .4 + .035 * k, 3, .05 * s) for s in (-1, 1)]
        out += [stroke(at, bend([(mid + s * .035, max(y - .25, 0)), (mid + s * .05, y), (mid + s * (.05 + reach * .35), y + rise * .5)], 16), .016, .82, groove=.1) for s in (-1, 1)]
    return lay(*out, stroke(at, [(mid, 0), (mid, .9)], (.05, .04, .035), .98, groove=.25), dome(at, mid, .93, .2, .075, 1.))


def husk(at, w=116 / 280):
    """A string of hanging buds, for the face of a pilaster."""
    out = [stroke(at, [(w / 2, 1), (w / 2, 0)], .018, .5)]
    for top in (.98, .65, .32):
        for a, wide in ((-26, .05), (26, .05), (0, .06)):
            d = np.array([np.sin(np.radians(a)), -np.cos(np.radians(a))])
            out.append(leaflet(at, (w / 2, top), np.array([w / 2, top]) + d * .28, wide, .75 if a else .95, .12 * np.sign(a)))
        out.append(dome(at, w / 2, top - .005, .05, .03, .95))
    return lay(*out)


def arms(at, w=420 / 560):
    """A coat of arms that belongs to nobody: a tower, a palm, waves and a star on a shield, crowned, with leaves falling round it."""
    mid = w / 2
    half = bend([(0, .125), (.1, .16), (.2, .255), (.245, .4), (.25, .55), (.25, .68)], 24)
    edge = [(mid + x, y) for x, y in half] + [(mid - x, y) for x, y in half[::-1]]
    shield = .35 * plate(at, edge, 1., .03)
    rim = stroke(at, edge + edge[:1], .018, .62)
    cross = lay(stroke(at, [(mid, .14), (mid, .68)], .012, .55), stroke(at, [(mid - .25, .44), (mid + .25, .44)], .012, .55))
    return lay(shield, rim, cross, _charges(at, mid), _crown(at, mid), _mantle(at, mid), _motto(at, mid))


def _charges(at, mid):
    """What stands in the shield's four quarters."""
    x, y = mid - .125, .47
    tower = lay(plate(at, [(x - .06, y), (x + .06, y), (x + .05, y + .13), (x - .05, y + .13)], .62, .012), *[plate(at, [(x + d - .014, y + .13), (x + d + .014, y + .13), (x + d + .014, y + .165), (x + d - .014, y + .165)], .62, .01) for d in (-.045, 0, .045)])
    x = mid + .125
    palm = lay(stroke(at, [(x - .02, y), (x - .005, y + .06), (x, y + .12)], (.014, .009), .6), *[leaflet(at, (x, y + .12), (x + .085 * np.cos(a), y + .12 + .075 * np.sin(a) - .01), .018, .62, .25 * np.sign(np.cos(a))) for a in np.radians((-25, 20, 65, 115, 160, 205))])
    t = np.linspace(0, 1, 30)
    waves = lay(*[stroke(at, np.stack([mid - .215 + .185 * t, v + .012 * np.sin(t * TURN * 2.5)], -1), .011, .58) for v in (.40, .36, .32)])
    star = lay(*[leaflet(at, (x - .01, .34), (x - .01 + .07 * np.sin(a), .34 + .07 * np.cos(a)), .022, .62) for a in np.arange(5) * TURN / 5])
    return lay(tower, palm, waves, star)


def _crown(at, mid):
    """An open crown of five leaves with pearls between."""
    band = [stroke(at, bend([(mid - .16, .745), (mid, .728), (mid + .16, .745)], 20), .024, .8), stroke(at, bend([(mid - .165, .775), (mid, .757), (mid + .165, .775)], 20), .009, .95)]
    for k in range(-2, 3):
        x, foot, tall = mid + k * .088, .765 + .004 * k * k, .1 - .012 * abs(k)
        band.append(lobe(at, (x - k * .012, foot), (x + k * .006, foot + tall), .019, .6, .1, 3))
    band += [stroke(at, [(mid + k * .088, .765), (mid + k * .09, .81)], .01, .6) for k in (-1.5, -.5, .5, 1.5)]
    band += [dome(at, mid + k * .09, .822, .017, .017, .95) for k in (-1.5, -.5, .5, 1.5)]
    return lay(*band, *[dome(at, mid + k * .05, .745 - .016 * (1 - (k / 3) ** 2), .011, .011, 1.) for k in range(-3, 4)])


def _mantle(at, mid):
    """Leaves and scrolls falling down both sides of the shield."""
    half, out = (np.abs(at[0] - mid) + mid, at[1]), []
    stem = bend([(mid + x, y) for x, y in ((.17, .86), (.25, .87), (.3, .78), (.285, .66), (.305, .52), (.29, .38), (.26, .24), (.19, .13), (.09, .1))], 80)
    out.append(stroke(half, stem, (.02, .026, .028, .026, .026, .024, .016), .62, groove=.25))
    out += [stroke(half, curl(mid + .2, .905, .05, .012, -70, -1.25), (.02, .017, .012), .75), stroke(half, curl(mid + .31, .13, .055, .012, 150, 1.3), (.022, .018, .012), .75)]
    for x, y, dx, dy in ((.27, .84, .085, .05), (.295, .75, .07, .07), (.29, .64, .07, .08), (.3, .53, .065, .075), (.3, .42, .065, .08), (.28, .31, .085, .055), (.24, .2, .09, .0)):
        out.append(lobe(half, (mid + x, y), (mid + x + dx, y + dy), .018, .62, 0., 3, .08))
    for x, y, dx, dy in ((.285, .6, -.025, -.09), (.285, .45, -.02, -.09), (.25, .22, -.09, .0)):
        out.append(leaflet(half, (mid + x, y), (mid + x + dx, y + dy), .02, .56, .2))
    return lay(*out)


def _motto(at, mid):
    t = np.linspace(-1, 1, 30)
    ribbon = stroke(at, np.stack([mid + .27 * t, .065 + .035 * t ** 2], -1), .035, .5, full=.15)
    return lay(ribbon, *[stroke(at, [(mid + .02 + k * .05, .052), (mid + .02 + k * .05, .078)], .008, .62) for k in np.arange(-4, 4) + .1])


# the whole picture --------------------------------------------------------------------------------------------

BANDS = (("egg", egg, 64, 64, 4), ("bead", bead, 32, 32, 76), ("knot", knot, 64, 64, 116), ("leaf", leaf, 64, 96, 188), ("vine", vine, 256, 160, 292))   # drawing, one repeat's width, height, first row
CELLS = (("arms", arms, 0, 464, 420, 560), ("shell", shell, 424, 464, 280, 280), ("mask", mask, 424, 744, 280, 280), ("acanthus", acanthus, 708, 464, 200, 280),
         ("husk", husk, 908, 464, 116, 280), ("rose", rose, 706, 744, 158, 158), ("volute", volute, 866, 744, 158, 158), ("swag", swag, 706, 904, 318, 120))                                            # drawing, left, top, width, height
RELIEF = dict(egg=15, bead=9, knot=11, leaf=15, vine=17, arms=26, shell=26, mask=36, acanthus=26, husk=15, rose=15, volute=13, swag=17)           # how far the carving stands out, in pixels


def heights(size=1024):
    """Everything in its place, in pixels of height."""
    from scipy.ndimage import zoom
    small = lambda h: zoom(h, 1 / OVER, order=1, grid_mode=True, mode="nearest")
    out = np.zeros((size, size), np.float32)
    for name, draw, wide, high, row in BANDS:
        one_ = small(wrapped(draw, wide, high)) * RELIEF[name]
        out[row:row + high] = np.tile(one_, (1, size // wide))
    for name, draw, left, top, wide, high in CELLS:
        out[top:top + high, left:left + wide] = small(draw(net(wide, high))) * RELIEF[name]
    return out


def carving(size=1024):
    """The whole atlas: colour with its cut-out, bumps, and shade with roughness."""
    from scipy.ndimage import gaussian_filter
    h = heights(size)
    worn = gaussian_filter(h, .8)
    dx, dy = np.gradient(worn, axis=1), np.gradient(worn, axis=0)
    grain = one("Concrete047A", "NormalGL", size) * 2 - 1
    n = np.stack([-dx + grain[..., 0] * .5, dy + grain[..., 1] * .5, np.ones_like(h)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    hollow = np.clip(sum((gaussian_filter(h, r) - h) * k for r, k in ((3, .05), (9, .045), (20, .03))), 0, 1)
    colour = neutral(one("Concrete047A", "Color", size), contrast=1.1, hue=.25)
    colour = colour * (1 - hollow[..., None] * np.array((.62, .66, .74), np.float32)) * (1 + .05 * np.clip(soften(h, 1) - soften(h, 6), -2, 2)[..., None])
    o = packed("Concrete047A", size, (.7, .92))
    o[..., 0] *= 1 - .75 * hollow
    save("carving", colour, n * .5 + .5, o, np.clip((h - .25) / 1.5, 0, 1))


SETS = {"carving": carving}
