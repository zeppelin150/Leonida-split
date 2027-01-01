"""The big and the working things of Isla Rosa: three smokehouses, the pearl buyers' office, two heaps of salt. The school is in rosa_school.py.

What makes each its own (the stand-ins are in tools/terrain/kit_rosa_shore.py):

                    shape                                       colours                          what one sees from afar
    smokehouse 1    a block box, tin saddle roof, long ridge    bare block, aqua foot, yellow    three drum smokers with their stacks along the front
    smokehouse 2    tarred boards in the plan of a boat         black, oxblood, faded blue       the roof is a fishing smack turned over
    smokehouse 3    a brick box under a brick hood              rose limewash over brick, green  the hood like a great funnel, a fig growing out of it
    pearl office    a long thick-walled house, porch on posts   nacre, navy, gold                a plaster scallop on the parapet with a lit pearl in it
    salt heap 1     one tall cone                               white, pink at the foot          a barrow run of planks up its side
    salt heap 2     a long double heap, one end cut away        grey crust, white cut            a green sheet held down with stones, sacks
"""
from shop.order import model

from . import rosa_big_boat, rosa_big_kiln, rosa_big_pearl, rosa_big_salt, rosa_big_smoke


@model("sol_smokehouse_{:02d}", (1, 2, 3), dirt=1.1)
def smokehouse(m, n):
    """Kingfish goes in white in the evening and comes out brown at dawn. Each stands with its door in the middle of the front, as the stand-in does."""
    (rosa_big_smoke.block, rosa_big_boat.boat, rosa_big_kiln.kiln)[n - 1](m)


@model("sol_salt_heap_{:02d}", (1, 2), dirt=.35, ground=None)
def salt_heap(m, n):
    """They stand on the shore of the pink lake and nothing else near them is so white."""
    (rosa_big_salt.cone, rosa_big_salt.ridge)[n - 1](m)


@model("sol_pearl_office_{:02d}", (1,), dirt=.9)
def pearl_office(m, n):
    """Two hundred steps from the divers' houses, and the only lock on the island that works."""
    rosa_big_pearl.office(m)
