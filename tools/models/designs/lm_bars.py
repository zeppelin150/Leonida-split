"""Three old bars and a cannery on Cayo Hueso, each somebody's idea of what should never be tidied up.

                Captain Terry's             The Green Parakeet            Blue Purgatory                 Turtle Cannery
shape           a tall board front with     one wide gable over a room    two storeys with a balcony     two tin-roofed sheds across
                a low end, a clapboard      with no walls on two sides,   on one end, and beside it a    each other on a deck of piles,
                wing, a long low house      a shed roof along the         yard: stage, bar, water        pens of sea water before them
                behind                      pavement                      tower, trees
walls           yellow, board and batten    white clapboard, green trim   lilac clapboard, blue doors,   bare boards gone silver
                                                                          salmon casings
from afar       a cement fish on a sign,    a green parakeet on a swing   a neon sign in steps, a rooster a turtle on the gable, a stack
                a tree out of the roof      over the corner               on the tower
roof            rippled tin, two heights    stamped tin shingles          seamed tin, pale blue          silver tin, one skylight, rust
inside          cards, brassieres, stools   a parachute under the         stage, bar, ping-pong table,   a shop with a wall of soup; out of
                with names, a tombstone     rafters, a square bar         hens, graves of roosters       doors two cookers and a boiler
behind          the morgue's doors, kegs    a painted fence, smokers'     kitchen door, tank, bins       plain boards, sliding door, piles
                                            yard
"""
from shop.order import model

from . import lm_bars_blue as blue
from . import lm_bars_cannery as cannery
from . import lm_bars_cannery_deck as dock
from . import lm_bars_parakeet as parakeet
from . import lm_bars_terry as terry
from .lm_bars_blue_yard import yard as blue_yard
from .lm_bars_parakeet_hall import hall as parakeet_hall
from .lm_bars_terry_back import behind
from .lm_bars_terry_hall import hall


@model("cayo_captain_terry_s", dirt=.5, soil=.5)
def captain_terry_s(m, n):
    """First it kept ice, then the town's dead, then beer, and never saw a reason to change the temperature."""
    m.under = "spallbrick"
    terry.front(m)
    terry.sides(m)
    terry.wing(m)
    terry.roof(m)
    behind(m)
    hall(m)
    terry.street(m)


@model("cayo_the_green_parakeet", dirt=.45, soil=.45)
def the_green_parakeet(m, n):
    """Four walls, two of them only at night. It opens when the shutters go up and has not been asked to close since."""
    parakeet.walls(m)
    parakeet.roof(m)
    parakeet.corner_sign(m)
    parakeet_hall(m)
    parakeet.kitchen(m)
    parakeet.yard(m)
    parakeet.pavement(m)


@model("cayo_blue_purgatory", dirt=.45, soil=.5)
def blue_purgatory(m, n):
    """Boxing ring, cockpit, rooming house, breakfast: every sin in its turn, and the roosters stayed for all of them."""
    blue.house(m)
    blue.neon(m)
    blue_yard(m)
    blue.pavement(m)


@model("cayo_turtle_cannery", dirt=.5, soil=.5)
def turtle_cannery(m, n):
    """It made soup of them for eighty years. Now it charges four to look them in the eye."""
    cannery.hall(m)
    cannery.porch(m)
    cannery.long_shed(m)
    cannery.engine_room(m)
    cannery.lines(m)
    dock.decks(m)
    dock.pens(m)
    dock.rooms(m)
    dock.dock(m)
