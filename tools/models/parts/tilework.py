"""Painted tiles on walls and steps, for houses and hotels in the Spanish manner: a picture over many tiles, a tiled foot of a wall, the fronts of stone steps. All of it
lies on something that is there already, in a wall's own frame: x along, z up, outside towards -y."""
import numpy as np

from shop import letters as writing
from shop import stuffs
from shop.colour import mix
from shop.colour import tint as light
from shop.outline import lines

from .drawings import drawing
from .mouldings import moulding
from .wear import free

stuffs.add("glazed", None, gain=1., rough=.3, dirt=.4)          # glaze without a grain
TILE = .15                                                      # the tiles of azulejo and azulejoband
DEEP, PALE, GLAZE = "#26379c", "#7f9ad8", "#eef0ea"             # their blue, a wash of it, and their white

# What a picture stands before, from 0 to 100 either way: see letters.shapes.
SCENES = dict(
    plain="",
    sea="#dfe9ec/! 0 0 100 0 100 100 0 100; #f0c04e/* 77 79 16 10 6.6 0; #e79a35/o 77 79 5.6 14; #a9cbdb/! 0 30 100 30 100 38 0 38; #7fb0cb 0 0 0 0 100 0 100 0 100 33 100 33 84 30 66 34 50 30 34 34 17 30 0 33 0 33; "
        "#3f7fae 0 0 0 0 100 0 100 0 100 20 100 20 88 24 72 19 58 24 42 19 28 24 12 19 0 22 0 22; #2a5f93 0 0 0 0 100 0 100 0 100 10 100 10 90 9 76 13 62 8 46 13 32 8 16 13 0 9 0 9",
    land="#dfe9ec/! 0 0 100 0 100 100 0 100; #f0c04e/o 22 80 8 18; #b9cfae 0 20 0 20 100 20 100 20 100 36 100 36 82 44 60 35 40 42 20 34 0 38 0 38; "
         "#7fa667 0 0 0 0 100 0 100 0 100 27 100 27 78 24 52 30 26 24 0 28 0 28; #5c8a4e 0 0 0 0 100 0 100 0 100 12 100 12 70 16 36 11 0 15 0 15")


def tilepicture(m, picture="ship", x=0., z=1.5, w=1.2, h=1.5, y=0., scene="sea", blue=False, border="azulejoband", swap=None, size=.8, foot=.14, mended=0, out=.012):
    """A picture painted over many tiles on a wall, its middle at x, z, in a border of patterned ones. 450 to 700 triangles, the scene alone 260.

    picture: any drawing of parts/drawings.py, or None for the scene alone. scene: sea, land, plain, or orders of your own as for letters.shapes. blue paints
    everything in blues on white. size is the drawing's as a share of the field's width, less where the field is too low for it; foot is how high it stands in it.
    mended: so many tiles have been replaced by others. border: a stuff of tiles, a paint, or None. w and h are rounded to whole tiles of 15 cm."""
    across, up = (max(2, round(v / TILE)) for v in (w, h))
    w, h = across * TILE, up * TILE
    with m.at(x, y, z - h / 2):
        drawn = drawing(picture, swap) if picture else []
        big = min(w * size, h * (.96 - foot) / _top(drawn))          # so that its head stays under the border
        layers = _scene(scene, swap, w, h) + [(paint, writing.moved(letters, 0, h * foot, size=big)) for paint, letters in drawn]
        writing.flat(m, "glazed", [(_blue(paint) if blue else paint, letters) for paint, letters in layers], -out)
        _others(m, across, up, w, mended, out + .0008)
        _joints(m, across, up, w, out + .0016)
        if border:
            _border(m, w, h, border, out)


def _top(layers):
    """How high a drawing reaches."""
    return max([q[:, 1].max() for _, letters in layers for word in letters for q in word], default=1.)


def _scene(scene, swap, w, h):
    """White glaze over the whole field, and what stands behind the picture."""
    orders = f"{GLAZE}/! 0 0 100 0 100 100 0 100;{SCENES.get(scene, scene)}".strip(";")
    return [(paint, [[q * (w, h) for q in word] for word in letters]) for paint, letters in writing.shapes(orders, swap)]


def _blue(paint):
    """What a paint becomes in a blue and white picture."""
    t = float(light(paint) @ (.21, .72, .07)) ** .42
    return mix(DEEP, PALE, 2 * t) if t < .5 else mix(PALE, GLAZE, 2 * t - 1)


def _others(m, across, up, w, count, out):
    """Tiles that don't belong: put in where old ones had fallen off."""
    for i, j, a in {(i, j): (i, j, a) for i, j, a in [(int(m.rnd(0, across)), int(m.rnd(0, up)), int(m.rnd(0, 8)) * TILE) for _ in range(count)]}.values():          # no spot twice
        u = -w / 2 + i * TILE
        q = [(u, -out, j * TILE), (u + TILE, -out, j * TILE), (u + TILE, -out, (j + 1) * TILE), (u, -out, (j + 1) * TILE)]
        m.quads("azulejo", [q], [(a, 0), (a + TILE, 0), (a + TILE, TILE), (a, TILE)])


