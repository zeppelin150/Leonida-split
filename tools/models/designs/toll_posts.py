"""Four posts where Isla Rosa pays to pass. The hut is on the left, the sacks before the keepers' chairs, and the pole on the right stands open until
somebody comes. Hut, sacks and hinge are where the plan has them; each keeper has made the rest his own.

      the hut                                       above it                 who sits there                       its lamps            colours
 01   ply, doors and tin, no two boards alike        a parasol by the chairs   domino players, a dog               one bare bulb        ochre, brick, sky
 02   half a container, its side cut and propped     an aerial, water tank     a man with a television              a tube light         green, white
 03   the wheelhouse of a trawler, on tyres          her mast and her lamp     somebody devout: a saint, candles    a string, battery    white, blue, red
 04   sacks and drums under a sail                   the sail                  a barber's chair, painted gold       the fire             khaki, gold
"""
from shop.order import model

from . import toll_posts_box, toll_posts_sail, toll_posts_tin, toll_posts_trawler

KINDS = (toll_posts_tin, toll_posts_box, toll_posts_trawler, toll_posts_sail)


@model("sol_toll_post_{:02d}", range(1, 5), dirt=.9)
def toll_post(m, k):
    """One of the four."""
    KINDS[k - 1].post(m)
