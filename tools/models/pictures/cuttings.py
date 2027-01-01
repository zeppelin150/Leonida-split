"""Leaves cut out of scans and laid over each other again, each with its shadow on those below. Foliage.py draws its plants with this.

Colours here are light, not what the eye sees: turn them with tools.eye at the very end. A page is colour with how solid it is (already
multiplied in), bumps, and how deep a spot lies under others.
"""
import functools
import json

import numpy as np

from .tools import EYE, RAW, curl, fetch, light

SHEETS = dict(color=("Diffuse", "leaves_diff", "leaf_diff"), clear=("Alpha", "leaves_alpha", "opacity"), normal=("nor_gl", "leaves_nor_gl", "leaf_nor_gl"))

# Where leaves lie on their scans: stem end x, y and tip x, y as shares of the scan, then a box to stay in where junk lies near. Each kind
# has a scan, the light it is evened out to and how wide the spikes are that have to be shaved off. Odd ones come last: they are picked less.
LEAVES = {
    "leather": ("LeafSet022", (.055, .12, .022), 0, [(.48, .462, .503, .038), (.822, .452, .812, .054), (.49, .961, .492, .537), (.82, .95, .803, .524), (.19, .454, .18, .03)]),
    "ivy": ("LeafSet029", (.06, .135, .025), 0, [(.08, .173, .299, .164), (.386, .167, .646, .14), (.369, .5, .653, .496), (.741, .496, .979, .501), (.062, .838, .314, .832), (.756, .167, .964, .183), (.441, .826, .633, .856)]),
    "ivy_old": ("LeafSet017", (.05, .1, .035), 0, [(.227, .322, .239, .018), (.229, .636, .218, .371), (.776, .6, .747, .398), (.242, .962, .231, .694), (.75, .291, .74, .052)]),
    "beech": ("LeafSet011", (.17, .085, .035), 0, [(.172, .508, .188, .027), (.828, .516, .8, .019), (.81, .971, .813, .58), (.516, .52, .532, .022), (.502, .96, .483, .584), (.161, .951, .124, .59)]),
    "oak": ("LeafSet030", (.22, .105, .04), 0, [(.244, .15, .014, .124), (.492, .101, .259, .118), (.496, .373, .261, .362), (.742, .877, .514, .879), (.74, .149, .514, .141), (.993, .38, .75, .383)]),
    "broad": ("LeafSet009", (.075, .13, .03), 0, [(.157, .927, .167, .564), (.17, .451, .154, .04), (.827, .47, .827, .054), (.49, .471, .5, .037), (.494, .931, .508, .538)]),
    "heart": ("LeafSet023", (.07, .15, .025), 0, [(.523, .171, .992, .177), (.036, .503, .472, .491), (.516, .503, .992, .483), (.014, .844, .487, .821), (.554, .831, .974, .839), (.022, .187, .47, .187)]),
    "hibiscus": ("shrub_01", (.045, .098, .024), 9, [(.598, .406, .573, .02), (.826, .348, .787, .129), (.812, .768, .859, .394), (.369, .804, .336, .41), (.618, .879, .636, .709)]),
    "button": ("shrub_04", (.115, .15, .055), 0, [(.135, .319, .214, .1), (.67, .581, .626, .387), (.299, .915, .284, .642), (.613, .879, .57, .685), (.453, .926, .421, .7), (.509, .628, .478, .402)]),
    "oval": ("didelta_spinosa", (.07, .15, .025), 0, [(.555, .163, .689, .32), (.08, .311, .28, .207), (.267, .269, .46, .387), (.483, .312, .69, .406), (.087, .441, .242, .606)]),
    "spoon": ("searsia_lucida", (.055, .115, .028), 0, [(.177, .209, .06, .078), (.441, .164, .281, .224), (.495, .245, .379, .373), (.166, .375, .049, .208), (.317, .381, .185, .245)]),
    "willow": ("shrub_02", (.085, .15, .055), 13, [(.567, .85, .561, .318, .5, .3, .62, .86), (.923, .817, .822, .361), (.774, .82, .686, .41)]),
    "small_heart": ("shrub_03", (.085, .15, .03), 9, [(.19, .645, .167, .312), (.624, .93, .587, .604), (.533, .577, .525, .38), (.424, .347, .378, .12)]),
    "peri": ("periwinkle_plant", (.055, .13, .022), 0, [(.325, .963, .607, .835), (.61, .965, .872, .83), (.555, .713, .742, .69), (.59, .087, .747, .11), (.205, .15, .365, .17), (.155, .408, .235, .23)]),
    "trefoil": ("shrub_sorrel_01", (.07, .145, .035), 0, [(.187, .178, .235, .33), (.647, .195, .665, .37), (.213, .605, .245, .78)]),
    "geranium": ("potted_plant_01", (.075, .14, .035), 61, [(.232, .265, .21, .015, 0, 0, .46, .415), (.62, .635, .625, .372, .435, .37, .81, .78), (.667, .205, .647, .008, .52, 0, .83, .305), (.157, .875, .17, .7, .015, .695, .3, .98)]),
    "arrow": ("potted_plant_02", (.085, .15, .035), 21, [(.223, .403, .238, .007, .03, 0, .44, .63), (.566, .37, .595, .018, .427, .02, .715, .475), (.83, .268, .87, .012, .717, .01, .965, .37), (.238, .823, .216, .552, .095, .555, .372, .985)]),
    "palmate": ("pachira_aquatica_01", (.05, .115, .025), 0, [(.288, .383, .2, .048), (.741, .311, .607, .045), (.286, .822, .19, .462), (.768, .744, .628, .458)]),
    "fern": ("fern_02", (.06, .14, .025), 0, [(.167, .948, .177, .112), (.797, .894, .78, .109), (.41, .76, .37, .024), (.608, .5, .603, .027)]),
    "big": ("anthurium_botany_01", (.05, .11, .028), 0, [(.035, .077, .452, .165), (.481, .165, .988, .16), (.224, .341, .641, .43), (.687, .545, .018, .632), (.046, .892, .715, .883), (.916, .953, .845, .418)]),
    "striped": ("calathea_orbifolia_01", (.085, .145, .06), 0, [(.24, .455, .195, .025), (.695, .42, .61, .02), (.24, .945, .195, .525), (.697, .92, .61, .52)]),
    "dock": ("weed_plant_02", (.075, .14, .03), 25, [(.69, .376, .264, .384, .25, .28, .69, .48), (.8, .561, .143, .708, .1, .45, .8, .8), (.95, .89, .341, .951, .3, .8, .95, 1.), (.78, .165, .239, .11, .2, 0, .78, .28)]),
    "toothed": ("dandelion_01", (.07, .14, .03), 9, [(.137, .925, .095, .222), (.305, .19, .36, .78), (.503, .765, .96, .81)]),
    "blade": ("Foliage006", (.08, .16, .028), 0, [(.229, .431, .227, .014), (.398, .447, .389, .023), (.4, .973, .388, .51), (.54, .98, .518, .519), (.089, .958, .078, .053), (.247, .991, .258, .486)]),
    "ribbon": ("Foliage001", (.07, .135, .03), 0, [(.166, .905, .169, .057), (.356, .895, .348, .093), (.74, .908, .773, .109), (.637, .898, .698, .14), (.053, .903, .086, .091), (.263, .905, .209, .079)]),
    "strap": ("Foliage008", (.06, .13, .03), 0, [(.047, .077, .966, .07), (.04, .55, .964, .558), (.028, .75, .97, .767), (.107, .903, .927, .914), (.07, .663, .917, .689), (.101, .446, .854, .447)]),
    "seeds": ("Foliage002", (.3, .22, .1), 0, [(.853, .95, .862, .081), (.42, .961, .43, .101), (.644, .942, .636, .133), (.13, .969, .156, .15)]),
    "straw": ("grass_medium_02", (.3, .19, .09), 0, [(.467, .761, .608, .057), (.607, .802, .553, .448), (.808, .618, .844, .262)]),
    "tuft": ("grass_bermuda_01", (.085, .145, .035), 0, [(.653, .544, .639, .361), (.363, .536, .34, .407), (.102, .54, .09, .42), (.396, .31, .39, .03), (.888, .547, .883, .321)]),
    "shoot": ("grass_bermuda_01", (.085, .145, .035), 0, [(.782, .989, .77, .666), (.532, .989, .513, .686), (.094, .986, .108, .681), (.346, .984, .282, .63)]),
    "aloe": ("quiver_tree_01", (.085, .14, .07), 0, [(.492, .962, .492, .355), (.706, .962, .706, .35), (.598, .36, .6, .978), (.075, .282, .697, .283), (.085, .95, .085, .357)]),
    "petal": ("shrub_sorrel_01", (.7, .2, .5), 0, [(.664, .56, .602, .429), (.69, .602, .792, .508), (.618, .574, .47, .608), (.66, .64, .799, .686), (.611, .618, .6, .76)]),
    "pinwheel": ("periwinkle_plant", (.62, .1, .42), 0, [(.405, .358, .345, .25), (.875, .688, .895, .6)]),
    "daisy": ("flower_gazania", (.75, .22, .01), 0, [(.183, .822, .183, .665), (.509, .853, .52, .735)]),
    "puff": ("dandelion_01", (.75, .48, .01), 0, [(.677, .128, .677, .035), (.903, .125, .905, .03)]),
}


