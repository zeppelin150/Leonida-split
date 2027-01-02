"""Small craft: the island-built skiffs of Islas del Sol, and the lobster boat, shrimper, party pontoons, dive boat and dive buoy of Cayo Hueso.

All float at z = 0 with the bow to +y. The deck heights are those the crews of tools/terrain/sol_fleet.py and fleet_plan.py stand on.

The family at a glance. What one sees from thirty metres comes first.
  skiff 1  a heap of green net over her side; teal over an older coral; motor tilted up; an eye on each bow; her stem mended with a tin plate
  skiff 2  a striped awning on bent canes, crates of fruit; yellow and blue; a long-tailed motor
  skiff 3  under repair: two raw planks, red lead along the seams, a clamp, a pot of paint; high at both ends, oars only
  skiff 4  the pearl diver's: long and low, white and red, a compressor and coils of yellow hose, a ladder over her side
  skiff 5  the lamp fisher's: blunt bow with lamps on an iron arm, two bamboo poles reaching far astern; dark blue and pink; a dog
  skiff 6  forgotten: grey, full of rain, weed and sprung planks, a broken oar, a pelican
"""
from shop.order import model

from . import small_boats_dive as dive
from . import small_boats_lobster as lobster
from . import small_boats_party as party
from . import small_boats_shrimp as shrimp
from . import small_boats_skiffs as skiffs
from . import small_boats_skiffs2 as skiffs2

DRAWS = (skiffs.netter, skiffs.taxi, skiffs2.mended, skiffs2.diver, skiffs2.lamper, skiffs2.forgotten)


@model("sol_wooden_skiff_{:02d}", range(1, 7), ground=None)
def skiff(m, n):
    DRAWS[n - 1](m)


@model("cayo_lobster_boat_01", ground=None, dirt=.65)
def lobster_boat(m, n):
    lobster.lobster(m)


@model("cayo_shrimp_boat_01", ground=None, dirt=.7)
def shrimp_boat(m, n):
    shrimp.shrimper(m)


@model("cayo_pontoon_party_{:02d}", (1, 2), ground=None)
def pontoon_party(m, n):
    (party.dance, party.slide)[n - 1](m)


@model("cayo_dive_boat_01", ground=None)
def dive_boat(m, n):
    dive.boat(m)


@model("cayo_dive_buoy_01", ground=None)
def dive_buoy(m, n):
    dive.buoy(m)
