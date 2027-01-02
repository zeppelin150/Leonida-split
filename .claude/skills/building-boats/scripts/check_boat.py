#!/usr/bin/env python3
"""Measures a boat against her class and against everything aboard whose true size is known.

    python3 check_boat.py cayo_feeder_ship_fwd_01 cayo_lobster_boat_01      # boats drawn by tools/models; the class is looked up
    python3 check_boat.py --file ship.glb --class feeder                    # any model in metres, y up, bow to -z: only her outside is measured
    python3 check_boat.py --fits --long 107 --beam 20.6                     # how many containers a ship of that size takes, and why
    python3 check_boat.py --list                                            # the classes and their sizes

Ours are drawn in memory, so this needs bpy or a Blender Python, but no finished file. Leaves with 1 if something is out of bounds.
"""
import argparse
import inspect
import json
import pathlib
import sys
from collections import Counter

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
FORGE = HERE.parents[3] / "tools" / "models"
sys.path.insert(0, str(FORGE))
CLASSES = HERE.parent / "references" / "classes.json"
BOX = {20: 6.058, 40: 12.192, 45: 13.716}          # ISO 668, metres; 2.438 wide, 2.591 high, high cubes 2.896
WIDE, TIER = 2.438, 2.591
SLOT = WIDE + .038                                  # a row on deck: the box and a hand's width
CRANE = 7.3                                         # what a small ship's forward crane takes lengthwise; a 20 ft box stands beside it


# how many containers fit --------------------------------------------------------------------------------------

def _frame(beam, aft, gearless):
    """What a ship of that beam is like: metres of bow, of stern and of crane, the gap between two bays, in how many blocks the boxes stand, how many tiers, and what her house and casing take."""
    if beam >= 40:
        return 19., 1.5, 0., 2.3, 2, 8, 20.
    if beam >= 30:
        return 19., 1.5, 0., 1.9, 2, 6, 15.5
    return 10., 2. if aft else 10., 0. if gearless else CRANE, .9, 1, 5, 14.


