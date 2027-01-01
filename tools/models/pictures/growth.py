"""Painters of whole plants and big leaves, each filling one page: the kinds of growth that foliage.py builds its cells from.

Where there is a scan of a leaf it is used, by way of cuttings.py. Banana leaves, spiky blades, moss and bark are painted from nothing.
"""
import numpy as np

from .cuttings import along, curve, dyed, leaf, leaves, one_of, over, room, sprig, stamp, stroke

GREY = np.array([.3, .6, .1], np.float32)


def grid(page):
    """Every pixel's x and y, and how wide and high the page is."""
    high, wide = page["deep"].shape
    y, x = np.mgrid[:high, :wide].astype(np.float32)
    return x, y, wide, high


def noise(dice, shape, *sizes):
    """Soft blotches of several sizes added up, about 0 and mostly within 1 of it."""
    import cv2
    out = np.zeros(shape, np.float32)
    for size in sizes:
        small = dice.normal(0, 1, (int(shape[0] / size) + 3, int(shape[1] / size) + 3)).astype(np.float32)
        out += cv2.resize(small, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)
    return out / max(1., len(sizes) ** .5)


def mix(a, b, how):
    """Between two colours, pixel by pixel."""
    return np.asarray(a, np.float32) * (1 - how[..., None]) + np.asarray(b, np.float32) * how[..., None]


