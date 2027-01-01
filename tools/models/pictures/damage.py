"""Cut-outs for yards and barricades, drawn by sums: bullet holes, scorch, cracks, barbed wire and painted names in one picture; a shipping container's sides in
another, for stacks of hundreds; steel grating; and the cloth scraps of a camouflage net.

Parts ask spot("name") where a cell of the first two lies. Wire runs on sideways without a seam, and so do a container's side and roof.
"""
import numpy as np

from shop.letters import file

from .fine import bumps
from .grime import _noise
from .tools import save, soften, spread

SIZE = {"damage": (2048, 1024), "boxes": (1024, 1024)}
# left, top, width, height in dots
CELLS = {
    "damage": {"barbed": (0, 0, 2048, 64), "razor": (0, 64, 2048, 64), "crack1": (0, 576, 448, 448), "crack2": (448, 576, 192, 448), "scorch": (640, 576, 224, 224),
               "burst": (1088, 800, 224, 224), "hazard": (1760, 576, 288, 72), "danger": (1760, 656, 288, 176), "stencil": (1760, 840, 288, 184)},
    "boxes": {"side": (0, 0, 1024, 384), "roof": (0, 384, 1024, 256), "door": (0, 640, 384, 384), "blind": (384, 640, 384, 384), "cooler": (768, 640, 256, 256),
              "casting": (768, 896, 128, 128), "floor": (896, 896, 128, 128)},
}
CELLS["damage"].update({f"bloom{k}": (640 + (k + 1) % 2 * 224, 576 + (k + 1) // 2 * 224, 224, 224) for k in range(3)})
CELLS["damage"].update({f"steel{k}": (1088 + k % 2 * 112, 576 + k // 2 * 112, 112, 112) for k in range(4)})
CELLS["damage"].update({f"render{k}": (1312 + k % 2 * 224, 576 + k // 2 * 224, 224, 224) for k in range(4)})
# names nobody trades under, a mark for each, and the letters their boxes are numbered with
NAMES = (("BRINEWELL", "heavy", "bar"), ("NORVANE", "block", "ring"), ("GULLET LINE", "plain", "wave"), ("CONCHA SUR", "heavy", "sun"), ("MARLOCK", "army", "diamond"),
         ("OSTRIQUE", "plain", "ring"), ("PLOVERLINE", "block", "arrow"), ("SKEET & HOLLOW", "plain", "bar"))
CODES = ("BWL 204871 5|22 G1", "NRV 518306 2|45 G1", "GLT 330917 8|22 G1", "CSR 640255 1|45 G1", "MRL 771402 9|22 G1", "OSQ 129960 4|45 R1",
         "PLV 806613 7|22 G1", "SKH 455298 3|45 G1", "BWL 318840 0|45 G1", "GLT 092174 6|22 G1", "MRL 660381 3|45 G1", "PLV 247505 8|22 G1")
CELLS["damage"].update({f"name{k}": (k % 2 * 640, 128 + k // 2 * 112, 640, 112) for k in range(8)})
CELLS["damage"].update({f"code{k}": (1280 + k % 3 * 256, 128 + k // 3 * 112, 256, 112) for k in range(12)})


def spot(name, of="damage"):
    """A cell as its left, bottom, right and top in the picture, 0 to 1."""
    (x, y, w, h), (wide, tall) = CELLS[of][name], SIZE[of]
    return x / wide, 1 - (y + h) / tall, (x + w) / wide, 1 - y / tall


def _round(h, w, seed=0):
    """Across, down, distance from the middle and angle; 1 is the edge of the cell."""
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j].astype(np.float32)
    return x, y, np.hypot(x, y), np.arctan2(y, x), np.random.default_rng(seed)


def _wobble(a, dice, much=.2, waves=(2, 3, 5, 8)):
    return 1 + much * sum(np.sin(a * k + dice.uniform(0, 6)) / (1 + n) for n, k in enumerate(waves))


def _step(v, soft=.04):
    """0 below nothing, 1 above soft."""
    return np.clip(v / soft, 0, 1)


def _mix(a, b, how):
    return a * (1 - how[..., None]) + np.asarray(b, np.float32) * how[..., None]


# marks --------------------------------------------------------------------------------------------------------

def _steel(h, w, seed):
    """A hole punched through painted steel: a dark middle, bent bright metal, flaked paint, and the rust that has run out of it. Colour, clear, height."""
    x, y, r, a, dice = _round(h, w, seed)
    y, r = y + .2, np.hypot(x, y + .2)
    hole, lip, flake = (size * _wobble(a, dice, much) for size, much in ((.17, .08), (.3, .1), (.46, .2)))
    metal = .34 + .3 * np.clip(-np.sin(a + .6), -1, 1) * _step(lip - r, .1)                  # lit from above, so its lower lip shines
    c = _mix(np.repeat(metal[..., None], 3, -1) * (1, .98, .94), (.3, .13, .055), _step(r - lip * .95, .1) * .85)
    run = np.exp(-(x / (.09 + .05 * y)) ** 2) * (y > 0) * np.clip(1.1 - y, 0, 1) * (.5 + .5 * _noise(h, w, (9, 2), seed + 40, False))
    c = _mix(c, (.3, .135, .05), _step(r - flake) * 1.)
    clear = np.maximum(_step(flake - r, .05), np.clip(.5 - (r - flake) * 2.4, 0, .5) + run * .85)
    return _mix(c, (.008, .007, .007), _step(hole - r, .03)), np.clip(clear, 0, 1), np.exp(-((r - .24) / .07) ** 2) * .6 - _step(.24 - r, .1)


def _render(h, w, seed):
    """A bullet's crater in render or block: pale broken edges, a dark pit, dust about it."""
    x, y, r, a, dice = _round(h, w, seed)
    rag = r / _wobble(a, dice, .2, (2, 3, 5, 9, 13)) + .12 * (_noise(h, w, (9, 9), seed + 50, False) - .5)
    deep = np.clip(1 - rag / .6, 0, 1) ** .7 + .1 * _noise(h, w, (3, 3), seed + 51, False) * (rag < .6)
    slope = np.gradient(soften(deep, 1.2), axis=0) * h * .11                                  # its upper edge lies in its own shade
    tone = (.62 + .25 * _noise(h, w, (5, 5), seed + 52, False)) * np.clip(1 - slope, .3, 1.35)
    c = tone[..., None] * np.array((.78, .72, .62), np.float32)
    c = _mix(c, (.045, .04, .035), _step(.13 * _wobble(a, dice, .3) - r, .05))
    return c, np.clip(_step(.56 - rag, .03) + np.clip(.9 - rag, 0, 1) * .5 * _noise(h, w, (4, 4), seed + 53, False), 0, 1), -deep


def _scorch(h, w, seed=71):
    """Soot thrown out from a burst: black in the middle, brown where it thins, nothing left at the edge of its cell."""
    x, y, r, a, dice = _round(h, w, seed)
    rays = np.clip(.8 * _wobble(a, dice, .13, (3, 5, 9, 14, 23)) * (.9 + .2 * _noise(h, w, (40, 40), seed, False)), .3, .96)
    k = np.clip(1 - r / rays, 0, 1)
    c = _mix(np.full((h, w, 3), (.026, .023, .021), np.float32), (.12, .075, .042), np.clip(1 - k * 3., 0, 1))
    return c, (k * k * (3 - 2 * k)) ** .62 * (.84 + .16 * _noise(h, w, (5, 5), seed + 1, False)) * .97, 0 * r


def _bloom(h, w, seed):
    """Rust that has crept out under old paint and run down from there: a cloud with streaks below it, for behind a patch of flakes."""
    x, y, _, a, dice = _round(h, w, seed)
    far = np.hypot(x / .92, y / .8) / _wobble(a, dice, .16)
    rough = .5 * _noise(h, w, (9, 7), seed, False) + .5 * _noise(h, w, (40, 32), seed + 2, False)
    cloud = np.clip(np.clip(1.12 - far * 1.12, 0, 1) ** .7 * (.25 + 1.5 * rough) - .16, 0, 1)                 # eaten into by the noise, or it would look sprayed on
    lanes = np.clip(_noise(h, w, (60, 3), seed + 1, False) * 2.6 - 1., 0, 1) * np.exp(-(x / .5) ** 2)
    run = lanes * np.clip(y * 3, 0, 1) * np.clip((.98 - y) / .6, 0, 1)
    c = _mix(np.full((h, w, 3), (.2, .07, .027), np.float32), (.1, .038, .018), np.clip(cloud * 2. - .7, 0, 1))
    sure = np.clip((cloud * 1.05 + run * .65 - .1) / .5, 0, 1)                                       # mostly rust or mostly paint: half of each over blue turns pink
    return c, .9 * sure * sure * (3 - 2 * sure) * np.clip((1 - np.maximum(abs(x), abs(y))) * 9, 0, 1), 0 * x


def _walk(dice, at, way, long, wide, sway=.35, fork=.16, home=0.):
    """A crack as short strokes (x0, y0, x1, y1, width) that thin out, wander and fork. home pulls it back to the way it set out."""
    out, step, first = [], 9., way
    for k in range(int(long / step)):
        way += dice.normal(0, sway) + (first - way) * home
        to = at + step * np.array([np.cos(way), np.sin(way)])
        thin = wide * (1 - k * step / long) ** .7 + .5
        out.append((*at, *to, thin))
        if dice.random() < fork and long > 60:
            out += _walk(dice, to, way + dice.choice((-1, 1)) * dice.uniform(.5, 1.1), min(long - k * step, 130) * .5, thin * .7, sway, fork * .7, home)
        at = to
    return out


def _cracked(h, w, strokes):
    """Strokes as a picture, drawn three times too big for clean edges."""
    from PIL import Image, ImageDraw
    img = Image.new("L", (w * 3, h * 3), 0)
    d = ImageDraw.Draw(img)
    for x0, y0, x1, y1, thick in strokes:
        d.line([x0 * 3, y0 * 3, x1 * 3, y1 * 3], 255, max(1, round(thick * 3)))
    a = np.asarray(img.resize((w, h), Image.LANCZOS), np.float32) / 255
    lit = np.clip(np.roll(a, 2, 0) - a, 0, 1)                                               # the lower edge of a crack catches the light
    return _mix(np.full((h, w, 3), (.035, .032, .028), np.float32), (.8, .77, .7), lit), np.clip(a + lit * .4, 0, 1), -a


def _star(h, w):
    dice = np.random.default_rng(8)
    legs = [_walk(dice, np.array([w * .5, h * .5]), a + dice.normal(0, .2), dice.uniform(.55, .95) * h * .5, 2.6) for a in np.linspace(0, 6.28, 7, endpoint=False)]
    return _cracked(h, w, sum(legs, []))


def _long(h, w):
    dice = np.random.default_rng(14)
    return _cracked(h, w, _walk(dice, np.array([w * .5, 4.]), 1.57, h * 1.1, 3., .5, .14, .6))


# wire ---------------------------------------------------------------------------------------------------------

def _drawn(h, w, paint, big=4):
    """What paint(d, big) draws on a picture big times too large: brightness and clearness."""
    from PIL import Image, ImageDraw
    img = Image.new("LA", (w * big, h * big), (110, 0))
    paint(ImageDraw.Draw(img), big)
    a = np.asarray(img, np.float32).reshape(h, big, w, big, 2) / 255
    clear = a[..., 1].mean((1, 3))
    return np.repeat(((a[..., 0] * a[..., 1]).mean((1, 3)) / np.maximum(clear, 1e-3))[..., None], 3, -1) * np.array((.9, .87, .82), np.float32), clear, clear * 1.


def _barbed(h, w):
    """Two strands twisted together and a four-pointed barb every twelfth of a metre. The strip is 5 cm high, 1.6 m long."""
    def paint(d, big):
        x = np.linspace(0, w, 1025)
        for k in range(2):
            y = h / 2 + 2.1 * np.sin(x / w * 2 * np.pi * 26 + np.pi * k)
            d.line([(a * big, b * big) for a, b in zip(x, y)], (150 if k else 205, 255), round(3.3 * big))
        dice = np.random.default_rng(5)
        for c in (np.arange(13) + .5) / 13 * w:
            d.rounded_rectangle([(c - 8) * big, (h / 2 - 6) * big, (c + 8) * big, (h / 2 + 6) * big], 3 * big, (176, 255))
            for side, lean in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                foot, tip = c + lean * 4, c + lean * dice.uniform(12, 20)
                d.polygon([((foot - 2.4) * big, h / 2 * big), ((foot + 2.4) * big, h / 2 * big), (tip * big, (h / 2 + side * dice.uniform(22, 28)) * big)], (190 if side < 0 else 140, 255))
    return _drawn(h, w, paint)


def _razor(h, w):
    """Steel tape with pairs of blades on both its edges. The strip is 7 cm high, 2.24 m long."""
    def paint(d, big):
        d.rectangle([0, (h / 2 - 7) * big, w * big, (h / 2 + 7) * big], (165, 255))
        d.line([0, h / 2 * big, w * big, h / 2 * big], (225, 255), 3 * big)
        for c in (np.arange(22) + .5) / 22 * w:
            for side in (-1, 1):
                q = [(-10, 6), (-34, 27), (-5, 17), (5, 17), (34, 27), (10, 6)]
                d.polygon([((c + a) * big, (h / 2 + side * b) * big) for a, b in q], (215 if side < 0 else 150, 255))
            d.ellipse([(c - 40) * big, (h / 2 - 3) * big, (c - 34) * big, (h / 2 + 3) * big], (70, 255))
    c, clear, high = _drawn(h, w, paint)
    return c, np.maximum(clear, .08), high


# words --------------------------------------------------------------------------------------------------------

def _mark(d, kind, x, y, r):
    """A firm's mark, drawn from a few plain shapes."""
    at = lambda *q: [(x + a * r, y + b * r) for a, b in q]
    ring = [("ellipse", at((-1, -1), (1, 1)), 255), ("ellipse", at((-.58, -.58), (.58, .58)), 0)]
    bars = [("rectangle", at((-1, a), (1, b)), ink) for a, b, ink in ((.1, 1, 0), (.28, .5, 255), (.68, .9, 255))]
    marks = {"ring": ring, "sun": ring + bars, "bar": [("polygon", at((a, -1), (a + .5, -1), (a - .1, 1), (a - .6, 1)), 255) for a in (-.5, .2, .9)],
             "wave": _waves(at),
             "diamond": [("polygon", at((-c, 0), (0, -c), (c, 0), (0, c)), ink) for c, ink in ((1, 255), (.4, 0))],
             "arrow": [("polygon", at((a - .6, -1), (a, -1), (a + .7, 0), (a, 1), (a - .6, 1), (a + .1, 0)), 255) for a in (-.4, .4)]}
    for shape, q, ink in marks[kind]:
        getattr(d, shape)(q, ink)


def _waves(at):
    """Three bands of water one below the other, each drawn along its upper edge and back along its lower one."""
    edge = lambda c, a, b: [(t, c + .2 * np.sin(t * 5)) for t in np.linspace(a, b, 24)]
    return [("polygon", at(*edge(c, -1, 1), *edge(c + .28, 1, -1)), 255) for c in (-.7, -.1, .5)]


def _words(h, w, text, font, mark=None, seed=0, worn=.1):
    """White paint: words as big as will go in, after a firm's mark, scratched and thin in places."""
    from PIL import Image, ImageDraw, ImageFont
    big, rows, left = 3, text.split("|"), h * 3.1 * bool(mark)
    img = Image.new("L", (w * big, h * big), 0)
    d, high = ImageDraw.Draw(img), h * big * .84 / len(rows)
    face = ImageFont.truetype(str(file(font)), 200)
    boxes = [face.getbbox(t) for t in rows]
    size = min(min((w * big * .97 - left) / (b[2] - b[0]), high * .96 / max(b[3] - b[1], 130)) for b in boxes)
    face = ImageFont.truetype(str(file(font)), int(200 * size))
    for k, text in enumerate(rows):
        b = face.getbbox(text)
        d.text((left + w * big * .012 - b[0], h * big / 2 + (k - (len(rows) - 1) / 2) * high - (b[1] + b[3]) / 2), text, 255, face)
    if mark:
        _mark(d, mark, h * big * .5, h * big * .5, h * big * .4)
    a = np.asarray(img.resize((w, h), Image.LANCZOS), np.float32) / 255
    gone = _noise(h, w, (3, 14), seed + 80, False) * .6 + _noise(h, w, (1.2, 2), seed + 81, False) * .4
    return np.full((h, w, 3), .9, np.float32) * (.9 + .1 * _noise(h, w, (20, 9), seed + 82, False))[..., None], a * _step(spread(gone) - worn, .05), a * .2


def _hazard(h, w):
    """Yellow and black bars."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    a = _step(np.abs((x + y) / h % 1.2 - .6) - .3, .03)
    c = _mix(np.full((h, w, 3), (.75, .5, .06), np.float32), (.03, .03, .03), a) * (.75 + .25 * _noise(h, w, (4, 9), 60, False))[..., None]
    return c, _step(_noise(h, w, (2, 5), 61, False) - .07, .05), 0 * a


def _danger(h, w):
    c, a, _ = _words(h, w, "PELIGRO|NO ENTRY", "plain", seed=3, worn=.03)
    plate = np.full((h, w, 3), (.52, .05, .035), np.float32) * (.8 + .2 * _noise(h, w, (9, 9), 62, False))[..., None]
    return _mix(plate, (.85, .84, .8), a), np.ones((h, w), np.float32), a


def damage():
    wide, tall = SIZE["damage"]
    c, clear, high = np.zeros((tall, wide, 3), np.float32), np.zeros((tall, wide), np.float32), np.zeros((tall, wide), np.float32)
    jobs = {"barbed": _barbed, "razor": _razor, "crack1": _star, "crack2": _long, "scorch": _scorch, "hazard": _hazard, "danger": _danger,
            "stencil": lambda h, w: _words(h, w, "FLAMMABLE|INFLAMABLE|NO SMOKING", "stencil", seed=6, worn=.16)}
    jobs.update({f"bloom{k}": (lambda h, w, k=k: _bloom(h, w, k + 50)) for k in range(3)})
    jobs.update({f"steel{k}": (lambda h, w, k=k: _steel(h, w, k + 20)) for k in range(4)})
    jobs.update({f"render{k}": (lambda h, w, k=k: _render(h, w, k + 30)) for k in range(4)})
    jobs.update({f"name{k}": (lambda h, w, k=k, v=v: _words(h, w, *v, seed=k)) for k, v in enumerate(NAMES)})
    jobs.update({f"code{k}": (lambda h, w, k=k, v=v: _words(h, w, v, "plain", seed=k + 9, worn=.05)) for k, v in enumerate(CODES)})
    for name, draw in jobs.items():
        x, y, w, h = CELLS["damage"][name]
        c[y:y + h, x:x + w], clear[y:y + h, x:x + w], high[y:y + h, x:x + w] = draw(h, w)
    x, y, w, h = CELLS["damage"]["burst"]                                                     # a dozen small holes thrown together
    for k, (a, b) in enumerate(np.random.default_rng(77).uniform(0, h - 56, (13, 2)).astype(int)):
        hole, part, up = (v[::2, ::2] for v in _steel(112, 112, k + 90))
        here = np.s_[y + a:y + a + 56, x + b:x + b + 56]
        over = part > clear[here]
        c[here], clear[here], high[here] = np.where(over[..., None], hole, c[here]), np.maximum(part, clear[here]), np.where(over, up, high[here])
    blank = clear < .02
    c[blank] = c[~blank].mean(0)
    save("damage", eye_(c), bumps(soften(high, .8), 1.6)[::2, ::2], np.full((64, 64, 3), (1, .8, 0), np.float32), clear)


def eye_(c):
    """Light to picture."""
    c = np.clip(c, 0, 1)
    return np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)


# a shipping container from far off ----------------------------------------------------------------------------

def _ribs(n, count, deep):
    """Pressed ribs across n dots, heights in metres: flat, slope, flat, slope."""
    return np.interp((np.arange(n) + .5) / n * count % 1, (0, .26, .5, .76, 1), (1, 1, 0, 0, 1)).astype(np.float32) * deep


def _bar(t, mid, half, high):
    """A round bar seen from the front: its height over each point of t."""
    return high * np.sqrt(np.clip(1 - ((t - mid) / half) ** 2, 0, 1))


def _doors(h, w, wide=2.33, tall=2.45):
    """The door end: two leaves with broad pressings, four locking bars with their cams and handles, hinges and seals."""
    x, z = (np.arange(w, dtype=np.float32) + .5) / w * wide - wide / 2, tall - (np.arange(h, dtype=np.float32) + .5) / h * tall
    a = np.repeat(_ribs(h, 5, .03)[:, None], w, 1)
    at = lambda x0, x1, z0, z1: np.ix_((z > z0) & (z < z1), (x > x0) & (x < x1))
    for lo, hi in ((-1.17, -1.11), (-.05, .05), (1.11, 1.17)):
        a[at(lo, hi, 0, 3)] = .034
    a[at(-2, 2, 0, .07)] = a[at(-2, 2, 2.38, 3)] = .034
    a[at(-.012, .012, 0, 3)] = -.02
    for s in (-1, 1):
        for bar in (.28, .84):
            a = np.maximum(a, (_bar(x, s * bar, .018, .03) + .04 * (np.abs(x - s * bar) < .018))[None])
            for low, high, half in ((0, .12, .055), (2.33, 2.45, .055), (.7, .76, .05), (1.75, 1.81, .05)):
                a[at(s * bar - half, s * bar + half, low, high)] = .075
            a[at(min(s * bar, s * (bar - .4)), max(s * bar, s * (bar - .4)), 1.03 + .05 * (bar > .5), 1.065 + .05 * (bar > .5))] = .085
        for c in (.25, .9, 1.55, 2.2):
            a[at(s * 1.13 - .05, s * 1.13 + .05, c - .05, c + .05)] = .055
    return a


def _cooler(h, w):
    """A cold box's machinery end: two grilles with fans behind, a panel and a pipe."""
    y, x = np.mgrid[0:1:h * 1j, 0:1:w * 1j].astype(np.float32)
    a, dark = np.full((h, w), .03, np.float32), np.zeros((h, w), np.float32)
    for cx, cy, r in ((.3, .25, .17), (.7, .25, .17)):
        far = np.hypot(x - cx, y - cy)
        a += .03 * np.exp(-((far - r) / .02) ** 2)
        dark = np.maximum(dark, _step(r - far, .02) * (.8 + .2 * np.sin(far * 190)))
    for x0, x1, y0, y1, up in ((.08, .5, .52, .9, .0), (.56, .92, .5, .72, .05), (.58, .9, .78, .92, .04)):
        a[(x > x0) & (x < x1) & (y > y0) & (y < y1)] = up
    grille = (x > .1) & (x < .48) & (y > .54) & (y < .88)
    return a, np.maximum(dark, grille * (.45 + .45 * (np.sin(y * 260) > 0)))


def boxes():
    """Near white, so that a tint makes it any firm's box: shade in the hollows, rust along the foot and where it has been knocked."""
    wide, tall = SIZE["boxes"]
    c, n, packed = np.ones((tall, wide, 3), np.float32), np.ones((tall, wide, 3), np.float32), np.ones((tall, wide, 3), np.float32)
    jobs = {"side": (np.repeat(_ribs(1024, 21, .036)[None], 384, 0), 5.84 / 1024), "roof": (np.repeat(_ribs(1024, 21, .02)[None], 256, 0), 5.84 / 1024), "door": (_doors(384, 384), 2.4 / 384),
            "blind": (np.repeat(_ribs(384, 9, .042)[None], 384, 0), 2.35 / 384), "cooler": (_cooler(256, 256)[0], 2.35 / 256),
            "casting": (-.05 * _hole(128), .17 / 128), "floor": (np.zeros((128, 128), np.float32), .01)}
    for k, (name, (high, dot)) in enumerate(jobs.items()):
        x, y, w, h = CELLS["boxes"][name]
        here = np.s_[y:y + h, x:x + w]
        high = high + .012 * (_noise(h, w, (28, 34), k + 3) ** 3) * (name != "casting")        # knocks
        rise, run = np.gradient(high, dot)
        if name in ("side", "roof"):
            run = (np.roll(high, -1, 1) - np.roll(high, 1, 1)) / 2 / dot
        slope = np.stack([-run, rise, np.ones_like(high)], -1)
        n[here] = slope / np.linalg.norm(slope, axis=-1, keepdims=True) * .5 + .5
        shade = np.clip(1 + (high - soften(high, .09 / dot)) * (11 if name == "door" else 7), .42, 1.08) * (.93 + .07 * _noise(h, w, (60, 3), k + 13))
        down = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        worn = .5 * _noise(h, w, (9, 6), k + 23) + .2 * _noise(h, w, (2, 2), k + 33) + .22 * down ** 5 + .12 * (high > np.median(high))
        rust = _step(worn - np.quantile(worn, .965 if name != "roof" else .93), .05)
        c[here] = _mix(np.repeat((.8 * shade)[..., None], 3, -1), (.17, .065, .025), rust)
        if name == "cooler":
            c[here] *= (1 - .93 * _cooler(h, w)[1])[..., None]
        packed[here] = np.stack([np.clip(shade, 0, 1), .5 + .35 * rust, 0 * rust], -1)
    x, y, w, h = CELLS["boxes"]["casting"]
    c[y:y + h, x:x + w] *= (1 - .95 * _hole(h))[..., None]
    save("boxes", eye_(c), n, packed[::2, ::2])


def _hole(n):
    """The long hole in a corner casting."""
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j].astype(np.float32)
    return _step(1 - ((x / .42) ** 4 + (y / .62) ** 4), .25)


# grating and nets ---------------------------------------------------------------------------------------------

def grating(size=256):
    """Bar grating, 30 cm of it: bars every 33 mm across u, rods every 100 mm. Its holes are left just clear enough to be cut out near by; far off, where the
    picture is averaged, they close, and a floor stays a floor."""
    t = (np.arange(size) + .5) / size
    bar, rod = (np.clip(1.15 - np.abs(t * k % 1 - .5) / half, 0, 1) for k, half in ((9, .15), (3, .04)))
    solid = np.maximum(bar[None, :], rod[:, None] * .9)
    speck = _noise(size, size, (1.5, 1.5), 4)
    c = (.3 + .32 * np.clip(solid, 0, 1)) * (.8 + .3 * speck)
    save("grating", eye_(np.repeat(c[..., None], 3, -1)), bumps(soften(solid, 1.2), 1.1), np.full((32, 32, 3), (1, .62, .25), np.float32), np.where(solid > .05, .5 + .5 * np.clip(solid * 1.6, 0, 1), .4))


def _leaf(dice):
    """A scrap of cloth with a ragged edge, as points about 0, 0, in dots."""
    r, turn, a = dice.uniform(15, 34), dice.uniform(0, 6.3), np.linspace(0, 2 * np.pi, 29)[:-1]
    far = r * (1 + .3 * np.sin(4 * a + dice.uniform(0, 6)) + .22 * np.sin(7 * a + dice.uniform(0, 6)))
    return np.stack([far * np.cos(a) * 1.7, far * np.sin(a) * .85], -1) @ np.array([(np.cos(turn), np.sin(turn)), (-np.sin(turn), np.cos(turn))])


def camonet(size=1024, scraps=500):
    """A camouflage net, 2.4 m of it: cloth cut into ragged leaves and tied to a net of cord. Near white; the net itself says which paint goes where."""
    from PIL import Image, ImageDraw
    dice = np.random.default_rng(12)
    tone, clear = Image.new("F", (size, size), .35), Image.new("L", (size, size), 0)
    d, e = ImageDraw.Draw(tone), ImageDraw.Draw(clear)
    for k, s in [(k, s) for k in range(-26, 53) for s in (-1, 1)]:
        line = [(k * size / 26, 0), (k * size / 26 + s * size, size)]
        d.line(line, .42, 2), e.line(line, 255, 2)
    for _ in range(scraps):
        at, q, bright = dice.uniform(0, size, 2), _leaf(dice), dice.uniform(.5, .9)
        for go in np.argwhere(np.ones((3, 3))) * size - size:                                   # again on the far side, where it runs over the edge
            spots = [tuple(v) for v in q + at + go]
            d.polygon([(u + 3, v + 5) for u, v in spots], .2 * bright), d.polygon(spots, bright)
            d.polygon(spots[:15], bright * 1.16), e.polygon(spots, 255)                         # folded along its middle
    c, a = np.asarray(tone, np.float32), np.asarray(clear, np.float32) / 255
    c = c * (.88 + .2 * _noise(size, size, (3, 3), 6))
    save("camonet", np.repeat(c[..., None], 3, -1), bumps(soften(c, 1.3), 2.)[::2, ::2], np.full((32, 32, 3), (1, .9, 0), np.float32), soften(a, .6))


SETS = {"damage": damage, "boxes": boxes, "grating": grating, "camonet": camonet}
