"""The firing line of Merryweather's range: a long tin roof on timber posts, six benches, and the brass that nobody sweeps up. Shooters come in from -y and
look out to +y; the soldiers' places behind the benches stay empty, and so does all that stood open before."""
import numpy as np

from parts import cloth, furniture_light, household, household_more, lamps, props, yard_more
from parts.signs_more import chalkboard
from shop.letters import flat, lay, moved
from shop.order import model
from shop.solids import beam, box, lathe, post, rod, tube

from . import base_bits as bits
from .base_bits import DULL, FIRE, PALE, STEEL, WARN
from .base_range import LANES

W, D, FLOOR = 18., 3., .08
POSTS, LINE = [-17.8 + 35.6 * k / 6 for k in range(7)], 2.8          # where the posts stand along x, and how far before and behind the middle
BACK, FRONT = (-3.4, 3.35), (3.5, 4.05)          # the roof's two long edges: y, z
RISE = (FRONT[1] - BACK[1]) / (FRONT[0] - BACK[0])
TIMBER, OLD = "#fbf5ea", "#e9e1d2"

BOARD, PAINTED = "#6f7a60", "#d5c8a8"          # the boards, and the posts and braces, which are buff like everything the firm owns


@model("cayo_mw_range_shelter_01", dirt=.9)
def shelter(m, n):
    """Six lanes, number one at the left of the man who shoots."""
    ground(m), bones(m), tin(m)
    for k, x in enumerate(LANES):
        bench(m, x), lane(m, x, k + 1)
    on_the_benches(m), muffs(m), boards(m), behind_the_line(m), brass(m)


def under(y):
    """How high the underside of the roof's timbers is at y."""
    return BACK[1] + (y - BACK[0]) * RISE


# the shelter --------------------------------------------------------------------------------------------------

def ground(m):
    """A slab, a yellow line that nobody may cross while the lamp is red, and the sand that is carried in and blown in."""
    box(m, "concrete", (-W, -D, -.4), (W, D, FLOOR), .012, 1.8, hide="b", tint="#b3aea1")
    for a, b in ((-17.9, -6.2), (-5.9, 7.8), (8.1, 17.9)):
        box(m, "gloss", (a, 1.16, FLOOR - .01), (b, 1.28, FLOOR + .003), 0, hide="b", tint=WARN)
    with m.along((-W, -D), (W, -D)):
        bits.drift(m, 1., 9., .07, .5, 0, 0.), bits.drift(m, 14., 23., .06, .55, 0, 0.), bits.drift(m, 27., 35., .08, .6, 0, 0.)


def bones(m):
    """Posts as thick as a thigh in steel shoes, beams along the top, braces, rafters."""
    for x in POSTS:
        for y in (-LINE, LINE):
            top = under(y) - .22
            post(m, "gloss", x, y, FLOOR, top, .2, tint=PAINTED, bevel=0, end="none")
            box(m, "steel", (x - .12, y - .12, FLOOR), (x + .12, y + .12, FLOOR + .22), 0, 2., hide="b", tint=STEEL)
            box(m, "gloss", (x - .104, y - .104, FLOOR + .22), (x + .104, y + .104, 1.1), 0, hide="tb", tint=DULL), box(m, "gloss", (x - .104, y - .104, 1.1), (x + .104, y + .104, 1.22), 0, hide="tb", tint=WARN)
            for s in (-1, 1):
                for z in (.08, .16):
                    rod(m, "iron", (x + s * .12, y, FLOOR + z), (x + s * .135, y, FLOOR + z), .016, 5, end="e", tint="#8b857a")
                if abs(x + s) < 17.8:
                    beam(m, "gloss", (x + s * .08, y, top - .62), (x + s * .68, y, top + .02), .09, .09, None, 0, tint=PAINTED)
        beam(m, "bare", (x, -3.25, under(-3.25) - .06), (x, 3.35, under(3.35) - .06), .1, .16, None, 0, tint=TIMBER)
    for y in (-LINE, LINE):
        for a, b in zip(POSTS, POSTS[1:]):
            beam(m, "bare", (a - .1 * (a < -17), y, under(y) - .2), (b + .1 * (b > 17), y, under(y) - .2), .14, .18, (0, 0, 1), 0, 2., tint=m.pick((TIMBER, OLD)))
    for x in np.linspace(-16., 16., 12):
        beam(m, "bare", (x, -3.25, under(-3.25) - .03), (x, 3.35, under(3.35) - .03), .05, .1, None, 0, tint=OLD)