def _files(name):
    """A Poly Haven plant's leaf pictures: fetch in tools.py knows only the names that walls and floors use."""
    d = RAW / "plants" / name
    if not (d / "done").exists():
        d.mkdir(parents=True, exist_ok=True)
        curl(f"https://api.polyhaven.com/files/{name}", d / "files.json")
        doc = json.loads((d / "files.json").read_text())
        for short, keys in SHEETS.items():
            for key in [k for k in keys if k in doc][:1]:
                curl(doc[key]["2k"]["jpg"]["url"], d / f"{short}.jpg")
        (d / "done").touch()
    return {short: d / f"{short}.jpg" for short in SHEETS}


@functools.lru_cache(3)
def _sheet(name):
    """A scan: colour as light, how solid it is, and bumps from -1 to 1."""
    from PIL import Image
    if name[0].isupper():
        d = fetch(name)
        files = {k: sorted(d.glob(f"*_{w}.*"))[0] for k, w in (("color", "Color"), ("clear", "Opacity"), ("normal", "NormalGL"))}
    else:
        files = _files(name)
    rgb, bumps = (np.asarray(Image.open(files[k]).convert("RGB"), np.float32) / 255 for k in ("color", "normal"))
    clear = np.asarray(Image.open(files["clear"]).convert("L"), np.float32) / 255 if files["clear"].exists() else _wedges(name, rgb.shape[:2])
    return light(rgb).astype(np.float32), clear, bumps * 2 - 1


