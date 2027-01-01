"""What stands about the pool of Hacienda Tapia: sun beds under blue umbrellas, a tent to doze in, the bar's bottles and stools, cane chairs, and a swan to float on."""
import numpy as np

from parts import cloth, furniture, gardens, jars, lamps, resort
from shop.outline import circle
from shop.solids import box, floor, lathe, rod, tube

from .hacienda_party import cooler, glasses, wine
from .hacienda_plan import BLUE, EAVE, GOLD, IRON, PALE

LINEN, GREEN, RED = "#f4efe2", "#2f6b46", "#b8402f"


def sunbathers(m, z):
    """Four pairs of beds along the front, one taken; the tent at the right end; jars with agaves at the corners."""
    for k, x in enumerate((-6.9, -2.5, 1.9, 8.)):
        for s in (-1, 1):
            towel = (None, "#1f4f9c", LINEN, None, RED, "#1f4f9c", None, GOLD)[k * 2 + (s > 0)]
            furniture.lounger(m, x + s * .74, -7.05 + m.rnd(-.08, .08), z, s * m.rnd(-2, 6), "#3b2a1f", LINEN, (38, 52, 12, 38, 46, 30, 38, 20)[k * 2 + (s > 0)], towel, plain=True)
        furniture.umbrella(m, x, -7.95, z, 1.4, 2.5, "round", (BLUE, LINEN), up=k != 2, pole=None, turn=m.rnd(0, 45))
        lathe(m, "gloss", [(.17, 0), (.18, .02), (.12, .08), (.1, .2), (.14, .32), (.21, .36), (.21, .385), (0, .385)], x, -7.05, z, 14, limit=45, tint=BLUE)
    glasses(m, [(-6.96, -7.1), (-6.83, -7.0), (1.86, -7.)], z + .385)
    wine(m, 7.95, -7.03, z + .385)
    resort.beach_bag(m, -.85, -7.9, z, 30, tint=LINEN, second="royal")
    cloth.dropped(m, 3.15, -5.75, z + .002, .7, 1.1, tint=LINEN, second="#1f4f9c", stripes="ends", crumpled=.5, turn=70)
    tent(m, 10.45, -1.2, z)
    with m.at(10.6, -1.2, z, turn=-90):
        resort.daybed(m, 0, .1, 0, 0, 1.9, 1.6, tint=EAVE, pad=LINEN, cushions=("#1f4f9c", "#d9a441", "#b8402f", "#1f4f9c"))
    for x, y, r in ((11.35, 1.75, .36), (11.35, -7.85, .4), (-11.3, -7.85, .4)):
        with m.at(x, y, z, turn=m.rnd(0, 90)):
            gardens.potted(m, "agave", "glazed", r * 1.7, r * 1.4, "royal")
    jars.jar(m, -9.9, 3.2, z, r=.34, high=.66, tint="#b9683f", glaze=BLUE)
    jars.citrus(m, -9.9, 3.2, z + .55, 0, "orange", 1.15, .85, pot=None)
    for x, y in ((-11.6, -4.6), (-9.35, -5.9), (11.6, -4.6), (11.6, 2.9)):
        lamps.path_light(m, x, y, z, .7, tint=IRON)


def tent(m, x, y, z, half=1.22, high=2.35):
    """A striped tent over the day bed: a top that swings up to a gilded ball, flaps along its edge, a curtain tied to each of its poles."""
    corners = np.array([(-half, -half), (half, -half), (half, half), (-half, half)])
    with m.at(x, y, z):
        for k, (p, q) in enumerate(zip(corners, np.roll(corners, -1, 0))):
            rod(m, "gloss", (*p * .97, 0), (*p * .97, high), .03, 7, end="none", tint=LINEN)
            with m.at(*(p * .96 - np.sign(p) * (.16, 0)), 0, turn=180 if p[1] > 0 else 0):
                cloth.drape(m, .4, high - .04, .9, .5, int(np.sign(p[0] * -p[1])), tint=LINEN, cord=GOLD, plain=True)
            side(m, p, q, high)
        lathe(m, "brass", [(0, high + .78), (.05, high + .78), (.06, high + .84), (.02, high + .88), (.07, high + .95), (.07, high + 1.), (0, high + 1.05)], seg=10, limit=50, tint=GOLD)


def side(m, p, q, z, stripes=8):
    """One side of that top from corner p to q, counter-clockwise, its inside a thumb lower, each stripe with a round flap at its end."""
    edge = p + (q - p) * np.linspace(0, 1, stripes + 1)[:, None]
    rows = [np.column_stack([edge * r, np.full(stripes + 1, z + h)]) for r, h in ((1, 0), (.55, .24), (.22, .56), (.02, .86))]
    out = np.array([(q - p)[1], -(q - p)[0], 0]) / np.linalg.norm(q - p) * .004
    u = np.linspace(0, 1, 5)[:, None]
    for k in range(stripes):
        strip, tint = [r[k:k + 2] for r in rows], (BLUE, LINEN)[k % 2]
        m.grid("canvas", strip[::-1], tint=tint), m.grid("canvas", [s - (0, 0, .012) for s in strip], tint=tint)
        top = rows[0][k] + (rows[0][k + 1] - rows[0][k]) * u
        low = top - np.column_stack([0 * u, 0 * u, .12 + .1 * np.sin(u * np.pi)])
        m.grid("canvas", [top + out, low + out], tint=tint), m.grid("canvas", [low - out, top - out], tint=tint)


