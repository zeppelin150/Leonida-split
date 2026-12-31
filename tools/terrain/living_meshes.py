"""People, animals and moving vehicles as meshes, and lists of where each copy goes.

Still ones are written like plants: x, y, z, heading, scale. Moving animals, boats and aircraft
go round a circle, worked out on the graphics card, so each needs only its centre and circle.
"""
import math
import random

import keys_catalog
import keys_vehicles
import kit_outer
import kit_people
import kit_shark
import kit_vehicles
import kit_wildlife
from kit_parts import Builder

LOOKS = {"pig": 3, "iguana": 3, "cat": 3, "dog": 3, "diver": 3}
CRAFT = {"gofast", "boat", "patrol_boat", "valkyrie", "light_plane", "business_jet", "commuter", "airliner", "rescue_heli"}
# how a kind moves its body: (side to side in metres, wing beat in metres); the rest hold still
MOTION = {"dolphin": (.05, 0), "manatee": (.03, 0), "sea_turtle": (0, .10), "eagle_ray": (0, .22), "stingray": (0, .12), "jellyfish": (0, .05), "sea_snake": (.12, 0), "shark": (.10, 0), "hammerhead": (.16, 0),
          "grouper": (.04, 0), "diver": (.05, 0), "gull": (0, .22), "pelican": (0, .28), "vulture": (0, .05), "frigatebird": (0, .05)}
SCALE = {"pig": (.55, 1.15), "iguana": (.6, 1.15), "crocodile": (.7, 1.25), "manatee": (.7, 1.1), "shark": (.8, 1.3)}


def person(b, pose, role, look):
    kit_people.POSES[pose](b, role, look)
    colours = kit_people.colours(role, look)
    b.paints = [colours.get(p, p) for p in b.paints]


def jet_ski(b, n):
    b.box("hull", -.45, -1.4, -.25, .45, .7, .35)
    b.face("mailblue", (-.45, .7, .35), (.45, .7, .35), (0, 1.6, .3))
    b.face("hull", (-.45, .7, -.25), (0, 1.6, .3), (-.45, .7, .35))
    b.face("hull", (.45, .7, -.25), (.45, .7, .35), (0, 1.6, .3))
    b.box("rubber", -.2, -1.2, .35, .2, .1, .62)
    b.box("mailblue", -.3, .1, .35, .3, .6, .8)
    start, first = len(b.verts), len(b.paints)
    person(b, "sit", "beach", n % 6)
    b.verts[start:] = [(x, y - .5, z + .12) for x, y, z in b.verts[start:]]
    assert first < len(b.paints)


def draw(b, title):
    """A mesh from its title: person/pose/role/look, animal/kind/look, air/kind/look or car/kind/look."""
    import placed_meshes
    family, kind, *rest = title.split("/")
    look = int(rest[-1])
    if family == "person":
        person(b, kind, rest[0], look)
    elif family == "car":
        kit_vehicles.draw(b, kind, keys_vehicles.TYPES[kind][0], look)
    elif family == "event":
        placed_meshes.drawing(kind)(b, *keys_catalog.TYPES[kind][0], look)
    elif kind == "jet_ski":
        jet_ski(b, look)
    elif kind == "martillo":
        kit_shark.martillo(b)
    elif kind == "diver":
        kit_outer.diver(b, look)
    elif kind in CRAFT:
        placed_meshes.drawing(kind)(b, *keys_catalog.TYPES[kind][0], look)
    else:
        kit_wildlife.draw(b, kind, look, family == "air")
    return look


def spread(dice, reach):
    return dice.gauss(0, reach * .5)


def flock_still(g, dice, out):
    x, y, z = g["at"]
    for n in range(g["count"]):
        title = f"animal/{g['kind']}/{dice.randrange(LOOKS.get(g['kind'], 1))}"
        dx, dy = (spread(dice, g["spread"]), spread(dice, g["spread"])) if n else (0, 0)
        out.setdefault(title, []).extend((round(x + dx, 2), round(y + dy, 2), z, dice.randrange(360), round(dice.uniform(*SCALE.get(g["kind"], (.85, 1.15))), 2)))


def rides(kind):
    return kind in CRAFT or kind == "jet_ski"


def swim_depth(g, dice):
    """Height of one member of a group. Swimmers stay under the surface."""
    z = g["at"][2]
    if g["flat"] or g["count"] == 1:
        lift = 0
    else:
        lift = spread(dice, min(g["spread"] * .5, 1.6))
    return z + lift if z > 0 or rides(g["kind"]) else min(z + lift, -.35)


def place_in_group(g, n, radius, dice):
    """Angle ahead of the group's leader: manatees keep apart, the rest bunch up."""
    if g["kind"] == "manatee":
        return n * math.tau / g["count"] + dice.uniform(-.4, .4)
    return spread(dice, g["spread"]) / radius if g["count"] > 1 else 0


