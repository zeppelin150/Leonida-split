"""The offshore banks of Islas del Sol: four office blocks (sol_offshore_office) and four towers (sol_offshore_bank), from three decades of other people's money.

Smart buildings with nobody to be seen in them: brass plates of firms that are never in, a doorman's desk without a doorman, cameras. Clean, but for what runs off
a sill, a joint that has leaked for years, one blind that hangs crooked. The plan they were drawn from, so that no two share their shape, colours or story:

    model      name and year          shape                                     colours                          from thirty metres
    office_01  TAPIA TRUST, 1971      egg crate of concrete on tapered legs     raw concrete, orange, mustard    a sunrise in tiles on the whole end wall
    office_02  CORAL FIDELITY, 1986   round-cornered box, a drum, three fins    pinks, white, aqua               the drum of glass blocks, neon up the fins
    office_03  CORAL FIDELITY, 1979   bronze box over a smaller stone foot      bronze, travertine, brass        window cleaners between clean and dusty glass
    office_04  TAPIA TRUST, 2014      a stone box and a glass box, a gap        pale stone, cedar, green         a hanging garden with a dead corner
    bank_01    CORAL FIDELITY, 1994   four glass steps up to a marble shaft     sea green, silver, dark marble   three gardens that hang over their edges
    bank_02    BANCO DEL SOL, 1968    slab with swelling balconies on a podium  white, turquoise, coral to gold  a steel sun coming up on the roof
    bank_03    TAPIA TRUST, 1989      banded foot, giant arch, copper bays      rose, cream, navy, verdigris     a split gable with a clock that stopped at nine past four
    bank_04    TAPIA TRUST, newest    thin white grid on crossed legs           white, violet to apricot         fins coloured on one side only, a helipad over the corner

    model      way in                                    roof                                  behind it, and who has been there
    office_01  orange doors under the building           half of it new tar, a rusty tank      car bays, a car under its cover, the guard's chair, rooms to let
    office_02  half-round canopy, cash machine           two dishes, the pride of 1986         fire escape, bins, a fan of bronze in a dry pool
    office_03  sunk in the stone, a revolving door       machines in a screen, the davits      garage, barrier, generator; two plates unscrewed
    office_04  through the gap, under a steel blade      solar panels, a meadow                bicycles, the gardener's ladder, a post for electric cars
    bank_01    doorman's canopy, ropes, a red runner     a glass room under a thin slab        a dock where paper leaves in sacks, cut very small
    bank_02    porch and a canopy like a pebble          mast, dish, tank                      a pool on the podium; someone on the third floor lives in his office
    bank_03    portico on four fat columns, flags        copper barrel, corner pyramids        the third floor goes down a yellow chute into a skip
    bank_04    sliding doors, one leaf stuck             helipad on stilts, a wind sock        a golf cart on its cable, a child's kite in the grid

What they share is in banks_glass (glass in any colour), banks_shell (stone, belts, lobbies, letters), banks_street (doors and what stands before them), banks_back
(what stands behind), banks_roof, banks_terrace (gardens up there) and banks_toys.
"""
from shop.order import model

from .banks_bronze import bronze
from .banks_crate import crate
from .banks_green import green
from .banks_grid import grid
from .banks_pink import pink
from .banks_rose import rose
from .banks_sol import sol
from .banks_steps import steps

BLOCKS = {1: crate, 2: pink, 3: bronze, 4: green}
TOWERS = {1: steps, 2: sol, 3: rose, 4: grid}


@model("sol_offshore_office_{:02d}", range(1, 5), dirt=.7)
def block(m, n):
    """Lot 20 x 18, 16 high; 24 of them stand on the islands."""
    BLOCKS[n](m)


@model("sol_offshore_bank_{:02d}", range(1, 5), dirt=.7)
def tower(m, n):
    """Lot 22 x 20, 26 high; five of them."""
    TOWERS[n](m)
