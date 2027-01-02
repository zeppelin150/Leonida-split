"""Where things stand on the two hybrid cruisers, metres over the sea and along them, and their paints. Both are drawn by the same code from the numbers here, which follow
references/classes/hybrid_cruiser.md of the boat skill.

Their houses stand a little to port of the middle: to starboard there is a side deck .8 m wide, on one level with cockpit and saloon, and the door at the helm opens onto it; to port
only a ledge is left. What belongs to a house is drawn in a frame moved by off, in which the house is even on both sides.
"""
import numpy as np

from . import yachts_form as form
from . import yachts_inside as inside

WHITE, INK, STEEL, CREAM = "#eeece5", "#15181b", "#b9bdbd", "#f0ebdf"
SKIN = .07                                       # how thick her sides are at the rail
WAY = .95                                        # how wide the doors to the saloon are
TREAD = .24                                      # the stair to the cabins: seven risers, six of these


class Plan:
    """One boat. sole: cockpit, saloon and starboard side deck. low: the floor of her cabins. deep: that of her engine room. aft: where the house begins. foot: the foremost point of
    the windscreen's lower edge. door: the side door, from aft to bow. hatch: the middle of the engine hatch
    along her, how long it is that way and how wide. posts and wipers: where they stand on the windscreen, as shares of half its width."""

    def __init__(self, **given):
        self.__dict__.update(given)
        p = self
        p.long, p.shift = p.stem - p.stern, (p.stem + p.stern) / 2
        p.ceil, p.sill, p.head = p.sole + 2.02, p.sole + .92, p.sole + 1.9
        p.low = p.sole - 1.45
        p.under, p.trunk = p.low + 1.9, p.low + 2.12                      # ceilings below decks: beneath the deck, and in the raised part under the sunbed
        p.wall, p.right = p.half - .09, p.off + p.half                   # the lining, in the house's frame; her starboard side, in the boat's
        p.climb = (p.door[1] + .15, p.foot - .98)                        # where the side deck climbs to the foredeck
        p.edge = p.foot - 1.46                                           # the front edge of the dashboard
        p.land = p.foot - .68                                            # the last step of the stair to the cabins; the shelf behind the windscreen begins there, too
        p.top = p.land - 6 * TREAD                                       # the first
        p.bulk = p.foot + p.lobby                                        # the bulkhead with the cabin's door
        p.lane = p.stern + p.inside                                      # the last of the steps up from the platform ends here
        p.house = form.Shell([(p.sole - .05, p.half, p.half, p.aft, p.nose(p.sole - .05), 1.1), (p.ceil + .03, p.half, p.half, p.aft, p.nose(p.ceil + .03), 1.1)], 5, 8, 10, 3.5)
        y0, half, fore, tip, bend = p.sun
        z = p.trunk + .16
        p.well = [(.61, p.aft - 2.36), (1.57, p.aft - 2.36), (1.57, p.aft - .06), (.61, p.aft - .06)]          # the hole for the stair to the flybridge
        p.raised = form.Shell([(z - .37, half + .03, fore + .03, y0, tip + .06, bend), (z - .12, half, fore, y0, tip, bend), (z, half - .08, fore - .08, y0, tip - .1, bend)], 5, 5, 9, 2.2)

    def nose(self, z):
        """The foremost point of the house at height z: one line from the foot of the windscreen up, 27 degrees off the upright."""
        return self.foot - (z - self.sill) * .5

    def house_front(self, x, z):
        """Where the front of the house is at x, in the house's frame, and height z."""
        row = self.house._rows(np.array([float(z)]))[0][self.house.nose_from:]
        return float(np.interp(abs(x), row[::-1, 0], row[::-1, 1]))


