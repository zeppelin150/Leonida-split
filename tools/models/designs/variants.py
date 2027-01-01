"""Other looks for the models that stand most often: the same plan, flipped or not, in other paints and with other posts, rails, shutters and roofs, and another name over the
door. Each letter is one way of changing things, and it does the same to every model it is given; what a list can't change stays. How that works is in shop/mixes.py.
"""
import numpy as np

from parts import porch, rocks, roofs, roofs_small, walls, windows
from shop.colour import painted, wheel
from shop.mixes import around, mixed, turn
from shop.order import MAKERS, base, drawn, load_designs, model

from . import rocks as lump
from .variants_words import WORDS

PAINTS = {          # walls first, then doors, shutters and trim
    "b": "aqua butter, butter peach, pink seafoam, sky yellow, peach sky, seafoam conch, lilac sage, yellow aqua, haint peach, coral turquoise, sage pink, conch lime,"
         "cream seafoam, turquoise coral, lime sky, straw lilac, teal navy, oxblood bottle, navy mustard, mustard teal, royal oxblood, bottle red, plum green, red blue,"
         "green plum, blue brick, brick teal",
    "c": "aqua pink, butter aqua, pink yellow, sky coral, peach haint, seafoam lilac, lilac seafoam, yellow conch, haint butter, coral sky, sage peach, conch sky,"
         "cream pink, turquoise butter, lime aqua, straw seafoam, teal oxblood, oxblood royal, navy teal, mustard navy, royal bottle, bottle mustard, plum teal, red bottle,"
         "green red, blue plum, brick navy",
    "d": "aqua conch, butter sky, pink turquoise, sky butter, peach seafoam, seafoam peach, lilac butter, yellow pink, haint coral, coral aqua, sage lilac, conch haint,"
         "cream sky, turquoise yellow, lime coral, straw aqua, teal royal, oxblood teal, navy brick, mustard plum, royal green, bottle navy, plum mustard, red royal,"
         "green brick, blue bottle, brick green",
}


def _paints(look):
    return dict(pair.split() for pair in PAINTS[look].split(","))


def _roof(finish, paint):
    """Roofs laid with something else. What the old covering was told about itself means nothing to the new one."""
    def made(old, self, given="seam", tint="silver", *rest, **how):
        new = finish.get(given, given)
        if new != given:
            how.pop("how", None)
        old(self, new, paint.get(tint, tint), *rest, **how)
    return around(made)


def _porch(posts, rails, brackets, skirts):
    return {porch.column: dict(style=turn(**posts)), porch.rail: dict(style=turn(**rails)), porch.bracket: dict(style=turn(**brackets)), porch.skirt: dict(style=turn(**skirts))}


def _round(by, names):
    """Walls keep the weight of their paint and change its hue, by so many degrees round the wheel. Names stay with the rows above; wood, cement and white stay as they are."""
    def other(old):
        if old in names:
            return old
        light, strong, hue = wheel(old)
        wood = 45 < hue < 105 and light < .86
        return old if light < .6 or strong < .025 or wood else painted(light, strong, hue + by)
    return other


def _boards(paint, by, names):
    """Walls in another colour, and white ones in the paint given here. By its number, so that the rows above don't move it on."""
    other = _round(by, names)
    to = dict(tint=turn(lambda old: old if not isinstance(old, str) else paint if old in ("white", "chalk") or wheel(old)[0] > .95 and old != "clean" else other(old)))
    return {f: to for f in (walls.siding, walls.planks, walls.battened, walls.render, roofs_small.scales)}