def bar_things(m, z):
    """Stools, bottles on the shelf, glasses and limes on the counter, and lemons for the cook."""
    for x, turn in ((-2.4, 180), (.6, 172), (1.5, 195), (2.4, 180)):
        furniture.bar_stool(m, x, 5.85, z, .76, turn + 180, tint=BLUE, legs="varnish")
    top, shelf = z + 1.1, z + .9
    for x in (-2.35, -2.2, -2.06, -1.9, -1.62, -1.45, -1.3, 1.25, 1.42, 1.56, 1.9, 2.05, 2.2, 2.36):
        wine(m, x, 8.0 + m.rnd(-.05, .05), shelf, m.pick(("#1c3a1e", "#3a1f0c", "#c9b27c", "#8a4a1a", "#dfe6e0", "#1f4f9c")), m.rnd(.27, .35))
    glasses(m, [(x, 8.03 + .07 * (k % 2)) for k, x in enumerate(np.linspace(-.7, .5, 9))], shelf)
    cooler(m, -1.55, 6.55, top)
    glasses(m, [(-1.25, 6.5), (-1.12, 6.62), (.55, 6.42), (1.48, 6.45), (1.6, 6.56)], top)
    resort.fruit_bowl(m, 2.35, 6.6, top, "lime", 9, .17, BLUE), resort.fruit_bowl(m, .1, 6.72, top, "lemon", 6, .14)
    wine(m, .8, 6.6, top, "#c9b27c"), wine(m, 1.15, 6.68, top, "#8a4a1a")
    cloth.folded(m, -2.5, 6.62, top, .3, .24, 3, (LINEN,))


def lounge(m, z):
    """Cane chairs round low tables at either end of the pergola, and a chest with rolled towels."""
    for s, spots in ((-1, ((-9.4, 5.1, 150), (-8.9, 7.3, 20), (-5.3, 7.2, -35))), (1, ((9.2, 5.3, 200), (9.4, 7.2, -10), (7.9, 7.5, 30)))):
        for x, y, turn in spots:
            resort.wicker_chair(m, x, y, z, turn, tint="#c79a64", pad=LINEN, pillow=m.pick((BLUE, GOLD, RED)), high=.3)
    for x, y in ((-8.9, 6.2), (8.7, 6.35)):
        with m.at(x, y, z):
            lathe(m, "stone", [(.3, 0), (.3, .05), (.1, .1), (.09, .3), (.2, .38), (0, .38)], seg=14, limit=45, tint=PALE)
            floor(m, "azulejo", circle(.405, 20), .42, cut=9), lathe(m, "stone", [(.2, .37), (.44, .38), (.46, .4), (.44, .425), (.4, .425), (.4, .415)], seg=20, limit=45, tint=PALE)
    cooler(m, 8.72, 6.3, z + .42), glasses(m, [(8.5, 6.2), (8.55, 6.5), (-8.8, 6.35)], z + .42)
    resort.fruit_bowl(m, -8.98, 6.1, z + .42, "orange", 8, .16)
    with m.at(5.35, 8.1, z):
        box(m, "bare", (-.55, -.22, .06), (.55, .22, .72), bevel=.012, tint="#c08f5c")
        box(m, "bare", (-.6, -.26, .72), (.6, .26, .76), bevel=.01, tint="#c08f5c")
        resort.towel_rolls(m, 0, 0, .76, 0, 9, .9, (LINEN, LINEN, "#1f4f9c"))


def swan(m, x, y, z):
    """A swan to sit in, blown up by mouth, far too big and with a gilded crown."""
    with m.at(x, y, z - .05, turn=205):
        a = np.linspace(-np.pi / 2, 3 * np.pi / 2, 9)
        lathe(m, "gloss", [(.56 + .25 * np.cos(t), .22 + .22 * np.sin(t)) for t in a], seg=22, limit=80, tint="#f6f4ef")
        neck = [(0, .62, .2), (0, .86, .42), (0, .9, .72), (0, .76, .98), (0, .72, 1.2), (0, .84, 1.36), (0, 1.0, 1.36)]
        tube(m, "gloss", neck, [.2, .16, .12, .1, .1, .12, .09], 10, tint="#f6f4ef")
        tube(m, "gloss", [(0, 1.05, 1.36), (0, 1.15, 1.32), (0, 1.25, 1.25)], [.075, .055, .02], 7, tint="#e88a2a")
        for s in (-1, 1):
            tube(m, "gloss", [(s * .62, .35, .36), (s * .74, 0, .5), (s * .7, -.35, .6), (s * .55, -.68, .78)], [.06, .15, .13, .03], 8, tint="#f6f4ef")
            lathe(m, "gloss", [(.022, -.02), (.02, .015), (0, .022)], s * .1, .9, 1.4, 6, limit=80, tint="black")
        lathe(m, "gloss", [(0, 0), (.075, 0), (.08, .01), (.1, .1), (.085, .03), (.06, .02), (0, .024)], 0, .8, 1.46, 8, limit=40, tint=GOLD)
