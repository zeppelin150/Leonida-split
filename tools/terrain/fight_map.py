#!/usr/bin/env python3
"""What the fights on Isla Rosa and Cayo Secreto need to know, read off the finished map: a data file and a picture.

    python3 tools/terrain/fight_map.py OUT_DIR PICTURE.jpg

Run after populate_sol.py. Writes isla_rosa_fight.json into OUT_DIR: every block with who holds it, its ways in, its
stairs to the roofs and what there is to get behind; the closed streets, the posts and the beats; and the ground
nobody is to shoot on. Positions are metres from the middle of the Islas del Sol map; add world_centre for the game's own.
The design that uses it is docs/gta6/isla-rosa-fights.md.
"""
import json
import pathlib
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

import populate
import rosa_blocks
import rosa_rules as rules
import sol_fort
import sol_rules
from regions import SOL

# who holds each quarter when the story gets here, and the letter its blocks are numbered with
HELD = {rules.PEARL: ("neighbors", "P"), rules.CAMP: ("neighbors", "C"), rules.BURNT: ("nobody", "Q"), rules.BLOCKS: ("gang", "B"), rules.HARBOR: ("gang", "H"), rules.MUD: ("neighbors", "M"), rules.WORKS: ("gang", "W"), rules.IRON: ("gang", "I"), rules.QUAY: ("gang", "G"), rules.PINK: ("nobody", "R"), rules.WINDOW: ("gang", "V")}
HIDE = {"yard_wall", "cistern", "cook_shed", "rubble", "burnt_car", "burnt_house", "shed", "container_rows", "box_wall", "barricade", "sandbags", "stall", "salt_heap", "shell_heap"}          # what stops a bullet, or a man seeing you
OPEN = set(rosa_blocks.TALL) | {"midrise_burnt"}          # a stair to the roof and an open bay through the ground floor
POSTS = {"gun_truck": "gun truck", "toll_post": "toll", "gun_nest": "gun nest", "lookout": "lookout on a roof", "barricade": "barricade", "box_wall": "wall of containers"}
# ground nobody is to shoot on, and how far round it
SAFE = {"shelter": 9, "aid_tent": 16, "clinic": 22, "school": 18, "church": 20, "food_point": 18, "water_point": 14, "latrines": 8, "aid_truck": 10}
WAYS_IN = [("The gate", (2316, 1602), "up the track from the dock"), ("The breach", None, "through the fallen wall on the side with the trees"), ("The north rocks", (2362, 1762), "over the rock armour between two rounds of the patrol"), ("The helipad", (2424, 1614), "from the air, once the nests are quiet and the generator is out")]
PAPER, INK, HALO = (252, 247, 236), (24, 34, 38), (255, 255, 255)
SIDE = dict(gang=(214, 74, 60), neighbors=(66, 140, 200), nobody=(120, 112, 104))
FACE = "/usr/share/fonts/opentype/inter/Inter-%s.otf"


def near(p):
    return [round(float(v), 1) for v in p[:2]]


def in_block(shape, items, kinds):
    return [i for i in items if i["type"] in kinds and shape.contains(Point(i["pos"][:2]))]


def ways_in(block, paths):
    """Where alleys and paths cross the edge of a block."""
    edge, out = block.shape.exterior, []
    for path in paths:
        for spot in (path["pts"][0], path["pts"][-1]) if path["kind"] == "dirt" else ():
            if edge.distance(Point(spot[:2])) < 3.0:
                out.append(near(spot))
    return out


def blocks(island, placed):
    """Every block, numbered from west to east in its quarter."""
    count, out = {}, []
    for block in rosa_blocks.cells(island):
        side, letter = HELD.get(block.name, ("nobody", "X"))
        count[letter] = count.get(letter, 0) + 1
        tall = in_block(block.shape, placed["objects"], OPEN)
        out.append(dict(id=f"{letter}{count[letter]}", quarter=block.name, held_by=side, middle=near(block.middle), area=round(block.shape.area), outline=[near(p) for p in block.shape.simplify(.6).exterior.coords[:-1]], alley=ways_in(block, placed["paths"]),
                        roofs=[dict(stair=near(rosa_blocks.stairs_at(i)[0]), through=near(rosa_blocks.stairs_at(i)[1]), floors=round((i["size"][2] - .9) / 3), height=round(i["pos"][2] + i["size"][2] - .9, 1)) for i in tall], cover=len(in_block(block.shape, placed["objects"], HIDE)), homes=len(in_block(block.shape, placed["objects"], rules.HOMES))))
    return out


