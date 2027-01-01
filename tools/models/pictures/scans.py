"""The tiling sets, each made from a scan."""
import numpy as np

from .tools import EYE, eye, light, natural, neutral, one, packed, save, soften, spread, turned, turned_bumps


def tinted(name, scan, size=2048, rough=None, metal=0., turn=0, bump=1., **how):
    """A set meant to be painted any colour."""
    _set(name, scan, size, rough, metal, turn, bump, neutral(one(scan, "Color", size), **how))


def plain(name, scan, size=2048, rough=None, metal=0., turn=0, bump=1., **how):
    """A set that keeps its own colour."""
    _set(name, scan, size, rough, metal, turn, bump, natural(one(scan, "Color", size), **how))


def _set(name, scan, size, rough, metal, turn, bump, colour):
    n = one(scan, "NormalGL", size)
    if bump != 1:
        n = n.copy()
        n[..., :2] = np.clip(.5 + (n[..., :2] - .5) * bump, 0, 1)
    save(name, turned(colour, turn), turned_bumps(n, turn), turned(packed(scan, size, rough, metal), turn))


def cutout(name, scan, size=1024, **how):
    clear = one(scan, "Opacity", size)
    clear = clear if clear.ndim == 2 else clear[..., 0]
    save(name, natural(one(scan, "Color", size), flat=0, **how), one(scan, "NormalGL", size), packed(scan, size), clear)


def chips(size=1024):
    """Bare wood where the paint has gone: the mask comes from the same board scanned painted, worn and stripped."""
    a, b, c = (one(f"PaintedWood009{k}", "Color", size) for k in "ABC")
    gone = np.clip(((b - a) * (c - a)).sum(-1) / np.maximum(((c - a) ** 2).sum(-1), 1e-3), 0, 1)
    save("chips", natural(c, .72, .55), one("PaintedWood009C", "NormalGL", size), packed("PaintedWood009C", size, (.75, .95)), spread(soften(gone, 1.6) + .35 * soften(gone, 9)))