def tin(m):
    """One fall of rippled sheets towards the back, hardly two of one colour; every sixth lets light in."""
    (y0, z0), (y1, z1), wide = BACK, FRONT, .838
    for k in range(round((2 * W + .8) / wide)):
        clear, x = k % 6 == 3, -W - .4 + k * wide
        sheet(m, x, 0., .5 if clear else 1., False)
        if clear:
            sheet(m, x, .5, 1., True)
    for x in (-W - .4, W + .4):
        beam(m, "bare", (x, y0, z0 + .005), (x, y1, z1 + .005), .03, .16, None, 0, 2., tint=OLD)
    for y, z in (BACK, FRONT):
        beam(m, "bare", (-W - .4, y, z - .015), (W + .4, y, z - .015), .03, .2, (0, 0, 1), 0, 2., tint=OLD)
    for y in (-2.9, -1.2, .5, 2.2, 3.2):          # laths that the sheets are nailed to
        beam(m, "bare", (-W - .38, y, under(y) + .015), (W + .38, y, under(y) + .015), .06, .05, (0, 0, 1), 0, 2., tint=OLD)


def sheet(m, x, a, b, clear):
    """One rippled sheet from a to b of the way up; a clear one is milky. They meet edge to edge: a real lap would show its open side from below."""
    (y0, z0), (y1, z1), wave = BACK, FRONT, .838 / 6
    xs = np.linspace(x, x + 6 * wave, 19)
    ripple = .016 * np.cos((xs - x) / wave * 2 * np.pi) + .06
    net = [np.stack([xs, np.full(19, y0 + (y1 - y0) * t), z0 + (z1 - z0) * t + ripple], -1) for t in (a, b)]
    if clear:
        return m.both("milky", net, tint="#dfe3d2", under="#eef0e2", thick=.0003, fade=.75)
    m.both("seam", net, tint=m.pick(("#a9ada0", "#b3b6a8", "#a2a79b", "#aeb0a4", "#b9a892")), under="#a5a89c", thick=.0003)


def bench(m, x):
    """A shooter's bench at the stand-in's place and height: two planks' width of old timber on a frame, its edge rubbed black."""
    for k in range(3):
        box(m, "bare", (x - .9, 1.5 + .268 * k, .88), (x + .9, 1.5 + .268 * k + .26, .95), .01, 1.5, tint=m.pick(("#f6eddc", "#eadfcb", "#fffaf0")))
    for s in (-1, 1):
        for y in (1.58, 2.2):
            post(m, "bare", x + s * .78, y, FLOOR, .88, .09, tint=OLD, bevel=.006, end="none")
        beam(m, "bare", (x + s * .78, 1.53, .82), (x + s * .78, 2.27, .82), .05, .1, None, 0, tint=OLD)
        beam(m, "bare", (x + s * .78, 2.2, .2), (x + s * .2, 2.2, .84), .05, .08, None, 0, tint=OLD)
    beam(m, "bare", (x - .83, 2.27, .34), (x + .83, 2.27, .34), .045, .1, (0, 0, 1), 0, tint=OLD)


def lane(m, x, n):
    """The number: over the lane on a board that hangs from the beam, and once more on the floor for those who look at their boots."""
    with m.at(x, LINE - .12, 3.13):
        box(m, "gloss", (-.36, -.02, -.24), (.36, .02, .24), .005, 2., tint="#e9e5d8")
        for turn in (0, 180):
            with m.at(turn=turn):
                bits.lettered(m, str(n), 0, 0, (.5, .36), "#2c2f2a", "stencil", -.024)
        for s in (-1, 1):
            rod(m, "iron", (s * .28, 0, .22), (s * .28, 0, .36), .008, 4)
    with m.at(x, .0, FLOOR + .004, tip=-90):
        flat(m, "gloss", [(PALE, moved(lay(str(n), "stencil", fit=(.6, .7)), 0, -.75))], 0)


# what lies about ----------------------------------------------------------------------------------------------

