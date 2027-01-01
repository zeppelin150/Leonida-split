"""The Terca went out every night until the harbour was shut. She lies on her side now, keel to the street, with the nets over her rail."""
import numpy as np

from parts import cloth, hulls_more, marine_more, props
from parts.fittings import bend
from shop.letters import flat, lay, moved
from shop.solids import beam, box, lathe, rod, tube

from . import fights_fire as fires
from . import fights_heap as heap
from . import fights_round as rounds

BLUE, CORAL, CREAM = "#3f7196", "#d4664a", "#e4dcc6"


def street(m):
    """All of it, from the left to the right."""
    boat(m), behind(m), traps(m), shoulder(m)
    heap.scraps(m, -4.8, 2.6, 1.0, 2.0, 11, (BLUE, CREAM, CORAL)), heap.lumps(m, [(-.1, 1.5, .08), (.8, 2.1, .06), (-3.6, 1.6, .1)])


def boat(m):
    """4.3 m from stem to stern, lying over by eighty degrees, chocked with sandbags; someone has painted on her bottom what the town should know."""
    with m.at(-2.92, -.36, .69, turn=91), m.at(lean=-80):
        h = hulls_more.skiff(m, 4.25, 1.42, paint="#3f7196", inside="#a9c3c0", trims="#d4664a", strakes=4, bare=(2, False), age=1.)
        hulls_more.name(m, h, "LA TERCA", "ISLA ROSA", "", ink="#e9e0c8", font="western", high=.15, at=.32, drop=.16)
        keel = lambda y: np.interp(y, h.net[8, :, 1], h.net[8, :, 2]) - .014
        flat(m, "gloss", [("#efe6cf", moved(lay("ALTO", "marker", fit=(1.5, .62)), 0, 0, 3))], over=lambda q: (np.stack([q[:, 1], q[:, 0] - .95, keel(q[:, 0] - .95)], -1), np.repeat([[0, 0, -1.]], len(q), 0)))
        for s in (1, -1):                                                            # a batten along each bilge, worn by every beach
            tube(m, "paint", h.net[16, ::6] * (s, 1, 1) + (0, 0, -.004), .024, 6, tint=CORAL)
            tube(m, "paint", h.net[16:, 0] * (s, 1, 1) + (0, -.008, 0), .017, 6, tint=CORAL)          # a bead round the stern board
        drape(m, h)
    rounds.bags(m, [(-4.4, .08, 0), (-3.85, .1, 0), (-2.1, .1, 0), (-1.55, .07, 0), (-4.1, .1, .18)], turn=3)
    marine_more.oar(m, (-4.9, -.95, .03), (-4.0, .1, 1.72), blade=CORAL), marine_more.oar(m, (-4.55, -1.0, .03), (-4.3, .12, 1.7), blade=CORAL)


def drape(m, h):
    """Her net, pulled over the bow as it comes out of the water: it lies on the planks, hangs over the rail and ends in its rope with the floats."""
    y = np.linspace(.3, 1.78, 17)
    line = lambda k: np.stack([np.interp(y, h.net[k, :, 1], h.net[k, :, c]) for c in range(3)], -1)
    wave = .1 * np.sin(y * 7) + .05 * np.sin(y * 17)
    rows = [line(16) * (v, 1, 1) - (0, 0, .04) for v in (-.35, 0, .5, .95)] + [line(k) + (.045, 0, -.01) for k in (20, 32, 40, 48)]
    rows[0][:, 0] += wave
    top = line(48)
    rows += [top + (.05, 0, .09), top + (-.08, 0, .13)] + [np.column_stack([top[:, 0] - far * (1 + 2 * wave), y + .04 * far * np.sin(y * 11), top[:, 2] + .13 + .05 * np.sin(y * 9) * far]) for far in (.35, .7)]
    net = np.array(rows)
    up = np.cumsum(np.linalg.norm(np.diff(net, axis=0, prepend=net[:1]), axis=-1).mean(1))
    uv = np.stack(np.broadcast_arrays(y[None], up[:, None]), -1)
    for lift in (0, .018):                                                                   # two thicknesses: a net is never one
        m.grid("net", net + (lift, .06 * (lift > 0), -lift), uv=uv + 3 * lift, tint="#7f9a8f", vary=.06)
    foot = net[0] - (0, 0, .012)
    tube(m, "rope", foot, .009, 5)
    for k in range(1, 16, 3):
        with m.at(*foot[k], turn=m.rnd(-20, 20), tip=90):
            lathe(m, "plastic", [(0, -.06), (.03, -.045), (.042, 0), (.03, .045), (0, .06)], seg=9, limit=80, tint=CORAL, vary=.1)


