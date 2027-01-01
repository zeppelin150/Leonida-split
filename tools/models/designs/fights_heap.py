"""What a street is shut with when there is no time: doors, mattresses, a wall of hollow blocks laid by someone who never learnt it, stones out of the
kerb, a sheet of tin."""
import numpy as np

from parts import cloth
from parts.steel_more import sheeting
from parts.wear import band, patches
from shop.letters import flat, lay, moved
from shop.mesh import Model
from shop.outline import oblong
from shop.solids import beam, box, lathe, plate, tube


def leaf(m, words=None, wide=.84, high=1.95, tint="#5d8f8a", ink="#a8332b", panels=True, age=.5, font="marker", size=(.66, .5), at=.5):
    """A house door in a wall's frame, standing on its foot at x = 0: two panels, a knob that is still there, hinges that tore out, words painted over it."""
    w = wide / 2
    box(m, "paint", (-w, -.02, 0), (w, .02, high), .004, tint=tint)
    for z0, z1 in ((.18, .82), (1.0, high - .16)) if panels else ():
        for s, y in ((-1, -.02), (1, .02)):
            box(m, "paint", (-w + .14, min(y, y + s * .012), z0), (w - .14, max(y, y + s * .012), z1), .008, tint=tint, vary=.05)
    for x in (-w + .01, w - .11) if panels else ():
        for y in (-.021,):
            box(m, "paint", (x, y - .01, .0), (x + .1, y, high), .003, tint=tint, vary=.05)
    patches(m, "chips", -w + .02, w - .02, .02, high - .02, age, y=-.0325, cut=.35, low=.6)
    for z in (.3, high - .3):
        box(m, "iron", (-w - .012, -.03, z), (-w + .03, .0, z + .09), 0, tint="#8b6a50")
    with m.at(w - .07, -.03, .95), m.at(tip=90):
        lathe(m, "chrome", [(.03, 0), (.03, .006), (.012, .01), (.012, .035), (.028, .045), (.03, .06), (.018, .075), (0, .078)], seg=9, limit=60, tint="#a78d55")
    if words:
        painted(m, words, 0, high * at, size, ink, font, -.0345)


def painted(m, words, x, z, size, ink="#a8332b", font="marker", y=-.004, turn=None, runs=3):
    """Words put on with a house brush, some of whose paint ran."""
    shape = moved(lay(words, font, fit=size), x, z, m.rnd(-2.5, 2.5) if turn is None else turn)
    flat(m, "gloss", [(ink, shape)], y)
    low = np.concatenate([q for word in shape for q in word])
    for _ in range(runs):
        q = low[int(m.rnd(0, len(low)))]
        far = m.rnd(.05, .16)
        m.quads("gloss", [[(q[0] - .005, y, q[1] - far), (q[0] + .005, y, q[1] - far), (q[0] + .006, y, q[1] + .01), (q[0] - .006, y, q[1] + .01)]], tint=ink)


def mattress(m, wide=1.35, long=1.85, thick=.17, kind="plain", tint="#d9cfb9", second="#7f97a8", slump=.12):
    """A mattress on its edge in a wall's frame, x along it, standing on z = 0 and sagging at its upper corners. 800 triangles."""
    x, z = np.linspace(-long / 2, long / 2, 19), np.linspace(0, wide, 9)
    u, v = np.meshgrid(x, z)
    edge = np.minimum(1, 6 * np.minimum(.5 - np.abs(u / long), .5 - np.abs(v / wide - .5)))
    high = v - slump * (v / wide) ** 2 * (np.abs(u) / (long / 2)) ** 2.5
    lean = .1 * (v / wide) ** 2 * np.sin(u * 2.3)
    tuft = .014 * np.cos(u * 14) * np.cos(v * 14)
    for s in (-1, 1):
        y = lean + s * (thick * (.28 + .22 * np.sqrt(edge)) + tuft)
        net = np.stack([u, y, high], -1)
        cloth.sheet(m, net[::-1] if s < 0 else net[::-1, ::-1], kind, tint, second, stripes="down")
    rim = np.concatenate([np.stack([u[k], lean[k], high[k]], -1)[::d] for k, d in ((0, 1), (-1, -1))])
    tube(m, "canvas", np.concatenate([rim, rim[:1]]), thick * .29, 6, tint=tint)


def kits(m, n=3):
    """A few hollow blocks that differ in colour, for m.place."""
    ready = []
    for k in range(n):
        kit = Model("block", k + 3)
        holes = [oblong(.13, .08, s * .085, 0) for s in (-1, 1)]
        with kit.at(z=.19, tip=-90):
            plate(kit, "cement", oblong(.39, .14), .19, holes=holes, y=0, tint=("#dcd9d2", "#cbc8c0", "#e6e2d9")[k % 3], back=True)
        ready.append(kit)
    return ready