def _wedges(name, shape):
    """What is leaf on the aloe's scan, which does not say: a wedge from every stem end to its tip."""
    y, x = np.mgrid[:shape[0], :shape[1]].astype(np.float32) / shape[0]
    clear = np.zeros(shape, np.float32)
    for bx, by, tx, ty in [s for scan, _, _, spots in LEAVES.values() if scan == name for s in spots]:
        long = np.hypot(tx - bx, ty - by)
        ux, uy = (tx - bx) / long, (ty - by) / long
        t, side = ((x - bx) * ux + (y - by) * uy) / long, np.abs((y - by) * ux - (x - bx) * uy)
        half = (.053 - .039 * t) * np.sqrt(1 - np.clip((t - .9) / .1, 0, 1) ** 2)
        clear = np.maximum(clear, np.clip((half - side) * shape[0] + .5, 0, 1) * ((t > 0) & (t < 1)))
    return clear


def _own(clear, b, t, box, clean):
    """Where one leaf lies: the patch that most of the line from its stem to its tip runs over."""
    import cv2
    high, wide = clear.shape
    solid = (clear > .5).astype(np.uint8)
    if box:
        x0, y0, x1, y1 = (int(v * wide) for v in box)
        keep = np.zeros_like(solid)
        keep[y0:y1, x0:x1] = 1
        solid *= keep
    if clean:
        solid = cv2.morphologyEx(solid, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (clean, clean)))
    spots = cv2.connectedComponents(solid, connectivity=4)[1]
    way = t - b
    walk = b + way * np.linspace(.12, .88, 40)[:, None, None] + np.array([-way[1], way[0]]) * np.array([-.05, -.025, 0, 0, .025, .05])[:, None]
    walk = np.round(walk.reshape(-1, 2)).astype(int).clip(0, high - 1)
    found = spots[walk[:, 1], walk[:, 0]]
    return spots == np.bincount(found[found > 0]).argmax()


