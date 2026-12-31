#!/usr/bin/env python3
"""Places to stand on the real map in the walkthrough, and where our own land meets it."""
import pathlib
import sys

import numpy as np

import ground
import land
import terrain

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "terrain"))
from regions import CAYO_THIRD          # noqa: E402

HIGHWAY_END = (1774, 1240)          # where our highway stops, metres from Cayo Hueso's middle
EYE = 0.6          # metres over the ground to stand at, before the walkthrough adds its own step up

# name, (east, north, metres over the ground), (east, north, metres over the ground to look at). With a compass bearing in place of
# the second, the viewer stands on the nearest street and looks the way it runs. More than three metres up, the viewer flies.
STOPS = [("Vice City from the bay", (250, 250, 60), (-650, -450, 70)),
         ("Downtown", (-650, -330, 0.4), (-640, -700, 30)),
         ("Ocean Beach", (1755, 700), 0),
         ("Starfish Island", (560, 380, 40), (800, 500, 0)),
         ("Vice City International", (-3000, -1150, 70), (-2500, -700, 0)),
         ("Port of Vice City", (1500, -420, 60), (900, -330, 0)),
         ("Key Lento", (-2330, -5640), 200),
         ("Mile Zero Air Station", (-6900, -7350, 90), (-7000, -6700, 0)),
         ("Port Gellhorn", (-6530, 3800), 0),
         ("Ambrosia", (-2700, 3600, 70), (-3050, 4000, 0)),
         ("Mount Kalaga", (-3400, 6440, 30), (-2300, 3800, -200)),
         ("All of Leonida", (-1500, -7600, 1900), (-2600, 1500, 0)),
         ("Little Cuba", (-1500, -250), 90),
         ("The freeways", (-1150, 250, 55), (-600, -100, 0)),
         ("The big interchange", (-1150, 650, 60), (-900, 620, 10)),
         ("Fleeca Field, the stadium", (-1330, 780, 95), (-1600, 1050, 25)),
         ("Vercetti Estate", (760, 540, 40), (895, 668, 4)),
         ("Vice Beach from the sea", (2450, 1000, 25), (1750, 900, 15)),
         ("Gloriana Key", (300, -1700, 60), (600, -1450, 0)),
         ("Abismo Key and the long bridge", (-5000, -7600, 60), (-5900, -7000, 0)),
         ("Watson Bay", (-5050, -3420), 0),
         ("Hamlet", (-2690, -3240), 0),
         ("Capri", (-6850, 240), 0),
         ("The raceway", (-6350, 2700, 130), (-6733, 2250, 0)),
         ("The prison by Hamlet", (-2620, -2480, 90), (-2830, -2830, 0)),
         ("Emerald Springs", (-4150, 2350, 60), (-4300, 2000, 0)),
         ("Grayson", (-5640, 6840), 0),
         ("Millport", (-1100, 6480), 90),
         ("Lake Leonida", (-1500, 3500, 60), (-1500, 4600, 0)),
         ("Dalton Island", (1400, -1800, 90), (1770, -1407, 0)),
         ("The refinery docks", (-7550, 4850, 100), (-7170, 5150, 0)),
         ("The television mast", (-2350, -2500, 60), (-2550, -2332, 210))]


def proper_streets(lines):
    """Every step of the streets worth standing on: places, the way ahead at each, and heights."""
    wanted = [(p, h) for kind, p, h in lines if kind in ("primary", "secondary", "tertiary", "residential") and len(p) > 8]
    return np.concatenate([p[1:-1] for p, _ in wanted]), np.concatenate([p[2:] - p[:-2] for p, _ in wanted]), np.concatenate([h[1:-1] for _, h in wanted])


def on_street(up, streets, at, bearing):
    """(position, a point ahead) on the nearest street, looking whichever way along it is closer to the bearing."""
    points, ahead, height = streets
    n = int(np.argmin(np.hypot(*(points - at).T)))
    way = ahead[n] / max(np.hypot(*ahead[n]), 1e-6)
    if way @ (np.sin(np.radians(bearing)), np.cos(np.radians(bearing))) < 0:
        way = -way
    stand = max(float(height[n]), float(terrain.height_at(up, points[n:n + 1])[0])) + EYE
    look = points[n] + way * 60
    return [*np.round(points[n], 1).tolist(), round(stand, 1)], [*np.round(look, 1).tolist(), round(stand + 3.0, 1)]


def views(up, lines):
    """[{name, at, look}] in the game's own metres."""
    out, streets = [], proper_streets(lines)
    for name, at, look in STOPS:
        flies = isinstance(look, tuple) and at[2] > 3
        if isinstance(look, tuple):
            floor = np.maximum(terrain.height_at(up, np.array([at[:2], look[:2]], float)), 0.0)
            at, look = [at[0], at[1], round(float(floor[0]) + at[2], 1)], [look[0], look[1], round(float(floor[1]) + look[2], 1)]
        else:
            at, look = on_street(up, streets, np.array(at, float), look)
        out.append(dict(name=name, at=at, look=look, fly=flies))
    return out


def bridge(kinds):
    """From the end of our highway to the nearest land the game has."""
    start = np.add(CAYO_THIRD["world_centre"], HIGHWAY_END).astype(float)
    row, col = np.nonzero(kinds == land.LAND)
    shore = np.column_stack([ground.WEST + (col + 0.5) * land.STEP, ground.SOUTH + (row + 0.5) * land.STEP])
    end = shore[np.argmin(np.hypot(*(shore - start).T))]
    return [start.tolist(), end.tolist()]