LOOKS = {
    "b": dict(mirror=True, paint=_paints("b"), walls=_round(100, _paints("b")), swap={
        **_porch(dict(square="chamfer", chamfer="turned", turned="boxed", boxed="chamfer"), dict(picket="cross", cross="picket", turned="picket", sawn="vase", lattice="cross"),
                 dict(curve="scroll", scroll="brace", brace="curve"), dict(lattice="slats", slats="lattice", louvre="trellis")),
        **_boards("#a9cfd6", 100, _paints("b")), windows.Window: dict(shutters=turn(louvre="board", board="louvre"))}),
    "c": dict(paint=_paints("c"), walls=_round(-110, _paints("c")), swap={
        **_porch(dict(square="turned", chamfer="boxed", turned="square", round="square"), dict(picket="vase", cross="lattice", turned="cross", sawn="picket", plank="cross"),
                 dict(curve="brace", scroll="curve", brace="scroll"), dict(lattice="boards", slats="louvre", boards="lattice")),
        **_boards("#e6cf8f", -110, _paints("c")), roofs.Style: _roof(dict(seam="shingle", crimp="shingle", shingle="seam", paleshingle="crimp"), dict(silver="#9a5040", slate="silver", charcoal="silver")),
        windows.Window: dict(panes=turn(lambda p: (3, 2) if p == (2, 1) else (2, 1)))}),
    "d": dict(mirror=True, paint=_paints("d"), walls=_round(180, _paints("d")), swap={
        **_porch(dict(square="boxed", chamfer="square", turned="chamfer", boxed="turned"), dict(picket="lattice", cross="vase", turned="lattice", sawn="cross", lattice="picket"),
                 dict(curve="scroll", scroll="curve"), dict(lattice="level", slats="boards", boards="slats")),
        **_boards("#a7c9b4", 180, _paints("d")), roofs.Style: _roof(dict(seam="crimp", shingle="crimp", paleshingle="seam"), dict(silver="#5f8f8a", slate="#9a5040", charcoal="#8d8f8c")),
        windows.Window: dict(panes=turn(lambda p: (1, 1) if p == (2, 1) else (2, 1)), shutters=turn(louvre="board", board="louvre"))}),
}

AS_IT_LIES = dict(mirror=False)
OWN = {          # what goes another way for one model, or for all of one kind
    "sol_villa": AS_IT_LIES,          # their pools are dug into the ground of the island
    "sol_cook_shed": AS_IT_LIES, "cayo_ls_raised_home_04_b": AS_IT_LIES,
    "sol_clapboard_house_02_c": dict(swap={k: v for k, v in LOOKS["c"]["swap"].items() if k is not roofs.Style}),          # its rust is drawn on the sheets by hand
    "sol_clapboard_house_11_b": dict(swap=LOOKS["b"]["swap"] | {roofs.Style: dict(tint="#e9e3d6")}),          # its tiles are whitewashed
    "sol_clapboard_house_11_c": dict(swap=LOOKS["c"]["swap"] | {roofs.Style: dict(finish="seam", tint="silver")}),
    # boats, by the numbers of their own paints: hull, stripe and trims, the ink of the name
    "cayo_lobster_boat_01_b": dict(paint={"#7ba3ad": "#a4513d", "#bf5d45": "#e0bb58", "#e6dfc9": "#efe6cf", "#2b3c52": "#f1e8d2"}),
    "cayo_lobster_boat_01_c": dict(paint={"#7ba3ad": "#dcc88e", "#bf5d45": "#2f6a8c", "#e6dfc9": "#f0ead9"}),
    "cayo_lobster_boat_01_d": dict(paint={"#7ba3ad": "#3f6f5c", "#bf5d45": "#d98a5a", "#e6dfc9": "#ebe2c8", "#2b3c52": "#f1e8d2"}),
    "cayo_shrimp_boat_01_b": dict(paint={"#dad7ca": "#3c6483", "#3f7560": "#e4dcc2", "#4b7d68": "#d9cfb2", "#5c9276": "#4f78a0", "#2c3a36": "#f1e8d2"}),
    "cayo_shrimp_boat_01_c": dict(paint={"#dad7ca": "#e2d6b4", "#3f7560": "#a4382e", "#4b7d68": "#ad4b3c", "#5c9276": "#b9793c"}),
}


