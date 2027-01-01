"""Limestone: the two pictures that all rock on the islands wears, the relief of real cliffs that parts/rocks.py presses into its shapes, and the fans that grow on it.

karst is rock eaten by rain and spray into pits and knife edges, for tops and shelves. cliffrock is the face of a cliff: beds, honeycombs in patches, stains that
ran down. Both are pale and take a tint. The relief comes from Poly Haven's scanned cliffs of weathered dune rock (CC0), looked at straight from the front: how
far the rock stands out at each spot, and how light it is there. It goes to build/props/rock_relief.npz. Needs bpy for the scans, like props.py.
"""
import numpy as np

from shop.places import PROPS

from .props import read_model
from .tools import EYE, eye, light, one, save, soften, spread

ALONE = True
DOT = .06                                          # metres from one sample of the relief to the next
FACES = {                                          # a scan, the part of it that is used (x and z in metres), and which way its long side is turned
    "honey": ("coastal_cliff_02", (-19.5, 19.5), (.7, 8.2)),          # pockets and overhanging lips
    "massive": ("coastal_cliff_01", (-41, -3), (1.2, 9.)),            # thick beds with a long hollow between them
}


# the two pictures ---------------------------------------------------------------------------------------------

def _blur(a, r):
    """A blur r dots wide that wraps round the edges; tools.soften does the same and takes minutes when r is large."""
    size = a.shape[0]
    y, x = np.fft.fftfreq(size)[:, None], np.fft.rfftfreq(size)[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * r) ** 2 * (x * x + y * y)), a.shape).astype(np.float32)


def _near(size, count, seed, flat=1., k=4):
    """The nearest few of count points strewn over a square, for each of its dots: how far, in shares of the square, and which. flat squeezes them upright."""
    from scipy.spatial import cKDTree
    dice = np.random.default_rng(seed)
    spots = dice.random((count, 2)) * (1, 1 / flat)
    y, x = (np.indices((size, size)) + .5) / size
    far, which = cKDTree(spots, boxsize=(1, 1 / flat)).query(np.stack([x.ravel(), (y / flat).ravel()], -1).astype(float), k)
    return far.reshape(size, size, k), which.reshape(size, size, k), dice


