"""Rock walls for the blue holes and the cave between them.

Drawn from the middle of each hole at sea level: X east, Y north, Z up. Limestone, paler and
furred with weed near the top, dark further down, with sand lying on the ledges.
"""
import math

import deep_holes

AROUND = 96
PALE, WEED, GREY, DARK, SAND, DRIP = (.55, .52, .42), (.22, .30, .14), (.34, .36, .34), (.14, .17, .19), (.66, .60, .46), (.42, .40, .34)


def jig(*n):
    """The same number between -1 and 1 every time for the same corner."""
    v = math.sin(sum(k * w for k, w in zip(n, (12.9898, 78.233, 37.719)))) * 43758.5453
    return (v - math.floor(v)) * 2 - 1


def blend(a, c, t):
    t = min(max(t, 0), 1)
    return tuple(round(p + (q - p) * t, 3) for p, q in zip(a, c))


def stone(z, n):
    """Colour of a wall by depth, in a few steps so faces can share paints."""
    band = round(min(max(-z / 95, 0), 1) * 9) / 9
    base = blend(blend(PALE, GREY, band * 2), DARK, band * 1.6 - .5)
    if z > -24 and n % 3 == 0:
        return blend(base, WEED, .75)
    return blend(base, DARK, .25) if n % 5 == 0 else base


def section(hole, a):
    """The outline of the shaft in one direction: (radius, height, what it is)."""
    steps, lip, sill = deep_holes.rings(hole, a), deep_holes.lip(hole), hole["sill"]
    first = steps[0][0]
    out = [(first + lip, sill - .5, "sand"), (first + lip * .8, sill + .1, "sand"), (first + lip * .4, sill + .3, "sand"), (first, sill + .1, "wall")]
    top = out[-1][1]
    for tier, (radius, foot) in enumerate(steps):
        for t, bulge in ((.12, -.6), (.3, 2.2), (.5, 2.9), (.72, 1.4), (.9, .5), (1, 0)):
            out.append((radius + bulge * (1 + .5 * jig(tier, t)), top + (foot - top) * t, "wall"))
        if tier < len(steps) - 1:
            inner = steps[tier + 1][0]
            out.append(((radius + inner) / 2, foot + .35, "sand"))
            out.append((inner + .8, foot + .1, "sand"))
            out.append((inner, foot - .9, "wall"))
            top = foot - .9
    last = steps[-1][0]
    return out + [(last * .66, hole["floor"] + .5, "sand"), (last * .3, hole["floor"] + 1.6, "sand"), (0, hole["floor"] + 2.2, "sand")]


def rough_out(k, cut):
    """One of the shaft's outlines as points, knocked about so that no two are alike."""
    a, out = k * math.tau / AROUND, []
    for n, (r, z, what) in enumerate(cut):
        w = 0 if n < 3 else .55 if what == "wall" and r > 3 else .12
        out.append((math.cos(a) * (r + jig(k, n) * w), math.sin(a) * (r + jig(k, n) * w), z + jig(n, k) * w * .6))
    return out


def side(b, k, cut, here, there, mouths):
    """The strip of rock between one outline and the next, open where a cave comes through."""
    for n in range(len(here) - 1):
        what, z = cut[n + 1][2], here[n][2]
        middle = [sum(p[i] for p in (here[n], here[n + 1], there[n], there[n + 1])) / 4 for i in range(3)]
        if not any(math.dist(middle, m[:3]) < m[3] for m in mouths):
            b.face(blend(SAND, DARK, -z / 130) if what == "sand" else stone(z, k * 7 + n * 3), here[n], here[n + 1], there[n + 1], there[n])


def shaft(b, key):
    hole, mouths = deep_holes.HOLES[key], openings(key)
    cuts = [section(hole, k * math.tau / AROUND) for k in range(AROUND)]
    spots = [rough_out(k, cut) for k, cut in enumerate(cuts)]
    for k in range(AROUND):
        side(b, k, cuts[k], spots[k], spots[(k + 1) % AROUND], mouths)
    teeth(b, hole)
    if key == "el_ojo":
        cave(b, hole["centre"])