@model("sol_clapboard_cottage_{:02d}_b", range(1, 11))
@model("sol_clapboard_cottage_{:02d}_c", range(1, 11))
@model("sol_clapboard_cottage_{:02d}_d", range(1, 11))
@model("sol_clapboard_house_{:02d}_b", range(1, 13))
@model("sol_clapboard_house_{:02d}_c", range(1, 13))
@model("sol_arcade_shop_{:02d}_b", range(1, 11))
@model("sol_arcade_shop_{:02d}_c", range(1, 11))
@model("sol_arcade_row_{:02d}_b", range(1, 9))
@model("sol_villa_{:02d}_b", range(1, 9))
@model("cayo_ls_raised_home_{:02d}_b", range(1, 5))
@model("cayo_ls_raised_home_{:02d}_c", range(1, 5))
@model("sol_cook_shed_{:02d}_b", range(1, 4))
@model("sol_washing_line_{:02d}_b", range(1, 4))
@model("cayo_storage_units_{:02d}_b", range(1, 3))
@model("sol_wooden_skiff_{:02d}_b", range(1, 7))
@model("cayo_lobster_boat_{:02d}_b", range(1, 2))
@model("cayo_lobster_boat_{:02d}_c", range(1, 2))
@model("cayo_lobster_boat_{:02d}_d", range(1, 2))
@model("cayo_shrimp_boat_{:02d}_b", range(1, 2))
@model("cayo_shrimp_boat_{:02d}_c", range(1, 2))
@model("cayo_yacht_{:02d}_b", range(1, 3))
@model("cayo_mega_yacht_{:02d}_b", range(1, 2))
@model("cayo_tiled_planter_{:02d}_b", range(1, 2))
@model("cayo_tiled_planter_{:02d}_c", range(1, 2))
def another(m, _):
    look = LOOKS[m.name[-1]] | OWN.get(m.name, OWN.get(base(m.name).rstrip("_0123456789"), {}))
    with mixed(m, words=WORDS.get(m.name), strict=False, **look):
        _again(m)


def _squeezed(*by):
    """A lump made smaller by these numbers along x, y and z; a minus flips it."""
    by = np.array(by)
    return {lump._lump: around(lambda old, p: old(p * by) / np.abs(by).max())}


SQUEEZED = {"cayo_sea_rock_01_b": _squeezed(-1., 1.2, 1.), "cayo_sea_rock_01_c": _squeezed(1.25, -1., 1.05), "cayo_sea_rock_01_d": _squeezed(-1.1, -1., 1.35),
            "cayo_sea_rock_01_e": _squeezed(1., 1.35, .95), "cayo_sea_rock_01_f": _squeezed(1.15, 1.15, .9)}


@model("cayo_sea_rock_{:02d}_b", range(1, 2))
@model("cayo_sea_rock_{:02d}_c", range(1, 2))
@model("cayo_sea_rock_{:02d}_d", range(1, 2))
@model("cayo_sea_rock_{:02d}_e", range(1, 2))
@model("cayo_sea_rock_{:02d}_f", range(1, 2))
@model("sol_secreto_rock_armour_{:02d}_b", range(1, 2))
@model("sol_secreto_boat_trap_{:02d}_b", range(1, 2))
@model("sol_secreto_boat_trap_{:02d}_c", range(1, 2))
@model("sol_secreto_boom_{:02d}_b", range(1, 2))
def thrown(m, _):
    """Shapes that the dice make: another name throws them anew. A rock is cut out of noise instead, each time somewhere else in it, and squeezed or flipped."""
    k = ord(m.name[-1]) - ord("a")
    elsewhere = around(lambda old, p, size=1., seed=0: old(p, size, seed + 3 * k))
    with mixed(m, swap={rocks.noise: elsewhere, rocks.joints: elsewhere, **SQUEEZED.get(m.name, {})}):
        _again(m)


def _again(m):
    """Draws the model that this one is a look of."""
    name = base(m.name)
    draw, number, _ = load_designs({drawn()[name]}).get(name) or MAKERS[name]
    draw(m, number)