def flock_moving(g, dice, out):
    """x, y, z of the centre, then radius, turn rate, starting angle and size of each one."""
    kind, start = g["kind"], dice.uniform(0, math.tau)
    turn = dice.choice((1, -1)) * g["speed"] / max(g["radius"], 1.5)
    still = (0, 0) if rides(kind) else (.03, 0)
    for n in range(g["count"]):
        radius = max(1.2, g["radius"] + (spread(dice, g["spread"]) if g["count"] > 1 else 0))
        title = f"{'air' if g['mode'] == 'fly' else 'animal'}/{kind}/{dice.randrange(LOOKS.get(kind, 1))}"
        entry = out.setdefault(f"{title}@{g['when']}" if "when" in g else title, dict(motion=MOTION.get(kind, still), leap=g["mode"] == "leap", items=[]))
        size = 1 if kind in CRAFT else round(dice.uniform(*SCALE.get(kind, (.85, 1.15))), 2)
        entry["items"] += [*g["at"][:2], round(swim_depth(g, dice), 2), round(radius, 2), round(turn, 4), round(start + place_in_group(g, n, radius, dice), 3), size]


def standing(people, dice):
    """People in one place, grouped by their hours and what they are doing."""
    crowds = {}
    for pose, role, x, y, z, heading, when, act in people:
        group = crowds.setdefault(f"{when}/{act}", {})
        group.setdefault(f"person/{pose}/{role}/{dice.randrange(6)}", []).extend((x, y, z, heading, round(dice.uniform(.92, 1.05), 2)))
    return crowds


def on_the_move(life):
    """Everything that follows a line, with the mesh each one uses."""
    walkers = [[line, start, way, f"person/stand/{role}/{look}", speed, when] for line, start, way, role, look, speed, when in life["walkers"]]
    fleet = [[f"car/{kind}/{look % 5}", lane, along] for kind, look, lane, along in life["fleet"]]
    routines = [dict(title=f"person/stand/{person['role']}/{person['look']}", day=person["day"]) for person in life["routines"]]
    boats = [dict(boat, title=f"animal/{boat['kind']}/0") for boat in life["boats"]]
    flights = dict(life["flights"], planes=[dict(plane, title=f"animal/{plane['kind']}/{n % 2}") for n, plane in enumerate(life["flights"]["planes"])])
    return dict(walkers=walkers, fleet=fleet, routines=routines, boats=boats, flights=flights, bus="car/bus/0", fleet_boats=life.get("fleet_boats", []))


def lists(life):
    """Everything alive or moving, sorted by mesh."""
    dice, still, moving = random.Random("life"), {}, {}
    crowds = standing(life["people"], dice)
    for g in life["wildlife"]:
        (flock_still if g["mode"] == "stay" else flock_moving)(g, dice, still if g["mode"] == "stay" else moving)
    return dict(still=still, moving=moving, crowds=crowds, **on_the_move(life), **{k: life[k] for k in ("hours", "walk_lines", "lanes", "buses")})


def afloat(data):
    """Meshes for the fleet and whoever is aboard."""
    return {title for boat in data["fleet_boats"] for title in (boat["title"], *[c[0] for c in boat["crew"]])}


def meshes(data, extra=()):
    """One mesh per title used in the lists, and any others asked for."""
    import placed_meshes
    titles = {*extra, *afloat(data), *data["still"], *[t.split("@")[0] for t in data["moving"]], *[w[3] for w in data["walkers"]], *[t for group in data["crowds"].values() for t in group], *[p["title"] for p in data["routines"] + data["boats"] + data["flights"]["planes"]], *[c[0] for c in data["fleet"]], data["bus"]}
    out = {}
    for title in sorted(titles):
        b = Builder()
        look = draw(b, title)
        out[title] = placed_meshes.to_mesh(title.replace("/", "-"), b, look)
    return out


def moving_places(data):
    for title, entry in data["moving"].items():
        for i in range(0, len(entry["items"]), 7):
            x, y, z, radius, turn, angle, size = entry["items"][i:i + 7]
            yield title.split("@")[0], x + math.cos(angle) * radius, y - math.sin(angle) * radius, z, math.degrees(angle) + (180 if turn > 0 else 0), size


def on_line(title, pts, along):
    n = min(int(along * (len(pts) - 1)), len(pts) - 2)
    a, c = pts[n], pts[n + 1]
    return title, *a[:3], math.degrees(math.atan2(c[0] - a[0], c[1] - a[1])), 1


def holding_still(data):
    for group in [data["still"], *data["crowds"].values()]:
        for title, flat in group.items():
            for i in range(0, len(flat), 5):
                yield title, *flat[i:i + 5]


def along(leg, hour):
    """Where a boat is on a leg it has begun, or None once it has got to the end."""
    left = (hour - leg["at"]) * 60 * leg["speed"]
    for a, c in zip(leg["pts"], leg["pts"][1:]):
        step = math.dist(a, c)
        if left < step:
            t = left / step
            return a[0] + (c[0] - a[0]) * t, a[1] + (c[1] - a[1]) * t, leg.get("hold", math.degrees(math.atan2(c[0] - a[0], c[1] - a[1])))
        left -= step
    return None


