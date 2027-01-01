"""The stage for the rooms behind our windows: walls and floor, daylight, lamps, the camera, and how its film is developed. pictures/rooms.py and
pictures/halls.py set it.

A set stands in a wall's frame: x along the wall, the glass at y = 0, the room behind it at +y, z up from the floor.
"""
import math
import pathlib

import numpy as np

from parts.rooms import frame, sheet
from shop import stuffs
from shop.mesh import Model
from shop.places import BUILD, turn_to_draw
from shop.solids import beam, lathe, panel

from .tools import eye

CELLS = BUILD / "rooms"                                # a picture in light for each set, kept until the file that draws it changes
GLASS = {False: (.9, 1.35, .8, 3.2), True: (3.6, 1.8, .45, 4.2)}  # tall and wide: the window, its foot above the floor, how far off we stand
SIZE = {False: (512, 768), True: (1024, 512)}
BACK = 3.4                                             # the far wall of an ordinary room

stuffs.add("set_sheer", None, gain=1., rough=.9, dirt=0., alpha="BLEND", two=True)
stuffs.add("set_lit", None, gain=1., rough=.8, dirt=0., glow=(.62, .43, .22))      # a lampshade with its bulb on
stuffs.add("set_tube", None, gain=1., rough=.8, dirt=0., glow=(.25, .29, .3))      # strip lights, and daylight at the far side of a house
stuffs.add("set_day", None, gain=1., rough=.8, dirt=0., glow=(.95, .9, .8))         # the sunny side of the house, only seen on what it lights
stuffs.add("set_screen", None, gain=1., rough=.3, dirt=0., glow=(.05, .075, .1))
stuffs.add("set_amber", None, gain=1., rough=.5, dirt=0., glow=(.34, .17, .05))    # the light behind a bar
stuffs.add("set_cold", None, gain=1., rough=.8, dirt=0., glow=(.4, .48, .5))       # the light in a cold case
stuffs.add("set_bulb", None, gain=1., rough=.5, dirt=0., glow=(1.7, 1.3, .85))     # a bare bulb
stuffs.add("set_glass", None, gain=.3, rough=.2, dirt=0., glow=(.09, .115, .12))   # a mirror, which shows the street
stuffs.add("set_clear", None, gain=1., rough=.05, dirt=0., alpha="BLEND")


# the room -----------------------------------------------------------------------------------------------------

def shell(m, wall="cream", floor="varnish", ground=None, wide=3.6, deep=BACK, high=2.55, wood="white", roof="chalk", door=None):
    """Walls, a floor and a ceiling, a skirting board and a moulding at the top. door is the middle of an open doorway in the back wall."""
    a, b = -wide / 2, wide / 2
    hole = [] if door is None else [(door - .42, 0, door + .42, 2.05)]
    panel(m, "smooth", [(a, 0), (b, 0), (b, high), (a, high)], hole, deep, 4, tint=wall)
    m.quads("smooth", [[(a, 0, 0), (a, deep, 0), (a, deep, high), (a, 0, high)], [(b, deep, 0), (b, 0, 0), (b, 0, high), (b, deep, high)]], tint=wall)
    m.quads("smooth", [[(a, deep, high), (b, deep, high), (b, 0, high), (a, 0, high)]], tint=roof)
    m.quads(floor, [[(a, 0, 0), (b, 0, 0), (b, deep, 0), (a, deep, 0)]], tint=ground)
    for p, q in ([(a, b)] if door is None else [(a, door - .46), (door + .46, b)]):
        beam(m, "gloss", (p, deep - .012, .07), (q, deep - .012, .07), .14, .024, up=(0, -1, 0), tint=wood)
    beam(m, "gloss", (a, deep - .012, high - .05), (b, deep - .012, high - .05), .1, .024, up=(0, -1, 0), tint=wood)
    if door is not None:
        passage(m, door, deep, wall, floor, ground, wood)


def passage(m, x, y, wall, floor, ground, wood):
    """What is beyond an open door: a short hall with daylight coming in from one side."""
    a, b, c, d = x - .42, x + .42, x + 1.3, y + 1.5
    m.quads("smooth", [[(a, d, 0), (c, d, 0), (c, d, 2.3), (a, d, 2.3)], [(a, y, 0), (a, d, 0), (a, d, 2.3), (a, y, 2.3)]], tint=wall)
    m.quads(floor, [[(a, y, 0), (c, y, 0), (c, d, 0), (a, d, 0)]], tint=ground)
    m.quads("set_day", [[(c, d, .2), (c, y, .2), (c, y, 2.2), (c, d, 2.2)]], tint="white")
    edging(m, x, y, 0, .84, 2.05, wood), frame(m, x + .1, 1.55, .3, .36, d)


