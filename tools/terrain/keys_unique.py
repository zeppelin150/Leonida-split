"""Gives the real Key West buildings in landmarks.py first choice of land."""
import numpy as np
from shapely.geometry import LineString, Point

import keys_catalog as cat
import landmarks
import layout_key_west as kw
from layout_cayo_third import at


def register(island):
    """Adds the buildings to the catalog and their sizes to the island."""
    for item in landmarks.UNIQUE:
        island.sizes[item["model"]] = item["size"]
    cat.TYPES["unique"] = ((18, 16, 9), "unique", [i["model"] for i in landmarks.UNIQUE])


def along(roads, name, fraction):
    """A point part of the way down a street, counted from its north end."""
    pieces = [list(r["line"].coords) for r in roads if r["name"] == name]
    southward = [LineString(p if p[0][1] >= p[-1][1] else p[::-1]) for p in pieces]
    southward.sort(key=lambda q: -q.coords[0][1])
    goal = fraction * sum(q.length for q in southward)
    for piece in southward[:-1]:
        if goal <= piece.length:
            return np.array(piece.interpolate(goal).coords[0])
        goal -= piece.length
    return np.array(southward[-1].interpolate(goal).coords[0])


def target(island, roads, where):
    """Where a building wants to stand, in metres."""
    if where[0] == "street":
        return along(roads, *where[1:])
    pixel = kw.px(*where[1:]) if where[0] == "map" else where[1:3]
    return np.array(island.metres(at(pixel))[0])


def lots(roads, goal, size, reach=190.0):
    """Every lot near the goal, closest first."""
    from populate import frontage
    found = []
    for road in roads:
        if road["line"].distance(Point(goal)) > reach:
            continue
        edge = road["width"] / 2 + road["walk"] + 2.0 + size[1] / 2
        for s in np.arange(size[0] / 2 + 2, road["line"].length - size[0] / 2, 3.0):
            for side in (1, -1):
                x, y, heading = frontage(road["line"], s, side, edge)
                found.append((float(np.hypot(x - goal[0], y - goal[1])), x, y, heading))
    return sorted(found)


def around(goal, heading, step=3.0, rings=45):
    """The goal, then points spiralling out from it."""
    for ring in range(rings):
        for n in range(max(1, ring * 6)):
            a = n * np.pi * 2 / max(1, ring * 6)
            yield ring * step, goal[0] + np.cos(a) * ring * step, goal[1] + np.sin(a) * ring * step, heading


def place(island, roads):
    from populate import rectangle
    moved, lost = {}, []
    for item in landmarks.UNIQUE:
        where, size = item["where"], item["size"]
        goal = target(island, roads, where)
        spots = around(goal, where[3]) if where[0] == "free" else lots(roads, goal, size)
        for off, x, y, heading in spots:
            shape = rectangle(x, y, heading, size[0], size[1])
            if island.fits(shape, 3.0):
                island.put("unique", x, y, heading, item["model"], shape)
                island.items[-1].update(number=item["number"], name=item["name"], real=item["real"])
                moved[item["name"]] = round(off)
                break
        else:
            lost.append(item["name"])
    return moved, lost