def on_the_benches(m):
    """A sandbag to rest on at each, and what each shooter is like: tidy, thirsty, blind, gone."""
    for k, x in enumerate(LANES):
        cloth.sack(m, x + m.rnd(-.2, .2), 2.05, .95, .46, .22, .13, m.rnd(-12, 12), tint="#a99a74", plain=True)
    props.prop(m, "ammo_box", -15.6, 1.72, .95, 12), props.prop(m, "ammo_box", -8.35, 1.8, .95, 80), props.prop(m, "ammo_box", -8.5, 1.78, .95, 92, light=True)
    props.prop(m, "ammo_box", 9.62, 1.75, .95, -20, light=True)
    with m.at(3.55, 1.95, .95, size=.42):
        household_more.telescope(m, tint="#4a5045", grip="#2c2f2b", aim=0, high=1.)
    with m.at(14.45, 1.85, .95):
        lathe(m, "plastic", [(0, 0), (.14, 0), (.15, .02), (.15, .3), (.14, .32)], seg=14, limit=40, tint="#d4692a")
        lathe(m, "plastic", [(.14, .32), (.155, .33), (.15, .39), (0, .4)], seg=14, limit=40, tint=PALE)
        box(m, "plastic", (-.02, -.2, .05), (.02, -.14, .09), .004, tint=PALE)
    for x, y in ((14.8, 1.7), (14.9, 1.9), (-2.4, 1.75), (9.4, 2.16)):
        lathe(m, "paint", [(0, 0), (.025, 0), (.036, .09), (.032, .09), (.022, .008)], x, y, .95, 8, tint="#e8e4d8")
    for x in (-3., 15.):
        furniture_light.stool(m, x, .85, FLOOR, .62, tint=DULL)
    props.prop(m, "crate_army", -3.1, 1.88, FLOOR, 4, light=True), props.prop(m, "crate_army", 15.1, 1.86, FLOOR, 86, light=True)
    yard_more.drum(m, 6., 2.3, FLOOR, "#7d3527", fill="empty", rusty=.5)
    household.pail(m, -11.9, 2.35, FLOOR, tint=WARN)


def muff(m, x, y, z, tint, turn=0.):
    """Ear defenders: two cups, two cushions, a sprung band. They hang by the band."""
    with m.at(x, y, z, turn=turn):
        arch = [(.078 * np.cos(a), 0, -.09 + .1 * np.sin(a)) for a in np.linspace(0, np.pi, 8)]
        tube(m, "plastic", [(.08, 0, -.15), *arch, (-.08, 0, -.15)], .007, 4, tint="#22241f")
        for s in (-1, 1):
            with m.at(s * .083, 0, -.17, lean=s * 90):
                lathe(m, "plastic", [(.03, .035), (.042, .02), (.044, 0)][::-1], seg=7, limit=70, tint=tint), lathe(m, "plastic", [(0, .035), (.03, .035)][::-1], seg=7, tint=tint)
                lathe(m, "foam", [(.044, 0), (.043, -.018), (0, -.02)][::-1], seg=7, limit=70, tint="#2b2d2a")


def muffs(m):
    """A row of hooks by every second post, and one hook that is always empty."""
    for x in POSTS[1:6:2] + [POSTS[2]]:
        with m.at(x, LINE - .1, 1.62):
            box(m, "gloss", (-.42, -.03, -.05), (.42, 0, .05), .005, 2., tint=BOARD)
            for k in range(4):
                hook = -.32 + .213 * k
                tube(m, "iron", [(hook, -.02, .02), (hook, -.07, 0), (hook, -.1, .035)], .006, 4, tint="#8f948e")
                if m.chance(.78):
                    muff(m, hook, -.075, -.0, m.pick((WARN, WARN, "#a93a2b", "#5d6b52", "#3c5a78")))


