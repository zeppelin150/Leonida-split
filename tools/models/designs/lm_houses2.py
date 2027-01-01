"""Three grand old houses of the old town. What sets them apart:

           birdman's                          cigar baron's                          millionaire's
shape      a steep gable roof with dormers,    a low roof in a ring round an open     a tall hipped block, verandas that sweep
           porches let in between corner       court, seven arched bays, louvred      round its corners, a pillared gable, a
           rooms, plain square posts           boxes on the roof                      platform on the ridge
colours    white, three greens that do not     tobacco brown boards, white trim,      white on white, copper gone green,
           match, grey shakes                  mint ceilings, silver tin              mahogany and brass
wear       looked after by one old man         let by the room for forty years        painted every spring
fence      white pickets, old brick behind     none: a clipped hedge                  iron with gilded points on a low stone wall
things     bird houses, a cage of carved       tobacco leaves, a hairdresser's sign,  signal flags on a mast, a gramophone,
           macaws, prints of six birds         a game of dominoes, a tiled well in    silver palms, half a boat as a garden seat,
           pegged up to dry, his workbench     the court, bales, a drying shed        an iron stair for the maids
"""
from shop.order import model

from . import lm_houses2_bird as bird, lm_houses2_cigar as cigar, lm_houses2_rich as rich


@model("cayo_birdman_s_house", dirt=.8)
def birdman(m, n):
    """A wrecker captain built it in 1846; the man who lives there now carves every bird he has ever seen."""
    bird.house(m)


@model("cayo_cigar_baron_s_house", dirt=.9)
def cigar_baron(m, n):
    """He rolled his fortune here in 1889 and built his rooms round a court, as at home in Havana. Now every room has its own lodger and its own bell."""
    cigar.house(m)


@model("cayo_millionaire_s_house", dirt=.3)
def millionaire(m, n):
    """He owned the shipyard and built this in 1905 to be seen from the harbour. His granddaughters let rooms in it and bake his cook's lime pie."""
    rich.house(m)