FORTY = Plan(
    name="WATTS LEFT", port="CAYO HUESO", fly=None,
    stern=-5.25, stem=5.70, loa=12.8, wide=4.15, free=1.37, up=.285, draught=.8, dead=(4, 15),
    sole=.95, deep=-.6, aft=-3.07, foot=2.18, off=-.28, half=1.42, door=(-1.3, -.35), lobby=.42,
    sun=(1.95, 1., .8, 4.45, 1.5), berth=(5.12, .68), stair=(-.72, .08), galley=(-1.28, -.66), wheel=.63, dash=(-.53, .70),
    step=.35, length=1.13, width=3.7, gate=.93, inside=.09, treads=2, going=.27, hatch=(-3.77, 1.26, 1.), engine=(.9, -3.15, .72), room=(-5.0, -2.42, 1.5), posts=(0,), wipers=(-.62, .25), rungs=7, rung=.155, tread=.43,
    roof=(1.93, -5.08, -1.15, 2.15), mast=(-4.45, 3.05),
    screens=(("engine", 7), ("chart", 12), ("radar", 12), ("systems", 7)),
    paint="#9fc4b8", stripe="#f3f1ea", bottom="#1d2124", pad="#dfe3da", accent="#3f8f86", second="#e9a13b", oak="#dcc093", floor="#ead8b8", cloth="#cfd8d0",
    drive=dict(kind="planing", cruise_knots=17, top_knots=25, mass_t=8.6))

FIFTY = Plan(
    name="SILENT TREATMENT", port="MARINA DEL SOL", fly=3.64,
    stern=-7.18, stem=7.78, loa=17.1, wide=4.9, free=1.72, up=.63, draught=1.25, dead=(8, 30),
    sole=1.45, deep=-.5, aft=-4.19, foot=3.25, off=-.255, half=1.77, door=(-.35, .6), lobby=.5,
    sun=(3.0, 1.2, .98, 6.45, 2.1), berth=(6.75, .78), stair=(-.68, .14), galley=(-1.6, -.36), wheel=.84, dash=(-.62, .84),
    step=.5, length=1.35, width=4.4, gate=1.3, inside=.75, treads=4, going=.25, hatch=(-5.175, 1.85, 1.), engine=(1.08, -4.35, .95), room=(-6.3, -3.3, 1.85), posts=(-.3, .3), wipers=(-.72, -.12, .42), rungs=8, rung=.155, run=1.97, tread=.43,
    roof=(2.2, -6.9, -.2, 3.05), mast=(-4.0, 5.95),
    screens=(("engine", 7), ("chart", 16), ("radar", 16), ("systems", 7)),
    paint="#34495a", stripe="#e9e6dc", bottom="#17191c", pad="#e6e1d5", accent="#c26a4a", second="#8fa9b5", oak="#cfab7c", floor="#d2b690", cloth="#d9d3c7",
    drive=dict(kind="planing", cruise_knots=18, top_knots=26, mass_t=19))


def strip(m, stuff, y, in_, out, z, s=1, across=2, **look):
    """A level ribbon along her: at each y from in_ to out, metres from the middle, on her starboard side (s = 1) or to port."""
    y, z = np.asarray(y, float), np.broadcast_to(np.asarray(z, float), np.shape(y))
    k = np.linspace(0, 1, across)[None, :, None]
    a, b = (np.column_stack([s * np.broadcast_to(np.asarray(v, float), y.shape), y, z])[:, None] for v in (in_, out))
    p = (a + (b - a) * k)[:, ::s]
    m.grid(stuff, p, uv=p[..., (1, 0)] if stuff == "teak" else None, **look)


def upright(m, stuff, path, low, high, **look):
    """A wall along a path of (x, y), seen from the right of the way. low and high: heights, one or one for each point."""
    q = np.asarray(path, float)
    lo, hi = (np.column_stack([q, np.broadcast_to(np.asarray(v, float), len(q))]) for v in (low, high))
    m.grid(stuff, np.stack([lo, hi]), **look)


def boards(m, line, z, tint, wide=.13):
    """A floor of pale boards on any outline in (x, y), their seams running fore and aft."""
    q = np.asarray(line, float)
    inside.level(m, "gloss", q, z, tint=tint)
    a, b = q, np.roll(q, -1, 0)
    seams = []
    for x in np.arange(q[:, 0].min() + wide, q[:, 0].max(), wide) + .0013:
        cut = (a[:, 0] > x) != (b[:, 0] > x)
        y = np.sort(a[cut, 1] + (x - a[cut, 0]) / (b[cut, 0] - a[cut, 0]) * (b[cut, 1] - a[cut, 1]))
        seams += [[(x - .003, c, z + .002), (x + .003, c, z + .002), (x + .003, d, z + .002), (x - .003, d, z + .002)] for c, d in zip(y[::2], y[1::2])]
    m.quads("satin", seams, tint="#6f5a41")
