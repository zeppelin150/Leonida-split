"""Pictures for roofs: barrel tiles, asphalt shingles, and a sheet of odds and ends.

roof_tile    an old Spanish roof, its tiles built one by one in Blender and looked at from straight above. It is 2.4 m square,
             eight covers across and six courses up. It lies on the wave in parts/roofs.py, so its bumps hold only what that
             wave leaves out. The weather on each tile comes from a scanned roof, clay_roof_tiles_02 (Poly Haven, CC0).
roof_shingle asphalt shingles, 2 m square; roof_shingle_pale the same nearly white, for roofs that keep the sun off.
roof_bits    straw fringe, a dead palm leaf, gulls' mess, a solar panel, cooling fins and a fan guard, all see-through round the
             edges. BITS says where each lies on the sheet.
"""
import json

import numpy as np

from parts.clay import COURSE, PITCH, barrel_way

from .tools import RAW, curl, eye, fetch, light, save

ALONE = True
ACROSS, UP, SIDE, FINE = 8, 6, 2.4, 4096
TARGET = np.array([.42, .19, .10])
COVER, PAN = 0, 1

# Where single tiles lie in the scan at 2048: middle, top, foot.
SKINS = np.array([
    (133, 13, 193), (122, 197, 375), (222, 43, 176), (212, 180, 331), (213, 335, 482), (300, 315, 496), (391, 170, 287), (391, 428, 641), (473, 251, 419),
    (482, 423, 569), (560, 338, 476), (561, 480, 616), (564, 620, 783), (565, 787, 888), (645, 18, 157), (642, 161, 339), (641, 343, 508), (644, 512, 668),
    (733, 65, 248), (727, 365, 478), (728, 482, 653), (814, 318, 444), (821, 645, 813), (826, 817, 936), (905, 216, 422), (905, 426, 530), (1106, 1099, 1283),
    (1101, 1439, 1593), (1275, 1131, 1313), (1280, 1611, 1768), (1364, 1226, 1411), (1370, 1415, 1558), (1460, 1227, 1361), (1549, 986, 1134),
    (1553, 1138, 1302), (1560, 1603, 1763), (1629, 1080, 1218), (1649, 1365, 1532), (1654, 1693, 1818), (1720, 1058, 1244), (1726, 1365, 1519),
    (1815, 1297, 1485), (1818, 1489, 1690), (1912, 1364, 1528), (1907, 1840, 1979), (2007, 1073, 1261), (2007, 1425, 1554), (2001, 1558, 1694)])

# How each kiln load leans: pink-buff, buff, orange, red, brown, burnt, black; and how many there are of each.
CLAYS = np.array([(1.22, 1.3, 1.65), (1.2, 1.5, 1.75), (1.15, 1.05, .95), (.98, .8, .75), (.62, .55, .55), (.42, .38, .42), (.24, .27, .33)])
SHARES = (.24, .17, .25, .14, .11, .06, .03)


