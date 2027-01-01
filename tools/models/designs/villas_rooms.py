"""What one sees through the glass of the villas: whole rooms at their true size. A squeezed sofa, or the same two palms in every pane, gives a painted room away."""
import numpy as np

from parts.rooms import HALLS, cell, lot, one_room, pane, slice_of
from shop.colour import shade
from shop.mesh import unit

HEAD = 3.1          # from a floor to its ceiling


def rooms(m, plan, edges, low, high):
    """What lies behind a row of sheets of glass: for each sheet its room's place in the pictures, the rectangle the whole picture would fill, and its tone.

    plan names the rooms from left to right as (picture, sheets, where in it they begin, as a share of its width); a minus before the name turns one round. edges are the
    ends of the sheets, low and high the floor and the ceiling. A picture is twice as wide as it is high, and only a room longer than that stretches it.
    """
    out, last = [], len(edges) - 1
    for name, sheets, start in plan:
        a, b = edges[len(out)], edges[min(len(out) + sheets, last)]
        full = max(2 * (high - low), b - a)
        left = a - min(start, 1 - (b - a) / full) * full
        place = slice_of(cell(m, name.strip("-")), *((1, 0) if name[0] == "-" else (0, 1)))
        out += [(place, (left, low, left + full, high), m.rnd(.8, 1.))] * min(sheets, last - len(out))
    return out


def look(m, lights, seen, y, rows=1):
    """Glass in those lights, so many to a sheet, each looking into its sheet's room. 2 triangles each."""
    for k, (place, whole, tone) in enumerate(seen):
        with one_room(m, whole):                                 # its sheets light up together at night
            for light in lights[k * rows:(k + 1) * rows]:
                pane(m, place, *light, whole, y, tone)


def window(m, room, w, h, y, floors):
    """The glass of one window, drawn about the middle of its foot. The tall pictures are made for that. Of a wide one it shows what one would see of such a room: what is above
    the sill, and no more to the sides than fits. room may say where in the picture that is, as (picture, share of its width). floors are the heights of the house's floors."""
    name, start = room if isinstance(room, tuple) else (room, None)
    place, tone, frame = cell(m, name), m.rnd(.75, 1.), (-w / 2, 0, w / 2, h)
    if name in HALLS:
        low = max((f for f in floors if f < m.moved[2] + .3), default=m.moved[2]) - m.moved[2]
        full = 2 * max(HEAD, h - low)
        left = -w / 2 - (m.rnd(0, 1 - w / full) if start is None else start) * full
        frame = left, low, left + full, low + full / 2
    pane(m, place, -w / 2, 0, w / 2, h, frame, y, tone)


def gable(m, x0, x1, z0, z1, y, left, right):
    """The three-cornered glass under a fold of a roof: from below one sees the painted ceiling go on inside, its two sides in the paints left and right, and the top of the far
    wall. 5 triangles."""
    (u0, v0, u1, v1), mid, half, high = cell(m, "suite"), (x0 + x1) / 2, (x1 - x0) / 2, z1 - z0
    p = np.array([(x, y, z) for x, z in ((x0, z0), (x1, z0), (mid, z1), (mid - .6 * half, z0), (mid + .6 * half, z0), (mid, z0 + .6 * high))])
    across, up = (p[:, 0] - x0) / (x1 - x0), (p[:, 2] - z0) / high
    uv = np.column_stack([u0 - 1 + (u1 - u0) * (.16 + .2 * across), v0 + (v1 - v0) * (.72 + .24 * up)])          # a piece of bare plaster
    n = unit(np.column_stack([.06 * (across - .5), np.full(6, -1.), .02 - .04 * up]))                         # large sheets belly out a little
    for corners, paint in (((0, 3, 5, 2), left), ((4, 1, 2, 5), shade(right, .68)), ((3, 4, 5), "#e6dccb")):
        k = list(corners)
        m.put("atlas_halls", p[k], [(0, j, j + 1) for j in range(1, len(k) - 1)], n[k], uv[k], tint=paint, fade=lot(m, (x0, z0, x1, z1)))
