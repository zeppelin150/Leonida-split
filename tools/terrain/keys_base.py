"""Merryweather Key: barracks, armory, boat basin, shooting range and obstacle course.

Spots use the same coordinates as layout_cayo_third.py, 2 m to the unit, so distances here are
written in metres and halved. Models that start with cayo_mw_ are ours to make: nothing in the
name index is called a barracks or an obstacle course.
"""
from layout_cayo_third import at

TYPES = {
    "barracks": ((30, 11, 7), "base", ["cayo_mw_barracks_01"]),
    "mess_hall": ((26, 13, 6), "base", ["cayo_mw_mess_hall_01"]),
    "armory": ((20, 12, 5), "base", ["cayo_mw_armory_01"]),
    "guard_tower": ((4, 4, 10), "base", [f"lo_pri_01_guardtower_{n:02d}" for n in (1, 3, 4, 5, 6, 9, 10, 11)]),
    "boat_shelter": ((18, 14, 6), "work", ["ma_mar_03_boathouse"]),
    "fuel_tank": ((5, 5, 5), "work", ["prop_am_tank_fuel_03a", "prop_am_tank_fuel_04a"]),
    "gofast": ((2.8, 12.5, 2), "boat", ["squalo"]),
    "flagpole": ((.6, .6, 11), "base", ["prop_am_flagpole_02a"]),
    "range_shelter": ((36, 6, 4), "base", ["cayo_mw_range_shelter_01"]),
    "berm": ((44, 9, 4.5), "base", ["cayo_mw_range_berm_01"]),
    "side_berm": ((66, 4, 2.4), "base", ["cayo_mw_range_side_01"]),
    "target": ((.7, .3, 1.9), "base", ["prop_am_target_criminal_01b", "prop_am_target_criminal_03b", "prop_am_target_comp_01a", "prop_am_target_comp_04a"]),
    "sandbags": ((3, 1, 1), "base", ["prop_am_range_sandbag_04a"]),
    "gabion": ((4, 1.4, 1.6), "base", ["prop_am_military_gabion_02a"]),
    "course_hurdles": ((6, 9, 1.1), "base", ["cayo_mw_course_hurdles_01"]),
    "course_wall": ((6, 1.4, 2.8), "base", ["cayo_mw_course_wall_01"]),
    "course_beams": ((6, 8, 1), "base", ["cayo_mw_course_beams_01"]),
    "course_bars": ((4, 9, 2.7), "base", ["prop_am_beach_bars_monkey_01a"]),
    "course_crawl": ((6, 10, .8), "base", ["cayo_mw_course_crawl_01"]),
    "course_net": ((6, 5, 6), "base", ["cayo_mw_course_net_01"]),
    "course_ropes": ((8, 2, 6), "base", ["cayo_mw_course_ropes_01"]),
    "course_pipes": ((5, 5, 1.2), "base", ["cayo_mw_course_pipes_01"]),
    "course_tyres": ((4, 6, .4), "base", ["cayo_mw_course_tyres_01"]),
}
NOT_BUILDINGS = {"gofast", "flagpole", "berm", "side_berm", "target", "sandbags", "gabion", "fuel_tank", *[k for k in TYPES if k.startswith("course_")]}


def one(kind, x, y, heading):
    return (kind, *at((x, y))[0], heading)


RANGE = (1121, 154)         # middle of the firing line; everyone shoots east, over open water
LANES = [-15, -9, -3, 3, 9, 15]


def shooting_range():
    x, y = RANGE
    out = [one("range_shelter", x, y, 90), one("berm", x + 39, y, 270), one("side_berm", x + 20, y - 12, 180), one("side_berm", x + 20, y + 12, 0)]
    for n, lane in enumerate(LANES):
        out.append(one("sandbags", x + 2.6, y + lane / 2, 90))
        out += [one("target", x + metres / 2, y + lane / 2, 270) for metres in (15 + n % 2 * 4, 32 + n % 3 * 5, 58)]
    return out


def obstacle_course():
    """Out along the north lane, round the net, and back along the south one."""
    out_leg = ["course_tyres", "course_hurdles", "course_wall", "course_beams", "course_crawl", "course_net"]
    back = ["course_ropes", "course_pipes", "course_bars", "course_wall", "course_hurdles", "course_tyres"]
    legs = [one(k, 1123 + n * 8.6, 186, 90) for n, k in enumerate(out_leg)]
    return legs + [one(k, 1166 - n * 8.6, 202, 270) for n, k in enumerate(back)]


PIECES = [
    one("barracks", 1048, 138, 180), one("barracks", 1068, 138, 180), one("mess_hall", 1090, 138, 180),
    one("barracks", 1048, 193, 0), one("barracks", 1068, 193, 0), one("armory", 1090, 193, 0),
    one("office", 1037, 164, 90), one("flagpole", 1050, 164, 90),
    one("boat_shelter", 1062.5, 113, 0), one("boat_shelter", 1087.5, 113, 0), one("boathouse", 1115, 113, 0),
    one("fuel_tank", 1038, 113, 0), one("fuel_tank", 1042, 113, 0),
    one("guard_tower", 1025, 46, 0), one("guard_tower", 1087, 46, 0), one("guard_tower", 1137, 96, 90), one("guard_tower", 922, 232, 180),
    one("gabion", 935.5, 230, 180), one("gabion", 918, 226, 180), *shooting_range(), *obstacle_course(),
]
# no trees on the range, the obstacle course or the quay
OPEN = [at((1117, 142), (1164, 142), (1164, 166), (1117, 166)), at((1118, 179), (1170, 179), (1170, 209), (1118, 209)),
        at((1032, 108), (1128, 108), (1128, 119), (1032, 119))]
# docks off the quay: start, heading, sections, what is moored
MARINAS = [(*at((x, 114))[0], 0, 2, "gofast") for x in (1050, 1075, 1100)]