def posts(placed):
    """Every place the gang stands, and the closed streets of both sides."""
    return [dict(kind=POSTS[i["type"]], at=near(i["pos"]), height=round(i["pos"][2], 1), heading=round(i["heading"]), side="neighbors" if i["type"] == "barricade" and i["pos"][0] < -760 else "gang") for i in placed["objects"] if i["type"] in POSTS and rosa_blocks.REACH.contains(Point(i["pos"][:2]))]


def beats(placed):
    """Patrols on foot: their line, how many men, and whether they are out all day or only after dark."""
    lines, out = placed["life"]["walk_lines"], {}
    for line, _, _, role, _, _, when in placed["life"]["walkers"]:
        if role == "gangster" and rosa_blocks.REACH.contains(Point(lines[line][0][:2])):
            out.setdefault(line, dict(men=0, when=when, line=[near(p) for p in lines[line]]))["men"] += 1
    return list(out.values())


def safe(placed):
    """No-strike ground: the camp, the clinic, the school, the church and every water point, with room round them."""
    round_them = [Point(i["pos"][:2]).buffer(SAFE[i["type"]] + max(i["size"][:2]) / 2) for i in placed["objects"] if i["type"] in SAFE and rosa_blocks.REACH.contains(Point(i["pos"][:2]))]
    joined = unary_union(round_them).simplify(1.0)
    return [[near(p) for p in g.exterior.coords[:-1]] for g in getattr(joined, "geoms", [joined])]


def secreto(placed):
    """The outpost: its ways in, what raises the alarm, what the lights hang on, and who is where."""
    inside = Polygon(sol_fort.RING).buffer(110)

    def every(kind):
        return [near(i["pos"]) for i in placed["objects"] if i["type"] == kind and inside.contains(Point(i["pos"][:2]))]
    ways = [dict(name=name, at=near(at or every("fort_breach")[0]), how=how) for name, at, how in WAYS_IN]
    return dict(wall=[near(p) for p in sol_fort.RING], ways_in=ways, towers=every("manor_tower"), alarms=every("alarm_post"), nests=every("gun_nest"), generator=every("generator")[0], ammunition=every("ammo_store")[0], **garrison(placed["life"], inside))


def garrison(life, inside):
    """How many men stand somewhere, and how many walk."""
    lines = life["walk_lines"]
    standing = [p for p in life["people"] if p[1] == "gangster" and inside.contains(Point(p[2], p[3]))]
    walking = [w for w in life["walkers"] if w[3] == "gangster" and inside.contains(Point(lines[w[0]][0][:2]))]
    return dict(standing=len(standing), walking=len(walking))


def gather(out):
    sol_rules.use()
    placed = json.loads((out / "islas_del_sol_placements.json").read_text())
    from populate_sol import OpenWater
    island = populate.Island(SOL, out, {}, [], OpenWater)
    planks = [near(i["pos"]) for i in placed["objects"] if i["type"] == "roof_plank"]
    return dict(world_centre=placed["centre"], blocks=blocks(island, placed), posts=posts(placed), beats=beats(placed), planks=planks, no_strike=safe(placed), cayo_secreto=secreto(placed)), placed, island


# ---- the picture ----

