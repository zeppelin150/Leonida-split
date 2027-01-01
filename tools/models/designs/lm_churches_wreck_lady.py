"""The lady from the bow of the Ana Bolena: a figurehead of painted pine, leaning out from the front of the Wreckers' Lookout as she leaned out over the sea."""
import numpy as np

from shop.colour import tint as light
from shop.mesh import net_normals, unit
from shop.solids import beam, box, lathe, rod, sweep

GOWN, GILT, SKIN, HAIR, PINE = "#84372d", "#b48a3e", "#c69a78", "#4a3324", "#a58f6c"
BODY = np.array([(0, .07, .07, .02), (.1, .13, .12, .01), (.3, .2, .17, -.05), (.52, .215, .18, -.12), (.7, .195, .16, -.19), (.84, .165, .135, -.245), (.93, .12, .1, -.285), (1.0, .125, .105, -.315),
                 (1.1, .165, .145, -.36), (1.17, .18, .125, -.365), (1.24, .185, .09, -.355), (1.285, .15, .07, -.35), (1.32, .07, .055, -.355), (1.36, .05, .05, -.365), (1.42, .05, .05, -.375)])     # height, half width, half depth, how far out


def lady(m):
    """Her back is at y = 0, she looks to -y. 1.75 high, 1,500 triangles."""
    _body(m)
    _head(m)
    _arms(m)
    _scrolls(m)
    for z, out in ((.34, .1), (.86, .24)):                                                      # two bolts hold what was once held by a whole ship
        beam(m, "iron", (0, .2, z), (0, -out, z), .05, .05, bevel=0, tint="#3a322b")


def _body(m, seg=28, rows=30):
    """A gown in deep folds that runs out below into the scroll, a gilded belt, bare shoulders."""
    z = np.linspace(0, BODY[-1, 0], rows)[:, None]
    wide, deep, out = (np.interp(z, BODY[:, 0], BODY[:, k]) for k in (1, 2, 3))
    a = np.linspace(np.pi / 2, 2.5 * np.pi, seg + 1)[None]
    fold = np.clip((.92 - z) / .7, 0, 1) * np.clip(z / .12, 0, 1)
    wave = 1 + fold * (.1 * np.cos(a * 8 + 5 * z) + .05 * np.cos(a * 5 - 6 * z))
    bust = .05 * np.exp(-((z - 1.1) / .055) ** 2) * np.exp(-((np.abs(np.cos(a)) - .48) / .26) ** 2) * (np.sin(a) < 0)
    p = np.stack([wide * np.cos(a) * wave, deep * np.sin(a) * wave + out - bust, np.repeat(z, seg + 1, 1)], -1)
    edge = 1.15 + .05 * np.abs(np.cos(a)) + .03 * np.sin(a)
    tone = np.where((z > edge)[..., None], light(SKIN), np.where(((z > .9) & (z < .97))[..., None], light(GILT), light(GOWN)))
    tone = tone * np.clip(1 + .9 * (wave[..., None] - 1), .7, 1.15)                              # the brush never got to the bottom of the folds
    x, y, v = np.moveaxis(p, -1, 0)
    bare = np.sin(x * 31 + v * 9) + np.sin(v * 23 - y * 37 + 1) + .8 * np.sin(x * 57 + y * 41 + v * 47) > 1.75             # and here it is gone altogether
    tone = np.where(bare[..., None], .5 * tone + .5 * light(PINE), tone)
    n = net_normals(p)
    n[:, 0] = n[:, -1] = unit(n[:, 0] + n[:, -1])
    m.grid("paint", p, n, tint=tone.reshape(-1, 3))


def _head(m):
    """Chin up, eyes on the horizon, a band of gilt in hair that blows back."""
    with m.at(0, -.395, 1.5, tip=8):
        lathe(m, "paint", [(0, -.125), (.035, -.118), (.07, -.07), (.084, 0), (.08, .06), (.05, .105), (0, .12)], seg=14, limit=90, tint=SKIN)
        beam(m, "paint", (0, -.078, .018), (0, -.096, -.03), .018, .02, bevel=0, tint=SKIN)
        box(m, "paint", (-.024, -.0815, -.066), (.024, -.06, -.054), bevel=.004, tint="#a8392e")
        for s in (-1, 1):
            box(m, "paint", (s * .032 - .014, -.0835, .004), (s * .032 + .014, -.06, .016), bevel=.003, tint="#2c2724")
            box(m, "paint", (s * .032 - .018, -.0815, .03), (s * .032 + .018, -.06, .037), bevel=0, tint=HAIR)
        lathe(m, "paint", [(.089, .035), (.095, .05), (.09, .066)], seg=14, limit=90, tint=GILT)
    with m.at(0, -.35, 1.53, tip=-20):
        lathe(m, "paint", [(0, -.15), (.06, -.13), (.1, -.05), (.1, .03), (.075, .09), (0, .115)], seg=12, limit=90, tint=HAIR)
    for x, far, r in ((-.06, .1, .05), (.06, .13, .05), (0, .16, .06)):
        rod(m, "paint", (x, -.3, 1.5), (x * 2.2, -.3 + far, 1.3), r, 7, taper=.8, tint=HAIR), rod(m, "paint", (x * 2.2, -.3 + far, 1.31), (x * 2.6, -.3 + far * 1.3, 1.08), r * .8, 7, taper=.3, tint=HAIR)


def _arms(m):
    """One hand on her heart. The other arm stayed on the reef, and nobody has dared to carve her a new one."""
    shoulder, elbow, hand = (.18, -.355, 1.215), (.265, -.33, .965), (.05, -.5, 1.07)
    rod(m, "paint", shoulder, elbow, .05, 8, taper=.8, tint=SKIN), rod(m, "paint", elbow, hand, .041, 8, taper=.65, tint=SKIN)
    lathe(m, "paint", [(0, -.04), (.036, -.02), (.036, .02), (0, .04)], *elbow, 8, limit=90, tint=SKIN), lathe(m, "paint", [(0, -.05), (.035, -.02), (.03, .03), (0, .06)], *hand, 7, limit=90, tint=SKIN)
    lathe(m, "paint", [(0, -.055), (.052, -.02), (.052, .02), (0, .05)], *shoulder, 8, limit=90, tint=SKIN), lathe(m, "paint", [(0, -.055), (.052, -.02), (.052, .02), (0, .05)], -.18, -.355, 1.215, 8, limit=90, tint=SKIN)
    rod(m, "paint", (-.18, -.355, 1.215), (-.25, -.345, 1.03), .05, 8, taper=.86, tint=SKIN), rod(m, "bare", (-.248, -.345, 1.034), (-.268, -.342, .985), .038, 6, taper=.5, tint=PINE)


def _scrolls(m):
    """Gilded volutes at either side of her feet, and the block of the stem she was sawn off with."""
    t = np.linspace(0, 1, 20)
    for s in (-1, 1):
        r, a = .17 * (1 - .78 * t), 2.9 * np.pi * t + 1.9
        line = [(s * .13, -.06 - q * np.cos(b), .06 - q * np.sin(b)) for q, b in zip(r, a)]
        sweep(m, "paint", [(-.028, -.045), (.028, -.045), (.028, .045), (-.028, .045)], line, up=(1, 0, 0), smooth=True, caps="all", tint=GILT)
    box(m, "bare", (-.1, -.12, -.16), (.1, .16, .2), bevel=.02, tint=PINE)
    box(m, "bare", (-.16, .1, -.26), (.16, .17, 1.2), bevel=.012, tint=PINE)