def cut(name, spot, clean=0):
    """One leaf off a scan, turned so that it grows straight up from its stem end."""
    import cv2
    rgb, clear, bumps = _sheet(name)
    b, t = np.array(spot[:2]) * clear.shape[0], np.array(spot[2:4]) * clear.shape[0]
    mine = _own(clear, b, t, spot[4:], clean)
    long = float(np.linalg.norm(t - b))
    up = (t - b) / long
    right = np.array([-up[1], up[0]])
    p = np.stack(np.nonzero(mine)[::-1], -1) - b
    (u0, u1), (v0, v1) = [((p @ w).min() - 4, (p @ w).max() + 4) for w in (right, up)]
    size = int(u1 - u0) + 1, int(v1 - v0) + 1
    way = np.array([[right[0], -up[0], b[0] + u0 * right[0] + v1 * up[0]], [right[1], -up[1], b[1] + u0 * right[1] + v1 * up[1]]])
    flat = lambda a: cv2.warpAffine(a, way, size, flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP)
    a = cv2.erode(flat(clear * cv2.dilate(mine.astype(np.float32), np.ones((3, 3)))), np.ones((3, 3)))
    n = flat(bumps)
    n = np.stack([n[..., 0] * right[0] - n[..., 1] * right[1], n[..., 0] * up[0] - n[..., 1] * up[1], n[..., 2]], -1)
    return leaf(flat(rgb), a, n, (-u0, v1), long)


