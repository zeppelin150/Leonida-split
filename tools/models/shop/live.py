"""Writes <model>_live.glb, the boat that belongs to the player: everything that moves is a node of its own, the rest is the node "boat".

docs/gta6/live-boats.md is the agreement with the walkthrough about what stands in it.
"""
import numpy as np

from .bumps import solid
from .finish import finish
from .glb import Writer, weld
from .lamps import lamps
from .mesh import Model
from .moving import to_file
from .outline import around

KINDS = ("turn", "slide", "press", "screen", "show")
WHATS = ("nav_lights", "deck_lights", "cabin_lights", "blower", "bilge", "horn", "windlass", "wipers", "autopilot")
NEEDS = ("stations", "lights", "service", "engines", "water", "drive", "boarding")
ROUND = 40          # points of her outline at the waterline, at most


def build(name, draw, number, how, order, path):
    """Draws a design once more with every care, and saves it in parts. A line of figures, and a list of what is wrong."""
    m = Model(name)
    m.order, m.live = order, True
    draw(m, number)
    finish(m, **how)
    afloat(m)
    save(m, path)
    kinds = [part.notes["role"] for part in m.moving.values()]
    count = ", ".join(f"{kinds.count(k)} {k}" for k in dict.fromkeys(kinds))
    return f"{name + '_live':34s} {m.triangles():7d} triangles {len(kinds)} parts: {count}", faults(m)


def save(m, path):
    w, numbers = Writer("boat"), {None: 0}
    _fill(w, m, 0, np.zeros(3))
    for k, part in enumerate(m.moving.values(), 1):
        numbers[part] = w.node(part.name, to_file(part.spot - (part.on.spot if part.on else 0)), numbers[part.on], part.notes)
        part.notes["box"] = _box(_fill(w, m, k, part.spot))
    w.doc["scenes"][0]["extras"] = dict(rig=m.rigged)
    w.write(path)


def _fill(w, m, k, spot):
    """Puts the stuffs of part number k into the file, and hands them back. What stops somebody, and the lamps, are only worked out for the boat itself."""
    pieces = [(stuff, *weld(*bit)) for stuff, bit in _own(m, k, spot)]
    for piece in pieces:
        w.add(*piece)
    if not k:
        notes = w.doc["nodes"][0]["extras"]
        notes["solid"] = [w.plain(t) for t in solid([(stuff, p, t) for stuff, p, _, _, _, t in pieces])]
        notes["lamps"] = [[x, z, -y, *rest] for x, y, z, *rest in lamps(pieces)]
    return pieces


def _own(m, k, spot):
    """The stuffs of part number k, each with its corners about the pivot."""
    for stuff in sorted(m.piles):
        p, n, uv, c, t = m.piles[stuff].whole()
        t = t[m.owners(stuff, len(p))[t[:, 0]] == k]
        if len(t):
            used, t = np.unique(t, return_inverse=True)
            yield stuff, (p[used] - spot, n[used], uv[used], c[used], t.reshape(-1, 3))


def _box(pieces):
    """From where to where a part reaches about its pivot, in the file's axes: to aim at, and to bump into."""
    every = np.concatenate([p for _, p, *_ in pieces] or [np.zeros((1, 3))])
    a, b = np.array([to_file(every.min(0)), to_file(every.max(0))])
    return [np.minimum(a, b).round(4).tolist(), np.maximum(a, b).round(4).tolist()]


# how she floats -----------------------------------------------------------------------------------------------

def afloat(m):
    """Her length, beam, draught and outline at the waterline, for a design that didn't give them: whatever of her cuts the sea, with a line drawn round it."""
    water = m.rigged.setdefault("water", {})
    cut, low = [], 0.
    for pile in m.piles.values():
        p, _, _, _, t = pile.whole()
        q, low = p[t], min(low, float(p[:, 2].min()))
        for a, b in ((0, 1), (1, 2), (2, 0)):
            u, v = q[:, a], q[:, b]
            k = (u[:, 2] > 0) != (v[:, 2] > 0)
            share = (u[k, 2] / (u[k, 2] - v[k, 2]))[:, None]
            cut.append((u[k] + (v[k] - u[k]) * share)[:, :2])
    line = around(np.concatenate(cut).round(3))
    if len(line) > 2:
        wide, long = np.ptp(line, axis=0)
        found = dict(length=round(float(long), 2), beam=round(float(wide), 2), draught=round(-low, 2), outline=[to_file((x, y, 0)) for x, y in line[::-(-len(line) // ROUND)]])
        m.rigged["water"] = found | water


# what would trip the walkthrough ------------------------------------------------------------------------------

def faults(m):
    out = [f"the rig has no {k}" for k in NEEDS if k not in m.rigged]
    if "low" not in m.rigged.get("water", {}):
        out.append("the rig's water has no low, the height of her lowest floor")
    hatch = m.rigged.get("engines", {}).get("hatch")
    if hatch and hatch not in m.moving:
        out.append(f"the rig speaks of a hatch {hatch}, which there isn't")
    return out + [f"{part.name}: {what}" for part in m.moving.values() for what in _wrong(part)]


def _wrong(part):
    n = part.notes
    rules = [(part.spans, "nothing is drawn in it"), (n["kind"] in KINDS, f"there is no kind {n['kind']}"), (n["label"] or n["kind"] == "show" or "follows" in n, "has no label"),
             (n["from"] <= 0 <= n["to"], "0, as it is drawn, isn't between from and to"), (n["role"] != "screen" or ("size" in n and "page" in n), "a screen needs size and page"),
             (n["role"] != "switch" or n.get("what") in WHATS, f"there is no switch for {n.get('what')}")]
    return [says for good, says in rules if not good]
