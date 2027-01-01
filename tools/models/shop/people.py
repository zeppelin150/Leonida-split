"""Who stands, sits and walks about a model on the islands, and who of them would be in trouble with it.

The walkthrough puts everybody where the stand-ins leave room: the crowds, soldiers on their rounds, people on the sidewalks, those who take part in the events, and
parked cars. So only what goes wrong with our model and did not with the stand-in counts: somebody in a wall, under or above the floor, or sitting on nothing.
Places are given in the model's own frame, in metres, just as a design draws them.
"""
import functools
import json

import numpy as np

from . import glb
from .kept import kept
from .order import base
from .places import BUILD, STANDINS
from .rays import Rays

ISLES, LAND = ("cayo_hueso_3", "islas_del_sol"), BUILD / "terrain"
EVENTS = LAND / "event_places.json"          # written by event_places.gd: where everybody in the story events was, every half second
HIGH, THIN = (.5, .95, 1.4), .17             # where a body is felt for walls, and how far its middle has to stay from them
STEP, SEAT = .15, .18                        # a floor may be this far off; a seat must fit this well
ROUND = np.arange(16) * np.pi / 8
WAYS = np.stack([np.sin(ROUND), np.cos(ROUND), 0 * ROUND], 1)


def _along(path, step=1.):
    """Points on a path, one for every metre."""
    path = np.asarray(path, float)
    bits = [a + (b - a) * np.linspace(0, 1, max(1, int(np.linalg.norm(b - a) / step)), endpoint=False)[:, None] for a, b in zip(path, path[1:])]
    return np.concatenate([*bits, path[-1:]])


def _rounds(routines):
    for one in routines:
        for part in one["day"]:
            who = f"{one['role']} {part['hour']:g}"
            yield from (("walk", who, at) for at in _along(part["path"]))
            if part["act"] >= 0:
                yield "stand", who, part["path"][-1]


def _crowd(placed):
    """Everybody on one island: pose, who it is, and where."""
    life = placed["life"]
    yield from ((p[0], f"{p[1]} {p[6]}", p[2:5]) for p in life["people"])
    yield from _rounds(life["routines"])
    for k, line in enumerate(life["walk_lines"]):
        yield from (("walk", f"sidewalk {k}", at) for at in _along(line))
    yield from (("car", v["type"], (*v["pos"], v["heading"])) for v in placed["vehicles"])


def _gather(stamp):
    """Two lists from the island files: everybody in the order of x, and every copy of every model."""
    people, things = [], []
    for k, isle in enumerate(ISLES):
        placed = json.loads((LAND / f"{isle}_placements.json").read_text())
        people += [(k, pose, who, *np.append(at, 0.)[:4]) for pose, who, at in _crowd(placed)]
        things += [(k, o["model"].lower(), *o["pos"], o["heading"]) for o in placed["objects"]]
    if EVENTS.exists():
        people += [(("kw", "sol").index(e["isle"]), e["pose"], e["what"], *e["at"], 0.) for e in json.loads(EVENTS.read_text())]
    people.sort(key=lambda p: (p[0], p[3]))
    return [np.array(list(v)) for v in (*zip(*[(p[0], p[1], p[2], p[3:]) for p in people]), *zip(*[(t[0], t[1], t[2:]) for t in things]))]


def _known():
    files = [f for f in (*(LAND / f"{isle}_placements.json" for isle in ISLES), EVENTS) if f.exists()]
    return kept(_gather, [(f.name, f.stat().st_mtime, f.stat().st_size) for f in files])


