"""What hangs and stands along the yard wall of La Caracola: a painted foot for the carts to scrape, rain pipes, the cook's two chairs, gas, a ladder to the low roof."""
import numpy as np

from parts import fittings, household, props, rooftop, signs_more
from parts.walls import slab
from parts.wear import band, stain
from shop.solids import beam, box, panel

from .lm_hotels_cara_plan import LOBBY, LOW, TERRACE, WEST

DADO = 1.16


def yard(m, lip, doors):
    """In the frame of the wall to the yard. lip is the height of its top; doors are (middle, width) of what reaches the ground."""
    long = LOBBY - WEST
    holes = [(x - w / 2 - .1, -1., x + w / 2 + .1, 4.) for x, w in doors]
    panel(m, "stucco", slab(long - .02, DADO + .6, -.6) + (.01, 0), holes, cut=1.6, tint=LOW, y=-.014)
    q = [(.01, 0, -.6), (.01, -.014, -.6), (.01, -.014, DADO), (.01, 0, DADO)]
    m.quads("stucco", [q, [(long - x, y, z) for x, y, z in q[::-1]]], tint=LOW)                 # its two ends
    band(m, "splash", 0, long, 0, .9, .9, y=-.018, holes=holes)
    repainted(m)
    for x in (.6, 22.9, 36.9):
        rain(m, x, lip)
    hood(m, 11., 2.52)
    words(m)
    cooks(m, 13.1)
    household.gas_bottles(m, 27., -.03, 0, 3, plain=True, tint="#b9c4bd")
    with m.at(35.5, 0, 0):
        rooftop.ladder(m, lip, over=.8)


def repainted(m):
    """Two places where somebody's opinion was painted over, in the pink that was left."""
    for x0, z0, x1, z1, tint in ((30.2, 1.22, 32.4, 2.35, "#dba192"), (2., 1.3, 3.3, 2.5, "#f0c3b4")):
        out = np.array([(x0, z0), (x1, z0 + .03), (x1 + .04, z1 - .05), ((x0 + x1) / 2, z1 + .02), (x0 - .03, z1)])
        panel(m, "stucco", out, cut=3., tint=tint, y=-.007)


def rain(m, x, lip):
    """A pipe from the low roof, its head under the hole in the wall, and the green it has grown."""
    top = TERRACE + .12
    fittings.downpipe(m, x, 0, .05, top, .055, .09, "#8fa39a", plain=True)
    box(m, "steel", (x - .15, -.24, top - .1), (x + .15, -.01, top + .22), bevel=.01, hide="f", tint="#8fa39a")
    stain(m, "moss", x, 1.5, .8, 1.5, .7, -.02), stain(m, "rustrun", x + .1, top - .1, .35, 1.6, .6), stain(m, "soot", x, lip - .1, 1.1, .5, .5)


def hood(m, x, z):
    """A sheet of tin on two irons over the staff door."""
    half, out = .95, .95
    net = lambda dy: np.array([[(x + a, .01, z + .303 + dy), (x + a, -out, z + dy)] for a in np.linspace(-half, half, 7)])
    m.both("zinc", net(0.), thick=.004, tint="#c4c8be")          # as thick as that, so that its edges are closed
    for s in (-half + .08, half - .08):
        beam(m, "iron", (x + s, -out + .05, z - .02), (x + s, 0, z + .26), .035, .035, bevel=0, tint="#4d5a55")
        beam(m, "iron", (x + s, -out + .1, z), (x + s, 0, z - .42), .03, .03, bevel=0, tint="#4d5a55")
        stain(m, "rustrun", x + s, z - .4, .25, 1., .6)


def words(m):
    signs_more.painted(m, "DELIVERIES BEFORE TEN", 5.2, 4.02, .28, "block", "#f4e9d6", fit=(3.4, .28), left=1)
    signs_more.painted(m, "APOLOGIES AFTER", 5.2, 3.64, .17, "block", "#f4e9d6", fit=(1.7, .17), left=1)
    signs_more.notice(m, "no_parking", x=7.6, z=1.95)


def cooks(m, x):
    """Where the kitchen goes to breathe: two chairs that don't match, a crate between them, a bucket for the ends."""
    props.prop(m, "chair_plastic", x - .55, -.62, 0, 168, tint="white", light=True)
    props.prop(m, "stool_white", x + .62, -.6, 0, 20, tint="#4b7a86", light=True)
    props.prop(m, "crate_plastic", x + .04, -.55, 0, 6, tint="red", light=True)
    props.prop(m, "bucket", x + .05, -1.02, 0, 40, light=True)