def leaf(rgb, a, n, base, long):
    """A leaf ready to be laid down, in every size from its own down to a speck. base is its stem end, long how far up its tip is."""
    import cv2
    sizes = [(np.dstack([rgb * a[..., None], a]).astype(np.float32), (n * a[..., None]).astype(np.float32))]
    while min(sizes[-1][1].shape[:2]) > 10:
        high, wide = sizes[-1][1].shape[:2]
        sizes.append(tuple(cv2.resize(v, (max(1, wide // 2), max(1, high // 2)), interpolation=cv2.INTER_AREA) for v in sizes[-1]))
    return dict(sizes=sizes, base=base, long=long, wide=rgb.shape[1])


@functools.lru_cache(None)
def leaves(kind):
    """All leaves of a kind, evened out together to one light. No colour is lifted much more than the others, or pale veins would turn blue."""
    name, tone, clean, spots = LEAVES[kind]
    out = [cut(name, s, clean) for s in spots]
    total = sum(v["sizes"][0][0].reshape(-1, 4).sum(0) for v in out)
    own, tone = total[:3] / total[3], np.array(tone)
    lift = (tone @ EYE) / (own @ EYE)
    gain = np.r_[np.clip(tone / own, lift * .5, lift * 1.5), 1].astype(np.float32)
    for v in out:
        v["sizes"] = [(rgba * gain, n) for rgba, n in v["sizes"]]
    return out


def dyed(kind, paint, keep=None):
    """A kind of leaf in other colours. paint gets colour, how much a spot is vein (0 to 1), s from -1 to 1 across and t from 0 to 1 up."""
    import cv2
    out = []
    for v in leaves(kind)[:keep]:
        rgba, n = v["sizes"][0]
        a = rgba[..., 3:]
        rgb = rgba[..., :3] / np.maximum(a, 1e-3)
        lum = rgb @ np.array([.3, .6, .1], np.float32)
        far = max(4., rgb.shape[1] / 22)
        slow = cv2.GaussianBlur(lum * a[..., 0], (0, 0), far) / np.maximum(cv2.GaussianBlur(a[..., 0], (0, 0), far), 1e-3)
        vein = np.clip((lum / np.maximum(slow, 1e-3) - 1.06) * 5, 0, 1)
        y, x = np.mgrid[:rgb.shape[0], :rgb.shape[1]].astype(np.float32)
        half = max(v["base"][0], rgb.shape[1] - v["base"][0])
        new = paint(rgb, vein[..., None], ((x - v["base"][0]) / half)[..., None], ((v["base"][1] - y) / v["long"])[..., None])
        out.append(leaf(np.clip(new, 0, 1).astype(np.float32), a[..., 0], n / np.maximum(a, 1e-3), v["base"], v["long"]))
    return out


# laying down --------------------------------------------------------------------------------------------------

def paper(wide, high):
    """An empty page: colour with its clear layer, bumps, and how open to the sky each spot is."""
    return dict(rgba=np.zeros((high, wide, 4), np.float32), nrm=np.zeros((high, wide, 3), np.float32), deep=np.ones((high, wide), np.float32))


def over(page, x0, y0, rgba, nrm, dark=0., soft=2.):
    """Puts something on top, and its shadow on what is there already."""
    import cv2
    win = np.s_[y0:y0 + rgba.shape[0], x0:x0 + rgba.shape[1]]
    a = rgba[..., 3]
    if dark:
        shade = 1 - dark * np.roll(cv2.GaussianBlur(a, (0, 0), soft, borderType=cv2.BORDER_CONSTANT), (int(soft * .8), int(soft * .5)), (0, 1))
        page["rgba"][win][..., :3] *= shade[..., None]
        page["deep"][win] *= shade
    for what, new in (("rgba", rgba), ("nrm", nrm)):
        page[what][win] = page[what][win] * (1 - a[..., None]) + new
    page["deep"][win] = page["deep"][win] * (1 - a) + a


def _window(page, px, py, spare):
    high, wide = page["deep"].shape
    return [int(np.clip(v, 0, k)) for v, k in ((np.min(px) - spare, wide), (np.min(py) - spare, high), (np.max(px) + spare + 1, wide), (np.max(py) + spare + 1, high))]


def stamp(page, v, x, y, turn=0., long=100., wide=1., bend=0., arch=0., tilt=(0., 0.), fold=.3, tint=1., dark=.5, flip=False):
    """Lays a leaf with its stem end at x, y (pixels from the top left), pointing turn degrees to the right of up.

    wide narrows it as if rolled away, bend curves it sideways, arch squeezes it towards its tip, tilt leans its light, fold creases it.
    """
    import cv2
    size = long / v["long"]
    k = int(np.clip(np.floor(-np.log2(max(size, 1e-3)) + .3), 0, len(v["sizes"]) - 1))
    a = np.radians(turn)
    sin, cos = np.sin(a), np.cos(a)
    bx, by = v["base"]
    high, across = v["sizes"][0][1].shape[:2]
    gu, gv = np.meshgrid(np.array([-bx, across - bx]) * size * wide, np.linspace(by - high, by, 7) * size)
    gu = gu + bend * gv * np.abs(gv) / long
    x0, y0, x1, y1 = _window(page, x + gu * cos + gv * sin, y + gu * sin - gv * cos, 3 + long * .08 * bool(dark))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    dx, dy = np.meshgrid(np.arange(x0, x1, dtype=np.float32) - x, y - np.arange(y0, y1, dtype=np.float32))
    up, side = dx * sin + dy * cos, dx * cos - dy * sin
    side = (side - bend * up * np.abs(up) / long) / wide
    far = np.clip(up / long, 0, 1.2)
    up = up * (1 + arch * far) / (1 + arch)
    mx, my = (bx + (-side if flip else side) / size + .5) / 2 ** k - .5, (by - up / size + .5) / 2 ** k - .5
    rgba, n = (cv2.remap(w, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT) for w in v["sizes"][k])
    rgba[..., :3] *= np.asarray(tint, np.float32)
    clear = rgba[..., 3]
    nx = (-n[..., 0] if flip else n[..., 0]) - fold * clear * np.clip(side / (v["wide"] * size * .12), -1, 1)
    way = a + np.arctan(2 * bend * far)
    sin, cos = np.sin(way), np.cos(way)
    n = np.stack([nx * cos + n[..., 1] * sin + tilt[0] * clear, n[..., 1] * cos - nx * sin + tilt[1] * clear, n[..., 2]], -1)
    n = n / np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-4) * clear[..., None]
    over(page, x0, y0, rgba, n.astype(np.float32), dark, max(1.2, long * .035))


def stroke(page, pts, r0, r1, rgb, grain=.12, dark=.35, seed=0):
    """A twig, stalk or strand through points (x, y), r0 pixels to each side at its start and r1 at its end."""
    q = np.asarray(pts, np.float32)
    reach = max(r0, r1) + 2
    x0, y0, x1, y1 = _window(page, q[:, 0], q[:, 1], reach + 4)
    if x1 - x0 < 2 or y1 - y0 < 2:
        return
    near = np.full((y1 - y0, x1 - x0), 9., np.float32)          # distance from the middle line in half widths
    lie, thick = np.zeros((*near.shape, 2), np.float32), np.ones_like(near)
    ends = r0 + (r1 - r0) * np.linspace(0, 1, len(q))
    for p, e, ra, rb in zip(q - (x0, y0), q[1:] - (x0, y0), ends, ends[1:]):
        _piece(near, lie, thick, p, e, ra, rb, reach)
    a = np.clip((1 - near) * thick + .5, 0, 1)
    rim = np.clip(near, 0, 1)
    speck = np.random.default_rng(seed).normal(0, 1, (near.shape[0] // 3 + 1, near.shape[1] // 3 + 1)).repeat(3, 0).repeat(3, 1)[:near.shape[0], :near.shape[1]]
    tone = (1 + grain * speck) * (1 - .35 * rim ** 2)
    rgba = np.dstack([np.asarray(rgb, np.float32) * tone[..., None] * a[..., None], a]).astype(np.float32)
    nrm = np.dstack([lie[..., 0] * rim, -lie[..., 1] * rim, np.sqrt(1 - rim ** 2 * .9)]) * a[..., None]
    over(page, x0, y0, rgba, nrm.astype(np.float32), dark, max(1.2, r0 * .8))


def _piece(near, lie, thick, p, e, ra, rb, reach):
    """One straight piece of a stroke: keeps whichever piece is nearest to every pixel."""
    way = e - p
    long = max(float(np.hypot(*way)), 1e-3)
    (i0, i1), (j0, j1) = ((int(max(0, min(p[c], e[c]) - reach)), int(min(near.shape[1 - c], max(p[c], e[c]) + reach + 1))) for c in (0, 1))
    if i1 <= i0 or j1 <= j0:
        return
    x, y = np.meshgrid(np.arange(i0, i1, dtype=np.float32) - p[0], np.arange(j0, j1, dtype=np.float32) - p[1])
    t = np.clip((x * way[0] + y * way[1]) / long ** 2, 0, 1)
    dx, dy = x - t * way[0], y - t * way[1]
    r, far = ra + (rb - ra) * t, np.hypot(dx, dy)
    win = np.s_[j0:j1, i0:i1]
    better = far / r < near[win]
    near[win][better], thick[win][better] = (far / r)[better], r[better]
    lie[win][better] = (np.stack([dx, dy], -1) / np.maximum(far, 1e-3)[..., None])[better]


# putting together ---------------------------------------------------------------------------------------------

def curve(x, y, turn, long, bend=0., n=9):
    """Points along a stalk that starts at x, y, heads turn degrees right of up and bends as it goes; and the way it heads at each."""
    way = np.radians(turn) + 2 * bend * np.linspace(0, 1, n)
    step = long / (n - 1)
    run = lambda v: np.concatenate([[0], np.cumsum(v[:-1]) * step])
    return np.stack([x + run(np.sin(way)), y - run(np.cos(way))], -1), np.degrees(way)


def along(line, ways, t):
    """The spot and heading a share t of the way along a curve."""
    at = np.linspace(0, 1, len(line))
    return float(np.interp(t, at, line[:, 0])), float(np.interp(t, at, line[:, 1])), float(np.interp(t, at, ways))


def room(page, x, y, turn, spare, bend=0.):
    """How long a leaf can be that way, bent or not, before its tip comes within spare of the page's edge."""
    high, wide = page["deep"].shape
    sin, cos = np.sin(np.radians(turn)), np.cos(np.radians(turn))
    dx, dy = sin + bend * cos, bend * sin - cos
    reach = [((wide - spare if d > 0 else spare) - p) / d for p, d, wide in ((x, dx, wide), (y, dy, high)) if abs(d) > 1e-3]
    return max(4., min(reach))


def one_of(dice, kinds):
    """A leaf out of a kind; those at the end of the list come up less often."""
    return kinds[int(len(kinds) * dice.random() ** 1.5)]


def sprig(page, dice, kinds, x, y, turn, long, size, count=7, out=58., bend=None, stem=(.1, .1, .045), thick=2.4, gloom=1., young=(1.15, 1.1, .9), pairs=False, bare=.1, **look):
    """A shoot with leaves up both sides: the oldest and darkest at its foot, small bright ones at its tip."""
    line, ways = curve(x, y, turn, long, dice.normal(0, .16) if bend is None else bend)
    stroke(page, line, thick, thick * .45, np.array(stem) * gloom, seed=int(dice.integers(1e6)))
    sides = [(k, s) for k in range(count) for s in ((-1, 1) if pairs else ((-1, 1)[k % 2],))] + [(count, 0)]
    for k, s in sides:
        t = min(1., bare + (1 - bare) * k / count)
        px, py, heading = along(line, ways, t)
        fresh = t ** 2
        tone = gloom * (.74 + .26 * t) * dice.uniform(.84, 1.12) * (1 - fresh + fresh * np.array(young)) * (1 + dice.normal(0, .035, 3))
        laid = dict(wide=dice.uniform(.66, 1.), bend=dice.normal(0, .12), arch=dice.uniform(0, .4), tilt=dice.normal(0, .2, 2), fold=dice.uniform(.1, .45), flip=dice.random() < .5)
        stamp(page, one_of(dice, kinds), px, py, heading + s * out * (1 - .35 * t) + dice.normal(0, 9), size * (1 - .42 * fresh) * dice.uniform(.82, 1.1), tint=tone, **{**laid, **look})


def bough(page, dice, kinds, size, sprigs=9, count=6, sweep=78., stem=(.085, .06, .04), thick=4., tips=None, low=.02, full=.95, **how):
    """A forking twig that fills its page: the shoots behind first, in shade. tips(x, y, turn, gloom) may put a flower on each shoot's end."""
    high, across = page["deep"].shape
    line, ways = curve(across / 2, high - 2, dice.normal(0, 3), high * .74, dice.normal(0, .06))
    stroke(page, line, thick, thick * .5, stem, seed=5)
    order = np.argsort(dice.uniform(0, 1, sprigs))
    for j, k in enumerate(order):
        t = low + (1 - low) * (k + .3) / sprigs
        px, py, heading = along(line, ways, t)
        lean = (-1, 1)[k % 2] * sweep * (1 - .86 * t ** 1.3) + dice.normal(0, 6)
        reach = (room(page, px, py, heading + lean, size * .42) - size * .35) * dice.uniform(full - .15, full)
        gloom = .55 + .45 * (j + 1) / sprigs
        number = max(2, int(round(count * np.clip(reach / (high * .5), .35, 1.4))))
        sprig(page, dice, kinds, px, py, heading + lean, max(reach, size * .3), size, number, gloom=gloom, thick=thick * .6, **how)
        if tips:
            bend = np.radians(heading + lean)
            tips(px + np.sin(bend) * reach, py - np.cos(bend) * reach, heading + lean, gloom)


def spill(rgba):
    """Colour run out past the edges, so that no dark line shows round leaves seen from far off."""
    import cv2
    own = rgba[..., :3] / np.maximum(rgba[..., 3:], 1e-4)
    if min(rgba.shape[:2]) < 3:
        return own * (rgba[..., 3:].max() > 1e-4) + (rgba[..., 3:].max() <= 1e-4) * np.float32(.1)
    small = cv2.resize(rgba, (max(1, rgba.shape[1] // 2), max(1, rgba.shape[0] // 2)), interpolation=cv2.INTER_AREA)
    far = cv2.resize(spill(small), (rgba.shape[1], rgba.shape[0]), interpolation=cv2.INTER_LINEAR)
    mine = np.clip(rgba[..., 3:] * 1.5, 0, 1)
    return own * mine + far * (1 - mine)
