"""Staging for what happens ashore: the bank, the raid, the dealer, the house parties and the pickpockets."""
import math

from event_ground import bearing, turned
from event_streets import joined, travelled


def last(pts, metres):
    """The end of a route."""
    out = [pts[-1]]
    for p in reversed(pts[:-1]):
        out.append(p)
        if travelled(out) > metres:
            break
    return out[::-1]


def pull_over(streets, spot, side=2.2, reach=60.0, along=0.0):
    """A parking spot at the edge of the nearest lane: (spot, heading, the lane point beside it)."""
    _, n, i = streets.near(spot, reach)[0]
    pts, heading = streets.lanes[n]["pts"], streets.heading(n, i)
    p = turned(pts[i], heading, side, along)
    return [p[0], p[1], pts[i][2]], round(heading, 1), pts[i]


# ---- the bank ----

BLOCKADE = [(-16.0, -1.5, 78), (-8.6, 1.2, 112), (8.0, .6, 70), (15.4, 2.0, 104), (22.5, -2.0, 60)]          # police cars: along the street, across it, turn


def blockade(ground, streets, item, across):
    """Police cars drawn up in front of the bank: their way there, how they stop, and the two officers behind each."""
    station, cars = ground.item("police")["pos"], []
    for n, (x, y, turn) in enumerate(BLOCKADE):
        stop = ground.at(item, x, across + y)
        come = last(streets.route((station, (-1400, -110), (-830, -745))[n % 3], stop, 60), 330)
        crew = [ground.at(item, x + dx, across + y + 2.5 + abs(dx) * .1) for dx in (-1.5, 1.4)]
        cars.append(dict(path=joined(come[:-1], [stop]), stop=stop, heading=round((item["heading"] + turn) % 360, 1), crew=crew, late=round(n * 1.7 + n % 2 * 1.1, 1)))
    return cars


def armour(ground, streets, item, across):
    """The APC's way in from Merryweather Key, and where it stops."""
    road = next(r for r in ground.island.plan["roads"] if r["name"] == "Merryweather Rd")
    down = [[p[0], p[1], p[2]] for p in reversed(road["pts"])]
    stop = ground.at(item, -.6, across + 3.4)
    return joined(down, streets.route(down[-1], stop, 60), [stop]), stop


def bank(ground, streets):
    item = ground.item("bank")
    across = street_ahead(ground, item)
    centre = ground.at(item, 0, across)
    cars = blockade(ground, streets, item, across)
    apc, stop = armour(ground, streets, item, across)
    people = civilians(ground, item, across)
    inside = [ground.at(item, x, y, .22) for x, y in ((-6.4, 8.6), (-3.1, 8.7), (.2, 8.2), (3.1, 8.7), (6.3, 8.6), (2.0, 3.2))]
    floor = [ground.at(item, x, y, .22) for x, y in ((-5.6, 2.2), (-2.4, 1.0), (-.4, 4.4), (5.8, .8), (-6.8, 5.4))]
    medics = [dict(path=last(streets.route((-900, -900) if s < 0 else (-1500, -120), ground.at(item, s * 34, across), 60), 380)) for s in (1, -1)]
    return dict(pos=item["pos"], facing=item["heading"], across=round(across, 2), centre=centre, police=cars, apc=apc, apc_stop=stop, civilians=people, robbers=inside, floor=floor, ambulances=medics, zone=[*centre, 85.0],
                sidewalk=[ground.at(item, x, 12.6) for x in (-7, -3, 3.4, 7.2)])


def street_ahead(ground, item):
    """How far in front of a building the middle of its street is."""
    x, y, _ = ground.at(item, 0, item["size"][1] / 2 + 9)
    _, _, p = ground.road_near(x, y)
    a = math.radians(item["heading"])
    return (p.x - item["pos"][0]) * math.sin(a) + (p.y - item["pos"][1]) * math.cos(a)


def civilians(ground, item, across, count=20):
    """People caught in the street: where they stand and which way they run."""
    out, dice = [], ground.dice
    for n in range(count):
        x, y = dice.uniform(-24, 26), across + dice.choice((-10.5, -9.6, 9.4, 10.6, -4, 5)) + dice.uniform(-.8, .8)
        way = 1 if x > 0 else -1
        out.append(dict(at=ground.at(item, x, y), flee=[ground.at(item, x, y), ground.at(item, x + way * 22, y * .8 + across * .2), ground.at(item, x + way * dice.uniform(66, 92), across + dice.uniform(-9, 9))], hit=n % 4 == 1))
    return out


# ---- the raid ----

STAIR = 17.0          # how far each stair is from the middle of the flats


def climb(ground, flats, side, front, gallery):
    """Up one of the two outside stairs and along the gallery to the door."""
    steps = ((side * STAIR, front + 3.7, .1), (side * STAIR, front - .2, gallery), (side * (STAIR - .6), front - .9, gallery), (side * 1.3, front - .9, gallery))
    return [ground.at(flats, side * STAIR, front + 4.6), *(turned(flats["pos"], flats["heading"], *step) for step in steps)]