def edging(m, x, y, z, wide, high, wood="white", t=.08):
    """A casing round something in the back wall."""
    a, b, c, d = x - wide / 2 - t / 2, x + wide / 2 + t / 2, z - t / 2, z + high + t / 2
    for p, q, out in (((a, c), (a, d), .02), ((b, c), (b, d), .02), ((a - t / 2, d), (b + t / 2, d), .025), ((a - t / 2, c), (b + t / 2, c), .025)):
        beam(m, "gloss", (p[0], y - out, p[1]), (q[0], y - out, q[1]), t, .03, up=(0, -1, 0), tint=wood)


def far_window(m, x, y=BACK, z=.9, wide=.8, high=1.1):
    """Daylight at the other side of the house, through a blind."""
    sheet(m, "set_tube", x - wide / 2, x + wide / 2, z, z + high, y - .01, "white")
    edging(m, x, y, z, wide, high)
    for c in np.arange(z + high * .5, z + high, .05):
        beam(m, "plastic", (x - wide / 2, y - .06, c), (x + wide / 2, y - .06, c), .036, .003, up=(0, -1, 0), bevel=0, tint="bone")
    beam(m, "gloss", (x, y - .03, z), (x, y - .03, z + high), .04, .03, up=(0, -1, 0), tint="white")


def plant(m, x, y, z, size=.5, tint="green", blades=17, pot="terracotta", rise=1., wide=.09):
    """Blades arching out of a pot."""
    r = size * .2
    lathe(m, "smooth", [(r * .7, 0), (r, r * 1.5), (r * 1.1, r * 1.5), (r * 1.1, r * 1.8), (r * .95, r * 1.8), (r * .9, r * 1.6), (0, r * 1.6)], x, y, z, 18, tint=pot)
    t = np.linspace(0, 1, 8)
    for k in range(blades):
        a, reach, tall = k * 2.4 + m.rnd(0, .5), size * m.rnd(.35, .8), size * m.rnd(.6, 1.1) * rise
        line = np.stack([t ** 1.3 * reach * math.cos(a), t ** 1.3 * reach * math.sin(a), r * 1.6 + tall * (1.5 * t - .9 * t ** 2.4)], -1) + (x, y, z)
        side = np.array([-math.sin(a), math.cos(a), .25]) * (size * wide * np.sin(np.pi * (t * .9 + .08)) ** .7)[:, None]
        m.grid("gloss", np.stack([line - side, line, line + side * (1, 1, -1)], 1), tint=tint, vary=.16)


def strips(m, xs, ys, z):
    """Lights let into a ceiling."""
    m.quads("set_tube", [[(x - .55, y + .15, z), (x + .55, y + .15, z), (x + .55, y - .15, z), (x - .55, y - .15, z)] for x in xs for y in ys], tint="white")


# taking the pictures ------------------------------------------------------------------------------------------

def light_up(spot, aim, size, power, colour):
    """A lamp that is a glowing board the camera can't see."""
    import bpy
    from mathutils import Vector
    data = bpy.data.lights.new("board", "AREA")
    data.shape, data.size, data.size_y, data.energy, data.color = "RECTANGLE", *size, power, colour
    ob = bpy.data.objects.new("board", data)
    ob.location, ob.rotation_euler, ob.visible_camera = spot, (Vector(aim) - Vector(spot)).to_track_quat("-Z", "Y").to_euler(), False
    bpy.context.scene.collection.objects.link(ob)


def stand(w, h, foot, off, bulbs):
    """Sky above, sunlit street below, a breath of light inside so that no corner is quite black. And the camera, framing the window exactly."""
    import bpy
    mid, warm = (0, 0, foot + h / 2), (1., .68, .36)
    light_up((1.8 * w, -2.4, 3.6), mid, (4.5 * w, 3), 560 * w, (.93, .97, 1.))
    light_up((0, -2.2, -.6), mid, (7 * w, 2.4), 200 * w, (1., .95, .84))
    light_up(*(((0, 1.9, 2.5), (0, 1.9, 0), (2.2, 2.4), 26) if w < 2 else ((0, 3., 2.6), (0, 3., 0), (8, 4.5), 250)), (1., .95, .88))
    for x, y, z, power, *own in bulbs:
        light_up((x, y, z), (x, y, 0), (.12, .12), power, own[0] if own else warm)
    cam = bpy.data.cameras.new("cam")
    cam.sensor_fit, cam.sensor_width, cam.lens, cam.shift_y = "HORIZONTAL", 36, 36 * off / w, (foot + h / 2 - 1.6) / w
    ob = bpy.context.scene.camera = bpy.data.objects.new("cam", cam)
    ob.location, ob.rotation_euler = (0, -off, 1.6), (math.pi / 2, 0, 0)
    bpy.context.scene.collection.objects.link(ob)


