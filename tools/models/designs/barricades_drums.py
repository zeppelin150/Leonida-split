"""Three drums that held the cable for the new street lights, and what was left in the school when it shut."""
import numpy as np

from parts import military, props, yard_more
from parts.fittings import bend
from parts.yard_fences import barbed, razor
from shop.letters import flat, lay, moved
from shop.solids import beam, box, lathe, rod, tube

from . import fights_fire as fires
from . import fights_heap as heap
from . import fights_round as rounds


def street(m):
    """All of it, from the left to the right."""
    for k, (x, word, r, cable) in enumerate(((-4.32, "PASO", .7, None), (-2.88, "HAY", .72, "#2c2a28"), (-1.47, "NO", .7, None))):
        drum(m, x, .06 * (k == 1), word, r, cable)
    beam(m, "dock", (-4.6, -.1, 1.43), (-1.1, -.05, 1.41), .24, .05, None, .006)
    rounds.bags(m, [(-4.3, -.05, 1.455), (-2.0, -.06, 1.45), (-2.5, -.05, 1.45)], turn=2)
    for x in (-3.6, -2.18):                                      # a chock on each side, so that nobody rolls them away
        for y in (.3, -.3):
            box(m, "bare", (x - .14, y - .1, 0), (x + .14, y + .1, .16), .008, tint="#a89473")
    school(m), shoulder(m)
    razor(m, [(-4.95, .78, .0), (-3.0, .86, .0), (-1.0, .8, .0)], .17), barbed(m, [(-4.95, .46, .5), (-4.32, .47, 1.37), (-2.88, .53, 1.4), (-1.47, .47, 1.37), (-.84, .46, .5)], .1)
    heap.lumps(m, [(-4.8, 1.3, .1), (-3.1, 1.1, .07), (.9, 1.5, .09), (-.1, 1.9, .06), (2.8, 1.7, .12)]), heap.scraps(m, -5, 3, .8, 2, 10, ("#b99d72", "#8a7a66", "#6f7f86"))


def drum(m, x, y, word, r, cable):
    """A cable drum facing the street, its flange limed white behind one red word, its end of cable hanging out."""
    yard_more.reel(m, x, y, 0, r, .84, turn=90 + m.rnd(-3, 3), cable=cable, tint="#b9a88c")
    roll = m.rnd(-5, 5)
    with m.at(x, y + .438, r, turn=180, lean=roll):
        disc = np.stack([.66 * r * np.cos(np.linspace(0, 6.283, 25)[:-1]), .66 * r * np.sin(np.linspace(0, 6.283, 25)[:-1])], -1)
        flat(m, "gloss", [("#ddd5c0", [[disc]]), ("#a8332b", moved(lay(word, "heavy", fit=(1.1 * r, .5 * r)), 0, 0))], 0)
    if cable:
        tube(m, "rubber", bend([(x + .5, y - .2, .6), (x + .68, y - .1, .3), (x + .68, y + .3, .02), (x + .5, y + 1.15, .02), (x - .3, y + 1.4, .02), (x - .5, y + 1.05, .02), (x - .95, y + 1.1, .02)], .28, 5), .017, 6, tint=cable)


def school(m):
    """Desks and little chairs heaped up, the blackboard in front of them with a sum that nobody finished."""
    for name, x, y, z, how in (("desk_school", 1.1, -.12, 0, dict(turn=6)), ("desk_school", 1.78, -.16, 0, dict(turn=183)), ("desk_school", 2.5, .3, .33, dict(turn=4, tip=90)),
                               ("chair_school", 1.35, -.2, 1.21, dict(turn=14, lean=180)), ("chair_school", 2.62, -.02, .73, dict(turn=-12, lean=90)), ("chair_school", 3.0, -.5, 0, dict(turn=160))):
        props.prop(m, name, x, y, z, **how)                  # by hand: a pile of them sinks into the ground
    with m.at(1.5, .74, 0, turn=181, tip=-16):
        box(m, "varnish", (-.95, 0, 0), (.95, .035, .92), .008, tint="#8a6a48"), box(m, "plastic", (-.88, -.006, .07), (.88, 0, .85), 0, tint="#33483d")
        flat(m, "gloss", [("#d9d6c8", moved(lay("3 + 4 =", "hand", fit=(.62, .2)), -.5, .62)), ("#d9d6c8", moved(lay("no hay clase", "hand", fit=(.8, .17)), .36, .3)), ("#c58f8f", moved(lay("hasta la paz", "hand", fit=(.8, .15)), .36, .14))], -.008)
        heap.band(m, "streaks", -.86, .86, .84, .5, .35, y=-.0075)
    with m.at(2.75, .78, 0, turn=170, tip=-10):
        props.prop(m, "chair_school", 0, .3, 0, 20)
    with m.at(2.75, .78, 0, turn=170):
        books(m)


def books(m):
    """Readers and copybooks, thrown about the desks."""
    for k in range(13):
        with m.at(m.rnd(-2.1, .9), m.rnd(-.9, -.1) if k % 3 else m.rnd(1.6, 2.1), 0, turn=m.rnd(0, 180)):
            box(m, "paint", (-.085, -.115, .004), (.085, .115, .022), 0, tint="#d9d2c0"), box(m, "plastic", (-.09, -.12, .022), (.09, .12, .026), 0, tint=m.pick(("#a8332b", "#3f6f96", "#3f7a5a", "#c9a23a")))


def shoulder(m):
    """Right: pallets on edge packed with earth, kerbstones, a knife rest, the bell that they ring when somebody comes."""
    for k in range(3):
        with m.at(4.55 + .03 * k, -.32 + .2 * k, .58, tip=90), m.at(z=-.06):
            yard_more.pallets(m, 1, loose=1.)
    rounds.bags(m, [(4.0 + .52 * k, .32, 0) for k in range(3)] + [(4.25, .33, .18), (4.8, .3, .18)], turn=2)
    heap.stones(m, [(3.35, .55, 0, 8, 0, 0, .9), (3.5, .36, .0, -4, 0, 0, .8), (3.4, .46, .17, 12, 0, 3, .85), (3.05, .95, 0, 60, 0, 0, .7), (3.45, .5, .34, -10, 0, 4, .7), (4.1, 1.25, 0, 33, 0, 0, .8)])
    with m.at(3.5, 1.75, 0, turn=5):
        military.knife_rest(m, 2.1, 1.0)
    with m.at(5.1, -.75, 0):
        rod(m, "bare", (0, 0, 0), (0, 0, 2.0), .035, 7, tint="#8f7c62"), beam(m, "bare", (-.05, 0, 1.92), (.35, 0, 1.92), .05, .05, None, .004, tint="#8f7c62")
        lathe(m, "chrome", [(0, -.04), (.055, -.1), (.094, -.172), (.1, -.17), (.065, -.1), (.05, -.02), (.02, .0)], .28, 0, 1.87, seg=12, limit=60, tint="#a78d55"), tube(m, "rope", [(.28, 0, 1.75), (.29, .01, 1.5), (.27, .0, 1.25)], .006, 4)
    fires.fire(m, 5.15, 1.75, "stove", 2, 200, "#4f6a72"), props.prop(m, "chair_school", 2.6, -1.35, 0, 160, light=True), props.prop(m, "crate_army", -2.9, -.95, 0, 4, light=True)