def behind(m):
    """Her cargo: fish boxes filled with sand, where the men kneel."""
    for x, y, z, turn in ((-3.9, -.85, 0, 3), (-3.3, -.9, 0, -5), (-2.4, -.88, 0, 4), (-3.62, -.86, .25, 8)):
        props.prop(m, "crate_plastic", x, y, z, turn, size=1.1, tint=CREAM if z else m.pick(("#3b7f58", "#2f5f9e", CREAM)), light=True)
        with m.at(x, y, z, turn=turn):
            box(m, "sand", (-.25, -.19, .1), (.25, .19, .235), .03, tint="#b9a784")
    props.prop(m, "crate_chest", -2.2, -2.15, 0, 8, light=True), props.prop(m, "jerrycan_green", -1.4, -2.2, 0, 40, light=True), props.prop(m, "ammo_box", -3.3, -.9, .27, 30), props.prop(m, "bucket", -1.5, -.9, 0, light=True)


def traps(m):
    """Right of the gap: traps in two rows, a fish chest lying open-mouthed on them with the price of ice."""
    for x, y, z, turn in ((.95, .05, 0, 2), (1.8, .02, 0, -3), (2.66, .08, 0, 4), (1.3, .05, .44, -4), (2.2, .04, .44, 3)):
        props.trap(m, x, y, z, turn, light=False)
    with m.at(1.5, .78, 0, turn=178, tip=-14):
        box(m, "enamel", (-.85, 0, 0), (.85, .09, .72), .03, tint="#dfe2da")
        flat(m, "gloss", [("#3f7196", moved(lay("HIELO", "heavy", fit=(1.05, .3)), -.08, .44)), (CORAL, moved(lay("no queda", "marker", fit=(.8, .18)), .22, .16, 5))], -.004)
        heap.patches(m, "rustspots", -.8, .8, .02, .68, .45, y=-.005, cut=.4)
    props.pile(m, ("crate_plastic", "jug", "jug"), .9, -.75, 0, .7, .4, light=True)
    for k, (x, z) in enumerate(((1.1, .5), (1.75, .9), (2.5, .5))):
        props.trap_float(m, x, .3, z, ("yellow", "red") if k % 2 else ("white", "orange"), tip=70 + 8 * k, light=True)
    with m.at(3.4, .72, .1, turn=-18, tip=86):
        marine_more.anchor(m, 0, 0, 0, .95)


def shoulder(m):
    """The right end: the boat's motor on a trestle, plastic drums of sand, sandbags, a flag on a gaff."""
    for x, tint in ((4.05, "#3f6f96"), (4.68, "#d9d2bd"), (5.28, "#3f6f96")):
        props.prop(m, "drum_plastic", x, -.08, 0, 30 * x, light=True, tint=tint)
    rounds.bags(m, [(3.95, .5, 0), (4.5, .52, 0), (5.05, .5, 0), (4.22, .5, .18), (4.78, .5, .18), (4.35, -.05, .88), (4.95, -.05, .88)], turn=2)
    for s in (-.3, .3):
        beam(m, "dock", (3.3 + s, -.85, 0), (3.3 + s, -.62, .78), .06, .05, None, .004), beam(m, "dock", (3.3 + s, -.35, 0), (3.3 + s, -.58, .78), .06, .05, None, .004)
    beam(m, "dock", (2.9, -.6, .8), (3.7, -.6, .8), .12, .05, None, .004), marine_more.outboard(m, 3.3, -.66, .82, tint="#4c5358", tilt=8)
    rod(m, "bare", (5.35, -.55, 0), (5.45, -.6, 2.15), .025, 7, taper=0.72, tint="#8f7c62")
    wave = np.array([[(5.45 - .62 * u, -.6 + .07 * np.sin(u * 7 + v), 2.1 - .42 * v - .12 * u * u) for u in np.linspace(0, 1, 7)] for v in (0, .5, 1)])
    cloth.sheet(m, wave[:, ::-1], "plain", CORAL, BLUE, stripes="across")
    rounds.tyres(m, 2, 3.5, 1.65, 0), fires.fire(m, 5.1, 1.75, "grill", 4, 12, "#55707a")
    tube(m, "rope", bend([(3.45, .8, .1), (3.15, 1.2, .015), (2.6, 1.45, .015), (2.35, 1.1, .015), (1.9, 1.3, .015), (1.6, 1.6, .015)], .3, 5), .012, 5)