# The sheet roof_bits in pixels, 2048 by 1024: left, bottom, right, top of each thing. The fringe is 1.6 m long and goes on sideways.
BITS = dict(fringe=(0, 624, 2048, 1024), solar=(0, 8, 1000, 614), fins=(1010, 314, 1310, 614), guard=(1010, 4, 1310, 304), frond=(1806, 8, 2046, 614),
            **{f"mess{k}": (1322 + k % 2 * 240, 8 + k // 2 * 202, 1558 + k % 2 * 240, 206 + k // 2 * 202) for k in range(6)})


def bit(name):
    """Where one thing lies on the sheet roof_bits: left, bottom, right, top, from 0 to 1."""
    return np.array(BITS[name]) / (2048, 1024, 2048, 1024)


# tiles --------------------------------------------------------------------------------------------------------

def _waves(dice, s, d, size):
    """A slow unevenness, as hands leave it."""
    out = np.zeros(np.broadcast(s, d).shape)
    for _ in range(5):
        a, b, c = dice.uniform(-2.6, 2.6), dice.uniform(-16, 16), dice.uniform(0, 7)
        out += np.cos(a * s + b * d + c)
    return out * size / 2.2


def _foot(dice, s, broken):
    """The low edge: cut by hand, and bitten where it was knocked."""
    line = .0016 * np.cos(s * dice.uniform(2, 5) + dice.uniform(0, 6)) + .0012 * np.cos(s * 9 + dice.uniform(0, 6))
    for _ in range(int(dice.integers(1, 4)) if broken else 0):
        at, wide, deep = dice.uniform(-1, 1), dice.uniform(.07, .4), dice.uniform(.006, .034)
        ragged = 1 + .16 * np.cos(s * 31 + at * 9) + .1 * np.cos(s * 67 + at * 5)
        line = np.maximum(line, deep * ragged * np.clip(1 - ((s - at) / wide) ** 2, 0, 1) ** .7)
    return line


def _shell(dice, kind, broken):
    """One tile about its own low end: corners and, for each, (height, kind, fresh) and (across, along, how near the edge)."""
    long = dice.normal(.475, .006)
    lip = [(0, .015), (0, .0026), (.0007, .0009), (.0026, 0), (.006, 0)]
    rows = lip + [(d, 0) for d in np.linspace(.012, long - .012, 42)] + [(long - d, e) for d, e in lip[::-1]]
    d, inset = (np.array(v)[:, None] for v in zip(*rows))
    a = np.linspace(-.06, np.pi + .06, 44)[None] if kind == COVER else np.linspace(.26, np.pi - .26, 44)[None]
    s, t = np.cos(a), d / long
    warp = _waves(dice, s, d, .0016)
    if kind == COVER:
        wide, high = .097 - .016 * t + warp - inset, .079 - .011 * t + warp - inset
        z = .046 - .017 * t + high * np.sin(a)
    else:
        wide, high = .081 + .012 * t - warp + inset, .050 + .006 * t - warp + inset
        z = .080 - .010 * t - high * np.sin(a)
    cut = _foot(dice, s, broken)
    y = d + cut * np.clip(1 - t * 2.5, 0, 1)
    fresh = np.clip(cut / .006, 0, 1) * np.clip(1 - d / .009, 0, 1)
    p = np.stack(np.broadcast_arrays(wide * s, y, z), -1)
    marks = np.stack(np.broadcast_arrays(z, float(kind), fresh, s, d, np.clip(1 - d / .004, 0, 1)), -1)
    return p, marks


def _lay(dice):
    """Every tile in its place, those at the borders twice so that the picture tiles. Returns corners, marks and tile numbers."""
    out = []
    slipped = set(dice.choice(ACROSS * UP, 4, replace=False))
    for kind in (PAN, COVER):
        for n in range(ACROSS * UP):
            p, marks = _shell(dice, kind, dice.random() < (.42, .2)[kind])
            loose = n in slipped and kind == COVER
            turn = np.radians(dice.choice((-1, 1)) * dice.uniform(3, 6.5) if loose else dice.normal(0, 1.))
            x = (n % ACROSS + .5 * kind) * PITCH + dice.normal(0, .0035)
            y = n // ACROSS * COURSE + dice.normal(0, .009) - (dice.uniform(.035, .085) if loose else 0) + .13 * kind
            far = p[..., 1] - .24
            p = p + np.stack([-far * np.sin(turn), np.zeros_like(far), np.zeros_like(far)], -1) + (x, y, dice.normal(0, .0015) + .004 * loose)
            marks[..., 0] = p[..., 2]
            out += [(p + (i * SIDE, j * SIDE, 0), marks, n + kind * ACROSS * UP) for i in (-1, 0, 1) for j in (-1, 0, 1) if _near(p + (i * SIDE, j * SIDE, 0))]
    return out


def _near(p):
    low, high = p.reshape(-1, 3).min(0), p.reshape(-1, 3).max(0)
    return low[0] < SIDE and low[1] < SIDE and high[0] > 0 and high[1] > 0


# looking from above -------------------------------------------------------------------------------------------

def _mesh(shells):
    import bpy
    rows, cols = shells[0][0].shape[:2]
    i, j = np.meshgrid(np.arange(rows - 1), np.arange(cols - 1), indexing="ij")
    a = (i * cols + j).ravel()
    one = np.stack([a, a + 1, a + cols + 1, a + cols], -1)
    faces = np.concatenate([one + k * rows * cols for k in range(len(shells))])
    p = np.concatenate([s[0].reshape(-1, 3) for s in shells]).astype(np.float32)
    mesh = bpy.data.meshes.new("tiles")
    mesh.vertices.add(len(p)), mesh.loops.add(faces.size), mesh.polygons.add(len(faces))
    mesh.vertices.foreach_set("co", p.ravel())
    mesh.loops.foreach_set("vertex_index", faces.ravel().astype(np.int32))
    mesh.polygons.foreach_set("loop_start", np.arange(0, faces.size, 4, dtype=np.int32))
    mesh.update(calc_edges=True)
    marks = np.concatenate([np.concatenate([s[1].reshape(-1, 6), np.full((rows * cols, 1), float(s[2])), np.ones((rows * cols, 1))], 1) for s in shells])
    for name, pick in (("one", (0, 1, 6, 7)), ("two", (3, 4, 2, 7)), ("three", (5, 5, 5, 7))):
        mesh.color_attributes.new(name, "FLOAT_COLOR", "POINT").data.foreach_set("color", marks[:, pick].astype(np.float32).ravel())
    return mesh


def _photograph(shells, names=("one", "two")):
    """What lies on top at every point: a picture of numbers for each set of marks, its first row at the foot."""
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene, mesh = bpy.context.scene, _mesh(shells)
    mat = bpy.data.materials.new("marks")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()
    what, shine, out = (tree.nodes.new(k) for k in ("ShaderNodeVertexColor", "ShaderNodeEmission", "ShaderNodeOutputMaterial"))
    tree.links.new(what.outputs[0], shine.inputs[0]), tree.links.new(shine.outputs[0], out.inputs[0])
    mesh.materials.append(mat)
    cam = bpy.data.cameras.new("above")
    cam.type, cam.ortho_scale, cam.clip_end = "ORTHO", SIDE, 10
    eye_ = bpy.data.objects.new("above", cam)
    eye_.location = (SIDE / 2, SIDE / 2, 2)
    for ob in (bpy.data.objects.new("tiles", mesh), eye_):
        scene.collection.objects.link(ob)
    scene.camera, scene.render.engine = eye_, "CYCLES"
    c = scene.cycles
    c.samples, c.use_denoising, c.pixel_filter_type, c.filter_width, c.max_bounces = 1, False, "BOX", .01, 0
    r = scene.render
    r.resolution_x = r.resolution_y = FINE
    r.resolution_percentage, r.image_settings.file_format, r.image_settings.color_depth = 100, "OPEN_EXR", "32"
    return [_shot(scene, what, name) for name in names]


def _shot(scene, what, name):
    import bpy
    what.layer_name = name
    path = RAW / "roof_tile" / f"{name}.exr"
    path.parent.mkdir(parents=True, exist_ok=True)
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(str(path))
    img.colorspace_settings.name = "Non-Color"
    flat = np.empty(FINE * FINE * 4, np.float32)
    img.pixels.foreach_get(flat)
    return flat.reshape(FINE, FINE, 4)[..., :3].copy()


# pictures of numbers: row 0 is the foot of the roof ------------------------------------------------------------

def noise(seed, big, small, fall=1., stretch=1.):
    """Lumps between two sizes in metres, big ones stronger, averaging 0 and about 1 either way. They tile. stretch draws them out up the slope."""
    from scipy.fft import irfft2, rfft2
    a = rfft2(np.random.default_rng(seed).standard_normal((FINE, FINE), np.float32), workers=4)
    ky, kx = np.fft.fftfreq(FINE, 1 / FINE)[:, None], np.fft.rfftfreq(FINE, 1 / FINE)[None]
    k = np.hypot(kx, ky * stretch).astype(np.float32) / SIDE
    a *= np.where((k > 1 / big) & (k < 1 / small), np.maximum(k, 1e-3) ** -fall, 0)
    out = irfft2(a, s=(FINE, FINE), workers=4).astype(np.float32)
    return out / out.std()


def ramp(a, low, high):
    a = np.clip((a - low) / (high - low), 0, 1)
    return a * a * (3 - 2 * a)


def half(a):
    """Every four points become one."""
    return (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4


def slopes(h):
    """Which way a landscape of heights faces."""
    step = SIDE / len(h) * 2
    n = np.stack([(np.roll(h, 1, 1) - np.roll(h, -1, 1)) / step, (np.roll(h, 1, 0) - np.roll(h, -1, 0)) / step, np.ones_like(h)], -1)
    return n / np.linalg.norm(n, axis=-1, keepdims=True)


def hollows(h, far=(.004, .009, .018, .035, .06, .1)):
    """How much sky each point sees, 0 to 1."""
    size, out = SIDE / len(h), np.zeros_like(h)
    for a in np.arange(12) * np.pi / 6:
        rise = np.zeros_like(h)
        for d in far:
            by = round(np.sin(a) * d / size), round(np.cos(a) * d / size)
            rise = np.maximum(rise, (np.roll(h, by, (0, 1)) - h) / d)
        out += 1 - rise / np.sqrt(1 + rise * rise)
    return out / 12


# dressing -----------------------------------------------------------------------------------------------------

def _scan():
    """The scanned roof's colours at 4096, as light."""
    from PIL import Image
    folder = fetch("clay_roof_tiles_02")
    path = folder / "clay_roof_tiles_02_color_4k.jpg"
    if not path.exists():
        curl(json.loads((folder / "files.json").read_text())["Diffuse"]["4k"]["jpg"]["url"], path)
    return light(np.asarray(Image.open(path).convert("RGB"), np.float32) / 255)


def _dress(dice, tile, s, d, kind):
    """Each tile takes the weather of one in the scan."""
    from scipy.ndimage import map_coordinates
    scan, count = _scan(), 2 * ACROSS * UP
    pick = np.concatenate([dice.permutation(len(SKINS)) for _ in range(3)])[:count]
    flip = dice.choice((-1., 1.), count)
    mid, top, foot = SKINS[pick].T * 2.
    along = np.clip(d / .43, 0, 1)
    along = np.where(kind == PAN, 1 - along, along)
    y = (foot - 5)[tile] - along * (foot - top - 16)[tile]
    x = mid[tile] + s * flip[tile] * 68
    return np.stack([map_coordinates(scan[..., k], (y, x), order=1, mode="nearest") for k in range(3)], -1).astype(np.float32)


def _mortar(h, kind, tile, dice):
    """Lumps squeezed out under the low ends, in the corner below a step. Returns how far they stand out."""
    over = h.copy()
    for k in range(3, 27, 4):
        over = np.maximum(over, np.roll(h, -k, 0))
    step = np.clip(over - h, 0, .016)
    bold = dice.choice((-1.6, -.9, .1, .7), 2 * ACROSS * UP, p=(.35, .2, .25, .2))[tile] + noise(11, .12, .012, .8)
    return np.where(step > .006, step * ramp(bold, -.1, .5) * (.75 + .12 * noise(12, .02, .003, .5)), 0) * (kind == COVER)


def _lichen(dice, count=5200):
    """Round crusts of all sizes, in crowds: how thick at each point, and which colour."""
    crowd, edge = noise(21, .8, .1, 1.), noise(22, .012, .0015, .6)
    thick, hue = np.zeros((FINE, FINE), np.float32), np.zeros((FINE, FINE), np.float32)
    for y, x, luck, size, colour in zip(*dice.integers(0, FINE, (2, count)), *dice.random((3, count))):
        if crowd[y, x] < .2 + 2.2 * luck:
            continue
        r = int(size ** 2.6 * .019 * FINE / SIDE) + 4
        at = np.arange(-r, r + 1)
        here = np.ix_((y + at) % FINE, (x + at) % FINE)
        gap = np.hypot(at[:, None], at[None]) / r
        lump = np.clip((1 - gap) * 2.6 + .42 * edge[here] - .25, 0, 1) * (.5 + .5 * ramp(gap, .1, .7))
        more = lump > thick[here]
        thick[here], hue[here] = np.where(more, lump, thick[here]), np.where(more, colour, hue[here])
    return thick, hue


def roof_tile():
    """Colour, bumps and hollows of the whole square."""
    dice = np.random.default_rng(7)
    one, two = _photograph(_lay(dice))
    h, kind, tile = one[..., 0], np.round(one[..., 1]).astype(int), np.round(one[..., 2]).astype(int)
    s, d, fresh = (two[..., k] for k in range(3))
    c = _dress(dice, tile, s, d, kind)
    grain = c @ np.array([.2126, .7152, .0722], np.float32)
    c = (c * .66 + grain[..., None] * .34) * (1.45, 1.6, 1.32)                                      # less orange than the scan
    clay = CLAYS[dice.choice(len(CLAYS), 2 * ACROSS * UP, p=SHARES)] * dice.normal(1, .08, (2 * ACROSS * UP, 1))
    c *= np.where((kind == PAN)[..., None], (clay[tile] + 1) / 2, clay[tile])
    c = _weather(dice, c, h, kind, tile, fresh, d)
    lump = _mortar(h, kind, tile, dice)
    c = np.where((lump > .0008)[..., None], np.array([.60, .45, .31]) * (.8 + .1 * noise(13, .03, .002, .4))[..., None], c)
    crust, hue = _lichen(dice)
    crust *= (kind == COVER) & (lump < .0008)
    tone = np.array([(.50, .50, .40), (.62, .60, .52), (.10, .095, .08), (.52, .34, .10)])[np.digitize(hue, (.34, .62, .9))]
    c = c * (1 - .72 * crust[..., None]) + tone * .72 * crust[..., None]
    rough = grain / np.maximum(_slow(grain), 1e-3) - 1
    h = h + lump + .0009 * crust + .0006 * np.clip(rough, -1, 1) + .00012 * noise(14, .004, .0012, 0)
    _finish(c, h)


def _slow(a):
    from scipy.ndimage import uniform_filter
    return uniform_filter(a, 25, mode="wrap")


def _weather(dice, c, h, kind, tile, fresh, d):
    """Bloom on the clay, silt and black in the pans, clean clay where a corner broke off."""
    wide, fine = noise(1, .5, .03, 1.), noise(2, .05, .002, .7)
    bloom = ramp(wide * .7 + fine * .35 + dice.normal(-.9, .9, 2 * ACROSS * UP)[tile], .1, 2.2) * .5
    c = c * (1 - bloom[..., None]) + np.array([.66, .50, .38]) * bloom[..., None]
    c = np.where(fresh[..., None] > .5, np.array([.62, .27, .13]) * (1 + .16 * fine)[..., None], c)
    silt = ramp(.026 + .006 * noise(3, .3, .008, .9, 3.) - h, 0, .014) * (kind == PAN)
    dirt = np.array([.34, .235, .15]) * (1 + .2 * fine)[..., None]
    c = c * (1 - .7 * silt[..., None]) + dirt * .7 * silt[..., None]
    black = ramp(noise(4, .2, .004, .9, 2.5) + 1.1 * ramp(d, .2, .02) - .7 * (kind == PAN), .9, 2.6) * .6
    return c * (1 - black[..., None]) + np.array([.055, .048, .042]) * black[..., None]


def _finish(c, h):
    """Shade in the gaps, bumps measured from the wave, and the mean colour we were asked for."""
    x = (np.arange(FINE) + .5) * SIDE / FINE
    out, up = barrel_way(x)
    n = slopes(h.astype(np.float64)).astype(np.float32)
    n = np.stack([n[..., 0] * up - n[..., 2] * out, n[..., 1], n[..., 0] * out + n[..., 2] * up], -1)
    n = half(n)
    n[..., 2] = np.maximum(n[..., 2], .2)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    open_ = hollows(half(h).astype(np.float32))
    open_ = open_ / np.quantile(open_, .9)
    c = half(np.clip(c, 0, 1)) * (.16 + .84 * np.clip(open_ * 1.15, 0, 1))[..., None] ** 1.15
    for _ in range(4):
        c = np.clip(c * TARGET / c.reshape(-1, 3).mean(0), .004, .93)
    dull = .93 - .14 * ramp(c[..., 0], .25, .75)
    save("roof_tile", eye(c)[::-1], (n * .5 + .5)[::-1], np.stack([np.clip(open_, 0, 1), dull, np.zeros_like(dull)], -1)[::-1])


# asphalt shingles ---------------------------------------------------------------------------------------------

def _tabs(dice, high=256, wide=FINE):
    """One course from its foot up: how far its doubled tabs stand out, which tab each point is on, and how near a tab's edge it is."""
    out, which, rim = np.zeros((high, wide), np.float32), np.zeros((high, wide), int), np.zeros((high, wide), np.float32)
    x, up, slant = np.arange(wide), np.arange(high)[:, None], dice.normal(0, .07, (99, 2))
    at, k = int(dice.integers(0, wide)), 1
    end = at + wide - 160
    while at < end:
        long = min(int(dice.choice((230, 300, 380, 470, 600)) * dice.uniform(.9, 1.1)), end - at + 120)
        near = np.minimum((x - at - slant[k, 0] * up) % wide, (at + long + slant[k, 1] * up - x) % wide)
        on = ((x - at - slant[k, 0] * up) % wide) < long + (slant[k, 1] - slant[k, 0]) * up
        out, which, rim = np.where(on, 1, out), np.where(on, k, which), np.where(on, 0, np.maximum(rim, np.clip(1 - np.abs(near) / 30, 0, 1)))
        at, k = at + long + int(dice.integers(70, 260)), k + 1
    return out, which, rim


def roof_shingle(name="roof_shingle", mean=.19, lively=1.):
    """Laminated shingles 2 m by 2 m, sixteen courses, the foot of a course at every 128th row: grit, blended tones and black streaks. mean is how
    light they are on the whole, and lively how far single tabs and streaks may stray from that."""
    dice = np.random.default_rng(21)
    out, which, rim = (np.concatenate(a) for a in zip(*[_tabs(dice) for _ in range(16)]))
    row = np.repeat(np.arange(16), 256)[:, None]
    up = (np.arange(FINE) % 256 / 256).astype(np.float32)[:, None]
    warm = np.array([(1, 1, 1), (1.07, 1., .91), (.95, 1., 1.05), (1.03, .98, .94)])
    pick = (row * 37 + which * 11) % 97
    tone = dice.normal(1, .13, 97)[pick] * np.where(out > 0, 1, .76) * (1 - .62 * rim) * (1 - .45 * ramp(up, .8, 1.) - .3 * ramp(up, .05, .0))
    grit, patch = noise(31, .0035, .0013, 0), noise(32, .25, .004, .8)
    c = (tone * (1 + .24 * np.clip(grit, -1.6, 2.4)))[..., None] * warm[dice.integers(0, 4, 97)[pick]] * .2
    worn = ramp(patch + .9 * ramp(up, .2, .0) + .25 * grit, 1.35, 2.3) * .6
    c = c * (1 - worn[..., None]) + np.array([.085, .08, .075]) * worn[..., None]
    c *= (1 - .36 * ramp(noise(33, .35, .03, .7, 7.), .9, 2.8) - .2 * ramp(noise(35, 1.2, .2, .6, 3.), -.6, 1.8))[..., None]
    h = .0042 * out + .0011 * np.clip(grit, -1, 2) * (1 - worn) + .0012 * noise(34, .3, .05, 1.)
    c, h = half(np.clip(c, 0, 1)), half(h.astype(np.float32))
    open_ = np.clip(hollows(h) * 1.06, 0, 1)
    c = np.clip((c / c.mean()) ** lively * mean * (.5 + .5 * open_)[..., None], .004, .9)
    save(name, eye(c)[::-1], (slopes(h) * .5 + .5)[::-1], np.stack([open_, np.full_like(h, .93), np.zeros_like(h)], -1)[::-1])


# odds and ends for roofs: see BITS --------------------------------------------------------

def _blade(pic, x, y, long, wide, sway, tone):
    """One dry leaf hanging from x, y, in pixels, laid over what is there. pic holds colour, sideways bump, cover."""
    rows = np.arange(max(int(y), 0), min(int(y + long), pic.shape[0]))
    t = (rows - y) / long
    mid = x + sway[0] * t + sway[1] * t ** 2 + wide * .3 * np.sin(t * 8 + x)
    cols = np.floor(mid)[:, None] + np.arange(-int(wide / 2) - 2, int(wide / 2) + 3)
    s = (cols - mid[:, None]) / (wide / 2 * np.clip(np.minimum(t * 9 + .55, (1 - t) * 2.4), .1, 1))[:, None]
    r, c = np.nonzero(np.abs(s) < 1)
    side = s[r, c][:, None]
    light_ = (1 - .45 * side ** 2) * (.82 + .18 * np.cos(side * 7 + t[r][:, None] * 5)) * (1 - .25 * t[r][:, None])
    pic[rows[r], cols[r, c].astype(int) % pic.shape[1]] = np.concatenate([np.asarray(tone) * light_, side * .75, np.ones_like(side)], 1)


def _straw(dice):
    """The colour of one dead palm leaf: hay, grey, brown, now and then still gold."""
    tones = np.array([(.40, .30, .175), (.33, .27, .19), (.24, .185, .12), (.47, .34, .17), (.155, .12, .085)])
    return tones[dice.choice(5, p=(.34, .3, .18, .1, .08))] * dice.normal(1, .12)


def _fringe(dice, wide=4096, high=800, count=1500):
    """The ragged edge of a thatch, which goes on sideways without end."""
    pic = np.zeros((high, wide, 5), np.float32)
    tufts = np.interp(np.arange(wide), np.linspace(0, wide, 33), np.r_[(t := dice.uniform(.45, 1, 32)), t[0]])
    for k in range(count):
        x, near = dice.uniform(0, wide), k / count
        long = high * np.clip(tufts[int(x)] * dice.normal(.82 - .16 * near, .16), .25, .99)
        _blade(pic, x, -20, long, dice.uniform(11, 30), (dice.normal(0, 46), dice.normal(0, 60)), _straw(dice) * (.42 + .58 * near))
    return pic


def _frond(dice, wide=480, high=1212):
    """One dead palm leaf hanging by its stalk."""
    pic = np.zeros((high, wide, 5), np.float32)
    for k in range(64):
        t, side = k / 64, -1 if k % 2 else 1
        out = (.16 + .84 * np.sin(np.pi * min(1, t * 1.25 + .1)) ** .8) * wide * .4
        _blade(pic, wide / 2, high * (.03 + .66 * t), high * dice.uniform(.2, .32), dice.uniform(12, 20), (side * out * 1.5, -side * out * .65), _straw(dice) * (.5 + .5 * (1 - t)))
    _blade(pic, wide / 2, -30, high * .86, 17, (6, -10), (.36, .27, .16))
    return pic


def _mess(dice, wide=472, high=396):
    """What a gull leaves: a chalky splash, thick here and thin there, a dark heart, a run, and drops flung out from it."""
    y, x = np.mgrid[:high, :wide].astype(np.float32)
    from scipy.ndimage import gaussian_filter          # only here: parts/roofs_more.py loads this file too, and Blender has no scipy
    rough = lambda size: (q := gaussian_filter(dice.normal(size=(high, wide)), size)) / q.std()
    x, y = x + 9 * rough(18) + 2.4 * rough(4), y + 9 * rough(18) + 2.4 * rough(4)
    mid, body = np.array([wide * .5, high * dice.uniform(.3, .5)]), np.zeros((high, wide), np.float32)

    def drop(at, r, long, way):
        u, v = (x - at[0]) * np.cos(way) + (y - at[1]) * np.sin(way), (y - at[1]) * np.cos(way) - (x - at[0]) * np.sin(way)
        return np.clip(1 - (u / r / long) ** 2 - (v / r) ** 2, 0, 1)

    for _ in range(int(dice.integers(3, 7))):
        body += .6 * drop(mid + dice.normal(0, 22, 2), dice.uniform(12, 36), dice.uniform(1, 1.9), dice.uniform(0, 3))
    for t in np.linspace(0, 1, 14) * dice.choice((0, .5, 1)):
        body += .5 * drop(mid + (26 * t * np.cos(mid[1]), 190 * t), 15 * (1 - .74 * t), 1.5, 1.57)
    for _ in range(int(dice.integers(20, 54))):
        way, far = dice.uniform(0, 7), 30 + dice.exponential(46)
        body += drop(mid + far * np.array([np.cos(way), np.sin(way)]), min(1.7 + dice.exponential(3), 11), dice.uniform(1, 2.8), way)
    heart = ramp(drop(mid + dice.normal(0, 9, 2), 24, 1.7, dice.uniform(0, 3)) + .2 * rough(5), .5, .95) * dice.uniform(.2, .9)
    c = np.array([.62, .60, .54]) * (.5 + .5 * ramp(body + .22 * rough(6), .12, .8))[..., None]
    return np.dstack([c + (np.array([.11, .105, .065]) - c) * heart[..., None], np.zeros_like(body), np.clip((body - .1) * 6, 0, 1)])


def _solar(high=1212, wide=2000):
    """Sixty cells behind glass in an aluminium frame, lying on its side."""
    y, x = np.mgrid[:high, :wide].astype(np.float32)
    px, py = (x - 50) / (wide - 100) * 10, (y - 50) / (high - 100) * 6
    u, v = np.abs(px % 1 - .5), np.abs(py % 1 - .5)
    cell = (u < .487) & (v < .487) & (u + v < .88)
    wire = np.maximum(np.abs((py % 1) * 3 % 1 - .5) < .018, (np.abs(px * 30 % 1 - .5) < .05) * .35)
    shade_ = .8 + .4 * np.random.default_rng(3).random((6, 10))[np.clip(py, 0, 5).astype(int), np.clip(px, 0, 9).astype(int)]
    c = np.where(cell[..., None], np.array([.010, .015, .036]) * shade_[..., None], (.16, .17, .19)) + np.where(cell, wire * .11, 0)[..., None]
    dust = np.clip(1 - (high - y) / 150, 0, 1)[..., None] * .45 + .02
    c = c * (1 - dust) + np.array([.27, .23, .17]) * dust
    frame_ = np.minimum(np.minimum(x, wide - 1 - x), np.minimum(y, high - 1 - y)) < 34
    return np.dstack([np.where(frame_[..., None], (.5, .51, .52), c), np.zeros_like(x), np.ones_like(x)])


def _fins(size=600):
    """A condenser's coil behind its wire guard."""
    y, x = np.mgrid[:size, :size].astype(np.float32)
    c = (.05 + .09 * (np.cos(x * 2 * np.pi / 12) > .2) * (.7 + .3 * np.cos(y * 2 * np.pi / 86)))[..., None] * np.array([1., .98, .93])
    bar = np.minimum(np.abs(y % 60 - 30), np.abs(x % 150 - 75))
    c = np.where((bar < 5)[..., None], (.36, .36, .34), c * np.clip(bar / 14, .45, 1)[..., None])
    return np.dstack([c, np.where(np.abs(x % 150 - 75) < 5, (x % 150 - 75) / 6, 0), np.ones_like(x)])


def _guard(size=600):
    """A fan guard: wire rings on spokes, clear between."""
    y, x = (np.mgrid[:size, :size].astype(np.float32) + .5) / size * 2 - 1
    r, way = np.hypot(x, y), np.arctan2(y, x)
    near = np.minimum(np.abs((r * 11.5) % 1 - .5) / 11.5, np.abs(np.sin(way * 3)) * r / 3)
    wire = ((near < .0165) | (r < .17)) & (r < .985) | (np.abs(r - .96) < .025)
    return np.dstack([np.broadcast_to(np.array([.42, .42, .40]), (size, size, 3)) * (.75 + .25 * np.clip(near / .01, 0, 1))[..., None], x * .5 * wire, wire])


def roof_bits():
    """The sheet of cut-outs and panels that the roofs share."""
    dice = np.random.default_rng(12)
    made = dict(fringe=_fringe(dice), frond=_frond(dice), solar=_solar(), fins=_fins(), guard=_guard(), **{f"mess{k}": _mess(dice) for k in range(6)})
    sheet, glossy, metal = np.zeros((1024, 2048, 5), np.float32), np.full((1024, 2048), .85, np.float32), np.zeros((1024, 2048), np.float32)
    sheet[..., :3] = (.27, .21, .13)
    for name, pic in made.items():
        x0, y0, x1, y1 = BITS[name]
        small = np.stack([half(pic[..., k]) for k in range(5)], -1)[:y1 - y0, :x1 - x0]
        spot = np.s_[1024 - y1:1024 - y0, x0:x1]
        mean = small[small[..., 4] > .5][:, :3].mean(0)
        small[..., :3] = np.where(small[..., 4:] > .02, small[..., :3] / np.maximum(small[..., 4:], .02), mean)
        sheet[spot], glossy[spot], metal[spot] = small, dict(solar=.1, fins=.6, guard=.5).get(name, .85), name == "guard"
    n = np.dstack([sheet[..., 3], np.zeros_like(glossy), np.sqrt(np.clip(1 - sheet[..., 3] ** 2, .1, 1))])
    save("roof_bits", eye(sheet[..., :3]), n * .5 + .5, np.stack([np.ones_like(glossy), glossy, metal], -1), clear=sheet[..., 4])


SETS = {"roof_tile": roof_tile, "roof_shingle": roof_shingle, "roof_shingle_pale": lambda: roof_shingle("roof_shingle_pale", .6, .55),
        "roof_bits": roof_bits}
