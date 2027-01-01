"""The inside of a cab and the inside of a bed, the same for every truck but for its sizes and colours."""
import numpy as np

from shop.solids import beam, box, plate, rod

from . import fights_gear as gear
from .fights_cars import arches, belly


def interior(m, c, half=.79, back=-.4, front=1.1, z=1.02, vinyl="#6d4a35", card="#4a5350", bench=True, wheel=(-.38, .62), seat_y=-.02, torn=True, doors=True, seat_z=.52, lip=.12, head=.04):
    """What one sees through the glass: floor, door cards, the bulkheads before and behind, a bench, a dashboard, the wheel and the lever. head is how much
    wider than that the bulkhead in front is; less than nothing where the cab narrows there."""
    belly(m, c, back, front + .1)
    for y, w in ((front, half + head), (back - .03, half + .04)):
        box(m, "iron", (-w, y, .44), (w, y + .03, z), 0, tint="#1b1917")
    for s in (1, -1):
        box(m, "plastic", (min(s * half, s * (half + .01)), back + .03, .48), (max(s * half, s * (half + .01)), front, z + .01 if doors else .58), 0, tint=card)
        if not doors:
            continue
        beam(m, "plastic", (s * (half - .03), seat_y + .2, .8), (s * (half - .03), seat_y + .65, .82), .05, .05, None, .01, tint="#2b2926")          # an arm rest
    box(m, "plastic", (.03 - half, front - .12, z - .02), (half - .03, front + lip, z), .004, tint="#22201e")
    for x, w in ((0, half * 1.8),) if bench else ((-half * .5, half * .72), (half * .5, half * .72)):
        gear.seat(m, x, seat_y, seat_z, w, vinyl, .55, torn)
    gear.dashboard(m, half - .03, front - .08, z), gear.steering(m, *wheel, z)
    x, y = wheel[0] + .4, wheel[1] - .07
    rod(m, "iron", (x, y, .5), (x + .03, y - .13, .88), .01, 6, tint="#3a3836"), rod(m, "plastic", (x + .03, y - .13, .87), (x + .032, y - .14, .91), .025, 7, tint="#191817")


def well(m, tail, head=-.47, z=.74, half=.77, paint="#4b4a42", hump=(-2.16, -1.19), rim=.95):
    """The inside of a pressed bed: ribbed floor, inner walls up to the rim, a hump over each wheel, a bulkhead behind the cab."""
    box(m, "iron", (-half, tail + .03, z - .05), (half, head + .02, z), 0, .5, tint=paint)
    for x in np.linspace(.11 - half, half - .11, 9):
        beam(m, "steel", (x, tail + .04, z + .004), (x, head - .02, z + .004), .06, .012, None, 0, tint=paint)
    for s in (1, -1):
        for y0, y1, x in ((tail + .02, hump[0], half - .012), (hump[1], head, half - .012), (*hump, min(half - .24, .53))):          # clear of the arch, which comes in to .545
            box(m, "steel", (min(s * x, s * half), y0, z), (max(s * x, s * half), y1, rim), .004, tint=paint)
    box(m, "steel", (-half - .03, head - .01, .5), (half + .03, head + .02, rim + .085), .006, tint=paint)


def rolling(m, c, rims, x=.755, axles=(1.674, -1.674), r=.41, wide=.23, flaps=-2.16, back=-2.5, front=2.5, lugs=True, **how):
    """Frame, wells and four wheels. rims: the paint and the number of holes of each, front right, front left, rear right, rear left."""
    gear.frame(m, back, front, axles, r=r, track=x + .085, **how), arches(m, c, both=True)
    for (paint, holes), (s, y) in zip(rims, ((s, y) for y in axles for s in (1, -1))):
        gear.wheel(m, s * x, y, r, s, r, wide, paint, holes, lugs)
    for s in (1, -1) if flaps else ():
        with m.at(s * (x - .015), flaps, 0):
            plate(m, "rubber", np.array([(-.17, .22), (.17, .22), (.17, .55), (-.17, .55)]), .01, tint="#6e675c")
