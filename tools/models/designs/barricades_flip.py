"""The school of motoring had one car. It lies on its roof with a lamp post across its belly, and the bench from the bus stop has been turned round."""
import numpy as np

from parts import military, props
from parts.plants import frond
from shop.letters import flat, lay, moved
from shop.outline import rounded
from shop.solids import beam, box, lathe, plate, rod, tube

from . import fights_fire as fires
from . import fights_heap as heap
from . import fights_round as rounds
from .fights_beds import shot
from .fights_wreck import upturned

POST, OCHRE = "#5f7f74", "#cf9a3a"


def street(m):
    """All of it, from the left to the right."""
    with m.at(-2.92, 0, 0, turn=94):
        upturned(m)
    lamp_post(m), bench(m), stop(m), shoulder(m)
    rounds.bags(m, [(-4.5, .78, 0), (-3.95, .84, 0), (-1.5, .8, 0), (-4.25, .8, .18)], turn=3)
    heap.lumps(m, [(-4.95, -1.6, .2), (-4.6, -1.85, .12), (-5.25, -1.25, .14), (-.4, 1.7, .07), (.7, 1.4, .09), (2.5, 1.6, .07)]), heap.scraps(m, -4.8, 2.4, 1.0, 2.1, 14, ("#9fb0a6", "#3b3a38", OCHRE))


def lamp_post(m):
    """Cast iron, torn out with its footing, broken over the car: the light itself lies in the street, still on its swan's neck."""
    line = np.array([(-4.85, -1.95, .2), (-4.05, -1.08, 1.2), (-3.85, -.9, 1.3), (-2.95, .0, 1.36), (-2.2, .86, 1.3), (-2.04, 1.02, 1.2), (-1.2, 1.72, .14)])
    tube(m, "steel", line, [.085, .075, .066, .06, .062, .052, .046], 10, tint=POST)
    for a, b, r in ((line[0], line[1], .11), (line[5], line[6], .065)):
        for t in (.12, .2, .9):
            p, q = a + (b - a) * t, a + (b - a) * (t + .035)
            rod(m, "steel", p, q, r, 10, tint="#4d6a60")
    way = (line[0] - line[1]) / np.linalg.norm(line[0] - line[1])
    box(m, "concrete", tuple(line[0] + way * .1 - (.2, .2, .2)), tuple(line[0] + way * .1 + (.2, .2, .18)), .05, tint="#9a9488")
    for k in range(3):
        tube(m, "rubber", [line[0] - (.1, .1, .1), line[0] + (-.25 - .06 * k, .1 * k, -.1), line[0] + (-.3 + .1 * k, .35 + .1 * k, -.19)], .008, 5, tint=("#a33a2c", "#2c2a28", "#3f6f96")[k])
    tube(m, "steel", [line[6], (-1.0, 1.83, .1), (-.86, 1.95, .09), (-.72, 1.98, .16)], .03, 8, tint=POST)
    with m.at(-.66, 2.0, .17, turn=25, tip=35, lean=60):
        lathe(m, "steel", [(0, 0), (.19, -.03), (.245, -.105), (.25, -.1), (.2, -.02), (.06, .06), (.03, .1), (0, .1)], seg=16, limit=45, tint=POST)


def bench(m):
    """The bench of the bus stop: concrete feet, slats, a back that sells insurance, holed by a burst."""
    with m.at(1.6, .05, 0, turn=180):
        for s in (-1, 1):
            box(m, "concrete", (s * .78 - .06, -.1, 0), (s * .78 + .06, .46, .4), .02, tint="#aaa499"), box(m, "concrete", (s * .78 - .06, -.16, .0), (s * .78 + .06, -.02, 1.0), .02, tint="#aaa499")
        for k in range(4):
            beam(m, "dock", (-.98, .06 + .115 * k, .42), (.98, .06 + .115 * k, .42), .1, .035, None, .005)
        ad(m)
    props.prop(m, "crate_army", 2.05, -.42, 0, 92, light=True), props.prop(m, "ammo_box", 1.4, -.28, .44, 20), props.prop(m, "jug", 1.0, -.25, .44, 20, light=True)


