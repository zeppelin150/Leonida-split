#!/usr/bin/env python3
"""Populates Islas del Sol: buildings, boats, trees, vehicles, people and animals.

    python3 tools/terrain/populate_sol.py OUT_DIR

Run after generate.py and plan.py. Writes islas_del_sol_placements.json in the same form as
populate.py does for Cayo Hueso, so Blender and the engine export read both. Deterministic.
"""
import json
import pathlib
import sys

import numpy as np

import air_link
import event_fort
import event_rosa
import fleet_check
import keys_lawns
import keys_scatter
import level_lots
import populate
import press_ground
import rosa_blocks
import rosa_people
import rosa_places
import sea_cliffs
import seaplane_link
import sol_airport
import sol_cays
import sol_check
import sol_fleet
import sol_fort
import sol_golf
import sol_land
import sol_paving
import sol_rules
import sol_shore
import sol_sites
import sol_town
from fleet_plan import size_of
from regions import SOL


LAKE_REACH = 175.0          # the salt lake is pink out to here, which takes in all of it and none of the sea


class OpenWater:
    """Nothing but sea outside the map."""

    def __init__(self, height, size):
        self.size = size

    def ground(self, x, y, base=None):
        return -45.0 if base is None else base


def outer(island, shore):
    """What the engine asks about beyond the town: lights, lamps, parties and names."""
    light = next(i for i in island.items if i["type"] == "candy_light")
    x, y, z = light["pos"]
    lake = np.array(sol_land.PONDS["salina"]).mean(axis=0)
    return dict(lights=[[x, y, round(z + light["size"][2] - 4.0, 1)]], lake=[*(round(float(v), 1) for v in lake), LAKE_REACH], search=shore.search, lamps=shore.lamps, parties=shore.parties, areas=[dict(a, around=[[[round(v, 1) for v in p] for p in ring] for ring in a["around"]]) for a in shore.areas])


def report(island, town, points, fleet, missed):
    solid = [(i, s) for i, s in zip(island.items, island.shapes) if i["type"] not in ON_WATER]
    return dict(objects=len(island.items), points=len(points), vehicles=len(town["vehicles"]), props=len(town["props"]), paths=len(town["paths"]), people=len(town["life"]["people"]) + len(town["life"]["walkers"]), animals=sum(g["count"] for g in town["life"]["wildlife"]),
                traffic=len(town["life"]["fleet"]), fleet=len(fleet.boats), lots=len(island.lots), models=len(island.uses), not_placed=missed, in_water=[i["type"] for i, s in solid if not island.land.contains(s)][:12], on_road=populate.in_the_way(island, solid),
                overlapping=populate.overlaps([s for i, s in solid if i["type"] not in MAY_TOUCH]))


ON_WATER = {*keys_scatter.ON_WATER, "bungalow", "concrete_wreck", "stone_road", "sunk_plane", "cruise_pier", "light_plane", "private_heli", "seaplane", "grotto", "rock_window", "tide_pools", "sea_cliff", "lobster_boat", *rosa_places.OVER_WATER}


MAY_TOUCH = sol_sites.MAY_TOUCH | {"sea_cliff", "rock_window", "tide_pools", "dock", *rosa_places.TOUCHING}


def run(cfg, out):
    sol_rules.use()
    island = populate.Island(cfg, out, {}, [], OpenWater)
    roads = populate.streets(island)
    missed = sol_sites.place(island)
    sol_paving.forecourts(island)
    shore = sol_shore.run(island)
    sol_cays.run(island, shore)
    rosa_places.run(island, shore)
    ground = [sol_golf.lay(island, shore), *sol_paving.lay(island, shore)]
    missed += sol_airport.lots(island, roads)
    missed += populate.one_offs(island, roads)
    rosa_blocks.alleys(island, shore, shore.dice)
    populate.fill_streets(island, roads, [])
    rosa_blocks.run(island, shore, shore.dice)
    rosa_people.run(island, shore)
    points = keys_scatter.points(island, roads)
    sol_town.clumps(island, shore)
    points += shore.points
    shore.points = []
    sol_town.cays(island, shore)
    points = sol_fort.around_the_generator(island, points + shore.points)
    town = sol_town.run(island, roads, shore, points)
    wrecks = {i["name"]: i["pos"][:2] for i in island.items if i["type"] in ("concrete_wreck", "stone_road")}
    fleet = sol_fleet.run(island, shore, wrecks)
    town["life"]["fleet_boats"] = fleet.boats
    (block, men), (fort, swimmers) = event_rosa.build(island, shore, town), event_fort.build(island, town, points)
    summary = report(island, town, points, fleet, missed)
    island.items = air_link.vacate(island.items, True)
    island.items += sea_cliffs.run_out(island.items, island.ground)          # last of all: what stands where depends on how many things there are already
    data = dict(island=cfg["title"], centre=list(cfg["world_centre"]), report=summary, objects=island.items, points=points, lots=island.lots, ground=ground, owned=dict(places=[], rooms=[], dry=[], links=[]), outer=outer(island, shore), events=dict(**block, **fort, titles=sorted({*men, *swimmers, *(title for title, *_ in seaplane_link.PLANES)})), floats=shore.floats, drives=[], **town)
    base = out / cfg["key"]
    summary["grass_ha"] = round(keys_lawns.main_island(island, data, base) / 10000)
    summary["ground"] = level_lots.run(island, data, base, [shore.strip])
    event_fort.look_again(island, town, data)
    pathlib.Path(f"{base}_placements.json").write_text(json.dumps(data, separators=(",", ":")))
    summary["pressed"] = press_ground.run(out, cfg["key"])
    print(cfg["title"], summary)
    for name, found in sol_check.run(island, ground, town["paths"], shore.paved.union(shore.strip)).items():
        print("  ", name, found)
    print("   boats_touching_something", fleet_check.run(fleet.boats, island.items, island.land, size_of, fleet_check.tops(sol_paving.walls(island))) or 0)
    return island


if __name__ == "__main__":
    run(SOL, pathlib.Path(sys.argv[1]))
