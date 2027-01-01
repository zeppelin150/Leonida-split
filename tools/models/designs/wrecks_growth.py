"""What settles on a wreck: corals, sea fans, sponges and weed on whatever wrecks_skin.skin() gave back. They stand where the crust is, in groups, and leave bare metal bare."""
import math

import numpy as np

from parts import gardens
from shop.colour import tint as light
from shop.finish import noise
from shop.mesh import net_cells, net_normals, unit

from .rocks_life import _grow as grow, perches
from .wrecks_skin import crusted, ring_of

BARRELS = ("#8a5a50", "#77604f", "#83704f", "#6b5263", "#857350", "#7a5a46")
HEADS = ("#8a8158", "#7a7048", "#8c7a5c", "#80765e")
BARREL = ((-.2, .01, .3), (-.16, .62, .45), (.06, .82, .6), (.3, 1.0, .85), (.62, 1.06, 1.05), (.96, .96, 1.35), (1., .84, 1.2), (.78, .66, .3), (.35, .01, .08))          # how high, how wide, how light


def joined(faces, clean=.05):
    """Several skins as one rock for perches(), without what is still clean: nothing takes root there."""
    points, cells, first = [], [], 0
    for p, t, grown in faces:
        if len(t):
            points.append(p), cells.append(t[grown[t].mean(1) > -clean] + first)
            first += len(p)
    return np.concatenate(points), np.concatenate(cells), None


def vase(m, at, way, size, tint):
    """Barrel sponges: a big one with its ribs and its dark mouth, and one or two young ones at its foot. 170 triangles, 85 for a young one."""
    way = unit(way)
    a = unit(np.cross(way, (.3, 1, .2)))
    b = np.cross(way, a)
    turn0 = m.rnd(0, math.tau)
    for k in range(m.pick((1, 2, 2, 3))):
        s, big = turn0 + k * 2.1, 1. if k == 0 else m.rnd(.35, .6)
        foot = np.asarray(at) + (a * math.cos(s) + b * math.sin(s)) * size * .5 * (k > 0)
        _barrel(m, foot, way, a, b, size * big, m.rnd(.3, .42), 12 if k == 0 else 6, tint)


def _barrel(m, foot, way, a, b, high, wide, n, tint):
    turn = np.linspace(0, math.tau, n + 1)
    own = np.where(np.arange(n + 1) % 2, 1.1, .9) * ring_of(m, .96, 1.04, n)          # ribs
    lip, lean = ring_of(m, -.05, .02, n), (a * m.rnd(-.2, .2) + b * m.rnd(-.2, .2)) * high
    net = np.array([[foot + way * (h + u * (h > .7)) * high + lean * h * h + (a * math.cos(s) + b * math.sin(s)) * high * wide * r * v for s, v, u in zip(turn, own, lip)] for h, r, _ in BARREL])
    u = np.broadcast_to(np.arange(n + 1) * high * wide * 6.28 / n, net.shape[:2])
    v = np.broadcast_to(np.array([h + .6 * k / 8 for k, (h, _, _) in enumerate(BARREL)])[:, None] * high, net.shape[:2])
    shade = np.array([s for *_, s in BARREL])[:, None] * (.1 + .9 * own ** 3)
    m.grid("karst", net, uv=np.stack([u, v], -1) * 3.5, tint=np.clip(shade.reshape(-1, 1) * np.array(light(tint)) * 1.25, 0, 1))


def head(m, at, way, r, tint):
    """A head of hard coral, lopsided, wider than high. 90 triangles."""
    way = unit(way)
    a = unit(np.cross(way, (.3, 1, .2)))
    b, turn, own = np.cross(way, a), np.linspace(0, math.tau, 12), ring_of(m, .85, 1.12, 11)
    net = np.array([[np.asarray(at) + way * (r * up * (.85 + .2 * w)) + (a * math.cos(s) + b * math.sin(s)) * r * w * out for s, w in zip(turn, own)] for out, up in ((.84, -.3), (1., .1), (.9, .4), (.6, .62), (.01, .72))])
    shade = np.repeat((.35, .7, 1., 1.15, 1.2), 12)[:, None] * np.array(light(tint)) * (.75 + .5 * noise(net.reshape(-1, 3), r * .5, 5))[:, None]
    crusted(m, net.reshape(-1, 3), net_cells(net), net_normals(net).reshape(-1, 3), np.clip(shade, 0, 1), 2.6 / max(r * 2, .6))


def reef(m, faces, count, where=None, apart=1., size=1., mix=("fan", "fan", "rod", "fan", "head"), vases=.2, clean=.05):
    """Corals, fans and sponges on what skin() gave back, in the whole model's own frame. vases is the share of barrel sponges; clean how far past a crust's edge they go."""
    rock, where = joined(faces, clean), where or (lambda p: np.ones(len(p), bool))
    if not len(rock[1]):
        return
    thick = lambda p: where(p) & (noise(p, 7 * size, 51) + .5 * noise(p, 2.5 * size, 52) > .2)
    for p, way in zip(*perches(m, rock, int(count * (1 - vases)), thick, -2, apart)):
        kind = m.pick(mix)
        if kind == "head":
            head(m, p, way + (0, 0, .5), m.rnd(.16, .42) * size, m.pick(HEADS))
        else:
            grow(m, kind, p, way, size * m.rnd(.55, 1.15))
    for p, way in zip(*perches(m, rock, int(count * vases), lambda p: where(p) & (noise(p, 2.5 * size, 52) > .4), -2, apart * 1.5)):
        if way[2] > -.3:          # they don't hang
            vase(m, p, unit(way * .6 + (0, 0, 1.)), m.rnd(.35, .95) * size, m.pick(BARRELS))


def shaggy(m, faces, count, size=.4, where=None, kind="wrack", plain=None):
    """Weed hanging from sides and edges, where the crust gives it a hold."""
    p, t, _ = joined(faces, .02)
    if not len(t):
        return
    mid, flat = p[t].mean(1), np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    weight = np.linalg.norm(flat, axis=1) * (noise(mid, 1.3, 61) > .45) * (1 if where is None else where(mid))
    if weight.sum() > 0:
        k = m.dice.choice(len(t), count, p=weight / weight.sum())
        way = unit(flat[k])          # a plain card starts a seventh of its length inside what it hangs on, and would show there
        gardens.seaweed(m, mid[k] + way * size * .1, unit(way + (0, 0, .05)), size=size, kind=kind, r=3., plain=kind != "gutweed" if plain is None else plain)