def ad(m):
    """SEGUROS ESPERANZA, with a telephone number that used to be answered."""
    box(m, "paint", (-1.02, -.2, .36), (1.02, -.16, 1.02), .005, tint="#e3dcc6")
    flat(m, "gloss", [(OCHRE, [[np.array([(-1.0, .38), (1.0, .38), (1.0, .52), (-1.0, .52)])]]), ("#2f5a72", moved(lay("Seguros Esperanza", "script", fit=(1.3, .26)), .24, .82)), ("#3b3a38", moved(lay("POR SI ACASO", "block", fit=(1.1, .09)), .24, .61)),
                      ("#3b3a38", moved(lay("TEL. 55-0142", "block", fit=(.9, .08)), .24, .45))], -.2045)
    with m.at(-.68, -.2045, .72):                                        # an umbrella over a little house
        a = np.linspace(0, np.pi, 13)
        top = np.stack([.25 * np.cos(a), .02 + .2 * np.sin(a)], -1)
        flat(m, "gloss", [("#a8332b", [[top]]), ("#2f5a72", [[np.array([(-.1, -.2), (.1, -.2), (.1, -.07), (0, .0), (-.1, -.07)])]])], -.001)
    for x, z in ((.86, .65), (.93, .76), (.79, .5), (-.38, .56), (.91, .44), (-.93, .62)):
        shot(m, x, z, -.206, .1)


def stop(m):
    """The stop's own sign, bent at the foot, and the bin."""
    tube(m, "steel", [(2.95, .55, 0), (2.95, .56, .3), (2.9, .72, .9), (2.82, .98, 1.7)], .026, 8, tint="#8f8d86")
    with m.at(2.83, .97, 1.42, turn=172, tip=14, lean=5):
        plate(m, "steel", rounded(.46, .46, .06, 3), .008, tint="#2f5a72", y=-.032, back=True), flat(m, "gloss", [("#e6dfca", moved(lay("P", "block", .2), 0, .05)), ("#e6dfca", moved(lay("RUTA 4", "block", fit=(.3, .06)), 0, -.15))], -.042)
    props.prop(m, "bin_rusty", 3.15, -.1, 0, 160, light=True), rounds.tyres(m, 1, 3.25, -.75, 0)


def shoulder(m):
    """The right end: planters from the plaza with a dead palm in one, sandbags on them, a hedgehog of old joists before it all."""
    for x in (4.15, 5.1):
        lathe(m, "concrete", [(.3, 0), (.36, .03), (.43, .6), (.47, .62), (.47, .72), (.4, .72), (.38, .62), (0, .64)], x, -.1, 0, seg=14, limit=35, tint="#b3a995")
        lathe(m, "soil", [(.385, .63), (.2, .67), (0, .68)], x, -.1, 0, seg=12, tint="#8a7460")
    tube(m, "bare", [(4.15, -.1, .6), (4.17, -.12, 1.0), (4.24, -.1, 1.35)], [.07, .06, .05], 7, tint="#8f7f6a")
    for k in range(9):
        a = k * 2.4
        frond(m, (4.24, -.1, 1.36), (np.cos(a), np.sin(a), .5), .8, droop=2.4, dry=True, plain=True)
    rounds.bags(m, [(4.0, .55, 0), (4.55, .57, 0), (5.1, .55, 0), (4.3, .55, .18), (4.85, .56, .18), (5.1, -.1, .7)], turn=2), military.hedgehog(m, 1.15, 3.9, 1.5, 0, 20)
    fires.warning(m, 5.2, 1.7, "#c9a23a", "signal"), rod(m, "iron", (3.0, -1.4, .02), (3.9, -1.5, .02), .012, 5, tint="#4a443c")
