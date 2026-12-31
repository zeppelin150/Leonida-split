"""The shore of Cayo Ocaso: a garden walk between Hacienda Tapia's moat and its beach.

The watchtowers, storm wall, boat traps and patrol boats that stood here went to Cayo Secreto. A man like Tapia
doesn't show people that he is afraid of them. What he has out here is a walk round the whole island with a
belvedere at each corner, a pergola of roses, an orchid house, marble looking out to sea, and a pavilion on
the west beach for the evenings. The security is eight men in good suits, and the sharks.

Everything follows the island's own shoreline, so it survives changes to its shape.
"""
import math

import numpy as np
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import outer_ground

BELVEDERES = [(96, 85, 48), (96, -85, 132), (-96, -85, 228), (-96, 85, 312)]
WALK, WIDE = -13.0, 2.8          # how far back from the water the garden walk runs, and its width
CABANAS = [-46, -32, 32, 46]          # north of the island's middle, along the west beach
STATUES = [(106, 14), (106, -14), (-14, 103), (14, -103), (-103, 27), (-103, -27)]


def outline(far):
    """The shoreline as one ring, in metres from the main island's centre, as if the moat and channels were filled in."""
    pieces = unary_union([Polygon(r).buffer(0) for r in far.outer.rings(far.outer["manor"])]).buffer(12).buffer(-12)
    return Polygon(max(getattr(pieces, "geoms", [pieces]), key=lambda g: g.area).exterior)


def way_out(land, line, s):
    """A point on a line round the island and the heading that faces out to sea."""
    a, b, p = (line.interpolate((s + d) % line.length) for d in (-1.5, 1.5, 0))
    size = math.hypot(b.x - a.x, b.y - a.y) or 1
    nx, ny = (b.y - a.y) / size, (a.x - b.x) / size
    if land.contains(Point(p.x + nx * 14, p.y + ny * 14)):
        nx, ny = -nx, -ny
    return p.x, p.y, math.degrees(math.atan2(nx, ny)) % 360


def near_channel(x, y, room):
    return any(abs(x - at) < room and y * way > 40 for at, way in outer_ground.CHANNELS)


def round_island(far, m, off, gap):
    """Spots along the shore, off metres out from it, in the manor's metres too."""
    land = outline(far)
    line = LineString(land.simplify(1.5).buffer(off).exterior.coords)
    for s in np.arange(0, line.length - gap / 2, line.length / max(1, round(line.length / gap))):
        x, y, heading = way_out(land, line, s)
        yield x, y, heading, x - m.cx, y - m.cy


def stretches(spots):
    """Unbroken runs of a ring of spots with gaps in it."""
    first = next(i for i, p in enumerate(spots) if p is None)
    runs = [[]]
    for p in spots[first:] + spots[:first]:
        if p is None:
            runs.append([])
        else:
            runs[-1].append(p)
    return [r for r in runs if len(r) > 6]


def run(far, m):
    line = garden_walk(far, m)
    bridges(far, m, line)
    follies(far, m)
    beach(far, m)
    lights(far, m, line)
    evening(far, m)


def garden_walk(far, m):
    """Pale gravel all the way round, broken only where the two channels run out to sea. Gives the runs as lines."""
    spots = [(x, y, heading) if not near_channel(u, v, 7.4) else None for x, y, heading, u, v in round_island(far, m, WALK, 3.0)]
    runs = stretches(spots)
    for line in runs:
        far.ground.append(["path", [gravel(far, a, c) for a, c in zip(line, line[1:])]])
        pair(far, [(x, y) for x, y, _ in line])
    return runs


def gravel(far, a, c):
    """The piece of the walk between two spots, each with the way out to sea."""
    corners = []
    for (x, y, heading), side in ((a, -1), (a, 1), (c, 1), (c, -1)):
        turn, off = math.radians(heading), side * WIDE / 2
        x, y = x + math.sin(turn) * off, y + math.cos(turn) * off
        corners.append([round(x, 2), round(y, 2), round(far.z(x, y) + .07, 2)])
    return corners if faces_up(corners) else corners[::-1]


def faces_up(face):
    """Whether a face is wound so that it is seen from above."""
    return sum(ax * cy - cx * ay for (ax, ay, _), (cx, cy, _) in zip(face, [*face[1:], face[0]])) > 0