def raiders(ground, streets, flats, across, gallery):
    """The two vans, the one with further to go first: where they stop, where the men stand and how they climb."""
    stops = [ground.at(flats, s * (STAIR - 1.5), across - 2.0) for s in (1, -1)]
    ways = [streets.route((1184, 330), stop, 45) for stop in stops]
    order = sorted((0, 1), key=lambda n: -travelled(ways[n]))
    vans = []
    for n in order:
        s = (1, -1)[n]
        side = [ground.at(flats, s * (STAIR - 1.5) + k * 1.1 - 1.6, across - 4.6) for k in range(4)]
        vans.append(dict(path=joined(last(ways[n], 420), [stops[n]]), stop=stops[n], side=side, climb=climb(ground, flats, s, flats["size"][1] / 2, gallery)))
    return vans, stops


def raid(ground, streets):
    flats = max((i for i in ground.island.items if i["type"] == "raised_flats" and street_ahead(ground, i) < 24), key=lambda i: i["pos"][0])
    flats.update(type="raid_flats", model="cayo_ls_raised_flats_raid_01", name="Raised flats")
    across = street_ahead(ground, flats)
    gallery, front = 3.72, flats["size"][1] / 2
    vans, stops = raiders(ground, streets, flats, across, gallery)
    rooms = [turned(flats["pos"], flats["heading"], x, y, gallery) for x, y in ((-3.2, .4), (-4.8, 1.8), (.9, -2.4), (3.4, -2.8), (4.8, 1.2), (-1.0, -3.6), (3.0, 2.6))]
    inside = [turned(flats["pos"], flats["heading"], x, y, gallery) for x, y in ((0, 3.4), (-1.2, 2.6), (1.1, 2.4), (-2.4, 1.2))]
    door = turned(flats["pos"], flats["heading"], -.55, front - 1.78, gallery)
    sheriff = ground.item("sheriff")["pos"]
    caught = streets.route(vans[0]["stop"], (sheriff[0] + 60, sheriff[1] - 20), 60)
    block = street_block(ground, flats, across)
    yard, gate = ground.yard_off_street(flats["pos"], 130, 420)
    loop = joined(streets.route(vans[1]["stop"], block, 40), streets.route(block, gate, 40), [gate, yard])
    away = joined([yard, gate], streets.route(gate, (1660, 900), 60))
    police = [last(streets.route(sheriff, stops[0], 90), 520), last(streets.route(sheriff, stops[1], 90), 460), last(streets.route((1190, 60), caught[-1], 60), 400), last(streets.route((900, 330), caught[-1], 70), 300)]
    return dict(pos=flats["pos"], facing=flats["heading"], across=round(across, 2), vans=vans, rooms=rooms, inside=inside, door=dict(title="event/flat_door/0", at=door, heading=flats["heading"]),
                caught=caught, loop=loop, yard=yard, yard_heading=bearing(yard, gate), away=away, police=police, zone=[*stops[0][:3], 70.0])


def street_block(ground, flats, across):
    """A spot on the far side of the block, so the second van has to go round it."""
    x, y, _ = ground.at(flats, 0, across + 82)
    _, _, p = ground.road_near(x, y)
    return p.x, p.y


# ---- the dealer ----

def dealer(ground, streets):
    floor, house = ground.item("dance_floor"), ground.item("stash_house")
    spot = ground.at(floor, 9.6, 1.5)
    buyers = [ground.at(floor, x, y) for x, y in ((3, 2), (-4, 4), (5, -5), (-2, -3), (1, 6), (6, 6))]
    jeep, heading, lane = pull_over(streets, (floor["pos"][0] + 20, floor["pos"][1] - 75), 2.4, 110)
    across = street_ahead(ground, house)
    kerb, turn, beside = pull_over(streets, ground.at(house, 2, across - 3), 2.0, 40)
    gate = ground.at(house, 0, house["size"][1] / 2 + 1.9)
    porch = [turned(house["pos"], house["heading"], 0, y, z) for y, z in ((house["size"][1] / 2 + .9, .15), (house["size"][1] / 2 - .4, .62), (5.0, .62), (3.0, .62), (.4, .62), (-1.2, .62))]
    lab = [turned(house["pos"], house["heading"], x, y, .62) for x, y in ((-3.6, -3.2), (1.9, -4.4), (-3.5, -6.4))]
    return dict(spot=spot, facing=round((floor["heading"] + 270) % 360, 1), buyers=buyers, to_jeep=ground.walk(spot, turned(jeep, heading, -1.5, 0)), jeep=jeep, jeep_heading=heading,
                drive=joined([jeep], streets.route(lane, beside, 20, heading), [kerb]), kerb=kerb, kerb_heading=turn, to_door=joined(ground.walk(turned(kerb, turn, -1.6, 0), gate), porch), lab=lab, house=house["pos"], house_facing=house["heading"])