def lying(leg):
    """Where a leg leaves a boat, and how it lies there."""
    return *leg["pts"][-1], leg["rest"] or 0


def under_way(boat, hour=10.0):
    """Where a boat of the fleet is at an hour of its first day: x, y, heading, or nothing if it isn't here."""
    begun, last = [leg for leg in boat["legs"] if leg["at"] <= hour], boat["legs"][-1]
    if not begun:
        return None if boat["passing"] else (*boat["legs"][0]["pts"][0], last["rest"] or 0)
    left = boat["passing"] and begun[-1] is last
    return along(begun[-1], hour) or (None if left else lying(begun[-1]))


def at_sea(data):
    """The fleet at mid-morning, with everyone aboard."""
    for boat in data["fleet_boats"]:
        now = under_way(boat)
        if now:
            x, y, heading = now
            yield boat["title"], x, y, 0.0, heading, 1
            a = math.radians(heading)
            for title, dx, dy, dz, turn, *_ in boat["crew"]:
                yield title, x + math.cos(a) * dx + math.sin(a) * dy, y - math.sin(a) * dx + math.cos(a) * dy, dz, heading + turn, 1


def places(data):
    """Every copy where it stands at mid-morning: title, x, y, z, heading, size. For Blender."""
    yield from at_sea(data)
    yield from holding_still(data)
    yield from moving_places(data)
    yield from (on_line(title, data["lanes"][lane]["pts"], along) for title, lane, along in data["fleet"])
    yield from (on_line(w[3], data["walk_lines"][w[0]][::w[2]], min(w[1], .99)) for w in data["walkers"])
    yield from ((*on_line(boat["title"], boat["pts"], start)[:5], boat.get("size", 1)) for boat in data["boats"] for start in boat["starts"])
    yield from ((plane["title"], *plane["stand"], 180, 1) for plane in data["flights"]["planes"])
    stops = [(person["title"], person["day"][6]) for person in data["routines"]]
    yield from ((title, *now["path"][-1], now["heading"], 1) for title, now in stops)


def waiting(events):
    """The things the events use, where each one starts out: title, spot, heading. For Blender."""
    def heading(line):
        return math.degrees(math.atan2(line[1][0] - line[0][0], line[1][1] - line[0][1]))
    flight, raid, dealer, sea = events["flight"], events["raid"], events["dealer"], events["smugglers"]
    yield "event/jumbo/0", flight["track"][0][:3], 90
    yield "event/wreck_jumbo/0", flight["rest"], flight["heading"]
    yield "event/apc/0", events["bank"]["apc"][0], heading(events["bank"]["apc"])
    for car in events["bank"]["police"]:
        yield "car/police_car/0", car["path"][0], heading(car["path"])
    for van in raid["vans"]:
        yield "car/van/0", van["path"][0], heading(van["path"])
    yield "car/sedan/1", raid["yard"], raid["yard_heading"]
    yield "car/open_jeep/0", dealer["jeep"], dealer["jeep_heading"]
    yield "event/yacht/1", events["yacht"]["at"], events["yacht"]["heading"]
    yield "event/salvage_barge/0", events["yacht"]["barge"][0], heading(events["yacht"]["barge"])
    yield "event/narco_boat/0", sea["chase"][0], heading(sea["chase"])
    yield "event/narco_sub/0", sea["sub"][0], heading(sea["sub"])
    for leaf in events["doors"]:
        yield leaf["title"], leaf["at"], leaf["heading"]


def build(placed):
    """Adds everything alive or moving to a Blender scene, at its starting place."""
    import bpy

    import placed_meshes
    data = lists(placed["life"])
    staged = list(waiting(placed["events"])) if "bank" in placed["events"] else []
    made, home = meshes(data, [s[0] for s in staged]), placed_meshes.group(bpy.context.scene.collection, "people_animals_traffic")
    for title, (x, y, z), heading in staged:
        thing = bpy.data.objects.new(title.replace("/", "-"), made[title])
        thing.location, thing.rotation_euler = (x, y, z), (0, 0, -math.radians(heading))
        ready = bpy.data.collections.get("waiting_for_events") or placed_meshes.group(bpy.context.scene.collection, "waiting_for_events")
        ready.objects.link(thing)
    groups = {}
    for title, x, y, z, heading, size in places(data):
        family = "_".join(title.split("/")[:2])
        folder = groups.get(family) or groups.setdefault(family, placed_meshes.group(home, family))
        thing = bpy.data.objects.new(title.replace("/", "-"), made[title])
        thing.location, thing.rotation_euler, thing.scale = (x, y, z), (0, 0, -math.radians(heading)), (size,) * 3
        folder.objects.link(thing)