def lay(page, rgb, a, nx, ny):
    """Puts a painted thing on the page: colour, how solid, and which way its face leans."""
    n = np.stack([nx, ny, np.ones_like(nx)], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    over(page, 0, 0, np.dstack([rgb * a[..., None], a]).astype(np.float32), (n * a[..., None]).astype(np.float32))


# big leaves ---------------------------------------------------------------------------------------------------

def banana(page, dice, torn=.35, old=0.):
    """A long paddle with ribs running out to its edge. Wind tears it along them, and the torn strips hang each their own way."""
    x, y, wide, high = grid(page)
    t = (high - 4 - y) / (high - 14)
    s = np.clip((t - .075) / .925, 0, 1)
    half = wide * .46 * (1 - (1 - np.clip(s / .32, 0, 1)) ** 2.4) * (1 - np.clip((s - .48) / .52, 0, 1) ** 2.3)
    off = x - wide / 2 - wide * .02 * np.sin(t * 3.4)
    side, out = np.where(off > 0, 1, -1), np.abs(off)
    rib = t * high - out * .2 - out ** 2 / wide * .35 + (side > 0) * 9000         # the same number all along one rib
    share = out / np.maximum(half, 1)
    look = dict(a=np.clip(half - out + .5, 0, 1) * (s > 0), lean=np.zeros_like(x), tone=np.ones_like(x), grain=noise(dice, x.shape, 14, 90),
                brown=np.clip(1.5 - (half - out) / np.maximum(4 + 6 * old + 4 * noise(dice, x.shape, 60), 1.5), 0, 1))
    for way in (-1, 1):
        _tear(dice, look, side == way, rib, share, np.sort(dice.uniform(.1, .97, int(26 * torn) + 2)) * high + (way > 0) * 9000, torn, old)
    line = dice.normal(0, 1, 20000).astype(np.float32)
    fine, broad = line[rib.astype(int) % 20000], np.convolve(line, np.ones(13) / 3.6, "same")[rib.astype(int) % 20000]
    rgb = mix((.045, .105, .016), (.1, .175, .03), np.clip(.5 + .16 * fine + .14 * broad + .16 * noise(dice, x.shape, 90, 200), 0, 1)) * look["tone"][..., None]
    rgb = mix(rgb, (.2, .2, .035), np.clip(old * .7 + .35 * noise(dice, x.shape, 160) - .1, 0, .8) * old)
    rgb = mix(rgb, mix((.15, .09, .04), (.3, .2, .1), np.clip(.45 + .22 * fine + .2 * broad, 0, 1)), look["brown"] * .9)
    lay(page, rgb, look["a"], -side * .24 + look["lean"] * .5 + .1 * fine, .1 * fine + .16 * broad + look["lean"])
    midrib = [(wide / 2 + wide * .02 * np.sin(k * 3.4), high - 4 - k * (high - 14)) for k in np.linspace(0, .985, 30)]
    stroke(page, midrib, wide * .03, 1.6, (.2, .235, .075), grain=.05, dark=.25)


def _tear(dice, look, here, rib, share, cuts, torn, old):
    """Cuts one half of a banana leaf into strips that lean and shade each their own way; some of an old leaf's are brown from the edge in."""
    strip = np.searchsorted(cuts, rib)
    each = lambda a, b: dice.uniform(a, b, len(cuts) + 1)[strip]
    look["lean"] += here * dice.normal(0, .3, len(cuts) + 1)[strip] * np.clip(share * 1.6, 0, 1)
    look["tone"] *= np.where(here, each(.84, 1.1), 1)
    look["brown"] = np.where(here & (each(0, 1) < old * .5), np.clip((share - each(.35, .95)) * 4 + .7 * look["grain"], 0, 1), look["brown"])
    for c in cuts:
        deep, gape = dice.uniform(.05, .8) ** (.5 + torn), dice.uniform(2, 6 + 40 * torn)
        gap = np.abs(rib - c) - gape * np.clip(share - deep, 0, 1) ** 1.3
        open_ = here & (share > deep)
        look["a"] = np.where(open_, look["a"] * np.clip(gap + .5, 0, 1), look["a"])
        look["brown"] = np.where(open_, np.maximum(look["brown"], np.clip(1 - gap / dice.uniform(2, 9), 0, 1)), look["brown"])


def blade(page, dice, shape, paint, hollow=.45, teeth=0, tip=0.):
    """One stiff upright leaf. shape gives its half width for t from 0 (foot) to 1 (tip), paint its colour for t, s across and noise."""
    x, y, wide, high = grid(page)
    t = np.clip((high - y) / (high - 12), 0, 1.1)
    half = np.maximum(shape(np.clip(t, 0, 1)) * (wide / 2 - 10), .1) * (t <= 1)
    s = np.clip((x - wide / 2) / np.maximum(half, 1), -1, 1)
    grain = noise(dice, x.shape, 2)[:1].repeat(high, 0) * .5 + noise(dice, x.shape, 7, 60) * .5
    for k in np.linspace(.03, .93, teeth):
        for way in (-1, 1):
            at = np.array([wide / 2 + way * (shape(np.array([k]))[0] * (wide / 2 - 10) - 1.5), high - k * (high - 12)])
            stroke(page, [at, at + (way * 7, -7 * dice.uniform(-.3, .8))], 3.2, .8, (.06, .025, .015), dark=0)
    lay(page, paint(t, s, grain), np.clip(half - np.abs(x - wide / 2) + .5, 0, 1) * (half > .6), -s * hollow + grain * .06, grain * .04)
    if tip:
        stroke(page, [(wide / 2, 12 + high * tip), (wide / 2, 3)], 2.6, .9, (.06, .025, .015), dark=0)


def agave(page, dice):
    """Blue-grey, with brown hooks and the print of the leaf that lay against it in the bud."""
    def paint(t, s, grain):
        mark = np.abs(np.abs(s) - .55 - .25 * t) < .035
        rgb = mix((.085, .145, .095), (.17, .235, .165), np.clip(.5 + .35 * grain + .25 * t - .2 * np.abs(s), 0, 1)) * (1 + .18 * mark[..., None])
        return mix(rgb, (.3, .27, .12), np.clip((np.abs(s) - .9) * 9, 0, .75))
    blade(page, dice, lambda t: np.minimum(.78 + .5 * t, 1.16 * (1 - t) ** .62), paint, teeth=19, tip=.035)


def sword(page, dice):
    """Snake plant: dark wavy bands and a yellow edge."""
    def paint(t, s, grain):
        rgb = mix((.022, .055, .02), (.13, .19, .09), np.clip(.5 + .9 * np.sin(t * 95 + 2.5 * np.sin(s * 5 + t * 21) + grain * .5), 0, 1))
        return mix(rgb, (.48, .42, .09), np.clip((np.abs(s) - .78) * 12, 0, 1))
    blade(page, dice, lambda t: np.minimum(.7 + .8 * t, 1.) * np.clip((1 - t) * 4.2, 0, 1) ** .55, paint, .5)


def ti(page, dice):
    """Wine red with brighter edges and some green left in it."""
    def paint(t, s, grain):
        rgb = mix((.085, .012, .026), (.05, .065, .02), np.clip(.35 + .5 * grain - .5 * t, 0, 1))
        return mix(rgb, (.42, .03, .085), np.clip((np.abs(s) - .62 + .22 * grain) * 1.7, 0, .8))
    blade(page, dice, lambda t: np.maximum(np.sin(np.pi * np.clip(t * .97 + .03, 0, 1) ** .8), 0) ** .75, paint, .5)


def aloe(page, dice):
    """One fat blade with soft teeth down both edges and pale flecks."""
    high, wide = page["deep"].shape
    for side in (-1, 1):
        for k in np.linspace(.02, .9, 24):
            x, y = wide / 2 + side * (wide / 2 - 11) * (1 - .76 * k), high - k * (high - 10)
            stroke(page, [(x - side * 2, y), (x + side * 7, y - 5)], 3, .8, (.42, .4, .22), dark=0)
    stamp(page, leaves("aloe")[0], wide / 2, high + 2, 0, high - 8, wide=.97, fold=0, dark=0, tint=(1.05, 1.1, .95))


def monstera(page, dice):
    """One big heart with slots and holes between its ribs, cut into a scanned heart leaf."""
    high, wide = page["deep"].shape
    stamp(page, leaves("heart")[0], wide / 2, high * .99, 0, high * .97, wide=1.12, fold=.35, tint=(.72, .8, .9), dark=0)
    x, y = np.meshgrid(np.arange(wide, dtype=np.float32) - wide / 2, high * .84 - np.arange(high, dtype=np.float32))
    keep = np.ones_like(x)
    for side, k in [(side, k) for side in (-1, 1) for k in range(5)]:
        foot, a = (.02, .1, .19, .29, .4)[k] * high, np.radians((100, 82, 68, 56, 45)[k] + dice.normal(0, 3))
        far, across = x * side * np.sin(a) + (y - foot) * np.cos(a), x * side * np.cos(a) - (y - foot) * np.sin(a)
        start, half = wide * dice.uniform(.15, .22), wide * dice.uniform(.016, .026)
        slot = half * np.clip((far - start) / 16, 0, 1) ** .5 * (1 + np.clip(far - start, 0, 400) / 260)
        keep *= np.where(far > start, np.clip(np.abs(across + 6 * np.sin(far / 30)) - slot + .5, 0, 1), 1)
        if 0 < k < 4:
            keep *= np.clip(np.hypot((far - start * .62) / 1.9, across - wide * .004) - wide * .011 + .5, 0, 1)
    page["rgba"] *= keep[..., None]
    page["nrm"] *= keep[..., None]


# palms, grass -------------------------------------------------------------------------------------------------

def faded(kind, colour, keep=None):
    """Leaves of a kind, dried out to one colour."""
    return dyed(kind, lambda rgb, vein, s, t: np.array(colour) * np.clip((rgb @ GREY)[..., None] * 9, .35, 1.7), keep)


def frond(page, dice, tint=(1., 1., 1.), ragged=0., count=42, blades=()):
    """A whole feather of a palm leaf: two rows of folded leaflets on an arching stalk. A ragged one has lost some and let others hang."""
    high, wide = page["deep"].shape
    line, ways = curve(wide / 2, high - 2, -1.5, high * .955, .03, 24)
    blades = blades or leaves("blade")[:4] + leaves("blade")[5:]
    stroke(page, line, 8, 2, np.array((.19, .2, .06)) * tint, grain=.05)
    for k, side in [(k, side) for k in range(count) for side in (-1, 1) if dice.random() > ragged * .35]:
        t = .13 + .87 * (k / count) ** .93
        x, y, heading = along(line, ways, t)
        turn = heading + side * (66 + 55 * ragged - 42 * t ** 1.2) + dice.normal(0, 3 + 14 * ragged)
        bow = side * dice.uniform(-.02, .16 + .2 * ragged)
        reach = wide * .56 * min(1., (t - .06) * 5) ** .6 * (1 - t ** 3.2 * .62)
        stamp(page, one_of(dice, blades), x, y, turn, min(reach * dice.uniform(.9, 1.06), room(page, x, y, turn, 4, bow)), wide=dice.uniform(1.05, 1.6), bend=bow,
              tilt=(0, dice.normal(.05, .16)), fold=.5, tint=np.array(tint) * dice.uniform(.8, 1.12) * (1 + dice.normal(0, .04, 3)), flip=dice.random() < .5)
    stroke(page, line[6:], 5, 1.6, np.array((.2, .21, .065)) * tint, grain=.05, dark=.2)


def strip(page, dice, count=27):
    """One side of a palm frond: leaflets leaning to its tip, which is on the right, out of a stalk along the bottom edge.

    They stand on the first seven tenths of that edge and end above its last seven tenths: a card for them is a slanting one.
    """
    high, wide = page["deep"].shape
    blades = leaves("blade")[:4] + leaves("blade")[5:]
    for k in np.argsort(dice.uniform(0, 1, count)):
        x = 6 + (wide * .7 - 12) * (k + dice.uniform(-.2, .2)) / (count - 1)
        turn, bow = 36 + dice.normal(0, 3), dice.uniform(.02, .08)
        stamp(page, one_of(dice, blades), x, high + 4, turn, room(page, x, high, turn, 5, bow) * dice.uniform(.9, 1.), wide=dice.uniform(1., 1.45), bend=bow,
              tilt=(0, dice.normal(.05, .16)), fold=.5, tint=dice.uniform(.8, 1.12) * (1 + dice.normal(0, .04, 3)), flip=dice.random() < .5)


def fan(page, dice, count=35):
    """A fan palm's leaf: folded blades out of one point, grown together near it, on a long stalk."""
    high, wide = page["deep"].shape
    cx, cy = wide / 2, high * .57
    stroke(page, [(cx, high - 2), (cx + 3, high * .8), (cx, cy)], 7, 6, (.13, .17, .05), grain=.05)
    for k in sorted(range(count), key=lambda k: -abs(k - (count - 1) / 2)):
        turn = ((k + .5) / count * 2 - 1) * 148
        reach = min(wide * .49 * (1.1 - .2 * abs(turn) / 148) * dice.uniform(.93, 1.05), room(page, cx, cy, turn, 4))
        stamp(page, one_of(dice, leaves("blade")[:4]), cx, cy, turn, reach, wide=2.5, arch=.5, bend=dice.normal(0, .05), fold=.75,
              tint=np.array((.95, .97, 1.15)) * dice.uniform(.82, 1.08), flip=dice.random() < .5, dark=.35)


def clump(page, dice, kinds, count, reach=(.5, .97), sweep=34., bend=.3, foot=.2, tint=1., wide=(.8, 1.3)):
    """Blades standing out of one foot, the outer ones leaning and bending over, the ones behind in shade."""
    high, across = page["deep"].shape
    for j in range(count):
        lean = dice.normal(0, sweep / 2)
        x = np.clip(across / 2 + across * foot * (lean / sweep + dice.normal(0, .3)), 12, across - 12)
        bow = np.clip(bend * lean / sweep + dice.normal(0, .05), -.5, .5)
        tone = np.array(tint) * (.5 + .5 * (j + 1) / count) * dice.uniform(.8, 1.15) * (1 + dice.normal(0, .05, 3))
        stamp(page, one_of(dice, kinds), x, high + 2, lean, min(high * dice.uniform(*reach), room(page, x, high, lean, 6, bow)), wide=dice.uniform(*wide), bend=bow,
              tilt=dice.normal(0, .18, 2), fold=.3, tint=tone, flip=dice.random() < .5)


def oats(page, dice):
    """Sea oats: thin blades, and tall stalks with heavy flat heads hanging over."""
    high, wide = page["deep"].shape
    clump(page, dice, leaves("ribbon"), 46, (.3, .72), 40, .5, .25, (1.15, 1.05, .9), (.8, 1.3))
    for lean in (-9, 8, -5.5, 5, -1.5, 2.5):
        line, ways = curve(wide / 2 + lean * 3, high, lean * .55, high * dice.uniform(.72, .84), np.radians(lean) * .45, 16)
        stroke(page, line[:int(len(line) * .85)], 4, 2.4, (.25, .22, .09))                       # the head goes on from there
        x, y, heading = along(line, ways, .8)
        stamp(page, one_of(dice, leaves("seeds")), x, y, heading, min(high * .33, room(page, x, y, heading, 8, lean * .035)), wide=2.1, bend=lean * .035, fold=.1, tint=(1.2, 1.1, .95))


def reeds(page, dice):
    """Cat tails: tall flat blades with brown rods standing among them."""
    high, wide = page["deep"].shape
    clump(page, dice, leaves("ribbon") + leaves("blade")[:4], 30, (.6, .97), 14, .16, .4, (.95, 1., 1.), (.9, 1.5))
    for lean in (-7, 6, -3, 1):
        x, tall = wide / 2 + lean * 20, high * dice.uniform(.68, .86)
        at = lambda k: (x + np.sin(np.radians(lean)) * tall * k, high - tall * k)
        stroke(page, [at(0), at(1.1)], 4, 2, (.16, .17, .06))
        stroke(page, [at(.86), at(1.)], 11, 10, (.07, .032, .014), grain=.2, dark=.5)
    clump(page, dice, leaves("ribbon"), 16, (.35, .8), 20, .3, .4, (1.05, 1.05, .95), (.9, 1.4))


# flowers and small plants -------------------------------------------------------------------------------------

def bloom(page, dice, x, y, size, petals, count, heart=(.6, .5, .25), tone=1., dot=.1):
    """A flower seen more or less from in front."""
    first, squash = dice.uniform(0, 360), dice.uniform(.75, 1.)
    for k in range(count):
        stamp(page, one_of(dice, petals), x, y, first + 360 * k / count + dice.normal(0, 7), size * dice.uniform(.88, 1.06) * (squash if k % 2 else 1), wide=dice.uniform(.85, 1.1),
              tilt=dice.normal(0, .22, 2), fold=dice.uniform(.1, .5), tint=tone * dice.uniform(.84, 1.08), dark=.4, flip=dice.random() < .5)
    r = max(1.2, size * dot)
    stroke(page, [(x, y), (x + 1, y - 1)], r, r, np.array(heart) * tone, dark=.2)


def head(page, dice, x, y, wide, petals, florets, count, size, tone=1.):
    """A round head of many small flowers, the ones at its rim behind and in shade."""
    far = np.sqrt((np.arange(florets) + .5) / florets)
    for k in np.argsort(-far + dice.normal(0, .12, florets)):
        a = k * 2.4
        bloom(page, dice, x + np.cos(a) * far[k] * wide, y + np.sin(a) * far[k] * wide * .9, size, petals, count, tone=tone * (1.05 - .42 * far[k] ** 2), dot=.14)


def rosette(page, dice, kinds, count, long, sweep=150., foot=.97, stalk=0., tint=1., wide=(.75, 1.)):
    """Leaves out of one point near the bottom edge, on stalks if wanted: weeds and pot plants seen from the side."""
    high, across = page["deep"].shape
    for j, k in enumerate(np.linspace(-1, 1, count)[np.argsort(dice.uniform(0, 1, count))]):
        lean, depth = k * sweep / 2 + dice.normal(0, 5), .55 + .45 * (j + 1) / count
        x, y, size = across / 2 + k * across * .04, high * foot, high * long * dice.uniform(.8, 1.1)
        if stalk:
            reach = min(high * stalk * dice.uniform(.3, 1.1), room(page, x, y, lean, size * .5) * .92)
            line, ways = curve(x, y, lean * .6, max(8., reach), np.radians(lean) * .3)
            stroke(page, line, 3.2, 2.2, np.array((.11, .15, .05)) * depth)
            x, y, lean = along(line, ways, 1)
            lean = lean * 1.25 + dice.normal(0, 16)
        bow = dice.normal(0, .1)
        stamp(page, one_of(dice, kinds), x, y, lean, min(size, room(page, x, y, lean, 4, bow)), wide=dice.uniform(*wide), bend=bow, tilt=dice.normal(0, .2, 2),
              fold=dice.uniform(.15, .45), tint=np.array(tint) * depth * dice.uniform(.85, 1.12), flip=dice.random() < .5)


def creeper(page, dice):
    """Creeping fig: runners fanning up a wall, shingled with small flat leaves, thinning out at the edge."""
    high, wide = page["deep"].shape
    kinds, spots = leaves("small_heart") + leaves("oval")[:2], []
    for _ in range(70):
        line, ways = curve(wide * dice.uniform(.06, .94), high * dice.uniform(.5, 1.02), dice.normal(0, 26), high * dice.uniform(.3, .8), dice.normal(0, .3), 20)
        inside = line[(line[:, 0] > 36) & (line[:, 0] < wide - 36) & (line[:, 1] > 30)]
        if len(inside) > 3:
            stroke(page, inside[:-1], 2.6, 1.3, (.085, .06, .04), dark=.3)
        for t, side in [(t, side) for t in np.linspace(0, 1, 19) for side in (-1, 1)]:
            x, y, heading = along(line, ways, t)
            spots.append((x + dice.normal(0, 6), y + dice.normal(0, 6), heading + side * dice.uniform(25, 85), 46 - 20 * t ** 2, t))
    for x, y, turn, long, t in [spots[j] for j in dice.permutation(len(spots))]:
        if min(x, y, wide - x) > 34:
            stamp(page, one_of(dice, kinds), x, y, turn, long * dice.uniform(.8, 1.15), wide=dice.uniform(.85, 1.1), tilt=dice.normal(0, .16, 2), fold=.2,
                  tint=np.array((.85, .95, .95)) * dice.uniform(.6, 1.1) * (1 + .35 * t ** 2 * np.array((1.2, 1, .3))))


def finger(long=400, teeth=14):
    """One finger of a leaf like a narrow hand, painted from nothing: saw teeth along both edges, a pale rib, and a vein to every tooth."""
    wide = int(long * .3)
    y, x = np.mgrid[:long + 8, :wide].astype(np.float32)
    t, s = np.clip((long + 4 - y) / long, 0, 1), np.abs(x - wide / 2) / (wide / 2)                   # up from its foot, and out from its rib
    half = .8 * np.clip(np.sin(np.pi * t ** .85), 0, 1) ** .9
    edge = half * (.76 + .24 * (t * teeth % 1))                                                       # each tooth grows outwards and is cut off towards the tip
    vein, rib = np.cos(2 * np.pi * (t * teeth - s / np.maximum(half, .05))), np.exp(-(s / .055) ** 2)
    rgb = np.array((.05, .135, .024)) * (1 + .22 * np.clip(vein, 0, 1) ** 4 - .12 * np.clip(-vein, 0, 1))[..., None] * (1.12 - .3 * (1 - t))[..., None]
    rgb = rgb * (1 - .6 * rib[..., None]) + np.array((.17, .27, .085)) * .6 * rib[..., None]
    n = np.dstack([0 * t, -.3 * np.sin(2 * np.pi * (t * teeth - s / np.maximum(half, .05))) * (1 - rib), np.ones_like(t)])
    return leaf(rgb.astype(np.float32), (np.clip((edge - s) * wide / 2 + .5, 0, 1) * (y < long + 4)).astype(np.float32), n.astype(np.float32), (wide / 2, long + 4.), float(long))


def hand(page, dice):
    """A leaf like a narrow hand with seven fingers on a long stalk, the shortest lowest."""
    high, wide = page["deep"].shape
    x, y, one = wide / 2, high * .655, finger()
    stroke(page, [(x, high), (x + 3, (y + high) / 2), (x, y)], 4, 3, (.13, .2, .07))
    for turn, long, slim in ((112, .4, .8), (-109, .42, .8), (69, .73, .86), (-71, .71, .86), (35, .94, .92), (-34, .93, .92), (0, 1., .95)):
        stamp(page, one, x, y, turn + dice.normal(0, 2), high * .635 * long, wide=slim, bend=dice.normal(0, .05) + .0006 * turn, tilt=dice.normal(0, .1, 2), fold=.35, tint=dice.uniform(.9, 1.08), dark=.5)


def scatter(page, dice, kinds, count, size, tint=1., margin=.16, dark=.5):
    """Loose things lying every way: fallen leaves, petals, needles."""
    high, wide = page["deep"].shape
    for _ in range(count):
        x, y = wide * dice.uniform(margin, 1 - margin), high * dice.uniform(margin, 1 - margin)
        turn, bow = dice.uniform(0, 360), dice.normal(0, .15)
        stamp(page, one_of(dice, kinds), x, y, turn, min(size * dice.uniform(.7, 1.2), room(page, x, y, turn, 4, bow)), wide=dice.uniform(.6, 1.1), bend=bow,
              tilt=dice.normal(0, .25, 2), fold=dice.uniform(0, .5), tint=np.array(tint) * dice.uniform(.6, 1.15), dark=dark, flip=dice.random() < .5)


# moss and seaweed: hanging things, drawn growing up -----------------------------------------------------------

def moss(page, dice):
    """Grey moss as it hangs off branches and wires: ropes of curled threads, thinner towards their ends."""
    high, wide = page["deep"].shape
    even = np.linspace(0, 1, 60)
    for j, far in enumerate(dice.permutation(np.linspace(-1, 1, 13))):
        reach = high * dice.uniform(.45, .985) * (1 - .3 * abs(far))
        path = wide * (.5 + .36 * far) + np.cumsum(dice.normal(0, 1, 60)) * 2.2
        for _ in range(7):
            x = np.clip(path + dice.normal(0, 9) + np.cumsum(dice.normal(0, 1.5, 60)), 6, wide - 6)
            stroke(page, np.stack([x, high - even * reach * dice.uniform(.6, 1)], -1), 2., 1.3, np.array((.16, .175, .12)) * dice.uniform(.5, 1.1), grain=.05, dark=.3)
        for t in dice.uniform(0, 1, 260):
            at = np.array([np.interp(t, even, path) + dice.normal(0, 13 * (1.15 - t)), high - t * reach])
            way = dice.normal(0, .7) + np.cumsum(dice.normal(0, .55, 7))
            bit = at + np.cumsum(np.stack([np.sin(way), -np.cos(way)], -1) * dice.uniform(3, 5.5), 0)
            bit[:, 0] = np.clip(bit[:, 0], 6, wide - 6)
            stroke(page, np.maximum(bit, 6), 1.9, 1.3, np.array((.19, .205, .145)) * dice.uniform(.45, 1.25) * (1 + .1 * (j % 3 - 1)), grain=.05, dark=.3)


def gutweed(page, dice, count=560, locks=21):
    """Green weed as it hangs from a pile at low water: thin strands that start at all heights, like a film, and gather into pointed wisps."""
    high, wide = page["deep"].shape
    ends, low = (np.arange(locks) + dice.uniform(.1, .9, locks)) / locks * wide, dice.uniform(.5, .98, locks) * high
    for j in range(count):
        x = wide * dice.uniform(.03, .97)
        k = np.abs(ends - x + dice.normal(0, 16)).argmin()
        foot = high * .45 * dice.random()
        reach, t = max(low[k] * dice.uniform(.72, 1) - foot, high * .12), np.linspace(0, 1, 9)
        side = x + (ends[k] - x) * .88 * t ** 1.7 + np.cumsum(dice.normal(0, 1.5, 9)) * (1 - .6 * t)
        hue = np.array((.09, .15, .02)) * (.4 + .65 * (j + 1) / count) * dice.uniform(.75, 1.25) * (1 + dice.normal(0, .07, 3))
        stroke(page, np.stack([np.clip(side, 7, wide - 7), high - foot - t * reach], -1), 3.3 * dice.uniform(.75, 1.3), 1.4, hue, grain=.1, dark=.35, seed=j)


def wrack(page, dice, count=34):
    """Brown seaweed: stems with narrow toothed leaves and clusters of little floats."""
    high, wide = page["deep"].shape
    gold = faded("willow", (.15, .09, .018)) + faded("toothed", (.12, .075, .016), 1)
    for j in range(count):
        depth = .45 + .55 * j / count
        x, lean, bow = wide * dice.uniform(.3, .7), dice.normal(0, 24), dice.normal(0, .25)
        long = min(high * dice.uniform(.55, .97), room(page, x, high, lean, 30, bow))
        sprig(page, dice, gold, x, high, lean, long, 92, 15, 48, bow, stem=(.13, .08, .02), thick=3, gloom=depth, young=(1.5, 1.45, 1.2), wide=.8)
        line, _ = curve(x, high, lean, long, bow, 30)
        for q in line[dice.integers(4, 30, 16)] + dice.normal(0, 9, (16, 2)):
            stroke(page, [q, q + 1], 5.5, 5, np.array((.26, .16, .035)) * depth * dice.uniform(.7, 1.2), dark=.5)


# stems: pictures that go right across their cell --------------------------------------------------------------

def rod(page, dice, low, pale, rings=0, streak=1., sheath=0.):
    """Bark, cane or trunk, flat as if unrolled. rings are leaf scars, sheath the papery edges of old leaf bases."""
    import cv2
    x, y, wide, high = grid(page)
    line = cv2.resize(noise(dice, (high // 24 + 1, wide), 2.5), (wide, high), interpolation=cv2.INTER_CUBIC) * streak
    rgb = mix(low, pale, np.clip(.5 + .3 * line + .2 * noise(dice, x.shape, 12, 110), 0, 1))
    ny = np.zeros_like(x)
    if rings:
        at = (y + 5 * np.sin(x / wide * 6.28)) / high * rings + .25 * np.sin(y / high * 9)
        near = (at % 1 - .5) * high / rings
        rgb = mix(rgb, np.array(pale) * 1.35 + .03, np.clip(1 - np.abs(near) / 4.5, 0, 1) * .8) * (1 - .3 * np.clip(1 - np.abs(near - 9) / 8, 0, 1))[..., None]
        ny = np.clip(near / 5, -1, 1) * np.exp(-np.abs(near) / 7) * .9
    if sheath:
        edge = (x / wide + y / high * 1.7 + .06 * np.sin(y / 70)) * 2.3 % 1
        rgb = mix(rgb, (.17, .1, .05), np.clip(1 - edge * 5 + .5 * noise(dice, x.shape, 20), 0, 1) * sheath) * (.72 + .28 * np.clip(edge * 3, 0, 1))[..., None]
    lay(page, rgb, np.ones_like(x), .28 * line, ny + .1 * line)