def _laid(scan, what, size, across=1, up=1):
    """One map of a scan, repeated so many times across and up."""
    a = one(scan, what, size)
    return np.tile(a.reshape(size // up, up, size // across, across, -1).mean((1, 3)), (up, across, 1))


def spall(size=1024, name="spall_block", under=("Bricks066", 2, 1), coat="Concrete048", lift=(1.5, 1.25), seed=11, grey=.25):
    """Render fallen off a wall: compact bare places with ragged edges, the undercoat at their rims and what the wall is built of where it goes deeper. The edge
    lies where the alpha is cut, so the slope towards the middle is in the normals everywhere, and light catches the lower rim wherever it ends up."""
    dice = np.random.default_rng(seed)
    clouds = [soften(dice.standard_normal((size, size)).astype(np.float32), size / r) for r in (11, 34, 110, 340, 14)]
    big, mid, small, fine, other = (a / a.std() for a in clouds)
    gone = spread(big + .42 * mid + .2 * small + .1 * fine)
    colour, n = natural(one(coat, "Color", size), lift[0], grey, .6), one(coat, "NormalGL", size)
    if under:
        edge = (gone - .87 - .09 * other - .03 * mid) / .012
        deep = np.clip(edge, 0, 1)[..., None]
        colour = colour * (1 - deep) + natural(_laid(under[0], "Color", size, *under[1:]), lift[1], 0, .4, (1.06, 1., .92)) * deep
        colour, n = colour * (1 - .4 * np.exp(-(edge - .3) ** 2))[..., None], n * (1 - deep) + _laid(under[0], "NormalGL", size, *under[1:]) * deep
    down, across = (np.roll(soften(gone, 2.5), -3, k) - np.roll(soften(gone, 2.5), 3, k) for k in (0, 1))
    n = np.stack([np.clip(n[..., 0] + 2.2 * across, 0, 1), np.clip(n[..., 1] - 2.2 * down, 0, 1), n[..., 2]], -1)
    save(name, colour, n, packed(coat, size, (.85, 1)), gone)


def spall_brick(size=1024):
    """The same on an older house, which has brick under its render."""
    spall(size, "spall_brick", ("Bricks097", 1, 2), lift=(1.35, 1.05), seed=23)


def spall_raw(size=1024):
    """Skin come off a concrete wall or the paint off a yard: nothing below it but the grain of the concrete. Grey, or a pale tint would come out olive."""
    spall(size, "spall_raw", None, "Concrete047A", (1.55, 1.), 37, grey=.82)


def rustspots(size=1024):
    c = one("PaintedMetal011", "Color", size)
    gone = np.clip((c[..., 0] - c[..., 2]) * 3, 0, 1)
    save("rustspots", natural(c, 1.1, .1, 0), one("PaintedMetal011", "NormalGL", size), packed("PaintedMetal011", size, (.7, .95), 0.), spread(soften(gone, 1.4) + .4 * soften(gone, 12)))


def slabs(name, size):
    """Which slab each pixel of a paving scan belongs to. One cut by the picture's edge has the same number on both sides."""
    from scipy.ndimage import distance_transform_edt, label, maximum_filter
    h = one(name, "Displacement", size)
    h, q = h if h.ndim == 2 else h[..., 0], size // 4
    joint = maximum_filter(h < soften(h, size / 90) - .03, size // 128, mode="wrap")
    which = label(np.pad(~joint, q, mode="wrap"))[0]
    which[np.bincount(which.ravel())[which] < (size / 40) ** 2] = 0
    which = which[tuple(distance_transform_edt(which == 0, return_indices=True, return_distances=False))]
    same = np.arange(which.max() + 1)
    for a, b in ((which[:, :2 * q], which[:, size:]), (which[:2 * q], which[size:])):
        pairs, n = np.unique(np.stack([a.ravel(), b.ravel()], 1), axis=0, return_counts=True)
        for i, j in pairs[n > (size / 50) ** 2]:
            same[same == same[i]] = same[j]
    return same[which][q:q + size, q:q + size]


def paving(size=2048, seed=5):
    """Cut stone in courses. The scan is one even grey, so each slab gets a shade of its own, and the whole some old stains."""
    scan, dice = "PavingStones017", np.random.default_rng(seed)
    which = slabs(scan, size // 2).repeat(2, 0).repeat(2, 1)
    shade = dice.normal(1, .1, which.max() + 1).clip(.76, 1.22)
    warm = 1 + dice.normal(0, .022, which.max() + 1)[:, None] * (1, .1, -1.6)
    old = one("Concrete047A", "Color", size) @ EYE.astype(np.float32)
    stains = np.clip(1 + (soften(old, 2) / soften(old, size / 9) - 1) * .8, .6, 1.25)
    c = light(neutral(one(scan, "Color", size), .33, 1.25, .8)) * (shade[which] * stains)[..., None] * warm[which] * (1.07, 1., .83)
    save("paving", eye(c), one(scan, "NormalGL", size), packed(scan, size, (.62, .9)))


def palm_bark(size=1024, scan="palm_tree_bark"):
    """A palm's trunk, pale grey with the rings its leaves have left; u runs up the trunk. The scan has one deep gouge, which would show at every metre of every palm: the same
    rings from the other side of the trunk are laid over it. They run slightly downhill, so the patch is lifted to meet them."""
    along, up = np.arange(size) / size, np.arange(size)[:, None] / size
    patch = np.clip(6 - np.maximum(abs(along - .17) / .03, abs(up - .44) / .045), 0, 1)[..., None]

    def whole(a):
        return a * (1 - patch) + np.roll(a, (-size // 128, -size // 2), (0, 1)) * patch

    colour = neutral(whole(one(scan, "Color", size)), .62, 1., .6, .55)
    save("bark_palm", turned(colour, 3), turned_bumps(whole(one(scan, "NormalGL", size)), 3), turned(whole(packed(scan, size, (.75, .95))), 3))


SETS = {
    "bark_palm": palm_bark,
    "bark_tree": lambda: tinted("bark_tree", "japanese_zelkova_bark", size=1024, mean=.55, hue=.45, rough=(.75, .95), turn=3),
    "turf": lambda: tinted("turf", "Grass001", size=1024, mean=.62, contrast=.8, hue=.35, rough=(.92, 1.), bump=.7),
    "wood_paint": lambda: tinted("wood_paint", "PaintedWood008A", contrast=.9, rough=(.42, .72)),
    "wood_bare": lambda: plain("wood_bare", "PaintedWood009C", lift=.62, grey=.6, rough=(.75, .95)),
    "wood_dock": lambda: plain("wood_dock", "Wood062", lift=2.9, grey=.8, warm=(1.02, 1., .86), calm=.25, rough=(.78, .98), bump=1.3),
    "wood_dark": lambda: plain("wood_dark", "Wood062", lift=1.15, grey=.15, rough=(.55, .85), size=1024),
    "plywood": lambda: plain("plywood", "plywood", size=1024),
    "ply_fresh": lambda: plain("ply_fresh", "plywood", size=1024, lift=3.1, grey=.3, warm=(1.03, 1., .9), calm=.25),
    "stucco": lambda: tinted("stucco", "Plaster002", contrast=1.3, rough=(.8, .96), bump=1.5),
    "plaster": lambda: tinted("plaster", "PaintedPlaster017", size=1024, rough=(.65, .85)),
    "block_paint": lambda: tinted("block_paint", "PaintedBricks004", contrast=1., rough=(.6, .85)),
    "block_bare": lambda: plain("block_bare", "Bricks066", lift=1.25),
    "brick": lambda: plain("brick", "Bricks082B"),
    "brick_old": lambda: plain("brick_old", "Bricks097", lift=1.1),
    "brick_red": lambda: plain("brick_red", "Bricks101", lift=1.05),
    "brick_tan": lambda: plain("brick_tan", "Bricks105", lift=1.15, grey=.3, warm=(1.02, .985, 1.)),
    "brick_paint": lambda: tinted("brick_paint", "painted_brick", contrast=.75, rough=(.6, .9)),
    "concrete": lambda: tinted("concrete", "Concrete034", contrast=1.2, rough=(.7, .92)),
    "concrete_old": lambda: plain("concrete_old", "Concrete047A", lift=1.7, grey=.45),
    "concrete_form": lambda: plain("concrete_form", "concrete_wall_008", lift=1.5, grey=.4),
    "coral_wall": lambda: plain("coral_wall", "coral_fort_wall_02", lift=1.3),
    "ashlar": lambda: plain("ashlar", "white_sandstone_blocks_02", lift=1.05, grey=.15),
    "rubble": lambda: plain("rubble", "coral_stone_wall", lift=1.4, grey=.1),
    "stone": lambda: tinted("stone", "Concrete047A", contrast=1.1, rough=(.7, .92), hue=.25),
    "marble": lambda: tinted("marble", "Marble012", size=1024, rough=(.3, .5), hue=.5, flat=.3),
    "metal_paint": lambda: tinted("metal_paint", "Metal039", size=1024, contrast=.35, rough=(.45, .7), bump=.6),
    "foil": lambda: tinted("foil", "Foil001", size=1024, mean=.75, rough=(.18, .4), metal=.45),
    "zinc": lambda: plain("zinc", "Metal037", size=1024, lift=3.2, rough=(.35, .6), metal=.4),          # all metal it goes black wherever it doesn't mirror the sky
    "rust": lambda: plain("rust", "Rust003", size=1024, lift=1.4, grey=.38, rough=(.75, .95)),
    "shingle": lambda: plain("shingle", "RoofingTiles003", lift=5., grey=.7),
    "thatch": lambda: plain("thatch", "ThatchedRoof001A", lift=1.6, bump=1.4),
    "tar": lambda: plain("tar", "Asphalt026C", size=1024, lift=1.4),
    "floor_terracotta": lambda: plain("floor_terracotta", "terracotta_floor_tiles", lift=4.3, grey=.24, warm=(1, .99, .76)),
    "floor_checker": lambda: plain("floor_checker", "Tiles012", size=1024, flat=0),
    "azulejo": lambda: plain("azulejo", "Tiles102", size=1024, flat=0),
    "azulejo_band": lambda: plain("azulejo_band", "Tiles103", size=1024, flat=0),
    "brick_floor": lambda: plain("brick_floor", "PavingStones118"),
    "tiles": lambda: tinted("tiles", "Tiles133A", size=1024, rough=(.15, .8)),
    "pooltiles": lambda: plain("pooltiles", "Tiles132B", size=1024, flat=.2),
    "gravel": lambda: plain("gravel", "coral_gravel", lift=1.2),
    "grit": lambda: tinted("grit", "gravel_floor_02", size=1024, rough=(.8, 1.)),
    "sand": lambda: plain("sand", "Ground093C"),
    "soil": lambda: plain("soil", "Ground048", size=1024, lift=1.5),
    "lawn": lambda: plain("lawn", "Grass004", lift=1.5, grey=.12, rough=(.96, 1.), warm=(.9, 1., .85)),
    "canvas": lambda: tinted("canvas", "Fabric081C", size=1024),
    "stripes": lambda: plain("stripes", "Fabric076", size=1024, flat=0),
    "rope": lambda: plain("rope", "Rope001", size=1024, flat=0, grey=.2),
    "rubber": lambda: plain("rubber", "Rubber004", size=1024, lift=1.5),
    "plastic": lambda: tinted("plastic", "Plastic013B", size=1024, rough=(.3, .6)),
    "wicker": lambda: plain("wicker", "Wicker008A", size=1024, flat=0),
    "tread": lambda: tinted("tread", "DiamondPlate008A", size=1024, contrast=.6, rough=(.4, .7)),
    "chainlink": lambda: cutout("chainlink", "Fence003", lift=1.5),
    "gabion": lambda: cutout("gabion", "Fence007A", lift=1.2),
    "net": lambda: cutout("net", "Net002A", lift=1.2),
    "chips": chips, "spall_block": spall, "spall_brick": spall_brick, "spall_raw": spall_raw, "rustspots": rustspots, "paving": paving,
}