def boards(m):
    """Rules, results and a lamp: hung between the posts at the back, above the heads of those who walk in."""
    with m.at(0, -LINE - .16, 0):
        for s in (-1, 1):
            beam(m, "steel", (s * 2.1, 0, 2.3), (s * 2.1, 0, 3.05), .04, .04, (0, 1, 0), 0, tint=STEEL)
        with m.at(0, -.03, 2.72):
            bits.unit_board(m, "MERRYWEATHER", "SMALL ARMS RANGE   BIG ARMS BY APPOINTMENT", 4.5, .78)
            with m.at(turn=180):          # what the line sees of it
                box(m, "gloss", (-2.2, -.004, -.35), (2.2, .0, .35), 0, 2., hide="f", tint="#e9e5d8")
                bits.lettered(m, "NOBODY LEAVES WITHOUT THEIR BRASS", 0, .0, (3.9, .2), "#33372f", y=-.0065)
    with m.at(3., LINE + .02, 3.18, turn=180):          # for those who come from the wrong side
        bits.placard(m, [("IF YOU CAN READ THIS", "army", FIRE, 0, .1, 2.5, .17), ("YOU ARE A TARGET", "army", "#33372f", 0, -.11, 2.5, .2)], 0, 0, 2.8, .56)
        box(m, "steel", (-1.42, -.008, -.3), (1.42, .012, .3), 0, tint=STEEL)
    with m.at(POSTS[4] + 1.25, -LINE, 1.72):
        box(m, "gloss", (-.95, 0, -.62), (.95, .03, .62), .005, 2., tint=BOARD), box(m, "gloss", (-.9, .03, -.57), (.9, .034, .57), 0, 2., hide="k", tint="#e9e5d8")
        for s in (-1, 1):
            post(m, "bare", s * .86, .07, -1.64, .7, .08, tint=OLD, bevel=.006)
        bits.placard(m, [("RANGE RULES", "army", FIRE, 0, .42, 1.3, .15), ("1 ALL WEAPONS ARE LOADED", "plain", "#33372f", 0, .22, 1.56, .1), ("2 SO IS THE INSTRUCTOR", "plain", "#33372f", 0, .05, 1.56, .1),
                         ("3 POINT AWAY FROM PAYROLL", "plain", "#33372f", 0, -.12, 1.56, .1), ("4 BRASS IS COMPANY PROPERTY", "plain", "#33372f", 0, -.29, 1.56, .1), ("5 SO ARE YOU", "plain", FIRE, 0, -.46, 1.56, .1)], 0, 0, 1.78, 1.14)
    with m.at(POSTS[2] - 1.25, -LINE, 1.72):
        for s in (-1, 1):
            post(m, "bare", s * .66, .07, -1.64, .74, .08, tint=OLD, bevel=.006)
        box(m, "gloss", (-.72, .0, -.66), (.72, .03, .66), .005, 2., tint=BOARD), box(m, "gloss", (-.61, .03, -.6), (.61, .034, .6), 0, 2., hide="k", tint="#e9e5d8")
        chalkboard(m, (("BEST OF THE MONTH", "butter"), ("LANE 1 | 94", "chalk"), ("LANE 2 | 91", "chalk"), ("LANE 5 | 40", "chalk"), ("LANE 6 | THE GULL", "#d98d7c")), 0, 0, 1.3, 1.16, -.004)


def behind_the_line(m):
    """Light, a horn, a red lamp, first aid on a post, brooms that stay clean."""
    for x in (-12., -3., 6., 15.):
        lamps.tube_light(m, x, .3, under(.3) - .1)
    with m.at(POSTS[3], LINE + .1, 2.55, turn=180):
        box(m, "steel", (-.1, -.05, -.1), (.1, 0, .1), .005, tint=STEEL), rod(m, "steel", (0, -.05, 0), (0, -.16, 0), .02, 6, tint=STEEL)
        with m.at(0, -.16, 0, tip=90):
            lathe(m, "gloss", [(.03, 0), (.045, .1), (.09, .18), (.16, .24)], seg=12, limit=50, tint=PALE), lathe(m, "gloss", [(.155, .238), (.085, .175), (.02, .09)], seg=12, limit=50, tint="#8b8c83")
    with m.at(POSTS[5], -LINE - .1, 1.55):
        box(m, "gloss", (-.17, -.12, -.2), (.17, 0, .2), .008, tint="#e6e3d6")
        flat(m, "gloss", [("#3f7d52", [[np.array([(-.03, -.1), (.03, -.1), (.03, -.03), (.1, -.03), (.1, .03), (.03, .03), (.03, .1), (-.03, .1), (-.03, .03), (-.1, .03), (-.1, -.03), (-.03, -.03)])]])], -.1215)
    for k in range(2):
        household.broom(m, POSTS[1] + .22 + .2 * k, -LINE - .02, FLOOR, turn=180, tip=-4)
    props.prop(m, "crate_army", 11.2, -2.35, FLOOR, 90, light=True), props.prop(m, "crate_army", 11.24, -2.35, FLOOR + .3, 84, light=True), props.prop(m, "crate_army", 12.1, -2.4, FLOOR, 3, light=True)
    furniture_light.bench(m, -12., -2.35, FLOOR, 1.9, 0, tint=DULL, back=False), furniture_light.bench(m, 15., -2.35, FLOOR, 1.9, 0, tint=DULL, back=False)


def brass(m):
    """Cartridge cases: thick beside the shooters' right feet, a few everywhere, a swept heap beside the drum that they should be in."""
    spots = [(x + .75 + m.dice.normal(0, .5), 1.0 + m.dice.normal(0, .42)) for x in LANES for _ in range(14)]
    spots += [(6.45 + m.dice.normal(0, .16), 1.95 + m.dice.normal(0, .14)) for _ in range(34)]
    for x, y in spots:
        if abs(y) < 2.9 and abs(x) < 17.8:
            a, long = m.rnd(0, 6.3), m.rnd(.045, .06)
            dx, dy = long * np.cos(a), long * np.sin(a)
            rod(m, "brass", (x, y, FLOOR + .009), (x + dx, y + dy, FLOOR + .009), .0085, 4, tint="#e0b765")