def openings(key):
    """Where the cave breaks through a shaft's wall: middle and reach, in the shaft's own metres."""
    cx, cy = deep_holes.HOLES[key]["centre"]
    out = []
    for x, y, z, r in (deep_holes.CAVE[0], deep_holes.CAVE[-1]):
        hole = deep_holes.HOLES[key]
        away = math.hypot(x - cx, y - cy)
        if away < hole["rim"] * 1.1:
            near = next((radius for radius, foot in deep_holes.rings(hole, math.atan2(y - cy, x - cx)) if foot < z), away)
            ux, uy = (x - cx) / away, (y - cy) / away
            out.append((ux * near, uy * near, z, r * 1.02))
    return out


def teeth(b, hole):
    """Old stalactites hanging under the lips of the ledges, from when the hole was dry."""
    for tier, (deep, inner) in enumerate(hole["tiers"]):
        count = int(inner * 1.3)
        for k in range(count):
            if jig(k, tier, 5) > .1:
                continue
            a = k * math.tau / count + jig(k, tier) * .05
            r = inner * deep_holes.wobble(hole, a) + 1.2 + jig(tier, k) * .6
            long = 1.6 + abs(jig(k, tier, 3)) * 3.6
            z = deep + deep_holes.tilt(hole, a, tier) - 1.6
            b.tube(DRIP, math.cos(a) * r, math.sin(a) * r, z - long, z, .05, .42 + abs(jig(k, 9)) * .3, 5)


def smooth_path(points, step=3.0):
    """The cave's middle line as evenly spaced points with their widths (Catmull-Rom)."""
    out = []
    padded = [points[0], *points, points[-1]]
    for p0, p1, p2, p3 in zip(padded, padded[1:], padded[2:], padded[3:]):
        count = max(2, round(math.dist(p1[:3], p2[:3]) / step))
        for k in range(count):
            t = k / count
            out.append(tuple(.5 * (2 * b_ + (c - a) * t + (2 * a - 5 * b_ + 4 * c - d) * t * t + (3 * b_ - a - 3 * c + d) * t ** 3) for a, b_, c, d in zip(p0, p1, p2, p3)))
    return out + [points[-1]]


def cave(b, centre):
    """A winding tunnel with a tall chamber in the middle, seen from inside."""
    line = smooth_path(deep_holes.CAVE)
    sides, tubes = 14, []
    for n, (x, y, z, r) in enumerate(line):
        before, after = line[max(n - 1, 0)], line[min(n + 1, len(line) - 1)]
        dx, dy = after[0] - before[0], after[1] - before[1]
        size = math.hypot(dx, dy) or 1
        side = (-dy / size, dx / size)
        ring = []
        for k in range(sides):
            a = k * math.tau / sides
            w = r * (1 + .16 * jig(n, k) if 1 < n < len(line) - 2 else 1)
            up = math.sin(a) * w * (.82 if math.sin(a) < 0 else 1)
            ring.append((x - centre[0] + side[0] * math.cos(a) * w, y - centre[1] + side[1] * math.cos(a) * w, z + max(up, -r * .62)))
        tubes.append(ring)
    for n, (here, there) in enumerate(zip(tubes, tubes[1:])):
        for k in range(sides):
            floor = math.sin((k + .5) * math.tau / sides) < -.55
            b.face(blend(SAND, DARK, .45) if floor else stone(here[k][2] - 14, n * 5 + k), here[k], here[(k + 1) % sides], there[(k + 1) % sides], there[k])
    chamber(b, line, centre)


def chamber(b, line, centre):
    """Columns and teeth in the wide part."""
    for n, (x, y, z, r) in enumerate(line):
        if r < 8:
            continue
        for k in range(3):
            side = jig(n, k, 2) * r * .72
            px, py = x - centre[0] + side, y - centre[1] + jig(k, n) * 2
            roof = z + math.sqrt(max(r * r - side * side, 1)) * .94
            floor = z - r * .62
            if k == 0 and abs(side) > r * .35:
                b.tube(DRIP, px, py, floor - .5, (floor + roof) / 2, 1.1, .5, 7)
                b.tube(DRIP, px, py, (floor + roof) / 2, roof + 1.0, .5, 1.3, 7)
            else:
                b.tube(DRIP, px, py, roof - 1.5 - abs(jig(n, k)) * 4, roof + .8, .06, .5, 5)


def blue_hole(b, w, d, h, n):
    shaft(b, "blue_hole")


def el_ojo(b, w, d, h, n):
    shaft(b, "el_ojo")


def back_door(b, w, d, h, n):
    shaft(b, "back_door")