def _joints(m, across, up, w, out, half=.0016):
    """The grey lines between tiles."""
    high, t = up * TILE, TILE
    flat = [(k * t - w / 2 - half, 0, k * t - w / 2 + half, high) for k in range(1, across)] + [(-w / 2, k * t - half, w / 2, k * t + half) for k in range(1, up)]
    m.quads("cement", [[(a, -out, b), (c, -out, b), (c, -out, d), (a, -out, d)] for a, b, c, d in flat], tint="#a9a79c")


def _tile(what):
    """The stuff and the paint of a stuff of tiles, or of plain ones in a paint."""
    return (what, None) if what in stuffs.STUFFS else ("glazed", what)


def _border(m, w, h, stuff, out):
    """One row of tiles all round, a little thicker than those of the picture."""
    face, a, b, t = out + .006, w / 2, w / 2 + TILE, TILE
    stuff, tint = _tile(stuff)
    for x0, z0, x1, z1 in ((-b, -t, b, 0), (-b, h, b, h + t), (-b, 0, -a, h), (a, 0, b, h)):
        m.quads(stuff, [[(x0, -face, z0), (x1, -face, z0), (x1, -face, z1), (x0, -face, z1)]], [(x0 + b, z0), (x1 + b, z0), (x1 + b, z1), (x0 + b, z1)], tint=tint)
    around = lambda r, low, top: [(-r, low), (r, low), (r, top), (-r, top)]
    for ring, deep, way in ((around(b, -t, h + t), 0., 1), (around(a, 0, h), out, -1)):          # its outer edge down to the wall, and its inner one to the picture
        m.quads("glazed", [[(*p[:1], -face, p[1]), (p[0], -deep, p[1]), (q[0], -deep, q[1]), (q[0], -face, q[1])][::way] for p, q in zip(ring, ring[1:] + ring[:1])], tint=GLAZE)


def dado(m, x0=0., x1=3., high=1.05, z=0., holes=(), stuff="azulejo", band="azulejoband", tint=None, cap="#dcd6c6", out=.014, corners=(False, False), clear=.1):
    """The foot of a wall in painted tiles: a field, a row of darker ones along its top, a stone bead over them and a plinth below. 25 triangles a metre. In the wall's
    frame, with the wall's own holes; clear is how far bead and plinth stay off those, inside their casings. stuff and band: a stuff of tiles, or a paint for a smooth
    glaze. corners tells whether the wall ends at a corner of the house to the left and the right, where the tiles of two sides have to meet."""
    left, right = corners
    a, b, rows = x0 - out * left, x1 + out * right, max(2, round(high / TILE))
    scale = high / rows / TILE
    for (what, paint), low, top in ((_tile(stuff), z, z + high - scale * TILE), (_tile(band), z + high - scale * TILE, z + high)):
        m.quads(what, *_tiled(a, b, low, top, holes, z, scale, out), tint=tint or paint)
    m.quads("glazed", [[(x, y, z), (x, -y - out, z), (x, -y - out, z + high), (x, y, z + high)] for x, y, on in ((a, 0, left), (b, -out, right)) if not on], tint=GLAZE)
    for kind, foot, h, deep in (("sill", z + high, .05, out + .03), ("band", z, .11, out + .016)):
        for p, q in free(x0 + (deep + .01) * left, x1, _beside(holes, foot, foot + h, clear)):
            line = [(p, 0), (q, 0), (q, deep + .01)] if right and q == x1 else (p, q)          # round the corner, up to where the next wall's begins
            moulding(m, line, kind, foot, h, deep, tint=cap, steps=1, joint=0, ends=True)


def _beside(holes, low, top, clear):
    """What openings and their casings leave no room for at that height."""
    return [(a - clear, c + clear) for a, b, c, d in holes if b < top and d > low]


def _tiled(x0, x1, low, top, holes, z, scale, out):
    """A strip of tiles cut round openings: its faces, and the picture on them, in whole tiles from x0 and z."""
    xs = lines(x0, x1, 1.2, [v for h in holes for v in (h[0], h[2])])
    zs = lines(low, top, 9., [v for h in holes for v in (h[1], h[3])])
    flat = np.array([[(a, c), (b, c), (b, d), (a, d)] for c, d in zip(zs, zs[1:]) for a, b in zip(xs, xs[1:])])
    for h in holes:
        flat = flat[~((flat.mean(1) > h[:2]) & (flat.mean(1) < h[2:])).all(1)]
    return np.insert(flat, 1, -out, 2), (flat - (x0, z)) / scale


def risers(m, w=3., rise=.64, going=.38, riser=.16, x=0., y=0., z=0., turn=0., stuff="azulejoband", tint=None, lip=.045, side=.01):
    """Painted tiles on the fronts of straight stone.steps, which take the same numbers; going, riser and lip fit it to other solid steps too. 8 triangles a step."""
    count = max(1, round(rise / riser))
    high = rise / count
    tile, xs = high - lip - .006, np.linspace(side - w / 2, w / 2 - side, max(2, round(w / .8)) + 1)
    wide = max(1, round((w - 2 * side) / tile)) * TILE / (w - 2 * side)          # whole tiles from end to end
    with m.at(x, y, z, turn=turn):
        for k in range(count):
            low, face = rise - (k + 1) * high + .006, -(k + 1) * going - .004
            net = np.array([[(u, face, v) for u in xs] for v in (low, low + tile)])
            m.grid(stuff, net, uv=np.array([[((u - xs[0]) * wide, v) for u in xs] for v in (0, TILE)]) + (TILE * (k % 2), 0), tint=tint)
