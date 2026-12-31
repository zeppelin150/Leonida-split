#!/usr/bin/env python3
"""The small things that stand outdoors on the real map: lamps, poles, fences, bins, benches, containers, rocks, stumps."""
import re

import numpy as np
import shapely
from scipy.spatial import cKDTree
from shapely import STRtree

import ground
import kinds
import streets
import terrain

BOX, FENCE, POST, STONE, ROUND, TREE = range(6)          # how a thing is drawn; a tree is a trunk and a crown
WANTED = re.compile(r"^(prop_am|veg|rock|prefab_am)_")
INDOORS = re.compile(r"ceilinglight|walllight|wall_|_wall|cable|rope|wire_|festoon|fairylight|light_(track|panel|under|pendant|highbay|flush|fan|bulb|strip|spot|util|billboard|high)|_door|window|vent_wall|picture|poster"
                     r"|_tv|monitor|shelf|shelving|cabinet|drawers|desk|bed_|bath|toilet|sink|kitchen|clutter|rug|curtain|cushion|fridge|microwave|counter|mannequin|hanging|cobweb|filing|laundry|decal|fakeint|glass|rub_litter"
                     r"|_flat|gantry_(op|shelf|mono)|reflector|cctv_camera|seaweed|barnacle|insert|topedge|ivy|kudzu|muscadine|foundation|metmov|extinguisher|fire_hose|speaker|garden_(tap|hose)|wind_chimes|arrester|partition|int_|_int(_|$)")
FENCES = re.compile(r"fence|railing|racing_barrier|netting|handrail|fencetech")
BOARDS = re.compile(r"(fence|gate).*(wood|picket|corg|tarp|security|sec_|res|barrier_conc|tvcb|construction)")          # fences you can't see through
POSTS = re.compile(r"streetlight|utilitypole_\d|trafficlight|flagpole|cctv_pole|ind_light|gantry|sign_|antenna_\d|laundry_pole|prefab_am_sign|parasol|worklight_mast|patio_heater|laundry|floodlight|crane_|rail_signals|windpump|beacon|lift_scissor|buoy_museum")
TREES = re.compile(r"^veg_tree_(?!.*(log|stump|branch|root|support|dead|pile|post|slash|debris))")
GREEN = (0.40, 0.53, 0.30)
STONES = re.compile(r"^rock_|rubble|debris|junkpile|scrappile|rubbish")
ROUNDS = re.compile(r"barrel|_tree_(stump|log|branch)|trafficdrum|roadcone|bollard|tank_|bin_|rope_drums|cablespool|keg|firehydrant|log_|portobog_round|tyre")
SHADES = [(re.compile(p), c) for p, c in (
    (r"streetlight|utilitypole|trafficlight|ind_light|gantry|flagpole|cctv|antenna", (0.42, 0.43, 0.44)), (r"sign_", (0.62, 0.66, 0.62)), (r"roadcone|trafficdrum|barrier_plastic", (0.90, 0.48, 0.22)),
    (r"container", (0.58, 0.44, 0.40)), (r"fence.*wood|gate.*wood|picnic|pallet|crate_wood|woodpile|plank|plywood|dock_|picket", (0.66, 0.56, 0.42)), (r"fence|railing|gate", (0.60, 0.62, 0.62)),
    (r"^rock_|concrete|cement|breezeblock|headstone|barrier_", (0.70, 0.69, 0.66)), (r"tree_|log|branch", (0.47, 0.38, 0.29)), (r"^veg_", (0.44, 0.56, 0.34)), (r"bin|dumpster|binbag|tyre", (0.34, 0.40, 0.36)),
    (r"parasol|lounger|towel|inflatable|gazebo|canopy", (0.86, 0.72, 0.58)), (r"chair|table|bench|sofa", (0.72, 0.62, 0.50)), (r"aircon|roof_|solar|vent|electric", (0.66, 0.68, 0.70)))]
PLAIN = (0.66, 0.64, 0.61)
CRATES = np.array([(0.55, 0.28, 0.22), (0.24, 0.36, 0.50), (0.32, 0.44, 0.36), (0.62, 0.60, 0.56), (0.66, 0.46, 0.22), (0.38, 0.40, 0.44)], np.float32)          # shipping containers


class Table:
    """What each name on the map looks like, worked out once a name."""

    def __init__(self, words):
        self.wanted = np.array([bool(WANTED.match(w)) and not INDOORS.search(w) for w in words])
        self.form = np.array([self.shape(w) for w in words], np.uint8)
        self.shade = np.array([next((c for p, c in SHADES if p.search(w)), PLAIN) for w in words], np.float32)

    @staticmethod
    def shape(word):
        if BOARDS.search(word):
            return BOX
        for pattern, form in ((TREES, TREE), (POSTS, POST), (FENCES, FENCE), (STONES, STONE), (ROUNDS, ROUND)):
            if pattern.search(word):
                return form
        return BOX


def rotations(turn):
    """3 x 3 matrices of the listed turns, which are given the other way round."""
    x, y, z, w = (-turn[:, 0], -turn[:, 1], -turn[:, 2], turn[:, 3])
    return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], 1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], 1),
                     np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1)], 1)