def near(name, low, high):
    """Everybody within a box about any copy of a model: pose, who, place and heading in the model's frame, which copy, how high the ground is over their feet."""
    isle, pose, who, at, there, models, places = _known()
    name = base(name)          # a variant may stand wherever its model does
    starts = np.searchsorted(isle, (0, 1, 2))
    reach, out = np.hypot(*np.abs([low[:2], high[:2]]).max(0)) + .5, []
    for copy, k in enumerate(np.flatnonzero(models == name)):
        (x, y, z, turn), lo, hi = places[k], *starts[there[k]:there[k] + 2]
        a, b = lo + np.searchsorted(at[lo:hi, 0], (x - reach, x + reach))
        d, c, s = at[a:b, :3] - (x, y, z), np.cos(np.radians(turn)), np.sin(np.radians(turn))
        p = np.stack([d[:, 0] * c - d[:, 1] * s, d[:, 0] * s + d[:, 1] * c, d[:, 2]], 1)
        inside = np.flatnonzero(((p > low - (.3, .3, 1)) & (p < high + (.3, .3, 1))).all(1))
        ground = ground_at(there[k], at[a:b][inside]) if len(inside) else ()
        out += [(str(pose[a + i]), str(who[a + i]), p[i], at[a + i, 3] - turn, copy, g) for i, g in zip(inside, ground)]
    return out, int((models == name).sum())


@functools.lru_cache
def _size(key):
    """How many metres the island's map is across."""
    return json.loads((LAND / f"{key}_roads.json").read_text())["size_m"]


def ground_at(isle, at):
    """How far the ground lies above or below somebody's feet, as the walkthrough draws it."""
    key = ISLES[isle]
    high, size = np.load(LAND / f"{key}_ground.npy", mmap_mode="r"), _size(key)
    rows, columns = high.shape
    u, v = np.clip((.5 - at[:, 1] / size[1]) * (rows - 1), 0, rows - 1.01), np.clip((at[:, 0] / size[0] + .5) * (columns - 1), 0, columns - 1.01)
    i, j = u.astype(int), v.astype(int)
    a, b = u - i, v - j
    return (high[i, j] * (1 - a) + high[i + 1, j] * a) * (1 - b) + (high[i, j + 1] * (1 - a) + high[i + 1, j + 1] * a) * b - at[:, 2]


def floors(rays, p, ground):
    """How high the floor is above the feet, felt for at five points, because a deck has cracks. Where the model has none it is the ground."""
    down = np.tile([[[0, 0, -1.]]], (len(p), 1, 1))
    far = np.min([rays.first(p + (x, y, .9), down, 4.)[0][:, 0] for x, y in ((0, 0), (.09, .04), (-.04, .09), (-.09, -.04), (.04, -.09))], 0)
    floor = np.where(far < 1e9, .9 - far, -9.)
    return np.where(ground < .3, np.maximum(floor, ground), np.where(floor > -9, floor, ground))


def walls(rays, p):
    """How near the nearest wall is to somebody's middle, at the hip or the chest."""
    return np.stack([rays.first(p + (0, 0, h), np.tile(WAYS, (len(p), 1, 1)), 2.)[0].min(1) for h in HIGH[1:]]).min(0)


def _dents(rays, p, turn):
    """How near anything comes to the middle line of a parked car, measured to its sides and ends."""
    a = np.radians(turn)
    front, side = np.stack([np.sin(a), np.cos(a), 0 * a], 1), np.stack([np.cos(a), -np.sin(a), 0 * a], 1)
    least = np.full(len(p), 9.)
    for along in np.linspace(-1.8, 1.8, 7):
        for up in (.45, .9):
            far = rays.first(p + front * along + (0, 0, up), np.stack([side, -side], 1), 3.)[0].min(1)
            least = np.minimum(least, far)
    return least


def _trouble(pose, old, new):
    """What is wrong with one, given the height of the floor and the nearness of walls at the stand-in and at our model, or None."""
    (floor0, wall0), (floor, wall) = old, new
    room = {"car": .75, "stand": THIN, "walk": THIN}.get(pose, 0)
    if wall < room <= wall0:
        return "car in something" if pose == "car" else "in a wall"
    if pose in ("sit", "lie") and floor0 > .15:
        return _rest(floor - floor0)
    if abs(floor0) < STEP * .8 and abs(floor) > STEP:
        return "in the floor" if floor > 0 else "in the air"
    return None


def _rest(off):
    """What is wrong with a seat or a bed that lies so much higher than the old one."""
    if abs(off) < SEAT:
        return None
    return "no seat there" if off < 0 else "seat too high"