def photograph(name, draw, wide, samples=36):
    """Builds a set behind a wall with one window in it, and takes its picture as light."""
    import bpy
    from shop import glb, render
    w, h, foot, off = GLASS[wide]
    m = Model("set_" + name)
    m.bulbs = []
    draw(m)
    x, top = w / 2 + .003, foot + h + .003
    m.quads("smooth", [[(b, 0, c), (a, 0, c), (a, 0, d), (b, 0, d)] for a, b, c, d in ((-9, -x, -1, 5), (x, 9, -1, 5), (-x, x, -1, foot - .003), (-x, x, top, 5))])
    CELLS.mkdir(parents=True, exist_ok=True)
    glb.save(m, CELLS / f"{name}.glb")
    with turn_to_draw():
        render.clear()
        render.bring_in(str(CELLS / f"{name}.glb"))
        render.settings(*SIZE[wide], samples)
        stand(w, h, foot, off, m.bulbs)
        scene = bpy.context.scene
        scene.cycles.max_bounces = scene.cycles.diffuse_bounces = 5
        scene.render.image_settings.file_format, scene.render.image_settings.color_depth = "OPEN_EXR", "16"
        scene.render.filepath = str(CELLS / f"{name}.exr")
        bpy.ops.render.render(write_still=True)


def negative(name, draw, wide):
    """A set's picture in light, rows from the top down. Taken now if there is none, or if the file that draws it has changed since."""
    import bpy
    path, (w, h) = CELLS / f"{name}.exr", SIZE[wide]
    if not path.exists() or path.stat().st_mtime < pathlib.Path(draw.__code__.co_filename).stat().st_mtime:
        photograph(name, draw, wide)
    img = bpy.data.images.load(str(path), check_existing=False)
    out = np.empty(w * h * 4, np.float32)
    img.pixels.foreach_get(out)
    return out.reshape(h, w, 4)[::-1, :, :3]


def develop(a, dice):
    """How bright it comes out: dim rooms lifted a little, the brightest things held back, a breath of green from the glass, dust in the corners."""
    a = a * .25
    a = a * np.clip(.05 / np.median(a @ (.2126, .7152, .0722)), 1, 1.6)
    a = np.where(a < .34, a, .34 + .24 * (1 - np.exp(-(a - .34) / .24))) * (.97, 1., .98)
    dust = haze(*a.shape[:2], dice)[..., None]
    return a * (1 - dust) + dust * (.30, .29, .26)


def haze(h, w, dice):
    """Where a pane is dusty, 0 to about .1: in the corners and along the foot, cloudy elsewhere."""
    from scipy.ndimage import gaussian_filter
    y, x = np.mgrid[0:1:h * 1j, 0:1:w * 1j]
    cloud = gaussian_filter(dice.normal(0, 1, (h, w)), (h / 24, w / 16), mode="wrap")
    edge = np.maximum(np.abs(x - .5) * 2, np.maximum(1 - y * 1.25, y * 1.02)) ** 9
    return np.clip(.012 + .055 * edge + .004 * cloud / cloud.std(), 0, .12)


def smears(h, w, dice):
    """Where a cloth has been over the glass: soft slanting strokes, 0 to about 2, in some places and not in others."""
    from scipy.ndimage import gaussian_filter
    strokes, where = gaussian_filter(dice.normal(0, 1, (h, w)), (1.5, 24), mode="wrap"), gaussian_filter(dice.normal(0, 1, (h, w)), (h / 7, w / 5), mode="wrap")
    strokes = np.stack([np.roll(c, int(k * .4)) for k, c in enumerate(strokes.T)], 1)
    return np.clip(strokes / strokes.std(), 0, 2) * np.clip(where / where.std() + .3, 0, 1)


def album(sets, seed):
    """Colour, normal and gloss of a page of 4096 x 2048 with these on it, each given as (name, function, wide or not, left, top). The gloss and the
    faint waves of old glass come with it."""
    from scipy.ndimage import gaussian_filter
    dice = np.random.default_rng(seed)
    c, n, o = np.zeros((2048, 4096, 3), np.float32), np.zeros((512, 1024, 3), np.float32) + (.5, .5, 1.), np.ones((512, 1024, 3), np.float32) * (1, .07, 0)
    for name, draw, wide, x, y in sets:
        a = develop(negative(name, draw, wide), dice)
        h, w = a.shape[:2]
        c[y:y + h, x:x + w] = a
        small, here = (h // 4, w // 4), (slice(y // 4, (y + h) // 4), slice(x // 4, (x + w) // 4))
        o[(*here, 1)] = np.clip(.055 + .4 * haze(*small, dice) + .007 * smears(*small, dice), .05, .11)
        wave = gaussian_filter(dice.normal(0, 1, small), (26, 15), mode="nearest")
        slope = np.stack([-np.gradient(wave, axis=1), np.gradient(wave, axis=0)], -1)
        n[here][..., :2] = .5 + .012 * slope / slope.std()
    return eye(c), n, o