def blockwork(m, long, tops, slots=(), step=.4, course=.2):
    """A wall of hollow blocks along x from 0, its back at +y: tops(x) is how high it goes, slots are (x, course) left out to shoot through. Mortar is squeezed
    out of the joints, as nobody struck them off."""
    ready, places, n = kits(m), [[], [], []], int(max(tops(np.linspace(0, long, 50))) / course)
    def stands(x, j):
        inside = -.01 <= x - .5 * step and x + .5 * step <= long + .01 and (j + 1) * course <= tops(np.array([x]))[0] + .03
        return inside and not any(abs(x - a) < .5 * step and j == c for a, c in slots)

    for j in range(n):
        for x in (np.arange(-1, int(long / step) + 1) + .5 + .5 * (j % 2)) * step:
            if not stands(x, j):
                continue
            places[int(m.rnd(0, 2.99))].append((x + m.rnd(-.008, .008), m.rnd(-.01, .01), j * course, m.rnd(-1.5, 1.5)))
            if j:
                blob = [(x - .19, m.rnd(-.074, -.07), j * course - .005), (x - .05, m.rnd(-.082, -.074), j * course - m.rnd(.0, .02)), (x + .08, -.075, j * course - .004), (x + .19, -.073, j * course - .006)]
                tube(m, "cement", blob, .012, 5, tint="#f4f1ea")
    for kit, where in zip(ready, places):
        if where:
            m.place(kit, where, vary=.06)


def stones(m, spots, high=.16, wide=.18):
    """Kerbstones thrown on each other, painted yellow and white by the town: each spot is x, y, z, turn, tip, lean, long."""
    for k, (x, y, z, turn, tip, lean, long) in enumerate(spots):
        with m.at(x, y, z, turn=turn, tip=tip, lean=lean):
            box(m, "concrete", (-long / 2, -wide / 2, 0), (long / 2, wide / 2, high), .018, tint="#a8a297", vary=.06)
            if k % 3 != 2:
                with m.at(0, -wide / 2, 0):
                    patches(m, "chips", -long / 2 + .02, long / 2 - .02, .03, high - .02, .95, y=-.004, cut=.15, low=.8, tint="#c9a23a" if k % 2 else "#dcd6c6")


def tin(m, w=1.9, h=1.55, tint="#9a9c93", kind="wave", words=None, ink="#a8332b", size=None, age=.8, **how):
    """A sheet of roofing on end in a wall's frame, with its edge in the dirt and perhaps a word on it."""
    sheeting(m, -w / 2, w / 2, 0, h, kind, tint=tint, age=age, screws=0, back="ribs", dents=0, **how)
    if words:
        painted(m, words, 0, h * .58, size or (w * .8, h * .45), ink, "marker", -.035)


def lumps(m, spots, tint="#a19b8f"):
    """Broken concrete and stone for throwing, in the order small to large: x, y, size."""
    for x, y, r in spots:
        p = np.array([(np.cos(a) * r * m.rnd(.7, 1.1), np.sin(a) * r * m.rnd(.6, 1.), 0) for a in np.arange(6) * 1.047])
        up = p * m.rnd(.55, .8) + (0, 0, r * m.rnd(.6, 1.)) + np.array([[0, 0, r * m.rnd(-.15, .15)] for _ in range(6)])
        mid = up.mean(0)
        with m.at(x, y, -.01, turn=m.rnd(0, 360)):
            for k in range(6):
                j = (k + 1) % 6
                face = np.array([p[k], p[j], up[j], up[k]])
                n = np.cross(face[1] - face[0], face[3] - face[0])
                m.put("concrete", face, [(0, 1, 2), (0, 2, 3)], np.repeat((n / np.linalg.norm(n))[None], 4, 0), tint=tint, vary=.05)
                top = np.array([up[k], up[j], mid])
                n = np.cross(top[1] - top[0], top[2] - top[0])
                m.put("concrete", top, [(0, 1, 2)], np.repeat((n / np.linalg.norm(n))[None], 3, 0), tint=tint, vary=.05)


def scraps(m, x0, x1, y0, y1, n=14, tints=("#c9b796", "#8a9aa0", "#94604c")):
    """Splinters and shards that lie where something was dragged."""
    for _ in range(n):
        x, y, long, a = m.rnd(x0, x1), m.rnd(y0, y1), m.rnd(.06, .3), m.rnd(0, 3.14)
        q = np.array([np.cos(a), np.sin(a)]) * long / 2
        beam(m, "paint", (x - q[0], y - q[1], .012), (x + q[0], y + q[1], .012), m.rnd(.02, .06), .016, (m.rnd(-.3, .3), 0, 1), 0, tint=m.pick(tints))


def rug(m, tint, x, y, z, turn):
    """A washing machine or a fridge on its back wants something under it: cardboard."""
    with m.at(x, y, z, turn=turn):
        box(m, "bare", (-.6, -.4, 0), (.6, .4, .012), 0, tint=tint)