class Sheet:
    """A piece of the map with things drawn on it."""

    def __init__(self, picture, size, box, wide):
        (self.x0, self.x1, self.y0, self.y1), rows, cols = box, *picture.shape[:2]
        self.scale = wide / (self.x1 - self.x0)
        cut = picture[int((.5 - self.y1 / size[1]) * rows):int((.5 - self.y0 / size[1]) * rows), int((self.x0 / size[0] + .5) * cols):int((self.x1 / size[0] + .5) * cols)]
        self.image = cv2.resize(cut, (wide, round((self.y1 - self.y0) * self.scale)), interpolation=cv2.INTER_AREA if cut.shape[1] > wide else cv2.INTER_CUBIC)

    def px(self, points):
        return np.round((np.array(points, float)[:, :2] - (self.x0, self.y1)) * (self.scale, -self.scale) * 16).astype(np.int32)

    def fill(self, points, colour, weight=1.0):
        over = self.image.copy() if weight < 1 else self.image
        cv2.fillPoly(over, [self.px(points)], colour, cv2.LINE_AA, 4)
        self.image = cv2.addWeighted(over, weight, self.image, 1 - weight, 0) if weight < 1 else over

    def line(self, points, colour, wide=2, shut=False):
        cv2.polylines(self.image, [self.px(points)], shut, colour, wide, cv2.LINE_AA, 4)

    def dot(self, at, colour, r=6, ring=(255, 255, 255)):
        (x, y), = self.px([at])
        cv2.circle(self.image, (int(x), int(y)), (r + 2) * 16, ring, -1, cv2.LINE_AA, 4)
        cv2.circle(self.image, (int(x), int(y)), r * 16, colour, -1, cv2.LINE_AA, 4)


def town(sheet, placed, plan):
    """Streets and buildings, quiet, under everything else."""
    for road in plan["roads"]:
        sheet.line([p[:2] for p in road["pts"]], (236, 232, 224), max(2, round(road["width"] * sheet.scale)))
    for item in placed["objects"]:
        x, y = item["pos"][:2]
        if sheet.x0 < x < sheet.x1 and sheet.y0 < y < sheet.y1 and item["type"] not in ("boom", "boat_trap", "sea_cliff", "roof_plank"):
            shade = (92, 88, 84) if item["type"] in OPEN else (150, 144, 136)
            sheet.fill(populate.rectangle(x, y, item["heading"], *item["size"][:2]).exterior.coords[:-1], shade)


def rosa(sheet, found):
    for block in found["blocks"]:
        sheet.fill(block["outline"], SIDE[block["held_by"]], .30)
        sheet.line([*block["outline"], block["outline"][0]], SIDE[block["held_by"]], 2)
    for ring in found["no_strike"]:
        sheet.fill(ring, (38, 160, 96), .34)
        sheet.line([*ring, ring[0]], (20, 120, 70), 3)
    for beat in found["beats"]:
        sheet.line(beat["line"], (150, 20, 26) if beat["when"] == "always" else (90, 40, 130), 3)
    for post in found["posts"]:
        colour = (30, 90, 160) if post["side"] == "neighbors" else (170, 16, 24)
        sheet.dot(post["at"], colour, 7 if post["kind"] in ("gun truck", "gun nest", "toll") else 5)
    for spot in found["planks"]:
        sheet.dot(spot, (240, 180, 30), 4)


def outpost(sheet, found):
    fort = found["cayo_secreto"]
    sheet.line([*fort["wall"], fort["wall"][0]], (60, 44, 34), 9)
    for key, colour, r in (("towers", (60, 44, 34), 9), ("nests", (170, 16, 24), 8), ("alarms", (240, 180, 30), 7)):
        for spot in fort[key]:
            sheet.dot(spot, colour, r)
    sheet.dot(fort["generator"], (40, 120, 200), 9)
    sheet.dot(fort["ammunition"], (30, 30, 30), 9)
    for way in fort["ways_in"]:
        sheet.dot(way["at"], (38, 160, 96), 11)


def words(image, sheet, corner, labels, size):
    draw = ImageDraw.Draw(image)
    for text, at in labels:
        (x, y), = sheet.px([at]) / 16
        draw.text((corner[0] + x, corner[1] + y), text, font=ImageFont.truetype(FACE % "Bold", size), fill=INK, stroke_width=3, stroke_fill=HALO, anchor="mm")


KEY = [("Held by the gang", SIDE["gang"]), ("Held by the neighbors", SIDE["neighbors"]), ("Burnt out, held by nobody", SIDE["nobody"]), ("No-strike ground", (38, 160, 96)), ("Gang post, truck, nest, toll or lookout", (170, 16, 24)), ("The neighbors' barricades", (30, 90, 160)),
       ("Patrol, all day", (150, 20, 26)), ("Patrol, after dark only", (90, 40, 130)), ("Plank between two roofs", (240, 180, 30))]
