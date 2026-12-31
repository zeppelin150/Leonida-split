"""The two blue holes and the cave that joins one of them to the sea.

A hole is a shaft that steps inward in tiers, each with a ledge you can rest on. The terrain is
cut away round it and kit_rock.py's walls stand in the gap, because a height field can't hold an
overhang or a cave. Positions are metres from the main island's centre; depths are below sea level.
"""
import math

import numpy as np

FEET = .3048
# name shown, centre, radius at the rim, floor, depth of the seabed round it and how far that takes to blend in,
# then the tiers: how deep each ledge is and how wide the shaft is below it
HOLES = {
    "blue_hole": dict(name="The Blue Hole", patch="marques", centre=(6710.0, 30.0), rim=62.0, floor=-119.0, sill=-6.5, spread=40.0, tiers=((-17.0, 51.0), (-37.0, 40.5), (-61.0, 30.5), (-88.0, 20.0)), seed=1.0),
    "el_ojo": dict(name="El Ojo", patch="boca_grande", centre=(3722.0, -118.0), rim=40.0, floor=-76.0, sill=-1.7, spread=7.0, tiers=((-14.0, 32.0), (-33.0, 24.0), (-54.0, 16.0)), seed=4.0),
    "back_door": dict(name="The Back Door", patch="boca_grande", centre=(3700.0, 168.0), rim=17.0, floor=-31.0, sill=-2.8, spread=30.0, tiers=((-12.0, 12.5),), seed=7.5),
}
# the cave from El Ojo out to the Back Door: points along the middle, and how wide it is there
CAVE = [(3722.0, -84.0, -43.0, 5.2), (3726.0, -62.0, -45.0, 5.0), (3738.0, -30.0, -47.0, 5.6), (3744.0, 2.0, -45.0, 9.5), (3738.0, 30.0, -42.0, 13.5), (3726.0, 56.0, -40.0, 9.0),
        (3712.0, 82.0, -36.0, 5.2), (3702.0, 108.0, -30.0, 4.8), (3699.0, 134.0, -25.0, 5.0), (3700.0, 158.0, -23.0, 5.0)]


def wobble(hole, a):
    """How far the outline is pushed in or out in a direction, as a share of the radius."""
    s = hole["seed"]
    return 1 + .055 * math.sin(2 * a + s) + .04 * math.sin(3 * a + s * 2.3) + .022 * math.sin(7 * a + s * 1.7) + .012 * math.sin(13 * a + s)


def tilt(hole, a, tier):
    """Ledges aren't level: how much higher or lower one is in a direction."""
    return 1.3 * math.sin(a * 2 + hole["seed"] + tier * 1.9) + .7 * math.sin(a * 5 + tier)


def rings(hole, a):
    """(radius, height) of the edge of each step in one direction, from the rim down."""
    k = wobble(hole, a)
    out, radius = [], hole["rim"]
    for tier, (deep, inner) in enumerate(hole["tiers"]):
        out.append((radius * k, deep + tilt(hole, a, tier)))
        radius = inner
    out.append((radius * k, hole["floor"]))
    return out


def inside(hole, x, y, spare=0.0):
    """Whether a spot is within the shaft's mouth."""
    dx, dy = x - hole["centre"][0], y - hole["centre"][1]
    return math.hypot(dx, dy) < hole["rim"] * wobble(hole, math.atan2(dy, dx)) + spare


def bottom(hole, x, y):
    """Height of the ledge or floor under a spot inside the shaft."""
    dx, dy = x - hole["centre"][0], y - hole["centre"][1]
    away, steps = math.hypot(dx, dy), rings(hole, math.atan2(dy, dx))
    for (_, height), (inner, _) in zip(steps, steps[1:]):
        if away > inner:
            return height
    return hole["floor"] + 2.2 * max(0.0, 1 - away / max(steps[-1][0], 1)) ** 2


def lip(hole):
    """How far the rock of the rim laps over the seabed."""
    return min(9.0, hole["rim"] * .3)


def at(x, y):
    """The hole a spot is in, if any."""
    return next((h for h in HOLES.values() if inside(h, x, y)), None)


def dig(patch, height, x, y):
    """Levels the seabed round each hole in a patch and gives the samples inside one the depth of its ledges.
    x and y are the samples' positions from the patch's centre."""
    cx, cy = patch["centre"]
    for hole in (h for h in HOLES.values() if h["patch"] == patch["key"]):
        dx, dy = x + cx - hole["centre"][0], y + cy - hole["centre"][1]
        past = np.hypot(dx, dy) - hole["rim"] * 1.08 - lip(hole)
        t = np.clip(1 - past / hole["spread"], 0, 1)
        t = t * t * (3 - 2 * t)
        height = height * (1 - t) + hole["sill"] * t
        for r, c in zip(*np.nonzero(past < 0)):
            px, py = float(x[r, c]) + cx, float(y[r, c]) + cy
            if inside(hole, px, py):
                height[r, c] = bottom(hole, px, py)
    return height


def ledges(key):
    """Each ledge as (depth, inner radius, outer radius)."""
    hole = HOLES[key]
    radii = [hole["rim"], *[r for _, r in hole["tiers"]]]
    return [(deep, inner, outer) for (deep, inner), outer in zip(hole["tiers"], radii)]
