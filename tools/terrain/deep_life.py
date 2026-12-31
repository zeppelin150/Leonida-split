"""What lives and lies in the blue holes: reef on the upper ledges, sharks lower down, and things people lost."""
import math

import deep_holes
import event_sea

UPPER = ("coral_fan", "coral_brain", "coral_staghorn", "sponge", "sea_rock")
LOWER = ("sponge", "sea_rock", "sea_rock")
SUNK_SUBS = [("blue_hole", 3, 2.1)]          # hole, which ledge, and in which direction


def on_ledge(key, tier, a, share=.5):
    """A spot part of the way across a ledge, and its height."""
    hole = deep_holes.HOLES[key]
    _, inner, outer = deep_holes.ledges(key)[tier]
    r = (inner + (outer - inner) * share) * deep_holes.wobble(hole, a)
    x, y = hole["centre"][0] + math.cos(a) * r, hole["centre"][1] + math.sin(a) * r
    return x, y, round(deep_holes.bottom(hole, x, y) + .3, 2)


def rim_garden(far, key, count):
    """Coral thick round the lip."""
    hole = deep_holes.HOLES[key]
    for _ in range(count):
        a = far.dice.uniform(0, math.tau)
        r = hole["rim"] * deep_holes.wobble(hole, a) + deep_holes.lip(hole) * far.dice.uniform(.1, 1.9)
        x, y = hole["centre"][0] + math.cos(a) * r, hole["centre"][1] + math.sin(a) * r
        if far.z(x, y) < -1.1:
            far.plant(far.dice.choice(UPPER), x, y, None, round(far.z(x, y) + .15, 2))


def ledge_garden(far, key, each):
    for tier in range(len(deep_holes.HOLES[key]["tiers"])):
        kinds = UPPER if tier < 2 else LOWER
        for _ in range(int(each / (1 + tier * .8))):
            far.plant(far.dice.choice(kinds), *spot(far, key, tier))


def spot(far, key, tier):
    x, y, z = on_ledge(key, tier, far.dice.uniform(0, math.tau), far.dice.uniform(.15, .9))
    return x, y, None, z


def swimmers(far, key, table):
    x, y = deep_holes.HOLES[key]["centre"]
    for kind, z, count, spread, radius, speed in table:
        far.animals(kind, x, y, z, count, spread, radius, speed)


def run(far):
    """Puts the shafts in place and fills them."""
    for key, hole in deep_holes.HOLES.items():
        far.put(key, *hole["centre"], 0, 0.0, hole["name"])
        rim_garden(far, key, int(hole["rim"] * 4))
        ledge_garden(far, key, int(hole["rim"] * 1.6))
    swimmers(far, "blue_hole", [("yellowtail", -9, 60, 5, 44, 1.6), ("grunt", -20, 40, 4, 42, 1.0), ("grouper", -30, 4, 6, 30, .6), ("shark", -27, 4, 6, 33, 1.9), ("eagle_ray", -14, 4, 6, 38, 1.7),
                                ("hammerhead", -50, 9, 7, 24, 1.7), ("shark", -74, 3, 5, 19, 1.4), ("jellyfish", -68, 14, 9, 12, .2), ("jellyfish", -100, 9, 6, 8, .2), ("sea_turtle", -6, 3, 6, 50, .9)])
    swimmers(far, "el_ojo", [("grunt", -8, 40, 4, 25, .9), ("damselfish", -5, 40, 4, 30, .6), ("grouper", -24, 3, 5, 17, .5), ("shark", -40, 2, 4, 14, 1.3), ("jellyfish", -58, 9, 5, 7, .2), ("sea_turtle", -4, 2, 5, 22, .8)])
    swimmers(far, "back_door", [("grunt", -5, 30, 3, 10, .8), ("yellowtail", -9, 24, 3, 9, 1.1), ("shark", -17, 1, 1, 7, 1.0)])
    lost_things(far)


def lost_things(far):
    """A car that went in the lake with whoever was in it, and barrels nobody has come back for."""
    x, y = deep_holes.HOLES["el_ojo"]["centre"]
    far.prop("wreck_car", x + 5, y - 4, 40, -74.6)
    far.prop("wreck_car", *on_ledge("el_ojo", 1, 1.2)[:2], 110, on_ledge("el_ojo", 1, 1.2)[2])
    for k in range(5):
        px, py, z = on_ledge("el_ojo", 2, 3.6 + k * .12)
        far.prop("tyres" if k == 2 else "crates", px, py, k * 50, z)
    for key, tier, a in SUNK_SUBS:
        px, py, z = on_ledge(key, tier, a)
        far.put("wreck_narco_sub", px, py, -math.degrees(a), z + .1, "Narco sub")
    x, y, heading = event_sea.SUNK_SUB
    far.put("wreck_narco_sub", x, y, heading, far.z(x, y), "Narco sub")


def names():
    """Areas for the walkthrough's place label."""
    return [dict(name=h["name"], rings=[], around=[[[h["centre"][0] + sx * h["rim"] * 1.2, h["centre"][1] + sy * h["rim"] * 1.2] for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]]) for h in deep_holes.HOLES.values()]