def troubles(path, folk):
    """For everybody that near() gave: what would be wrong with them at this file, or None."""
    doc, parts = glb.load(path)
    stops, seen = solid(path, doc, parts), Rays(*joined([(q[1], q[5]) for q in parts]))
    with np.load(STANDINS / f"{base(doc['nodes'][0]['name'])}.npz") as z:
        old = Rays(z["p"].astype(float), z["t"].astype(np.int64))
    pose, p, turn, ground = np.array([f[0] for f in folk]), np.array([f[2] for f in folk]), np.array([f[3] for f in folk]), np.array([f[5] for f in folk])
    rests, cars = np.isin(pose, ("sit", "lie")), pose == "car"
    now = np.where(rests, floors(seen, p, ground), floors(stops, p, ground)), np.where(cars, _dents(stops, p, turn), walls(stops, p))
    was = floors(old, p, ground), np.where(cars, _dents(old, p, turn), walls(old, p))
    return [_trouble(pose[k], (was[0][k], was[1][k]), (now[0][k], now[1][k])) for k in range(len(folk))]


def joined(pieces):
    """Several pieces, each points and triangles, as one."""
    shift = np.cumsum([0] + [len(p) for p, _ in pieces])
    return np.concatenate([p for p, _ in pieces]), np.concatenate([t + o for (_, t), o in zip(pieces, shift)])


def solid(path, doc, parts):
    """The triangles a player walks into, as the walkthrough reads them from the file."""
    data = path.read_bytes()
    start, pieces = 28 + int.from_bytes(data[12:16], "little"), []
    for k, part in zip(doc["nodes"][0]["extras"].get("solid", []), parts):
        v = doc["bufferViews"][k]
        if k >= 0 and v["byteLength"]:
            pieces.append((part[1], np.frombuffer(data, np.uint32, v["byteLength"] // 4, start + v["byteOffset"]).astype(np.int64).reshape(-1, 3)))
    return Rays(*joined(pieces))


def told(name, path):
    """Lines for the screen: who comes to a model, and if the file is there, who would be in trouble with it. And how many are."""
    with np.load(STANDINS / f"{name}.npz") as z:
        low, high = z["p"].min(0), z["p"].max(0)
    if path.exists():
        box = np.array([(q[1].min(0), q[1].max(0)) for q in glb.load(path)[1]])
        low, high = np.minimum(low, box[:, 0].min(0)), np.maximum(high, box[:, 1].max(0))
    folk, copies = near(name, low, high)
    lines = [f"{name}: {copies} {'copy' if copies == 1 else 'copies'} on the islands, {len(folk)} places of people and cars"] + _listed(folk)
    wrong = _sorted(troubles(path, folk), folk) if path.exists() and folk else {}
    for why, mine in sorted(wrong.items()):
        lines.append(f"    ! {why}: {len(mine)}. " + "; ".join(f"{who} {where}" for who, where in _spots(mine, 8)))
    return lines, sum(len(mine) for mine in wrong.values())


def _sorted(why, folk):
    """Those in trouble, by what is wrong with them."""
    out = {}
    for what, one in zip(why, folk):
        if what:
            out.setdefault(what, []).append(one)
    return out


def _listed(folk, most=10):
    """One line for each way of being there."""
    out = []
    for pose in ("stand", "sit", "lie", "low", "walk", "car"):
        mine = [f for f in folk if f[0] == pose]
        if mine:
            spots = _spots(mine, most, 2. if pose == "walk" else .5)
            out.append(f"    {pose:5s} {len(mine):4d}: " + "; ".join(f"{who} {where}" for who, where in spots))
    return out


def _spots(folk, most, apart=.5):
    """Some of the places, no two alike, with the name of somebody who is there."""
    seen = {}
    for _, who, p, _, copy, _ in folk:
        seen.setdefault(tuple((p / apart).round().astype(int)), (who, f"({p[0]:.1f}, {p[1]:.1f}, {p[2]:.1f})" + (f" copy {copy + 1}" if copy else "")))
    rest = [("and", f"{len(seen) - most} more places")] if len(seen) > most else []
    return list(seen.values())[:most] + rest