# ---- the house parties ----

VENUES = [("Livestock Island", ("duplex", "raised_home", "trailer")), ("New Town", ("house", "stilt")), ("Midtown", ("house",)), ("Villa Bahama", ("house", "cottage"))]


def dance_spot(ground, house, size):
    """The open ground beside a house where the most people fit."""
    x, y = house["pos"][:2]
    spots = ground.crowd(x, y, size + 2.5, size + 12, 14, room=1.4, apart=3.0) or ground.crowd(x, y, size + 1, size + 15, 1)
    return max(spots, key=lambda s: len(ground.crowd(s[0], s[1], 1, 7.5, 45)))


def house_parties(ground, streets):
    """Five in a night, starting on Livestock Island and ending at a big house in Old Town."""
    found = [roomiest(ground, district, kinds) for district, kinds in VENUES]
    found.append(ground.item("unique", name="Cigar Baron's House"))
    out = []
    for n, house in enumerate(found):
        size = max(house["size"][:2]) / 2
        music = dance_spot(ground, house, size)
        guests = ground.crowd(*music[:2], 1.2, 8.0, 30 + n * 4) + ground.crowd(*house["pos"][:2], size + .8, size + 9, 6)
        front = ground.at(house, 0, street_ahead(ground, house))
        cars = [pull_over(streets, front, 2.1, 60, 7.4 * (k - 1.5)) for k in range(4)]
        out.append(dict(name=house.get("name") or f"House party, {house['district']}", district=house["district"], pos=house["pos"], heading=house["heading"], size=house["size"], guests=guests, music=music,
                        ways=[ground.walk(turned(*cars[k % 4][:2], 1.6, 0), spot) for k, spot in enumerate(guests)],
                        cars=[dict(at=c[0], heading=c[1]) for c in cars], lane=cars[1][2], lane_heading=cars[1][1]))
    for here, there in zip(out, out[1:]):
        here["drive"] = joined(streets.route(here["lane"], there["lane"], 25, here["lane_heading"], there["lane_heading"]))
    return out


def roomiest(ground, district, kinds):
    """The house in a district with the most open ground round it."""
    houses = [i for i in ground.island.items if i["type"] in kinds and i["district"] == district and street_ahead(ground, i) < 30]
    picks = ground.dice.sample(houses, min(45, len(houses)))
    return max(picks, key=lambda i: len(ground.crowd(*i["pos"][:2], max(i["size"][:2]) / 2 + .8, max(i["size"][:2]) / 2 + 13, 24)) - .1 * street_ahead(ground, i))


# ---- the pickpockets ----

APRON, PLAZA = (-1627, -134), (-1500, -38)          # where the cruise passengers come ashore, and where they go


def pickpockets(ground, streets):
    trailer = ground.item("hideout")
    marks = [*ground.crowd(*APRON, 0, 26, 13, .7, 2.2), *ground.crowd(*PLAZA, 2, 34, 13, .7, 2.6)]
    posts = [*ground.crowd(*APRON, 12, 30, 3, .7, 12), *ground.crowd(*PLAZA, 14, 34, 3, .7, 12)]
    squad = [pull_over(streets, spot, 2.2, 120, k * 7.0) for k, spot in enumerate(((-1570, -150), (-1570, -150), (-1470, -110)))]
    car, heading, lane = pull_over(streets, (-1395, -118), 2.2, 90)
    across = street_ahead(ground, trailer)
    kerb, turn, beside = pull_over(streets, ground.at(trailer, 0, across), 2.1, 60)
    porch = [turned(trailer["pos"], trailer["heading"], x, 0, z) for x, z in ((4.6, .1), (3.0, .75), (1.0, .77), (.3, .77))]
    parked = [turned(*s[:2], 1.5, 0) for s in squad]
    return dict(marks=marks, posts=posts, to_squad=[ground.walk(m, min(parked, key=lambda p: math.dist(p[:2], m[:2]))) for m in marks], squad=[dict(at=s[0], heading=s[1]) for s in squad], start=[ground.crowd(*APRON, 5, 40, 1, .7)[0], ground.crowd(*PLAZA, 5, 40, 1, .7)[0]],
                to_car=ground.walk(PLAZA, turned(car, heading, -1.5, 0)), car=car, car_heading=heading, drive=joined([car], streets.route(lane, beside, 25, heading), [kerb]), kerb=kerb, kerb_heading=turn,
                to_door=joined(ground.walk(turned(kerb, turn, -1.6, 0), porch[0]), porch), table=turned(trailer["pos"], trailer["heading"], -.5, -.2, .75 + .76), trailer=trailer["pos"], trailer_heading=trailer["heading"])