def _pits(size, count, wide, seed, flat=1., deep=.5):
    """Hollows with round floors and sharp rims, 0 at the rim and 1 in the deepest. wide: the smallest and the largest radius, in shares of the square."""
    far, which, dice = _near(size // 2, count, seed, flat)
    r, much = dice.uniform(*wide, count), dice.uniform(deep, 1, count)
    return _twice(((1 - np.clip(far / r[which], 0, 1) ** 2) ** .8 * much[which]).max(-1).astype(np.float32))


def _twice(a):
    """A picture at twice its size, soft between its dots."""
    size = a.shape[0] * 2
    y, x = np.indices((size, size)).astype(np.float32) / 2 - .25
    return _taken(a, y, x)


def _taken(a, y, x):
    from scipy.ndimage import map_coordinates
    return map_coordinates(a, [y, x], order=1, mode="grid-wrap")


def _clouds(size, seed, steps=(6, 13, 29, 61, 131, 290), fall=.8):
    """Lumps of all sizes, the large ones strongest, about 0 and mostly between -1 and 1."""
    dice, out = np.random.default_rng(seed), np.zeros((size, size), np.float32)
    for s in steps:
        a = _blur(dice.standard_normal((size, size)).astype(np.float32), size / s / 3)
        out += a / a.std() * (steps[0] / s) ** fall
    return out / out.std() / 1.6


def _shifted(a, by, far):
    """A picture pulled about by two others, so that nothing in it stays round."""
    y, x = np.indices(a.shape).astype(np.float32)
    return _taken(a, y + by[0] * far, x + by[1] * far)


def _bumps(h, tile):
    """Normals of a height in metres on a picture tile metres across."""
    step = tile / h.shape[0]
    dx, dy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2 / step, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / 2 / step
    n = np.stack([-dx, -dy, np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5


def _dressed(name, h, pits, tile, scan, grey, mean, seed):
    """Colour, bumps and hollows out of a height: the scan's own speckle, dark in the pits, bleached on the edges."""
    size = h.shape[0]
    c = light(one(scan, "Color", size))
    lum = c @ EYE.astype(np.float32)
    c = c * (.2 + .8 * lum.mean() / np.maximum(_blur(lum, size / 7), 1e-3))[..., None]
    lum = (c @ EYE.astype(np.float32))[..., None]
    c = (lum * grey + c * (1 - grey)) / np.maximum(lum, .02) * lum.mean() * np.clip(lum / lum.mean(), .2, 2) ** .62
    low = h - _blur(h, size / 40)
    low = low / low.std()
    shade = np.clip(1 + .12 * low, .62, 1.3) * (1 - np.clip(pits, 0, 1) * (.15 + .09 * _clouds(size, seed + 1))) * (1 + .1 * _clouds(size, seed))
    c = c * shade[..., None]
    c = c * mean / (c @ EYE.astype(np.float32)).mean()
    rough = np.clip(.86 - .03 * low, .7, .97)
    o = np.stack([np.clip(1 + .1 * np.minimum(low, 0) - .2 * pits, .3, 1), rough, np.zeros_like(h)], -1)
    save(name, eye(np.clip(c, 0, 1)), _bumps(h, tile), o)


def karst(size=2048, tile=3.):
    """Ironshore: pits within pits, and the walls between them worn to blades."""
    pull = _clouds(size, 3), _clouds(size, 4)
    big = _shifted(_pits(size, 210, (.02, .062), 5), pull, size / 60)
    mid = _shifted(_pits(size, 1300, (.009, .024), 6, deep=.3), pull[::-1], size / 120)
    small = _pits(size, 7000, (.003, .009), 7, deep=.2)
    h = .03 * _clouds(size, 8, fall=1.25) - .085 * big - .038 * mid - .011 * small
    _dressed("karst", h, .75 * big + .55 * mid + .25 * small, tile, "rock_boulder_dry", .85, .56, 9)


def cliffrock(size=2048, tile=4.):
    """A cliff's face: thin beds, a few cracks, and here and there a patch of honeycomb. Spots all over it would read as the coat of a leopard."""
    pull = _clouds(size, 13), _clouds(size, 14)
    where = np.clip(_clouds(size, 15, (3, 7, 15, 40)) * 1.5 - .3, 0, 1)
    comb = _shifted(np.maximum(_pits(size, 420, (.016, .036), 16, flat=.55), .7 * _pits(size, 1500, (.006, .016), 22, flat=.6)), pull, size / 70) * where
    small = _pits(size, 6000, (.004, .011), 17, flat=.8, deep=.2)
    dice = np.random.default_rng(18)
    beds = soften(np.repeat(dice.standard_normal((size, 1)).astype(np.float32), size, 1), size / 300)
    beds = _shifted(beds / beds.std(), (pull[0], pull[1]), size / 60)
    far, which, _ = _near(size // 2, 26, 19, 1.5, 2)          # the cracks run where two of these points are equally near
    crack = np.exp(-((far[..., 1] - far[..., 0]) / .0035) ** 2).astype(np.float32)
    step = dice.normal(0, 1, 26)[which[..., 0]].astype(np.float32)
    crack, step = (_shifted(_twice(a), pull, size / 60) for a in (crack, soften(step, 1)))
    h = .05 * _clouds(size, 20, fall=1.05) + .0065 * beds * (.35 + .65 * spread(pull[1])) + .02 * step - .055 * comb - .01 * small - .035 * crack * spread(pull[0]) ** 1.3
    _dressed("cliffrock", h, .4 * comb + .2 * small + .9 * crack * spread(pull[0]) ** 2, tile, "rock_boulder_dry", .74, .54, 21)


# sea fans -------------------------------------------------------------------------------------------------------

def _net(size, high, count, seed):
    """A fan's mesh: threads that run out from its foot, tied across to one another, thicker near the foot. How near each dot is to a thread, in dots."""
    from scipy.spatial import cKDTree
    dice, y, x = np.random.default_rng(seed), *np.indices((high, size)).astype(np.float32)
    u, v = (x - size / 2) / high * 1.5, 1 - y / high
    r, a = np.hypot(u, v + .04), np.arctan2(u, v + .04)
    spots = np.stack([dice.uniform(-1.3, 1.3, count) * 1.5, dice.uniform(0, 1.1, count) ** .8], -1)
    way = np.stack([a * (1.1 + .4 * r) + .03 * np.sin(r * 23 + a * 5), r * .42 + .02 * np.sin(a * 17)], -1)
    far, _ = cKDTree(spots * (1, .42)).query(way.reshape(-1, 2), 2)
    return ((far[:, 1] - far[:, 0]).reshape(high, size) * high * .62).astype(np.float32), r, a


def _ribs(size, high, seed, forks=6, open_=.44, thick=11., lean=0.):
    """Ribs that fork and fork again from a foot at the bottom middle, drawn as lines. Returns how solid each dot is and how far out along its rib."""
    import cv2
    dice, page = np.random.default_rng(seed), np.zeros((high, size), np.uint8)

    def grow(x, y, a, long, wide, left):
        for _ in range(3):          # each length bends a little
            to = x + np.sin(a) * long / 3, y - np.cos(a) * long / 3
            cv2.line(page, (int(x * 8), int(y * 8)), (int(to[0] * 8), int(to[1] * 8)), 255, max(1, int(round(wide))), cv2.LINE_AA, 3)
            (x, y), a = to, a + dice.normal(0, .07) - a * .03
        for turn in ((-1, 1) if dice.random() < .85 else (-1, 0, 1)) if left else ():
            grow(x, y, a + turn * open_ * dice.uniform(.5, 1.1), long * dice.uniform(.72, .95), wide * .74, left - 1)
    grow(size / 2, high - 1, lean, high * .2, thick, forks)
    return page.astype(np.float32) / 255


def _fan(size, high):
    """A purple fan, which is one lace between ribs, its edge lobed and torn."""
    near, r, a = _net(size, high, 2600, 31)
    edge = .86 + .05 * np.sin(a * 5 + 1) + .04 * np.sin(a * 11) + .025 * np.sin(a * 23 + 2) - .3 * np.abs(a) ** 2.5
    gap = np.exp(-((a - .33) / .035) ** 2) * (r > .5) + np.exp(-((a + .52) / .03) ** 2) * (r > .62)
    on = (r < edge - .3 * gap) & (np.abs(a) < 1.12 + .1 * np.sin(r * 9))
    lace = np.clip(2.6 + 1.6 * np.clip(1 - r * 1.5, 0, 1) - near, 0, 1) * on
    return np.maximum(lace, _ribs(size, high, 32, 6, .36, 12.) * (r < edge))


def _rods(size, high):
    """A sea rod: fat soft branches that all rise out of one foot, furred with polyps."""
    solid = np.max([_ribs(size, high, seed, 4, .34, 21., lean) for seed, lean in ((41, -.5), (44, -.12), (47, .2), (52, .55))], 0)
    fur = np.random.default_rng(5).normal(0, 1, solid.shape).astype(np.float32)
    return np.clip(soften(solid, 2.2) * 2.4 - .7 + .22 * soften(fur, 1.2) * 3, 0, 1)


def seafan(size=1536):
    """Two cut-outs side by side: a lace fan on the left and a sea rod on the right, pale, to be tinted."""
    half = size // 2
    a = np.concatenate([_fan(half, half), _rods(half, half)], 1)
    body = soften(a, 2.5)
    tone = .62 + .3 * np.clip(body, 0, 1) + .08 * np.random.default_rng(6).normal(0, 1, a.shape).astype(np.float32)
    c = np.repeat(np.clip(tone, .3, 1)[..., None], 3, 2)
    o = np.stack([np.ones_like(a), np.full_like(a, .9), np.zeros_like(a)], -1)
    save("seafan", c, _bumps(soften(a, 1.5) * .006, 1.4), o, a)


# the relief of real cliffs --------------------------------------------------------------------------------------

def _seen(scan, x, z):
    """A scanned cliff looked at from the front: how far each spot stands out, and its colour's lightness."""
    from shop.rays import Rays

    from .thinning import sample, weights
    from .tools import read
    from shop.places import SCANS
    mesh = read_model(scan)[1]
    p, t = mesh["p"], mesh["t"]
    gx, gz = np.meshgrid(np.arange(*x, DOT), np.arange(*z, DOT))
    at = np.stack([gx.ravel(), np.full(gx.size, 60.), gz.ravel()], -1)
    far, who = Rays(p, t).first(at, np.tile((0., -1., 0.), (gx.size, 1, 1)))
    hit, y = who[:, 0] >= 0, 60 - far[:, 0]
    k = who[hit, 0]
    spot = at[hit] - np.stack([0 * far[hit, 0], far[hit, 0], 0 * far[hit, 0]], -1)
    uv = (mesh["uv"][k] * weights(p[t[k]], spot)).sum(1)
    lum = np.full(gx.size, np.nan)
    lum[hit] = (light(sample(read(SCANS / "models" / scan / "textures" / f"{scan}_diff_1k.jpg"), uv)) @ EYE)
    y[~hit] = np.nan
    return (_filled(a.reshape(gx.shape)) for a in (y, lum))


def _filled(a):
    """Spots where the look met nothing take the value next to them."""
    from scipy.ndimage import distance_transform_edt
    return a[tuple(distance_transform_edt(np.isnan(a), return_distances=False, return_indices=True))]


def _round(a, axis, lap):
    """Makes one end run on into the other: the last stretch fades into what would come before the first."""
    a = np.moveaxis(a, axis, 0)
    f = np.linspace(0, 1, lap).reshape(-1, *[1] * (a.ndim - 1))
    out = a[:-lap].copy()
    out[:lap] = a[:lap] * f + a[-lap:] * (1 - f)
    return np.moveaxis(out, 0, axis)


def relief():
    """Every face in FACES as a sheet that repeats both ways: metres in and out round its own soft middle, and lightness round 1."""
    from scipy.ndimage import gaussian_filter
    out = {}
    for name, (scan, x, z) in FACES.items():
        y, lum = _seen(scan, x, z)
        y = y - gaussian_filter(y, 2.4 / DOT, mode="nearest")
        lum = lum / np.maximum(gaussian_filter(lum, 3 / DOT, mode="nearest"), 1e-3)
        y, lum = (_round(_round(a, 1, int(3.5 / DOT)), 0, int(1.2 / DOT)) for a in (y, lum))
        out[name], out[name + "_light"] = np.clip(y, -1.6, 1.4).astype(np.float16), np.clip(lum, .3, 2.).astype(np.float16)
        print(name, y.shape, y.std(), np.percentile(y, (1, 50, 99)))
    PROPS.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(PROPS / "rock_relief.npz", **out)


SETS = {"karst": karst, "cliffrock": cliffrock, "seafan": seafan, "rock_relief": relief}
