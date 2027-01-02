"""Yachts of two sizes and the coast guard's cutter. All float at z = 0 with the bow to +y.

Whoever is aboard stands where tools/terrain/fleet_plan.py, sol_fleet.py and ev_yacht.gd put them: on the slow yacht at 1.95 between y = -9.5 and -6.5,
on the fast one at 1.85 between y = -10.3 and -8.9, on the mega yacht at 2.2 by y = -18 and -16. Upper decks: 4.2 on the fast yacht, 4.1 on the
slow one, 4.75 and 7.3 on the mega yacht, 3.4, 6.1
and 8.95 on the cutter.

What tells them apart, from thirty metres first:
  yacht 1     No Refunds, let by the day: a raked wedge with a black top on swept legs, orange sun pads, a rubber duck as big as a car at the bow, a
              scooter on the platform, glasses and cans of the last party
  yacht 2     Doña Paciencia, fifty years old and lived in: green planks, an upright varnished wheelhouse, a yellow funnel, a rust-red sail to steady
              her, a wooden dinghy under its boom, bicycles and a kitchen garden on the boat deck
  mega yacht  Force Majeure, a lawyer's: navy and white, three decks swept back, a pool at the bow, a piano under the stars, lights in the water,
              in her saloon the cheques in frames and a piece of each case under glass
  cutter      white and steel, slanted stripe, a covered gun, a grey mast full of gear, an orange boat in its cradle, rust at the hawse
"""
from shop.order import model

from . import yachts_cutter as patrol
from . import yachts_fast as fast
from . import yachts_mega as mega
from . import yachts_slow as slow


@model("cayo_yacht_01", ground=None)
def yacht_fast(m, n):
    fast.yacht(m)


@model("cayo_yacht_02", ground=None)
def yacht_slow(m, n):
    slow.yacht(m)


@model("cayo_mega_yacht_01", ground=None)
def yacht_mega(m, n):
    mega.yacht(m)


@model("cayo_coastguard_cutter_01", ground=None)
def coastguard(m, n):
    patrol.cutter(m)