KEY_FORT = [("Ways in", (38, 160, 96)), ("Watchtowers and the wall", (60, 44, 34)), ("Gun nests", (170, 16, 24)), ("Alarm posts", (240, 180, 30)), ("Generator", (40, 120, 200)), ("Ammunition store", (30, 30, 30))]


def legend(draw, x, y, rows, step=40):
    for n, (text, colour) in enumerate(rows):
        draw.rounded_rectangle([x, y + n * step, x + 38, y + n * step + 24], 5, fill=colour, outline=INK, width=1)
        draw.text((x + 52, y + n * step + 12), text, font=ImageFont.truetype(FACE % "Medium", 24), fill=INK, anchor="lm")


def picture(out, found, placed, island, path):
    ground = cv2.imread(str(out / "islas_del_sol_ground.png"))[..., ::-1]
    size, wide = SOL_SIZE(out), 3000
    west, port, fort = Sheet(ground, size, (-1420, 700, 2600, 3200), wide), Sheet(ground, size, (880, 1960, 1800, 2800), 1470), Sheet(ground, size, (2200, 2560, 1410, 1800), 1470)
    for sheet in (west, port, fort):
        town(sheet, placed, island.plan)
    rosa(west, found), rosa(port, found), outpost(fort, found)
    top, gap = 110, 60
    second = top + west.image.shape[0] + 90
    page = Image.new("RGB", (wide, second + max(port.image.shape[0], fort.image.shape[0]) + 440), PAPER)
    draw = ImageDraw.Draw(page)
    for sheet, at in ((west, (0, top)), (port, (0, second)), (fort, (port.image.shape[1] + gap, second))):
        page.paste(Image.fromarray(sheet.image), at)
    title = ImageFont.truetype(FACE % "Bold", 46)
    draw.text((30, 32), "Isla Rosa: who holds what, block by block", font=title, fill=INK)
    draw.text((30, second - 66), "The port and the breakers' beach", font=ImageFont.truetype(FACE % "Bold", 34), fill=INK)
    draw.text((port.image.shape[1] + gap, second - 66), "Cayo Secreto", font=ImageFont.truetype(FACE % "Bold", 34), fill=INK)
    for sheet, at in ((west, (0, top)), (port, (0, second))):
        inside = [(b["id"], b["middle"]) for b in found["blocks"] if sheet.x0 < b["middle"][0] < sheet.x1 and sheet.y0 < b["middle"][1] < sheet.y1]
        words(page, sheet, at, inside, 25)
    words(page, fort, (port.image.shape[1] + gap, second), [(w["name"], (w["at"][0], w["at"][1] - 11)) for w in found["cayo_secreto"]["ways_in"]], 26)
    under = second + max(port.image.shape[0], fort.image.shape[0]) + 40
    legend(draw, 30, under, KEY)
    legend(draw, port.image.shape[1] + gap, under, KEY_FORT)
    page.save(path, quality=88)
    return page.size


def SOL_SIZE(out):
    return tuple(json.loads((out / "islas_del_sol.json").read_text())["size_m"])


def main():
    out, path = map(pathlib.Path, sys.argv[1:3])
    found, placed, island = gather(out)
    (out / "isla_rosa_fight.json").write_text(json.dumps(found, separators=(",", ":")))
    held = {}
    for block in found["blocks"]:
        held[block["held_by"]] = held.get(block["held_by"], 0) + 1
    print("blocks", len(found["blocks"]), held, "roofs", sum(len(b["roofs"]) for b in found["blocks"]), "planks", len(found["planks"]), "cover", sum(b["cover"] for b in found["blocks"]), "posts", len(found["posts"]), "beats", len(found["beats"]), "no-strike", len(found["no_strike"]))
    print({k: v for k, v in found["cayo_secreto"].items() if k in ("standing", "walking")}, picture(out, found, placed, island, path))


if __name__ == "__main__":
    main()