def stands(lists, found, up, decks, blocks):
    """Which things stand on the ground, on a street's deck, or on top of a block, and aren't shut inside one."""
    at, box = lists.at[found], lists.box[found]
    foot = at[:, 2] + np.minimum(box[:, 2], 0.0)
    ground_up = terrain.height_at(up, at[:, :2])
    on = np.abs(foot - ground_up) < 1.3
    points = np.concatenate([p for _, p, _ in decks])
    height = np.concatenate([h for _, _, h in decks])
    away, near = cKDTree(points).query(at[:, :2], distance_upper_bound=12.0)
    near = np.where(np.isfinite(away), near, 0)
    on |= np.isfinite(away) & (np.abs(foot - height[near]) < 1.6)
    thing, block = STRtree(blocks["shape"]).query(shapely.points(at[:, :2]), predicate="within")
    low, high = blocks["low"][block], blocks["high"][block]
    top = (foot[thing] > high - 0.8) & (foot[thing] < high + 1.5)
    solid = np.isin(blocks["kind"][block], (kinds.BUILDING, kinds.NAMELESS, kinds.DRAWN, kinds.TANK, kinds.SHIP))
    shut = solid & (foot[thing] > low - 1.0) & (foot[thing] < high - 0.8)
    on[thing[top]] = True
    on[thing[shut]] = False
    return on


def choose(lists, up, street_heights, blocks):
    """Rows in the lists of the small things worth drawing."""
    table = Table(lists.words)
    size = lists.size
    west, east, south, north = ground.SET
    at = lists.at
    hidden = (at[:, 0] > west) & (at[:, 0] < east) & (at[:, 1] > south) & (at[:, 1] < north)
    used = np.zeros(len(at), bool)
    used[blocks["row"][blocks["row"] >= 0]] = True
    ok = table.wanted[lists.name] & (size.max(1) > 0.7) & (size[:, 2] > 0.3) & (size.max(1) < 45) & ~hidden & ~used
    found = np.where(ok)[0]
    decks = [(k, p[r], h[r]) for k, p, h in street_heights for r in [streets.raised(p, h, up, terrain.height_at)] if r.any()]
    lamp = lists.mask(re.compile(r"^prop_am_streetlight").match)[found] & (lists.at[found, 2] > -2.0)
    stacked = lists.mask(re.compile(r"^prop_am_container").match)[found] & (lists.at[found, 2] - terrain.height_at(up, lists.at[found, :2]) < 14.0)
    return found[stands(lists, found, up, decks, blocks) | lamp | stacked], table


def boxes(lists, found, table):
    """(form, 3 x 4 placement in the game's axes of a unit block, shade, row) of every part. A post is a thin pole and whatever it carries."""
    turn, box, at = rotations(lists.turn[found]), lists.box[found], lists.at[found]
    size, middle = np.maximum(box[:, 3:] - box[:, :3], 0.04), (box[:, 3:] + box[:, :3]) / 2
    size[lists.mask(re.compile(r"_log_up").search)[found], :2] *= 0.3          # a standing trunk is far thinner than its box
    form, shade = table.form[lists.name[found]], table.shade[lists.name[found]].copy()
    box_car = lists.mask(re.compile(r"^prop_am_container").match)[found]
    shade[box_car] = CRATES[found[box_car] * 7 % 11 % len(CRATES)]
    tree = form == TREE
    post = tree | (form == POST) & (size[:, 2] > 1.2)
    pole = np.column_stack([np.where(size[:, 2] > 15, np.minimum(size[:, :2].min(1), 0.8), np.clip(size[:, :2].min(1), 0.06, np.where(tree, 0.4, 0.26)))] * 2 + [size[:, 2]])
    stem = np.column_stack([np.clip(0.0, box[:, 0], box[:, 3]), np.clip(0.0, box[:, 1], box[:, 4]), middle[:, 2]])
    head = np.column_stack([size[:, :2], np.clip(size[:, 2] * 0.22, 0.12, 0.9)])
    tall = size[:, 2] > 5.0
    head[tall, 2] = 0.22
    head[tree, 2] = size[tree, 2] * np.array([0.3 if "palm" in lists.words[n] else 0.6 for n in lists.name[found[tree]]])
    crown = np.column_stack([middle[:, :2], box[:, 5] - head[:, 2] / 2])
    carries = post & (size[:, :2].max(1) > 0.35)
    parts = [(np.where(post, BOX, form), np.where(post[:, None], pole, size), np.where(post[:, None], stem, middle), np.arange(len(found))),
             (np.where(tree[carries], STONE, BOX), head[carries], crown[carries], np.flatnonzero(carries))]
    out = []
    for n, (kind, wide, centre, which) in enumerate(parts):
        tint = shade[which]
        if n == 1:
            tint[tree[which]] = GREEN
        place = np.zeros((len(which), 3, 4), np.float32)
        place[:, :, :3] = turn[which] * wide[:, None, :]
        place[:, :, 3] = at[which] + np.einsum("nij,nj->ni", turn[which], centre)
        out.append((kind, place, tint, found[which]))
    return [np.concatenate([part[n] for part in out]) for n in range(4)]