def fits(long, beam, house=None, aft=False, gearless=False):
    """Bays of 40 ft lengthwise, rows across and tiers on deck of a ship, with the sums. house: metres that her deckhouse and the engine casing take together;
    aft: a small ship whose house stands over the stern; gearless: one without cranes. Right for the nine real ships in containers.md, 95 to 366 m long."""
    bow, stern, crane, gap, blocks, tiers, usual = _frame(beam, aft, gearless)
    small, house = blocks == 1, house or usual
    room, pitch = long - bow - stern - crane - house, BOX[40] + gap
    bays = max(0, int((room + blocks * gap) / pitch + .06))
    walled = small and not aft          # the ones with the house at the bow carry their boxes between side walls
    rows = int((beam - 3. * walled + .05) // SLOT)
    more = max(0., (bays + .94) * pitch - room - blocks * gap)
    words = [f"{long:g} m less {bow:g} m of bow, {stern:g} m of stern, {house:g} m of house and casing" + f" and {crane:g} m for a crane" * (crane > 0) + f" leaves {room:.1f} m",
             f"a 40 ft bay takes {pitch:.1f} m with its gap of {gap:g} m: {bays} bays lengthwise; one more needs {more:.1f} m more ship",
             f"{beam:g} m of beam: {rows} rows across" + ", with a walkway of 1.5 m on either side" * walled,
             f"up to {tiers} tiers on deck beside or behind the house, fewer towards the bow: whoever steers has to see the sea two ship's lengths ahead",
             f"that is {bays * rows * tiers * 2} TEU on deck at most"]
    if 125 < long < 230:
        words.append("no ship between 125 and 230 m was counted for this sum, and those with cranes between the bays carry one or two bays less: count on photographs")
    return dict(bays=bays, rows=rows, tiers=tiers, words=words)


# watching a boat being drawn ------------------------------------------------------------------------------------

class Watch:
    """Notes what the parts are asked for while a boat is drawn."""

    def __init__(self):
        self.hulls, self.boxes, self.houses, self.sizes = [], [], [], Counter()

    def place(self, m, x=0., y=0., z=0.):
        return m.turned @ np.array([x, y, z], float) + m.moved

    def skin(self, old, m, h, *a, **k):
        """Whatever draws a hull, hulls.hull() or a design of its own, puts its skin on with hulls._skin()."""
        self.hulls.append(h)
        return old(m, h, *a, **k)

    def container(self, old, m, x=0., y=0., z=0., turn=0., long=20, *a, **k):
        self.boxes.append((long, *self.place(m, x, y, z)))
        return old(m, x, y, z, turn, long, *a, **k)

    def house(self, old, m, outline, z=0., high=2., *a, **k):
        q = np.asarray(outline, float)
        ends = np.array([self.place(m, *p, h) for p in q[:, :2] for h in (z, z + high)])
        self.houses.append((ends.min(0), ends.max(0)))
        return old(m, outline, z, high, *a, **k)

    def sized(self, what, given, usual):
        """A watcher for a part whose argument given says how big it is."""
        def look(old, *a, **k):
            size = inspect.signature(old).bind(*a, **k).arguments.get(given, usual)
            self.sizes[(what, round(float(size), 2))] += 1
            return old(*a, **k)
        return look


def swaps(w):
    from parts import hulls, hulls_more, marine, ships, ships_house, yard
    from shop.mixes import around
    return {hulls._skin: around(w.skin), hulls_more._lapped: around(w.skin), yard.container: around(w.container), marine.house: around(w.house),
            marine.railing: around(w.sized("yacht rail", "high", .75)), ships.rail: around(w.sized("ship rail", "high", 1.05)),
            ships_house.door: around(w.sized("steel door", "h", 1.68))}


def watched(name):
    """Draws one of our boats and gives back what was noted, and her outermost points."""
    import bpy  # noqa: F401 (brings mathutils along, which the parts need)
    from shop import order
    from shop.mesh import Model
    from shop.mixes import mixed
    homes, w = order.drawn(), Watch()
    makers = order.load_designs({homes[n] for n in (name, order.base(name)) if n in homes})
    draw, number, _ = makers[name]
    m = Model(name)
    m.order = order.orders().get(name)
    with mixed(m, swap=swaps(w), strict=False):
        draw(m, number)
    p = np.concatenate([pile.whole()[0] for pile in m.piles.values()])
    return w, p.min(0), p.max(0)


# saying it ----------------------------------------------------------------------------------------------------

class Report:
    def __init__(self, name):
        self.name, self.bad = name, 0
        print(f"\n{name}")

    def line(self, what, is_, want=None, spare=.08, unit="m"):
        if want is None:
            return print(f"    {what:34s} {is_:7.2f} {unit}")
        off = abs(is_ - want) > max(spare * abs(want), .12)
        self.bad += off
        print(f"  {'!' if off else ' '} {what:34s} {is_:7.2f} {unit}   class {want:g}{f'   {(is_ / want - 1) * 100:+.0f} %' if want else ''}")

    def flag(self, wrong, words):
        self.bad += bool(wrong)
        print(f"  {'!' if wrong else ' '} {words}")


def outside(r, want, low, high, h=None):
    """Her length and beam: of her hull where there is one, else of all that sticks out of her, motor and ladder too, which allows for more."""
    what, spare = ("", .06) if h else (" with all that sticks out", .16)
    r.line("length" + what, h.long if h else high[1] - low[1], want["loa"], spare)
    r.line("beam" + what, h.wide if h else high[0] - low[0], want["beam"], spare + .01)
    r.line("height over the sea", high[2], want["mast_top"], .15)


def sides(r, want, h):
    """How high her rail stands at the bow, amidships and at the stern, and how deep she is."""
    y0, y1 = h.ends
    rail = lambda share: float(h.rail(y1 - share * (y1 - y0))[1])
    r.line("rail at the bow", rail(.03), want["freeboard_bow"], .12)
    r.line("rail amidships", rail(.5), want["freeboard_mid"], .15)
    r.line("rail at the stern", rail(.97), want["freeboard_stern"], .18)
    r.line("draught", h.draught, want["draught"], .2)


def _high_houses(w, h, beam):
    """The deckhouses that stand on her weather deck: neither what lies under it nor lockers on it."""
    deck = float(h.rail(sum(h.ends) / 2)[1])
    return [(a, b) for a, b in w.houses if b[0] - a[0] > .35 * beam and b[2] > deck + 1]


def house(r, want, w, h):
    """Her deckhouse: all houses that stand on her deck together."""
    if not w.houses or not want.get("house"):
        return
    big = _high_houses(w, h, want["beam"])
    if not big:
        return r.flag(True, "no deckhouse as wide as a third of her beam")
    (y0, y1), low, high = h.ends, np.min([a for a, _ in big], 0), np.max([b for _, b in big], 0)
    a, b = (y1 - high[1]) / (y1 - y0), (y1 - low[1]) / (y1 - y0)
    r.flag(abs(a - want["house"][0]) > .07 or abs(b - want["house"][1]) > .09, f"deckhouse from {a:.0%} to {b:.0%} of her length, class {want['house'][0]:.0%} to {want['house'][1]:.0%}")
    r.line("deckhouse, width", high[0] - low[0], want.get("house_beam"), .1)
    r.line("deckhouse, top over the sea", high[2], want["house_top"], .12)


def boxes(r, w, kind, long, beam):
    """Whether the containers are as large as containers are, and no more than fit."""
    if not w.boxes:
        return
    at = np.array([b[1:] for b in w.boxes])
    forty = at[[b[0] == 40 for b in w.boxes]]
    bays = len(np.unique(np.round(forty[:, 1] / 3))) if len(forty) else 0
    across = [len(np.unique(np.round(at[np.round(at[:, 1] / 3) == y, 0], 1))) for y in np.unique(np.round(at[:, 1] / 3))]
    rows = int(np.median(across))          # a stack that has fallen over doesn't count
    gaps = np.diff(np.unique(np.round(forty[:, 1], 1)))
    near = gaps[gaps > 6].min() if (gaps > 6).any() else None
    r.flag(near is not None and near < BOX[40] + .3, f"{len(w.boxes)} containers, {bays} bays of 40 ft, {rows} rows; bays at least {near or 0:.2f} m apart (a box is {BOX[40]} m)")
    most = fits(long, beam, kind.get("house_m"))
    r.flag(bays > most["bays"], f"{bays} bays lengthwise; {most['bays']} fit")


def sizes(r, w, rules):
    for (what, size), count in sorted(w.sizes.items()):
        a, b = rules[what]
        r.flag(not a <= size <= b, f"{count} x {what} {size:g} m high (true: {a:g} to {b:g})")


def one(name, book):
    r = Report(name)
    from shop.order import base
    key = next((k for k, c in book["classes"].items() if base(name) in c["ours"]), None)
    if not key:
        r.flag(True, "belongs to no class yet: add her to references/classes.json first")
        return r.bad
    kind = book["classes"][key]
    want, (w, low, high) = kind["recommended"], watched(name)
    print(f"  class {key}: {kind['what']}")
    h = w.hulls[0] if w.hulls else None
    outside(r, want, low, high, h)
    if h:
        sides(r, want, h), house(r, want, w, h)
    boxes(r, w, kind, high[1] - low[1], h.wide if h else high[0] - low[0])
    sizes(r, w, book["rules"])
    return r.bad


def strange(path, key, book):
    """A model that was not drawn here: only what can be measured from outside."""
    from shop import glb
    r = Report(path.name)
    p = np.concatenate([q[1] for q in glb.load(path)[1]])
    want = book["classes"][key]["recommended"]
    outside(r, want, p.min(0), p.max(0))
    sea = p[np.abs(p[:, 2]) < .05 * want["beam"]]
    if len(sea):
        r.line("beam at the waterline", np.ptp(sea[:, 0]), want["beam"] * .93, .12)
    return r.bad


def main():
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("names", nargs="*")
    p.add_argument("--file", type=pathlib.Path)
    p.add_argument("--class", dest="kind")
    p.add_argument("--list", action="store_true")
    p.add_argument("--fits", action="store_true")
    p.add_argument("--long", type=float), p.add_argument("--beam", type=float), p.add_argument("--house", type=float), p.add_argument("--aft", action="store_true"), p.add_argument("--gearless", action="store_true")
    args = p.parse_args()
    if args.fits:
        print("\n".join(fits(args.long, args.beam, args.house, args.aft, args.gearless)["words"]))
        return 0
    book = json.loads(CLASSES.read_text(encoding="utf-8"))
    if args.list:
        for key, c in book["classes"].items():
            want = c["recommended"]
            print(f"{key:16s} {want['loa']:6.1f} x {want['beam']:4.1f} m, {want['draught']:4.1f} deep, mast {want['mast_top']:4.1f}   {c['what']}")
        return 0
    bad = strange(args.file, args.kind, book) if args.file else sum(one(name, book) for name in args.names)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