def pair(far, line):
    """Two men in suits, taking their time."""
    for n in range(2):
        far.walkers.append([len(far.lines), round(.3 + n * .005, 4), 1, "suit", far.dice.randrange(6), .95, "always"])
    far.lines.append([[round(x, 2), round(y, 2), round(far.z(x, y) + .08, 2)] for x, y in line])


def bridges(far, m, runs):
    """A footbridge over each channel, from the end of one run of the walk to the start of the next."""
    ends = [(run[0], run[-1]) for run in runs]
    for (_, last), (start, _) in zip(ends, ends[1:] + ends[:1]):
        x, y = (last[0] + start[0]) / 2, (last[1] + start[1]) / 2
        far.put("footbridge", x, y, math.degrees(math.atan2(start[0] - last[0], start[1] - last[1])), round(outer_ground.LEVEL + .05, 2))


def follies(far, m):
    """The belvederes, the roses, the orchids and the marble."""
    level = outer_ground.LEVEL
    for x, y, heading in BELVEDERES:
        m.put("belvedere", x, y, heading, round(min(far.z(*m.at(x, y)), level), 2))
    for k in (-1, 0, 1):
        m.put("pergola", k * 12.2 - 14, 88, 0, level)
    m.put("orchid_house", 10, -89, 180, level, "Tapia's orchids")
    for x, y in STATUES:
        m.put("garden_statue", x, y, math.degrees(math.atan2(x, y)), round(far.z(*m.at(x, y)), 2))
    for x, y, role, pose in ((4, -83.6, "worker", "stand"), (14, -83.2, "worker", "stand"), (-26, 84.5, "worker", "stand"), (-3, 91.5, "worker", "stand")):
        far.person(pose, role, *m.at(x, y), m.floor(x, y, .06), far.dice.randrange(360), "work")


def beach(far, m):
    """The west beach: a pavilion with three arches and canvas either side of it, all facing the sunset."""
    m.put("loggia", -118, 0, 270, name="The sunset pavilion")
    for y in CABANAS:
        x = -118 + abs(y) * .07
        m.put("cabana", x, y, 270)
        for s in (-1.6, 1.6):
            far.plant("lounger", *m.at(x - 3.6, y + s), 270)
        far.plant("parasol", *m.at(x - 4.4, y), 0)
        far.person("lie" if y < 0 else "sit", "beach", *m.at(x - 3.6, y + 1.6), far.z(*m.at(x - 3.6, y + 1.6)) + (.4 if y < 0 else .1), 270, "beach")
    for y in (-9, 9, -15, 15):
        far.plant("royal_palm", *m.at(-103.5, y))


def lights(far, m, runs):
    """Low lamps along the walk, and a real light in each belvedere, at the pergola, the orchids and the pavilion."""
    for line in runs:
        for x, y, heading in line[3::7]:
            far.prop("garden_light", x - math.sin(math.radians(heading)) * 1.9, y - math.cos(math.radians(heading)) * 1.9, heading)
    level = outer_ground.LEVEL
    for x, y, up in [*((x, y, 3.6) for x, y, _ in BELVEDERES), (-14, 88, 2.6), (6, -89, 2.4), (14, -89, 2.4), (-118, 0, 3.0)]:
        far.lamps.append([*(round(v, 1) for v in m.at(x, y)), round(level + up, 1)])


def evening(far, m):
    """After dark the house is full: people in the forecourt, by the pool and out at the pavilion, and a few alone at the belvederes."""
    dice, level = far.dice, outer_ground.LEVEL
    for x0, y0, x1, y1, count in ((29, -7, 43, -5, 5), (29, 5, 43, 7, 6), (-57, 24, -36, 28, 9), (-57, -1, -36, 2, 7), (-20, -8, 1, -2, 8), (-20, 2, 1, 8, 8), (52, -5, 56, 5, 4)):
        for _ in range(count):
            x, y = dice.uniform(x0, x1), dice.uniform(y0, y1)
            far.person("stand", "guest", *m.at(x, y), level + (.12 if x > 0 else .16), dice.randrange(360), "party", dice.choice((0, 0, 0, 0, 5)))
    for x, y, _ in (*BELVEDERES, (-118, 1, 0), (-118, -2, 0)):
        for n in range(2):
            far.person("stand", "guest", *m.at(x + (n - .5) * 1.1, y + .5), round(min(far.z(*m.at(x, y)), level), 2) + (.37 if abs(y) > 5 else .12), dice.randrange(360), "party")
